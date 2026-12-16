import numpy as np
import pandas as pd
from src.forecasting import _metrics, weekly_series


def test_metrics_are_zero_for_perfect_predictions():
    result = _metrics(np.array([100.0, 200.0]), np.array([100.0, 200.0]))
    assert result["MAE"] == 0
    assert result["RMSE"] == 0
    assert result["sMAPE_%"] == 0


def test_weekly_series_creates_one_week_ahead_target():
    rows = []
    weeks = pd.date_range("2025-01-06", periods=10, freq="W-MON")
    for i, week in enumerate(weeks):
        for day in range(3):
            rows.append({
                "Arrival_Date": week + pd.Timedelta(days=day),
                "Commodity": "Wheat", "District": "Jabalpur",
                "Modal_Price": 2000 + i * 10,
            })
    weekly = weekly_series(pd.DataFrame(rows))
    assert len(weekly) == 10
    assert weekly["target_1"].iloc[0] == 2010
    assert pd.isna(weekly["target_1"].iloc[-1])
