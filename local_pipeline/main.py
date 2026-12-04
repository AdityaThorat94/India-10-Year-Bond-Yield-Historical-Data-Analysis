import argparse
import sys
from pathlib import Path

from fetcher import fetch_bond_yields
from storage import write_csv_atomic


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fetch India 10-year bond yield daily bars from TradingView.",
    )
    parser.add_argument("--year", type=int, default=2026)
    parser.add_argument(
        "--output",
        default="./data/india_10y_yields_2026.csv",
        help="Destination CSV path.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        bars = fetch_bond_yields(args.year)
        output = write_csv_atomic(bars, args.output)
        print(f"Wrote {len(bars)} bars for {args.year} to {Path(output).resolve()}")
        return 0
    except Exception as error:
        print(f"Fetch failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
