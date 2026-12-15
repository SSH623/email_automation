# Stage messages

Every stop that needs Marketing Operations uses one copy-paste message. It tells the requester where the process stopped, and gives the skill owner enough detail to find the exact step. [edit]/failure-handling.md holds the stop rules; this file holds the message text. Each rule there names a stage code from the tables below.

## When to use it

- Use it for every stop that is an error or a block: a tool fails, data is missing or unusable, access can't be verified, or a required tool is unavailable.
- Don't use it when the requester chooses to stop (for example declines task creation, declines to share the brief, or asks to stop). Say only `Okay, I've stopped here. Nothing was changed.` and stop.
- Don't use it for the hand-off to Create mode ([create]/create-mode.md) ("Selected tab has no email" in [edit]/failure-handling.md). That is a hand-off, not a block.
- It replaces the old "flag this on the email task and tag the assignee" wording everywhere, including pop-ups. There is no task-flag option.

## Message format

Give one short line, then the message in a code block so it can be copied in one click, then one line below the block. Write all of it in English, even when the email is in another language.

````text
The process stopped at <stage name>.

```text
Email revision stopped
Stage: <code> <stage name>
Email: <email type>
Task: <task link>
Reason: <reason>
```

Copy this and paste it in the #ask-mops Slack channel.
````

Fill-in rules:

- **Link:** exactly one link line. Use `Task: <task link>` when a task link is known. Otherwise use `Tactic: <tactic link>`; this is always the case for confirmation and waitlist. If neither is known yet, use `Link: <link the requester gave>`; if they gave none, write `Tactic: not selected`.
- **Email:** the email type in plain words, for example `Confirmation`, `Waitlist`, `5-day reminder`, `2-hour reminder`, `Event cancellation`, `Event postponement`, `Pre-event`, `Post-event (registrants)`, `Post-event (attendees)`. If it isn't known yet, write `Not identified yet`.
- **Reason:** the reason from the tables below, in plain, non-technical English. Fill the `<...>` parts. Never include internal IDs, raw tool responses, error payloads or logs. Links are allowed.
- **No matching row:** if a tool fails or is unavailable at a step with no specific row, use that step's code and the reason `<What was being done> didn't work.`, for example `Loading the email from the automation platform didn't work.`

## Any tool failure (applies to every tool, every path)

Whenever any tool returns `process_flag: false`, an error code, or an error message, stop and give the stop message above. Read the returned `msg` or error, work out what it means, and write the Reason as one plain sentence a requester can paste to #ask-mops and Marketing Operations will understand. Keep the meaning, names and any link from the response. Drop raw payloads, IDs, stack traces and jargon. The stage code and name come from the step that failed; if no row fits, use the "No matching row" rule. The message always goes in the code block so it can be copied in one click.

**Exceptions (confirmation and waitlist path only):** the `process_flag` of `get_tactic_details` is ignored as long as the tactic details are returned, and missing email tokens are not a stop ([edit]/confirmation-waitlist-path.md, Step 1).

## Confirmation and waitlist path

| Code | Stage name | When | Reason |
|---|---|---|---|
| CW-01 | Find the tactic | No tactic could be resolved: the Tactic Selection App is unavailable, nothing was selected, or `Tactic link is missing` came back again after the retry | `The tactic couldn't be found.` |
| CW-01 | Find the tactic | A brief link was given and no tactic could be resolved from it or from the Tactic Selection App | `The brief isn't linked to a tactic, so the tactic couldn't be found.` |
| CW-01 | Find the tactic | The tactic details are missing: `get_tactic_details` errors, or `result.tactic_details` is missing or empty | `The tactic details couldn't be found.` |
| CW-02 | Load the <confirmation/waitlist> email | The content call errors, the process name is rejected, or it fails with a `msg` that no other row covers. Missing email content is not a stop ("No email content returned" in [edit]/confirmation-waitlist-path.md) | `The <confirmation/waitlist> email couldn't be loaded for this tactic.` |
| CW-03 | Check the tactic program | The tactic program ID is missing ("Check tactic program ID" in [edit]/edit-mode.md) | `This tactic has no automation-platform program yet, so the editor can't open. Marketing Operations needs to add the program.` |
| CW-04 | Read the drafted content | The tactic's brief or the shared document can't be opened or read | `The document with the drafted email content couldn't be opened or read.` |
| CW-04 | Read the drafted content | The brief has no tabs, or no tab could be confirmed | `The brief's tabs couldn't be read, so the drafted content couldn't be found.` |
| CW-04 | Read the drafted content | No content for the requested email was found, even in the document the requester shared | `No <confirmation/waitlist> content was found in the shared content.` |
| CW-05 | Confirm event details | A required event detail is still missing or unclear after asking | `A required event detail is missing: <detail names>.` |
| CW-06 | Build calendar links | calendar_links.py can't run or fails | `The calendar links couldn't be created.` |
| CW-07 | Open the editor | The editor is unavailable, won't launch, doesn't accept calendar links, or a required editor field can't be filled | `The email revision editor couldn't be opened.` (add `It doesn't accept calendar links.` or `A required field couldn't be filled: <field>.` when that is the cause) |

This path never validates the tactic (CW-08 is retired).

## Standard path

| Code | Stage name | When | Reason |
|---|---|---|---|
| ST-01 | Find the tactic | No tactic could be resolved, or the lookup failed | `The tactic couldn't be found.` |
| ST-01 | Find the tactic | The brief given isn't a Google Doc (any path) | `The brief isn't a Google Doc. Please provide a Google Doc brief linked to a tactic.` |
| ST-01 | Find the tactic | A Google Doc brief returned no tactic from `tactic_from_email_brief` (any path) | `This brief isn't linked to any tactic, so it can't be used. Please provide a brief document linked to a tactic.` |
| ST-01 | Find the tactic | The brief doesn't belong to the resolved tactic, or the link is ambiguous | `The brief isn't linked to this tactic.` |
| ST-02 | Check the tactic program | The tactic program ID is missing ("Check tactic program ID" in [edit]/edit-mode.md) | `This tactic has no automation-platform program yet, so the editor can't open. Marketing Operations needs to add the program.` |
| ST-03 | Check brief access | Sharing can't be completed, access can't be verified, the permission tool is unavailable, or access is still denied after one retry | `The brief can't be read until mktg-requests@mongodb.com has access.` |
| ST-04 | Select the brief tab | The brief has no tabs and the requester can't confirm the brief, or the brief search still fails after one retry | `The brief's tabs couldn't be read.` |
| ST-05 | Match the email | No single email can be identified after matching and asking | `The email couldn't be matched to one email in the brief.` |
| ST-06 | Check the task | Task creation fails after one retry | `The tracking task couldn't be created.` |
| ST-14 | Validate the tactic | `test_validity` doesn't return valid | The returned `msg`, rewritten in plain words |
| ST-14 | Validate the tactic | `Email_Utility` is unavailable or the call fails | `The tactic couldn't be validated.` |
| ST-07 | Set the sequence number | The sequence number can't be confirmed | `The email's sequence number couldn't be confirmed.` |
| ST-08 | Load the email content | The task's linked program returns nothing and isn't confirmed as deleted, or loading from the automation platform fails with no approved brief fallback | `The email couldn't be loaded from the automation platform.` |
| ST-08 | Load the email content | The selected email's content can't be isolated in the brief | `The selected email's content couldn't be found in the brief.` |
| ST-09 | Confirm event details | A required event detail is still missing or unclear after asking | `A required event detail is missing: <detail names>.` |
| ST-10 | Build calendar links | calendar_links.py can't run or fails | `The calendar links couldn't be created.` |
| ST-11 | Check schedule and audience | Returned schedule timing contradicts the scheduled flag | `The email's send schedule details don't match its scheduled status.` |
| ST-12 | Open the editor | The editor is unavailable, won't launch, doesn't accept calendar links, or a required editor field can't be filled | `The email revision editor couldn't be opened.` (add `It doesn't accept calendar links.` or `A required field couldn't be filled: <field>.` when that is the cause) |

Template detection never stops the process or asks a question (ST-13 is retired).


## Create mode stops

Create mode uses the same message format. Use the stage code of the failing step where one exists (ST-14 for validation). Otherwise:

| Code | Stage name | When | Reason |
|---|---|---|---|
| CR-01 | Build the email brief | `build_email_brief` fails, returns `process_flag: false`, or `Email_Utility` can't be found | The returned `msg` in plain words, or `The email brief couldn't be started.` |
| CR-02 | Create the email task | `add_task` fails twice | `A task couldn't be created for the <email type> email.` |
| CR-03 | Load Email Studio | The tool or connection isn't configured, or the load call fails | `Email Studio couldn't be opened.` |
| CR-04 | Check the brief fields | Brief fields are missing but the repository already has rows for the tactic | `The saved brief is missing fields: <field names>. Please reach out to us so we can check what happened.` |

Rule: Email field = the email type in plain words (or `Whole set` when several are in scope), Link = `Tactic: <tactic link>`.
