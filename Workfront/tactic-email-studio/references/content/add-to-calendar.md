# Add to calendar (reminder emails)

These instructions are copied from the approved `add-to-calendar` skill. Tactic Email Composer uses them in step 3a to build the "Add to calendar" line for reminder emails.

## How this skill uses it

These adjustments apply on top of the copied instructions below. Where the two differ, follow these.

- Run it only when reminder emails are in the plan, and only once per event. Every reminder-style email (reminders, postponement, cancellation, know before you go, last minute) reuses the same snippet, except a postponement, which uses the new date and time.
- The start time, end time, time zone, and location normally come from the prompt created by the Email Brief Builder, along with the 12 brief fields. Read them from there first.
- Take the inputs from context:
    - Title: the event name (`tactic_title`).
    - Start: `event_start_date` plus the event start time.
    - End: `event_start_date` plus the event end time. Use only the start date, even for multi-day events.
    - Timezone: the event time zone.
    - Location: the event location, or "Virtual" for a virtual event with no location.
    - Description: one short line, plus `event_link` when present.
- Ask for missing inputs in one short, plain message ([create]/create-mode.md rule A and step 3a). Don't guess times, durations, or time zones.
- Ignore the copied "Output" section. Don't show the links, UTC times, snippet, or check-the-time reminder in chat. Keep the HTML snippet internal and place it, unchanged, at the end of `body_para_3` in each reminder email.
- Keep the default intro "Add to calendar:", because it matches the approved reminder layout.
- Don't add UTM parameters to calendar links.
- The script lives at `[studio]/scripts/calendar_links.py`. Run it with `--format both`.

---

## Copied instructions (add-to-calendar skill)

Builds static add-to-calendar URLs from event details. No ICS files, no hosting, no Marketo calendar token.

### Inputs (ask for anything missing, don't guess)
- **Title**
- **Start and end**, local time, 24h `YYYY-MM-DD HH:MM`
- **Timezone** (IANA like `America/New_York`, or alias PT/ET/UTC/GMT/CET/IST/SGT/AEST). If the email says "PDT" or "PST", use PT.
- **Location** (physical address, or "Microsoft Teams" / "Zoom"); optional
- **Description**; optional. Put the join URL here for virtual events.

If the end time is missing, ask. Don't assume a duration.

### Run
```bash
python [studio]/scripts/calendar_links.py --title "..." --start "2026-11-12 09:00" --end "2026-11-12 10:00" \
  --tz "America/Los_Angeles" --location "..." --description "..." --format both
```
`--format json` for just the URLs, `html` for just the snippet, `--intro` to change the lead-in text.

The script converts local time to UTC with daylight saving handled, so never convert by hand.

### Output
1. Show the four links and the UTC start/end so the user can sanity-check the time.
2. Give the HTML snippet in a code block, ready to paste into a Marketo email or template.
3. Remind the user, in one line, to check that the start time shows correctly after clicking one link.

### Rules and caveats
- **No ICS.** Apple Calendar and Outlook desktop have no dedicated link. Outlook desktop users can use the Outlook 365 link, which opens in the browser. Mention this limitation only if asked about Apple Calendar.
- **Marketo tracking:** links are static, so Marketo link tracking can rewrite them safely. Don't build these links with Velocity tokens (tracking rewrites broke those).
- **Two sessions with different dates** (e.g. onboarding sessions): run the script once per date and label each snippet with `--intro`.
- **TBC events:** don't generate links with placeholder times. Say links can only be built once date, time and timezone are confirmed.
- Keep descriptions short; very long descriptions can be truncated by calendar providers.
