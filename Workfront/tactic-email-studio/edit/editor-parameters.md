# Editor parameters

Used at the launch step of both paths, and for event fields and calendar links before it. Launch rules (editor last, success message) are in edit-mode.md.

## Contents

- How to fill the call
- Tokens by email type
- What Claude may generate
- Field reference
- Confirmation and waitlist values
- Standard path values
- UTM, CTA URL and event slug rules
- Event fields and calendar links (including the calendar description)
- When and Where lines
- Restriction fields

> **Tool and names.** Every load goes through `Tactic_Email_Studio` ([studio]/references/shared/email-studio-load.md). The `email_*` field names in this file are the legacy editor names; fill the payload names using the mapping table in [studio]/references/shared/glossary.md. The rules here (sources, defaults, CTA URL, UTM, dates, calendar links) still apply unchanged.

## How to fill the call

1. Fill the payload in [studio]/references/tools/schemas/Tactic_Email_Studio.json (the legacy `email_revision_tool.schema.json` is only the old field-name mapping) as an internal working payload with verified values for the one confirmed email, task, source content, requested change, event details, and calendar links.
2. Inspect the live registered `Tactic_Email_Studio` schema and map only supported fields into the actual call. The live schema is authoritative; the reference file is a working draft. Never send unsupported fields or guessed values.
3. If a required live parameter cannot be populated, follow "Required editor parameter cannot be populated" in failure-handling.md.
4. Pass one scalar value per token; never generate variant arrays. Preserve UTF-8 text, localized copy, and emoji.
5. Body token values must be valid HTML fragments (for example `<p>`, `<strong>`, `<em>`, `<a>`, `<ul><li>`), not Markdown or complete HTML documents.
6. **Populate rule:** populate from the selected brief, retrieved automation-platform tokens, user request, the defaults below, or the values allowed under "What Claude may generate". Ask about other missing required values, such as task or program references; do not fabricate them.

## Tokens by email type

Each email type's syntax says which tokens it uses. Fill every token in the syntax; no token in the syntax is passed empty. Pass tokens outside the syntax empty, and never generate values for them. The CTA URL is the one exception: every email gets one, on both paths ("CTA URL" under "UTM, CTA URL and event slug rules").

| Email type | Syntax | Leave empty |
|---|---|---|
| Confirmation | [studio]/references/content/syntax-confirmation.md | CTA text, eyebrow, banner image |
| Waitlist | [studio]/references/content/syntax-waitlist.md | CTA text, eyebrow, banner image |
| Reminder (1 to 7 days, 1 to 3 hours) | [studio]/references/content/syntax-reminder.md | CTA text, eyebrow, banner image (unless the source already has one) |
| Event cancellation, event postponement, know before you go, last-minute change | [studio]/references/content/syntax-reminder.md (reminder rules) | CTA text, eyebrow, banner image (unless the source already has one) |
| Pre-event, post-event | The brief and template | Nothing fixed: fill the CTA (text and URL) and eyebrow as below |

Every email type passes a CTA URL, including the types that leave CTA text empty ("CTA URL" under "UTM, CTA URL and event slug rules"). The banner image is never generated; pass it only when the brief provides one.

## What Claude may generate

Claude may generate only these values. The marketer makes every other copy edit in the editor.

1. **Empty or placeholder content tokens:** any email content token that is part of the email's syntax ("Tokens by email type" above), such as `event_title`, `event_datetime`, body paragraphs, and, where the syntax has them, `eyebrow` and `cta_text`, that the source (automation-platform tokens or brief) returns empty or as a placeholder (`{{...}}`, `TBD`, `Select`, or similar). Keep generated values short and plain, follow the syntax file's defaults where there is one, and write them in the email's language ("Language" in edit-mode.md). Event display fields follow "Event fields and calendar links" below. If the source already provides a value, keep it; never overwrite or rewrite existing content.
2. **Calendar links and the calendar description:** links when none exist or the existing ones don't match the event (see "Calendar links" below); the description is built by rule, not written ("Calendar description" below).
3. **CTA URL with UTMs:** for every email whose content has no real CTA URL: the event landing page (`tactic.event_landing_page`), or the default `https://www.mongodb.com`, with the UTM parameters appended; see "CTA URL" under "UTM, CTA URL and event slug rules" below.

## Field reference

Token names in the brief/platform map to live editor fields as below. Live field names come from the registered `Tactic_Email_Studio` schema (legacy editor names; see the mapping table in [studio]/references/shared/glossary.md).

### `email_details`

| Editor field | Token | Value source | Default / generation |
|---|---|---|---|
| `email_subject_line_1` | `subject_line` | Source | Generate only if empty/placeholder |
| `email_preheader_text_1` | `preheader_text` | Source | Generate only if empty/placeholder |
| `email_from_name` | `from_name` | Source | Default `MongoDB` |
| `email_reply_to_email_address` | `reply_to_email_address` | Source | Default `noreply@mongodb.com` |
| `email_body_para_1`, `_2`, `_3` | `body_para_1`–`3` | Source (brief-only: pre-event and post-event split evenly; reminders, cancellation, postponement, know before you go and last-minute change placed by part per [studio]/references/content/syntax-reminder.md; Step 8 of standard-email-path.md) | Generate only if empty/placeholder |
| `email_cta_text` | `cta_text` | Source | Generate only if empty/placeholder and the syntax has a CTA |
| `email_cta_url` | `cta_url` | Source | Always passed, for every email: CTA URL rule below (content, then event landing page, then default) |
| `email_banner_image` | `banner_image_url` | Brief source only | — |
| `email_eyebrow`, `email_event_title`, `email_event_datetime` | `eyebrow`, `event_title`, `event_datetime` | Source | Event title and datetime always passed; eyebrow only where the syntax has one; see "Event display fields" |
| `email_utm_source` | `utm_source` | Source | Default `marketo` |
| `email_utm_medium` | `utm_medium` | Source | Default `email` |
| `email_utm_campaign` | `utm_campaign` | Source | UTM rule below |
| `email_utm_content` | `utm_content` | Source | UTM rule below |
| `email_stage`, `email_type` | — | Stage table under "Identify the email family and route" in edit-mode.md | — |
| `email_sequence` | — | Path values below | — |
| `email_label`, `email_task_link`, `email_task_id`, `email_task_name` | — | Path values below | — |
| `email_marketo_program_id` | — | Path values below | — |
| `email_template`, `email_layout`, `email_template_found`, `email_layout_found` | — | Template detection (Step 11 of standard-email-path.md). Confirmation and waitlist: found flags `true` (template and layout are preset; detection is skipped). Reminders, cancellation and postponement: `false` (detection is skipped). Never asked and never stops: pass `false` when nothing names them. | — |
| `metadata_event_slug` | — | Event slug rule below | — |
| `audience_secured`, `email_scheduled`, `schedule_time`, `schedule_time_zone`, `is_recipient_time_zone` | — | Passed exactly as the task returns them. No checks, no locks, no pop-ups | — |
| `email_name` | — | Confirmation/waitlist: built from the tactic title ("Confirmation and waitlist values"). Standard: verified context | Standard: ask if required and unknown (Populate rule) |
| `email_launch_date` | — | The email launch date. Standard path: a reminder's date is always calculated from the event start (the task's own date is ignored); every other email uses its task's email launch date; if the task has none, a cancellation, postponement, know before you go or last-minute change uses today's date ("Email launch date" under "Standard path values"). Confirmation and waitlist: verified context only | Otherwise ask if required and unknown (Populate rule) |
| `email_state`, `email_locale`, `email_language` | — | Verified context only | No rule; ask if required and unknown (Populate rule) |
| `email_recipient_greeting` | — | Never passed and never asked for: no salutation reaches Email Studio ([studio]/references/shared/email-studio-load.md, "No salutation") | — |

### `event_details`

`event_time_start_local`, `event_time_end_local`, `timezone`, `location`, `description`, `calendar_links_google`, `calendar_links_outlook_365`, `calendar_links_outlook_com`, `calendar_links_yahoo`: see "Event fields and calendar links". `description` is the calendar description ("Calendar description" below): the same text passed to calendar_links.py and [studio]/scripts/validate_calendar_links.py.

### `tactic_details`

`tactic_link`, `tactic_marketo_program_id` (the tactic program ID), `tactic_title`, `brief_document_id`, `tab_name`: from the verified lookup and selections; ask if required and unknown (Populate rule).

**Brief document link:** whenever a brief is passed to the editor, always pass the full brief document link, never a bare document ID. This applies to `brief_document_id` (keep the registered field name; its value is the full link), `brief_document_url`, and any live-schema field that carries the brief.

- If a full Google Doc link is already known (given by the requester or returned by a tool), pass it as is.
- If only the document ID is known (for example `tactic.brief_document_id`), build the link as `https://docs.google.com/document/d/<BRIEF_DOCUMENT_ID>/edit`.
- Link to the whole document, not a single tab. The selected tab goes in `tab_name`.
- If no brief ID or link is known, follow the Populate rule. Never invent a link.

This rule covers the editor call only. Lookup calls keep their own inputs: `tactic_from_email_brief` takes the bare ID in `brief_id`, and Glean queries refer to the document by ID.

**Author:** the editor's author parameter (`task_author` in this reference; use the live schema's author field name) is required on every launch. The task author and the tactic author are the same person; the name only shows which record it came from (`task_author` from a task, `tactic_author` from the tactic). Pass whichever the lookup returns: `tactic.tactic_author` on the confirmation and waitlist path; on the standard path, the task's author if returned, otherwise the tactic's. If neither is returned, follow the Populate rule.

## Confirmation and waitlist values

Field-by-field sources are in Step 6 of confirmation-waitlist-path.md. These values are fixed for both families:

- `email_sequence: 1` (always).
- `email_task_link: "confirmation"` or `"waitlist"`. Never leave it empty and never ask the user for a task link; the backend reads this value instead of a link.
- `email_task_id: ""`. Leave the other task fields blank except as noted here.
- **Event slug (every path):** build it from `tactic.tactic_title`. Keep only English letters (A–Z, a–z) and spaces; drop digits and every other character; replace each run of spaces with one `-`; trim leading and trailing `-`; lowercase. Example: `MongoDB 6.0: A Farewell & What's Next` → `mongodb-a-farewell-whats-next`. Use it for `metadata_event_slug` and for any UTM value that must be generated. Standard path uses the same hyphen form.
- **Email label:** use the returned `marketo_program_body.email_label` as is. Only when it is blank or a placeholder, build it as `{event_slug}-{stage}-1`, for example `mongodb-a-farewell-whats-next-confirmation-1` or `mongodb-a-farewell-whats-next-waitlist-1`. Never build it from the program name.
- `email_name` and `email_task_name`: the same value as the email label. This is also the name in the one-line load result
- `email_stage` / `email_type` from the stage table under "Identify the email family and route" in edit-mode.md; `email_utm_content: "{stage}-1"` (see the `utm_content` rule below) when the response leaves it blank.
- `tactic_marketo_program_id` and `email_marketo_program_id`: the tactic program ID.
- `email_template_found: true`, `email_layout_found: true`. The template and layout for these emails are already set in the tactic's program, so treat them as found. Do not query the brief for a template and do not report `No template`.
- **Flags:** confirmation and waitlist have no task. Pass `email_scheduled: false` and `audience_secured: false`.

## Standard path values

- `email_sequence`: the value decided in Step 7 of standard-email-path.md. Require one integer; never invent it.
- `email_task_link`: the actual task link, with the task's ID (`email_task_id`) and name (`email_task_name`). It is never empty; if no task is selected or linked, follow "No task selected or linked" in failure-handling.md.
- `email_label`: the task's label or `{event_slug}-{stage}-{sequence}`.
- `email_marketo_program_id`: the task program ID when the email has one.
- **Email launch date (`email_launch_date`):** Always pass it as `YYYY-MM-DD`. Set it silently; don't ask the requester to confirm it.
  1. **The task has an email launch date:** use the task's `email_launch_date` (from `get_tactic_details`) as is. Never recalculate or replace it. Exception: a reminder task created in this session gets the tool's 14-day default, which isn't a real email launch date. Use the calculated date in item 2 instead.
  2. **The task has no email launch date and the email is a reminder (edit mode: never shift, drop or change dates; the Friday shift and the drop-if-past rule are create-mode only):** calculate it from the confirmed event start date and time (Step 9 of standard-email-path.md), in the event's own timezone:
     - **N-day reminder** (`reminder-{N}D`, N = 1 to 7): the event start date minus N calendar days. For an event starting Wednesday, November 18, 2026, the 7-day reminder is due 2026-11-11 and the 1-day reminder 2026-11-17.
     - **N-hour reminder** (`reminder-{N}H`, N = 1 to 3): the date of the event start time minus N hours. This is usually the event day; it is the day before only when the event starts less than N hours after midnight.
     - Use only the event start. Never use the event end, the email's send time, the task's creation date or today's date.
     - Don't move dates that fall on a weekend. A Saturday or Sunday date is passed as is; there is no shift to Friday.
     - If the calculated date is already in the past, pass it as is. Don't change it, warn about it or stop.
     - If the event start isn't confirmed yet, confirm it first ("Event data missing or unclear" in failure-handling.md). Never guess an email launch date.
  3. **The task has no email launch date and the email is a cancellation, postponement, know before you go or last-minute change:** use today's date (the current date when the editor is launched).
  4. **The task has no email launch date and the email is pre-event or post-event:** no calculation. Use verified context only; if the live editor requires the field, follow the Populate rule.

## UTM, CTA URL and event slug rules

- `utm_campaign`: `{event_slug}_{DD_MM_YYYY}_live`.
- `utm_content`: the stage value from the stage table in edit-mode.md, lowercased, then `-{sequence}`. Examples: `confirmation-1`, `pre-event-2`, `reminder-7d-1`, `reminder-2h-2`, `post-event-attendee-1`. No `email` word, no spaces, underscores become hyphens (`pre_event` → `pre-event`, `last_min` → `last-min`, `KBYG` → `kbyg`). `email_type` keeps its stored form (`reminder-7D`); only `utm_content` is lowercased. This is the one rule for both create and edit.
- `event_slug` (`metadata_event_slug`): take it from the existing `utm_campaign` (the part before `_DD_MM_YYYY_live`); otherwise build it with the hyphen rule above (letters only, spaces become `-`, lowercase); if neither works, ask.
- **CTA URL (`email_cta_url`):** every email carries one, on both paths: confirmation, waitlist, reminders (days and hours), event cancellation, event postponement, know before you go, last-minute change, pre-event and post-event (registrants and attendees). Choose it in this order and stop at the first that applies:
  1. **Content:** the CTA URL already in the email's content (automation-platform tokens, the brief, or content the requester pasted). Keep it exactly as is.
  2. **Event landing page:** otherwise, `event_link` from `result.tactic_details[0]` (`get_tactic_details` on the standard path; `get_confirmation_email_content` or `get_waitlist_email_content` on the confirmation and waitlist path), if present and not blank, `TBC`, `TBD` or a `{{...}}` placeholder. Append the UTM parameters.
  3. **Default:** otherwise, `https://www.mongodb.com`. Append the UTM parameters.
  - **Appending UTMs:** add `utm_source`, `utm_medium`, `utm_campaign` and `utm_content`, after `?` (or `&` when the link already has a query string). Missing UTM values follow the rules above.
  - A content CTA URL that is blank or a placeholder (`TBC`, `TBD`, `{{...}}` and similar) doesn't count; go to the next source.
  - Never pass it empty, and never take it from anywhere other than these three sources. Never ask the requester for an event landing page or a CTA URL: this rule adds no questions, pop-ups or stop codes.
  - Pass it in `email_cta_url` only. `join_url` in [studio]/references/tools/schemas/email_revision_tool.schema.json isn't in the live editor schema.
  - CTA text, eyebrow and banner image keep their own rules; CTA text only where the syntax has a CTA (pre-event and post-event).
  - Note which source was used: it decides whether the URL goes in the calendar description ("Calendar description" below).
- Calendar links never carry UTM parameters.

## Event fields and calendar links

### Event display fields

Always pass `email_event_title` and `email_event_datetime` to the editor, even when the selected template doesn't use them, so the marketer can switch templates without losing them. Pass `email_eyebrow` only for emails whose syntax has an eyebrow (pre-event and post-event, or a reminder whose source already has one); leave it empty for confirmation, waitlist and reminders otherwise ("Tokens by email type").

Where event details come from:

- **Confirmation and waitlist:** the `marketo_programs` event fields in the lookup response (Step 4 of confirmation-waitlist-path.md). These emails return no event title or event date/time token, so always build both. They have no eyebrow.
- **Standard path:** the selected source (automation-platform tokens or the brief). If that source returns a display field empty or as a placeholder (`{{...}}`, `TBD`, `Select`, and similar), build it from the confirmed event details.

Never call another tool to look up event details. If a detail needed below or for the calendar links is missing, ask the requester (see "Event data missing or unclear" in failure-handling.md).

- `event_title`: the event title.
- `event_datetime`: the same text as the When line (see "When and Where lines" below), for example `Friday, May 15, 2026 at 9:00 AM PT`.
- `eyebrow` (only where the syntax has one): the event format, worked out from the event location. Never ask the requester for it.
  - Blank location, a URL, or online wording (virtual, online, webinar, Zoom, Teams and similar) → `Virtual event`.
  - A venue or street address → `In-person event`.
  - A venue plus a join URL or online wording → `Hybrid event`.

These are generated values under "What Claude may generate"; generate nothing beyond what that section allows.

### Calendar links

The editor needs all four links: Google, Outlook 365, Outlook.com and Yahoo. Read [studio]/references/content/calendar-links.md. Confirmation and waitlist always generate them and never validate (confirmation also replaces the HTML block in `body_para_3`). Reminders, cancellation, postponement, know before you go and last-minute change emails validate the block in `body_para_3` first (rules 1 and 2).

Choose the CTA URL and build the calendar description ("Calendar description" below) before validating or generating any links.

1. **Links exist in the email:** don't reuse them as-is. Validate them with [studio]/scripts/validate_calendar_links.py against the confirmed event details (title, start and end date/time, timezone, location) and the calendar description (`--description`, passed in every validation call). The script reads each link's times, converts them to the event's timezone and compares; never open the links to check them. If all four pass, reuse them unchanged.
2. **Any link fails** (for example the event tokens were updated but the links weren't), **any link is missing**, **a link carries UTM parameters, or a link's description doesn't match the calendar description:** regenerate all four with [studio]/scripts/calendar_links.py from the confirmed event details and the calendar description.
3. **No links found:** generate all four the same way, with the calendar description.
4. **Any required event detail is missing or `TBC`, or details conflict between sources:** follow "Event data missing or unclear" in failure-handling.md before generating or replacing links. The description is optional: never ask for it.

### Calendar description

The same text goes in `--description` for both scripts and in `event_details.description`, so the editor fields and the calendar links agree. Build it for every family that gets calendar links:

1. **Event description:** the event's description (`EventDescription`; on the standard path, the event description from verified context) when it is real content. Blank, `TBC`, `TBD` and `{{...}}` placeholders count as none. A virtual event's join URL is added as in [studio]/references/content/calendar-links.md.
2. **CTA URL:** add it only if it came from the email's content (source 1) or the event landing page (source 2) under "CTA URL". Never add the default `https://www.mongodb.com`, with or without UTMs or a trailing slash, whatever its source.
   - Remove every `utm_*` parameter from this copy (drop the `?` when no parameters remain); keep the rest of the URL as is. `email_cta_url` keeps its UTMs, and calendar links still never carry UTM parameters.
   - Put it on its own line after the event description. With no event description, the description is just the URL. Add no label before it, so nothing needs translating.
   - If the same URL (ignoring `utm_*` parameters) is already in the description, for example as the join URL, don't repeat it.
3. **No qualifying URL:** the description stays as before (the event description and any join URL, or empty).

Example: event description `Hands-on Atlas workshop.` and CTA URL `https://events.mongodb.com/atlas-day?utm_source=marketo&utm_medium=email` from the event landing page give the description `Hands-on Atlas workshop.` + new line + `https://events.mongodb.com/atlas-day`.

Use the confirmed values everywhere: `email_event_datetime`, `event_details` and the calendar links must agree.

## When and Where lines

The syntax files place a When and a Where line in the body. Build them from the confirmed event details:

- **When:** the start date and time only, in the event's own timezone, formatted `{Weekday}, {Month} {D}, {YYYY} at {h:mm} {AM/PM} {TZ}`, for example `Friday, May 15, 2026 at 9:00 AM PT`. Use the short timezone the requester would recognise (for example `PT`, `ET`, `GMT`, `IST`). No end time, and no conversion to another timezone.
- **Where:** the event location as given. Use `Virtual` when the location is blank, a URL, or online wording.
- `email_event_datetime` uses the same text as the When line.
- Keep the labels `When` and `Where` in the email's language; translate them only when the email's language changes ("Language" in edit-mode.md).

## Restriction fields

None. The skill sets no restriction fields. Task flags pass through as returned (see "Always send the whole schema" in [studio]/references/shared/email-studio-load.md).
