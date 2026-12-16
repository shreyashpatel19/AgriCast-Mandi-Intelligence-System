import pandas as pd
from src.config import (
    RAW_CSV, MP_PARQUET, LOCAL_RAW_PARQUET, CLEAN_PARQUET,
    REMOVED_OUTLIERS_PARQUET, DATA_DIR, DISTRICTS, CROP_SOURCE_NAMES,
    PEAS_TO_INSPECT, MARKET_FIXES, KEY_COLUMNS, MIN_ROWS,
    COVERAGE_START, RECENT_REPORT_DATE, COVERAGE_CSV,
)

def extract_madhya_pradesh():
    if MP_PARQUET.exists():
        print(f"Using existing {MP_PARQUET}")
        return
    if not RAW_CSV.exists():
        raise FileNotFoundError(f"Raw source CSV not found: {RAW_CSV}")
    parts = []
    for chunk in pd.read_csv(RAW_CSV, chunksize=1_000_000):
        chunk.columns = chunk.columns.str.strip()
        if "State" not in chunk:
            raise ValueError("Source CSV has no 'State' column.")
        parts.append(chunk[chunk["State"].astype(str).str.contains("madhya", case=False, na=False)])
    if not parts or not any(len(part) for part in parts):
        raise ValueError("No Madhya Pradesh records were found in the source CSV.")
    mp = pd.concat(parts, ignore_index=True)
    mp["Arrival_Date"] = pd.to_datetime(mp["Arrival_Date"], errors="coerce")
    if {"Commodity_Code", "Commodity"}.issubset(mp.columns):
        mapping = (mp.groupby(["Commodity_Code", "Commodity"]).size().reset_index(name="count")
                   .sort_values("count", ascending=False).drop_duplicates("Commodity_Code")
                   .set_index("Commodity_Code")["Commodity"])
        mp["Commodity"] = mp["Commodity_Code"].map(mapping)
    MP_PARQUET.parent.mkdir(parents=True, exist_ok=True)
    mp.to_parquet(MP_PARQUET, index=False)
    print(f"Saved {len(mp):,} Madhya Pradesh rows.")

def normalize_market(series):
    values = series.astype(str).str.strip()
    values = values.str.replace(r"\s*\(F&V\)", "", regex=True)
    values = values.str.replace(r"(?i)\s+APMC\b", "", regex=True)
    values = values.str.replace(r"\s+", " ", regex=True).str.strip()
    return values.replace(MARKET_FIXES)

def create_local_raw():
    if LOCAL_RAW_PARQUET.exists():
        print(f"Using existing {LOCAL_RAW_PARQUET}")
        return
    if not MP_PARQUET.exists():
        raise FileNotFoundError("Run extraction first; mp_all.parquet is missing.")
    mp = pd.read_parquet(MP_PARQUET)
    mp["District"] = mp["District"].astype(str).str.strip()
    selected_names = list(CROP_SOURCE_NAMES) + PEAS_TO_INSPECT
    local = mp[mp["District"].isin(DISTRICTS) & mp["Commodity"].isin(selected_names)].copy()
    local["Market_raw"] = local["Market"].astype(str)
    local["Market"] = normalize_market(local["Market"])
    local.to_parquet(LOCAL_RAW_PARQUET, index=False)
    print(f"Saved {len(local):,} local source rows.")

def clean_local_data():
    if CLEAN_PARQUET.exists():
        print(f"Using existing {CLEAN_PARQUET}")
        return
    if not LOCAL_RAW_PARQUET.exists():
        raise FileNotFoundError("Run local extraction first; local_raw.parquet is missing.")
    raw = pd.read_parquet(LOCAL_RAW_PARQUET)
    required = set(KEY_COLUMNS + ["Variety", "Grade", "Min_Price", "Max_Price", "Modal_Price"])
    missing = required.difference(raw.columns)
    if missing:
        raise ValueError(f"Raw data is missing columns: {sorted(missing)}")
    for column in ["Commodity", "State", "District", "Market", "Variety", "Grade"]:
        raw[column] = raw[column].astype(str)
    raw = raw[raw["Commodity"].isin(CROP_SOURCE_NAMES)].copy()
    raw["Commodity"] = raw["Commodity"].map(CROP_SOURCE_NAMES)
    raw["Arrival_Date"] = pd.to_datetime(raw["Arrival_Date"], errors="coerce")
    raw["Modal_Price"] = pd.to_numeric(raw["Modal_Price"], errors="coerce")
    raw["Min_Price"] = pd.to_numeric(raw["Min_Price"], errors="coerce")
    raw["Max_Price"] = pd.to_numeric(raw["Max_Price"], errors="coerce")
    raw = raw.dropna(subset=["Arrival_Date", "Modal_Price"])
    raw = raw.drop_duplicates(KEY_COLUMNS + ["Variety", "Grade"], keep="last")
    raw["Min_Price"] = raw["Min_Price"].fillna(raw["Modal_Price"])
    raw["Max_Price"] = raw["Max_Price"].fillna(raw["Modal_Price"])
    raw = raw[raw["Modal_Price"] > 0]
    clean = (raw.groupby(KEY_COLUMNS).agg(
        Min_Price=("Min_Price", "median"), Max_Price=("Max_Price", "median"),
        Modal_Price=("Modal_Price", "median"), n_listings=("Modal_Price", "size")
    ).reset_index())
    clean["Min_Price"] = clean[["Min_Price", "Modal_Price"]].min(axis=1)
    clean["Max_Price"] = clean[["Max_Price", "Modal_Price"]].max(axis=1)
    month = clean["Arrival_Date"].dt.to_period("M")
    group = clean.groupby(["Commodity", "District", month])["Modal_Price"]
    reference, count = group.transform("median"), group.transform("size")
    ratio = clean["Modal_Price"] / reference
    outlier = ((ratio > 3) | (ratio < 1/3)) & (count >= 5)
    removed = clean[outlier].copy()
    removed["ref_price"], removed["ratio"] = reference[outlier], ratio[outlier].round(2)
    clean = clean[~outlier].reset_index(drop=True)
    if not (clean["Min_Price"] <= clean["Modal_Price"]).all():
        raise ValueError("Cleaning validation failed: Min_Price exceeds Modal_Price.")
    if not (clean["Modal_Price"] <= clean["Max_Price"]).all():
        raise ValueError("Cleaning validation failed: Modal_Price exceeds Max_Price.")
    if clean.duplicated(KEY_COLUMNS).any():
        raise ValueError("Cleaning validation failed: duplicate market-day keys remain.")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    clean.to_parquet(CLEAN_PARQUET, index=False)
    removed.to_parquet(REMOVED_OUTLIERS_PARQUET, index=False)
    print(f"Saved {len(clean):,} clean rows; removed {len(removed):,} outlier rows.")

def build_coverage():
    clean = pd.read_parquet(CLEAN_PARQUET)
    recent = clean[clean["Arrival_Date"] >= COVERAGE_START]
    coverage = (recent.groupby(["Commodity", "District", "Market"])
                .agg(rows=("Modal_Price", "size"), last=("Arrival_Date", "max")).reset_index())
    coverage["min_rows"] = coverage["Commodity"].map(MIN_ROWS).fillna(150)
    coverage["usable"] = ((coverage["rows"] >= coverage["min_rows"]) &
                          (coverage["last"] >= RECENT_REPORT_DATE))
    coverage.to_csv(COVERAGE_CSV, index=False)
    print(coverage.groupby("Commodity")["usable"].agg(["sum", "count"]).to_string())
    return coverage

def run_pipeline(force=False, force_all=False):
    if force:
        for path in [LOCAL_RAW_PARQUET, CLEAN_PARQUET, REMOVED_OUTLIERS_PARQUET, COVERAGE_CSV]:
            path.unlink(missing_ok=True)
    if force_all:
        MP_PARQUET.unlink(missing_ok=True)
    extract_madhya_pradesh()
    create_local_raw()
    clean_local_data()
    return build_coverage()
