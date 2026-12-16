# Reminder email syntax

How reminder tokens are laid out. Reminders run on the standard path ([edit]/standard-email-path.md). They are normally built by Create mode ([create]/create-mode.md), so most arrive complete and need only small edits. Use this file to:

- place brief content into the right token when the reminder exists only in the brief (Step 8 of [edit]/standard-email-path.md);
- fill a token that is blank or a placeholder;
- check, and if needed rebuild, the Add to calendar block in `body_para_3`.

Never rewrite a value that is real content, except to remove a salutation ("No salutation" in [studio]/references/shared/email-studio-load.md). Write generated text in the email's language ("Language" in [edit]/edit-mode.md). Event date, time and When/Where formats are in "When and Where lines" in [edit]/editor-parameters.md. Never write `TBC`.

## Cancellation, postponement, know before you go and last-minute change

Event cancellation, event postponement, know before you go and last-minute change emails use this file exactly as reminders do: the same tokens, placing by part, CTA text, eyebrow and banner left empty, a CTA URL in `email_cta_url` (the CTA URL rule), and the Add to calendar block at the end of `body_para_3`. Only these parts don't apply:

- **Duration:** they have no days or hours. Their stage values are `cancellation`, `postponement`, `KBYG` and `last_min` (stage table in [edit]/edit-mode.md).
- **Blank-value defaults:** the countdown heading, the subject table, the preheader example and the "is coming up!" intro are written for reminders. Don't use them. These emails normally arrive complete. If a heading, subject, preheader or intro is blank, follow the Populate rule in [edit]/editor-parameters.md (ask the requester) instead of writing reminder text. The other defaults (sign-off, From name, Reply-to, UTMs, When and Where layout) still apply.
- **Email launch date:** when the task has no email launch date, these emails use today's date, not the calculated reminder email launch date (N days or N hours before the event start). See "Email launch date" under "Standard path values" in [edit]/editor-parameters.md.
- **Last-minute change:** a small change or late detail shared after the event was announced, for example a venue change. It is not the pre-event "last chance to register" push.
- **Postponement:** the When line, `event_datetime` and calendar links use the confirmed new event date and time.

## Durations

A reminder can be any number of days from 1 to 7, or hours from 1 to 3, before the event. Take the duration from the email itself (label, UTM content, task or brief row). Stage values are `reminder-{N}D` and `reminder-{N}H` (stage table in [edit]/edit-mode.md). Keep the sequence number and UTM content the email already has; the sequence rules are in Step 7 of [edit]/standard-email-path.md.

## Heading and subject (only when blank)

| Reminder | Countdown heading | `subject_line` |
|---|---|---|
| 7 days | `7 days to go!` | `Next week! {Event title}` |
| 2 to 6 days | `{N} days to go!` | `{N} days to go! {Event title}` |
| 1 day | `1 day to go!` | `Tomorrow! {Event title}` |
| 2 to 3 hours | `{N} hours to go!` | `{N} hours to go! {Event title}` |
| 1 hour | `1 hour to go!` | `Starting soon! {Event title}` |

Preheader, only when blank: a short line pointing to the event details, for example `Here are the details for {Event title}.`

## Tokens

| Token | Holds | Default when blank |
|---|---|---|
| `body_para_1` | Countdown heading, intro (no salutation) | `<p><strong>{Countdown heading}</strong></p><p>{Event title} is coming up! Here are the details.</p>` |
| `body_para_2` | When and Where | `<p><strong>When</strong>: {Event date and time}<br><strong>Where</strong>: {Location}</p>` |
| `body_para_3` | Sign-off, then the Add to calendar block (always last) | `<p>We look forward to seeing you there!<br>The MongoDB Team</p>` followed by the calendar block |
| `event_title` | The real event name | Event title |
| `event_datetime` | Same text as the When line | Event date and time |
| `from_name` | From name | `MongoDB` |
| `reply_to_email_address` | Reply-to | `noreply@mongodb.com` |
| `utm_source`, `utm_medium` | UTM | `marketo`, `email` |
| `utm_campaign`, `utm_content` | UTM | Keep the existing value; if blank, use the UTM rules in [edit]/editor-parameters.md |

The countdown heading in `body_para_1` matches the reminder's duration. Use `Virtual` as the Where value when the event has no location.

CTA text, eyebrow and banner image aren't part of a reminder: leave them empty. A reminder still carries a CTA URL in `email_cta_url`, chosen by "CTA URL" in [edit]/editor-parameters.md.

## Add to calendar block

Build the calendar description first ("Calendar description" in [edit]/editor-parameters.md): the event description, then the CTA URL without `utm_*` parameters when it came from the content or the event landing page, never the default `https://www.mongodb.com`.

1. If `body_para_3` has a calendar block, check it with validate_calendar_links.py under scripts (`--text-file` with the token's HTML, and `--description` with the calendar description) against the confirmed event details. If it passes, keep the block unchanged.
2. If it fails (including a description that doesn't match), is missing, or a link carries UTM parameters, run calendar_links.py under scripts with `--format both` and the same `--description`. Replace the old block with the new HTML block at the end of `body_para_3` (or add it there if missing), keeping the sign-off before it. Pass the four URLs in the `event_details` calendar link fields as well.
3. Calendar links never carry UTM parameters. If the script can't run, follow "Calendar links can't be created" in [edit]/failure-handling.md.

## Placing brief content

When a reminder exists only in the brief, place its content by part, not by splitting it evenly: heading and intro in `body_para_1` (leave out any salutation); When and Where in `body_para_2`; sign-off in `body_para_3`, then the calendar block. Fill any part the brief leaves out from the defaults above.
