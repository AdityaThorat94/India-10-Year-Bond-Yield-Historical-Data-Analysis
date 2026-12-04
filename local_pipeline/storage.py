import csv
import os
from pathlib import Path
from typing import Iterable, Mapping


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
