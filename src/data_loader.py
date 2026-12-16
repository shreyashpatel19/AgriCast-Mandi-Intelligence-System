import pandas as pd
import streamlit as st
from src.config import CLEAN_PARQUET, COVERAGE_CSV
from src.forecasting import weekly_series

@st.cache_data(show_spinner="Loading mandi prices...")
def load_clean_data() -> pd.DataFrame:
    if not CLEAN_PARQUET.exists():
        return pd.DataFrame()
    if not COVERAGE_CSV.exists():
        return pd.DataFrame()
    data = pd.read_parquet(CLEAN_PARQUET)
    coverage = pd.read_csv(COVERAGE_CSV)
    required = {"Commodity", "District", "Market", "Arrival_Date", "Modal_Price"}
    missing = required.difference(data.columns)
    if missing:
        raise ValueError(f"Clean dataset is missing columns: {sorted(missing)}")
    data["Arrival_Date"] = pd.to_datetime(data["Arrival_Date"], errors="coerce")
    data = data.dropna(subset=["Arrival_Date", "Modal_Price"])
    for col in ["Commodity", "District", "Market"]:
        data[col] = data[col].astype(str)
    if "usable" not in coverage.columns:
        raise ValueError("Coverage file is missing the 'usable' column.")
    usable_flag = coverage["usable"].map(
        lambda value: value if isinstance(value, bool) else str(value).strip().lower() in {"true", "1", "yes"}
    )
    usable = coverage.loc[usable_flag, ["Commodity", "District", "Market"]]
    return data.merge(usable, on=["Commodity", "District", "Market"], how="inner")

@st.cache_data(show_spinner="Preparing weekly price series...")
def load_dashboard_data():
    data = load_clean_data()
    if data.empty:
        return data, pd.DataFrame()
    return data, weekly_series(data)
