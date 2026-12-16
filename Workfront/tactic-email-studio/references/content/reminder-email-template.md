# Reminder email template

Every reminder email (7D, 3D, 1D, 1H and any other duration) follows this approved MongoDB reminder layout. Postponement, cancellation, know before you go and last minute emails use the same layout (see references/content/syntax-reminder.md for what differs). The copywriter writes the wording, but each reminder keeps these parts in this order and in these fields. The layout is fixed; only the wording and the event details change.

## Reminder types

| Reminder | Sent | Countdown heading | `subject_line_1` |
|---|---|---|---|
| 7D | 7 days before the event | `7 days to go!` | `Next week! {Event title}` |
| 3D | 3 days before the event | `3 days to go!` | `3 days to go! {Event title}` |
| 1D | 1 day before the event | `1 day to go!` | `Tomorrow! {Event title}` |
| 1H | 1 hour before the event starts | `1 hour to go!` | `Starting soon! {Event title}` |

## Layout and field mapping

| Part of the layout | Field | Template | What changes |
|---|---|---|---|
| Countdown heading and intro | `body_para_1` | `<p><strong>1 day to go!</strong></p><p>{Event title} is coming up! Here are the details.</p>` | The heading matches the reminder type (see the table above). {Event title} is the event name from the tactic title. |
| When and Where | `body_para_2` | `<p><strong>When</strong>: {Start date} at {Start time} {Time zone}<br><strong>Where</strong>: {Location}</p>` | Values from context, exactly as confirmed. Use "Virtual" when a virtual event has no location. |
| Sign-off and calendar links | `body_para_3` | `<p>We look forward to seeing you there!<br>The MongoDB Team</p>` followed by the Add to calendar snippet | The snippet from step 3a goes in unchanged, as the last item. |
| Event name | `event_title` | `{Event title}` | The real event name, as in every other email. |
| Button | `cta_text`, `cta_url` | empty strings | Reminders have no button. |
| Eyebrow | `eyebrow` | empty string | The layout has no eyebrow. |

## Subject lines and preheaders

- `subject_line_1` uses the pattern from the reminder types table.
- `subject_line_2` and `subject_line_3` are short variations that still lead with the countdown and include the event title.
- `preheader_text_1` to `preheader_text_3` are three short lines that point to the event details. The copywriter writes them.

## Other fields

- `event_datetime`: the same readable date and time used in the When line.
- `from_name`: `MongoDB`. `reply_to_email_address`: `noreply@mongodb.com`.
- `utm_*` fields follow `[create]/campaign-operations.md`. `utm_content` uses a reminder stage identifier, for example `reminder-7d-1`, `reminder-1d-2`, or `reminder-1h-3`.

## What the copywriter may change

- Lightly tailor the intro and sign-off using context and the approved tone. For example, add a short clause on what the session covers. Keep the 1H reminder the shortest of the three.
- Keep it short. A reminder is a logistics email, not a promotional pitch. Don't add paragraphs, bullets, speakers, offers, or claims.
- Never add a salutation (`Hi there,`). Marketo adds it after the build.
- Don't change the countdown heading, the When and Where values, or the calendar line.
- Never use "TBC" placeholders. Missing details are collected in step 3a before writing.

## Date and time format

Write the date and time so they're easy to read, in the event's time zone. For example: `Friday, May 15, 2026 at 9:00 AM PT`. Always use the event start date only, even for multi-day events.

## Example (1D reminder)

```json
{
  "event_title": "MongoDB AI Day",
  "subject_line_1": "Tomorrow! MongoDB AI Day",
  "body_para_1": "<p><strong>1 day to go!</strong></p><p>MongoDB AI Day is coming up! Here are the details.</p>",
  "body_para_2": "<p><strong>When</strong>: Friday, May 15, 2026 at 9:00 AM PT<br><strong>Where</strong>: Virtual</p>",
  "body_para_3": "<p>We look forward to seeing you there!<br>The MongoDB Team</p><p style=\"font-family:Arial,sans-serif;font-size:14px;line-height:20px;margin:0;\"><strong>Add to calendar:</strong> <a href=\"...\">Google</a> &nbsp;|&nbsp; <a href=\"...\">Outlook / Microsoft 365</a> &nbsp;|&nbsp; <a href=\"...\">Outlook.com</a> &nbsp;|&nbsp; <a href=\"...\">Yahoo</a></p>",
  "cta_text": "",
  "cta_url": "",
  "eyebrow": ""
}
```
