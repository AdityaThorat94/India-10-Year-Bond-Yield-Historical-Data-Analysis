import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

from fetcher import latest_complete_date


IST = ZoneInfo("Asia/Kolkata")


class FetchCutoffTests(unittest.TestCase):
    def test_today_is_not_fetchable_before_6_pm_ist(self) -> None:
        now = datetime(2026, 12, 11, 17, 59, 59, tzinfo=IST)

        self.assertEqual(latest_complete_date(now).isoformat(), "2026-12-10")

    def test_today_is_not_fetchable_at_6_pm_ist(self) -> None:
        now = datetime(2026, 12, 11, 18, 0, 0, tzinfo=IST)

        self.assertEqual(latest_complete_date(now).isoformat(), "2026-12-10")

    def test_today_is_fetchable_after_6_pm_ist(self) -> None:
        now = datetime(2026, 12, 11, 18, 0, 1, tzinfo=IST)

        self.assertEqual(latest_complete_date(now).isoformat(), "2026-12-11")

    def test_naive_datetime_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "timezone"):
            latest_complete_date(datetime(2026, 12, 11, 17, 0))


if __name__ == "__main__":
    unittest.main()
