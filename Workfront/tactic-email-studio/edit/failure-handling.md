# Failure handling and stop conditions

Rules apply to both paths unless they are under "Confirmation and waitlist only" or "Standard path only". Task rules never apply to confirmation or waitlist emails.

- **"Stop with <code>"** means: stop and give the copy-paste stop message for that stage code, built as described in [studio]/references/shared/stage-messages.md. The message text lives only there. "Blocked outcome" means the same stop message, using the code of the stage where the process stopped.
- **"Requester stop"** means the requester chose to stop (for example declined task creation). It is not an error: say only `Okay, I've stopped here. Nothing was changed.` and give no stop message.
- Where a rule names two codes, use the CW code on the confirmation and waitlist path and the ST code on the standard path.

## Both paths

- **No link or active tactic context, and the Tactic Selection App is unavailable or cannot resolve a tactic:** stop with CW-01 or ST-01.
- **Link resolves to no usable context, and the Tactic Selection App is unavailable or selection cannot resolve scope:** stop with CW-01 or ST-01.
- **Tactic program ID is missing:** hard stop with CW-03 or ST-02 ("Check tactic program ID" in edit-mode.md).
- **Event data missing or unclear:** required event details are the title, start date and time, end date and time, and timezone.
  - **Missing** (blank, `TBC`, `TBD` or a placeholder): ask the requester for all missing details in one line that names each one (for example `What are the event end time and time zone?`), then wait. These are free-text values, so use chat, not a pop-up. Don't guess, and never call another tool (including `Get_Tactic_from_Permalink`) to look them up.
  - **Unclear** (sources conflict, the end is not after the start, or a date or timezone can't be read): ask in one small pop-up: say briefly what is unclear, offer the likely value, and let the requester confirm or correct it.
  - Never ask for location, description or eyebrow; work out the eyebrow from the location where the email has one.
  - If the requester can't supply a required detail, stop with CW-05 or ST-09. Use confirmed values everywhere they appear: event datetime, When line, calendar links, and anything built from them.
- **Calendar links can't be created:** if [studio]/scripts/calendar_links.py can't run or fails, stop with CW-06 or ST-10. Don't launch with missing or partial links.
- **Editor schema doesn't accept calendar links:** if the live `Tactic_Email_Studio` schema doesn't support the calendar link fields, stop with CW-07 or ST-12 rather than dropping the generated data or calling it with unsupported fields.
- **Required editor parameter cannot be populated:** ask only for the missing information; if it can't be resolved, stop with CW-07 or ST-12.
- **Revision editor will not launch or is unavailable:** hard stop with CW-07 or ST-12.
- **Required tool unavailable at the step that needs it:** stop with that step's code.
- **Any other tool error:** stop with the code of the current step; the reason says in one line what failed. Do not narrate retries.

## Confirmation and waitlist only

- **No validation:** `test_validity` is never called for these emails, and its result never blocks them.
- **Tactic details are missing:** `get_tactic_details` errors, or `result.tactic_details` is missing or empty. Stop with CW-01. Ignore that call's `process_flag`: if the details are there, continue.
- **`Tactic link is missing`:** load the Tactic Selection App and repeat the same call once with the selected tactic's link. If it still fails, stop with CW-01.
- **No email content returned** (no content group, or `Tactic Marketo Program is missing email tokens.`): not a stop. Fill the tokens from the syntax and the event details ("No email content returned" in confirmation-waitlist-path.md).
- **Email can't be loaded:** the content call errors, the process name is rejected, or it fails with any other `msg`. This is a tool failure. Stop with CW-02. Don't generate content, don't switch to Create mode ([create]/create-mode.md), and don't open the editor.
- **Drafted content can't be read:** if the tactic's brief or the document the requester shares can't be opened or read, the brief's tab can't be confirmed, or there is still no content for the requested email after asking once, stop with CW-04.
- **Never route to Create mode ([create]/create-mode.md).** These emails always exist, so "No email of the requested type exists" never applies to them.
- **No flag checks:** these emails never trigger schedule or audience stops or pop-ups.

## Standard path only

- **No email of the requested type exists** (nothing in the repository, the automation platform or the brief): switch to create for that email, with the same tactic, brief and tab, and no question or stop message ([studio]/references/shared/modes-and-scope.md). This never applies to confirmation and waitlist, which always exist. For an empty brief tab, use "Selected tab has no email" below.
- **Brief isn't a Google Doc:** stop with ST-01 on every path ([studio]/SKILL.md "Inputs" (Brief)). A brief must be a Google Doc, because it is used to find the tactic, confirm the brief belongs to it, check access and pick a tab.
- **Brief doesn't belong to the resolved tactic, or no tactic is linked to it:** `tactic_from_email_brief` returned no tactic, or the association conflicts or is ambiguous. Stop with ST-01 on every path.
- **Brief access cannot be shared or verified:** if the user declines to share, that is a requester stop. If sharing cannot be completed, access cannot be verified, or permission tooling is unavailable, stop with ST-03. If a lookup is still denied after verified access and one retry, stop with ST-03.
- **Selected tab has no email → switch to Create mode:** applies only when all of these are true: brief access is verified (Step 3), a tab is confirmed (Step 4), and the discovery query on that exact document and tab returned no email rows (no subject lines, preheaders, Email Labels or Task Links).
  1. **Rule out a bad search first.** If Glean appears to have searched a different document or tab, or returned an error rather than an empty result, repeat the same discovery query once with identical inputs. If it still doesn't return results for the right document and tab, stop with ST-04; don't hand off.
  2. **Offer another tab.** If the brief has more than one tab, ask in a pop-up: `I didn't find any emails in this tab. Do you want to use a different tab?` Options: `Yes`, `No`. On `Yes`, go back to tab selection (Step 4 of standard-email-path.md). On `No`, continue to item 3.
  3. **Check the automation platform before handing off.** If the request names a task link, or a task in the tactic has a task program ID holding an email of the requested family, the email already exists. Don't hand off: skip the source question, use the automation-platform source (Step 8 of standard-email-path.md), and continue.
  4. **Otherwise, hand off.** Stop edit mode: don't match, create tasks or open the editor. Say nothing, then switch to Create mode ([create]/create-mode.md) with no extra question, passing the resolved tactic link, brief document ID and selected tab name so the requester isn't asked for them again. Don't generate the email here.
- **Brief has no tabs:** ask the user to confirm the brief; if it stays unresolved, stop with ST-04.
- **No match or an ambiguous match:** handled by the matching priority in email-matching-rules.md. If no single email can be identified after asking, stop with ST-05.
- **No task selected or linked:** do not call `Tactic_Email_Studio`. Say `To proceed we need an email task. Would you like to create one?` Options: `Yes`, `No`. On `Yes`, create the task (Step 6 of standard-email-path.md), then continue. On `No`, requester stop.
- **User declines task creation:** requester stop; revisions cannot be performed without a tracking task. (This consent applies to edit mode only; Create mode creates tasks without asking, per [studio]/references/shared/tasks.md.)
- **Task creation fails** (`add_task`): retry once. If it still fails, give the stop message for ST-06 only. Its Reason carries the guidance in plain words: `The tracking task couldn't be created. Please create an email send task under the tactic with the tactic intake form, then share the tactic link.` Wait. Do not proceed. If the user asks how to create it, query Glean Chat/Search for the proper process.
- **Sequence unresolved:** if the requester can't confirm the sequence number, stop with ST-07.
- **Task's linked program returns nothing:** call the retrieval tool a second time with the same verified parameters to rule out a transient failure. If it is still empty, ask in a pop-up: `The program linked to this task wasn't found. Has it been deleted or is it no longer needed?` Options: `Yes`, `No`. `Yes`: treat the task as having no usable task program ID and proceed with the selected brief source, if available. `No` or unsure: stop with ST-08.
- **Token retrieval fails without an approved brief fallback:** if retrieval fails or returns no usable content and no brief fallback is approved, stop with ST-08; do not silently substitute another email.
- **Selected content cannot be isolated:** if the selected row cannot be isolated or required source content is missing, ask rather than guessing or substituting another email. If it stays unresolved, stop with ST-08.
- **Flags:** passed exactly as returned. No locks, no 24-hour check, no pop-ups.
- **Schedule timing contradicts the flag:** if schedule timing cannot be calculated because returned timing fields contradict the true schedule flag, treat it as a tool-data error and stop with ST-11. Do not reinterpret a true flag as false.

## Stop without launching

Stop without launching if intended scope remains ambiguous; required context cannot be resolved; the tactic program ID is missing; (standard path only) the brief isn't a Google Doc or does not belong to the selected tactic; required access is denied; (confirmation and waitlist only) the tactic details are missing, the email can't be loaded or drafted content can't be read; a required tab/email/task/source choice is unresolved; (standard path only) no task is selected or linked and the user declines creation; sequence remains unresolved; required event details remain unconfirmed; calendar links can't be created; a requested edit conflicts with a guardrail; required tools/schema are unavailable; token retrieval fails without an approved brief fallback; or selected content cannot be isolated.

Each of these uses the stop message for the stage where it happened, except a requester stop. A switch to Create mode under "Selected tab has no email" is a stop for edit mode, not a block: don't give a stop message.

Not stop conditions: a missing template/layout, or a missing schedule or audience boolean flag (the flags are expected to be true/false).
