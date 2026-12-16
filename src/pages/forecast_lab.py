from pathlib import Path
import math
import pandas as pd
import streamlit as st
from src.config import FORECASTS_CSV, REPORTS_DIR


def _as_bool(value):
    if isinstance(value, bool):
        return value
    if pd.isna(value):
        return False
    return str(value).strip().lower() in {"true", "1", "yes"}


def render_forecast_page(crop, district):
    st.subheader("Forecast lab")
    st.caption(
        "Experimental short-term forecasts evaluated with time-ordered backtests "
        "against a persistence (no-change) baseline."
    )
    if not FORECASTS_CSV.exists():
        st.info("Forecast output is not available yet. Run the forecasting script after building the dataset.")
        return

    forecasts = pd.read_csv(FORECASTS_CSV)
    subset = forecasts[(forecasts["Commodity"] == crop) & (forecasts["District"] == district)]
    if subset.empty:
        st.info("No forecast is available for this crop and district.")
    else:
        row = subset.iloc[0]
        a, b, c = st.columns(3)
        a.metric("Latest observed weekly price", f"₹{row['price_now']:,.0f}/qtl")
        forecast_value = row.get("outlook_4w", "Unavailable")
        b.metric("Four-week model outlook", forecast_value)
        change = pd.to_numeric(pd.Series([row.get("change_4w_%")]), errors="coerce").iloc[0]
        c.metric("Estimated model change", f"{change:+.1f}%" if pd.notna(change) else "Unavailable")

        if _as_bool(row.get("trusted_4w", False)):
            st.success("The selected model beat the persistence baseline in both required historical backtests for this crop.")
        else:
            st.warning("This crop did not pass the two-backtest trust rule. The estimate is experimental and should not guide a selling decision.")
        st.caption(f"Selected model: {row.get('selected_model_4w', 'Not available')} · Latest input week: {row.get('latest_week', 'Unknown')}")
        st.dataframe(subset, use_container_width=True, hide_index=True)

    evaluation_path = REPORTS_DIR / "forecast_evaluation.csv"
    if evaluation_path.exists():
        evaluation = pd.read_csv(evaluation_path)
        st.markdown("### Out-of-sample evaluation results")
        selected = evaluation[
            (evaluation["Commodity"] == crop)
            & (evaluation["Horizon_weeks"] == 4)
        ]
        if not selected.empty:
            st.dataframe(selected, use_container_width=True, hide_index=True)
        else:
            st.caption("No four-week evaluation rows are available for this crop.")
        st.caption("MAE and RMSE are expressed in ₹ per quintal. Skill above 0% means lower MAE than the persistence baseline; negative skill means worse performance.")

    for name, caption in [
        ("5_model_comparison.png", "Crop-specific model MAE compared with persistence. Lower is better."),
        ("6_forecast_test.png", "Four-week predictions compared with actual prices and persistence."),
    ]:
        path = REPORTS_DIR / name
        if path.exists():
            st.image(str(path), caption=caption, use_container_width=True)
        else:
            st.caption(f"{name} will appear after forecast evaluation is run.")
