import argparse
import sys
from pathlib import Path

from fetcher import fetch_bond_yields, latest_complete_date
from storage import update_csv_missing, write_csv_atomic


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fetch India 10-year bond yield daily bars from TradingView.",
    )
    parser.add_argument("--year", type=int, default=2026)
    parser.add_argument(
        "--output",
        help="Destination CSV path (default: <project>/data/india_10y_yields_<year>.csv).",
    )
    parser.add_argument(
        "--update-only",
        action="store_true",
        help="Update the existing CSV without prompting or rewriting the year.",
    )
    return parser.parse_args()


def prompt_update_mode() -> bool:
    while True:
        choice = input(
            "Choose how to save data:\n"
            "  1. Update existing file with missing dates\n"
            "  2. Rewrite the whole year\n"
            "Enter 1 or 2: "
        ).strip()
        if choice == "1":
            return True
        if choice == "2":
            return False
        print("Please enter 1 or 2.")


def main() -> int:
    args = parse_args()
    try:
        update_existing = args.update_only or prompt_update_mode()
        bars = fetch_bond_yields(args.year)
        output_path = args.output or str(
            PROJECT_ROOT / "data" / f"india_10y_yields_{args.year}.csv"
        )
        if update_existing:
            output, added, total = update_csv_missing(
                bars,
                output_path,
                max_date=latest_complete_date(),
            )
            print(
                f"Added {added} missing bars for {args.year}; "
                f"{total} bars total in {Path(output).resolve()}"
            )
            print(f"[CSV_SYNC] added={added} total={total} output={Path(output).resolve()}")
        else:
            output = write_csv_atomic(bars, output_path)
            print(
                f"Rewrote {len(bars)} bars for {args.year} to "
                f"{Path(output).resolve()}"
            )
        return 0
    except Exception as error:
        print(f"Fetch failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
