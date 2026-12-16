# Glossary

The one set of names this skill uses. Every other file follows it. **Field names are always lowercase, with spaces written as underscores** (`email_program_id`, `email_launch_date`). Values keep their own case.

## Objects

Every object has a link and an ID. The skill uses only the fields marked "used"; the rest are defined so the names stay consistent.

| Object | What it is | Link | ID | Used by the skill |
|---|---|---|---|---|
| Tactic | The work item in the task management tool | `tactic_link` | `tactic_id` | `tactic_link` (main input), `tactic_id` |
| Event | The Splash event linked to the tactic (one per tactic) | `event_link` | `event_id` | `event_link` (CTA URL, calendar description) |
| Event program | The automation-platform program for the event. Holds event details and the confirmation and waitlist emails | `event_program_link` | `event_program_id` | `event_program_id` |
| Email program | The automation-platform program for one email, created under the event program | `email_program_link` | `email_program_id` | `email_program_id` (loading an existing email, consumed-task check), `email_program_name` |
| Task | The email task under the tactic | `task_link` | `task_id` | `task_link`, `task_id`, `task_name` |
| Brief | The tactic's Google Doc brief | `brief_link` | `brief_id` | `brief_link`, `brief_id`, `brief_tab_name`, `brief_tab_id` |

- `brief_link` is always `https://docs.google.com/document/d/<brief_id>/edit`. A link to one tab adds `?tab=<brief_tab_id>`.
- The email program's full name in the automation platform is `<event program>.<email_program_name>`, so the same `email_program_name` (for example `pre-event-1`) can repeat under different events.

## Modes

| Term | Meaning |
|---|---|
| Create | An email that exists nowhere yet (no email program, no repository content, no brief content): composed or written, then loaded. Steps: [create]/create-mode.md. |
| Edit | An email that already exists (email program, saved repository content, or brief content). Loaded with its content as is. Two kinds: edit confirmation and waitlist, and edit standard (every other email). Steps: [edit]/edit-mode.md. |
| Salutation | The line that greets the reader (`Hi there,`, `Dear Jane,`, `Ciao`). Never part of the content: Marketo adds it after the build (references/shared/email-studio-load.md, "No salutation"). |
| Scope | `all` (the whole set of emails) or `single` (one email). Set from intent. A task link or a named email is `single`; a tactic link, a brief build or unclear intent is `all`. |

Requesters can phrase things any way they like. Inside the skill the **mode is set per email from data**, never from the verb, and the **scope from intent** (references/shared/modes-and-scope.md).

## Destinations

| Term | Meaning | Tool |
|---|---|---|
| Email Studio | Where emails are loaded and edited, one or the whole set | `Tactic_Email_Studio` |
| Email Editor | The single-email editor view of the same app (loaded through `Tactic_Email_Studio`; `email_revision_tool` is retired) | `Tactic_Email_Studio` |

## Field name mapping (payload name = the only schema; editor name = legacy)

Fill payload names. Editor names appear only in `[edit]/editor-parameters.md` and the retired `email_revision_tool` schema.

| Payload (use this) | Editor (legacy) |
|---|---|
| `subject_line_1` | `email_subject_line_1` |
| `preheader_text_1` | `email_preheader_text_1` |
| `from_name` | `email_from_name` |
| `reply_to_email_address` | `email_reply_to_email_address` |
| `body_para_1`–`3` | `email_body_para_1`–`3` |
| `cta_text` | `email_cta_text` |
| `cta_url` | `email_cta_url` |
| `eyebrow` | `email_eyebrow` |
| `event_title` | `email_event_title` |
| `event_datetime` | `email_event_datetime` |
| `utm_source`, `utm_medium`, `utm_campaign`, `utm_content` | `email_utm_source`, `email_utm_medium`, `email_utm_campaign`, `email_utm_content` |
| `sequence` | `email_sequence` |
| `email_label`, `email_type`, `email_name` | same, prefixed where the editor does (`email_label`, `email_type`, `email_name`) |
| `task_id`, `task_name` | `email_task_id`, `email_task_name` |
| `email_program_id` | `email_marketo_program_id` |
| `email_launch_date` | `email_launch_date` |
| `email_scheduled`, `audience_secured`, `schedule_time`, `schedule_time_zone` | `email_schedule`, `audience_secured`, `email_schedule_time`, `email_schedule_time_zone` |

## Event emails

Confirmation and waitlist are **event emails** (they live in the tactic's own event program), not email programs. They never have a task link or task ID, never map to a task, and a task link or ID is never theirs. Each is loaded on its own (`references/shared/email-studio-load.md` "Separate loads").

## Emails

| Field | Meaning | Example |
|---|---|---|
| `email_type` | What the email is: `pre_event`, `post_event_registrant`, `post_event_attendee`, `cancellation`, `postponement`, `KBYG`, `last_min`, `reminder-1D`–`reminder-7D`, `reminder-1H`–`reminder-3H`, plus `confirmation` and `waitlist` (never get a task). After a task is linked, the repository's `email_type` is the source of truth | `reminder-5D`, `pre_event` |
| `email_group` | Email types that share rules: `standalone` (confirmation, waitlist), `reminder` (every reminder, cancellation, postponement, know before you go, last minute: reminder template and layout, always a task), `promotional` (pre-event, post-event) | `reminder` |
| `mode` | Per email: `create` or `edit`, from data | `edit` |
| `scope` | Per load: `all` or `single` | `all` |
| `sequence` | The email's number within its email type, from 1 | `2` |
| `email_name` | Email type (hyphen form) + sequence. Becomes `email_program_name`. Exception: confirmation and waitlist use the full email label instead (see `[edit]/confirmation-waitlist-path.md`) | `pre-event-2`; confirmation/waitlist: `mongodb-a-farewell-whats-next-confirmation-1` |
| `email_label` | Event slug + email type (hyphen form) + sequence. The display name in Email Studio. Never set at task creation; Workfront names tasks (`task_name`) and the skill never reads that name | `mongodbaiday-pre-event-2` |
| `event_slug` | Hyphenated lowercase letters from the event title, spaces become `-`, digits dropped (rule in [edit]/editor-parameters.md) | `mongodb-a-farewell-whats-next` |
| `tactic_name` | The tactic's name in the task management tool, used as is | `MongoDB AI Day – Bengaluru` |
| `event_title` | The event's name; comes from the tactic details when it is a proper title. If it is missing or a raw Workfront code: search Glean with the requester's email and the tactic link; if Glean finds nothing, ask the requester for the title. The one name used in the payload, the editor and the tokens | `MongoDB AI Day` |
| `template`, `layout` | The email's design: a template and a layout within it. There is no theme | |

## Tokens

The content fields of an email. They are tokens in the email program.

`subject_line_1`, `subject_line_2`, `subject_line_3`, `selected_subject_line`, `selected_subject_line_index`, `preheader_text_1`, `preheader_text_2`, `preheader_text_3`, `selected_preheader_text`, `selected_preheader_text_index`, `from_name`, `reply_to_email_address`, `body_para_1`, `body_para_2`, `body_para_3`, `cta_text`, `cta_url`, `eyebrow`, `banner_image_url`, `event_title`, `event_datetime`, `utm_source`, `utm_medium`, `utm_campaign`, `utm_content`.

- `cta_url` is `event_link` plus UTMs; with no `event_link`, `https://www.mongodb.com` plus UTMs.
- `cta_text` is the button label.
- When an email is loaded, the selected subject line and preheader are the ones the requester chose; they go to the Email Editor as the subject line and preheader. With no selection, use `subject_line_1` and `preheader_text_1`.

## Dates

| Field | Meaning |
|---|---|
| `email_launch_date` | The date the email goes out. Send date, schedule date and email task due date all mean this: always call it `email_launch_date` |
| `schedule_time` | The scheduled send time, when the email is scheduled |
| `schedule_time_zone` | The time zone of `schedule_time` |

## People

| Field | Meaning |
|---|---|
| `requester_email` | Email address of the person in the chat |
| `task_author` | Email address of the person the task is assigned to |
| `task_author_differs` | Information flag: `true` when both are known and differ. Not a stop, not a warning, never mentioned in chat. Passed to the Email Editor when its schema accepts it |

In prose, "requester" means the person in the chat.

## Task flags

**Values the tools return:** `audience_secured`, `email_scheduled`, `schedule_time`, `schedule_time_zone`.

The skill computes no locks and no 24-hour check. It passes these values exactly as returned.

## Stops

| Term | Meaning |
|---|---|
| Stop | Something went wrong (a tool failed, data is missing). Shows the copy-paste message with its code (references/shared/stage-messages.md) |
| Requester stop | The requester chose to stop. Says only `Okay, I've stopped here. Nothing was changed.` |

## Tools

The Glean tool is **Glean Chat**, for every Glean step (brief reads, templates, event details and copywriter guidance). Registered tool and process names (`email_editor_utility`, `get_tactic_details`, `pull_marketo_email` and so on) keep their registered names.

## Older tool field names

Until the recipes are renamed, a tool may still use an older field name. Read and write the names in this glossary. When a live tool schema or response uses an older name, use that name for that call only. Read field names case-insensitively (`CA_subject_line` = `ca_subject_line`).

| Name in this skill | Older names a tool may use |
|---|---|
| `event_program_id` | `tactic_marketo_program`, `tactic_marketo_program_id` |
| `email_program_id` | `marketo_program_id`, `email_marketo_program_id`, `program_id` |
| `email_programs` | `marketo_programs` |
| `email_program_name` | `program_name` |
| `event_program_body` | `marketo_program_body` |
| `event_link` | `event_landing_page`, `landing_page` |
| `brief_id` | `brief_document_id`, `brief_id` (as an input to `tactic_from_email_brief`) |
| `brief_tabs`, `brief_tab_name`, `brief_tab_id` | `document_tabs`, `tab_name`, `tab_id` |
| `tactic_name` | `tactic_title` |
| `task_author` | `tactic_author` |
| `task_name` | `task_label`, `title`, `email_task_name` |
| `task_link`, `task_id` | `link`, `email_task_link`, `email_task_id` |
| `event_title` | `EventTitle`, `email_event_title` |
| `event_start_date`, `event_start_time`, `event_end_date`, `event_end_time`, `event_time_zone`, `event_location`, `event_description` | `EventStartDate`, `EventStartTime`, `EventEndDate`, `EventEndTime`, `EventTimezone`, `EventLocation`, `EventDescription` |
| `email_launch_date` | `due_date`, `email_due_date`, `send_date` |
| `event_slug` | `metadata_event_slug` |
| `email_scheduled` | `email_schedule` |
| `template`, `layout` | `email_template`, `email_layout` |
| Tokens (`subject_line_1`, `body_para_1`, `cta_url` and so on) | The same name with an `email_` prefix (`email_subject_line_1`), or `ca_` / `cw_` prefixes on confirmation and waitlist |
| — (dropped) | `email_stage`, `restrictions_preserve_send_schedule`, `restrictions_cta_destination_locked` |

## Tasks (Workfront)

| Field | Meaning |
|---|---|
| `task_list` | Groups → `email_tasks` → `steps`, as returned by `get_tactic_details` |
| `group_name` | `Pre-Event Emails`, `Post-Event Emails`, `Email Campaign Add On`, `Unknown` |
| Email task | A task with a direct child named "Email scheduled - …". Holds the flags, launch date and email program ID. Link emails to this task |
| `step_type` | `segmentation_build`, `brief_build`, `technical_qa`, `audience_securing`, `email_scheduled`, `other`. Find a step by type, never by position |
| Free task | An email task with no `email_program_id` **and** no repository row carrying its `task_id`. Cross-checked against the repository every time |
| Mapped task | An email task with an `email_program_id` or a repository row: permanently linked, never reused |
| Task names | Workfront-generated and meaningless to the skill. `add_task` returns names like `Email N - Add on` whatever the email type. Only `Email N` and `Post Event comms 1` / `2` hint at a promotional slot. The repository's `email_type` is the truth (references/shared/tasks.md) |

## Processes

| Tool | Process | Input | Purpose |
|---|---|---|---|
| `Email_Utility` | `test_validity` | `tactic_id` | First call once the tactic is known. Continue only on `process_flag: true`. Never called for confirmation and waitlist |
| `Email_Utility` | `get_tactic_details` | `tactic_id` | Second call, once (first call for confirmation and waitlist). Tactic details, event program ID, brief tabs, task list |
| `Email_Utility` | `get_task_details` | `task_id` | Not used by the flow (returns only groups and orphans). Schema kept for reference |
| `Email_Utility` | `build_email_brief` | `tactic_id` | Create, only when brief fields are missing. Generates and saves the brief; returns only `msg` |
| `Email_Utility` | `get_email_brief` | `tactic_id` | Called by the Brief Builder app, not the skill. Reads the saved brief |
| `Email_Utility` | `enhance_with_ai` | `msg` | Called by the Brief Builder app, not the skill. Rewrites one field |
| `email_repository` | `read_email_program` | `tactic_id` | Every email of the tactic with its `email_type`, content and task. Decides create vs edit |
| `Email_Utility` | `get_email_program_content` | `email_program_id` | Content of an existing email (edit) |
| `Email_Utility` | `get_confirmation_email_content`, `get_waitlist_email_content` | `tactic_id` | Confirmation and waitlist content |
| `Email_Utility` | `add_task` | `tactic_id`, `email_type` | One task per call; no label, no count, no task type; Workfront names it |
| `email_editor_utility` | `tactic_from_email_brief` | `brief_id` | Google Doc brief → tactic |
| `Tactic_Selection_App` | — | `process_name: email briefing` | Pick a tactic when none is given |
| `Email_Brief_Builder` | — | `tactic_id` | The brief app, after `build_email_brief` returned `process_flag: true` |
| `Tactic_Email_Studio` | — | payload per `references/shared/email-studio-load.md` | Load Email Studio, create and edit, last call of each load |
| `email_repository` | — | — | Saves, pulls and updates email content in MongoDB (formerly the email brief schema) |

IDs from links: split the URL by `/` and count from 0: index 7 is the type (`project` = tactic, `task` = task), index 8 is the ID.

## Real `get_tactic_details` shape

Wherever a file says `tactic.<field>`, read it from `result.tactic_details[0]` (see `references/tools/schemas/email_utility.get_tactic_details.json`). `tactic_link` there can be empty: use the link the requester gave. There is no event time zone field: use `event_location` (countries plus area) for the time zone fallback.
