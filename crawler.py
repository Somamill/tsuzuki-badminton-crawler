"""Report public badminton and volleyball court availability in Tsuzuki-ku."""
import argparse
import json
import re
from calendar import monthrange
from datetime import date, datetime, timedelta
from pathlib import Path
from time import sleep
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import urlopen
from urllib.robotparser import RobotFileParser
from zoneinfo import ZoneInfo

JST = ZoneInfo("Asia/Tokyo")
AGENT = "TsuzukiCourtCrawler"
NEXRES = "/nexres/KR/KSR0100/index.php?mokuteki="
KORYU = "https://www.tsuzuki-koryu.org/"
SPORT = "https://yokohama-sport.jp/tsuzuki-sc-ysa/"
POOL = "https://yokohama-sport.jp/waterarena/"
CITY = "https://www.shisetsu.city.yokohama.lg.jp/user/Home"
BOOKING_PAGES = {
    "kitayamata": "https://portal.tsuzukikoryu-nexres.com/",
    "nakamachidai": "https://portal.tsuzukikoryu-nexres.com/",
    "nakagawa-nishi": "https://portal.tsuzukikoryu-nexres.com/",
    "tsuzuki": "https://portal.tsuzukicenter-nexres.com/",
    "tsuzuki-sports": CITY,
    "international-pool": CITY,
}
NAMES = {"badminton": "Badminton", "volleyball": "Volleyball"}
NOTICE_PAGES = {
    "kitayamata": KORYU + "kitayamata/",
    "nakamachidai": KORYU + "nakamachidai/",
    "nakagawa-nishi": KORYU + "nakagawanishi/",
    "tsuzuki": "https://www.yokohamashakyo.jp/tsuzuki-c/",
}
NOTICE_PATTERN = r"抽選|予約|一般開放|個人利用|休館|体育室|利用中止"


class ManualSource(Exception):
    """The automated request is excluded or robots rules could not be read."""


# Volleyball in a subdivided district gym is shown only when every section is free.
VENUES = {
    "kitayamata": ("北山田地区センター", "nexres", "https://tsuzukikoryu-nexres.com" + NEXRES + "03",
                   KORYU + "kitayamata/use_guide/", "045-593-8200", True),
    "nakamachidai": ("仲町台地区センター", "nexres", "https://tsuzukikoryu-nexres.com" + NEXRES + "02",
                    KORYU + "nakamachidai/use_guide/", "045-943-9191", True),
    "nakagawa-nishi": ("中川西地区センター", "nexres", "https://tsuzukikoryu-nexres.com" + NEXRES + "01",
                       KORYU + "nakagawanishi/use_guide/", "045-912-6973", True),
    "tsuzuki": ("都筑地区センター", "nexres", "https://tsuzukicenter-nexres.com" + NEXRES + "01",
                "https://www.yokohamashakyo.jp/tsuzuki-c/floor/", "045-941-8380", True),
    "higashiyamada": ("東山田スポーツ会館", "notices", KORYU + "higashiyamatasp/",
                     KORYU + "higashiyamatasp/use_guide/", "045-593-4682", True),
    "okuma": ("大熊スポーツ会館", "notices", KORYU + "okumasp/",
              KORYU + "okumasp/use_guide/", "045-941-9880", True),
    "tsuzuki-sports": ("都筑スポーツセンター", "sports", SPORT + "pickup/5380/",
                       SPORT + "userguide/", "045-941-2997", True),
    "international-pool": ("横浜国際プール サブアリーナ", "pool", POOL + "subarena/",
                           POOL + "personal/", "045-592-0453", True),
}

GRID_SCRIPT = r"""() => {
    const table = document.querySelector('table.table_result.pc[summary="検索結果"]');
    return [...(table?.rows || [])].map((row, i) => [...row.cells].map((cell, j) => {
        const text = cell.textContent.trim();
        let value = 'unknown';
        if (!i || !j) value = text.replace(/\s+/g, ' ');
        else if (/個人利用|一般開放/.test(text)) value = 'individual_session';
        else if (/使用不可|休館|利用中止/.test(text)) value = 'closed';
        else if (cell.classList.contains('vacant') && /^[〇○◯]$/.test(text)) value = 'available';
        else if (/^[－―—×✕]$/.test(text)) value = 'unavailable';
        else if (cell.classList.contains('occupied')) value = 'booked';
        return [value, cell.colSpan, cell.rowSpan];
    }));
}"""
SPORT_SCRIPT = """() => [...document.querySelectorAll('main h3, article h3, main table, article table')]
    .map(node => node.matches('h3') ? node.textContent.trim() :
        [...node.rows].map(row => [...row.cells].map(cell => cell.textContent.trim())))"""
LINK_SCRIPT = r"""() => [...document.querySelectorAll('a[href]')]
    .map(a => [a.textContent.trim().replace(/\s+/g, ' '), a.href])
    .filter(([text, url]) => text && url.startsWith('https://'))"""
SPORT_TIMES = [("07:30", "09:00"), ("09:00", "11:00"), ("11:00", "13:00"),
               ("13:00", "15:00"), ("15:00", "17:00"), ("17:00", "19:00"),
               ("19:00", "21:00")]


def clock(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def slot(date, unit, start, end, status, sport="badminton"):
    if date.weekday() < 5 and start < "18:00":
        return None
    return {"date": date.isoformat(), "start": start, "end": end,
            "unit": unit, "sport": sport, "status": status}


def nexres_slots(rows, date, volleyball):
    if not rows or not rows[0] or "開始時間" not in rows[0][0][0] or len(rows[0]) < 2:
        raise ValueError("NexRes calendar header missing")
    hours = rows[0][1:]
    first_hour = int(hours[0][0])
    if hours != [[str(first_hour + index), 2, 1] for index in range(len(hours))]:
        raise ValueError("Unexpected NexRes time scale")

    grid = {}
    courts = {}
    width = len(hours) * 2
    for row_index, row in enumerate(rows[1:]):
        if not row:
            continue
        column = 0
        for state, colspan, rowspan in row[1:]:
            while (row_index, column) in grid:
                column += 1
            span = (column, column + colspan, state)
            for offset in range(colspan):
                for below in range(rowspan):
                    key = (row_index + below, column + offset)
                    if key in grid or key[1] >= width:
                        raise ValueError("Overlapping or out-of-range NexRes cells")
                    grid[key] = span
            column += colspan
        if row[0][0].startswith("体育室"):
            if any((row_index, index) not in grid for index in range(width)):
                raise ValueError("Incomplete NexRes gym row")
            spans = {grid[(row_index, index)] for index in range(width)}
            if any(state == "unknown" for _, _, state in spans):
                raise ValueError("Unknown booking status in NexRes gym row")
            courts[row[0][0]] = spans
    if len(courts) != 3:
        raise ValueError(f"Expected three gym sections, found {len(courts)}")

    def make(unit, span, sport="badminton"):
        start, end, state = span
        return slot(date, unit, clock(first_hour * 60 + start * 30),
                    clock(first_hour * 60 + end * 30), state, sport)

    playable = {"available", "individual_session"}
    results = [make(unit, span) for unit, spans in courts.items()
               for span in sorted(spans) if span[2] in playable]
    if volleyball:
        shared = set.intersection(*courts.values())
        results.extend(make("体育室全面", span, "volleyball")
                       for span in sorted(shared) if span[2] == "available")
    return list(courts), [record for record in results if record]


def sports_slots(items, today, days):
    day = None
    court_counts = {}
    results = []
    open_marks = {"〇", "○", "◯"}
    unavailable_marks = {"×", "✕", "✖", "-", "−", "－", "―", "—"}
    for item in items:
        if isinstance(item, str):
            match = re.search(r"(\d{1,2})月(\d{1,2})日", item)
            day = next((date for date in (today + timedelta(days=i) for i in range(min(days, 2)))
                        if match and (date.month, date.day) == tuple(map(int, match.groups()))), None)
            continue
        if day is None:
            continue
        times = None
        for row in item:
            if not row:
                continue
            label = re.sub(r"\s+", "", row[0])
            if label.startswith("第1体育室"):
                counts = court_counts.setdefault(day, [0, 0])
                counts[0] += 1
                unit = f"第1体育室（半面 {counts[0]}）"
            elif label == "第2体育室":
                court_counts.setdefault(day, [0, 0])[1] += 1
                unit = label
            else:
                continue
            if times is None:
                times = [tuple(time.zfill(5) for time in re.findall(r"\d{1,2}:\d{2}", cell))
                         for cell in item[0][1:]]
                if not times or any(len(pair) != 2 for pair in times):
                    # The published A–F schedule is the fallback for abbreviated headers,
                    # but explicit times must agree with it before we infer missing ones.
                    if len(times) != len(SPORT_TIMES) or any(
                        pair and pair != expected for pair, expected in zip(times, SPORT_TIMES)
                    ):
                        raise ValueError("Unverified Sports Center time columns")
                    times = SPORT_TIMES
            if len(row) != len(times) + 1:
                raise ValueError("Unexpected Sports Center time columns")
            for (start, end), mark in zip(times, row[1:]):
                if mark in open_marks:
                    results.extend(slot(day, unit, start, end, "available", sport) for sport in NAMES)
                elif mark not in unavailable_marks:
                    raise ValueError("Unknown Sports Center booking status")
    if not court_counts:
        raise ValueError("No Sports Center table dated today or tomorrow")
    # A missing half must never renumber the remaining rows or wipe the alert baseline.
    # Only the complete published table (two half courts and the second gym) is an observation.
    if any(counts != [2, 1] for counts in court_counts.values()):
        raise ValueError("Incomplete Sports Center gym rows")
    return sorted(court_counts), [record for record in results if record]


def obey_robots(cache, url):
    parts = urlsplit(url)
    origin = f"{parts.scheme}://{parts.netloc}"
    if origin not in cache:
        rules = RobotFileParser()
        try:
            with urlopen(origin + "/robots.txt", timeout=8) as response:
                rules.parse(response.read(256_000).decode("utf-8-sig", "replace").splitlines())
        except HTTPError as exc:
            if exc.code in {401, 403}:
                cache[origin] = f"robots.txt returned HTTP {exc.code}"
            elif exc.code in {404, 410}:
                rules.allow_all = True
            else:
                raise
        cache.setdefault(origin, rules)
    rules = cache[origin]
    if isinstance(rules, str):
        raise ManualSource(rules)
    if not rules.can_fetch(AGENT, url):
        raise ManualSource("Source excludes automated requests to this page in robots.txt")
    sleep(max(1, rules.crawl_delay(AGENT) or 0))


def visit(page, url, robots):
    obey_robots(robots, url)
    response = page.goto(url, wait_until="domcontentloaded")
    if not response or not response.ok:
        raise ValueError(f"HTTP {response.status if response else 'no response'}")
    if urlsplit(page.url).hostname != urlsplit(url).hostname:
        raise ValueError("Unexpected redirect to a different host")


def links(page, pattern):
    return [{"label": title, "url": url} for title, url in
            dict.fromkeys(map(tuple, page.evaluate(LINK_SCRIPT))) if re.search(pattern, title)]


def scan(browser, venue_id, today, days, robots):
    from playwright.sync_api import Error as PlaywrightError

    name, adapter, source, guide, phone, volleyball = VENUES[venue_id]
    result = {"venue": venue_id, "name": name, "source": source, "guide": guide,
              "phone": phone, "coverage": adapter, "dates_checked": [], "courts": [],
              "slots": [], "links": [], "errors": [], "source_status": "checked",
              "volleyball_confirmed": volleyball}
    page = browser.new_page(user_agent=f"Mozilla/5.0 (compatible; {AGENT}/1.0)",
                            viewport={"width": 1400, "height": 900})
    page.set_default_timeout(12000)
    try:
        visit(page, source, robots)
        if adapter == "nexres":
            for offset in range(days):
                date = today + timedelta(days=offset)
                try:
                    field = page.locator("#datepicker")
                    query = date.strftime("%Y/%m/%d")
                    if field.input_value() != query:
                        obey_robots(robots, source)
                        field.fill(query)
                        with page.expect_navigation(wait_until="domcontentloaded"):
                            page.get_by_role("button", name="絞り込み", exact=True).click()
                    if field.input_value() != query or query not in page.locator("body").inner_text():
                        raise ValueError("Displayed date could not be verified")
                    result["courts"], slots = nexres_slots(page.evaluate(GRID_SCRIPT), date, volleyball)
                    result["slots"].extend(slots)
                    result["dates_checked"].append(date.isoformat())
                except (OSError, ValueError, PlaywrightError) as exc:
                    result["errors"].append({"date": date.isoformat(), "message": str(exc)})
        elif adapter == "sports":
            result["courts"] = ["第1体育室", "第2体育室"]
            result["links"] = [{"label": "Städtisches Buchungsportal", "url": CITY}]
            try:
                checked, result["slots"] = sports_slots(page.evaluate(SPORT_SCRIPT), today, days)
                result["dates_checked"] = [date.isoformat() for date in checked]
            except ValueError as exc:
                result["errors"].append({"message": str(exc)})
            visit(page, guide, robots)
            result["links"].extend(links(page, r"開放のご案内|Information on Court Availability"))
        elif adapter == "notices":
            result["courts"] = ["スポーツ室"]
            result["links"] = links(page, r"抽選結果|一般開放|個人利用|空き予約|休館日")
            visit(page, guide, robots)
            result["links"].extend(links(page, r"一般開放時間|個人利用時間"))
        else:
            result["courts"] = ["サブアリーナ（バドミントン3面／バレーボール1面）"]
            result["links"] = [{"label": "Gruppenbuchung im städtischen Portal", "url": CITY}]
            result["note"] = "Reguläres Badminton-Einzelspiel freitags 13:40–15:40 liegt außerhalb des Filters."
    except ManualSource as exc:
        result["source_status"] = "manual_check_required"
        result["source_note"] = str(exc)
        notice = NOTICE_PAGES.get(venue_id)
        if notice:
            try:
                visit(page, notice, robots)
                result["links"].extend(links(page, NOTICE_PATTERN))
            except ManualSource:
                result["links"].append({"label": "Offizielle Aushänge", "url": notice})
            except (OSError, ValueError, PlaywrightError) as notice_error:
                result["errors"].append({"message": str(notice_error)})
    except (OSError, ValueError, PlaywrightError) as exc:
        result["source_status"] = "error"
        result["errors"].append({"message": str(exc)})
    finally:
        page.close()
    result["booking_url"] = BOOKING_PAGES.get(venue_id)
    result["slots"].sort(key=lambda entry: (entry["date"], entry["start"], entry["sport"], entry["unit"]))
    return result


def lottery_windows(today):
    first_of_month = today.replace(day=1)
    first_next = (first_of_month + timedelta(days=32)).replace(day=1)
    first_later = (first_next + timedelta(days=32)).replace(day=1)
    return [
        {"portal": "Kitayamata / Nakamachidai / Nakagawa Nishi", "url": BOOKING_PAGES["kitayamata"],
         "opens": first_of_month.isoformat(), "closes": today.replace(day=10).isoformat(),
         "target_month": first_later.strftime("%Y-%m"), "maximum": "Bis zu 4 Blöcke je Halle"},
        {"portal": "Tsuzuki-Bezirkszentrum", "url": BOOKING_PAGES["tsuzuki"],
         "opens": first_of_month.isoformat(), "closes": today.replace(day=10).isoformat(),
         "target_month": first_later.strftime("%Y-%m"), "maximum": "Bis zu 2 Blöcke"},
        {"portal": "Tsuzuki Sports Center", "url": BOOKING_PAGES["tsuzuki-sports"],
         "opens": today.replace(day=15).isoformat(),
         "closes": today.replace(day=monthrange(today.year, today.month)[1]).isoformat(),
         "target_month": first_later.strftime("%Y-%m"), "maximum": "Limit im Portal bestätigen"},
    ]


def markdown(report):
    coverage = {"nexres": "Öffentlicher Belegungsplan", "sports": "Gruppenbelegung für heute und morgen",
                "notices": "Aushänge und telefonische Auskunft", "pool": "Nutzungsregeln und Buchungsportal"}
    lines = ["# Hallenzeiten in Tsuzuki-ku", "",
             f"Badminton und Volleyball. Abruf {report['checked_at_jst']}. Mo–Fr ab 18:00 Uhr, Sa–So alle Zeiten (JST).", ""]
    if report.get("start_date_jst") and report.get("days"):
        first = date.fromisoformat(report["start_date_jst"])
        last = first + timedelta(days=report["days"] - 1)
        lines += [f"Suchzeitraum: {first:%d.%m.%Y} bis {last:%d.%m.%Y}.", ""]
    upcoming = {}
    for venue in report["venues"]:
        for entry in venue["slots"]:
            if entry["status"] != "available" or entry["date"] not in venue["dates_checked"]:
                continue
            when = (entry["date"], entry["start"])
            sport = entry["sport"]
            if sport not in upcoming or when < upcoming[sport][0]:
                upcoming[sport] = (when, venue)
    if upcoming:
        lines += ["## Nächste freie Startzeiten", ""]
        for sport in NAMES:
            if sport in upcoming:
                (day, start), venue = upcoming[sport]
                booking = venue.get("booking_url") or venue["source"]
                lines.append(f"- **{NAMES[sport]}** am {day} um {start} Uhr JST "
                             f"in [{venue['name']}]({booking})")
        lines.append("")
    lines += ["## Hallen im Überblick", "",
              "| Halle | Freie Angebote | Geprüfte Tage | Belegungsdaten |",
              "|---|---:|---:|---|"]
    for venue in report["venues"]:
        checked = len(venue["dates_checked"])
        available = sum(entry["status"] == "available" for entry in venue["slots"])
        if venue["errors"]:
            status = "Abruf unvollständig"
        elif venue["source_status"] == "manual_check_required":
            status = "Manuell prüfen"
        elif checked:
            status = "Belegungsplan geprüft"
        else:
            status = "Auskunft beim Betreiber"
        count = str(available) if checked else "–"
        lines.append(f"| [{venue['name']}]({venue.get('booking_url') or venue['source']}) | "
                     f"{count} | {checked} | {status} |")
    lines.append("")
    if report.get("lottery_windows"):
        lines += ["## Lotterie in diesem Monat", ""]
        for window in report["lottery_windows"]:
            lines.append(f"- [{window['portal']}]({window['url']}) für {window['target_month']}"
                         f" — Antrag vom {window['opens']} bis {window['closes']}. {window['maximum']}.")
        lines.append("")
    for venue in report["venues"]:
        lines += [f"## {venue['name']}", "",
                  f"[Quelle]({venue['source']}) · [Nutzungsregeln]({venue['guide']}) · {venue['phone']}",
                  "", coverage[venue["coverage"]], ""]
        if venue["source_status"] == "manual_check_required":
            lines += ["Live-Belegung im Browser prüfen. Die Quelle war für den automatischen Abruf nicht zugänglich.", ""]
        if venue.get("booking_url"):
            lines += [f"[Zum Buchungsportal]({venue['booking_url']})", ""]
        if venue.get("note"):
            lines += [venue["note"], ""]
        if venue["dates_checked"]:
            lines += ["Geprüft: " + ", ".join(venue["dates_checked"]), ""]
        if venue["slots"]:
            lines += ["| Datum | Zeit (JST) | Sport | Hallenteil | Status |", "|---|---|---|---|---|"]
            for entry in venue["slots"]:
                status = ("Laut Belegungsplan frei" if entry["status"] == "available"
                          else "Einzelspielzeit · Sportart und Platz bestätigen")
                lines.append(f"| {entry['date']} | {entry['start']}–{entry['end']} | "
                             f"{NAMES[entry['sport']]} | {entry['unit']} | {status} |")
            lines.append("")
        elif venue["dates_checked"]:
            lines += ["Keine passenden Zeiten in den geprüften Belegungsplänen ausgewiesen.", ""]
        if venue["errors"]:
            lines += [f"Abruf unvollständig ({len(venue['errors'])} Fehler). Details im JSON-Bericht.", ""]
        lines.extend(f"- [{link['label']}]({link['url']})" for link in venue["links"])
        lines.append("")
    return "\n".join(lines)


def future_slots(slots, now):
    today = now.date().isoformat()
    # Start times have minute precision, but scans can finish within that minute.
    current_time = now.strftime("%H:%M:%S.%f")
    return [entry for entry in slots
            if entry["date"] > today or
            (entry["date"] == today and entry["start"] + ":00.000000" >= current_time)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, choices=range(1, 32), default=7, metavar="1–31")
    parser.add_argument("--start-date", type=date.fromisoformat, metavar="YYYY-MM-DD")
    parser.add_argument("--venue", choices=VENUES, action="append")
    parser.add_argument("--output", type=Path, default=Path("reports"))
    args = parser.parse_args()

    from playwright.sync_api import sync_playwright

    now = datetime.now(JST)
    start = args.start_date or now.date()
    if start < now.date():
        parser.error("--start-date must be today or later in Japan")
    robots = {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        venues = [scan(browser, venue, start, args.days, robots)
                  for venue in dict.fromkeys(args.venue or VENUES)]
        browser.close()
    # A multi-venue scan can take minutes or cross midnight. Report and filter
    # against completion, not the time the browser was launched.
    now = datetime.now(JST)
    for venue in venues:
        venue["slots"] = future_slots(venue["slots"], now)
    report = {"start_date_jst": start.isoformat(), "checked_at_jst": now.isoformat(timespec="seconds"), "days": args.days, "venues": venues}
    report["lottery_windows"] = lottery_windows(now.date())
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "availability.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.output / "availability.md").write_text(markdown(report), encoding="utf-8")
    for venue in venues:
        print(f"{venue['venue']}: {venue['source_status']}, {len(venue['slots'])} matches, "
              f"{len(venue['errors'])} errors")
        for error in venue["errors"]:
            print(f"  {error.get('date', 'source')}: {error['message'].splitlines()[0] if error['message'] else 'Unknown error'}")
    return int(any(venue["errors"] for venue in venues))


if __name__ == "__main__":
    raise SystemExit(main())
