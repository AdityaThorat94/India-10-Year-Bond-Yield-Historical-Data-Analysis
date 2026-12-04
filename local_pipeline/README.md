# India 10Y Yield Fetch Module

Fetches daily `TVC:IN10Y` OHLC bond yield bars from TradingView and writes them
to a CSV.

## Setup

From the repository root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r local_pipeline/requirements.txt
python local_pipeline/main.py --year 2026
```

The default output is:

`./data/india_10y_yields_2026.csv`

CSV columns:

`Date,Open,High,Low,Close,Updated_At`
