"""Evidence-based historical mandi comparisons.

This module deliberately does not claim to identify the most profitable mandi.
It compares observed prices and data quality without an arbitrary weighted score.
"""
from __future__ import annotations

import pandas as pd

REQUIRED_COLUMNS = {"Arrival_Date", "Commodity", "District", "Market", "Modal_Price"}


def compare_mandis(
    crop: str,
    districts: list[str] | None = None,
    window_days: int = 90,
    min_reports: int = 10,
    min_active_weeks: int = 3,
    top_n: int | None = 15,
    data: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Compare markets using median price, dispersion and observation coverage.

    Markets are ordered by median observed modal price, not a composite score.
    The output is descriptive historical evidence, not a profit recommendation.
    """
    if data is None or data.empty:
        return pd.DataFrame()
    missing = REQUIRED_COLUMNS.difference(data.columns)
    if missing:
        raise ValueError(f"Market comparison data is missing columns: {sorted(missing)}")
    if window_days <= 0 or min_reports < 1 or min_active_weeks < 1:
        raise ValueError("window_days, min_reports and min_active_weeks must be positive.")
    if top_n is not None and top_n < 1:
        raise ValueError("top_n must be positive or None.")

    frame = data.loc[:, list(REQUIRED_COLUMNS)].copy()
    frame["Arrival_Date"] = pd.to_datetime(frame["Arrival_Date"], errors="coerce")
    frame["Modal_Price"] = pd.to_numeric(frame["Modal_Price"], errors="coerce")
    frame = frame.dropna(subset=["Arrival_Date", "Commodity", "District", "Market", "Modal_Price"])
    frame = frame[frame["Modal_Price"] > 0]
    if frame.empty:
        return pd.DataFrame()

    end_date = frame["Arrival_Date"].max().normalize()
    start_date = end_date - pd.Timedelta(days=window_days - 1)
    frame = frame[
        frame["Commodity"].eq(crop)
        & frame["Arrival_Date"].between(start_date, end_date + pd.Timedelta(days=1) - pd.Timedelta(nanoseconds=1))
    ]
    if districts:
        frame = frame[frame["District"].isin(districts)]
    if frame.empty:
        return pd.DataFrame()

    frame["week"] = frame["Arrival_Date"].dt.to_period("W").dt.start_time
    grouped = frame.groupby(["District", "Market"], observed=True).agg(
        Median_Price=("Modal_Price", "median"),
        Mean_Price=("Modal_Price", "mean"),
        Price_Std=("Modal_Price", "std"),
        Price_P25=("Modal_Price", lambda s: s.quantile(0.25)),
        Price_P75=("Modal_Price", lambda s: s.quantile(0.75)),
        Reports=("Modal_Price", "size"),
        Active_Days=("Arrival_Date", "nunique"),
        Active_Weeks=("week", "nunique"),
        Latest_Report=("Arrival_Date", "max"),
    ).reset_index()

    grouped = grouped[
        (grouped["Reports"] >= min_reports)
        & (grouped["Active_Weeks"] >= min_active_weeks)
    ].copy()
    if grouped.empty:
        return grouped

    grouped["Price_Volatility_CV_%"] = (
        grouped["Price_Std"].fillna(0) / grouped["Mean_Price"].replace(0, pd.NA) * 100
    ).fillna(0)
    regional_median = grouped["Median_Price"].median()
    grouped["Vs_Comparable_Market_Median_%"] = (
        (grouped["Median_Price"] / regional_median - 1) * 100 if regional_median else 0
    )
    grouped["Days_Since_Last_Report"] = (end_date - grouped["Latest_Report"].dt.normalize()).dt.days
    grouped["Price_IQR"] = grouped["Price_P75"] - grouped["Price_P25"]
    grouped["Coverage_Status"] = "Adequate sample"
    grouped.loc[grouped["Reports"] < max(min_reports * 2, 20), "Coverage_Status"] = "Limited sample"
    grouped = grouped.sort_values(
        ["Median_Price", "Reports"], ascending=[False, False], kind="stable"
    )
    grouped.insert(0, "Median_Price_Rank", range(1, len(grouped) + 1))

    columns = [
        "Median_Price_Rank", "District", "Market", "Median_Price", "Mean_Price",
        "Vs_Comparable_Market_Median_%", "Price_Volatility_CV_%", "Price_IQR",
        "Reports", "Active_Days", "Active_Weeks", "Latest_Report",
        "Days_Since_Last_Report", "Coverage_Status",
    ]
    result = grouped[columns]
    if top_n is not None:
        result = result.head(top_n)
    numeric = result.select_dtypes(include="number").columns
    result.loc[:, numeric] = result.loc[:, numeric].round(2)
    return result.reset_index(drop=True)


# Backwards-compatible name for existing imports. The output now represents
# transparent market comparisons rather than a weighted "best mandi" score.
def recommend_mandis(*args, **kwargs) -> pd.DataFrame:
    return compare_mandis(*args, **kwargs)
