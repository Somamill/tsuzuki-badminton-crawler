# Product and engine roadmap — Netzfreunde Tsuzuki

Proposal 2027-01-02, baseline main `1f3190bd70a2368de0d4ebf94a9ae3b39d3c8a34`. The existing Python project collects publicly permitted sports-hall information, reports operator links/lottery windows and alerts on new openings; it has no booking authority. Read [README](../README.md), `crawler.py`, `alerts.py`, the GitHub Actions workflow, and existing fixtures. Preserve JST, weekday start >=18:00, weekend all published slots, volleyball only when all three divisible hall sections are available simultaneously.

## P0 — Provenance, completeness and alert engine

- Reconcile #3/#4/#5 together after inspecting their ancestry and actual patches: #3 next starts and incomplete observation, #4 partial sports tables cannot reset availability / misidentify halves, #5 filter starts at scan completion, not scan start. Do not duplicate fixes. Model an observation with official source, date, checked timestamp, per-hall/day coverage and status; distinguish available, booked, individual session, partial, unknown and stale retained. Do not infer zero supply from unrecognized rows, failed requests, blocked robots or incomplete tables.
- Explicit source permission gate: only operator-authorized public sources or approved access. NexRes excludes automated calendar retrieval and municipal robots couldn't be fetched (403 from runner); preserve manual paths and unknown status. No bypassing CAPTCHA, login, robots, service rate limits, or automated booking; no storing credentials or participant private information. Provide operator links, official guidance and manual verification actions.
- Alert state must deduplicate stable hall/date/start/end/sport identity and trigger only a truly reopened, still-future slot compared with a complete baseline. Disconnected source preserves last known state clearly marked stale. Filter at actual JST completion to microsecond precision and preserve target date/range even across midnight.
- Keep official release-rule/lottery sources and dates in one structured table, each with source URL and checked-at date; holidays and policy changes need manual verification. Do not invent availability from release time or extrapolate from the previous cycle. City's official portal may reopen cancellation slots at 07:00 next day; verify per-facility instructions before interpreting.

**Gate:** complete → partial/403 → complete transition cannot generate a false alert, missing gym-half row never renumbers remaining halves, first complete baseline does not announce every open slot, repeated scans no duplicate alert; 17:59/18:00/18:00:01 JST, midnight, leap/year-end, weekday/weekend and all-three volleyball fixtures. Unknown is visible, expired starts omitted, legal no-fetch paths tested using local fixtures. Report last successful check and source coverage, not fake live result.

## P1 — Useful planning with no new scraping

Build a lightweight private mobile-friendly summary from the same sanitized report: venue cards with source/freshness/manual link; clear next release/lottery dates; filters for sport/weekday/date/travel and a compact accessible list. Operator URLs remain authoritative. Add an optional local calendar export for operator-verified reminders or manually confirmed reservations: stable UID per event, Asia/Tokyo timezone, correct date rollover and update/cancel semantics. Mark tentative release reminders as such. Add equipment/access/fee and skill fields only from verified public sources or user-entered data. Never claim booking from observation.

**Gate:** all eight current venue rows have coverage/freshness and operator path, unknown rows remain actionable, small-screen keyboard/focus and EN/DE/JA clarity; event export imported twice does not duplicate by stable UID, correct time/update/cancel; links validated, no shared private data or hidden network calls.

## P2 — Group coordination (optional)

Only if actual group needs it: explicit invite-only availability poll (yes/no/maybe), not a reservation; user enters confirmation from actual operator before converting to event. Optional participant capacity, waitlist, gear notes and attendance status using consented data. No unsolicited invitations, public contact lists, automatic payments or bookings. Keep minimal and local/private by default; if free tools already meet the need, prefer links or export rather than cloning an expensive generic sports app. Do not expose group/contact data in GitHub issue reports or public artifacts.

## References and design rationale

- [Official Yokohama facilities system](https://www.shisetsu.city.yokohama.lg.jp/user/Home/ys/) and [Hamaspo event search](https://www.hamaspo.com/search/event) are official starting points for area/date/sport and release rules. Availability only with permitted authoritative access.
- [Playtomic community matches](https://playerhelp.playtomic.com/hc/en-gb/articles/19831629310481-Community-Match-Play-on-Any-Court-Anywhere) separate organizer bookings from social event setup.
- [Spond availability requests](https://www.spond.com/en-us/availability-requests/) and [TeamSnap attendance](https://helpme.teamsnap.com/article/660-track-event-availability): optional group planning before commitment. Existing free tools compete strongly; no implied monetization.
- [LaBOLA public Japanese event example](https://community.labola.jp/event/show/9000000000168222): event card can communicate skill, equipment, fee, venue and capacity; link instead of scraping where permission is absent.

## Competitor walkthrough and community evidence

See [competitor field notes](COMPETITOR_FIELD_NOTES.md) for documented workflows, video evidence limits, community anecdotes and original acceptance tests.
