# Tasks: linking, consuming, creating

Every email except confirmation and waitlist is linked to one Workfront email task. This file is the single source for finding, consuming and creating those tasks, in both modes. Names follow references/shared/glossary.md.

A task link or task ID never belongs to a confirmation or waitlist email: those are event emails with no task (references/shared/glossary.md "Event emails"). If a task's repository type comes back confirmation or waitlist, ignore the task and use the tactic path.

## Task names mean nothing

- Workfront generates every task name. A task made by `add_task` carries the `email_type` you passed in its name, but the skill never reads the type from a name; older and free tasks are named like `Email N - Add on` and tell you nothing. Task names are never used to decide the type.
- A task becomes a reminder, postponement, cancellation, know-before-you-go or last-minute task the moment the skill links it to that email. From then on the **repository's `email_type`** is the only source of truth for what the email is.
- The only meaning a name has is the slot for promotional emails: `Email N` (pre-event slot N) and `Post Event comms 1` / `2` (post-event registrant / attendee).
- After `add_task`, link the returned `task_id` and `task_name` to the email it was created for, with no checks and no questions.

## Reading the tasks

Use `task_list` from the one `get_tactic_details` call (groups → `email_tasks` → steps). For a task link, find the task in this `task_list` by `task_id` (the tactic comes from the Tactic Selection App). Don't call it again in the same request.

- **Email task:** a task with a direct child named "Email scheduled - …".
- **Mapped task:** an email task that has an `email_program_id`, **or** whose `task_id` appears on any repository row. The link is permanent: never reuse it, never link it to a new email, and never link one task to two emails.
- **Free task:** an email task that is not mapped by either test. An empty `email_program_id` alone never makes a task free.
- **Cross-check the repository every time:** `email_repository` `read_email_program` with `tactic_id` (read once per request, reused). Before any task is treated as free, confirm no repository row carries its `task_id`. If the repository can't be read, don't guess: use `add_task` instead of reusing a task.

### Task link as the input

Requester gives a task link → take `task_id` from the URL (split by `/`, from 0: index 7 is `task`, index 8 is the ID; SKILL.md "Inputs"), The link gives no tactic. Open the Tactic Selection App for the tactic, then run validation (not for confirmation or waitlist) and `get_tactic_details`. Find the task in `task_list` by `task_id`. The email is that task's email: scope `single`, mode by data (references/shared/modes-and-scope.md).

## Task rule (global)

Each email family uses only tasks of its own group. The group and type come from `task_list` (`Pre-Event Emails`, `Post-Event Emails`, `Email Campaign Add On`, `Unknown`).

- **Pre-event:** use free tasks of the `Pre-Event Emails` group, in order (Email 1, Email 2 …), up to the plan's `number_of_emails`. Not enough free ones: `add_task` with `email_type` `pre_event` for the rest.
- **Post-event (registrant, attendee):** use free tasks of the `Post-Event Emails` group (`Post Event comms` 1 and 2). Missing: `add_task` with the matching post-event `email_type`.
- **Reminders, postponement, cancellation, know before you go, last minute:** never look for a free task. Always `add_task`, one new task per email, every time.
- **Add-on and Unknown tasks, and leftover tasks:** never used, never filled, never asked about. Someone can claim them later.
- Mapped tasks (program ID or repository row): leave alone.
- If a task's group and the planned email disagree, it is not free for that email.

### Automatic reminders (7D, 3D, 1D)

Create mode, whole set: the skill builds **7D, 3D and 1D reminders by default**, every time, for virtual and in-person events alike. Never ask whether to create them.

Order of work, strictly:

1. **Calculate which reminders fit, before touching any task** (create mode only; an existing reminder is never dropped or re-dated). For each of 7D, 3D, 1D: send date = `event_start_date` minus N calendar days, with a Saturday or Sunday moved to the preceding Friday. Compare to today in the event's timezone. If the send date is before today, **drop that reminder**. Don't move it to today. In a whole-set build the drop is silent; when the requester asked for that reminder (single or named), say `No reminders left to create.` if nothing remains.
2. **Cross-check the repository.** A reminder of that type that already exists in the repository or platform (same `email_type`) is done: skip it.
3. **Call `add_task`**, one reminder at a time, in order 7D, 3D, 1D, for every reminder that remains. No orphan tasks: never create a task for a reminder that was dropped or skipped.
4. Link each returned task to its reminder.

1H to 3H reminders and other durations are created only when the requester asks for them, via "Repeatable one-off emails" (references/shared/modes-and-scope.md).

## Which emails look for a free task

Only pre-event and post-event emails look for a free task (own group only, repository cross-check included) before any `add_task`. Every other family calls `add_task` directly.

Everything below that mentions free tasks applies to pre-event and post-event only.

## Linking one extra email (Email Studio already loaded)

An email of the first group is requested after the set is loaded. Find a free task by the same rules and link it:

1. Compute free tasks with the repository cross-check above (excluding tasks already linked this session).
2. **Exactly one free task and one new email** → link it, no question, subject to the compatibility rule below.
3. **More than one free task** → ask which (pop-up for four or fewer, chat otherwise).
4. **No free task** (or the only free task is not compatible) → `add_task`.

### Compatibility rule

- A free **Post Event comms** task links only to a post-event email.
- A free **Email N** (pre-event) task links only to a pre-event email.
- Anything else is not used: call `add_task` for that email instead. Reminders and one-offs never take a free task.

## Creating a task: add_task

Call `Email_Utility` with exactly:

```json
{ "process_name": "add_task", "tactic_id": "<tactic_id>", "email_type": "<email_type>" }
```

- `email_type`: the email's value from the glossary (`pre_event`, `post_event_registrant`, `reminder-7D`, `postponement` …).
- No `task_type`, no label, no count. The tool puts the `email_type` into the task name and does not fail on these values (`KBYG`, `last_min`, `reminder-2H` included). Still never read the type from a task name; the repository's `email_type` stays the source of truth.
- **One call per task, one after another**, waiting for each response before the next.
- Take `tactic_id` from the tactic details (or the tactic link: split by `/`, from 0: index 7 is `project`, index 8 is the ID).
- Use the returned `task_id` and `task_name`. If the response has no `task_id`, treat creation as failed.
- Failure: retry once. If it still fails, Create mode stops with `A task couldn't be created.` plus the #ask-mops line, and doesn't call Email Studio. Edit mode follows "Task creation fails" in [edit]/failure-handling.md.
- A task created this session has the tool's default email launch date (14 days from today). That is not a real launch date: use the calculated `email_launch_date` from the plan ([create]/campaign-operations.md), or for the one-off types today's date.

## Link a task (email exists, no task)

Reminder-style and promotional emails always need a task. When an email exists (repository or platform) but no task is linked:

1. Pre-event and post-event: run the task rule above (own group only, compatibility rule included). One fitting free task → link it. Several → the first in `task_list` order.
2. Reminders, postponement, cancellation, know before you go, last minute, or no fitting free task → `add_task` for that email's `email_type`.
3. Link the task. Never change task status, comments or the brief.

Edit mode, no task selected: ask first. Edit mode asks consent before creating a task ([edit]/standard-email-path.md Step 6). Create mode never asks.

## One-off emails: postponement, cancellation, know before you go, last minute

1. Repository check for repeatables (references/shared/modes-and-scope.md): found → ask `Edit it, or create another?`; edit uses its linked task.
2. Not found, or `Create another` → call `add_task` directly with that `email_type` (no free-task search), link the returned task, create the content from the requester's details, then load Email Studio.

## Verify before loading

- Every email except confirmation and waitlist has `task_id` and `task_name`.
- No task is linked to two emails.
- No mapped task was linked to a new email.
- No task exists for a dropped or skipped reminder.
