# Loading Email Studio

One schema for every load, create or edit, one email or the whole set. The app reads the **data** (flags, array lengths, how many subject line and preheader options are filled), not the mode. Mode only decides the surrounding view and the lock flags.

## Payload

```json
{
  "tactic_link": "<tactic_link>",
  "scope": "all | single",
  "emails": [ { …one object per email, below… } ]
}
```

- `scope` is `single` when exactly one email was requested, otherwise `all` (references/shared/modes-and-scope.md).
- Each email carries its own `mode` (`create` or `edit`). A whole-set load may mix them.

## Email object

Existing fields ([create]/output-contract.md): `sequence`, `task_id`, `task_name`, `email_name`, `email_type`, `email_label`, `email_launch_date`, `subject_line_1`–`3`, `preheader_text_1`–`3`, `from_name`, `reply_to_email_address`, `body_para_1`–`3`, `cta_text`, `cta_url`, `eyebrow`, `event_title`, `event_datetime`, `utm_source`, `utm_medium`, `utm_campaign`, `utm_content`.

Added fields, always present:

| Field | Meaning |
|---|---|
| `mode` | `create` or `edit`, from references/shared/modes-and-scope.md |
| `email_program_id` | The existing email program; empty string in create |
| `email_scheduled` | Task flag. Default `false` |
| `audience_secured` | Task flag. Default `false` |
| `schedule_time`, `schedule_time_zone` | Set only when `email_scheduled` is `true`; else empty |
| `is_recipient_time_zone` | Task flag. Pass the exact value the task returns (`true` or `false`). Never infer, change or check it; it never blocks anything. Email Studio uses it when scheduling (recipient time zone or a set one). Unset (omit or null) when the task has none |

No locks and no 24-hour check are computed. Pass the task flags exactly as returned. Email Studio decides what to lock or show.

## Always send the whole schema

Every email object carries every field in the table above, in create and edit alike: `mode`, `email_program_id`, `email_scheduled`, `audience_secured`, `schedule_time`, `schedule_time_zone`, `is_recipient_time_zone`, brief and tab details. Never omit or hide a field because the mode is create, or because it looks irrelevant. Set the value (create defaults, or the task's fresh values) and send it. Email Studio decides what to show or lock.

## Subject line and preheader options

Email Studio shows one field or the 1, 2, 3 picker from the data itself: one filled value means one field, two or three mean the picker.

- One subject line and one preheader: fill `subject_line_1` and `preheader_text_1` only. Leave `_2` and `_3` empty.
- Several options: fill `_1`, `_2` and `_3` with three distinct values.
- Never copy the same value into several slots.
- Always fill `selected_subject_line`, `selected_subject_line_index`, `selected_preheader_text` and `selected_preheader_text_index` (index `1` when there is one option).
- Confirmation and waitlist always have one option. AI-composed emails (pre-event, post-event) always have three. Reminders and one-offs have one. Brief-sourced or platform-sourced content follows whatever it holds.

## Defaults for a create email (no task state yet)

`mode: create`, `email_program_id: ""`, `email_scheduled: false`, `audience_secured: false`, `schedule_time: ""`, `schedule_time_zone: ""`, `is_recipient_time_zone` unset. Nothing blocks editing. `email_launch_date` is the plan's calculated date.

## Edit email

Flags, `email_launch_date`, `schedule_time`, `schedule_time_zone` come from the task, always from the **fresh** task data of this request (`get_tactic_details`), never from the repository or any earlier copy. When the repository and the fresh task data disagree, the fresh task data wins. This holds for one email or several: for every loaded email that has a linked task, cross-check the flags against the fresh task data and apply those. Content comes from the source in references/shared/modes-and-scope.md ("Decide the mode per email"). Saved repository content is loaded as is.

## Which tool

`Tactic_Email_Studio` for every load, create or edit, one email or many (references/tools/workato-tool-config.md). `email_revision_tool` is retired and is never called. Its old schema stays in references/tools/schemas/ only as the field mapping source. The email schema itself is the next piece of work: until it is finalized, follow the fields listed here and the live registered schema, and never invent a field.

## Separate loads

- **Reminders, pre-event and post-event** (every email of the standard path): one load for the whole request, `scope: all`, or `single` when one email was asked for.
- **Confirmation and waitlist** are never loaded together and never with other emails. Each is its own load (`scope: single`, one email object), every time, however the request is phrased. A request for both loads confirmation first, then waitlist, one after the other.
- **An extra email after a load** (later in the same chat): load only that email with `scope: single`. Never resend emails that were already loaded. Don't rebuild the whole set; the app handles the rest.

The load call is always the last tool call of its load. After it, say one line saying what was loaded, for example `Loaded Email 2 and the 7D reminder.` The same line for create, edit and mixed loads. No summary, no payload, no JSON.
