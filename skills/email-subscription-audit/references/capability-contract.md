# Mailbox capability contract

Use this reference to select tools and determine whether the requested audit can be complete.

## Required capabilities

| Capability | Requirement | If unavailable |
| --- | --- | --- |
| Identify an account and exact folder | Required | Ask the user to choose or report the ambiguity. |
| List messages from that folder | Required | The audit cannot proceed. |
| Obtain a stable provider message ID | Required | Use the strongest available stable identifier and disclose weaker deduplication. |
| Obtain actual received timestamps | Required | Do not substitute dates found in subjects or bodies. |
| Paginate with a provider cursor or next offset | Required for completeness | Stop at the last verified page and report partial coverage. |
| Read sender and subject | Required | The audit cannot classify streams reliably. |
| Verify parent folder or labels | Strongly preferred | State that folder membership is based only on the listing endpoint. |
| Inspect message headers | Optional | Use footer/provider evidence with lower confidence. |
| Read a body or preview | Optional but useful | Classify from headers, sender, and subject with reduced confidence. |
| Export CSV/JSON/Markdown | Preferred | Present the structured review table in conversation. |
| Export a spreadsheet | Optional | Do not make spreadsheet support a prerequisite. |

## Tool-selection rules

- Prefer purpose-built mailbox connectors or APIs over browser automation.
- Prefer list endpoints over search endpoints for exhaustive folder audits.
- Prefer structured date filters over free-text query terms.
- Use the least-privileged read operation that supplies the required evidence.
- Never use send, delete, move, update, mark-state, unsubscribe, or form-submission operations during the audit.

## Graceful degradation

An audit may still be useful without header access, but the result must say:

- which capability was missing;
- which rows were inferred rather than verified;
- whether counts remain exact;
- whether unsubscribe methods are unknown or based on footer evidence.

Do not translate a connector limitation into a claim that a header or unsubscribe method does not exist.

## Capability check

Before scanning, identify:

1. Folder-scoped listing operation.
2. Structured received-time filter syntax.
3. Pagination fields and maximum page size.
4. Stable ID field.
5. Actual received-time field.
6. Parent-folder or label field.
7. Header-fetch operation, if any.
8. Whether read operations can change read state.

