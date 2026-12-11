import csv
import os
from datetime import date
from pathlib import Path
from typing import Any, Iterable, Mapping


COLUMNS = ["Date", "Open", "High", "Low", "Close", "Updated_At"]


def write_csv_atomic(
    bars: Iterable[Mapping[str, object]],
    output: str | os.PathLike[str],
) -> Path:
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = output_path.with_suffix(output_path.suffix + ".tmp")

    with temporary_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(bars)

    os.replace(temporary_path, output_path)
    return output_path


def update_csv_missing(
    bars: Iterable[Mapping[str, object]],
    output: str | os.PathLike[str],
    max_date: date | None = None,
) -> tuple[Path, int, int]:
    output_path = Path(output)
    existing: dict[str, dict[str, Any]] = {}

    if output_path.exists():
        with output_path.open("r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            if (
                reader.fieldnames is None
                or not set(COLUMNS).issubset(reader.fieldnames)
            ):
                raise ValueError(
                    f"{output_path} does not contain the expected CSV columns"
                )
            for row in reader:
                row_date = row["Date"]
                if not row_date:
                    raise ValueError(f"{output_path} contains a row without a Date")
                parsed_date = date.fromisoformat(row_date)
                if max_date is not None and parsed_date > max_date:
                    continue
                existing[row_date] = {column: row[column] for column in COLUMNS}

    existing_dates = set(existing)
    added_dates: set[str] = set()
    for bar in bars:
        bar_date = str(bar["Date"])
        parsed_date = date.fromisoformat(bar_date)
        if max_date is not None and parsed_date > max_date:
            continue
        if bar_date not in existing_dates:
            added_dates.add(bar_date)
            existing[bar_date] = {column: bar[column] for column in COLUMNS}

    ordered = [existing[date] for date in sorted(existing)]
    return write_csv_atomic(ordered, output_path), len(added_dates), len(ordered)
