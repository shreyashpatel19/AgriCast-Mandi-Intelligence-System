from src.config import CLEAN_PARQUET, COVERAGE_CSV, FORECASTS_CSV, FORECAST_MODEL, REPORTS_DIR
from src.data_loader import load_clean_data
from src.forecasting import run_forecasting

def main():
    data = load_clean_data()
    if data.empty:
        raise SystemExit("No usable data. Run: python -m scripts.build_dataset")
    result, tests, trusted, best = run_forecasting(data, FORECASTS_CSV, FORECAST_MODEL, REPORTS_DIR)
    print(result.to_string(index=False))
    print("Best models:", best)
    print("Trusted crops:", trusted)

if __name__ == "__main__":
    main()
