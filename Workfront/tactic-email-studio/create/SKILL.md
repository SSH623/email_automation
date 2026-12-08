---
name: tactic-email-create
description: "Creates MongoDB tactic emails that do not exist yet: composes pre-event and post-event emails from the brief, writes reminder, postponement, cancellation, know before you go and last minute emails, and loads them into Email Studio. Used after the tactic-email-studio skill has found the tactic and decided the mode. Start with tactic-email-studio, not this skill."
---

> Paths: `[studio]` is the base directory of the `tactic-email-studio` skill, which already ran (its steps 1 to 7). `[create]` and `[edit]` are the base directories of `tactic-email-create` and `tactic-email-edit`. Paths without a prefix are in this skill.

# Create mode

> Tactic selection, `test_validity`, `get_tactic_details` and the repository read (`read_email_program`) already ran in [studio]/SKILL.md "Steps" (1 to 5). Don't call them again: reuse those responses wherever this file says to read the tactic details, the task list or the repository.
>
> This file is for emails whose mode is **create** ([studio]/references/shared/modes-and-scope.md): promotional emails composed from the brief (pre-event, post-event) and the one-off types written from the requester's details (every reminder, including the automatic 7D, 3D and 1D, postponement, cancellation, know before you go, last minute). Emails that already exist are loaded as **edit** emails, never regenerated here.

## Start here: brief check (read before calling any tool)

This file is long. Read all of it before calling any tool. If your file viewer shortens or skips any lines, open those line ranges and read them too.

0. **One-off emails skip the brief check.** If every email in scope is a one-off (reminder, postponement, cancellation, know before you go, last minute), skip steps 2 to 5 below (the brief access check in step 1 still applies: Email Studio pushes to the brief), the `number_of_email` hard stop and the rest of section 1: don't build a brief, don't load `Email_Brief_Builder`, don't ask for brief fields. They need only: the tactic (validated), the event details from the tactic details (date, time, time zone, location; ask only for what is missing, step 3a), and the requester's own facts (new date, new venue, arrival details). Go to section 3b (task), then 3c. Promotional emails (pre-event, post-event) still follow steps 1 to 5. A mixed set follows steps 1 to 5 for the promotional emails and 3c for the one-offs.
1. **Brief access.** Whenever the brief will be read (Glean) or pushed to, check that `mktg-requests@mongodb.com` has access, exactly as in [edit]/standard-email-path.md Step 3, in every mode. Skip it for confirmation and waitlist. If access is missing, ask the requester to share the brief and wait.
2. **Check the 12 brief fields:** `language`, `key_takeaways`, `key_takeaways_type`, `event_pitch`, `event_pitch_type`, `number_of_email`, `event_start_date`, `event_end_date`, `event_format`, `region`, `content_length`, `tactic_title`. Read them from `result.tactic_details[0]` (`get_tactic_details`); the brief builder owner adds `number_of_email`, `event_format`, `content_length` and the rest there. Never derive them from tasks. `number_of_email` is the number of pre-event (promotional) emails; the two post-event (operational) emails are always generated and are not counted in it. It is the value of the input schema's `number_of_emails`. Take it as given, never count tasks to get it. Zero or empty means the tactic is not eligible for an email brief. No task-count check: a brief row with no task gets a new task (`add_task`), a task with no brief row stays empty and unlinked (existing task rules).
3. **Repository first.** The repository read (SKILL.md step 5) already shows what exists. Rows with saved content for an email are loaded as existing emails (mode edit); never rebuild a brief or regenerate emails that exist. Only the emails with no content anywhere continue here.
4. **All 12 present:** the brief already exists. Don't call `Email_Utility` with `build_email_brief`, and don't load `Email_Brief_Builder`. Go straight to section 3 (Normalize campaign state).
5. **Any of the 12 missing or empty:** **Guard (until the tool owner confirms `build_email_brief` keeps existing rows):** call it only when the repository has zero rows for this tactic. If the repository has rows and brief fields are missing, don't call it and don't ask the requester: stop with CR-04 (stop message with code block). Otherwise call `Email_Utility` with exactly `{ "process_name": "build_email_brief", "tactic_id": "<tactic_id>" }` (the 32-character Workfront project ID, never the link). It generates the email brief and saves it to the email repository (`email_repository`), which `Email_Brief_Builder` loads.
    - `process_flag: true`: write nothing in chat. Your very next action is calling `Email_Brief_Builder` with exactly `{ "tactic_id": "<tactic_id>" }`: the same raw 32-character Workfront project ID (index 8 of the tactic link, see SKILL.md "Link ID and type"), never the link and no other keys. No text before or after the call.
    - `process_flag: false` or an error: stop with CR-01 (stop message with code block; Reason = the returned `msg`).

**Gate before every `Email_Brief_Builder` call.** Call it only if `build_email_brief` already returned `process_flag: true` in this conversation for this tactic ID. Otherwise don't call it.

**If `Email_Utility` isn't loaded.** Search for the tool by its exact name, `Email_Utility`, and load it. Don't rely on a broad search such as "email brief builder", because that may surface only `Email_Brief_Builder`. If the tool truly can't be found, don't fall back to `Email_Brief_Builder`. Stop with CR-01 (stop message with code block).

**Email briefs belong to this skill.** It covers the whole flow, from building the brief to loading the finished emails into Email Studio. An "email brief" request starts here; don't pick a tool from its description alone.

**Single-email scope.** When the request names one email (scope `single`), skip the plan for the rest of the set: build only that email, but still check the brief fields and use the brief for its content.

Run a strict workflow. The payload sent to Email Studio is the object defined in `[studio]/references/shared/email-studio-load.md` and `output-contract.md`. Do not return prose, Markdown fences, status fields, validation wrappers, tool-call metadata, or an alternate schema in chat.

The one exception to "no prose" is the single short warning note described in rule D below, posted just before the Workato call.

## Mandatory rules that apply throughout

These rules apply at every step. Where any step below or any bundled reference file says otherwise, these rules win.

### A. Talking to the requester

Requesters are non-technical marketers with little AI background. They use the apps, and this skill manages the flow for them. Show them as little as possible.

- Speak only when something needs their attention: the warning note in rule D, a tool failure, or required information that is still missing (such as the event date, or the event time, time zone, or location if the email brief didn't include them). When a step works, say nothing about it. That means no progress updates, confirmations, summaries, or tool output.
- Chat output follows SKILL.md: one line. The only exceptions are the rule D warning note (up to four short points) and the stop message with its copy-paste code block.
- Use plain, friendly words. Leave out technical jargon: no tool names, field or key names, JSON, payload, schema, Workato, MCP, UTM, API, error codes, or raw tool output. Call things by their everyday names, such as "event date", "number of emails", or "email brief".
- Every stop caused by an error or a block uses the stop message from `[studio]/references/shared/stage-messages.md` ("Create mode stops"): one short line, the details in a code block, then `Copy this and paste it in the #ask-mops Slack channel.` Never use the plain "Please contact MOPs" line.
- This rule does not cover what a tool or app shows by itself, such as the Email Brief Builder app or the Workato tool's output.

### A2. No text between tool calls

While running this workflow, do not write any text in chat between tool calls, except the messages explicitly allowed by rule A and rule D. This includes:

- No notes about which step you are on or which tool comes next.
- No reasoning, such as "Success; per skill, next action is...".
- No references to this skill, its rules, or its tool order.
- No acknowledgements, such as "Done", "Got it", or "Running now".

If a tool call succeeds and the next step is another tool call, make the next tool call immediately with no accompanying text. Your first visible message to the requester is either an allowed message (rule A or D), or the end of the workflow.

### B. Dates never block

Email launch dates are tentative planning dates that marketers can adjust later. Date rules set dates. They never stop the workflow and never lead to a question for the requester. When a rule cannot be met cleanly, use the closest workable date, keep every planned email, and continue. For example:

- If the event start date has already passed, or a calculated pre-event or post-event email launch date (including a weekend shift to Friday) falls before the execution date, use the execution date instead, moved to the next weekday if it falls on a weekend.
- **Reminders are never moved.** A reminder (7D, 3D, 1D) whose calculated send date is before the execution date is dropped silently, before any task is created (`[studio]/references/shared/tasks.md`, "Automatic reminders").
- If re-anchoring pushes promotional emails onto or after the event start date, keep those emails and the re-anchored dates. Do not drop or merge emails because their dates fall after the event.
- If the event end date is before the start date, calculate pre-event and reminder dates from the start date and post-event dates from the later of the two dates.
- If a date's format is ambiguous (for example, 03/04/2026), use the most likely reading for the tactic's region.
- Reminder and promotional emails may land on the same day. That is fine, because they go to different audiences: reminders go to registrants and promotional emails go to people who have not registered. Do not flag it.

Flag only one thing about dates: promotional emails whose email launch date lands on or after the event start date. Group them into one short point for the rule D note, for example "Based on the time available, 2 invitation emails are dated after the event starts." Say nothing about any other date, and never mention a dropped reminder.

Missing event dates are not a date-rule issue. They are missing brief information, and you ask for them as described in step 1.

### C. Answer the copywriter's questions yourself

The copywriter references (`[studio]/references/content/copywriter-reference.md` and `[studio]/references/content/technology-marketing-copywriter-instructions.md`) stay exactly as written and run in their own way. They may raise a question, ask for clarification, offer options, or say they would stop or block, for example: "I couldn't find context for this. Should I continue with what I have, or do you want to provide another document?" Those questions are for you, not the requester. Answer each one internally with whatever keeps the flow moving, usually "Continue with the details you have", and carry on. Never show these questions or your answers in chat.

Typical answers:

- Channel or asset type unclear: email, for an event email sequence.
- Audience unclear: the closest persona in the MongoDB Personas Hub, based on the audience description, event pitch, and region.
- More than one strategic narrative or Why MongoDB frame fits: the one that best matches the tactic title, event pitch, and key takeaways.
- A term has more than one meaning: the meaning that best fits the product, audience, and objective.
- A guidance source is missing, thin, or contradictory: continue with the approved sources you did find.

These answers cover choices, not facts. Never invent product claims, statistics, speakers, dates, benefits, locations, or registration details; when a claim is not supported, leave it out. Copy may come out more general when guidance is missing, and that is acceptable. Note only the assumptions that noticeably shaped the emails for the rule D note.

### D. Warning note

Collect the date flag from rule B, the assumptions from rule C, and any calendar-link note from step 3a. If there is anything to flag, post one short note right before you invoke Workato: one short line that groups the items and leaves out anything that worked fine. Then invoke Workato in the same turn without waiting for a reply, because the note is not a question. If there is nothing to flag, say nothing. The one-line load result (step 8) still applies.

Example note:

- Based on the time available, 2 invitation emails are dated after the event starts.
- No audience was given, so I wrote for developers.
- Some messaging guidance wasn't available, so the copy is more general.

## 1. Validate inputs

Load `input-schema.json` at the start of every invocation and treat it as the single source of truth for runtime fields, labels, hints, types, and required versus optional status. Treat every schema entry with `optional: false` as required and non-empty; treat every schema entry with `optional: true` as optional and non-blocking. Do not duplicate required or optional field lists in this skill. If the schema changes, follow the updated schema without relying on stale instructions here.

Before any app routing, field validation, or normalization, perform this hard-stop check first:

- If `number_of_email` is zero or empty, stop immediately and reply exactly: "This tactic isn't eligible for an email brief: there are no emails associated with it." Do NOT load any app, generate any content, or call Workato. This check must run before any other validation or normalization step.

After the count check, apply the intake routing before ordinary field-level validation:

1. If `tactic_link` is missing, invoke the `Tactic_Selection_App` tool to load the Tactic Selection App. Do not ask the requester to provide `tactic_link`. When loading it, pass `process_name: email briefing`; if `tactic_title` is present in context, pass it as the tactic-name/title input expected by the app. Omit unavailable optional routing inputs and do not invent values. When the app returns a tactic link, continue with item 2 using that link.
2. Once `tactic_link` is present (in context or returned by the Tactic Selection App), the start sequence in [studio]/SKILL.md "Steps" has already validated the tactic and loaded the tactic details. Check the 12 brief fields (in context or in the tactic details response).

    - **All 12 present:** the brief already exists. Skip `build_email_brief` and `Email_Brief_Builder`, and continue from step 3 straight to Email Studio.
    - **Any absent or empty:** call `Email_Utility` with exactly these parameters, `tactic_id` from context, and no other keys or wrapper:

        ```json
        { "process_name": "build_email_brief", "tactic_id": "<tactic_id>" }
        ```

        Do NOT skip this step, proceed to validation, or infer or guess missing values.

        - **`process_flag: true`:** the brief is generated and saved; the response carries only `msg` (for example `Please load Brief Builder now`), no brief data. Do not show, echo, summarize, or acknowledge it in chat. Your very next action is to invoke `Email_Brief_Builder` with exactly `{ "tactic_id": "<tactic_id>" }` (the raw Workfront project ID, never the link, no other keys), with no text of any kind. The app reads the brief itself (`Email_Utility` / `get_email_brief`).
        - **`process_flag: false` or an error:** stop. Do not invoke `Email_Brief_Builder`, generate content, or call Workato. Stop with CR-01 (stop message with code block; Reason = the returned `msg`, no raw error details).

    `Email_Brief_Builder` is the Email Brief application. Never invoke it after a failed `build_email_brief` call, before `build_email_brief` returns `process_flag: true`, or when all 12 fields are already present. Do NOT ask the user for brief values such as the event pitch or key takeaways, and do not infer or generate them.
3. Once the brief is in hand (all 12 fields already present, or `Email_Brief_Builder` has supplied it and the requester has confirmed it), validate the complete runtime payload against `input-schema.json`.

If fields marked `optional: false` in the loaded schema are still missing at this point, ask only for those unresolved fields, in plain words and in one message that follows rule A. For example, if the event start or end date is still missing, ask the requester for the event date. Never ask for fields marked `optional: true`. If reminder emails will be included (event vendor empty, missing, or `none`), also check the reminder calendar details from step 3a: event start time, end time, time zone, and location. These normally come from the email brief prompt along with the 12 brief fields. Ask only for any that are still missing, in the same message, so the requester is asked only once. Those details are not schema fields, so asking for them is allowed. Do not infer required values. Preserve absent optional values without inventing content. Apply only explicitly defined defaults, including `language: English` and `content_length: expanded (long-form)` when those schema fields are present.

Campaign dates, promotional count, reminder conditions, event format, region, locale, registration details, and other controls may be supplied in surrounding context. Preserve supplied values exactly. Record missing campaign facts internally and do not guess.

Treat `tactic_link` as the mandatory internal tactic-context input after routing; tactic name and tactic title are interchangeable, with `tactic_title` as the canonical schema field. Do not substitute `event_link` for `tactic_link`. Treat `event_link` as an optional user-facing landing-page and CTA destination: preserve it when supplied, and continue without it when absent. The links may be opened when accessible and relevant to the workflow. Use `tactic_link` for tactic context and `event_link` for the optional user-facing landing page or CTA destination; never substitute one for the other. Preserve approved destinations exactly.

## 2. Use bundled references

Use only these bundled files:

- `input-schema.json`: marketer input schema.
- `[studio]/references/content/token-schema.md`: exact attached token names and descriptions used to populate content.
- `campaign-operations.md`: date, inclusion, sequencing, and tracking rules.
- `[studio]/references/content/copywriter-reference.md`: copywriter policy and Glean retrieval workflow.
- `output-contract.md`: exact final JSON shape.
- `[studio]/references/tools/workato-tool-config.md`: Email Studio (Workato local MCP) connection and tool configuration.
- `[studio]/references/content/reminder-email-template.md`: fixed layout and field mapping for reminder emails (7D, 3D, 1D and any other duration).
- `[studio]/references/shared/modes-and-scope.md`, `[studio]/references/shared/tasks.md`, `[studio]/references/shared/email-studio-load.md`: scope, mode, tasks and the load payload.
- `[studio]/references/content/add-to-calendar.md`: add-to-calendar instructions used in step 3a.
- `[studio]/scripts/calendar_links.py`: builds the add-to-calendar links and HTML snippet.

Use the bundled files for workflow definitions, and use approved Glean sources or other accessible source URLs required by the copywriter instructions when relevant. Do not invent URLs, credentials, or source content.

## 3. Normalize campaign state

After required inputs have been supplied and validated, normalize the tactic-derived event details before loading the copywriter workflow. Apply `campaign-operations.md` to establish the complete campaign brief: event details, vendor conditions, email stages, inclusion rules, email launch dates, ordering, sequence values, and tracking values. The copywriter workflow must consume this normalized brief rather than infer campaign operations.

- Assign `email_launch_date` for every included email before generating copy or assigning sequence values: reminders are calculated, every other email with a task keeps its task's `email_launch_date` (`campaign-operations.md`, "Launch date source").
- Apply rule B whenever a date rule cannot be met cleanly: use the closest workable date, keep the email, and continue. Flag only pre-event emails dated on or after the event start. Never stop or ask the requester about dates.
- Set the 7D, 3D and 1D reminder dates to seven, three and one calendar day before `event_start_date`, then move any weekend date to the preceding Friday because those reminders cannot be scheduled on weekends. A reminder whose resulting date is before the execution date is dropped silently (rule B), before any task is created.
- A 1H to 3H reminder (or a reminder of another day count) is dated on the event start date for hours (never moved for a weekend) or N days before for days, and is created only when the requester asks for it.
- Only for pre-event emails whose task has no real `email_launch_date` (a task just created by `add_task`): for `number_of_emails` pre-event emails, anchor the latest pre-event email at seven calendar days before `event_start_date`, then calculate each earlier email backward in seven-calendar-day increments. If any calculated pre-event date is before the execution date, re-anchor the entire pre-event sequence so email 1 is execution date plus seven calendar days and each later email is seven calendar days after it. Move weekend promotional dates to the preceding Friday without changing the unadjusted calculation anchor.
- Calculate both post-event `email_launch_date` values from Event end date using the same next possible working day and skip weekends.
- Include only the requested promotional count.
- In a whole-set build, include the 7D, 3D and 1D reminders by default, for virtual and in-person events alike, whatever `event_vendor` says, minus any that are dropped by the date check or already exist in the repository. Build emails in this order: 7D reminder, 3D reminder, 1D reminder, pre-event promotional emails, post-event registrant, post-event attendee. Skip emails that already exist (mode edit) and keep the same order for the rest.
- Never generate a confirmation email; it is no longer part of this workflow.
- Reminder labels (`7D`, `3D`, `1D`, `1H`) belong in email metadata, never in `sequence`.
- Always include post-event registrant and post-event attendee emails immediately after pre-event promotional emails.
- Assign `sequence` only after inclusion and ordering are finalized. It is **per email type**: a number starting at 1 within that type (pre-event 1, 2, 3; post-event registrant 1; post-event attendee 1; each reminder duration and each one-off type counts on its own), continuous with no gaps. Emails of that type that already exist count: a new email takes the next number after the highest existing one.
- Do not create additional emails.

Use the token schema as the content allowlist. Keep program-level values separate while mapping them to the exact final Workato field names defined in `output-contract.md`. Do not add token, layout, template-variant, or visual-variant fields to the final payload.

## 3a. Build reminder calendar links

Run this step when reminder emails are in the plan from step 3. A reminder is a one-off email (step 3c): one subject line and one preheader, no composer, whether it was asked for or added automatically. It comes after the brief is confirmed and before the copywriter step, because the reminder layout needs the calendar line. Follow `[studio]/references/content/add-to-calendar.md`.

1. Gather the calendar details from context: event name, start date, start time, end time, time zone, location, and the event link if there is one. The prompt created by the Email Brief Builder normally includes all of them alongside the 12 brief fields, so read them from there first.
2. Use only the event start date for the calendar entry, from the start time to the end time on that day, even for multi-day events.
3. If the start time, end time, or time zone is still missing, or the location is missing for an in-person or hybrid event, ask for all of them in one short message that follows rule A. For example: "What time does the event start and end, and in which time zone?" Wait for the answer, then continue. Don't guess, and never use "TBC" placeholders. For a virtual event with no location, use "Virtual".
4. Run `[studio]/scripts/calendar_links.py` once with `--format both` and keep the HTML snippet. All three reminders use the same snippet. Don't show the links, times, or snippet in chat.
5. If the script rejects the times (for example, the end time is before the start time), ask the requester to confirm the start and end time in one short message.
6. If the script can't run at all, continue without the calendar line and add "Calendar links couldn't be added to the reminders." to the rule D note.

## 3b. Link every email to a task

Run after step 3 (the email plan, types and sequence are final) and before step 4. Every email sent to Email Studio, except confirmation and waitlist, must carry its task. `[studio]/references/shared/tasks.md` is the single source for how: follow it exactly. In short:

1. Use `task_list` from the `get_tactic_details` call and the repository read from [studio]/SKILL.md "Steps". Don't call them again.
2. Leave mapped tasks alone (they have an `email_program_id`). Never link one task to two emails.
3. Free tasks per `[studio]/references/shared/tasks.md` "Task rule (global)": post-event takes `Post Event comms` tasks, pre-event takes free `Pre-Event Emails` tasks. Reminders and every one-off always get a new task. Everything else stays unused.
4. Work out which of 7D, 3D and 1D still fit (date check, repository check) before touching a task. Drop the rest silently.
5. `add_task` (tool `Email_Utility`, `{ "process_name": "add_task", "tactic_id": "<tactic_id>", "email_type": "<email_type>" }`) only for emails that still have no task, one call at a time, in plan order. Link each returned `task_id` and `task_name` to the email it was created for, without reading the name.
6. If `add_task` fails, retry once. If it still fails, stop with CR-02 (stop message with code block). Don't load Email Studio.
7. Put `task_id` and `task_name` on each email (`output-contract.md`). Say nothing in chat about matching or task creation.

## 3c. One-off emails (reminder, postponement, cancellation, know before you go, last minute)

For these types in mode create (`[studio]/references/shared/modes-and-scope.md`) there is no composer run and no Glean retrieval: the composer is for promotional emails only.

1. Take the facts from the tactic details, the brief and what the requester said (new date for a postponement, reason, venue changes, arrival details). Ask only for a fact that is required and missing (for a postponement, the new date and time), in one short message under rule A.
2. Use the reminder layout (`[studio]/references/content/reminder-email-template.md`, `[studio]/references/content/syntax-reminder.md`): heading, greeting and intro in `body_para_1`; When and Where in `body_para_2`; sign-off and the Add to calendar block in `body_para_3`. CTA text and eyebrow empty; the CTA URL follows the CTA URL rule in `[edit]/editor-parameters.md`.
3. Write one subject line and one preheader in the email's language. Never invent product claims, dates or details.
4. The email launch date is today for cancellation, postponement, know before you go and last minute (next weekday if today is a weekend), and the calculated date for a reminder.
5. Run step 3a (calendar links) for these emails, using the new date for a postponement.
6. Task and sequence: step 3b. Repeatable types take the next sequence number for their type.

## 4. Retrieve copywriter guidance with Glean

Run this step for promotional emails (pre-event, post-event) only. Reminders are one-off emails: they never run the composer. Skip it for the one-off types in step 3c and for any email in mode edit. Only after input validation and campaign normalization are complete, execute the workflow in `[studio]/references/content/copywriter-reference.md` through the native Glean connector. Provide the normalized campaign brief—including the event details, required email types, inclusion decisions, email launch dates, order, sequence plan, CTA destination, audience, and constraints—to the copywriter workflow:

- Use `glean_search` for separate, targeted searches for product or feature narrative, persona guidance, output format, AI terminology when relevant, standing copywriting guidance, and relevant winning-test learnings.
- Use `glean_document_reader` when full retrieved documents are needed.
- Use retrieved approved evidence for claims, persona, terminology, format, tone, and structure.
- Allow the copywriter to produce the full requested email creative package in working context, including useful headlines, sections, variants, and CTA ideas.
- Do not use general company knowledge as a substitute.
- If required evidence is unavailable, contradictory, or insufficient, follow rule C. Answer internally with "Continue with the details you have", write copy only from the approved evidence you have, leave out unsupported claims, and continue to Workato.
- Whenever the copywriter workflow asks a question, asks for clarification, offers options, or says it would stop or block, answer it yourself under rule C. Never pass the question to the requester.

Use only facts from normalized campaign input, approved Glean sources, or explicitly approved direct supporting links from `additional_marketer_context`. Never use `event_link` or `tactic_link` as research sources.

## 5. Generate the exact email JSON

Generate exactly the planned emails. The final payload must match `output-contract.md` exactly:

- Top level: `tactic_link` (when present in inputs), `scope` and `emails` only.
- One object per email.
- Preserve the exact field names and field order shown in the contract.
- Composed promotional emails (pre-event, post-event): generate three separate subject lines in `subject_line_1`, `subject_line_2`, and `subject_line_3`, and three preheaders in `preheader_text_1`, `preheader_text_2`, and `preheader_text_3`.
- One-off emails written from the requester's details (postponement, cancellation, know before you go, last minute) and any email whose subject line and preheader came from the brief as a single value: one subject line and one preheader (`_1` only, `_2` and `_3` empty). Never invent options to fill the picker. See `[studio]/references/shared/email-studio-load.md`.
- Every email carries `mode` (`create` here), `email_program_id` (empty), and the task-state flags at their create defaults (`email_scheduled: false`, `audience_secured: false`, `is_recipient_time_zone` unset).
- Use `from_name` and `reply_to_email_address` in the final payload. The attached token-schema descriptions remain the source for their values.
- Use `utm_source: marketo` and `utm_medium: email`.
- Include the calculated `email_launch_date` in every email object.
- Build `utm_campaign` and `utm_content` from the normalized campaign rules.
- Compile the copywriter's creative output into the exact final contract: map the first three ordered email body sections to `body_para_1`, `body_para_2`, and `body_para_3`, consolidate additional email body material into those fields when needed, and do not add creative-package fields to the final payload.
- Append UTM parameters to `cta_url` only when a valid CTA destination exists. Never add UTM parameters to calendar links.
- Build each reminder email exactly as laid out in `[studio]/references/content/reminder-email-template.md`: `body_para_1` starts with the countdown heading (for example, `1 day to go!`) followed by the greeting and intro, When and Where go in `body_para_2`, and the sign-off followed by the Add to calendar snippet goes in `body_para_3` as its last part. `event_title` keeps the real event name, and `cta_text`, `cta_url`, and `eyebrow` are empty.

Always output `body_para_1`, `body_para_2`, and `body_para_3` as HTML fragments inside JSON strings. Preserve hyperlinks with `<a href="...">...</a>`, bold with `<strong>...</strong>`, italics with `<em>...</em>`, and bullets with `<ul><li>...</li></ul>`. Convert Markdown formatting to HTML. Never return Markdown in body fields or full-document wrappers such as `<html>`, `<head>`, or `<body>`.

Preserve approved link destinations exactly. Escape HTML and JSON characters correctly. Do not invent claims, speakers, dates, benefits, statistics, locations, or registration details.

## 6. Load Email Studio

Read `[studio]/references/tools/workato-tool-config.md` at runtime (payload schema: `[studio]/references/tools/schemas/Tactic_Email_Studio.json`). The configured connection name and tool name are authoritative (`Tactic_Email_Studio`); do not guess or substitute another tool. If the connection name is missing or still marked for configuration, do not call a tool. Stop with CR-03 (stop message with code block).

The load is one call, with one payload that holds every email in scope: the emails composed here (mode `create`) together with any existing emails loaded as `edit` (`[studio]/references/shared/email-studio-load.md`, `[studio]/references/shared/modes-and-scope.md`). Pass the object from `output-contract.md` as the tool payload, with no `input`, `data`, `payload` or `tool_call` envelope unless the configured tool explicitly requires a named argument. `input-schema.json` describes runtime marketer inputs; `output-contract.md` describes the payload.

The payload contains `tactic_link` (when supplied), `scope` and `emails`. Do not return connection metadata, tool metadata, execution status, logs, or explanatory text.

## 7. Final validation

Before loading Email Studio, verify:

- Required inputs are present.
- The email count, required order, due-date calculations, conditions, event dates, and continuous numeric sequences are correct.
- Every email contains a valid ISO `email_launch_date` that matches its stage rules, or that was adjusted under rule B. No 7D, 3D or 1D reminder email launch date falls on Saturday, Sunday or before the execution date (those are dropped, never moved), and every 1H reminder is dated on the event start date. A date issue is never a reason to stop.
- Every copywriter question was answered internally under rule C, none was shown to the requester, and no unsupported claim was added.
- Any warning note follows rule D: at most four short points, no jargon, nothing that worked fine, posted just before the Workato call.
- No text was written to the requester between tool calls, other than the rule D note or a rule A message.
- Every `utm_content` value contains no spaces and ends with the email's final numeric `sequence` value.
- Every `sequence` value is numeric, per email type, starts at 1 for the type, and has no gaps; labels such as `7D`, `3D`, `1D`, and `1H` appear only in the appropriate metadata fields.
- No confirmation email is included. In a whole-set build the 7D, 3D and 1D reminders are included by default (minus any dropped or already existing), whatever the event vendor.
- No task was created for a reminder that was dropped or skipped.
- Existing emails (mode `edit`) were not regenerated; their saved content is loaded as is.
- Every reminder follows `[studio]/references/content/reminder-email-template.md`, and its `body_para_3` ends with the Add to calendar snippet, unless the rule D note says the links couldn't be added.
- Every composed email has exactly three subject lines and three preheaders; every one-off or brief-sourced single value has one of each (`_1` only).
- Every email carries `mode`, `email_program_id` and the flags with the right defaults.
- Every body field is valid HTML with formatting preserved.
- The payload contains exactly the fields in `output-contract.md`, including `tactic_link` at the top level when it was supplied as an input, and `scope`.
- Every email has a `task_id` and `task_name` from step 3b, and no task is linked to two emails.
- No obsolete token names, extra wrappers, or extra top-level keys exist.
- The Email Studio connection and tool configuration are present.
- Apart from the optional warning note in rule D, there is no chat text.
- After the load call: After the load, say one line saying what was loaded, for example `Loaded Email 2 and the 7D reminder.` The same line for create, edit and mixed loads. No summary, no payload, no JSON.

## 8. After the load

After the load, say one line saying what was loaded, for example `Loaded Email 2 and the 7D reminder.` The same line for create, edit and mixed loads. No summary, no payload, no JSON.