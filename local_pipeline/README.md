# India 10Y Yield Fetch Module

Fetches daily OHLC bars for TradingView's `TVC:IN10Y` India 10-year
government bond yield symbol and writes them to a CSV. The default requested
calendar year is 2026. Timestamps are interpreted in `Asia/Kolkata` (IST).
Today's daily bar is recorded only after 6:00 p.m. IST. At or before that
time, today's date is excluded, and update mode removes a same-day row that
may have been written by an earlier run.

## Requirements and setup

Python 3.10 or newer and internet access to TradingView are required. From the
repository root, create a virtual environment and install the dependency:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r local_pipeline/requirements.txt
```

## Run

Fetch the available bars for 2026:

```powershell
python local_pipeline/main.py
```

Specify a different year and output path:

```powershell
python local_pipeline/main.py --year 2025 --output .\data\india_10y_yields_2025.csv
```

Each run asks whether to add dates missing from the existing CSV or rewrite the
requested year from scratch. Update mode preserves eligible rows already in
the file and adds only dates not present; dates beyond the 6:00 p.m. IST
cutoff are removed. If the file does not exist yet, update mode creates it.
Without `--output`, the CSV is saved under the repository's `data/` directory,
regardless of the current working directory.

Arguments:

- `--year`: calendar year to fetch (default: `2026`).
- `--output`: destination CSV (default:
  `<repository>/data/india_10y_yields_<year>.csv`).

The output directory is created automatically. TradingView returns only
available trading bars, so the current year's CSV ends at the latest available
session past the 6:00 p.m. IST cutoff. Dates are sorted ascending and duplicate
dates are reduced to one row.
A successful run prints the number of added or rewritten bars and resolved
output path. A failure prints an error to stderr and exits with status 1.

## CSV format

The CSV columns are written in this order:

| Column | Meaning |
| --- | --- |
| `Date` | Trading date in `YYYY-MM-DD` format (IST) |
| `Open` | Daily opening yield, in percent |
| `High` | Daily high yield, in percent |
| `Low` | Daily low yield, in percent |
| `Close` | Daily closing yield, in percent |
| `Updated_At` | Fetch time as ISO-8601 with IST offset |

## Implementation

- `fetcher.py` connects to TradingView's data WebSocket, requests daily
  `TVC:IN10Y` bars, converts timestamps to IST, filters to the requested year
  and latest date past 6:00 p.m. IST, then sorts and deduplicates the results.
- `storage.py` writes columns in the documented order using a temporary file
  followed by atomic replacement and removes dates beyond the cutoff in update
  mode.
- `main.py` parses the command-line arguments and coordinates fetching and
  writing.
- `requirements.txt` contains the Python WebSocket client and Windows IANA
  time-zone database dependencies.

The older Investing.com scraper and forecasting scripts in the repository are
separate and are not called by this module.
