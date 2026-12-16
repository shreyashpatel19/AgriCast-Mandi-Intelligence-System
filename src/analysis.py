import pandas as pd

def seasonal_index(data, crop):
    subset = data[data["Commodity"].eq(crop)]
    monthly = (subset.groupby([
        subset["Arrival_Date"].dt.year.rename("Year"),
        subset["Arrival_Date"].dt.month.rename("Month")
    ])["Modal_Price"].mean().reset_index())
    monthly = monthly[monthly.groupby("Year")["Month"].transform("nunique") >= 8].copy()
    if monthly.empty:
        return pd.Series(dtype=float), 0
    monthly["index"] = monthly["Modal_Price"] / monthly.groupby("Year")["Modal_Price"].transform("mean") * 100
    return monthly.groupby("Month")["index"].mean().reindex(range(1, 13)), int(monthly["Year"].nunique())

def historical_four_week_changes(weekly, crop, district, month):
    if weekly.empty:
        return pd.DataFrame()
    subset = weekly[
        weekly["Commodity"].eq(crop) &
        weekly["District"].eq(district) &
        weekly["week"].dt.month.eq(month)
    ].dropna(subset=["price", "target_4"]).copy()
    if subset.empty:
        return pd.DataFrame()
    subset["Year"] = subset["week"].dt.year
    subset["change"] = (subset["target_4"] / subset["price"] - 1) * 100
    result = subset.groupby("Year")["change"].agg(change="median", weeks="size")
    return result[result["weeks"] >= 2]
