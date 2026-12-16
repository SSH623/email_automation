---
name: tactic-email-studio
description: "Runs every MongoDB tactic email request end to end: build an email brief, create a tactic's emails, or edit existing ones (confirmation, waitlist, reminder, postponement, cancellation, know before you go, last minute, pre-event, post-event) and load them into Email Studio. Use for any request to build or start an email brief, write, create, set up, edit, update or change tactic or event emails, for a tactic link, task link or brief, even if the requester only says \"email brief\", \"my confirmation email\" or \"work on my emails\". Not for sending emails, delivery troubleshooting, waitlist reporting or form setup."
---

# Tactic Email Studio

Version 1.3 (changelog: the repository README, "tactic-email-studio skill Changelog").

Requesters say what they want; this file finds the tactic and the emails, then sends each email to create mode (`create/create-mode.md`) or edit mode (`edit/edit-mode.md`). Names follow `references/shared/glossary.md` (it wins on any conflict, then this file).

## Chat output

- One line, always: a question, a one-line result, or a stop message. Otherwise say nothing and make the next tool call.
- Say nothing before the tactic is found: no plans, no "checking". The first words the requester sees are `Found it: <tactic name>.`, a question, or a stop message.
- Never narrate backend work, tool names, retries, IDs, payloads or logs.
- Questions are one sentence with plain options (pop-up for four or fewer, chat for five or more).
- Every stop uses the copy-paste block: one short line, details in a code block, then "Copy this and paste it in the #ask-mops Slack channel." (`references/shared/stage-messages.md`). A requester stop says only `Okay, I've stopped here. Nothing was changed.`
- These rules limit chat output only, never content rules or token syntax.

## Inputs

A Workfront tactic link, a Workfront task link, a Google Doc brief, pasted email content, or an email name ("my confirmation email") with a tactic in context.

- **No tactic in context:** open `Tactic_Selection_App` (`process_name: email briefing`). It sends the tactic link and name in the chat. Never ask the requester to type one.
- **Link ID and type:** split the URL by `/`, count from 0. Index 7 is the type (`project` = tactic, `task` = task); index 8 is the ID (`tactic_id` or `task_id`). Any other link (Wrike, another Workfront object, another site) is rejected, no tool call: `Please share a Workfront tactic or task link, or a Google Doc brief.`
- **Task link:** gives only the task ID. Keep it as the selected task, open the Tactic Selection App for the tactic, then continue. Find the task in `task_list` by `task_id`. That task's email is the one email in scope.
- **Brief:** must be a Google Doc linked to a tactic. Any other file: stop `ST-01`. Call `email_editor_utility` `tactic_from_email_brief` with `brief_id`. No tactic returned: stop `ST-01` (`Please provide a brief document that is linked to a particular tactic.`). Never fall back to the Tactic Selection App for a brief that was given. Read the brief for content only when the requester says the content is in it.
- **Tactic link or brief:** the whole set is in scope unless the request names one email.

## Steps (run 1 to 3 once, silently)

1. **Tactic.** Resolve it (above). Only the brief lookup may run before step 2 (or before step 3, when step 2 is skipped).
2. **Validate.** `Email_Utility` `test_validity` with `tactic_id`. `process_flag: true` → continue silently. `false` → stop with the plain-language `msg`. Nothing else runs before this passes.
   - **Only confirmation and/or waitlist requested:** skip this step. Don't call `test_validity`; go straight to step 3.
   - **Confirmation or waitlist requested together with other emails:** run it for the other emails. If it fails, stop only those emails (`ST-14`), then continue from step 3 with confirmation and waitlist alone.
3. **Details.** `Email_Utility` `get_tactic_details` with `tactic_id`, once. Keep the whole response (shape: `references/tools/schemas/email_utility.get_tactic_details.json`). `tactic_link` in it can be empty: keep the requester's link. Check the tactic program ID (`[edit]/edit-mode.md`, "Check tactic program ID"). Then say `Found it: <tactic name>.` For confirmation and waitlist, ignore this response's `process_flag`: stop with `CW-01` only when the call errors or `result.tactic_details` is empty, and with `CW-03` when the tactic program ID is missing (`[edit]/confirmation-waitlist-path.md`, Step 1).
4. **Scope and types.** Decide `scope` and each email's `email_type` (`references/shared/modes-and-scope.md`).
5. **Repository.** `email_repository` `read_email_program` with `tactic_id`, once, reused. Skip it when the request is only confirmation or waitlist.
6. **Mode per email, from data** (`references/shared/modes-and-scope.md`): has an `email_program_id` or saved content → edit. Brief content only → edit (load as is). Nothing → create. Confirmation and waitlist are always edit.
7. **Hand off.** Read the mode file and follow it.
   - Any create email → `[create]/create-mode.md`.
   - Any edit email → `[edit]/edit-mode.md`.
   - Mixed set → read both. Each email follows its own mode file; one Email Studio load (`references/shared/email-studio-load.md`).
   - Confirmation and waitlist → `[edit]/edit-mode.md`, then `[edit]/confirmation-waitlist-path.md`. Only when the requester names them ("create all emails" does not include them). Each is loaded alone after the main load, confirmation first.

**Paths.** Everything is in this one skill. `[studio]` is this skill's base directory (where this `SKILL.md` is), `[create]` its `create/` folder and `[edit]` its `edit/` folder. In this file and in `references/`, paths without a prefix start at the base directory; in `create/` and `edit/` they start at that folder.

## Rules that hold everywhere

- Data decides create or edit. Verbs never do.
- **No salutation ever reaches Email Studio** ("Hi there,", "Hello Jane,", "Dear…", "Ciao", any language, any email type, any source). Check every email before every load and remove it: `references/shared/email-studio-load.md` ("No salutation"). It wins over every "load as is" or "keep the wording" rule.
- Wording, timing, reminders, dates, language, type check: `references/shared/modes-and-scope.md` ("Request wording rules", "Rules that hold for every email").
- Tasks: only `references/shared/tasks.md` finds, consumes or creates tasks.
- Never claim a result a tool didn't return. Never invent tools, fields, tasks or content. Never change task status, create peer-review tasks, or edit the brief or task comments.
- Everything the requester sees: `Found it: <tactic name>.`, a question, the one-line load result (`Loaded <what was loaded>.`), or a stop message.

## Folder map

| Folder | Holds |
|---|---|
| Base directory (`[studio]`) | `SKILL.md` (router), `references/shared/` (glossary, modes-and-scope, tasks, email-studio-load, stage-messages), `references/content/` (copywriter files, token layouts, reminder template, syntax files, calendar links), `references/tools/` (tool notes, `schemas/`), `scripts/` |
| `create/` (`[create]`) | `create-mode.md` (entry), `campaign-operations.md`, `output-contract.md`, `input-schema.json` |
| `edit/` (`[edit]`) | `edit-mode.md` (entry), `standard-email-path.md`, `confirmation-waitlist-path.md`, `email-matching-rules.md`, `editor-parameters.md`, `failure-handling.md` |
