# Email matching rules

Used in Step 5 of standard-email-path.md. Confirmation and waitlist emails are never matched.

## Build the matching table silently

Pair each relevant brief row with its task and the automation-platform program behind that task's task program ID. Do not show the table to the user.

### Matching priority

Apply in order:

1. **Subject line + preheader (primary):** compare each brief row's subject and preheader with each program's subject and preheader. Compare the pair exactly; do not use semantic or fuzzy matching, and do not match on subject alone. Decode HTML entities in program subject/preheader values before comparing. Decoding is the only transformation: do not change case, punctuation, spacing, or wording, and do not normalize the brief values. A unique pair match identifies the row/program.
2. **Email Label and explicit Task Link (fallback):** use these only when the subject + preheader pair is unavailable or produces no unique match, or when multiple rows/programs match equally. Use the label/link to resolve ties when they distinguish a candidate. A unique subject + preheader match always wins over a conflicting Email Label or Task Link; do not call that a conflict and do not ask the user to resolve it.
3. **Still tied:** if multiple candidates remain equally matched after the fallback evidence, ask the user to choose among only those remaining candidates. Use a pop-up for four or fewer choices and chat for five or more. Show subject/preheader and task title when available, without match statuses or a table.
4. **No match:** if the subject + preheader pair matches nothing and the Email Label or Task Link also gives no answer, mark the row unmatched in the automation platform (it is brief-only). The source step then loads it directly from the brief.

Never guess, and never map one brief row to multiple programs.

Categorize each row internally as matched, unmatched in the brief, or unmatched in the automation platform. Note empty tasks: an empty task is a task in the same tactic with no task program ID.

## Select the email

- **Direct Task Link:** do not ask for a subject selection when the matching priority identifies a unique row/program. Use the task linked to the winning match. If the link resolves the row only as fallback, use that row and task.
- **Tactic link, brief-resolved tactic, or active/selected tactic:** ask the user to choose only when multiple distinct email candidates remain after matching. If only one candidate is uniquely identified by the subject + preheader pair, proceed without asking for confirmation.
- If the requested family has no row in the brief and no program, follow "No email of the requested type exists" in failure-handling.md.
- Do not retrieve full content until the email has been selected or uniquely identified.

If no single email can be identified after matching and asking, stop with ST-05 ("No match or an ambiguous match" in failure-handling.md).
