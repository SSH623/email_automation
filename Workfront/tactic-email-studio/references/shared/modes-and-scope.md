# Modes, scope and email identification

How the skill decides, for each email, what it is, whether to create or edit it, and how many emails to load. Names follow references/shared/glossary.md.

## Principle

The requester's words only identify the email (or the set). The **data** decides create or edit: whether the email already exists in the automation platform or in the email repository. Never decide the mode from the verb ("create", "set up", "update").

Confirmation and waitlist are the only exceptions: they always exist with default text, so they are always **edit**, never get a task, never touch the repository (no `read_email_program`), and never go to Create. Their content comes from the marketer (pasted or drafted content) first; otherwise from the event program (`get_confirmation_email_content` / `get_waitlist_email_content`).

## Two layers: scope, then mode per email

1. **Scope** (how many emails load) comes from intent.
2. **Mode** (create or edit) is set per email from data.

A whole-set load can mix create and edit emails. Each email carries its own `mode`.

## Scope (intent)

| Intent | Scope | Emails loaded |
|---|---|---|
| Tactic link, "build my email brief", "build/work on my emails", "set up the tactic's emails" | `all` | The whole set: every email in the repository, plus every email the plan still needs (see "Whole set" below) |
| A brief with many rows | `all` | One email per row |
| Names one email: confirmation, waitlist, postponement, cancellation, know before you go, last minute, a reminder (any N), one pre-event or post-event email | `single` | That email only |
| Several emails named by type ("create reminder emails", "edit my reminders") | `all` | Only the emails of that type (the default set for reminders), not the whole set |
| Task link or email link | `single` | The email behind that task |
| Vague ("work on my emails") with a tactic link | `all` | Default to the whole set |
| Intent unclear in any other way | `all` | Default to the whole set. Do not ask |

- Email type named (for example "edit my reminders") → resolve the tactic, load the tactic details, read the repository, then look for emails of that type. If any exist, ask once: edit one of them, or create a new one. See "Repeatable one-off emails". The ask comes after the repository read, never before.
- `scope` goes to Email Studio so the app knows whether to focus on one email or show the whole set (references/shared/email-studio-load.md).

### Whole set

The whole set never includes confirmation or waitlist. They load only when the requester names them (see `[studio]/SKILL.md`, step 7).

- **Edit side:** every row `read_email_program` returns for the tactic, each opened with its saved content.
- **Create side:** the planned emails that have no row yet, in plan order ([create]/campaign-operations.md): pre-event, post-event registrant and attendee, and the automatic reminders (references/shared/tasks.md "Automatic reminders").
- Count of pre-event emails: `number_of_emails` from the brief. Never ask for the count when the brief has it. Count of post-event emails: always two (registrant, attendee). Reminders: references/shared/tasks.md.
- Rows already in the repository count toward the plan: if the plan needs 4 pre-event emails and 3 exist, create 1.

- **Brief rows beyond the plan:** load every brief row. Pair rows with free tasks first in, first out in brief order (references/shared/tasks.md). Never trim to `number_of_emails`.

### Single email

Load that one email in its own mode. Don't load the rest of the set, don't build the plan for other emails, and don't create tasks for them.

## Identify the email

Work out the email's `email_type` before anything else. Sources, in this order:

1. **Repository row or automation-platform email:** its `email_type` / UTM content is the source of truth.
2. **Task:** the task name never carries the type (see references/shared/tasks.md "Task names mean nothing"). Use it only to find the slot: `Email N` is a pre-event slot, `Post Event comms 1` and `2` are post-event slots (registrants, attendees).
3. **Requester's words:** "confirmation", "waitlist", "postpone", "cancel", "know before you go", "last minute", "reminder", "pre-event", "post-event".
4. **Content** (brief row, pasted text): see "Verify the type from content".

### Verify the type from content

Whenever there is content (a brief row, a repository row, an automation-platform email, pasted text), check the type against it before using it:

| Content shows | Type |
|---|---|
| Countdown heading ("N days to go", "N hours to go") | reminder, with that duration |
| Event is cancelled | `cancellation` |
| Event moved to a new date | `postponement` |
| Logistics and arrival details for attendees (what to bring, where to go, how to join) | `KBYG` |
| Last-minute change or late detail shared with registrants, for example a small venue change. Not the pre-event "last chance to register" push, which stays `pre_event` | `last_min` |
| "Thanks for registering / sorry we missed you" | `post_event_registrant` |
| "Thanks for attending" | `post_event_attendee` |
| Invitation or promotion before the event | `pre_event` |

- Label and content agree → use it.
- The repository `email_type` exists → it wins silently over a brief label or content.
- The requester's wording and the email found (repository or content) name different types, or no repository type exists and the label and content disagree → ask once, with the two types as options: `This looks like a <type A>, not a <type B>. Which one is it?` Continue with the answer. Never decide it yourself.
- Still two readings → ask one question with the plausible types as options.
- A brief or content that matches a different type than the requester named: use the content's type for the load and say nothing; only ask if the requester's named type and the content genuinely conflict (for example, "edit my confirmation" and the pasted text is a cancellation). Then ask once: `This reads like a <type> email. Use it as <type>?`

### Free-text brief content

Requester pastes or describes loose content with no table or label:

1. Infer the type from the table above and the requester's words.
2. Found → proceed with that type.
3. Not found → ask one question with these options: `Pre-event`, `Post-event`, `Reminder`, `Other`; on `Other`, ask in chat for the type.
4. Content is a brief row set with several emails → one email per row, each typed separately.

### email_type values

`pre_event`, `post_event_registrant`, `post_event_attendee`, `reminder-1D` to `reminder-7D`, `reminder-1H` to `reminder-3H`, `cancellation`, `postponement`, `KBYG`, `last_min`, plus `confirmation` and `waitlist` (no task).

`KBYG` and `last_min` belong to the reminder family. They are additional requests only: never generated by default, only when the requester asks. Use the names as written: `KBYG` (know before you go) and `last_min` (last-minute change). For existing emails, pass whatever value the repository returns.

## Email groups and layout

| Group | Emails | Layout and content rules |
|---|---|---|
| `standalone` | confirmation, waitlist | Always edit. Own syntax files. No task |
| `reminder` | every reminder, cancellation, postponement, know before you go, last minute | Reminder template and layout (references/content/syntax-reminder.md): fixed layout, no template or layout detection (found flags `false`), calendar block, CTA URL only, eyebrow and CTA text empty. Always has a task |
| `promotional` | pre-event, post-event | Template and layout detection, three composed subject lines (when composed), eyebrow and CTA text. Always has a task |

## Decide the mode per email (data)

Run for every email in scope, after identification, and after reading the tactic data once:

1. Get the email's **task** (references/shared/tasks.md) and its **repository row** and automation-platform program:
   - Task data: `task_list` from `get_tactic_details` (for a task link, find the task there by `task_id`).
   - Repository: `email_repository`, process `read_email_program`, with `tactic_id`. Read it once per request and reuse it.
2. Apply, first match wins:

| What exists | Mode | Content comes from |
|---|---|---|
| The task has an `email_program_id` (the email is already built; no repository row is needed), or a repository row has one | **edit** | `Email_Utility` `get_email_program_content` with `email_program_id` |
| A repository row exists without an `email_program_id` (saved but not pushed) | **edit** | The saved repository content, loaded as is (minus any salutation). Never regenerate it |
| Brief content for this email exists (a row in the brief tab, or pasted text), nothing in the repository or platform | **edit** (load existing content) | Ask once: `Load it from the brief?` (nothing is saved yet). On yes, map the loose text to the tokens for the email type and fill the gaps per the syntax rules. Don't run the composer. On no, plain create |
| Nothing anywhere | **create** | Composed by the skill ([create]/create-mode.md), or written from the requester's details for the one-off types |

- A task link that points at a task with an `email_program_id` is edit. A free task is create.
- Whenever content is already there, load it. Never replace existing content with newly composed copy unless the requester asks for new copy.
- `email_launch_date`, flags for an edit email come from its linked task's **fresh** data (this request's `get_tactic_details`), never from the repository. Edit isn't meant to be bulk: requesters edit one email at a time. When several existing emails are opened together, each is still checked against its own task's fresh flags and the locks are applied per email; for a create email see references/shared/email-studio-load.md "Defaults".

### Pre-event and post-event: match by slot

`Email N` slot ↔ the Nth pre-event email; `Post Event comms 1` ↔ post-event registrant; `Post Event comms 2` ↔ post-event attendee. A task with an `email_program_id` is already that email (edit). A free task is create.

### Add-on tactics

Add-on tactics hold the email directly under "Email Campaign Add On". Treat those tasks like any other email task: mode by data. Add-on task names carry no email type and no registrant or attendee hint, so never read one into them and never ask. A mapped add-on task is edited by data like any other. A free add-on task is never used for a new email (references/shared/tasks.md "Task rule (global)"); the new email gets its own task via `add_task`. For post-event, the first email in plan order is registrant, the second attendee.

## Repeatable one-off emails

Reminder, postponement, cancellation, know before you go and last minute can repeat. Before creating one:

1. Order: tactic, then tactic details, then the repository read. Only then look for emails of that `email_type` on this tactic (repository and automation platform).
2. **None found** → create (references/shared/tasks.md for the task).
3. **One or more found** → ask once, whatever the count: `Edit one of these, or create a new one?` Options: each existing email (by name, for example `reminder-3D`) plus `Create new` (chat if five or more options). Applies to edit and create requests alike.
4. If the requester already named one exact existing email (for example "the 3-day reminder" and `reminder-3D` exists), use it without asking.
5. **Edit** uses the email's linked task. **Create another** takes the next sequence number for that type (existing highest + 1), then a task (references/shared/tasks.md).
6. If the repository holds a match whose task is missing, run references/shared/tasks.md "Link a task" before loading.

Pre-event and post-event are not repeatable this way: they follow the plan and slots.

## Postponement follow-up

After a postponement email is built (new date confirmed), check the other emails so the set doesn't show the old date:

1. Use the repository read (fresh, this request). Check each other email's `email_launch_date` first.
2. **Launch date already in the past → drop it silently.** That email was already sent; never suggest editing it. If every other email is already sent (for example only a cancellation is planned this week), say nothing and stop here.
3. If emails with a future launch date remain, ask once: `Update the other emails to the new date?` Options: `Yes`, `No`.
4. `Yes` → update the event date, time and calendar links in those emails only (content otherwise unchanged), then load them into Email Studio again (scope `all`, mode edit) so the requester can push to the brief and approve. `No` → stop.

## Edge cases

- **Saved but unpushed draft:** repository row, no `email_program_id` → open it with the saved content, no regeneration, mode edit.
- **Email exists in the platform but not the repository:** edit from the platform (`get_email_program_content`).
- **Task exists, no email anywhere:** create, using that task.
- **Email exists, no task (reminder-style types):** references/shared/tasks.md "Link a task".
- **Requester says "create my confirmation email":** edit (confirmation-waitlist path).
- **Edit mode finds no email of the requested type** (and the type isn't confirmation or waitlist): switch to create for that email with the same tactic, brief and tab. Don't ask again for them.


## Request wording rules

- **"Cancel":** only "cancellation email" or "event cancelled, tell registrants" maps to `cancellation`. A bare "cancel" asks once: `Write the cancellation email?` Options: `Yes`, `No`.
- **Positions:** a number alone ("email 2") means pre-event N. "Last" and "first" are never guessed: ask once with the existing emails as options.
- **Time zone and "today":** every date calculation (reminder dates, Friday shift, "next weekday", launch dates, past or upcoming checks) uses the event time zone from the tactic details. The tactic details have no event time and no time zone. Ask the requester once, in one chat line, for start time, end time and time zone together (`What are the event start time, end time and time zone?`). Never work the time zone out from the country or area. Ask it before any date calculation or calendar link, only when the load needs them (reminders, calendar links, one-off emails, confirmation, waitlist), and reuse the answer for the rest of the session. Skip the question when the tactic details or the email content already carry all three.
- **Event timing:** event already past → build only post-event emails. Event starts within the day → no reminders; pre-event still built with launch date today. Say nothing beyond `Found it`.
- **Nothing is reused across messages:** every new requester message that loads Email Studio re-runs `get_tactic_details` and the repository read first.
- **Language:** never asked. The brief builder sets the language, it is stored in MongoDB and returned by the repository, and confirmation and waitlist come back in it. Change language only when the requester explicitly asks.


## Rules that hold for every email

- **Tasks:** `references/shared/tasks.md` is the only place that finds, consumes or creates tasks. Pre-event, post-event and reminders cross-check for a free task; postponement, cancellation, know before you go and last minute always `add_task` directly. Task names carry no meaning; the repository's `email_type` is the source of truth after linking.
- **Reminders:** 7D, 3D and 1D by default in a whole-set build, for virtual and in-person events. Work out which still fit first, drop the rest silently, then create tasks only for what remains. Others (1H to 3H, other days) only on request.
- **Email launch date:** always `email_launch_date`. If a live tool still uses `due_date`, `email_due_date` or `send_date`, use that name for that call only.
- **Older field names:** when a live tool uses an older name, use the glossary mapping for that call only.
- **Type check:** verify the email type against its content before using it (`references/shared/modes-and-scope.md`).
- **No salutation:** never in any body token of any email, whatever the source. Checked and removed before every load (references/shared/email-studio-load.md, "No salutation").
- **Dates never block** (create rule B). Reminder dates depend on the mode: **create** shifts a weekend date to the preceding Friday and drops a reminder whose date has passed; **edit** never shifts, drops or changes the date (the task's own `email_launch_date` is kept as is).
- **Never claim a result a tool didn't return.** Never invent tools, fields, tasks or content.
- **Never change task status, create peer-review tasks, or edit the brief or task comments.**
- Everything the requester sees comes from `Found it: <tactic name>.` (after the tactic details are found), a question, `Loaded <what was loaded>.`, or a stop message.

