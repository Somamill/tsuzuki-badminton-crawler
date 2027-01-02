# Competitor field notes — Netzfreunde Tsuzuki

Research date 2027-01-02. See [roadmap](PRODUCT_ENGINE_ROADMAP.md) and [agent handoff](LLM_PRODUCT_HANDOFF.md). Official UI documentation and YouTube descriptions reviewed, not accounts or native competitor sessions; no frames/full transcripts available. Community reports self-selected, not representative. Existing source restrictions binding; no prohibited court automation.

## Verified planning workflow

**Spond** — [home screen](https://help.spond.com/app/en/articles/765343-home-screen-spond-app), [availability request walkthrough](https://help.spond.com/app/en/articles/158923-availability-requests), [event settings](https://help.spond.com/app/en/articles/129730-features-in-events), [season planner](https://help.spond.com/app/en/articles/133121-season-planner), [official invites/reminders video](https://www.youtube.com/watch?v=hU8wwCZ2a0c) (description reviewed).

Choose a group/date/time and optional deadline before asking recipients availability. Responses grouped as available, unanswered, declined; organizer explicitly selects participants to convert request to event. Meetup/location distinct fields. Web season planner imports spreadsheet/calendar and schedules invites; event settings show deadline/capacity. [Event creation guide](https://help.spond.com/app/en/articles/127163-creating-and-managing-events-in-spond-groups) notes availability requests may be UK-only, and no open API for external post export: do not assume Japan features or request unauthorized integration.

**Our scope:** Python crawler reports permitted source observations, freshness/alerts and operator links. It has no RSVP/booking authority. Learn planning status and lifecycle, not generic team communications/payment data.

## Community experiences (hypotheses)

- [Youth soccer discussion](https://www.reddit.com/r/youthsoccer/comments/1s2icet/whats_everyone_actually_using_for_team_management/): calendar links reduce forced app installation; one user says changes/cancellations can leave wrong attendance or vanish.
- [Rugby communication discussion](https://www.reddit.com/r/rugbyunion/comments/1ew78wj): positive attendance response experience plus complaint of separate emails for each event.
- [Sunday league](https://www.reddit.com/r/bootroom/comments/1t18dzy) highlights last-minute changes, so rigid early availability not always useful.
- [Hockey player experience](https://www.reddit.com/r/hockeyplayers/comments/1c4rjpr/im_once_again_begging_for_a_better_app_than_teamsnap/) praises readable RSVP/advance notification. Some recommendations promotional; no verified vendor/customer claims.

## Original additions and acceptance gates

1. **Stable event identity and visible lifecycle.** Separate potential slot, planned/manual check, operator-confirmed, rescheduled, cancelled and elapsed. Only manually verified confirmation creates confirmed calendar event. Stable UID/SEQUENCE, STATUS and Asia/Tokyo time; cancellation remains visible long enough to understand rather than silently disappearing. Potential slot/release reminders clearly tentative, distinct from booking. Test import twice, change date/location, cancel, midnight/18:00 boundary, no duplicated calendar event or wrong booking status.
2. **Low-noise handoff.** One concise copyable user-approved summary (venue, verified start/end, status, source fee if available, operator link) for manual sharing in existing group chat; no forced new app, contact collection, automatic invitation or unsolicited pings. Repeated scan no duplicate notification, only materially changed actual state, partial/blocked source keeps stale facts distinct. First baseline no fabricated new opening and manual link remains actionable.
3. **Optional RSVP later only if needed.** Yes/no/maybe/unanswered for specific event revision; explicitly reconfirm if date/location materially changes; waitlist separate. No public personal data, payments or silent sign-ups. Test opt-out, late change, deadline and unconfirmed state never auto-converts.

Existing #3/#4/#5 and clock/coverage tests take priority. Fixture-only testing for restricted sources; no permission expansion, booking or actual calendar write in this research.
