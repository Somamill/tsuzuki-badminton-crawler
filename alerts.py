"""Detect newly available court slots from successive successful observations."""

import argparse
import json
from pathlib import Path

FIELDS = ("start", "end", "unit", "sport")
SPORT_NAMES = {"badminton": "Badminton", "volleyball": "Volleyball"}


def update_state(report, previous):
    today = report["checked_at_jst"][:10]
    state = {venue: {day: slots for day, slots in days.items() if day >= today}
             for venue, days in previous.items()}
    openings = []
    for venue in report["venues"]:
        if not venue["dates_checked"]:
            continue
        calendar = state.setdefault(venue["venue"], {})
        by_day = {day: {} for day in venue["dates_checked"]}
        for entry in venue["slots"]:
            day = entry["date"]
            if day in by_day and entry["status"] == "available":
                key = tuple(entry[field] for field in FIELDS)
                by_day[day][key] = entry
        for day, slots in by_day.items():
            if day in calendar:
                old_slots = {tuple(entry) for entry in calendar[day]}
                for key in sorted(slots.keys() - old_slots):
                    openings.append((venue, slots[key]))
            calendar[day] = sorted(slots)
    return state, openings


def render(openings, run_id, run_url):
    lines = [f"<!-- tsuzuki-court-alert:{run_id} -->", "## Neu freigewordene Hallenzeiten", ""]
    for venue, slot in openings:
        label = SPORT_NAMES[slot["sport"]]
        booking = venue.get("booking_url") or venue["source"]
        lines.append(f"- {slot['date']}, {slot['start']}–{slot['end']} JST · {label} · "
                     f"{venue['name']} · {slot['unit']} · [Buchungsportal]({booking})")
    lines += ["", f"[Scanbericht]({run_url})", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("state", type=Path)
    parser.add_argument("message", type=Path)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--run-url", required=True)
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    previous = json.loads(args.state.read_text(encoding="utf-8")) if args.state.is_file() else {}
    state, openings = update_state(report, previous)
    args.message.unlink(missing_ok=True)
    if openings:
        args.message.write_text(render(openings, args.run_id, args.run_url), encoding="utf-8")
    args.state.parent.mkdir(parents=True, exist_ok=True)
    args.state.write_text(json.dumps(state, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(openings)} newly available slots")


if __name__ == "__main__":
    main()
