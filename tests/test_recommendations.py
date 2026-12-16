import pandas as pd
from src.recommendations import compare_mandis


def sample_prices():
    rows = []
    for market, price in [("Mandi A", 2500), ("Mandi B", 2700)]:
        for week in pd.date_range("2026-01-05", periods=8, freq="W-MON"):
            for offset in range(3):
                rows.append({
                    "Arrival_Date": week + pd.Timedelta(days=offset),
                    "Commodity": "Wheat", "District": "Jabalpur",
                    "Market": market, "Modal_Price": price + offset * 5,
                })
    return pd.DataFrame(rows)


def test_comparison_orders_by_median_not_weighted_score():
    result = compare_mandis("Wheat", data=sample_prices(), window_days=90)
    assert result.iloc[0]["Market"] == "Mandi B"
    assert "Score" not in result.columns
    assert "Median_Price" in result.columns


def test_comparison_requires_minimum_observation_coverage():
    result = compare_mandis("Wheat", data=sample_prices(), min_reports=1000)
    assert result.empty


def test_comparison_rejects_missing_required_columns():
    try:
        compare_mandis("Wheat", data=pd.DataFrame({"Commodity": ["Wheat"]}))
    except ValueError as exc:
        assert "missing columns" in str(exc)
    else:
        raise AssertionError("Expected a ValueError for missing columns")
