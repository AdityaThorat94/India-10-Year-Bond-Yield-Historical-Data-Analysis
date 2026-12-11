import csv
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from main import prompt_update_mode
from storage import update_csv_missing, write_csv_atomic


def bar(date: str, close: str) -> dict[str, str]:
    return {
        "Date": date,
        "Open": close,
        "High": close,
        "Low": close,
        "Close": close,
        "Updated_At": "2026-12-09T12:00:00+05:30",
    }


class UpdateCsvMissingTests(unittest.TestCase):
    def test_prompts_again_after_invalid_choice(self) -> None:
        with patch("builtins.input", side_effect=["invalid", "1"]):
            self.assertTrue(prompt_update_mode())

    def test_rewrite_choice_disables_update_mode(self) -> None:
        with patch("builtins.input", return_value="2"):
            self.assertFalse(prompt_update_mode())

    def test_adds_only_missing_dates_and_preserves_existing_rows(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "yields.csv"
            write_csv_atomic([bar("2026-01-02", "6.5")], output)

            path, added, total = update_csv_missing(
                [bar("2026-01-02", "6.6"), bar("2026-01-01", "6.4")],
                output,
            )

            self.assertEqual(path, output)
            self.assertEqual((added, total), (1, 2))
            with output.open(newline="", encoding="utf-8") as csv_file:
                rows = list(csv.DictReader(csv_file))
            self.assertEqual([row["Date"] for row in rows], [
                "2026-01-01",
                "2026-01-02",
            ])
            self.assertEqual(rows[1]["Close"], "6.5")

    def test_existing_duplicate_dates_keep_last_row(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "yields.csv"
            write_csv_atomic(
                [bar("2026-01-02", "6.4"), bar("2026-01-02", "6.5")],
                output,
            )

            _, added, total = update_csv_missing([bar("2026-01-02", "6.6")], output)

            self.assertEqual((added, total), (0, 1))
            with output.open(newline="", encoding="utf-8") as csv_file:
                rows = list(csv.DictReader(csv_file))
            self.assertEqual(rows[0]["Close"], "6.5")

    def test_removes_existing_and_incoming_rows_after_cutoff_date(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "yields.csv"
            write_csv_atomic(
                [bar("2026-01-01", "6.4"), bar("2026-01-02", "6.5")],
                output,
            )

            _, added, total = update_csv_missing(
                [bar("2026-01-02", "6.6")],
                output,
                max_date=date(2026, 1, 1),
            )

            self.assertEqual((added, total), (0, 1))
            with output.open(newline="", encoding="utf-8") as csv_file:
                rows = list(csv.DictReader(csv_file))
            self.assertEqual([row["Date"] for row in rows], ["2026-01-01"])

    def test_creates_file_when_updating_a_missing_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "new" / "yields.csv"

            _, added, total = update_csv_missing([bar("2026-01-01", "6.4")], output)

            self.assertEqual((added, total), (1, 1))
            self.assertTrue(output.is_file())


if __name__ == "__main__":
    unittest.main()
