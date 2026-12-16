# Standard email path

Use this path for every existing email except confirmation and waitlist (reminders, cancellation, postponement, know before you go, last minute, pre-event, post-event). Cancellation, postponement, know before you go and last minute emails follow every reminder rule on this path ("Cancellation, postponement, know before you go and last minute follow reminder rules" in edit-mode.md). Which email is in scope, and that it is an edit, was decided before this path ([studio]/references/shared/modes-and-scope.md). Shared rules (message style, "Found it" line, stop messages, program ID terms, tactic program ID check, language, token syntax, editor last) are in edit-mode.md. Failure and stop rules are in failure-handling.md; stop message text and ST codes are in [studio]/references/shared/stage-messages.md. Reminder token layout is in [studio]/references/content/syntax-reminder.md.

1. Look up the tactic.
2. Check tactic program ID.
3. Check brief access.
4. Select the brief tab.
5. Match the email (silent).
6. Check the task (ask for or create a task link if none is linked).
7. Set the sequence number.
8. Choose the source (automation platform or brief).
9. Event fields and calendar links.
10. Flags.
11. Template detection (pre-event and post-event only).
12. Launch the editor (always last).

## Order of sources and what is mandatory

- **Content order:** the repository row (saved content) first, then the automation platform (`get_email_program_content`), then the brief. The brief is read through Glean (Claude can't open the document; Glean has it indexed), using the logic below as is.
- **Brief access is mandatory and flagged.** Email Studio pushes the content into the brief, so `mktg-requests@mongodb.com` needs access to it. The check (Step 3) runs whenever the email is not confirmation or waitlist and a brief is involved, in every mode. If access is missing, ask the requester to share it and wait. Confirmation and waitlist skip it.
- **Loop for a whole set:** process the emails in plan order, silently, with no per-email pop-ups. Ask at most one combined question per request. An email that fails is left out of the load and reported in one line after `Found it` (reason in the stop message block). Reminders, pre-event and post-event load together; confirmation and waitlist never do ([studio]/references/shared/email-studio-load.md "Separate loads").
- **Event dates:** program event fields win. If the brief's dates differ, ask one plain question about the event, for example `Which start date is right: <A> or <B>?`, with both as options. No context, no jargon.

## 1. Look up the tactic

### Entry point

- No link given: do not ask for one. Silently load the configured Tactic Selection App and let the user select the tactic there. Continue from the selected tactic.
- Only Workfront tactic and task links and Google Doc briefs are accepted ([studio]/SKILL.md "Inputs"). Any other link: one line, `Please share a Workfront tactic or task link, or a Google Doc brief.`
- Brief that isn't a Google Doc (Word, PDF, text file and similar): stop with ST-01 ("Brief isn't a Google Doc" in failure-handling.md). On this path the brief must be a Google Doc.
- Brief URL or ID: call `email_editor_utility` (the one process that stays on this tool) with `process_name: "tactic_from_email_brief"` and `brief_id: "<BRIEF_DOC_ID>"`, then follow "Workflow implications" in [studio]/references/tools/email-editor-utility.md.
- **Validate the tactic first:** as soon as the tactic is known (link given, selected in the Tactic Selection App, or resolved from the brief), `test_validity` runs once ([studio]/SKILL.md "Steps") before any other lookup.
- `get_tactic_details` ran once with `tactic_id` ([studio]/SKILL.md). Task link: the tactic came from the Tactic Selection App and the task is found in `task_list` by `task_id` ([studio]/references/shared/tasks.md "Task link as the input"). Do not send a `task_link` parameter anywhere.

### Accepted starting inputs

Accept one of:
- A Google Doc brief URL or ID (`brief_id`).
- A task URL (`task_link`).
- A tactic URL (`tactic_link`).
- A resolved active tactic already established in conversation context.

Task and tactic links are told apart by index 7 of the URL (`task` or `project`; [studio]/SKILL.md "Inputs"). Never ask the requester to classify a link.

### Using the lookup result

Use the exact registered schema. Check `process_flag` and `msg` before using returned fields (every call is `Email_Utility` unless stated); also check nested `result.process_flag` and `result.msg` if the tool wraps its response. Use `program_name`, `subject_line`, and `preheader_text`/the live-schema equivalent for program details. Schedule and audience fields are passed as returned.

- When the supplied URL is a task URL, identify the selected task in `result.task_list[].email_groups[].email_tasks[]` by its `task_id` and use that task's returned context. Do not ask for a tactic link or broaden to a parent-tactic lookup merely because the input is a task URL, or because the task has no task program ID.
- For a brief input, use the brief ID to resolve its owning tactic and obtain that tactic's task/program context. If no usable tactic context is returned, load the configured Tactic Selection App and have the user select the tactic; keep the brief as the reference source.
- For a tactic input, use its returned tasks and programs.
- If a lookup resolves to no usable context, load the configured Tactic Selection App. Do not ask the user to type an ID or invent a link.
- If an active tactic conflicts with the resolved tactic, ask which tactic is intended before proceeding.
- Verify a supplied brief belongs to the resolved tactic.

Once the link/context resolves, give the "Found it" line, then continue.

## 2. Check tactic program ID

Run "Check tactic program ID" in edit-mode.md. Task program IDs are used in Step 5.

## 3. Check brief access

**Skip steps 3 and 4** when the matched email has a program ID and the requester did not ask to use the brief: the content comes from the automation platform and the brief is not read.

Before reading brief contents, querying Glean for brief contents, or opening linked Drive assets, use the registered Google Drive permission tool to verify that `mktg-requests@mongodb.com` has read access to the exact brief. Verify access to each linked Drive asset separately before reading/opening it. Do not infer group access from the user's access, a shareable link, or the URL alone.

If access is missing, ask the user to share the brief with `mktg-requests@mongodb.com`; wait, then verify access with the permission tool before continuing. Do not read the brief while access is pending.

If a context lookup returns a specific brief 403/`PERMISSION_DENIED`/caller-permission error, treat it as an access issue, not as no tactic or an invalid link. Follow the sharing and verification process above; after verified access, retry the same blocked lookup once with identical inputs.

## 4. Select the brief tab

Use the `brief_tabs` array returned by the successful `get_tactic_details` call. Do not call a separate utility process to list tabs. Do not inspect or use tab contents before access is verified.

- One tab: select it automatically.
- Multiple tabs: ask which tab to use before building context. Use a pop-up for four or fewer tabs; otherwise ask in chat. Do not infer from order or title.
- No tabs: ask the user to confirm the brief; do not continue until resolved.

After the tab is confirmed, query the Glean Chat/Search Connector directly on the verified document and tab. For the discovery pass, use a targeted prompt such as:

> In Google Document <BRIEF_DOCUMENT_ID> under tab '<SELECTED_TAB_NAME>', extract all subject lines, preheaders, explicit Task Links, and Email Labels. Return the subject and preheader together for each email row. Do not infer missing values.

Use only returned values as candidate-identification evidence. Do not retrieve all email bodies before one email is selected. If the confirmed tab returns no email rows, or Glean appears to have searched the wrong document/tab, follow "Selected tab has no email" in failure-handling.md before Step 5. It may end this skill and load Create mode.

## 5. Match the email (silent)

Follow email-matching-rules.md to build the matching table and select one email. Check the repository read first: a row with the email's `email_type` and a linked task identifies the email directly, and its `email_type` outranks any label or task name ([studio]/references/shared/modes-and-scope.md, "Verify the type from content").

## 6. Check the task

After the target email is known, check for its linked tracking task. Confirmation and waitlist never reach this step.

- If it has a task, use that task; do not create a duplicate.
- If it has no task (rare: the email exists in the repository or platform with no task), run [studio]/references/shared/tasks.md "Link a task": one fitting free task is linked, several free tasks are listed (pop-up for four or fewer, chat for more), none means `add_task`. Because this is an edit, ask first in a fully descriptive pop-up: `The email you selected has no tracking task, which is unexpected. A task is required to revise it. Do you want to use an existing empty task or create a new one?` Options: `Use existing`, `Create new`. Do not create without an explicit `Create new` or `Yes`.
- If no task is selected or linked at any point before launch, follow "No task selected or linked" in failure-handling.md.

### Create a tracking task only with explicit consent

Create a task only when the selected email has no linked task and the user explicitly chose `Create new` / answered `Yes` to task creation.

1. Never build or pass a task label. The work-management platform generates it; the name comes back in the response and means nothing to the skill ([studio]/references/shared/tasks.md "Task names mean nothing").
2. Take `tactic_id` from `result.tactic_details[0]`; not from anything else. If it is missing, stop with ST-06.
3. Call `Email_Utility` with exactly `{ "process_name": "add_task", "tactic_id": "<TACTIC_ID>", "email_type": "<EMAIL_TYPE>" }`, where `<EMAIL_TYPE>` is the email's value (for example `pre_event`, `post_event_registrant`, `reminder-5D`, `postponement`). No `task_type`, no label, no count.
4. Each call creates exactly one task. For more than one task, one call per task, one after another, waiting for each response.
5. Link the returned `task_id` and `task_name` to this email, with no checks. If no `task_id` is returned, treat creation as failed.
6. The tool's default email launch date (14 calendar days from today) isn't a real launch date. Use the calculated date ("Email launch date" under "Standard path values" in editor-parameters.md).
7. If creation fails, follow "Task creation fails" in failure-handling.md.

## 7. Set the sequence number

Decide `email_sequence` once the task for the email is selected, before the source question. Number emails within their own family: reminders 1, 2, 3; cancellation 1, 2, 3; postponement 1, 2, 3; pre-event 1, 2, 3; post-event 1, 2, 3. The family comes from the email itself, not from the task's position in the tactic.

1. **Repository row:** take its `sequence`.
2. **Else the existing email's UTM content:** the number at the end (for example `pre-event-2` → 2).
3. **Else the linked task title:** for example the number in `... email 3` → 3.
   Exception: post-event registrant and attendee emails are always sequence 1, whatever the task title says ("Post Event comms 2" is attendee 1). This matches create.
4. **All three empty:** only then state the assumed number in a pop-up and ask the requester to confirm or correct it.

Use the same sequence in `email_label` and `utm_content`. Both use the hyphen form (`pre-event-2`); `email_type` keeps its stored form (`pre_event`, `reminder-3D`, `KBYG`, `last_min`).

## 8. Choose the source (automation platform or brief)

Build the full matching table before deciding the source. Do not ask a question whose answer is already known.

- **Saved repository content (no email program yet):** don't ask the source question. Load the saved content as is (minus any salutation), in mode edit; never regenerate it.
- **Matched email (has a task program ID):** the email already exists, so the content comes from the automation platform. Do not ask the source question, even when the brief also has a row for it. Follow "Automation-platform retrieval" below. Brief steps 3 and 4 are skipped for it unless the requester asked to use the brief.
- **Brief-only email (in the brief, no matching program):** do not ask the source question. Load the brief content directly:
  - Retrieve the selected email's full content from the brief (see "Brief content retrieval" below) and fill every token from it.
  - **Reminders, cancellation and postponement:** place the body by part per "Placing brief content" in [studio]/references/content/syntax-reminder.md (heading and intro in `body_para_1`; When and Where in `body_para_2`; sign-off then the Add to calendar block in `body_para_3`). Don't split evenly. Leave CTA text and eyebrow empty; the CTA URL follows "CTA URL" in editor-parameters.md.
  - **Pre-event and post-event:** split the email body evenly across `email_body_para_1`, `email_body_para_2` and `email_body_para_3`, keeping paragraphs whole and in order (for example, six brief paragraphs → two per token).
  - Fill `event_title`, `event_datetime` and, where the syntax has one, `eyebrow` per "Event fields and calendar links" in editor-parameters.md if the brief leaves them empty.
  - Fill other tokens in the email's syntax that the brief leaves empty per "What Claude may generate" in editor-parameters.md (for pre-event and post-event, for example a CTA text such as `Register now`). Never rewrite a value the brief does provide.
- If the requester asked to use the brief, retrieve the selected email's full content (see "Brief content retrieval" below); for pre-event and post-event only, template/layout details come in Step 11. Do not restart resolution or ask them to select the tab/subject again.
- **No salutation (every email, every source):** remove it from all three body tokens, and check again right before the load call ("No salutation" in [studio]/references/shared/email-studio-load.md).
- **CTA URL (every email):** once the content is loaded from either source, choose the CTA URL per "CTA URL" in editor-parameters.md: the content's own CTA URL, then the event landing page (`event_link` in `result.tactic_details[0]`) from the Step 1 lookup, then the default `https://www.mongodb.com` (UTMs appended to the last two). Step 9 uses it in the calendar description.

### Brief content retrieval

Retrieve the full source content only for the selected email. Use its confirmed subject/preheader and Task Link, Email Label, or row identity to isolate it. Retrieve only fields needed to pass the requested revision to the editor; do not load other email bodies.

### Automation-platform retrieval

Use this for a matched email with a program ID, or when a registered integration requires retrieving the linked program to verify it.

1. Whenever a task is provided and its email program ID is known, call `Email_Utility` with exactly `{ "process_name": "get_email_program_content", "email_program_id": "<EMAIL_PROGRAM_ID>" }` to get that email program's content. Use it to match the email and as the token source. This retrieves tokens; it does not itself authorize or apply edits.
2. If the linked program returns no usable email, follow "Task's linked program returns nothing" in failure-handling.md.
3. Use returned token values as the source; preserve them unless the user requested a change. Fill only blank or placeholder tokens in the email's syntax ("Tokens by email type" in editor-parameters.md).

## 9. Event fields and calendar links

Follow "Event fields and calendar links" and "When and Where lines" in editor-parameters.md. On a reminder, cancellation or postponement email, the Add to calendar block lives in `body_para_3`: validate it, and regenerate it with `--format both` if it fails ([studio]/references/content/calendar-links.md and [studio]/references/content/syntax-reminder.md).

Before validating or generating any calendar links, build the calendar description from the event description and the CTA URL chosen in Step 8 ("Calendar description" in editor-parameters.md). Pass it as `--description` in every validation and generation call, and in `event_details.description`. A description mismatch means regenerate all four links.

Once the event start is confirmed, set the email launch date: the task's email launch date if it has one; otherwise, for a reminder, calculate it from the event start, and for a cancellation or postponement, use today's date ("Email launch date" under "Standard path values" in editor-parameters.md).

## 10. Flags

Pass the task's flags exactly as returned (`email_scheduled`, `audience_secured`, `is_recipient_time_zone`, `schedule_time`, `schedule_time_zone`). Do not check them, compute locks or a 24-hour window, show a pop-up or stop on them.

## 11. Template detection (pre-event and post-event only)

Run this only for `pre_event`, `post_event_registrant` and `post_event_attendee` emails. Skip it entirely for every reminder, cancellation and postponement email: they never use a template or layout, so do not query the brief for one, do not report `No template`, and pass `email_template_found: false` and `email_layout_found: false`.

Run it only after one email is confirmed/identified, including on the automation-platform source after its email is identified. Inspect the selected email only; never run template/layout detection across other candidates. The brief is the source of truth. The automation-platform email is an output, not an independent source for template/layout.

### Brief source: check in order and stop at the first template value

1. **Selected email's own table:** locate the table containing the confirmed subject. Use its template and layout values when specified.
2. **Top-of-brief template selection:** use only if the selected email's table has no template. This is the dropdown value.
3. **Agent-defined template:** use only if neither the email table nor top dropdown provides a template.

For layout, use the selected email's own table value. If no layout is specified, use `No layout`; do not invent a fallback layout.

Treat `Select`, `{{template_theme}}`, blank, and similar placeholders as not specified. If no template is found, report `No template` and continue; a missing template or layout is not a stop condition. Keep detection silent except for the required `No template` result.

### Repository and tactic details first

Use the repository row and the tactic details to understand the email's template and layout. If they don't name one, and the email's content is in the brief (and the brief was not skipped per Step 3), read the template and layout from the brief with the Glean logic in this step (same logic as the brief source above). Never select a template from appearance alone or similarity to other emails.

When the brief was skipped (matched email with a program ID), the repository row and tactic details are the only sources; if they name nothing, the template and layout are not found.

**No template question, ever.** If nothing names a template or layout, pass the template and layout as not found (`email_template_found: false`, `email_layout_found: false`) and continue. Never ask the requester, never query the Email Template Library, and never stop for this (the old ST-13 stop is retired). This holds for secured and scheduled emails too; Step 10 locks still apply.

Template/layout detection is read-only. It never authorizes a template or layout change. Flags pass through as returned regardless of what is detected.

For the selected email's follow-up Glean query, use a targeted prompt such as:

> In Google Document <BRIEF_DOCUMENT_ID> under tab '<SELECTED_TAB_NAME>', for the email with subject line <CONFIRMED_SUBJECT>, return the template name and layout name from that email's own table. Also return the template selection at the top of the document and any agent-defined template. Quote each value exactly as written and say which place it came from. If a field is blank or a placeholder, say it is not specified.

## 12. Launch the editor

Fill the editor fields with editor-parameters.md, using its "Standard path values". On the automation-platform source use tokens returned by `get_email_program_content`; on the brief source use content retrieved for the one selected email. Pass the brief as the full brief document link, never a bare ID ("Brief document link" in editor-parameters.md). The email object also carries `mode: edit`, its `email_program_id` (when it has one), its single subject line and preheader in `_1` (`_2` and `_3` empty), and the task flags and locks from Step 10 ([studio]/references/shared/email-studio-load.md). In a whole-set load, each existing email is one entry in the same payload. Then launch the editor per "Editor is always the last tool" in edit-mode.md.
