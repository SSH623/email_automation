# Waitlist email syntax

How the waitlist email's tokens are laid out. Used in Step 5 of [edit]/confirmation-waitlist-path.md to:

- replace default placeholder text inside a token (for example `Event Title TBC`, `Start date TBC`, `StartTime TBC`, `Timezone TBC`, `Location TBC`) with the confirmed event details, keeping the rest of the token's wording;
- fill a token that is blank or entirely a placeholder;
- place drafted content from the requester (brief, another document or chat) into the right token.

Never rewrite a value that is real content, except to remove a salutation ("No salutation" in [studio]/references/shared/email-studio-load.md). Write generated text in the email's language ("Language" in [edit]/edit-mode.md). Event date, time and When/Where formats are in "When and Where lines" in [edit]/editor-parameters.md.

## Tokens

| Token | Holds | Default when blank |
|---|---|---|
| `CW_subject_line` | Subject | `Thank you for registering your interest to attend {Event title}` |
| `CW_preheader_text` | Preheader | A short line about the registration status, for example `Your registration for {Event title} is pending approval.` |
| `email_from_name` | From name | `MongoDB` |
| `email_reply_to_address` | Reply-to | `noreply@mongodb.com` |
| `CW_body_para_1` | Heading, no salutation | `<p><strong>You're on the waitlist</strong></p>` |
| `CW_body_para_2` | Main message, then When and Where | `<p>Your registration is currently Pending Approval for {Event title}.</p><p><strong>When</strong>: {Event date and time}<br><strong>Where</strong>: {Location}</p>` |
| `CW_body_para_3` | Sign-off | `<p>Thanks,<br>The MongoDB Team</p>` |

The waitlist body has no Add to calendar block. The four calendar link fields in `event_details` are still generated for the editor (Step 4 of [edit]/confirmation-waitlist-path.md).

Editor display fields `email_event_title` and `email_event_datetime` are filled from the confirmed event details. CTA text, eyebrow and banner image aren't part of this email: leave them empty. The email still carries a CTA URL in `email_cta_url`, chosen by "CTA URL" in [edit]/editor-parameters.md.

The default email shows the from address `mongodbteam@updates.mongodb.com`. The editor has no from-address field, so it isn't passed.
