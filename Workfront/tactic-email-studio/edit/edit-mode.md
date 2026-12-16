> Paths: this file is part of the `tactic-email-studio` skill and is read after its `SKILL.md` ran steps 1 to 7. `[studio]` is the skill's base directory (where `SKILL.md` is), `[create]` its `create/` folder and `[edit]` its `edit/` folder. Paths without a prefix are in this file's folder (`edit/`).

# Edit mode

> Tactic selection, `test_validity`, `get_tactic_details` and the repository read already ran in [studio]/SKILL.md "Steps" (1 to 5); on the confirmation and waitlist path, `test_validity` and the repository read are skipped. Don't call them again here: reuse those responses wherever this file says to call them. Mode (create or edit) was already decided from data ([studio]/references/shared/modes-and-scope.md); this file handles emails whose mode is **edit**, and tasks are found, linked and created per [studio]/references/shared/tasks.md.


## Purpose

Revise one existing email asset (from the automation platform, the saved repository content, or the tactic's brief) and open it in Email Studio / the revision editor. A whole-set request opens each existing email in its own mode through the same load ([studio]/references/shared/email-studio-load.md); the paths below describe one email. Confirmation and waitlist emails always exist in the tactic's program with default text, so a request to create one is a revision here. Creating any other email from scratch is the job of Create mode ([create]/create-mode.md).

## Identify the email family and route

Identify the email family from the user's request and, once retrieved, from the email itself (its label, UTM content, or brief row). The family comes from the email, never from a task's position in a list.

- If the email is confirmation or waitlist, read confirmation-waitlist-path.md and follow it, whatever verb the requester uses (create, set up, write, edit, update).
- Otherwise, read standard-email-path.md and follow it.
- If the wording leaves the route unclear, check "Trigger sentences" below.
- **Existing email or new one?** Data decides, not wording ([studio]/references/shared/modes-and-scope.md). The only question allowed is the repeatable-email question: `There's already a <type> email. Edit it, or create another?` Options: `Edit it`, `Create another`. `Create another` switches that email to Create mode ([create]/create-mode.md and [studio]/references/shared/tasks.md). If the content is already in the brief, stay in this skill.

On the standard path, if no email of the requested type exists anywhere (repository, automation platform or brief), switch to create for it ("No email of the requested type exists" in failure-handling.md). If the brief is in context, a tab is confirmed, and that tab has no email, follow "Selected tab has no email" in failure-handling.md: when no automation-platform email exists either, switch to Create mode ([create]/create-mode.md). Confirmation and waitlist emails never go to Create mode.

### Trigger sentences

The skill loads from the description above; this list is the full set it was written from, and the guide for routing inside the skill. Keep both in line when either changes. Keep examples generic: every marketing tactic is supported.

**Should trigger:**

- I want to create my confirmation email for my tactic.
- Can you set up the waitlist email for my tactic?
- I need to edit my confirmation email.
- Update the waitlist email for this tactic.
- The confirmation email still has default text. I want to change it.
- Make the waitlist email sound friendlier. It's too robotic.
- Change the subject line of my confirmation email.
- I have content in my brief for the confirmation email. Use it.
- Here's my tactic link. I want to update the confirmation email.
- Edit the reminder email for my tactic.
- Update the event cancellation email for my tactic.
- Change the subject line of my event postponement email.
- Update my post-event email using the content in my brief.

**Should not trigger:**

| Request | Where it goes |
|---|---|
| Create a new pre-event email for my tactic from scratch | Create mode |
| Create all the emails for my tactic | Create mode (batch) |
| Write the email brief for my tactic | Email briefing |
| Send the confirmation email to a colleague | Not this skill (sending) |
| I didn't receive my confirmation email | Not this skill (support) |
| How many people are on the waitlist? | Not this skill (reporting) |
| Move people off the waitlist | Not this skill (registration operations) |
| Set up the registration form or landing page | Not this skill (not an email) |

Don't treat weak references as triggers (for example "same tactic as before, now the other one"); ask what the requester wants instead.

### Stage values

Use these values consistently in `email_type` (skill, repository, `add_task`, Email Studio payload), labels and `utm_content`. Reminders are `reminder-{N}D` and `reminder-{N}H` (hyphen, capital D or H) because underscores read like spaces in a URL. `email_stage` is dropped: the same value is used for both columns below, and the editor's live schema decides how it is passed:

| Family | `email_stage` | `email_type` | Template/layout detection |
|---|---|---|---|
| Confirmation | `confirmation` | `confirmation` | Skip |
| Waitlist | `waitlist` | `waitlist` | Skip |
| Reminder, N days before (N = 1 to 7) | `reminder-{N}D`, for example `reminder-5D` | `reminder-{N}D`, for example `reminder-5D` | Skip |
| Reminder, N hours before (N = 1 to 3) | `reminder-{N}H`, for example `reminder-2H` | `reminder-{N}H`, for example `reminder-2H` | Skip |
| Event cancellation | `cancellation` | `cancellation` | Skip |
| Event postponement | `postponement` | `postponement` | Skip |
| Know before you go | `KBYG` | `KBYG` | Skip |
| Last minute | `last_min` | `last_min` | Skip |
| Pre-event / promotional | `pre_event` | `pre_event` | Run |
| Post-event (registrants) | `post_event_registrant` | `post_event_registrant` | Run |
| Post-event (attendees) | `post_event_attendee` | `post_event_attendee` | Run |

### Cancellation, postponement, know before you go and last minute follow reminder rules

Event cancellation, event postponement, know before you go and last minute emails are their own families, separate from reminders (as confirmation and waitlist are separate from each other). They keep their own stage value, label, sequence numbering and `utm_content`. They all use the reminder template and layout. (Type names: `KBYG`, `last_min`; for an existing email use whatever value the repository returns.) In every other way they follow the reminder rules exactly: they run on the standard path, always need a linked task ([studio]/references/shared/tasks.md; only confirmation and waitlist have none), run the schedule and audience guardrails, skip template and layout detection (both found flags `false`, never asked for a template or layout), use the reminder token layout in [studio]/references/content/syntax-reminder.md, and handle calendar links like a reminder. Wherever this skill or its references give a rule for reminders, apply it to these four families as well. Only the duration-specific parts don't apply (see "Cancellation and postponement" in [studio]/references/content/syntax-reminder.md, which also covers know before you go and last minute).

## Shared rules (both paths)

### Execution

- Execute the chosen path file as a procedure starting at its Step 1, not as a reference to evaluate. Follow the steps in order.
- Once the tactic is known, the first call is "Validate the tactic" below (on the confirmation and waitlist path, `get_tactic_details`); only the brief-to-tactic lookup or the Tactic Selection App may come before it, when needed to identify the tactic. Then run the entry-point lookup defined in Step 1 of the path file. Do not search for tools or check tool availability before that lookup. Load only the tool needed for the current step, when it is needed.
- Never stop or give the blocked-outcome message before the lookup has been attempted. A tool not yet needed is not a missing tool. A missing tool is a stop condition only at the step that uses it; check for the revision editor at the launch step, after every earlier step is complete.
- Use only registered tools whose live descriptions and schemas support the requested operation. Required capabilities may include `Email_Utility`, `email_repository`, `email_editor_utility` (only for `tactic_from_email_brief`), Glean Chat/Search, a multiple-choice prompt, `Tactic_Email_Studio`, the configured Tactic Selection App, and a Google Drive permission tool. Do not use `Get_Tactic_from_Permalink` anywhere in this skill; when event details are missing, ask the requester instead. Names in this skill do not prove availability. Check the live schema before use; if a required capability is unavailable, stop with the stage message for the current step ([studio]/references/shared/stage-messages.md). Never fabricate a tool, parameter, response, or completed action.
- Use stop messages only for conditions listed in failure-handling.md.
- Voice and brevity rules limit what is said, never which steps are performed. Before every reply, verify that no earlier step was skipped.

### User-facing message style

- **One line, always.** Every chat output is a single crisp sentence of a few words. Only three outputs are allowed: a question when an input or choice is needed, the one-line result (`Found it: ...`, `Loaded <what was loaded>.`), or a stop message. Otherwise say nothing and make the next tool call.
- Never narrate backend work: no "I got the details", "I'm doing this", "Now checking...". No lookup, matching, tables, tool calls, retries, missing-tool explanations or passed checks. Never reveal internal IDs, raw payloads, or logs.
- Questions are straightforward, single sentence, with plain options.
- Stop messages keep their copy-paste code block ([studio]/references/shared/stage-messages.md); each line around the block is one short sentence, with no extra explanation.
- These rules limit chat output only. They never change the content rules (tokens, syntax files, drafted content, "What Claude may generate", editor parameters), which stay exactly as written.
- In user-facing text, call the sending system **the automation platform**. Do not use the registered platform brand or ambiguous wording for a designed asset. Tool names, process names, and field names may retain their registered names.
- Prepare silently: gather context, build the complete matching table internally, and then ask only questions that cannot be answered from retrieved data. Do not show the table or match results.
- Do not ask for new wording or ask what the user wants changed. Do not critique whether the request is vague or ask for launch confirmation once the subject and task are confirmed. Pass the user's requested change to the editor when one is given, but do not require one to open the editor. Necessary source, ambiguity, task, verified event-data and language questions are allowed.
- Use Claude's built-in multiple-choice prompt for four or fewer options; use chat for five or more. Make each prompt fully describe the situation and what each choice means. Use plain option labels, usually `Yes` / `No`. Keep surrounding chat short.
- Claude does not write, apply, or confirm email edits, apart from the values listed under "What Claude may generate" in editor-parameters.md.

### Token syntax

Each email type defines which tokens it uses and what goes in each: [studio]/references/content/syntax-confirmation.md, [studio]/references/content/syntax-waitlist.md and [studio]/references/content/syntax-reminder.md (also used by cancellation and postponement emails); pre-event and post-event emails follow the brief and template. Fill every token the email's syntax includes; no token in the syntax is passed empty. Tokens the syntax doesn't include stay empty; don't create values for them. One exception: every email carries a CTA URL (`email_cta_url`), whatever its family, chosen by the CTA URL rule in "UTM, CTA URL and event slug rules" in editor-parameters.md. See "Tokens by email type" in editor-parameters.md.

### Language

- Keep the email in the language it arrives in, and write any value you generate in that language.
- Switch language only when the requester asks.
- Never ask about language. It comes from the brief builder, is stored in MongoDB, and the repository and the confirmation/waitlist content return it. Only an explicit requester request to change the language changes it (then pass the switch as the requested change; don't translate existing copy yourself).
- Stop messages are always in English.

### "Found it" line

The first result line after a successful lookup is `Found it: <tactic name>.` Always the tactic name, whatever started the request (tactic link, task link, brief, or the Tactic Selection App), and for a whole set or a single email alike. Never a task name. Use `tactic.tactic_title`. Do not include internal IDs, and do not narrate how it was resolved.

Give this line only when the lookup succeeded (`process_flag: true`; on the confirmation and waitlist path, when the tactic details were returned and no stop applies). If the lookup fails, give only the message for that failure, never "Found it" followed by a stop: that reads as good news and then bad news, and a failed response usually has no name to show anyway.

### Stop messages

When a step fails or is blocked, stop and give the copy-paste stop message for that stage, as defined in [studio]/references/shared/stage-messages.md: one short line, the message in a code block, then `Copy this and paste it in the #ask-mops Slack channel.` It always names the stage code, the email type, one link (the task link, or the tactic link when there is no task) and a plain-English reason, and is always in English. "Blocked outcome" anywhere in this skill means this message.

When the requester chooses to stop (for example declines task creation), it isn't an error: say only `Okay, I've stopped here. Nothing was changed.` with no stop message.

### Validate the tactic

**Standard path and Create mode only.** The confirmation and waitlist path never calls `test_validity`, and a failed validation of other emails in the same request never blocks it ([studio]/SKILL.md "Steps", step 2).

Already done once by [studio]/SKILL.md "Steps" (step 2) before anything else. Don't repeat it. The call is `Email_Utility` with `{ "process_name": "test_validity", "tactic_id": "<tactic_id>" }` . `tactic_id` comes from the tactic link (split by `/`, from 0: index 7 is `project`, index 8 is the ID), the Tactic Selection App or `tactic_from_email_brief`.

- **Valid:** `process_flag` is `true` (always a boolean) and `msg` is `Tactic is valid for email process`. Continue silently.
- **Not valid:** `process_flag` is `false`. Stop with ST-14; the Reason is the returned `msg` rewritten in plain words (keep its meaning and any link), in the copy-paste message for #ask-mops. Don't interpret, fix, or retry.
- **Tool unavailable or call errors:** stop with ST-14 and the reason `The tactic couldn't be validated.`

### Email launch date

Email schedule date, send date and email task due date are all one thing: the **email launch date**, field `email_launch_date` (`YYYY-MM-DD`). Never call it a due date or send date. If a live tool schema or response still uses an older name (`due_date`, `email_due_date`, `send_date`), use that name for that call only.

### Program ID terms

- **Tactic program ID:** the tactic's own automation-platform program ID (`tactic_marketo_program_id`; returned as `tactic.tactic_marketo_program`). Confirmation and waitlist emails live here.
- **Task program ID:** the automation-platform program ID linked to an email task (`marketo_program_id` on the task). Used in matching (email-matching-rules.md) and later standard-path steps.

Registered tool and field names keep their names (for example `tactic_marketo_program_id`, `email_marketo_program_id`, `get_email_program_content`).

### Check tactic program ID

Both paths run this check as Step 2, right after the lookup. It checks only the tactic program ID, which the editor needs. If it is missing or empty, or the utility's `msg` says the tactic's program is missing (`Marketo program for <tactic link> Tactic is missing. Please reach out to #ask-mops`, or the older `Tactic Marketo Program is missing.`), stop here and do not proceed: stop with CW-03 (confirmation and waitlist) or ST-02 (standard path) from [studio]/references/shared/stage-messages.md, with the tactic link.

Do not continue, guess a program, or use a task program ID in its place. Task program IDs are not checked in this step. `Tactic Marketo Program is missing email tokens.` is a different case: on the confirmation and waitlist path it isn't a stop; the content is filled from the syntax and the event details ("No email content returned" in confirmation-waitlist-path.md).

### Editor is always the last tool

All changes happen in Email Studio (`Tactic_Email_Studio`), which must be the last tool called of each load. Right before it, check every body token for a salutation and remove it ("No salutation" in [studio]/references/shared/email-studio-load.md). Claude must not draft or apply edits outside this tool. After a successful launch, say one line saying what was loaded (for example `Loaded the waitlist email.`) and stop. A request with two loads (for example confirmation, then a reminder) runs them one after the other, confirmation first, each ending on its own load call and its own one line; the request ends after the last load. Do not request or report save confirmation, a change summary, review link, or post-launch result.

### Brief link to the editor

Whenever a brief document is passed to the revision editor, always pass the full brief document link (`https://docs.google.com/document/d/<BRIEF_DOCUMENT_ID>/edit`), never a bare document ID, on both paths. See "Brief document link" in editor-parameters.md. Lookup calls such as `tactic_from_email_brief` still take the bare ID.

### Never claim unreturned results

Never claim an action or result that a registered tool did not return.

### Boundaries

Do not change task status, create peer-review tasks, or edit the brief or task comments. Task creation follows [studio]/references/shared/tasks.md only.

## Reference files

- confirmation-waitlist-path.md: the six-step path for confirmation and waitlist emails, including drafted content and how the `CA_*`/`CW_*` content and event fields map to the editor.
- standard-email-path.md: the twelve-step path for all other emails (reminders, cancellation, postponement, pre-event, post-event).
- [studio]/references/content/syntax-confirmation.md, [studio]/references/content/syntax-waitlist.md, [studio]/references/content/syntax-reminder.md: the token layout and defaults for each email type ([studio]/references/content/syntax-reminder.md also covers cancellation and postponement).
- [studio]/references/shared/stage-messages.md: stage codes and the copy-paste stop message for each stop.
- email-matching-rules.md: how to pair brief emails with tasks and programs, and how to select one email.
- editor-parameters.md: every editor field and its source, defaults, what Claude may generate, the CTA URL and UTM rules, and event fields and calendar links.
- failure-handling.md: all failure and stop rules, grouped as "Both paths", "Confirmation and waitlist only" and "Standard path only". Each rule names its stage code.
- [studio]/references/tools/email-editor-utility.md: rules for the utility tools; exact inputs and outputs are in [studio]/references/tools/schemas/.
- [studio]/references/tools/schemas/email_revision_tool.schema.json: the working-draft payload to fill before mapping to the live editor schema.
- [studio]/references/content/calendar-links.md: how to validate and generate the four calendar links.

Scripts: [studio]/scripts/calendar_links.py generates calendar links; [studio]/scripts/validate_calendar_links.py checks existing ones.
