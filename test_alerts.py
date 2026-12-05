import unittest

from alerts import update_state


class AvailabilityChangeTests(unittest.TestCase):
    def test_only_a_known_date_can_have_a_newly_reopened_slot(self):
        venue = {"venue": "kitayamata", "dates_checked": ["2026-12-05"], "slots": []}
        report = {"checked_at_jst": "2026-12-05T09:07:00+09:00", "venues": [venue]}
        state, openings = update_state(report, {})
        self.assertFalse(openings)
        entry = {"date": "2026-12-05", "start": "18:00", "end": "21:00",
                 "unit": "体育室1", "sport": "badminton", "status": "available"}
        venue["slots"] = [entry]
        updated, openings = update_state(report, state)
        self.assertEqual(openings, [(venue, entry)])
        self.assertFalse(update_state(report, updated)[1])
        self.assertFalse(update_state(report, {})[1])

        venue["dates_checked"] = []
        venue["slots"] = []
        after_failed_scan, openings = update_state(report, updated)
        self.assertEqual(after_failed_scan, updated)
        self.assertFalse(openings)

        venue["dates_checked"] = ["2026-12-05"]
        closed, openings = update_state(report, after_failed_scan)
        self.assertFalse(openings)
        venue["slots"] = [entry]
        self.assertEqual(update_state(report, closed)[1], [(venue, entry)])

    def test_general_individual_use_does_not_trigger_an_alert(self):
        venue = {"venue": "tsuzuki", "dates_checked": ["2026-12-05"], "slots": [
            {"date": "2026-12-05", "status": "individual_session"},
        ]}
        report = {"checked_at_jst": "2026-12-05T09:07:00+09:00", "venues": [venue]}
        _, openings = update_state(report, {"tsuzuki": {"2026-12-05": []}})
        self.assertFalse(openings)
