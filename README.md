# India 10-Year Bond Yield Historical Data Analysis

This repository contains historical India 10-year government bond yield data,
older analysis scripts, and a small Python module for fetching daily yield
bars from TradingView.

## Current data fetcher

The `local_pipeline/` module fetches daily OHLC bars for TradingView's
`TVC:IN10Y` symbol and writes them to CSV. It currently defaults to calendar
year 2026. Data is selected and dated in India Standard Time (IST).

### Requirements

- Python 3.10 or newer
- Internet access to TradingView's data WebSocket
- `tzdata` supplies the IANA time-zone database required by `zoneinfo` on Windows

### Install and run on Windows

Run these commands from the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r local_pipeline/requirements.txt
python local_pipeline/main.py
```

By default, the fetcher writes or replaces:

```text
data/india_10y_yields_2026.csv
```

To select another year:

```powershell
python local_pipeline/main.py --year 2025
```

To choose a different output path:

```powershell
python local_pipeline/main.py --year 2025 --output .\data\india_10y_yields_2025.csv
```

Each run asks whether to add dates missing from the existing CSV or rewrite
the requested year from scratch. Update mode preserves rows already in the
file and adds only dates not present; if the file does not exist yet, it
creates it. Without `--output`, the output is always saved in this
repository's `data/` directory, even when the script is launched from a
different working directory. The CSV is written through a temporary file and
atomically replaced after a successful fetch.

### CSV columns

| Column | Meaning |
| --- | --- |
| `Date` | Trading date in `YYYY-MM-DD` format (IST) |
| `Open` | Daily opening yield, in percent |
| `High` | Highest yield for the daily bar, in percent |
| `Low` | Lowest yield for the daily bar, in percent |
| `Close` | Daily closing yield, in percent |
| `Updated_At` | Time the fetch ran, ISO-8601 with IST offset |

Rows are sorted chronologically and duplicate dates are reduced to one row.
Only dates for which TradingView has returned bars and that are past 6:00 p.m.
IST are present. The current date remains excluded through 6:00 p.m. and
becomes eligible immediately afterward. Update mode also removes any
same-day row recorded by an earlier run before the cutoff.

### Module files

- `local_pipeline/fetcher.py` opens the TradingView WebSocket, requests daily
  history, and filters bars to the requested year and the latest date past the
  6:00 p.m. IST cutoff.
- `local_pipeline/storage.py` writes the CSV using the canonical column order,
  removes dates beyond the cutoff in update mode, and atomically replaces it.
- `local_pipeline/main.py` provides the command-line interface, reports the
  output path and row count, and returns a non-zero exit status on failure.
- `local_pipeline/requirements.txt` lists the module's third-party dependencies.
- `local_pipeline/README.md` contains module-specific setup and usage details.

## Existing files and older analysis scripts

- `India 10-Year Bond Yield Historical Data.csv` is the original historical
  yield dataset. Its columns are `Date`, `Price`, `Open`, `High`, `Low`, and
  `Change %`.
- `USD_INR Historical Data.csv` is a separate historical currency dataset.
- `IND_10Y_BOND_Historical_data.py` is an older script that scrapes
  Investing.com and combines bond-yield and USD/INR data for VAR analysis. It
  uses machine-specific paths and the source may reject automated requests;
  it is not used by the current fetch module.
- `IND_10Y_BOND_YIELD.py` is an older LSTM forecasting script with a
  machine-specific input path and additional dependencies. It is not used by
  the current fetch module.

The current fetcher uses TradingView directly and has no dependency on either
older script or the original CSVs.
