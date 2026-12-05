# Calendar link generation for email revision

Use this reference with validate_calendar_links.py under scripts (check existing links) and calendar_links.py under scripts (generate links) for the one confirmed email before calling `Tactic_Email_Studio`.

## Validate existing links first

This applies to reminders and other standard-path emails. If the email already has calendar links, check them before reusing them. On a reminder, the Add to calendar block is in `body_para_3`; validate that token's HTML. Confirmation and waitlist skip this section and go straight to "Generate": they are never validated. Run validate_calendar_links.py under scripts with the confirmed event details and either the four URLs or the raw HTML/token text that contains them:

```bash
python [studio]/scripts/validate_calendar_links.py --title "<EVENT_TITLE>" \
  --start "YYYY-MM-DD HH:MM" --end "YYYY-MM-DD HH:MM" --tz "<IANA_TZ>" --location "<LOCATION>" \
  --description "<CALENDAR_DESCRIPTION>" \
  --text-file <file_with_email_html>   # or --google/--outlook-365/--outlook-com/--yahoo <URL>
```

It reads each link's start/end, converts them to the event's timezone, compares title, times, location and description (Google `details`, Outlook `body`, Yahoo `desc`), and flags UTM parameters. Never open the links to check them. Always pass `--description` with the calendar description (see "Required event data"), even when it is empty (`--description ""`).

- `valid: true` → reuse the four links unchanged.
- `valid: false` (any mismatch including the description, missing link or UTM parameter) or `no_links_found: true` means the "Calendar links" rule in [edit]/editor-parameters.md applies: regenerate all four with the generator below. Don't patch single links. On a reminder, use `--format both` and replace the old block at the end of `body_para_3` with the new HTML block (references/content/syntax-reminder.md).

## Required event data

- Event title
- Local start date and time, formatted `YYYY-MM-DD HH:MM` (24-hour)
- Local end date and time in the same format
- Event timezone as an IANA name or supported alias

Location and description are optional. If the event is virtual and the selected brief or email content contains its join URL, put that URL in the description.

Choose the CTA URL before validating or generating links ("CTA URL" in [edit]/editor-parameters.md), then build the description per "Calendar description" there:

- The event description (`EventDescription`) when it is real content, then the CTA URL on its own line, only when it came from the email's content or the event landing page (`tactic.event_landing_page`). No event description: just the URL. No qualifying URL: the description stays as above.
- Never add the default `https://www.mongodb.com` (with or without UTMs or a trailing slash).
- Remove `utm_*` parameters from the URL in the description. Calendar links never carry UTMs.
- If the URL is already in the description as the join URL, don't repeat it. No label before the URL.
- Pass the same text in `event_details.description`.

Never substitute the email's send time/timezone for the event's start/end/timezone, and never assume event duration. If the start is `TBC`/missing, the end is missing, or sources conflict, follow "Event data missing or unclear" in [edit]/failure-handling.md before generating or replacing links.

## Generate

Call calendar_links.py under scripts with the selected email's verified event data. The helper converts local event times to UTC and returns URLs for Google Calendar, Outlook / Microsoft 365, Outlook.com, and Yahoo Calendar.

| Email | Format | Use |
|---|---|---|
| Confirmation | `--format both` | Always generate, with `--description`. Replace the Add to calendar HTML block in `CA_body_para_3` with the generated block (or add it if missing), and pass the four URLs in `event_details`. No validation. |
| Waitlist | `--format json` | Always generate, with `--description`, for the `event_details` calendar link fields only. The waitlist body has no calendar block. |
| Reminder (also cancellation and postponement) | `--format both` | Only after validation fails (including a description mismatch) or finds no links. Generate with `--description`. Replace the block at the end of `body_para_3` and pass the four URLs. |
| Other standard-path emails | `--format json` | Only after validation fails (including a description mismatch) or finds no links. Generate with `--description`. Pass the four URLs. |

Keep the generated URLs internal and pass them to the revision editor in the calendar link fields below. Do not display the URLs or HTML snippet in chat. If the script can't run or fails, follow "Calendar links can't be created" in [edit]/failure-handling.md (stop with CW-06 or ST-10).

If a required event value is missing, ask the requester only for that value; do not guess or generate partial links. If the end is not after the start or the timezone/date cannot be parsed, resolve the input before continuing. If the live editor schema doesn't accept the calendar link fields, follow "Editor schema doesn't accept calendar links" in [edit]/failure-handling.md.

The `--format json` output (and the JSON part of `--format both`) includes UTC start/end values as well as provider URLs. Pass only the URLs. In the live editor schema they go in `event_details` as `calendar_links_google`, `calendar_links_outlook_365`, `calendar_links_outlook_com` and `calendar_links_yahoo`, alongside `event_time_start_local`, `event_time_end_local`, `timezone`, `location` and `description`. The working-draft shape is:

```json
{
  "google": "<URL>",
  "outlook_365": "<URL>",
  "outlook_com": "<URL>",
  "yahoo": "<URL>"
}
```
