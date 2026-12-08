# Email Studio (Workato local MCP) configuration

This file is the only runtime configuration for the Email Studio load call. Update the connection name when it is provided. Do not put the connection name or tool metadata into the email JSON payload.

connection_name: Tactic Ops MCP
tool_name: Tactic_Email_Studio
# Every load, create or edit, uses `Tactic_Email_Studio` (references/shared/email-studio-load.md "Which tool"). `email_revision_tool` is retired.
# `input_contract` is the skill's runtime marketer-input schema, not the Workato payload.
input_contract: [create]/input-schema.json
payload_mode: single JSON object
# `payload_contract` is the exact object sent to Workato.
payload_contract: [create]/output-contract.md

## Invocation rules

- Resolve the Workato local MCP connection from `connection_name`.
- Invoke exactly `tool_name`.
- Pass the complete object from `[create]/output-contract.md` as the single payload.
- Do not add `input`, `data`, `payload`, `tool_call`, connection metadata, or execution metadata around the object.
- Do not guess a connection name or substitute another tool.
- If `connection_name` still has the placeholder value, stop before invocation and request the configured connection name.
- Return only the exact email JSON structure to the downstream caller.
