# Embedded email token schema

This is the exact token allowlist and description set from the attached `lookup_table_data_email-token-schema.csv`. Preserve names exactly; do not add, rename, abbreviate, or pluralize tokens.

## Role in the pipeline

This file is the content-token mapping guide. It explains how the copywriter's creative output is placed into email content fields; it does not define the complete Workato payload. `[create]/output-contract.md` is authoritative for every final field. Program-level metadata such as `sequence`, `email_name`, `email_type`, `email_label`, and `email_launch_date` comes from the normalized campaign plan and output contract, not from the copywriter's creative draft.

## Allowed tokens

- `subject_line_1`: The subject line of the email shown in the recipient's inbox - first option
- `subject_line_2`: The subject line of the email shown in the recipient's inbox - second option
- `subject_line_3`: The subject line of the email shown in the recipient's inbox - third option
- `preheader_text_1`: Short preview text shown after the subject line in email clients - first option
- `preheader_text_2`: Short preview text shown after the subject line in email clients  - second option
- `preheader_text_3`: Short preview text shown after the subject line in email clients  - third option
- `Email - From Name`: The sender name recipients see (defaults to MongoDB; can be changed on request).
- `Email - Reply-To Address`: The email address that receives replies (defaults to noreply; update if the content specifies one).
- `body_para_1`: First paragraph of the email body (HTML).
- `body_para_2`: Second paragraph of the email body; any bullet points go inside this as HTML.
- `body_para_3`: Third paragraph of the email body; also used as the email signature.
- `cta_text`: The label text displayed on the call-to-action button.
- `cta_url`: The full URL the CTA button points to, with UTM parameters appended.
- `eyebrow`: Small label shown above the event title (e.g., 'Webinar' or 'Virtual Event').
- `event_title`: The name or title of the event featured in the email.
- `event_datetime`: The date and time of the event as it should appear in the email.
- `utm_source`: UTM tracking source always 'marketo' (fixed).
- `utm_medium`: UTM tracking medium always 'email' (fixed).
- `utm_campaign`: UTM campaign ID built from the event name and date (e.g., mongodb-ai-day_15_05_2026_live).
- `utm_content`: UTM content ID using a lowercase, hyphenated stage identifier and the final numeric sequence (e.g., `pre-event-1` or `post-event-attendee-1`); never include spaces.
- `email_label`: email_label is the program-level label for the email, not a body-content token.

## Schema handling

- `sequence`, `email_name`, `email_type`, `email_label`, and `email_launch_date` are program-level Workato fields, not body-content tokens. They are generated from the normalized campaign plan and output contract; `email_launch_date` must follow the campaign-operation rules and must not be invented by the copywriter.
- Subject options belong in `subject_line_1`, `subject_line_2`, and `subject_line_3`.
- Preheader options belong in `preheader_text_1`, `preheader_text_2`, and `preheader_text_3`.
- `body_para_1`, `body_para_2`, and `body_para_3` are always HTML content tokens. Map the first three ordered email body sections to these fields; consolidate additional email body material in order when necessary. Use `<p>` for paragraphs, `<a href="...">` for hyperlinks, `<strong>` for bold, `<em>` for italics, and `<ul><li>` for bullet points. Do not use Markdown or full-document wrappers.
- No body token holds a salutation (`Hi there,`, `Dear Jane,`). Marketo adds it after the build; remove it from any copy before mapping ("No salutation" in `references/shared/email-studio-load.md`).
- `cta_url` may contain UTM parameters only when a valid CTA destination exists.
- For reminder emails, `body_para_1` starts with the countdown heading (for example, `1 day to go!`) and `body_para_3` ends with the Add to calendar snippet; see `references/content/reminder-email-template.md`. `event_title` keeps the real event name. This is an approved use, not a conflicting definition.
- `utm_source` and `utm_medium` are fixed values: `marketo` and `email`.
- Any missing, duplicated, conflicting, or unsupported token definition is a validation error.
