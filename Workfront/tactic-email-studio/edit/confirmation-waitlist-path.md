# Confirmation and waitlist path

Use this path only for confirmation and waitlist emails. Shared rules (message style, "Found it" line, stop messages, program ID terms, tactic program ID check, language, editor last) are in edit-mode.md.

Confirmation and waitlist emails are standalone: they always exist in the tactic's own automation-platform program (the tactic program ID) with default text, never have or need a tracking task or task link, and have no schedule or audience guardrails. A request to create, set up or write one is a revision on this path. Never send these emails to Create mode ([create]/create-mode.md).

This path never calls `test_validity`, and a failed validation never blocks it. The tactic itself blocks this path in only two cases: its details are missing (CW-01) or its program is missing (CW-03).

This path skips brief access checks, matching, the task check, the source question, flag checks and template detection. After `get_tactic_details`, one utility call returns the email's content and the event details. A brief or other document is read only when the requester says the email's content is already drafted (Step 3). The requester may be asked only for: the tactic (when no link is given), the brief tab (when the brief has several), another document (when the content isn't in the tactic's brief), blank event details. Language is never asked (the brief builder sets it).

In this file, `<P>` means `CA` for confirmation and `CW` for waitlist. Handle only the email the requester asked for, and never offer the other one. If they ask for both, run this path for confirmation first and then again for waitlist; each run ends with its own editor launch.

1. Look up the tactic and load the email.
2. Check tactic program ID.
3. Drafted content (only when the requester says it exists).
4. Event fields and calendar links.
5. Fill the content.
6. Launch the editor.

## 1. Look up the tactic and load the email

- **Google Doc brief link or ID:** call `email_editor_utility` (`tactic_from_email_brief` stays on this tool) with `process_name: "tactic_from_email_brief"` and `brief_id: "<BRIEF_DOC_ID>"`, and use the returned `tactic.tactic_link`. If no tactic is returned, the brief isn't linked to a tactic: stop with ST-01 ([studio]/SKILL.md "Inputs" (Brief)). Don't use the Tactic Selection App for a given brief. Keep the brief as the drafted-content source if the requester says the content is in it.
- **Brief in another format** (Word, PDF, text file and similar): not accepted. Stop with ST-01 ([studio]/SKILL.md "Inputs" (Brief)).
- **Any other link** (in the request or active context): pass it as-is. Do not question it or ask for a different link.
- **No link:** do not ask for one. Load the Tactic Selection App and use the selected tactic's link.
- Get the tactic details: `get_tactic_details` ran once with `{"process_name": "get_tactic_details", "tactic_id": "<tactic_id>"}` on `Email_Utility`. Judge it by its data, not by its `process_flag`:
  - **Details missing:** the call errors, or `result.tactic_details` is missing or empty. Stop with CW-01 ("Tactic details are missing" in failure-handling.md).
  - **Details returned:** continue, even if `process_flag` is `false`.
- Take `event_program_id` from `tactic_details` (older name: `tactic_marketo_program`). If it's missing or blank, stop with CW-03 ("Check tactic program ID" in edit-mode.md). Ignore the response's tasks; this path never uses them.
- Then call `Email_Utility` with the `tactic_id` only:
  - Confirmation: `{"process_name": "get_confirmation_email_content", "tactic_id": "<TACTIC_ID>"}`
  - Waitlist: `{"process_name": "get_waitlist_email_content", "tactic_id": "<TACTIC_ID>"}`
  The tool finds the event program itself; `event_program_id` from the tactic details is used only for the tactic program ID check.
- Check `process_flag` and `msg` of this content response (and nested `result.*` if wrapped). The response groups and messages are in [studio]/references/tools/email-editor-utility.md.

**On success (`process_flag: true`):** say `Found it: <tactic.tactic_title>.` (once; not again if it was already said) and continue.

**On failure (`process_flag: false`):** follow the row for that `msg`. When the row is a stop, give only the stop message, without the "Found it" line:

| `msg` | What to do |
|---|---|
| `Tactic link is missing` | Load the Tactic Selection App and repeat the same call once with the selected tactic's link. If it still fails, stop with CW-01. |
| `Marketo program for <tactic link> Tactic is missing. Please reach out to #ask-mops` | Stop with CW-03 ("Check tactic program ID" in edit-mode.md). |
| `Tactic Marketo Program is missing email tokens.` | Not a stop. Continue as "No email content returned" below. |
| Anything else | Stop with CW-02 ("Email can't be loaded" in failure-handling.md). |

**No email content returned:** these emails normally always have content. If the response still has no `marketo_program_body` group (or the `msg` says the email tokens are missing), don't stop and don't switch to Create mode ([create]/create-mode.md). Treat every `<P>_*` token as blank and fill it in Step 5 from the syntax and the event details. Where the response also lacks the `tactic` group, use `result.tactic_details[0]` from `get_tactic_details` (`tactic_title`, `tactic_author`, `event_program_id`, `brief_id`, `event_link`).

**No event details returned:** if the response has no `marketo_programs` group, take the title, dates, location and description from `result.tactic_details[0]` (`event_name`, `event_start_date`, `event_end_date`, `event_location`, `event_description`) and treat the rest as blank. Step 4 asks the requester for any required detail that is still blank.

## 2. Check tactic program ID

Already done in Step 1 against `event_program_id` from `get_tactic_details`. If the email content response also returns a blank program ID, the same stop applies.

## 3. Drafted content

Run this step only when the requester says the email's content is already drafted (in their brief, another document, or the chat). Otherwise skip to Step 4 and use the returned `<P>_*` tokens as the content.

1. **Content pasted in the chat, or a document other than the tactic's brief:** use it directly and go to item 5.
2. **The tactic's brief:** use `tactic.brief_document_id` from Step 1. Don't run the `mktg-requests@mongodb.com` access check on this path; confirm only that you can open and read the document. If you can't, stop with CW-04.
3. **Tabs:** use `brief_tabs` (older name: `document_tabs`) from the Step 1 `get_tactic_details` response; don't call it again. Ignore its tasks and don't run any standard-path step. One tab: select it automatically. Several tabs: ask which tab to use (pop-up for four or fewer, chat for more); don't infer from order or title. No tabs: ask the requester to confirm the brief; if it stays unresolved, stop with CW-04.
4. **Find the content:** query Glean Chat/Search on the confirmed document and tab, for example:
   > In Google Document <BRIEF_DOCUMENT_ID> under tab '<SELECTED_TAB_NAME>', return the <confirmation/waitlist> email content: subject line, preheader and body text. Quote each value exactly as written. If a field is blank or a placeholder, say it is not specified. Do not infer missing values.
5. **Not found:** if the brief has no content for the requested email, ask in one line: `Where is the <confirmation/waitlist> content? Share the document or paste it.` Read whatever they share, in any format. If it can't be opened or read, or still has no content for this email, stop with CW-04.
6. Use only the content for the requested email; ignore content for any other email.

## 4. Event fields and calendar links

Event details come from the `marketo_programs` group of the Step 1 content response, and the event landing page from its `tactic` group. Only when a group is missing, use the `get_tactic_details` values named in Step 1. Do not call any other tool to look them up, and don't ask the requester for details the response already has.

| Response field | Used for |
|---|---|
| `EventTitle` | `email_event_title`, calendar title |
| `EventStartDate` + `EventStartTime` | `event_time_start_local`, `email_event_datetime`, When line |
| `EventEndDate` + `EventEndTime` | `event_time_end_local` |
| `EventTimezone` | `timezone`, `email_event_datetime`, When line |
| `EventLocation` | `location`, Where line |
| `EventDescription` | Calendar description (`event_details.description` and `--description`), with the CTA URL added per item 4 |
| `tactic.event_landing_page` | `email_cta_url` when the drafted content has no CTA URL (source 2 of the CTA URL rule), and the calendar description per item 4 |

1. **Required fields:** `EventTitle`, `EventStartDate`, `EventStartTime`, `EventEndDate`, `EventEndTime`, `EventTimezone`. Treat blank, `TBC`, `TBD` and `{{...}}` placeholders as blank. If any are blank, follow "Event data missing or unclear" in failure-handling.md: ask the requester for all the blank fields in one short chat message, then wait. If any is still missing after asking, stop with CW-05. Calendar links can't be built without them, so don't guess.
2. **Optional fields:** `EventLocation`, `EventDescription` and `tactic.event_landing_page`. Never ask for them; pass empty if blank (the description may still get the CTA URL, item 4). A blank location shows as `Virtual` in the Where line.
3. **Display fields:** build `email_event_title` and `email_event_datetime` from the confirmed values as described in "Event display fields" and "When and Where lines" in editor-parameters.md. Leave `email_eyebrow` empty: these emails have no eyebrow.
4. **CTA URL in the calendar description:** before the calendar links, choose the CTA URL per "CTA URL" in editor-parameters.md: a CTA URL in the drafted content from Step 3 first (the returned tokens have none), then `tactic.event_landing_page` from Step 1, then the default `https://www.mongodb.com` (UTMs appended to the last two). Then build the description per "Calendar description" in editor-parameters.md: `EventDescription` when it is real content, then the CTA URL without its `utm_*` parameters on its own line, only when it came from the drafted content or the event landing page. The default URL never goes in the description. Pass the result in `event_details.description`.
5. **Calendar links:** always generate all four with [studio]/scripts/calendar_links.py (`--title`, `--start`, `--end`, `--tz`, `--location`, and `--description` with the item 4 description) from the confirmed values. Use `--format both` for confirmation (its `body_para_3` holds the HTML block) and `--format json` for waitlist (its body has no calendar block). Any calendar links already in a confirmation token are replaced, not validated. See [studio]/references/content/calendar-links.md. If the script can't run, follow "Calendar links can't be created" in failure-handling.md.

## 5. Fill the content

Follow [studio]/references/content/syntax-confirmation.md or [studio]/references/content/syntax-waitlist.md for the requested email only. Never read the other family's `<P>_*` tokens.

- **Source for each token:** the drafted content from Step 3 when there is one, otherwise the returned `<P>_*` token.
- **Drafted content:** place it in the tokens the syntax defines (heading in `body_para_1`; main message and When/Where in `body_para_2`; `body_para_3` holds the calendar block for confirmation and the sign-off for waitlist). Keep the requester's wording. For a token the drafted content doesn't cover, keep the returned token if it is real content; otherwise fill it from the syntax.
- **Returned tokens:** keep real content as is. Where a token contains default placeholder text (for example `Event Title TBC`), replace only the placeholder with the confirmed event detail. Where a token is blank or entirely a placeholder, fill it from the syntax.
- **No salutation:** remove it from drafted content and returned tokens alike, wherever it sits ("No salutation" in [studio]/references/shared/email-studio-load.md). The returned default content usually has one under the heading. Check again right before the load call.
- **Every token in the syntax gets a value; no token in the syntax is passed empty.** If removing the salutation empties `body_para_1`, fill it with the heading from the syntax. Tokens not in the syntax (CTA text, eyebrow, banner image) stay empty. The CTA URL is the exception: always pass the one chosen in Step 4.
- Body values are HTML fragments, never Markdown or full HTML documents.

## 6. Launch the editor

Fill the editor using these sources plus the fixed values in "Confirmation and waitlist values" in editor-parameters.md.

| Editor field | Source |
|---|---|
| `email_subject_line_1` | Step 5 (`<P>_subject_line`) |
| `email_preheader_text_1` | Step 5 (`<P>_preheader_text`) |
| `email_body_para_1`, `_2`, `_3` | Step 5 (`<P>_body_para_1`, `_2`, `_3`, as HTML fragments) |
| `email_from_name` | `marketo_program_body.email_from_name` (default `MongoDB`) |
| `email_reply_to_email_address` | `marketo_program_body.email_reply_to_address` (default `noreply@mongodb.com`) |
| `email_utm_source`, `_medium`, `_campaign`, `_content` | `marketo_program_body.utm_*`; blanks follow the UTM rules in editor-parameters.md |
| `email_event_title`, `email_event_datetime`, `event_details.*` | Step 4 |
| `email_eyebrow` | Empty (not part of these emails) |
| `tactic_link`, `tactic_marketo_program_id`, `tactic_title` | `tactic` group |
| `brief_document_id` (and `brief_document_url` where supported) | The full brief document link, built from `tactic.brief_document_id` when only the ID is returned ("Brief document link" in editor-parameters.md) |
| Author parameter (`task_author`) | `tactic.tactic_author`: same person as the task author, always passed (see "Author" in editor-parameters.md) |
| `email_cta_text` | Empty (not part of these emails) |
| `email_cta_url` | Step 4: the CTA URL rule (drafted content, then `tactic.event_landing_page`, then the default, with UTMs on the last two); never empty |
| `email_banner_image` | Empty |

Use the returned `email_label` as the email label and name; build it from the tactic title only when it is blank (see "Confirmation and waitlist values"). Do not require, look up, or create a tracking task. Then launch the editor per "Editor is always the last tool" in edit-mode.md.
