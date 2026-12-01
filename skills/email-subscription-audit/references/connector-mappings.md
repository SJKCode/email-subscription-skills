# Connector mappings

Read only the section matching the active mailbox technology.

## Microsoft Outlook / Graph

Preferred inventory shape:

- Resolve the Inbox or chosen mail-folder ID.
- List through the folder-specific messages collection.
- Use a structured filter on `receivedDateTime`.
- Order consistently, normally by `receivedDateTime desc`.
- Retain `id`, `internetMessageId` when exposed, `receivedDateTime`, `parentFolderId`, `from`, `subject`, and a minimal preview.
- Follow the connector's continuation link, cursor, or next offset exactly.
- Fetch `internetMessageHeaders` or use a purpose-built unsubscribe-info operation for representative messages.

Verify `parentFolderId` and `receivedDateTime` locally even when the server filter succeeds.

Do not use move, delete, mark-state, category, send, or unsubscribe actions.

## Gmail

Preferred inventory shape:

- List with the `INBOX` label or the exact chosen label.
- Use the server query only to narrow candidates.
- Fetch message metadata and verify `internalDate` against the exact timestamp interval.
- Verify the expected label remains present.
- Follow `nextPageToken` until absent.
- Deduplicate by Gmail message ID.
- Request `List-Unsubscribe` and `List-Unsubscribe-Post` headers where available.

Gmail date-query semantics may not match the user's timezone exactly. Treat the query as a candidate filter and verify `internalDate` locally.

Do not modify labels, archive, trash, mark read, report spam, or send messages.

## IMAP

Preferred inventory shape:

- Select the mailbox read-only.
- Use UID-based search and fetch.
- Treat `SINCE` and `BEFORE` as candidate bounds and verify `INTERNALDATE`.
- Use UID as the stable identifier within the mailbox.
- Fetch with `BODY.PEEK` so reading does not set the Seen flag.
- Fetch only necessary header fields and a minimal body portion.

Useful header fields include:

- `From`
- `Subject`
- `Date`
- `Message-ID`
- `List-ID`
- `List-Unsubscribe`
- `List-Unsubscribe-Post`

If the server does not expose stable UID validity across the audit, disclose the deduplication limitation.

## Generic MCP or hosted connector

Map the connector to the capability contract rather than assuming operation names.

Confirm:

- which operation lists a folder rather than searches the whole mailbox;
- how continuation is returned;
- whether bodies are truncated;
- whether header access is separate;
- whether reading can change message state;
- whether folder and timestamp fields are actual provider metadata.

When the connector returns fewer messages than requested but supplies a continuation cursor, continue.

