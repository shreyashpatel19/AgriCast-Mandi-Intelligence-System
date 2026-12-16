# Data dictionary

The current pipeline expects the following source fields. Exact source spelling should be checked against the downloaded file before a full rebuild.

| Field | Meaning |
|---|---|
| `Arrival_Date` | Date the commodity arrived/reported at the mandi |
| `State` | Indian state |
| `District` | District containing the mandi |
| `Market` | Mandi/market name |
| `Commodity` | Reported agricultural commodity |
| `Variety` | Commodity variety, where supplied |
| `Grade` | Commodity grade, where supplied |
| `Min_Price` | Reported minimum wholesale price |
| `Max_Price` | Reported maximum wholesale price |
| `Modal_Price` | Reported modal wholesale price |

AgriCast expresses prices in rupees per quintal. The cleaning pipeline standardises date, commodity and market fields, filters the configured geography/crops, handles invalid price values, removes duplicate observations and aggregates to a daily market-level record. Consult `src/config.py` and `src/data_pipeline.py` for the exact configured rules.
