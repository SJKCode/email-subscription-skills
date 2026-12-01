# Plan and outcome schema

## Plan

The bundled planner emits JSON with:

- `schema_version`
- `source_file`
- `selected_count`
- `automatic_count`
- `manual_count`
- `batch_limit`
- `confirmation_fingerprint`
- `items`

Each item contains only sanitised fields:

- `list_name`
- `classification`
- `platform`
- `sender_names`
- `method_types`
- `evidence_message_id`
- `handling`
- `reasons`

`handling` is either `eligible-one-click` or `manual-required`. It is planning status, not proof that the action remains valid at execution time.

## Outcome log

Use one row per selected item:

- list name;
- evidence message ID;
- method type;
- attempted timestamp;
- outcome status;
- response class;
- sanitised note.

Allowed outcome statuses:

- `confirmed-unsubscribed`
- `request-submitted`
- `draft-created`
- `manual-required`
- `needs-review`
- `failed`
- `not-attempted`

Never include raw targets, query strings, opaque identifiers from unsubscribe headers, cookies, mailto addresses, or provider response bodies containing recipient data.
