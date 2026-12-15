# Utility tools: notes

The exact input and output of every call is in `references/tools/schemas/` (index: `schemas/README.md`). This file holds only the rules that go with them. If the live registered tool differs from a schema, follow the live tool and do not invent parameters or fields.

## Which tool runs what

- `Email_Utility`: `test_validity`, `get_tactic_details`, `get_task_details`, `build_email_brief`, `get_email_brief` and `enhance_with_ai` (both called by the Brief Builder app only), `get_email_program_content`, `get_confirmation_email_content`, `get_waitlist_email_content`, `add_task`.
- `email_repository`: `read_email_program`.
- `email_editor_utility`: only `tactic_from_email_brief` (input `brief_id`, the bare Google Doc ID).

## Common rules

- `process_name` is required; pass only the inputs shown in the schema. Never pass `tab_name` or `task_link`.
- Every result has `process_flag` and `msg`. Check both before using anything else. `process_flag: false` is a failure: stop with the stop message (`references/shared/stage-messages.md`, "Any tool failure"). Two exceptions, confirmation and waitlist path only: the `process_flag` of `get_tactic_details` is ignored when the tactic details are returned, and missing email tokens are not a stop. `test_validity` is never called on that path. Never infer missing context.
- The utilities that read are read-only. `add_task` is the only one that writes, and only after the consent rules in `references/shared/tasks.md`.
- Fields are branch-dependent; optional fields may be missing. Don't assume a field exists because a schema lists it.
- Flags (`audience_secured`, `email_scheduled`, `is_recipient_time_zone`) arrive as booleans. A `false` flag is not a stop condition. `is_recipient_time_zone` is passed through exactly; never acted on.

## `get_tactic_details`

- Once per request, with `tactic_id`. Tasks are in `result.task_list[].email_groups[].email_tasks[]`, each with its own flags and `email_program_id`; tactic data is `result.tactic_details[0]`. Add-on tasks can have an empty `email_type`: the repository is the source of truth for type.
- A task with no linked program is a valid state, not a failure.
- Brief tabs come from `brief_tabs` (older name `document_tabs`); there is no separate tab-listing process.
- `subject_line_details` is declared but never populated. Ignore it.

## `tactic_from_email_brief`

- No tactic returned means the brief is not linked to a tactic: stop ST-01. Success returns only tactic identity; call `get_tactic_details` next with the returned `tactic_id`.

## `get_confirmation_email_content` / `get_waitlist_email_content`

- Input `tactic_id` only. Content tokens are `CA_*` (confirmation) or `CW_*` (waitlist).
- Not returned: CTA text, CTA URL, banner, eyebrow, display tokens, calendar links, any flag. CTA URL still goes out (`[edit]/editor-parameters.md`, "CTA URL"); the rest follows `[edit]/confirmation-waitlist-path.md`.
- Failure messages: `Tactic link is missing` (retry once via the Tactic Selection App, then CW-01); `Marketo program for <tactic link> Tactic is missing. Please reach out to #ask-mops` (CW-03); `Tactic Marketo Program is missing email tokens.` (not a stop: fill the tokens from the syntax and the event details; never route to create). `In-valid process name.` means CW-02; don't switch process.
