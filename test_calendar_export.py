import copy
import json
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from calendar_export import JST, calendar_text, export, fold, escape_text


class CalendarExportTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2027, 1, 4, 17, 30, tzinfo=JST)
        self.venue = {"venue": "tsuzuki-sports", "name": "都筑スポーツセンター",
                      "source": "https://example.invalid/court",
                      "booking_url": "https://example.invalid/book",
                      "source_status": "checked", "dates_checked": ["2027-01-04"],
                      "errors": [], "slots": [
                          {"date": "2027-01-04", "start": "18:00", "end": "20:00",
                           "unit": "体育室1", "sport": "badminton", "status": "available"}]}
        self.report = {"checked_at_jst": self.now.isoformat(), "venues": [self.venue]}

    def render(self):
        return calendar_text(self.report, self.now).replace("\r\n ", "")

    def test_tentative_utc_no_attendees(self):
        text = self.render()
        self.assertIn("DTSTART:20270104T090000Z", text)
        self.assertIn("DTEND:20270104T110000Z", text)
        self.assertIn("STATUS:TENTATIVE", text)
        self.assertIn("TRANSP:TRANSPARENT", text)
        self.assertIn("nicht gebucht", text)
        self.assertNotIn("ATTENDEE:", text)
        self.assertNotIn("VALARM", text)

    def test_duplicate_sports_one_event_stable_uid(self):
        original = self.render()
        second = dict(self.venue["slots"][0], sport="volleyball")
        self.venue["slots"] += [second, second]
        new = self.render()
        self.assertEqual(new.count("BEGIN:VEVENT"), 1)
        self.assertIn("Badminton / Volleyball", new)
        def uid(text):
            return next(line for line in text.splitlines() if line.startswith("UID:"))
        self.assertEqual(uid(original), uid(new))

    def test_unknown_and_manual_sources_never_export(self):
        for status in ("manual_check_required", "error", "unknown"):
            with self.subTest(status=status):
                self.venue["source_status"] = status
                self.assertNotIn("BEGIN:VEVENT", self.render())

    def test_only_confirmed_checked_days_without_relevant_errors(self):
        self.venue["dates_checked"] = []
        self.assertNotIn("BEGIN:VEVENT", self.render())
        self.venue["dates_checked"] = ["2027-01-04"]
        self.venue["errors"] = [{"date": "2027-01-04", "message": "partial"}]
        self.assertNotIn("BEGIN:VEVENT", self.render())
        self.venue["errors"] = [{"date": "2027-01-05", "message": "partial"}]
        self.assertIn("BEGIN:VEVENT", self.render())
        self.venue["errors"] = [{"message": "no source"}]
        self.assertNotIn("BEGIN:VEVENT", self.render())

    def test_not_available_or_already_started_or_weekday_before_18(self):
        slot = self.venue["slots"][0]
        slot["status"] = "individual_session"
        self.assertNotIn("BEGIN:VEVENT", self.render())
        slot["status"] = "available"
        slot["start"] = "17:00"
        self.assertNotIn("BEGIN:VEVENT", self.render())
        slot["start"] = "18:00"
        self.now += timedelta(minutes=30)
        self.assertNotIn("BEGIN:VEVENT", self.render())

    def test_stale_naive_and_future_reports_fail_closed(self):
        for stamp in ((self.now - timedelta(minutes=121)).isoformat(),
                      (self.now + timedelta(seconds=1)).isoformat(),
                      self.now.replace(tzinfo=None).isoformat()):
            self.report["checked_at_jst"] = stamp
            with self.assertRaises(ValueError):
                self.render()

    def test_no_injection_and_utf8_line_folding(self):
        self.venue["name"] = "体育室" * 40 + "\nBEGIN:VEVENT;コート,1"
        text = calendar_text(self.report, self.now)
        self.assertTrue(all(len(line.encode("utf-8")) <= 75 for line in text.split("\r\n")))
        self.assertEqual(text.count("\r\nBEGIN:VEVENT\r\n"), 1)
        self.assertIn("\\nBEGIN:VEVENT\\;コート\\,1", text.replace("\r\n ", ""))
        self.assertEqual(escape_text("a\\b,;\r\nc"), "a\\\\b\\,\\;\\nc")
        self.assertEqual(fold("界" * 50).replace("\r\n ", ""), "界" * 50)

    def test_unsafe_url_and_bad_interval_fail_closed(self):
        self.venue["booking_url"] = "https://example.invalid/\nATTENDEE:bad"
        with self.assertRaises(ValueError):
            self.render()
        self.venue["booking_url"] = "https://example.invalid/book"
        self.venue["slots"][0]["end"] = "17:30"
        with self.assertRaises(ValueError):
            self.render()

    def test_conflicting_duplicate_venue_fails_closed(self):
        other = copy.deepcopy(self.venue)
        other["booking_url"] = "https://example.invalid/other"
        self.report["venues"].append(other)
        with self.assertRaises(ValueError):
            self.render()

    def test_export_preserves_previous_file_on_invalid_report(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "input.json"
            out = Path(directory) / "output.ics"
            report.write_text(json.dumps(self.report), encoding="utf-8")
            export(report, out, self.now)
            before = out.read_bytes()
            self.assertIn(b"BEGIN:VEVENT\r\n", before)
            self.report["checked_at_jst"] = (self.now - timedelta(days=1)).isoformat()
            report.write_text(json.dumps(self.report), encoding="utf-8")
            with self.assertRaises(ValueError):
                export(report, out, self.now)
            self.assertEqual(out.read_bytes(), before)
            self.assertEqual(set(Path(directory).iterdir()), {report, out})


if __name__ == "__main__":
    unittest.main()
