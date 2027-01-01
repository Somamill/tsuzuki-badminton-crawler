import unittest
from datetime import date, datetime

from crawler import JST, future_slots, lottery_windows, nexres_slots, slot, sports_slots


class CourtAvailabilityTests(unittest.TestCase):
    def test_start_time_filter(self):
        friday = date(2026, 12, 4)
        saturday = date(2026, 12, 5)
        self.assertIsNone(slot(friday, "Court", "17:00", "19:00", "available"))
        self.assertIsNotNone(slot(friday, "Court", "18:00", "21:00", "available", "volleyball"))
        self.assertIsNotNone(slot(saturday, "Court", "09:00", "12:00", "available"))

    def test_merged_booking_blocks_and_whole_gym(self):
        rows = [
            [["施設名／開始時間", 1, 1], ["17", 2, 1], ["18", 2, 1], ["19", 2, 1]],
            [["体育室A", 1, 1], ["individual_session", 2, 3], ["available", 4, 1]],
            [["体育室B", 1, 1], ["available", 4, 1]],
            [["体育室C", 1, 1], ["booked", 4, 1]],
        ]
        courts, slots = nexres_slots(rows, date(2026, 12, 5), True)
        self.assertEqual(courts, ["体育室A", "体育室B", "体育室C"])
        self.assertEqual([x["unit"] for x in slots if x["status"] == "individual_session"], courts)
        self.assertFalse(any(x["sport"] == "volleyball" for x in slots))
        rows[3][1][0] = "available"
        _, slots = nexres_slots(rows, date(2026, 12, 4), True)
        self.assertEqual({x["start"] for x in slots}, {"18:00"})
        self.assertEqual([x["unit"] for x in slots if x["sport"] == "volleyball"], ["体育室全面"])

    def test_started_slot_is_not_available_at_seconds_precision(self):
        day = date(2026, 12, 5)
        entries = [slot(day, "A", "18:00", "19:00", "available"),
                   slot(day, "B", "19:00", "21:00", "available")]
        self.assertEqual(future_slots(entries, datetime(2026, 12, 5, 18, 0, 0, tzinfo=JST)), entries)
        self.assertEqual(future_slots(entries, datetime(2026, 12, 5, 18, 0, 1, tzinfo=JST)), entries[1:])
        self.assertEqual(future_slots(entries, datetime(2026, 12, 6, 0, 0, tzinfo=JST)), [])

    def test_main_filters_using_completion_time(self):
        import json
        import tempfile
        from pathlib import Path
        from unittest.mock import Mock, patch
        from crawler import main

        day = date(2026, 12, 5)
        start = datetime(2026, 12, 5, 17, 59, 0, tzinfo=JST)
        end = datetime(2026, 12, 5, 18, 1, 0, tzinfo=JST)
        venue = {"venue": "kitayamata", "name": "Synthetic", "coverage": "nexres",
                 "source": "https://example.invalid", "guide": "", "phone": "",
                 "source_status": "checked", "dates_checked": [day.isoformat()],
                 "slots": [slot(day, "A", "18:00", "19:00", "available"),
                           slot(day, "B", "19:00", "21:00", "available")],
                 "links": [], "errors": []}
        with tempfile.TemporaryDirectory() as folder, \
                patch("sys.argv", ["crawler", "--venue", "kitayamata", "--output", folder]), \
                patch("crawler.datetime", wraps=datetime) as clock, \
                patch("playwright.sync_api.sync_playwright") as browser_factory, \
                patch("crawler.scan", return_value=venue):
            clock.now.side_effect = [start, end]
            browser_factory.return_value.__enter__.return_value = Mock()
            self.assertEqual(main(), 0)
            report = json.loads((Path(folder) / "availability.json").read_text())
            self.assertEqual(report["checked_at_jst"], end.isoformat())
            self.assertEqual([x["start"] for x in report["venues"][0]["slots"]], ["19:00"])

    def test_lottery_targets_two_months_ahead_across_year_end(self):
        association, district, sports = lottery_windows(date(2026, 12, 5))
        self.assertEqual({entry["target_month"] for entry in (association, district, sports)}, {"2027-02"})
        self.assertEqual((association["opens"], association["closes"]), ("2026-12-01", "2026-12-10"))
        self.assertEqual((sports["opens"], sports["closes"]), ("2026-12-15", "2026-12-31"))

    def test_sports_table_excludes_other_rooms_and_stale_days(self):
        items = ["12月5日（土）の空き状況", [
            ["室場／区分", "早朝7:00-9:00", "F19:00-21:00"],
            ["第1体育室（半面）", "○", "×"],
            ["第1体育室（半面）", "×", "〇"],
            ["第2体育室", "×", "×"],
            ["第3体育室", "○", "〇"],
        ]]
        _, slots = sports_slots(items, date(2026, 12, 5), 2)
        self.assertEqual({x["start"] for x in slots}, {"07:00", "19:00"})
        self.assertEqual({x["sport"] for x in slots}, {"badminton", "volleyball"})
        self.assertEqual(len(slots), 4)
        with self.assertRaisesRegex(ValueError, "dated today or tomorrow"):
            sports_slots(items, date(2026, 12, 7), 2)


if __name__ == "__main__":
    unittest.main()
