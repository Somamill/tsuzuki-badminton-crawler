"""Export fresh, observed court options as a local, tentative iCalendar file."""

import argparse
import hashlib
import json
import os
import tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

JST = ZoneInfo("Asia/Tokyo")
SPORTS = {"badminton": "Badminton", "volleyball": "Volleyball"}


def escape_text(value):
    """RFC 5545 TEXT fields, including embedded newlines and separators."""
    return (value.replace("\\", "\\\\").replace("\r\n", "\n")
            .replace("\r", "\n").replace("\n", "\\n")
            .replace(";", "\\;").replace(",", "\\,"))


def fold(line):
    """Fold at 75 octets without splitting UTF-8 code points."""
    pieces = []
    current = ""
    for char in line:
        if len((current + char).encode("utf-8")) > 75:
            pieces.append(current)
            current = " "
        current += char
    pieces.append(current)
    return "\r\n".join(pieces)


def utc(value):
    return value.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def safe_url(raw):
    if not isinstance(raw, str) or any(ch.isspace() or ord(ch) < 32 for ch in raw):
        raise ValueError("Invalid source URL")
    parsed = urlsplit(raw)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Source URL must be a public HTTPS address")
    return raw


def iso_day(raw):
    parsed = date.fromisoformat(raw)
    if parsed.isoformat() != raw:
        raise ValueError("Expected ISO calendar date")
    return parsed


def slot_time(day, raw):
    parsed = datetime.strptime(raw, "%H:%M").time()
    if parsed.strftime("%H:%M") != raw:
        raise ValueError("Expected HH:MM slot time")
    return datetime.combine(day, parsed, tzinfo=JST)


def calendar_text(report, now, max_age_minutes=120):
    """Pure fixture-friendly calendar export. No provider or calendar access."""
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("Export time must include timezone")
    if (isinstance(max_age_minutes, bool) or not isinstance(max_age_minutes, int)
            or not 1 <= max_age_minutes <= 1440):
        raise ValueError("Max age must be between 1 and 1440 minutes")
    observed = datetime.fromisoformat(report["checked_at_jst"])
    if observed.tzinfo is None or observed.utcoffset() is None:
        raise ValueError("Observation time must include timezone")
    if observed.utcoffset() != timedelta(hours=9):
        raise ValueError("Report timestamp must be JST")
    if observed > now or now - observed > timedelta(minutes=max_age_minutes):
        raise ValueError("Availability report is stale or future-dated; scan again")
    candidates = {}
    for venue in report["venues"]:
        # No claim when the operator refused access, the scan failed, or a
        # source-level error makes the observation untrustworthy.
        if venue.get("source_status") != "checked" or not venue.get("dates_checked"):
            continue
        errors = venue.get("errors", [])
        if any(not item.get("date") for item in errors):
            continue
        failed_days = {item["date"] for item in errors}
        checked = set(venue["dates_checked"]) - failed_days
        if not checked:
            continue
        for slot in venue["slots"]:
            if slot.get("status") != "available" or slot.get("date") not in checked:
                continue
            day = iso_day(slot["date"])
            start = slot_time(day, slot["start"])
            end = slot_time(day, slot["end"])
            if end <= start:
                raise ValueError("Court slot must end after its start")
            if start <= now:
                continue
            if day.weekday() < 5 and start.hour < 18:
                continue
            sport = slot["sport"]
            if sport not in SPORTS:
                raise ValueError("Unrecognized sport")
            unit, venue_id, name = slot["unit"], venue["venue"], venue["name"]
            if not all(isinstance(item, str) and item.strip()
                       for item in (venue_id, name, unit)):
                raise ValueError("Missing court identity")
            booking = safe_url(venue.get("booking_url") or venue["source"])
            source = safe_url(venue["source"])
            key = (venue_id, day.isoformat(), slot["start"], slot["end"], unit)
            record = candidates.setdefault(key, {
                "start": start, "end": end, "sports": set(), "name": name,
                "unit": unit, "booking": booking, "source": source,
            })
            if (record["name"], record["booking"], record["source"]) != (name, booking, source):
                raise ValueError("Conflicting source for the same court")
            record["sports"].add(sport)

    lines = ["BEGIN:VCALENDAR", "VERSION:2.0",
             "PRODID:-//Tsuzuki Court Options//Local Tentative Export//DE",
             "CALSCALE:GREGORIAN", "METHOD:PUBLISH"]
    for key, record in sorted(candidates.items(), key=lambda item: (
            item[1]["start"], item[0])):
        uid = hashlib.sha256(json.dumps(key, ensure_ascii=False, separators=(",", ":"))
                             .encode("utf-8")).hexdigest() + "@tsuzuki-court-options.local"
        labels = " / ".join(SPORTS[sport] for sport in sorted(record["sports"]))
        summary = f"Option: {labels} (nicht gebucht)"
        description = (
            "Nur eine beobachtete Hallenzeit. Keine Reservierung; vor Buchung beim Betreiber prüfen.\n"
            f"Beobachtungsbericht: {observed.isoformat()}\n"
            f"Quelle: {record['source']}\nBuchungsportal: {record['booking']}"
        )
        lines += ["BEGIN:VEVENT", f"UID:{uid}", f"DTSTAMP:{utc(observed)}",
                  f"DTSTART:{utc(record['start'])}", f"DTEND:{utc(record['end'])}",
                  "STATUS:TENTATIVE", "TRANSP:TRANSPARENT",
                  f"SUMMARY:{escape_text(summary)}",
                  f"LOCATION:{escape_text(record['name'] + ' / ' + record['unit'])}",
                  f"DESCRIPTION:{escape_text(description)}",
                  f"URL:{record['booking']}", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(fold(line) for line in lines) + "\r\n"


def export(report_path, output_path, now, max_age_minutes=120):
    """Write only a complete successful snapshot; never alter a calendar."""
    report = json.loads(report_path.read_text(encoding="utf-8"))
    payload = calendar_text(report, now, max_age_minutes).encode("utf-8")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(dir=output_path.parent, delete=False) as stream:
            temp = Path(stream.name)
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, output_path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--max-age-minutes", type=int, default=120)
    args = parser.parse_args()
    try:
        if args.report.resolve() == args.output.resolve():
            raise ValueError("Input and output must be separate files")
        export(args.report, args.output, datetime.now(JST), args.max_age_minutes)
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.error(str(error))
    print(f"Tentative calendar snapshot: {args.output}; no bookings made.")


if __name__ == "__main__":
    main()
