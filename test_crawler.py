import unittest
from datetime import date

from crawler import lottery_windows, markdown, nexres_slots, slot, sports_slots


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

    def test_truncated_gym_row_does_not_count_as_a_checked_day(self):
        rows = [
            [["施設名／開始時間", 1, 1], ["18", 2, 1]],
            [["体育室A", 1, 1], ["available", 2, 1]],
            [["体育室B", 1, 1], ["booked", 1, 1]],
            [["体育室C", 1, 1], ["available", 2, 1]],
        ]
        with self.assertRaisesRegex(ValueError, "Incomplete NexRes gym row"):
            nexres_slots(rows, date(2026, 12, 5), True)

    def test_report_overview_distinguishes_unknown_from_zero(self):
        venue = {"name": "Nord", "source": "https://example.org/", "guide": "guide", "phone": "",
                 "coverage": "nexres", "dates_checked": [], "slots": [], "errors": [], "links": [],
                 "source_status": "manual_check_required"}
        checked = dict(venue, name="Süd", dates_checked=["2026-12-05"], source_status="checked")
        report = markdown({"checked_at_jst": "2026-12-05", "venues": [venue, checked]})
        self.assertIn("[Nord](https://example.org/) | – | 0 | Manuell prüfen", report)
        self.assertIn("[Süd](https://example.org/) | 0 | 1 | Belegungsplan geprüft", report)

    def test_soonest_bookable_block_ignores_open_play_and_unchecked_days(self):
        day = date(2026, 12, 5)
        venue = {"name": "Nord", "source": "https://example.org/", "guide": "guide", "phone": "",
                 "coverage": "nexres", "dates_checked": [day.isoformat()], "errors": [], "links": [],
                 "source_status": "checked", "slots": [
                     slot(day, "C", "18:00", "20:00", "available"),
                     slot(day, "B", "09:00", "11:00", "individual_session"),
                     slot(day, "C", "10:00", "12:00", "available"),
                     slot(date(2026, 12, 4), "A", "18:00", "20:00", "available")]}
        text = markdown({"start_date_jst": "2026-12-05", "checked_at_jst": "2026-12-05",
                         "days": 2, "venues": [venue]})
        self.assertIn("05.12.2026 bis 06.12.2026", text)
        summary = text.split("## Hallen im Überblick")[0]
        self.assertIn("**Badminton** am 2026-12-05 um 10:00 Uhr JST in [Nord]", summary)
        self.assertNotIn("**Volleyball**", summary)

    def test_unrecognized_nexres_mark_is_not_a_verified_observation(self):
        rows = [[["施設名／開始時間", 1, 1], ["18", 2, 1]],
                [["体育室A", 1, 1], ["available", 2, 1]],
                [["体育室B", 1, 1], ["unknown", 2, 1]],
                [["体育室C", 1, 1], ["booked", 2, 1]]]
        with self.assertRaisesRegex(ValueError, "Unknown booking status"):
            nexres_slots(rows, date(2026, 12, 5), True)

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
