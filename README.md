# Email Automation

Email Automation is one project made of four Workato MCP apps. Together they cover the email campaign workflow, from picking a tactic to building and approving its emails. Tactic Selection and Brief Builder are **v1**, Email Studio is **v2.4**, and the Email Revision App is **v1.7** in Production. The new Workfront versions, in progress under `Workfront/`, are **Email_Studio** (Email Studio and the Email Revision App merged into one app; v3.7 in Production and Sandbox), **Brief Builder v2.1** (Sandbox only) and the **`tactic-email-studio` skill v1.3**.

## Latest changes (2026-12-19)

| What | Version | In short |
| --- | --- | --- |
| **Email_Studio (Workfront), Production and Sandbox** | v3.7 | Before every save, and for every email on the first load, the app asks `Email_Utility` (`template_lock`, with the email's `task_id`) whether the task's audience is secured. `process_flag` true hides Template and layout and sets `audience_secured` to true in the app, replacing the payload and saved values. Reminder-family emails are not checked. |
| **Email_Studio (Workfront), Production and Sandbox** | v3.6 | The preview's body paragraphs and CTA now match the Marketo templates: no gap between paragraphs inside a field, 24px between body/CTA items, 16px text. Enter starts a new paragraph, and Shift+Enter adds a line break. Spaces at the start or end of a line are no longer saved as `&nbsp;`. Layouts are unchanged. |

### 2026-12-16

| What | Version | In short |
| --- | --- | --- |
| **`tactic-email-studio` skill** | v1.3 | No email reaches Email Studio with a salutation ("Hi there,", "Dear Jane,", "Ciao"), whatever its type, language or source. Marketo adds it after the build. |
| **Email_Studio (Workfront), Production and Sandbox** | v3.5 | Workfront tasks get readable names (`Pre Event Email 1`, `Reminder 7D`, `Cancellation Email`) through one background `batch_update_task_title` call when the studio opens. The Email task field shows the same name, linked to the task. Cards and Marketo names are unchanged. |
| **Email_Studio (Workfront), Production and Sandbox** | v3.4 | The salutation field is removed and any salutation left in the body is stripped on load, edit, save, push, build and approve. No false empty line inside or after a field, Enter adds a single line break, text links are always `#00684A`. All templates. |
| **Repository** | | Email Studio (Workfront) is split into `Production/` and `Sandbox/`, and the Wrike apps are under `Wrike/`. |

### 2026-12-15

| What | Version | In short |
| --- | --- | --- |
| **`tactic-email-studio` skill** | v1.2 | Confirmation and waitlist emails skip tactic validation: the tactic blocks them only when its details or its program are missing. Missing email content is filled from the syntax and the event details. Zip build script removed. |

### 2026-12-09

| What | Version | In short |
| --- | --- | --- |
| **Email_Studio (Workfront)** | v3.3 | `Email_Release`: confirmation and waitlist send only `event_program[]`; reminder-family emails use `build_reminder_email` / `approve_reminder_email`; values sent as strings except three boolean flags. `Email_Repository` calls send `event_program: []`. Every save refreshes the emails. HTML entities decoded on load, blank lines kept, no extra gap between fields. Version picker always shown; Send date in the approval dialog. Build still times out in Claude after about 60 seconds (recipe change needed). |
| **Brief Builder (Workfront)** | v2.1 | Not eligible only when `number_of_email` is zero or empty and `task_list` has no email task. `number_of_email`, `task_list` and `brief_tabs` are also read from `email_brief_schema[0]`. Only the primary partner is used. |
| **`tactic-email-studio` skill** | v1.1 | One skill to upload (`create/` and `edit/` are mode files), with a build script for the upload zip. |

### 2026-12-08

| What | Version | In short |
| --- | --- | --- |
| **Brief Builder (Workfront)** | v2.0, new | Loads the brief with `Email_Utility` → `get_email_brief` using the Workfront `tactic_id`, in one call instead of a check plus polling. The tactic is not eligible when `number_of_email` is zero or empty. Enhance with AI moved to `Email_Utility` → `enhance_with_ai`. The screen is unchanged; the Confirm prompt carries more tactic details. |
| **Email_Studio (Workfront)** | v3.2 | Loads from `Email_Repository` (`read_email_program`, `read_event_email`) and the skill's payload instead of `Email_Brief_Schema` "Pull". The subject line and preheader picker comes from the data (`single_option` is gone). Audience-secured or scheduled emails keep their template and layout. Has its first tests. |
| **`tactic-email-studio` skill** | v1.0 | Moved to `Workfront/tactic-email-studio/`. Tool name is `Email_Utility`. Calls `Email_Brief_Builder` with `tactic_id`. Uses `number_of_email` (pre-event emails). `single_option` removed. New schemas for `get_email_brief` and `enhance_with_ai`. |
| **Email Studio and Email Revision App (Sandbox)** | v2.5 and v1.8, Sandbox only | Body paragraphs keep double spaces and blank lines; Email Studio bullets are saved without an inner `<p>`. Production is unchanged. |

Details for each are in the changelogs below.

## Workflow

1. **Tactic Selection**: find the tactic to work on.
2. **Brief Builder**: build the email brief for that tactic.
3. **Email Studio**: write, preview, build and approve the tactic's emails.
4. **Email Revision App** (in progress): revise emails after they are built.

## Apps

| App | Purpose | Status |
| --- | --- | --- |
| **Tactic Selection** | Search and filter the available tactic library by status, then send a selected tactic and its context to chat. | v1 |
| **Brief Builder** | Validate a tactic's email support, load its generated brief, choose or edit suggested copy, optionally enhance fields with AI, and send a structured brief to the email composer. | v1 |
| **Brief Builder** (Workfront) | The same screen, loading the saved brief from `Email_Utility` (`get_email_brief`) by Workfront tactic ID. Opened by the `tactic-email-studio` skill through `Email_Brief_Builder`. | v2.1, Sandbox, in progress |
| **Email Studio** | Load saved email drafts for a tactic, edit and preview email content, and customize templates, layouts, rich text, calls to action, and banners. | v2.4 |
| **Email Revision App** | Load one email for revision, edit and enhance its content, save drafts, push to the brief, build and approve it. | v1.7 |
| **Email_Studio** (merge) | Email Studio and the Email Revision App in one app, loaded by the `tactic-email-studio` skill for create and edit alike. The content preview is unchanged from Email Studio. | v3.5, Production and Sandbox |
| **`tactic-email-studio` skill** | The Claude skill that runs the email flow: builds the brief (Brief Builder), writes or edits the emails and loads them into Email_Studio. | v1.3, in progress |

## Repository Layout

Each app has its own folder with separate `Production` and `Sandbox` folders, and its HTML app entry point in each (the Workfront Brief Builder is a single Sandbox file):

```text
email_automation/
	README.md
	Brief Builder/
		Production/email_brief_builder.html
		Sandbox/email_brief_builder.html
	Wrike/
		Tactic Selection/
			Production/tactic_selection_app.html
			Sandbox/tactic_selection_app.html
		Email Studio/
			Production/email_studio.html
			Sandbox/email_studio.html
		Email Revision App/
			Production/email_revision.html
			Sandbox/email_revision.html
			Schema/
	Workfront/
		Brief Builder/
			email_brief_builder.html
		Email Studio/
			Production/Email_Studio_Production.html
			Sandbox/Email_Studio_Sandbox.html
		tactic-email-studio/
			SKILL.md
			create/
			edit/
			references/
			scripts/
```

`Wrike/` holds the Wrike versions of Tactic Selection, Email Studio and the Email Revision App. `Workfront/` holds the new Workfront versions: the merged Email_Studio app, the Workfront Brief Builder, and `tactic-email-studio/`, the `tactic-email-studio` skill they are built against (it moved here from `Workfront/Email Studio/tactic-email-studio-full/`). The skill is the source of truth for the payload the app receives (`references/tools/schemas/Tactic_Email_Studio.json`, `references/shared/email-studio-load.md`).

Use the `Production` copy for the deployed app and the `Sandbox` copy for development and testing.

## Runtime

These are MCP apps intended to run inside their host environment, not standalone web pages. They connect to Workato MCP tools to retrieve tactic and email data and to perform brief-generation and enhancement steps. The HTML files load app and editor dependencies from CDNs, so the host needs network access to those dependencies and the configured Workato tools.

## App Setup

Each app's MCP UI resource must allow the external domains the app loads from. The browser blocks any domain that isn't allowed. Blocked scripts stop the app from loading. Blocked images show their alt text instead, for example "Event banner". Allowing these domains is part of the server configuration, not the HTML, so check them every time an app is set up or promoted to Production.

| Domain | Used for | Apps |
| --- | --- | --- |
| `cdn.jsdelivr.net` | MCP Apps SDK (`@modelcontextprotocol/ext-apps`), and the driver.js guided tour (script and stylesheet) | All |
| `esm.sh` | Tiptap rich text editor (`@tiptap/core`, `starter-kit`, `extension-underline`, `extension-link`) | Email Studio, Email Revision App |
| `info.mongodb.com` | MongoDB logo and default banner image in the email preview | Email Studio, Email Revision App |
| Host of the uploaded banner image | The `banner_image_url` returned by `Email_Studio_Utilities` (`process: "banner_upload"`); in Email_Studio, `response_data.banner_image` returned by `Email_Utility` (`process_name: "banner_upload"`) | Email Studio, Email Revision App, Email_Studio |
| `experience.adobe.com` | Workfront task links opened from the Email task field | Email_Studio |

If an app loads from a new domain, add it to this table and to the app's allowed domains.

## Versions

| App | Version | Notes |
| --- | --- | --- |
| Tactic Selection | v1 | Initial release. Production and Sandbox are identical. |
| Brief Builder (Workfront) | v2.1 | Sandbox only, in progress, in `Workfront/Brief Builder/`. Loads the brief with `Email_Utility` `get_email_brief` by `tactic_id`; eligibility from `number_of_email` or the email tasks in `task_list`; Enhance with AI through `Email_Utility`. The `App` version in the file is `2.1.0`. See the changelog below. |
| Brief Builder | v1 | Initial release. Sandbox adds help text for the event fields (time zone, start time, end time, location, title) that Production does not have yet. |
| Email Studio | v2.4 (Production), v2.5 (Sandbox) | v2.5, Sandbox only: double spaces, blank lines and bullets are kept in body paragraphs. v2.4: full-screen mode: an Expand button opens the app full screen in Claude, with settings on the left and Template and layout above the preview on the right. The compact chat view is unchanged. Production and Sandbox are identical. See the changelog below. |
| Email_Studio (merge) | v3.7 | Production and Sandbox; the only difference is the "Email approved" notice, which only Production has. v3.7: `template_lock` check per task on load and before every save decides `audience_secured` and hides Template and layout. v3.6: body and CTA spacing in the preview matches the Marketo templates; Enter is a new paragraph, Shift+Enter a line break; no `&nbsp;` from spaces at the start or end of a line. v3.5: readable Workfront task names, set by one background call on load. v3.4: no salutation field, salutations stripped from the body, field spacing, Enter as a line break, link color. Started from Email Studio v2.4. Loads from `Email_Repository` and the skill's payload (v3.2); `Email_Release` payload fixes, reminder process names and refresh after every save (v3.3). The `App` version in both files is `3.7.0`. Adds Enhance with AI, mandatory CTA URL UTMs and a read-only task link; removes Push All to Brief and task picking. Saves to `Email_Repository` (`stage`), releases through `Email_Release`, and activates confirmation and waitlist autoresponders instead of scheduling them. See the changelog below. |
| `tactic-email-studio` skill | v1.3 | In `Workfront/tactic-email-studio/`. v1.3: no salutation is ever sent to Email Studio. v1.2: confirmation and waitlist emails skip tactic validation. v1.1: one skill again (`create/` and `edit/` are mode files, not skills). First versioned release; the version is also at the top of `SKILL.md`. See the changelog below. |
| Email Revision App | v1.7 (Production), v1.8 (Sandbox) | v1.8, Sandbox only: double spaces and blank lines are kept in body paragraphs. v1.7: full-screen mode, the same as Email Studio v2.4. Loads one email for revision, with Enhance with AI on body paragraphs. Long or HTML tool errors are replaced by a short message. Saves through `Email_Brief_Schema` "Save_Revision". Single-email push only, and the CTA URL keeps its UTM parameters. Audience-secured or scheduled emails keep their received send date and banner, build against their own Marketo program, and pre-event/post-event ones also keep their template and layout. Production and Sandbox are identical. See the changelog below. |

When Sandbox changes are promoted to Production, bump the version here and add an entry to the app's changelog. The Workfront apps and the skill also bump their version once per push, with one changelog entry per push (commits between two pushes share it), and keep the version written in the file in step (`new App({ version })` in the apps, the line under the title in `SKILL.md`). Production keeps a single file; earlier versions live in the git history. Put the release date under each changelog entry.

## Email_Studio (merge) Changelog

Production is `Workfront/Email Studio/Production/Email_Studio_Production.html` and Sandbox is `Workfront/Email Studio/Sandbox/Email_Studio_Sandbox.html`. The app started as a copy of Email Studio v2.4 and merged with the Email Revision App. The `tactic-email-studio` skill in `Workfront/tactic-email-studio/` is the source of truth; the content preview must keep matching the Marketo email template. Each push adds the next version here; commits between two pushes belong to the same version.

### v3.7

Committed 2026-12-19. `App` version in Production and Sandbox: `3.7.0`. Production and Sandbox get the same changes; Production keeps its "Email approved" notice.

**Template lock check (`Email_Utility`, `template_lock`)**
- Request: `{ process_name: "template_lock", task_id }`, one call per task: the task of the email being loaded or saved.
- `process_flag` true means locked. The email is treated as audience secured: the Template and layout section is hidden, and `audience_secured` is true in the app (and in the `Email_Release` payloads), replacing the value from the skill's payload or the saved copy. Anything else, including a failed call, means not locked (`audience_secured` false). A failed call never blocks a save; it is logged in the console.
- When: on the first load, for every email shown (in parallel, before the studio opens, so the right saved version is picked), and again right before each save of an email (Save draft, and the saves after Push to brief, Build and Approve).
- Only emails that show Template and layout are checked. Reminders, confirmation, waitlist, cancellation, postponement, last minute and KBYG emails are skipped.
- When an email becomes locked, it is saved as it is: its current template and layout are kept. `save_email_program` still doesn't send `audience_secured`. `email_scheduled` still hides the section as before.

### v3.6

Committed 2026-12-19. `App` version in Production and Sandbox: `3.6.0`. Production and Sandbox get the same changes; Production keeps its "Email approved" notice.

**Body and CTA spacing matches the Marketo templates (all five templates)**
- The spacing was taken from the Marketo HTML of Promotional-Image Header, Promotional-Text Header, Promotional-Text-Header + CTA + Banner, Post-Event-Follow-Up and Operational-Update. Every template sets `p {margin:0}`, shows body text at 16px with a 20px line height, and puts 24px between consecutive body/CTA items.
- Inside a body field, paragraphs follow each other with no gap, the same as in the draft. Lists use the browser default (1em above and below, 40px indent), as the templates have no list rule.
- Between fields: 24px from paragraph 1 to paragraph 2, from paragraph 2 to the CTA, and from the CTA to paragraph 3. Below paragraph 3: 16px, or 8px in Post-Event-Follow-Up.
- The CTA sits in 16px of space above and below, with 16px text. In Promotional-Text-Header + CTA + Banner, the CTA's 16px is the only gap below the date, as in the template.
- Reminders (Operational-Update) show body text at 16px instead of 13px, with 24px between paragraphs.
- Only the preview changed. Layouts (card/simple, grey/white), side padding, borders and backgrounds are untouched. Nothing about the tokens, saves or builds changed: body tokens carry no spacing of their own.

**Enter and Shift+Enter**
- Enter starts a new paragraph (`<p>`), and Shift+Enter adds a line break (`<br>`), the HTML default. Both show as the next line with no gap, because the templates have no paragraph margin. Enter twice leaves one blank line, saved as `<p><br></p>`.
- In a list, Enter still adds the next item. Cmd/Ctrl+Enter still closes the inline editor.
- Emails saved with the v3.4 behaviour (lines made with `<br>`) show and edit as before.

**No `&nbsp;` from spaces at the start or end of a line**
- A space typed before Enter or Shift+Enter (or at the start of a line) was saved as `&nbsp;`, for example `learning.&nbsp;</p>`. Saving now drops spaces at the start and end of each paragraph, list item and line; they never showed in the email.
- Double spaces inside a line are still kept (as `&nbsp;` plus a space), and so is a single non-breaking space between words, such as French spacing before `!` or `?`.
- Blank lines stay as `<p><br></p>`: with `p {margin:0}` in the templates, that is what makes the visible gap between paragraphs.
- Content already saved with a trailing `&nbsp;` is cleaned the next time that field is edited and saved.

### v3.5

Committed 2026-12-16. `App` version in both files: `3.5.0`. Everything below is in Production and Sandbox.

**Workfront task title**
- Once the studio has loaded and opened, it makes one `Email_Utility` call with `process_name: "batch_update_task_title"` and `update`, a JSON string with every task to rename: `[{"ID":"<task_id>","name":"Pre Event Email 1"}, ...]`. `add_task` gives new tasks no proper name.
- It runs in the background, once per load, and locks nothing. The response is only logged to the console; a failure shows nothing on screen, and the next load tries again.
- Only tasks whose received name differs from the readable name are sent. When all of them match, no call is made.
- Skipped for confirmation and waitlist, and for an email with no task.

**Readable task names**
- The task title and the Email task field use the same name, whatever `task_name` was received. The field still links to the Workfront task. Promotional emails carry their sequence: `Pre Event Email 2`, `Post Event Registrant Email 1`, `Post Event Attendee Email 1`, `Post Event No Show Email 1`. The others have no number: `Reminder 7D`, `Cancellation Email`, `Postponement Email`, `Know Before You Go Email`, `Last Minute Email`.
- The email cards, and the `email_name` that is saved and sent to Marketo, are unchanged (`pre-event-2`).

**Good to know**
- Opening a tactic in the studio renames its tasks in Workfront, even if nobody saves or builds. A title typed by hand is replaced.
- Two one-off emails of the same type in one tactic get the same task name, because they carry no number.
- The `Email_Utility` recipe must support `batch_update_task_title` and return `process_flag` and `msg`. Until it does, the call fails silently and the rest of the app works as before.

**Testing**
- Checked in both files in headless Chrome with simulated tool responses: 87 checks on the rename, including saving and building while the call fails, throws, hangs or returns nothing, and the 297 checks from v3.4. Not yet tested with the real `batch_update_task_title` process.

### v3.4

Committed 2026-12-16. `App` version in both files: `3.4.0`. Everything below is in Production and Sandbox, except the approval notice.

**No salutation (Sandbox and Production, all templates)**

Marketo adds the salutation after the build, so one in the content would appear twice.
- The salutation field is gone from the preview in all five templates, with its styles. `recipient_greeting` is no longer read or kept on the email.
- A salutation in any of the three body paragraphs is removed on load, on edit (typed, pasted or AI-written), and on save, push, build and approve. Confirmation and waitlist content carried over from the saved data (`CA_` / `CW_` body fields) is cleaned too.
- Saves and releases no longer put the greeting in front of body paragraph 1.
- It is found on any line, for example under a "You're confirmed!" heading, with or without a name or a name token (`Hi {{lead.First Name}},`), in English and the other common email languages, including Japanese, Chinese and Korean.
- A line that is only a salutation goes with its line break. In "Hi Jane, thanks for registering." only the greeting goes, leaving "Thanks for registering."
- Headings, sign-offs ("Liebe Grüße,"), lists and tables are kept.
- Enhance with AI is told not to add a greeting.
- The gap between the date and the body is 16px in every Promotional-Text Header layout, now that no salutation sits between them.
- Known limits: a greeting with no punctuation that runs into a sentence ("Hi Jane thanks for joining"), or one in a language not on the list, can be missed. Subject lines and preheaders are not checked.

**Spacing (Sandbox and Production, all templates)**
- The gaps between fields are now margins instead of padding, so a field's outline and hover color fit its text. Before, the gap looked like an empty line inside the field that could not be deleted.
- The fixed 16px below body paragraph 2 is gone. With a CTA button after it, the gap is 8px plus the button's own 8px, so it looks the same.
- A list that ends a field adds no extra space below its last item, in the preview and in the open editor.
- An empty optional field keeps only a small clickable area, with no gap around it.
- Blank lines at the start or end of a field are trimmed, also when they were made with Enter.

**Enter and lists (Sandbox and Production)**
- Enter adds a line break (`<br>`), the same as Command+Enter or Shift+Enter, so a new line has no extra gap. Press it twice for a blank line. Before, Enter started a new paragraph with its own spacing.
- Inside a list, Enter still adds the next item, or leaves the list from an empty item.
- The bullet and numbered list buttons turn only the selected lines into items, not the whole paragraph.

**Links (Sandbox and Production, all templates)**
- Every text link carries the inline color `#00684A`, because email clients ignore the app's stylesheet and show their default blue. It is applied on load, edit, save and release.

**Approval notice (Sandbox only)**
- The "Email approved" notice, shown after approving pre-event and post-event emails, is removed. Approving closes the approval dialog and saves the approved state. Production keeps the notice.

**Files**
- `Email_Studio_Sandbox.html` was split into `Production/Email_Studio_Production.html` and `Sandbox/Email_Studio_Sandbox.html`. The `tests/` folder from v3.2 was removed.

**Testing**
- The salutation change was checked in both files in headless Chrome: 297 checks passed on each, over 11 email types, the five templates in four layouts each, about 35 greetings, and the save, push, build and approve payloads. It has not yet been tested in the live app or in a real email.

### v3.3

Committed 2026-12-09. Sandbox only. `App` version in the file: `3.3.0`.

**`Email_Release` calls**
- Confirmation and waitlist emails send only `event_program[]`, never `email_programs[]`; every other email sends only `email_programs[]`.
- Each `event_program` item carries `tactic_link`. Its `event_program_id` comes from the tactic details, then the newest saved event email, then the email's own row.
- Reminder-family emails (reminders, cancellation, postponement, last minute, know before you go) build with `build_reminder_email` and approve with `approve_reminder_email`.
- Every value is sent as a string (numbers as text, `null` as `""`), except `audience_secured`, `email_scheduled` and `is_recipient_time_zone`, which are booleans.
- A failed call logs the full request and result JSON to the console.

**`Email_Repository` calls and refresh**
- Every save and `read_email_program` call sends `event_program: []`, which the input schema requires.
- Every successful save, including the `briefed`, `build` and `approved` stage saves, pulls the latest emails ("Saved. All emails refreshed."). An email with unsaved edits, a save in progress or a banner upload keeps what is on screen. A refresh asked for during another one runs once more when it ends.

**Content on load**
- HTML character references (`&#12372;`, `&#x3053;`, `&amp;`, `&nbsp;`, up to three layers of encoding) are decoded into characters in plain-text fields, body paragraph text and AI rewrites. Body paragraphs are decoded as text nodes only, so an encoded `&lt;` never becomes a tag.
- A `<br>` between blocks becomes `<p><br></p>`, the editor's blank line, so preview and editor match.
- Blank lines at the start and end of a field are removed: the gap between fields comes from the template.

**Screen**
- "Saved draft" is now **Version** and is always shown. With one version it reads "Current version (no other versions yet)" and is disabled.
- Confirmation and waitlist emails hide Send date (Reply-to and From name share the row) and are never blocked by it.
- The approval dialog has a Send date field, the same value as Send date in Email settings. Approve is blocked until it is valid, and focus moves to it.
- Reminder-family emails no longer read the brief tabs: `brief_tab` is sent empty on Build and Approve, and the tabs are fetched only when a pre-event or post-event email is loaded. The "brief is ready" message ignores reminder-family emails.

**Tool call timeout**
- Every `callServerTool` call waits up to 5 minutes (`timeout`, `resetTimeoutOnProgress`); a call can pass its own options.
- Known issue: this does not cover Claude's own limit of about 60 seconds on the tool call. A build that takes longer (about 1 min 8 sec today) shows error -32001 in the app, though the recipe usually finishes, and the `build` stage is not saved. The fix is in the `Email_Release` recipe: reply at once, build asynchronously, and save `stage: build` itself.

### v3.2

Committed 2026-12-08. Sandbox only. `App` version in the file: `3.2.0`.

**Loading from `Email_Repository` instead of `Email_Brief_Schema` "Pull"**
- On launch the app reads the skill's `Tactic_Email_Studio` input: `email_programs[]` (email program emails) and `event_program[]` (confirmation, waitlist), each with its tactic link or ID and `email_type`. It no longer calls `Email_Brief_Schema`.
- Saved emails are read with `read_email_program` (every saved version, plus `email_brief_schema` with `tactic_details`, `brief_tabs` and `task_list`) and, only when the load includes them, `read_event_email` per event type. "Event email not found" means nothing is saved yet and is not an error.
- When the skill sent emails, only those are shown; a sent email with nothing saved yet is shown from the payload. Without a payload, every saved email program is shown.
- The task's lock flags and schedule come fresh from `task_list` (matched by `task_id`) and win over the saved copy.
- "Get saved changes" (↻) uses the same reads.
- Tactic link, title, author, Marketo program and brief ID come from `email_brief_schema[0].tactic_details[0]`; the brief tabs fetch starts as soon as the brief ID is known.

**Which saved version loads**
- An audience-secured or scheduled email loads its newest **approved** version (it can only be in that state after approval). Any other email loads its newest version.

**Subject line and preheader options come from the data**
- `single_option` is no longer read. Each field shows its filled options: none or one is a plain input, two or three add the 1/2/3 buttons.
- The saved `selected_subject_line_index` / `selected_preheader_text_index` picks the active option (1 when missing or out of range; older rows' `selected_preheader_index` is read too).
- Typing or an AI rewrite changes only the active option; switching never overwrites another one. Saves send every filled option in `_1`–`_3` plus the active text and its index.

**Locked designs**
- Audience-secured or scheduled emails keep their template and layout: the Template and layout box is hidden, as for reminders, and the guidance skips that step.

**Tests**
- New `Workfront/Email Studio/tests/subject_preheader_options.test.mjs` (7 tests, run with `node --test "Workfront/Email Studio/tests/"`).

### v3.1

Committed 2026-12-07. Sandbox only.

**Body paragraph spacing (from the Email Revision App fix)**
- Body paragraphs 1–3 keep double spaces and blank lines (saved as non-breaking spaces and `<p><br></p>`); the editor opens with `preserveWhitespace`, so a paragraph no longer expands when clicked.
- Clicking from one paragraph to another keeps the first one's text (like Done). Bullets are saved without an inner `<p>`. AI "Use this" keeps the spacing.

**Brief tabs from `Email_Utility` → `get_brief_tabs_name`**
- Sends `brief_id` (the brief Doc ID or URL); reads `brief_tabs[].brief_tab_name`. Fetched in the background on load and kept for the session; a failed fetch is tried again when needed.
- Push and Build show the recipe's `msg` when the fetch fails. Approve and reminder Build never ask and fall back to an empty tab. `email_brief_tabs` from the load payload is no longer read.

**Email types**
- `email_type` is matched in lookup form (lowercase, `-` as `_`), so the skill's `reminder-1D`–`reminder-7D` and `reminder-1H`–`reminder-3H` get the reminder design and labels. The original value is always sent back.
- `cancellation`, `postponement` and `last_min` join the confirmation family (reminder design, Save draft → Build → Approve, send date today or later).
- Confirmation and waitlist are always `confirmation` and `waitlist` (`registration_confirmation`, `registration_waitlist` and any casing are converted on load).

**Saving to `Email_Repository`, with `stage`**
- Event emails (confirmation, waitlist) use `save_event_email`: `tactic_id` plus one `event_program` item with the event details, `stage`, `email_type` and both emails' `CA_*` (confirmation) and `CW_*` (waitlist) content. Event details and the other email's content come from the newest saved event email (`read_event_email`, sent with `event_program: [{email_type}]`, read once per type), so a save never blanks them. "Event email not found for this tactic" no longer blocks the first save.
- Every other email uses `save_email_program`: `tactic_id` plus one `email_programs` item with the skill schema's fields (selected and 1–3 subject lines and preheaders, banner, template, layout, task, UTMs, `email_launch_date`, `stage`; `send_datetime` as `YYYY-MM-DD HH:MM` once approved).
- `tactic_id` is the same at the top level and in the item. It is the Workfront project ID, the segment after `project` in the tactic link; links keeping their path after `#` are now read correctly.
- The greeting goes back as the first paragraph of body paragraph 1 (there is no greeting field).
- Saved data is read with `stage`, falling back to `state` for older documents.

**`Email_Release` replaces `Email_Release_Pipeline`**
- Push to brief: `push_to_brief`. Build: `build_event_program` (confirmation, waitlist), `build_reminder_email` (reminders, cancellation, postponement, last_min, KBYG) or `build_email_program`. Approve: `approve_event_program` (confirmation, waitlist) or `approve_email_program`.
- `email_programs[0]` carries the save fields plus `brief_id`, `brief_tab`, `email_template`, `email_layout`, `event_program_id`, `email_scheduled`, `audience_secured` and, on approve, `is_recipient_time_zone`, `schedule_time`, `schedule_time_zone`. `build_event_program` also gets `event_program[0]` with `CA_*` / `CW_*`.
- Only `process_flag: true` is a success; anything else shows the recipe's `msg`.

**Activate for autoresponders**
- For confirmation and waitlist, the last step is Activate / Activated. A short "Activate this autoresponder?" confirmation (Cancel / Activate) replaces the time and time zone picker. The saved stage stays `approved`.

**Saved versions per email**
- Saved versions are grouped by email type plus sequence (`emailKey`), not sequence alone, so `pre_event` 1, `reminder-7D` 1 and `post_event_attendee` 1 are three emails. The newest by `draft_datetime` loads; the rest stay in the saved-version picker.

**Skill schemas** (then in `tactic-email-studio-full/references/tools/schemas/`, now `Workfront/tactic-email-studio/`)
- `email_repository.save_email_program.json` and `read_email_program.json`: `state` → `stage`; `read_email_program` notes list its return cases.
- `email_repository.read_event_email.json`: input adds `event_program` (`email_type`: `confirmation` or `waitlist`); notes list its return cases.

**Not done yet**
- Loading from `read_email_program` / `read_event_email` instead of `Email_Brief_Schema` "Pull" (also for "Get saved changes"). Done in v3.2.
- Reading the skill's `Tactic_Email_Studio` payload (`scope`, `mode`, lock flags) and the Email Revision App's edit-only flow. Payload and lock flags done in v3.2.

### v3.0

Committed 2026-12-05. Sandbox only.

**Enhance with AI (from Email Revision App Production)**
- Subject line and Preheader get a ✦ button inside the field. The 1/2/3 Suggestions picker stays; after an AI rewrite no number is selected and the ✓ for your own text shows. The character count and ✓ moved left to make room for the button.
- Body paragraphs 1–3 get ✦ in the inline toolbar: an optional instruction box, the suggestion shown under the paragraph with an "AI generated" label and Discard / Use this. It warns when a link or formatting is lost. Escape closes the panel first.
- Prompts are the same as the Email Revision App (field context, same language, keep the HTML).

**Email_Utility replaces Email_Studio_Utilities**
- Every call sends `process_name`; success is `process_flag` `true` or `"true"` and the result is read from `response_data[0]`. Failures show the recipe's `msg` as is.
- `enhance_with_ai`: sends only `process_name` and `msg`. Reads the text from `msg`, or `response_data[0].enahnced_text` (the schema's spelling) when `msg` is empty. `process_flag: false` (`msg: "Error"`) shows "Could not enhance … Please try again."
- `banner_upload`: sends `image_banner`; reads the Marketo file URL from `response_data.banner_image` and still checks the image loads. The recipe reads the Drive file ID from the 6th URL segment, so `open?id=` / `uc?id=` links are rewritten to `https://drive.google.com/file/d/<id>/view` first.

**Email task is read-only**
- Every email now arrives with its task ID. The task dropdown, the + create-task button (`add_task`) and the automatic task matching are removed.
- The field shows the task name (or the ID when no name came) as a link to `https://experience.adobe.com/#/@dr3384849mongodbmkto/so:mongodb-Production/workfront/task/<task_id>/overview`, opened through the host when it supports `openLink`, otherwise in a new tab.
- Confirmation and waitlist emails never have a task: the field is hidden and never blocks anything.
- Any other email without a task ID shows "This email has no task. Please contact MOPs via #ask-mops channel." and Save, Push and Build stay blocked.

**Push All to Brief removed**
- Push to brief is a plain step button; the ▾ toggle, its menu, the single/all mode and `"brief all"` are gone. A push sends only the current email with `process_name: "brief"`.

**CTA URL keeps its UTM parameters (from Email Revision App)**
- Editing a UTM value in the CTA URL keeps the new value as the email's UTM. A removed or emptied `utm_source`, `utm_medium`, `utm_campaign` or `utm_content` is put back on blur with its latest known value, with a 5-second "UTM parameters restored: …" note.
- New: Save and Build apply the same rule just before sending, and use the default `https://mongodb.com?utm_…` when the CTA URL is empty or invalid, so `cta_url` is never sent empty or without UTMs.

**Not done yet**
- Reading the skill's `Tactic_Email_Studio` payload (`tactic_link`, `scope`, `emails[]` with `mode`, `email_program_id`, lock flags, `email_launch_date`) and moving reads/saves to `email_repository`. Load still uses `Email_Brief_Schema` "Pull".
- Porting the Email Revision App's edit-only flow and the uncommitted bullet/whitespace fixes (whitespace fixes done in v3.1).

## Brief Builder (Workfront) Changelog

The Workfront Brief Builder is `Workfront/Brief Builder/email_brief_builder.html`, Sandbox only. It started from Brief Builder v1 and keeps its screen exactly as it was; only where the data comes from changed. Each push adds the next version here.

### v2.1

Committed 2026-12-09. Sandbox only. `App` version in the file: `2.1.0`.

- **Eligibility.** "Not eligible" only when `number_of_email` is zero or empty **and** `task_list` has no email task (groups with `email_tasks`, or tasks with a `task_id`).
- **`number_of_email`** is read from `email_brief_schema[0].tactic_details[0]` first, then the top-level `tactic_details[0]`, then the top level; `number_of_emails` is accepted too.
- **Tactic details** merge both copies: a non-empty top-level value wins, the schema copy fills the gaps. `task_list` and `brief_tabs` fall back to `email_brief_schema[0]`.
- **Partner.** Only `tactic_co_marketing_partner` is used; the secondary partner fields are ignored and not passed to the composer.

### v2.0

Committed 2026-12-08. Sandbox only. `App` version in the file: `2.0.0`.

**How it opens**
- The `tactic-email-studio` skill calls `Email_Brief_Builder` with `{ "tactic_id": "<32-character Workfront project ID>" }`, after `Email_Utility` → `build_email_brief` has created and saved the brief.
- The app reads `tactic_id` from its launch arguments (`?tactic_id=` in the page URL as a fallback). If the skill passed a permalink instead, it waits for the ID that `Email_Brief_Builder` returns.

**Loading the brief: `Email_Utility` → `get_email_brief`**
- One call, `{ process_name: "get_email_brief", tactic_id }`. It replaces the `Email_Brief_Builder` validation call and the `Email_Studio_Utilities` `build_email_brief` polling (up to 10 tries); the brief already exists, so there is nothing to poll.
- Options per field come from `email_brief_schema[].languages[].outputs`; tactic facts from `tactic_details[0]`.
- `process_flag: false`: "Email brief not found".
- `number_of_email` (in `tactic_details`) zero or empty: "This tactic isn't eligible for an email brief", because there are no email tasks associated with it. `number_of_email` is the number of pre-event (promotional) emails; the two post-event (operational) emails are always generated on top.
- A brief with no generated options still opens the form with the tactic details filled in.

**Enhance with AI: `Email_Utility` → `enhance_with_ai`**
- Sends `{ process_name: "enhance_with_ai", msg }`. Success is `process_flag` true; the text is read from `msg`, or `response_data[0].enahnced_text` (the recipe's spelling) when `msg` is empty.

**The Confirm prompt carries more**
- New tactic details with descriptions: `tactic_id`, `tactic_author`, `brief_id`, `brief_link`, `event_program_id`, `event_name`, `event_location`, `event_description`, `number_of_email`.
- `task_list`, `brief_tabs` and `response_data` from the brief.
- `primary_cta_text_options`: the generated primary CTA options for the shown language (the form has no CTA text field, so the requester does not pick one).

## tactic-email-studio skill Changelog

The skill is in `Workfront/tactic-email-studio/` (moved from `Workfront/Email Studio/tactic-email-studio-full/`). It is the source of truth for the payloads the Workfront apps receive. Each push adds the next version here.

The skill is released by pushing this repository to `main`. It is one skill: the only `SKILL.md` is at the top; `create/create-mode.md` and `edit/edit-mode.md` are files it reads.

### v1.3

Committed 2026-12-16.

**No salutation in email content**
- No email of any type, language or source reaches Email Studio with a salutation ("Hi there,", "Dear Jane,", "Ciao"). Marketo adds it after the build.
- New strict rule "No salutation" in `references/shared/email-studio-load.md`. It covers create and edit, and composed copy, brief content, pasted text, saved repository content and automation platform content. It wins over "load as is" and "keep the wording".
- Right before every load, the skill reads every line of the three body paragraphs and removes any salutation. `Tactic_Email_Studio` is not called while one is left.
- A line that is only a salutation is removed whole. One that opens a sentence is cut and the rest starts with a capital letter. Headings, "Welcome to {Event title}" and sign-offs are kept.
- `email_recipient_greeting` and `recipient_greeting` are never passed and never asked for.
- It is done silently. If the requester asks for a salutation, the skill answers: `The greeting is added automatically after the build.`

**Templates and steps**
- "Hi there," removed from the reminder, confirmation and waitlist templates, and from the create and edit steps that asked for a greeting. `body_para_1` now holds the heading (and the intro, for reminders).
- Confirmation and waitlist: if removing the salutation empties `body_para_1`, it is filled with the heading from the syntax.
- The rule is referenced from `SKILL.md`, the create and edit files, the output contract, the editor parameters, the token schema, the glossary and `modes-and-scope.md`.

**Not tested yet**
- The updated skill has not been run live.

### v1.2

Committed 2026-12-15.

**Confirmation and waitlist: no tactic validation**
- These emails no longer call `test_validity`. The tactic blocks them only when its details are missing (CW-01, `The tactic details couldn't be found.`) or its program is missing (CW-03). The `process_flag` of `get_tactic_details` is ignored when the details are returned.
- When they are requested with other emails and validation fails, only the other emails stop (ST-14).
- Missing email content is no longer a stop: the tokens are filled from the syntax and the event details. CW-02 is now only for a failed content call.
- CW-08 is retired. Missing required event details (CW-05), unreadable drafted content (CW-04), calendar link (CW-06) and editor (CW-07) failures still stop.

**Release**
- Removed the zip build script added in v1.1; the skill is released through git.

### v1.1

Committed 2026-12-09.

**One skill again**
- The upload failed with "Zip must contain exactly one SKILL.md file. Currently there are 3": `create/` and `edit/` were separate skills (`tactic-email-create`, `tactic-email-edit`) with their own `SKILL.md`.
- They are now files of this skill: `create/SKILL.md` → `create/create-mode.md`, `edit/SKILL.md` → `edit/edit-mode.md`, without the skill front matter.
- Step 7 "Hand off" in `SKILL.md` reads the mode file instead of invoking another skill. `[studio]`, `[create]` and `[edit]` are now this skill's base directory, `create/` and `edit/`; every reference to the two old `SKILL.md` files points to the mode files.
- New `Workfront/build_tactic_email_studio_skill.sh` builds a clean upload zip.

### v1.0

Committed 2026-12-08. First versioned release; the version is also under the title in `SKILL.md`.

**Folder**
- Moved to `Workfront/tactic-email-studio/`.

**Tool name `Email_Utility`**
- Every reference to `email_utility` now says `Email_Utility`. The schema file names (`email_utility.<process>.json`) are unchanged.

**Brief Builder flow** (`create/SKILL.md`, `references/shared/glossary.md`)
- `build_email_brief` is called with the raw `tactic_id` (the 32-character Workfront project ID), never the link. Its reply carries only `msg` (for example "Please load Brief Builder now"), no brief data.
- Then `Email_Brief_Builder` is called with exactly `{ "tactic_id": "<tactic_id>" }`: the same ID, no other keys. The app reads the brief itself with `get_email_brief`.
- `number_of_emails` in the 12 brief fields is now `number_of_email`: the number of pre-event (promotional) emails, taken as given and never counted from tasks. The two post-event emails are always generated on top. It supplies the input schema's `number_of_emails`.
- Hard stop when `number_of_email` is zero or empty: "This tactic isn't eligible for an email brief: there are no emails associated with it."

**`single_option` removed** (`create/`, `edit/`, `references/shared/email-studio-load.md`, `glossary.md`, `Tactic_Email_Studio.json`)
- Email Studio decides between one field and the 1/2/3 picker from how many subject lines and preheaders are filled. One value: fill `_1` only. Composed pre-event and post-event emails: three distinct values. Always fill the selected text and its index.

**Schemas** (`references/tools/schemas/`)
- `Email_Brief_Builder.json`: input `tactic_id` (raw ID or permalink); output `process_flag`, `tactic_id`, `msg` ("Valid tactic", "No email task", "Invalid tactic Id").
- New `email_utility.get_email_brief.json` and `email_utility.enhance_with_ai.json`, both called by the Brief Builder app only; listed in the schemas README, the glossary and `references/tools/email-editor-utility.md`.

## Email Revision App Changelog

Production is `Email Revision App/Production/email_revision.html` and Sandbox is `Email Revision App/Sandbox/email_revision.html` (started as a copy of Email Studio v2.3). Each push adds the next version here. Commits made between two pushes all belong to the same version and are listed under it.

### v1.8

Committed 2026-12-08. Sandbox only; Production stays v1.7.

**Body paragraph spacing**
- Body paragraphs keep double spaces and blank lines: they are saved as non-breaking spaces and `<p><br></p>`, and the editor opens with `preserveWhitespace`, so a paragraph no longer expands or collapses when clicked.
- Clicking from one paragraph to another keeps the first one's text (like Done) instead of discarding it. AI "Use this" keeps the spacing.

### v1.7

Released 2026-11-19. Production and Sandbox are identical.

**Full-screen mode**
- The app now tells Claude it supports full screen (`availableDisplayModes: ["inline", "fullscreen"]` on the `App` from `@modelcontextprotocol/ext-apps` 1.3.1). Claude owns the frame size; the app only asks to switch with `app.requestDisplayMode`.
- New Expand / Collapse button in the top bar, left of the "?" tour button. It shows only when Claude lists `fullscreen` in `availableDisplayModes`, so it never appears where it would do nothing.
- The button follows Claude's state (`onhostcontextchanged`), so leaving full screen with Claude's own control or Escape switches it back to Expand. Claude's `safeAreaInsets` are applied as padding.
- The compact view in the chat is unchanged. Every full-screen rule depends on an `is-fullscreen` class on `<html>`, set only while Claude reports `displayMode: "fullscreen"`.
- In full screen the app fills the screen height and up to 1600px of width. On screens 1100px and wider the content becomes two columns: Email settings on the left, Template and layout with the content preview right under it on the right (wide enough to show the email at its full 560px). The progress bar spans both columns. When Template and layout is hidden (reminder emails, or locked designs), the preview moves to the top of the right column.

### v1.6

Released 2026-11-16. First Production release. Promoted from Sandbox to Production. Production is identical to Sandbox (v1.5), with no code changes.

- New `Email Revision App/Production/email_revision.html`, a copy of the Sandbox file.
- Before deploying, allow the domains listed under App Setup for the Production MCP UI resource.

### v1.5

Committed 2026-11-16.

**No raw tool errors in the app view**
- A tool's `msg` is now shown only when it is short plain text. Anything that looks like HTML (`<!DOCTYPE`, `<html>`, `<body>`, `<script>`, `<div>` and similar) or is longer than 300 characters is replaced by a short message, and the full text goes to the browser console. Before, a recipe that passed through an upstream error (such as Google's whole "Page Not Found" page for a bad `brief_document_id`) filled the app view with HTML.
- Loading screen: "Unable to load this email. Please reach out to MOPs via #ask-mops Slack channel."
- Push, Build, Approve, banner upload and Refresh keep their usual short fallbacks ("Build failed. Please try again.", and so on).
- Short messages such as "Email Content missing" still show as they are.

### v1.4

Committed 2026-11-16.

**Locked emails use their own Marketo program**
- When any locking flag is true (`restrictions_audience_secured`, `audience_secured`, `email_schedule`, `restrictions_send_within_24_hours`), every `Email_Release_Pipeline` call sends the email's own `email_marketo_program_id` as `marketo_program_id`, whatever the email type. Otherwise it sends the tactic's program ID, as before.
- The email's program ID is read from `email_marketo_program_id` on its saved draft in the `get_email_draft` response (`saved_email_content`). A draft without one keeps the ID already loaded.
- Edit-only Build stays disabled with the "program, tactic or task link is missing" message when that ID is empty.

**Saves keep the email's program ID**
- `Save_Revision` now sends `email_marketo_program_id` inside `revision_email[0]`, on Save draft and on the background saves after Push, Build and Approve. Before, every save dropped it, so a reload lost the ID.

**Saved drafts are limited to the current program**
- On load, Refresh, the saved-draft picker and the change comment baseline, only drafts with the same `email_marketo_program_id` as the newest draft are used. If the newest draft has no program ID, every draft is kept.

**Banner image locked for secured or scheduled emails**
- When any locking flag is true, the Banner image field is hidden for every email type, even when the template shows a banner, and uploads are refused in code. The banner the email was received with is kept and sent unchanged.
- A missing or failed banner no longer blocks Push, Build or Approve for these emails, and the "Upload a banner image" guidance doesn't appear. This replaces the v1.3 note that the banner stays editable for edit-only emails.

### v1.3

Committed 2026-11-15.

**Restricted emails keep their template and layout**
- Applies to pre-event and post-event emails when any of these flags from `Email_Editor_Utility` is true: `restrictions_audience_secured`, `audience_secured` (always sent together with the first), `restrictions_send_within_24_hours`. The audience is already secured or the email sends within 24 hours, so only the copy (subject, preheader, body, CTA text) can still change.
- The whole "Template and layout" box is hidden. The content preview shows only the template and layout the email was received with.
- The "Saved draft" picker is hidden too, so earlier drafts can't be seen or loaded. Picking a saved draft is also blocked in code.
- If the received template or layout is missing or unknown, the preview falls back to `Promotional-Text-Header + CTA + Banner` (pre-event, shows every token field) or `Post-Event-Follow-Up` (post-event), with `Grey-Card-Layout`.
- The "Select your template and layout" next-step guidance is skipped, and the help tour leaves out the Template and Layout steps because their sections are hidden.
- Unrestricted pre-event/post-event emails, reminders and confirmation-family emails (confirmation, waitlist, cancellation, postponement, KBYG) work as before, tour included.
- The flags are still sent back unchanged on every save.

**Restricted emails keep their send date**
- When any of the same three flags is true, the send date the email was received with (`due_date`) is fixed. The app keeps it and sends it unchanged on every save (Save_Revision) and every Email_Release_Pipeline call.
- The Send date field is hidden, and Reply-to and From name share the row as two columns, as for confirmation and waitlist emails.
- Applies to every email type that has the flags, not only pre-event and post-event. Confirmation and waitlist emails are unchanged: their field was already hidden and they still send today's date.
- The held date is not checked against the send date rules (minimum days ahead, no weekends), so it never shows a "Set a send date" warning or blocks Save, Push, Build or Approve. It may be within 24 hours, and there is no field to fix it.
- If a restricted email arrives with no `due_date`, the app sets one on load with the calendar's rule: the earliest allowed day (pre-event 7 days from today, reminder and post-event 3 days, confirmation family today), moved forward past any Saturday or Sunday. That date is then held like a received one. A received date is never changed.

**Pre-event emails can't be sent on a weekend**
- The pre-event send date rule is now at least 7 days from today and never a Saturday or Sunday, like reminder and post-event emails (at least 3 days, no weekends). Before, a pre-event email could be scheduled on a weekend.
- A weekend date is outlined red with "Send date must be at least 7 days from today and not on a weekend." and blocks Save, Push, Build and Approve. The field help and the next-step message use the same wording; the reminder/post-event message now reads its own day count instead of a fixed "3 days".
- Confirmation-family emails are unchanged (today or later, weekends allowed).

**Reminders can be scheduled for today**
- Reminder emails (7d / 3d / 1d) need no QA, so marketers can create and deploy them right away. Their send date rule is now today or later, but never a Saturday or Sunday ("Send date must be today or later and not on a weekend."). Before, they followed the post-event rule (at least 3 days, no weekends).
- A restricted reminder that arrives with no send date now gets today, or the next Monday if today is a weekend.
- Post-event stays at least 3 days from today, no weekends.

**Change comment on Approve**
- The Email_Release_Pipeline `approve` request now carries `change_comment` inside the email object in `emails[]`. It is one plain sentence (no bullets, no line breaks, not written by AI) naming what changed between the previous saved draft and the email being approved. The recipe uses it when it tags the assignee.
- Format: "Updated " + the changed fields + ".", in a fixed order: the subject line, the preheader, body paragraph 1, body paragraph 2, body paragraph 3, the CTA text, the eyebrow, the event title, the event date and time, the from name, the reply-to address. Fields are joined with commas and "and". Example: "Updated the subject line, body paragraph 1 and the CTA text."
- "No content changes." when nothing differs, and "First version, no earlier draft to compare." when there is no earlier draft.
- Only the last change is described, not the whole history: the comparison is against the last saved draft whose content differs from the latest one. Saves that repeat the same content (the automatic Push and Build saves, or a Save with no real edit) are skipped. On load the previous draft comes from the saved drafts; after each Save that changes content, the content saved before it becomes the previous draft.
- Body paragraphs are compared after the usual clean-up, so markup-only differences don't count. An empty From name counts as `MongoDB`, the value it is saved as.

**Confirmation and waitlist emails end at Build**
- For `confirmation`, `registration_confirmation` and `waitlist` the progress bar is now just Save draft → Build email. The Approve step and its connector line are hidden, as Push to brief already was. Build writes the email into Marketo and sends a test email, so nothing comes after it.
- Once built, the next-step line reads "This email has been built and a test email has been sent.", and the floating next-step button goes away. Approve can't be triggered for these emails at all.
- The campaign is already active, so the email stays editable after a build: any edit needs a Save (so it survives a refresh), which clears Built, and the person can build again for a new test email as often as needed. Deactivating the campaign goes through MOPs.
- No `change_comment` is built or sent for these emails; it is only sent on Approve, and they have no task to tag.
- The help tour's progress step reads "Save a draft, then build the email. Building sends you a test email, and you can save and build again as often as you need. …".
- KBYG, cancellation and postponement emails are unchanged: they keep the reminder flow (Save draft → Build email → Approve).

**Edit-only emails: Save draft → Build when the audience is secured or the email is scheduled**
- Applies to every email type except confirmation and waitlist (pre-event, post-event, reminders, KBYG, cancellation, postponement) when any of these is true: `restrictions_audience_secured`, `audience_secured`, `email_schedule`, or `restrictions_send_within_24_hours`. The 24-hour flag only makes sense for a scheduled email, so it counts exactly like `email_schedule`. All four apply the same restrictions; this also extends the template/layout and send date locks above to `email_schedule`.
- The progress bar is just Save draft → Build email. Push to brief and Approve are hidden.
- Locked: template and layout, saved drafts, send date and email task. Editable: from name, reply-to, subject line, preheader, body paragraphs 1–3, CTA text, CTA URL, eyebrow, event title, event date and time, banner image.
- Build calls `Email_Release_Pipeline` with `process_name` `edit_with_secure_audience_true` (audience secured, also when both are true) or `edit_with_email_schedule_true`, plus `marketo_program_id`, `tactic_link` and `emails[]` (one item: the usual email payload with `task_link` and every content field, plus `change_comment`). The change comment is sent on this Build, never on Save draft.
- Build stays disabled with "This email can't be built: its program, tactic or task link is missing. Please reach out to MOPs." when any of those is empty, because the recipe would skip the email.
- Success is `flag: true` only: the step shows Built, the background save records `build`, and the next-step line reads "This email has been built and a test email has been sent to your inbox." Anything else shows the returned `msg`, or "Build failed. Your changes were not applied to the email. Please try again.", and nothing is marked built.
- They can save and build again as often as needed. An edit-only email saved as `approved` opens as Built and stays editable.
- Confirmation and waitlist emails use the same "sent to your inbox" wording after a build.

**Approved emails can be revised**
- This is the revision app, so an approved email is no longer covered and read-only. Content, settings, template/layout and saved drafts stay open after approval (restricted emails still hide what is locked for them).
- Editing an approved email marks it unsaved; Save draft records `draft` and the email goes through its steps again (Push to brief, Build, Approve, or just Build where the flow ends there).

**No tool names in messages**
- Fallback error messages no longer show the tool name ("Email_Release_Pipeline did not confirm success"). Build shows "Build failed. Please try again.", Approve "Approval failed. Please try again." and Push "Push failed. This email was not pushed to the brief." when the tool returns no `msg`. No message the person sees names a tool or platform.

### v1.2

Committed 2026-11-14.

**Save through Save_Revision**
- Every save now calls `Email_Brief_Schema` with `path: "Save_Revision"` instead of "Save". This covers Save draft and the background saves after Push to brief (`briefed`), Build (`build`) and Approve (`approved`). The email is stored as one document in `AI_Email_Editor`.
- Request: top-level `tactic_link` plus `revision_email[]` with the one email being saved. `tactic[]`, `emails[]` and `brief_document_id` are no longer sent.
- `subject_line_1` and `preheader_text_1` carry whatever is in the subject and preheader boxes. Options 2 and 3 and the selected-index fields are no longer sent.
- Sends the required `restrictions_*` flags, `email_template_found` and `email_layout_found` (always true/false), plus the optional fields (`email_schedule`, `audience_secured`, `send_datetime` and the other restrictions).
- `draft_datetime` is set to the save time. The recipe sets its own value.
- Task fields and UTMs are optional, so confirmation and waitlist emails without a task save normally.
- From name defaults to `MongoDB` when it is empty, on load and on save.

**Result and retry**
- Only `process_flag` is read from the response. The app does not need the email, brief document or brief tabs back; those come from `Email_Editor_Utility` "get_email_draft".
- A save succeeds when `process_flag` is `true` (a boolean or the string `"true"`). Otherwise the save is retried once automatically.
- If the retry also fails, the app shows "Save failed, please try again." This replaces the old "contact MOPs" save message.

**Push to brief is single-email only**
- The app always edits one email, so the "Push all to brief" option is removed from both the progress bar and the floating next-step button.
- Push to brief in the progress bar is now a plain button like Build email; the ▾ toggle and its menu are gone, along with their code and styles.
- A push always sends just the current email with `process_name: "brief"`. `"brief all"` is no longer sent.
- The "Pushing all…", "Push all to brief" and "push all emails" wording is removed from the labels and hints.

**CTA URL keeps its UTM parameters**
- Editing `utm_source`, `utm_medium`, `utm_campaign` or `utm_content` in the CTA URL updates that email's UTM value. The new value is what Save_Revision and the release pipeline send, and what gets restored later.
- When the person leaves the CTA URL field, any of those four that was removed or left empty (e.g. `utm_campaign=`) is put back with its latest known value, and the email is marked as having unsaved changes.
- A short note under the field ("UTM parameters restored: …") shows for about 5 seconds.
- Nothing is restored while the URL is not a valid `https://` URL, and a UTM with no known value is not added. Other query parameters are kept.

**Wording for one email**
- The note under the preview now reads "This email has been pushed to the brief." (was "All emails in this brief have been confirmed and pushed to the brief."). It shows only after this email is pushed, and never for reminder or confirmation-family emails, which skip the brief (before, it showed for them as soon as they loaded).
- The push error now reads "Push failed. This email was not pushed to the brief." (was "No emails were confirmed.").
- The unreachable "Select your email" guidance step is removed, and code comments that described several emails now describe the one email being revised.

**Help tour only shows what is visible**
- The "Your emails" step is removed.
- Each time the tour opens, a step is kept only if its section exists and is actually shown, so reminder and confirmation-family emails skip the Template and Layout steps.
- The "Your progress" step leaves out "push it to the brief" when the Push to brief step is hidden.

**Bullets without an inner paragraph**
- The editor stores each bullet as `<li><p>text</p></li>`. Email clients give that inner `<p>` its default margin, so lists looked double-spaced in the sent email but tight in the preview.
- `normalizeBodyFragment` now removes `<p>` wrappers directly inside a `<li>` (`<li><p>text</p></li>` becomes `<li>text</li>`). Several paragraphs in one bullet are joined with `<br>`, and a `dir` attribute moves to the `<li>`. Nested lists are left as they are.
- Applies to `body_para_1`, `2` and `3` everywhere they are sent (Save_Revision and every Email_Release_Pipeline call), and to drafts on load and AI suggestions. The preview looks the same.

**After approval: no pop-up, plain confirmation**
- The "Email approved" notice that opened after a pre-event or post-event approval (added in v1.0) is removed entirely: its markup, styles, open/close code and Esc handler.
- The progress bar's next-step line for an approved email no longer says "Next: Update audience in your brief and approve it in your tactic". It now reads "This email has been approved. No further action is needed." as plain status text, without "Next:".

**Confirmation and waitlist emails: no Send date field**
- These emails are sent automatically on registration, so they have no send date to choose. For `registration_confirmation`, `confirmation` and `waitlist` the Send date field is hidden, and Reply-to and From name share the row as two columns (narrow screens still stack).
- A send date is still required by the tools, so `due_date` is always today's date for these emails, on every save (Save_Revision) and every Email_Release_Pipeline call. It is worked out when the request is sent, so it never goes stale, and a saved draft's old date is replaced by today's when it loads.
- The send date rule always passes for these emails: no "Set a send date" warning, and it never blocks Save, Build or Approve.
- KBYG, cancellation and postponement emails keep their Send date field.

**Link and AI instruction boxes use their full width**
- In the body paragraph toolbar, the Link menu's URL box and the Enhance with AI instruction box reused the `choice-input` style, which keeps 104px free on the right for the subject/preheader character count and ✦ button. In the narrow link menu that hid about half the box: text stopped midway and the right side stayed blank.
- Both boxes now have normal right padding (9px, same as the left), so text runs the full width. The Subject line and Preheader fields are unchanged.

**Brief tabs read fresh on every Push to brief**
- Push to brief now reads the brief's current tab names with `Email_Editor_Utility` (`process_name: "get_brief_tabs_name"`, `document_id`) every time, so tabs added during a revision are picked up. The lock overlay shows "Accessing email brief…" while it reads.
- More than one tab opens the tab picker (the earlier choice is pre-selected if it still exists). One tab is used directly.
- If the tabs can't be read (tool error, failed flag or no `brief_document_id`), the reason goes to the console, the status line shows "Could not access the email brief, please try again." and nothing is pushed.
- The background tab reads on load and after save are removed. Build for pre-event and post-event emails reuses the tab chosen at push. Reminder Build and Approve still pick a tab silently.

**Confirmation and waitlist emails: their own Build process**
- Build for `confirmation`, `registration_confirmation` and `waitlist` calls `Email_Release_Pipeline` with `process_name` `confirmation` or `waitlist` (a registration confirmation is sent as `confirmation`). It no longer reads brief tabs.
- The request carries only what that process takes: `process_name`, `marketo_program_id`, `confirmation_waitlist_email` (one item: `email_type` matching `process_name`, `from_name`, `reply_to_email_address`, `subject_line_1`, `preheader_text_1`, `body_para_1`, `2`, `3`) and `emails` (one item, the usual email payload).
- Success is still `flag: true`; a failure shows the returned `msg`. Approve is unchanged for now.
- The process skips blank values, which would leave old text in Marketo, so for these emails From name, Reply-to address, Subject line, Preheader and all three body paragraphs are now required, like the event fields. A blank one shows "… cannot be blank." and blocks Save, Build and Approve. A blank paragraph is outlined red in the preview with an "Add paragraph N" hint instead of sample text.
- Subject and preheader lengths (60/80) are not enforced; they are sent as they are.

### v1.1

Committed 2026-11-14.

**Enhance with AI for body paragraphs**
- Clicking body paragraph 1, 2 or 3 in the content preview opens the editing toolbar with a ✦ (Enhance with AI) button at the end. Other fields do not get it.
- ✦ opens a small panel under the paragraph with an optional instruction box (for example "make it shorter") and a ✦ button that runs the enhancement. Enter in the box also runs it.
- Uses `Email_Studio_Utilities` (`process: "enhance_with_ai"`). The prompt includes what the paragraph is for (opening, supporting detail, or closing), asks to improve the wording without changing its intent, and adds the typed instruction when there is one.
- The prompt tells the AI, in bold caps, to keep every HTML tag, attribute and link exactly as they are and to return HTML only.
- The suggestion is shown under the paragraph with an "AI generated" label and Discard / Use this buttons. Nothing changes until "Use this" is clicked, and Done still has to be clicked to keep it (Cancel undoes it).
- Plain-text replies are cleaned up: surrounding blank lines are removed and each block becomes its own paragraph. A tool reply whose JSON is broken by raw line breaks is repaired before reading.
- A red warning shows when the suggestion drops a link from the original, or when the original had formatting (bold, italic, lists, links) and the reply has none.
- Escape closes the AI panel first, then the editor.

**Language**
- All three Enhance with AI prompts (subject line, preheader, body paragraphs) now tell the AI, in bold caps, to reply in the same language as the original text and not to translate it.

**Setup**
- New shared [App Setup](#app-setup) section listing the external domains each app must allow (`cdn.jsdelivr.net`, `esm.sh`, `info.mongodb.com`, and the uploaded banner host).

### v1

Committed 2026-11-13.

- **Launch tool:** `Email_Revision` replaces `Tactic_Email_Studio`. The app reads `process_flag`, `msg`, `tactic_link` and `task_link` from it.
- **Load and Refresh:** `Email_Editor_Utility` (`process_name: "get_email_draft"`) replaces `Email_Brief_Schema` "Pull". It loads the one email linked to `task_link`, shows the newest draft and lists all drafts in the saved-draft picker.
- **Errors:** the tool's `msg` is shown as-is on the loading screen.
- **Header:** the email strip is replaced by "Editing: <email label>".
- **Email task:** read-only, and hidden for confirmation and waitlist emails. The task dropdown and the "Create email task" button (`add_task`) are removed.
- **Subject and preheader:** plain text boxes with an "Enhance with AI" (✦) button (`Email_Studio_Utilities`, `process: "enhance_with_ai"`). The numbered Suggestions picker is removed. Each field has help text under it.
- **Restrictions:** the `restrictions_*` flags are stored but not enforced yet.
- **Setup:** the banner preview only loads once the image domains are allowed in the app's resource settings. See [App Setup](#app-setup).

## Email Studio Changelog

### v2.5

Committed 2026-12-08. Sandbox only; Production stays v2.4.

**Bullets and spacing in body paragraphs**
- Bullets are saved as `<li>text</li>` without an inner `<p>`, so lists are no longer double-spaced in Gmail and Outlook.
- Body paragraphs keep double spaces and blank lines (saved as non-breaking spaces and `<p><br></p>`); the editor opens with `preserveWhitespace`.
- Clicking from one paragraph to another keeps the first one's text (like Done) instead of discarding it.

### v2.4

Released 2026-11-19. Built in Sandbox, then copied to Production. Production and Sandbox are identical.

**Full-screen mode**
- The app now tells Claude it supports full screen (`availableDisplayModes: ["inline", "fullscreen"]` on the `App` from `@modelcontextprotocol/ext-apps` 1.3.1). Claude owns the frame size; the app only asks to switch with `app.requestDisplayMode`.
- New Expand / Collapse button in the top bar, left of the "?" tour button. It shows only when Claude lists `fullscreen` in `availableDisplayModes`, so it never appears where it would do nothing.
- The button follows Claude's state (`onhostcontextchanged`), so leaving full screen with Claude's own control or Escape switches it back to Expand. Claude's `safeAreaInsets` are applied as padding.
- The compact view in the chat is unchanged. Every full-screen rule depends on an `is-fullscreen` class on `<html>`, set only while Claude reports `displayMode: "fullscreen"`.
- In full screen the app fills the screen height and up to 1600px of width. On screens 1100px and wider the content becomes two columns: Email settings on the left, Template and layout with the content preview right under it on the right (wide enough to show the email at its full 560px). The progress bar spans both columns. When Template and layout is hidden (reminder emails, or locked designs), the preview moves to the top of the right column.

### v2.3

Released 2026-11-10. Promoted from Sandbox to Production. Production is identical to Sandbox.

**Email logo**
- The "MONGODB" text at the top of every email preview is now the MongoDB logo image (`https://info.mongodb.com/rs/149-CBJ-136/images/mongodb-logo-112x28-2x.png`), in all three templates and in both card and simple layouts.
- It is fixed: it has no edit target, so it cannot be clicked, edited or removed, and it ignores pointer events and cannot be selected or dragged.
- It is shown 20px tall (about the height the text took) with the width following the image's proportions. The logo is defined once (`EMAIL_LOGO_URL` and `emailLogoMarkup()`).

### v2.2

Released 2026-11-10. Promoted from Sandbox to Production. Production is now identical to Sandbox and holds a single file (the archive folder was removed).

**Blocking overlays**
- Saving now shows the same translucent overlay as Build, reading "Saving changes…". It also covers the save that runs when a task is selected or created. Nothing underneath can be clicked while it is showing.
- Push to brief shows the overlay with "Pushing content to your tactic brief…".
- Build keeps "Building email…".

**After approval**
- Once a pre-event or post-event email is approved successfully, a notice appears saying the email asset is built and the requester still needs to update the audience in the brief and approve the brief under the tactic. It has a Close button (Esc also closes it). Reminder and confirmation-family emails do not get it.
- The progress bar's next-step line for an approved email now reads "Next: Update audience in your brief and approve it in your tactic" (it used to say "All done, this email is approved").

**Bug fix**
- After approving one email, the Approve button inside the approval dialog stayed disabled for every other email until the app was reloaded. The dialog is shared by all emails and its button was only re-enabled after a failed approval. It is now re-enabled after a successful one and whenever the dialog opens.

### v2.1

Released 2026-11-10. Promoted from Sandbox to Production.

**Send date rules**
- Post-event emails (registrant, attendee, no-show) and reminder emails (all `reminder_*` types): the send date must be at least 3 days from today (the next two days are blocked) and cannot fall on a Saturday or Sunday.
- Confirmation-family emails (event cancellation, event postponement, confirmation, waitlist, KBYG): any date from today onwards, weekends allowed. These previously followed the reminder rule.
- Pre-event emails: unchanged, at least 7 days from today.
- Dates before the minimum are greyed out in the calendar. The browser's date picker cannot grey out individual weekend days, so a weekend date can still be picked. The Send date field then turns red with a message, and Save draft, Push to brief and Build stay blocked until a valid date is set.
- The help text under Send date now shows the rule for that email's family.

### v2

Released 2026-11-10. Promoted from Sandbox to Production. Production is now identical to Sandbox.

**Layout and navigation**
- The app is now a fixed-height panel (max width 760px) that scrolls inside itself. `fitStudioHeight()` sizes it from the progress bar, template and layout box, and email preview.
- The emails list is a horizontal strip at the top instead of a left sidebar.
- The old per-email header (email index, title, stage badge) and the collapsible settings panel are removed. The settings panel is always open and sits above the preview.
- The "Template and layout" selectors now live in their own box.

**Progress tracker and guidance**
- The bottom action row is replaced by a sticky progress tracker: Save draft, Push to brief, Build email, Approve. Completed steps turn green with a check, and the connecting lines fill as you go.
- The tracker shows a status line (for example "Draft saved" or "Unsaved changes") and a "Next:" line. A red "*" line means a required item is missing.
- Pulsing highlights and an arrow chip point to the next section or field to use.
- A floating next-step button follows the visible area once the tracker scrolls out of view. A ring animation plays when a step completes.
- Email status pills in the strip follow the same stages as the tracker and update as you type.
- Built (not yet approved) emails stay editable. Editing one marks it dirty, and saving sends it back through Push and Build. Only approval locks the content and settings.

**Editing**
- Preview text is edited inline in the email, with a floating formatting toolbar and Cancel/Done buttons. Escape cancels and Ctrl/Cmd+Enter finishes. The old popup editor remains as a fallback if the inline editor cannot start.
- Indent, list and formatting commands are shared between both editors through `applyEditorCommand()`. A stray debug `console.log` was removed.
- Each field has a "?" button that shows its help text, and each section has a short description.
- The banner field has a copy button for the `mktg-requests@mongodb.com` sharing address.
- The subject and preheader character count now shows inside the input, and the counter turns red over 50.
- The default "Hi there," salutation was removed. The salutation now comes from the data.

**Email types and rules**
- Reminder emails (any `reminder_*`, including time-based types such as `reminder_2h` or `reminder_1_week`) use a locked design: Operational-Update template and Grey-Card layout. The template and layout box is hidden for them.
- Reminder emails skip "Push to brief" and go straight from a saved draft to Build.
- New confirmation-family email types (cancellation, postponement, confirmation, waitlist, KBYG) use the reminder design and workflow. They keep their original `email_type` when sent to the pipeline.
- New `post_event_no_show` email type is supported as post-event, like registrant and attendee: post-event templates, tomorrow-or-later send date, and sorted with the post-event emails.
- Emails are ordered: confirmation-family, then reminders, then pre-event, then post-event. Order within each group follows sequence.
- Send date minimums depend on type: reminders today or later, post-event tomorrow or later, pre-event at least 7 days out. An early date shows a red field and message.
- Push All skips reminder emails.
- The Pull / Save flow and the `Email_Release_Pipeline` payload are otherwise unchanged.

**Approval**
- The "Recipient time zone" option now sends the chosen hour and minute (`email_schedule_time`) along with `recipient_time_zone: true`. The hour and minute pickers are shared by both tabs.
- For reminder emails the "Recipient time zone" tab is hidden and only "Set time" is offered.
- The approval dialog can open from the floating button.

### v1

Released 2026-11-02. Initial release. Sidebar of emails, per-email header, side-by-side preview and settings, popup rich-text editor, and an action row with Save, Push to Brief, Build Email and Approve.
