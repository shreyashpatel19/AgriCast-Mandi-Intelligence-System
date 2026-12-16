from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
RAW_CSV = DATA_DIR / "mandi_prices.csv"
MP_PARQUET = DATA_DIR / "mp_all.parquet"
LOCAL_RAW_PARQUET = DATA_DIR / "local_raw.parquet"
CLEAN_PARQUET = DATA_DIR / "local_clean.parquet"
REMOVED_OUTLIERS_PARQUET = DATA_DIR / "removed_outliers.parquet"
COVERAGE_CSV = DATA_DIR / "coverage.csv"
FORECASTS_CSV = DATA_DIR / "latest_forecasts.csv"
REPORTS_DIR = PROJECT_ROOT / "reports"
MODELS_DIR = PROJECT_ROOT / "models"
FORECAST_MODEL = MODELS_DIR / "price_model.joblib"

DISTRICTS = [
    "Jabalpur", "Katni", "Narsinghpur", "Mandla",
    "Damoh", "Seoni", "Sagar",
]

# These labels and source names are inherited from the supplied pipeline.
CROP_SOURCE_NAMES = {
    "Wheat": "Wheat",
    "Bengal Gram (Gram)(Whole)": "Gram",
    "Soyabean": "Soyabean",
    "Green Peas": "Green Peas",
}
MIN_ROWS = {"Wheat": 150, "Gram": 150, "Soyabean": 150, "Green Peas": 60}
MIN_REPORTS_PER_WEEK = 3
COVERAGE_START = "2024-01-01"
RECENT_REPORT_DATE = "2025-12-01"

MARKET_FIXES = {
    "Sehora": "Sihora",
    "Paatan": "Patan",
    "Bichiya": "Bichhiya",
    "Gadarwada": "Gadarwara",
    "Chhpara": "Chhapara",
    "Kewalri": "Keolari",
    "Shahpura (Jabalpur)": "Shahpura",
    "Shahpura Bhitoni": "Shahpura",
}
PEAS_TO_INSPECT = ["Peas (Dry)", "Peas Wet", "Peas cod", "White Peas", "Field Pea"]
KEY_COLUMNS = ["Commodity", "State", "District", "Market", "Arrival_Date"]
