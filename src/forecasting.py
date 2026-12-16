"""Leakage-aware, crop-specific price forecasting and evaluation."""
from __future__ import annotations

from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

from src.config import MIN_REPORTS_PER_WEEK

HORIZONS = (1, 4)
FLAT_BAND = {1: 1.0, 4: 2.0}  # percentage change treated as approximately flat
MIN_TRAIN_ROWS = 80
MIN_TEST_ROWS = 15
BACKTESTS = {
    "A (Jan 2024-Oct 2025)": (pd.Timestamp("2024-01-01"), pd.Timestamp("2024-01-01"), pd.Timestamp("2025-10-20")),
    "B (Dec 2025-onward)": (pd.Timestamp("2025-11-03"), pd.Timestamp("2025-12-08"), pd.Timestamp("2099-01-01")),
}
NUM_FEATURES = ["chg_1", "chg_2", "chg_4", "gap_ma4", "vol4", "log_reports",
                "woy_sin", "woy_cos", "woy_sin2", "woy_cos2"]
CAT_FEATURES = ["District"]
FEATURES = NUM_FEATURES + CAT_FEATURES


def add_season_features(frame: pd.DataFrame) -> pd.DataFrame:
    frame = frame.copy()
    week_number = frame["week"].dt.isocalendar().week.astype(float)
    angle = 2 * np.pi * week_number / 52.0
    frame["woy_sin"], frame["woy_cos"] = np.sin(angle), np.cos(angle)
    frame["woy_sin2"], frame["woy_cos2"] = np.sin(2 * angle), np.cos(2 * angle)
    return frame


def weekly_series(data: pd.DataFrame) -> pd.DataFrame:
    if data.empty:
        return pd.DataFrame()
    d = data.copy()
    d["Arrival_Date"] = pd.to_datetime(d["Arrival_Date"], errors="coerce")
    d["Modal_Price"] = pd.to_numeric(d["Modal_Price"], errors="coerce")
    d = d.dropna(subset=["Arrival_Date", "Modal_Price", "Commodity", "District"])
    d = d[d["Modal_Price"] > 0]
    d["week"] = d["Arrival_Date"].dt.to_period("W").dt.start_time
    weekly = (d.groupby(["Commodity", "District", "week"])["Modal_Price"]
              .agg(price="median", n_reports="size").reset_index())
    weekly = weekly[weekly["n_reports"] >= MIN_REPORTS_PER_WEEK]
    frames = []
    for (crop, district), group in weekly.groupby(["Commodity", "District"]):
        group = group.set_index("week").sort_index()
        # Period('W') starts on Monday; W-MON preserves the same weekly anchor.
        group = group.reindex(pd.date_range(group.index.min(), group.index.max(), freq="W-MON"))
        group.index.name = "week"
        price = group["price"]
        ma4 = price.rolling(4, min_periods=3).mean()
        group["ma4"] = ma4
        group["chg_1"] = price / price.shift(1) - 1
        group["chg_2"] = price / price.shift(2) - 1
        group["chg_4"] = price / price.shift(4) - 1
        group["gap_ma4"] = price / ma4 - 1
        group["vol4"] = price.rolling(4, min_periods=3).std() / ma4
        group["log_reports"] = np.log1p(group["n_reports"])
        for horizon in HORIZONS:
            group[f"target_{horizon}"] = price.shift(-horizon)
        group["Commodity"], group["District"] = crop, district
        frames.append(group.reset_index())
    if not frames:
        return pd.DataFrame()
    return add_season_features(pd.concat(frames, ignore_index=True))


def make_models():
    ridge = Pipeline([
        ("prep", ColumnTransformer([
            ("num", StandardScaler(), NUM_FEATURES),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_FEATURES),
        ])),
        ("model", Ridge(alpha=10.0)),
    ])
    boost = Pipeline([
        ("prep", ColumnTransformer([
            ("num", "passthrough", NUM_FEATURES),
            ("cat", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), CAT_FEATURES),
        ])),
        ("model", HistGradientBoostingRegressor(
            max_depth=2, learning_rate=0.05, max_iter=150,
            min_samples_leaf=20, l2_regularization=1.0, random_state=42,
        )),
    ])
    return {"Ridge regression": ridge, "Gradient boosting": boost}


def predict_price(model, frame: pd.DataFrame) -> np.ndarray:
    predicted_log_change = model.predict(frame[FEATURES])
    return frame["price"].to_numpy(dtype=float) * np.exp(predicted_log_change)


def _metrics(actual: np.ndarray, predicted: np.ndarray) -> dict:
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    mae = float(np.mean(np.abs(actual - predicted)))
    rmse = float(np.sqrt(np.mean((actual - predicted) ** 2)))
    denominator = np.maximum((np.abs(actual) + np.abs(predicted)) / 2, 1e-8)
    smape = float(np.mean(np.abs(actual - predicted) / denominator) * 100)
    return {"MAE": mae, "RMSE": rmse, "sMAPE_%": smape}


def run_forecasting(data, output_csv, model_path, reports_dir):
    """Train crop-specific models; trust only when beating persistence in both folds."""
    weekly = weekly_series(data)
    if weekly.empty:
        raise ValueError("No weekly data available for forecasting.")

    output_csv, model_path, reports_dir = Path(output_csv), Path(model_path), Path(reports_dir)
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    evaluation_rows = []
    test_sets = {}
    selected_models = {}
    trusted = {}
    best_names = {}
    crops = sorted(weekly["Commodity"].dropna().unique())

    for horizon in HORIZONS:
        lab = weekly.dropna(subset=NUM_FEATURES + ["price", f"target_{horizon}"]).copy()
        lab["target_price"] = lab[f"target_{horizon}"]
        lab["target_week"] = lab["week"] + pd.to_timedelta(7 * horizon, unit="D")
        lab["y"] = np.log(lab["target_price"] / lab["price"])
        best_names[horizon] = {}
        trusted[horizon] = {}

        for crop in crops:
            crop_lab = lab[lab["Commodity"].eq(crop)].copy()
            fold_predictions = {}
            model_fold_mae = {name: [] for name in make_models()}
            baseline_fold_mae = []
            valid_folds = 0

            for test_name, (train_cut, test_start, test_end) in BACKTESTS.items():
                # Training labels must be fully observed before the fold's training cutoff.
                train = crop_lab[crop_lab["target_week"] < train_cut]
                test = crop_lab[crop_lab["week"].between(test_start, test_end)].copy()
                if len(train) < MIN_TRAIN_ROWS or len(test) < MIN_TEST_ROWS:
                    for model_name in model_fold_mae:
                        evaluation_rows.append({
                            "Commodity": crop, "Horizon_weeks": horizon, "Backtest": test_name,
                            "Model": model_name, "N_test": len(test), "Status": "Insufficient train/test data",
                        })
                    continue

                baseline_prediction = test["price"].to_numpy(dtype=float)
                baseline = _metrics(test["target_price"].to_numpy(), baseline_prediction)
                baseline_fold_mae.append(baseline["MAE"])
                fold_predictions[(crop, horizon, test_name)] = test.assign(naive_pred=baseline_prediction)
                valid_folds += 1

                for model_name, model in make_models().items():
                    model.fit(train[FEATURES], train["y"])
                    prediction = predict_price(model, test)
                    metrics = _metrics(test["target_price"].to_numpy(), prediction)
                    skill = (1 - metrics["MAE"] / baseline["MAE"]) * 100 if baseline["MAE"] > 0 else np.nan
                    passed = metrics["MAE"] < baseline["MAE"]
                    model_fold_mae[model_name].append(metrics["MAE"])
                    evaluation_rows.append({
                        "Commodity": crop, "Horizon_weeks": horizon, "Backtest": test_name,
                        "Model": model_name, "N_test": len(test),
                        "MAE": metrics["MAE"], "RMSE": metrics["RMSE"],
                        "sMAPE_%": metrics["sMAPE_%"], "Baseline_MAE": baseline["MAE"],
                        "Skill_vs_baseline_%": skill, "Beats_baseline": passed,
                        "Status": "Evaluated",
                    })
                    fold_predictions[(crop, horizon, test_name)][f"pred_{model_name}"] = prediction

            available = {name: np.mean(values) for name, values in model_fold_mae.items() if values}
            if not available or len(crop_lab) < MIN_TRAIN_ROWS:
                best_names[horizon][crop] = None
                trusted[horizon][crop] = False
                continue

            selected_name = min(available, key=available.get)
            best_names[horizon][crop] = selected_name
            # Require both historical folds to be adequately represented and beaten.
            selected_rows = [
                row for row in evaluation_rows
                if row.get("Commodity") == crop and row.get("Horizon_weeks") == horizon
                and row.get("Model") == selected_name and row.get("Status") == "Evaluated"
            ]
            trusted[horizon][crop] = (
                len(selected_rows) == len(BACKTESTS)
                and all(bool(row["Beats_baseline"]) for row in selected_rows)
            )
            final_model = make_models()[selected_name]
            final_model.fit(crop_lab[FEATURES], crop_lab["y"])
            selected_models[(crop, horizon)] = final_model

    latest = weekly.sort_values("week").groupby(["Commodity", "District"]).tail(1)
    latest = latest.dropna(subset=NUM_FEATURES + ["price"]).copy()
    results = []
    for _, row in latest.iterrows():
        record = {
            "Commodity": row["Commodity"], "District": row["District"],
            "latest_week": row["week"], "price_now": float(row["price"]),
        }
        for horizon in HORIZONS:
            crop = row["Commodity"]
            model = selected_models.get((crop, horizon))
            if model is None:
                record[f"pred_{horizon}w"] = np.nan
                record[f"change_{horizon}w_%"] = np.nan
                record[f"outlook_{horizon}w"] = "Unavailable"
                record[f"trusted_{horizon}w"] = False
                continue
            prediction = float(predict_price(model, pd.DataFrame([row]))[0])
            change = (prediction / float(row["price"]) - 1) * 100
            band = FLAT_BAND[horizon]
            record[f"pred_{horizon}w"] = prediction
            record[f"change_{horizon}w_%"] = change
            record[f"outlook_{horizon}w"] = (
                "Likely UP" if change > band else "Likely DOWN" if change < -band else "About flat"
            )
            record[f"trusted_{horizon}w"] = bool(trusted[horizon].get(crop, False))
            record[f"selected_model_{horizon}w"] = best_names[horizon].get(crop)
        results.append(record)

    result = pd.DataFrame(results)
    numeric = [c for c in result.columns if c.startswith(("price_now", "pred_", "change_"))]
    result[numeric] = result[numeric].round(1)
    result.to_csv(output_csv, index=False)

    evaluation = pd.DataFrame(evaluation_rows)
    evaluation_path = reports_dir / "forecast_evaluation.csv"
    evaluation.to_csv(evaluation_path, index=False)
    joblib.dump({
        "models": selected_models, "best": best_names, "trusted": trusted,
        "features": FEATURES, "trained_through": weekly["week"].max(),
        "backtests": BACKTESTS,
    }, model_path)
    make_forecast_charts(fold_predictions, reports_dir)
    return result, fold_predictions, trusted, best_names


def make_forecast_charts(fold_predictions, reports_dir):
    """Save evaluation charts based on crop-specific, out-of-sample predictions."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Chart 5: compare model MAE with persistence baseline for each crop and fold.
    rows = []
    for (crop, horizon, fold), frame in fold_predictions.items():
        baseline_mae = np.mean(np.abs(frame["target_price"] - frame["naive_pred"]))
        for column in [c for c in frame.columns if c.startswith("pred_")]:
            model_mae = np.mean(np.abs(frame["target_price"] - frame[column]))
            rows.append({"Crop": crop, "Horizon": horizon, "Backtest": fold,
                         "Model": column[5:], "MAE": model_mae, "Baseline_MAE": baseline_mae})
    summary = pd.DataFrame(rows)
    if not summary.empty:
        summary.to_csv(reports_dir / "forecast_chart_data.csv", index=False)
        crops = sorted(summary["Crop"].unique())
        fig, axes = plt.subplots(len(crops), len(HORIZONS), figsize=(13, max(4, 3 * len(crops))), squeeze=False)
        for i, crop in enumerate(crops):
            for j, horizon in enumerate(HORIZONS):
                ax = axes[i][j]
                subset = summary[(summary["Crop"] == crop) & (summary["Horizon"] == horizon)]
                if subset.empty:
                    ax.text(.5, .5, "Insufficient evaluation data", ha="center", va="center")
                    ax.axis("off")
                    continue
                means = subset.groupby("Model")["MAE"].mean()
                baseline = subset.groupby("Backtest")["Baseline_MAE"].mean().mean()
                means.loc["Persistence baseline"] = baseline
                means.sort_values().plot.barh(ax=ax)
                ax.set_title(f"{crop} | {horizon}-week")
                ax.set_xlabel("MAE (₹/quintal; lower is better)")
        fig.suptitle("Out-of-sample forecast error by crop, horizon and model")
        fig.tight_layout()
        fig.savefig(reports_dir / "5_model_comparison.png", dpi=130)
        plt.close(fig)

    # Chart 6: selected model vs persistence baseline for the four-week horizon.
    four_week = [(key, frame) for key, frame in fold_predictions.items() if key[1] == 4]
    if four_week:
        fig, axes = plt.subplots(len(four_week), 1, figsize=(12, max(4, 3 * len(four_week))), squeeze=False)
        for ax, ((crop, horizon, fold), frame) in zip(axes.ravel(), four_week):
            selected = [c for c in frame.columns if c.startswith("pred_")]
            if not selected:
                continue
            # Choose the model with the lowest MAE on this fold for visual comparison only.
            chosen = min(selected, key=lambda c: np.mean(np.abs(frame["target_price"] - frame[c])))
            ordered = frame.sort_values("week")
            target_dates = ordered["week"] + pd.Timedelta(weeks=horizon)
            ax.plot(target_dates, ordered["target_price"], label="Actual")
            ax.plot(target_dates, ordered[chosen], linestyle="--", label=chosen[5:])
            ax.plot(target_dates, ordered["naive_pred"], linestyle=":", label="Persistence")
            ax.set_title(f"{crop} | {fold}")
            ax.set_ylabel("₹/quintal")
            ax.grid(alpha=.25)
            ax.legend(fontsize=8)
        fig.suptitle("Four-week out-of-sample predictions vs actual and persistence")
        fig.tight_layout()
        fig.savefig(reports_dir / "6_forecast_test.png", dpi=130)
        plt.close(fig)
