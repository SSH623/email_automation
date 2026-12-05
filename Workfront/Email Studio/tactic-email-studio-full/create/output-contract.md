# Workato email payload contract

This is the only successful payload shape for Email Studio (full rules in `[studio]/references/shared/email-studio-load.md`). One JSON object with exactly three top-level keys: `tactic_link`, `scope` and `emails`. Do not add status, metadata, validation, wrapper, or `tokens` keys. Do not return Markdown fences or prose.

```json
{
  "tactic_link": "https://example.com/tactic/123",
  "scope": "all",
  "emails": [
    {
      "mode": "create",
      "email_program_id": "",
      "single_option": false,
      "email_scheduled": false,
      "audience_secured": false,
      "schedule_time": "",
      "schedule_time_zone": "",
      "sequence": 1,
      "task_id": "6b070a8511ad0a383ce5ebce1308fdb9",
      "task_name": "Email 1 (MongoDB AI Day)",
      "email_name": "MongoDB AI Day Invitation",
      "email_type": "pre_event",
      "email_label": "mongodb-ai-day-pre-event-1",
      "email_launch_date": "2026-05-08",
      "subject_line_1": "Join us for MongoDB AI Day",
      "subject_line_2": "Build and scale AI applications with MongoDB",
      "subject_line_3": "Discover the latest MongoDB AI capabilities",
      "preheader_text_1": "Explore the latest MongoDB AI updates and insights.",
      "preheader_text_2": "Learn how to build production-ready AI applications.",
      "preheader_text_3": "Join our live session on scaling AI with MongoDB.",
      "from_name": "MongoDB",
      "reply_to_email_address": "noreply@mongodb.com",
      "body_para_1": "<p>Join MongoDB for a live session focused on building and scaling AI applications.</p>",
      "body_para_2": "<p>You'll learn about:</p><ul><li>AI application development</li><li>Production-ready data strategies</li><li>New MongoDB capabilities</li></ul>",
      "body_para_3": "<p>We look forward to seeing you there.<br>MongoDB Team</p>",
      "cta_text": "Register now",
      "cta_url": "",
      "eyebrow": "Virtual Event",
      "event_title": "MongoDB AI Day",
      "event_datetime": "May 15, 2026",
      "utm_source": "marketo",
      "utm_medium": "email",
      "utm_campaign": "mongodb-ai-day_15_05_2026_live",
      "utm_content": "pre-event-1"
    }
  ]
}
```

## Field rules

- The top-level `tactic_link` is the tactic URL passed in from the marketer input. Preserve it exactly as supplied. If absent or empty, omit the field rather than sending a null or empty string.
- Repeat the full email object for every planned email.
- Preserve this exact field set and spelling. Do not nest fields under `tokens`.
- `sequence` is the numeric position within the email's own type (pre-event 1, 2, 3; post-event attendee 1), starting at 1 and continuous, counting existing emails of that type. It must never contain a stage label such as `7D`, `1D`, or `1H`.
- `email_type` and `email_label` identify the email stage and type.
- `task_id` and `task_name` are the linked email task (`[studio]/references/shared/tasks.md`). Never empty, except for confirmation and waitlist, which have no task.
- `sequence`, `email_name`, `email_type`, `email_label`, and `email_launch_date` are program-level fields generated from the normalized campaign plan; they are not creative tokens supplied by the copywriter.
- `email_launch_date` is the program-level Workato send/email launch date for the email, formatted as `YYYY-MM-DD`; it is distinct from the recipient-facing `event_datetime`. Calculate it using `campaign-operations.md`.
- Composed emails: three distinct subject fields and three distinct preheader fields (`single_option: false`). Single-value emails: one of each (`single_option: true`).
- `from_name` defaults to `MongoDB`.
- `reply_to_email_address` defaults to `noreply@mongodb.com`.
- `body_para_1`, `body_para_2`, and `body_para_3` are always HTML fragments. Use `<p>`, `<a href="...">`, `<strong>`, `<em>`, `<br>`, and `<ul><li>` as needed.
- Convert Markdown links, bold, italics, and bullets to HTML. Never return Markdown in body fields.
- `cta_url` contains the approved destination with required UTM parameters when a valid destination exists; otherwise use an empty string.
- Reminder emails fill `body_para_1`, `body_para_2`, `body_para_3`, `cta_text`, `cta_url`, and `eyebrow` as defined in `[studio]/references/content/reminder-email-template.md`. `body_para_1` starts with the countdown heading. `event_title` keeps the real event name. For reminders, `cta_text`, `cta_url`, and `eyebrow` are empty strings.
- `utm_source` is always `marketo`.
- `utm_medium` is always `email`.
- `utm_campaign` uses the normalized event name and required date.
- `utm_content` is lowercase, contains no spaces, uses a hyphenated stage identifier, and ends with the exact final numeric `sequence` value (for example, `post-event-attendee-1`).
- `scope` is `all` or `single` (`[studio]/references/shared/modes-and-scope.md`).
- `mode` is `create` or `edit`, per email. `email_program_id` is empty in create and holds the existing email program in edit.
- `single_option` is a boolean for subject line and preheader together: `true` means one field (fill `_1` only), `false` means three options (`[studio]/references/shared/email-studio-load.md`).
- `email_scheduled`, `audience_secured` are always present (create defaults `false`). `schedule_time` and `schedule_time_zone` are set only when `email_scheduled` is `true`. `is_recipient_time_zone` is omitted when unset.
- Reminders: 7D, 3D and 1D by default; other durations only on request. Valid `email_type` values are in the glossary.
- Do not add any other top-level or email-level fields beyond those above.
