# Campaign operations reference

This file is the deterministic operational reference for Tactic Email Composer. It intentionally contains no copywriting guidance.

## Date rules

- **Launch date source.** Only reminder emails (7D, 3D, 1D and any other reminder) get a calculated date, from `event_start_date`, ignoring the task's own date. Every other email that has a task (pre-event, post-event, add-on) uses that task's `email_launch_date` as it is, and that is what goes to Email Studio. Pass it even if it is already past. The calculations below apply to reminders, and to an email whose task has no real date (a task just created by `add_task`).
- Every generated email object must include a `email_launch_date` program-level Workato field in ISO date format `YYYY-MM-DD`. `email_launch_date` is the calculated send/email launch date; it is separate from the recipient-facing `event_datetime` field.
- **Create mode only** (an existing reminder being edited keeps its date untouched, never shifted or dropped): 7D, 3D and 1D reminder email launch dates: calculate seven, three and one calendar day before `event_start_date`; if the result is Saturday or Sunday, move it to the preceding Friday. If the resulting date is before the execution date, the reminder is dropped (never moved), silently, before any task is created.
- Other reminder durations (2D, 4D–6D, 1H–3H) are created only on request. An N-day reminder follows the same rule; an hour reminder is dated on `event_start_date` and is never moved for weekends.
- Cancellation, postponement, know before you go and last minute: email launch date is today (next weekday if today is a weekend).
- Pre-event sequence: for `number_of_emails` promotional emails, calculate email N at seven calendar days before `event_start_date`, email N-1 at fourteen days before, and continue backward by seven calendar days so email 1 is the earliest. If any calculated date is before the execution date, re-anchor the entire sequence so email 1 is execution date plus seven calendar days and each later email is seven calendar days after it.
- Weekend promotional date: move the email launch date to the preceding Friday, but do not use the adjusted date as the next calculation anchor.
- Post-event registrant and post-event attendee email launch dates: use the same next possible working day after `event_end_date`, skipping Saturday and Sunday.
- Do not infer regional holidays.
- Calculate and record each email's due-date basis before assigning final sequence values or generating copy.
- These rules set tentative dates; they never block the workflow. When a rule cannot be met cleanly (past dates, dates after the event, end before start, ambiguous formats), follow `create-mode.md` rule B: use the closest workable date, keep the email, and continue. Reminder and promotional emails on the same day are fine.

## Inclusion rules

- Promotional emails: include exactly the positive integer `number_of_emails` from the input schema.
- Normalize an absent or empty `event_vendor` (webinar vendor details) to `none`.
- Reminders (7D, 3D, 1D): included by default in a whole-set build, for virtual and in-person events alike, whatever `event_vendor` says. Drop any whose send date has passed. Skip any that already exist in the repository. Place in the order 7D, 3D, 1D.
- Promotional emails: place after the reminder stages.
- Post-event registrant: always include; place immediately after the pre-event promotional emails.
- Post-event attendee: always include; place immediately after the post-event registrant email.
- Email order is always: 7D reminder, 3D reminder, 1D reminder, pre-event promotional emails, post-event registrant, post-event attendee, omitting any reminder that is dropped or already exists.
- `sequence` is the number within the email's own type, starting at 1 and continuous (pre-event 1, 2, 3; post-event registrant 1; post-event attendee 1; each reminder duration and each one-off type on its own). Existing emails of the type count, so a new one takes the next number. Never use labels such as `7D`, `3D`, `1D`, or `1H` as the sequence.
- Assign sequence values after applying the final inclusion rules, with no gaps within each type.
- Never add other emails.

## Reminder definitions

- 7D, 3D and 1D reminder emails: reminders sent seven, three and one day before the event to registered recipients, using the approved event details and add-to-calendar links.
- 1H to 3H reminders and other durations: on request only.
- **Plural request ("create reminder emails", no numbers):** the default is the 7D, 3D and 1D set above. Apply that rule as is, no question asked. If nothing remains, say `No reminders left to create.`
- Every reminder follows `[studio]/references/content/reminder-email-template.md`. Stage labels belong in email metadata; `sequence` remains numeric and continuous.
- Confirmation emails are not generated.

## Tracking rules

- `utm_source`: `marketo`
- `utm_medium`: `email`
- `utm_campaign`: the hyphenated event slug (rule in `[edit]/editor-parameters.md`: letters only, spaces become `-`, lowercase), then `_DD_MM_YYYY_live`, using the required event date. `email_label` is `{event_slug}-{stage}-{sequence}`, same slug
- `utm_content`: a lowercase, hyphenated stage identifier followed by the final numeric sequence, with no spaces; the numeric suffix must equal `sequence` (for example, `pre-event-2`, `reminder-7d-1`, `post-event-attendee-1`). Same rule as `[edit]/editor-parameters.md`: stage value lowercased, then `-{sequence}`, no `email` word.
- Default reply-to: `noreply@mongodb.com`
- Default from name: `MongoDB`
- Do not append UTM parameters during normalization. All generated UTM values must contain no spaces.
- During generation, append UTM parameters to `cta_url` only if that token is allowed and a valid CTA destination exists. Never add UTM parameters to calendar links.

## Token rules

- Preserve token names exactly as supplied.
- Do not invent token names, layout fields, template variants, visual variants, subjectOptions, or preheaderOptions fields.
- Keep `email_label` separate when the input schema treats it as a program-level field.
- Put the three subject choices in `subject_line_1`, `subject_line_2`, and `subject_line_3`.
- Put the three preheader choices in `preheader_text_1`, `preheader_text_2`, and `preheader_text_3`.
- Always use HTML fragments for `body_para_1`, `body_para_2`, and `body_para_3`.
- Preserve hyperlinks with `<a href="...">...</a>`, bold with `<strong>`, italics with `<em>`, and bullets with `<ul><li>`.
- Convert Markdown formatting to HTML before placing content in body tokens; never return Markdown in body tokens.
