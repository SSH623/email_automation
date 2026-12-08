# Tool schemas

One JSON file per tool call: input schema, output schema, and whether each is confirmed. `unconfirmed` means the shape is a placeholder until the real response is shared (to-do 18). The live registered schema always wins; if it differs, follow it.

| File | Tool | Process | Input | Output |
|---|---|---|---|---|
| `Email_Brief_Builder.json` | `Email_Brief_Builder` | — | confirmed | confirmed |
| `Tactic_Email_Studio.json` | `Tactic_Email_Studio` | — | confirmed | n/a |
| `Tactic_Selection_App.json` | `Tactic_Selection_App` | — | confirmed | n/a |
| `email_editor_utility.tactic_from_email_brief.json` | `email_editor_utility` | `tactic_from_email_brief` | confirmed | confirmed |
| `email_repository.read_email_program.json` | `email_repository` | `read_email_program` | confirmed | confirmed |
| `email_repository.read_event_email.json` | `email_repository` | `read_event_email` | confirmed | confirmed |
| `email_repository.save_email_program.json` | `email_repository` | `save_email_program` | confirmed | confirmed (app only) |
| `email_repository.save_event_email.json` | `email_repository` | `save_event_email` | confirmed | confirmed (app only) |
| `email_revision_tool.schema.json` | retired (mapping source only) | — | legacy | n/a |
| `email_utility.add_task.json` | `Email_Utility` | `add_task` | confirmed | unconfirmed |
| `email_utility.build_email_brief.json` | `Email_Utility` | `build_email_brief` | confirmed | confirmed (real sample) |
| `email_utility.enhance_with_ai.json` | `Email_Utility` | `enhance_with_ai` | confirmed | confirmed |
| `email_utility.get_confirmation_email_content.json` | `Email_Utility` | `get_confirmation_email_content` | confirmed | confirmed |
| `email_utility.get_email_brief.json` | `Email_Utility` | `get_email_brief` | confirmed | confirmed |
| `email_utility.get_email_program_content.json` | `Email_Utility` | `get_email_program_content` | confirmed | unconfirmed |
| `email_utility.get_tactic_details.json` | `Email_Utility` | `get_tactic_details` | confirmed | confirmed |
| `email_utility.get_task_details.json` | `Email_Utility` | `get_task_details` | confirmed | partial (real sample) |
| `email_utility.get_waitlist_email_content.json` | `Email_Utility` | `get_waitlist_email_content` | confirmed | confirmed |
| `email_utility.test_validity.json` | `Email_Utility` | `test_validity` | confirmed | confirmed |
