---
name: email-subscription-audit
description: Conduct a read-only email subscription audit when the user says "audit my inbox", "audit my email subscriptions", "find my newsletters", "show what I can unsubscribe from", or asks for mailing-list frequency or unsubscribe analysis. Inventory newsletters, marketing, optional notifications, transactional mail, suspicious senders, and prior unsubscribe tests without following links or changing messages.
license: Apache-2.0
compatibility: Requires read access to an email account through a connector or tool that can list folder messages and timestamps. Message-header inspection and spreadsheet export are optional.
metadata:
  version: "1.1.0"
---

# Email subscription audit

Create a reviewable inventory of email subscriptions and related traffic. Default to an audit only. Do not execute unsubscribe requests or alter mailbox state.

## Trigger and scope

Use this skill when the request includes the exact phrase **"audit my inbox"** or a close request for an email subscription, newsletter, mailing-list, sender-frequency, or unsubscribe audit.

Do not use it for ordinary inbox summaries, reading a few messages, drafting replies, spam deletion, mailbox cleanup, or executing unsubscribe decisions.

If the user has not established an audit window, ask for the date range before scanning. Resolve:

- the mailbox account if more than one is connected;
- the exact folder, defaulting to Inbox only when the user says inbox;
- inclusive calendar dates and the user's timezone;
- any previously actioned subscriptions that must be reported separately.

## Safety boundary

The audit is read-only.

- Do not follow links.
- Do not submit forms or one-click unsubscribe requests.
- Do not send mailto unsubscribe messages.
- Do not delete, move, archive, categorise, mark read/unread, or otherwise change messages.
- Do not expose recipient-specific unsubscribe URLs, query strings, opaque tokens, or mailto addresses in reports.
- Do not infer permission to act from a decision column. A later execution request requires a separate, explicit workflow and confirmation.

If the available tool could mutate state as a side effect of reading, do not use that operation. For IMAP, use read-only selection and non-mutating fetch forms.

## Read the relevant references

- Read [references/capability-contract.md](references/capability-contract.md) before choosing mailbox tools or when connector capabilities are unclear.
- Read [references/audit-method.md](references/audit-method.md) before scanning or calculating coverage.
- Read [references/classification-guide.md](references/classification-guide.md) before grouping mixed senders or assigning confidence.
- Read [references/report-schema.md](references/report-schema.md) when producing JSON, CSV, Markdown, or spreadsheet deliverables.
- Read [references/connector-mappings.md](references/connector-mappings.md) only for the mailbox technology actually in use.
- Read [references/execution-handoff.md](references/execution-handoff.md) when the user wants to pass reviewed selections to a separate unsubscribe workflow.

## Workflow

### 1. Establish exact bounds

Convert inclusive local calendar dates to a half-open timestamp interval:

`local start at 00:00 <= received time < local day after end at 00:00`

Convert those instants to the connector's expected timezone. Preserve the agreed dates if the clock advances during the task.

Resolve the target folder to an exact identifier or label. Record it before listing messages.

### 2. Inventory the folder exhaustively

Prefer a folder-scoped list operation with a server-side received-time filter. Do not rely on free-text date tokens when a structured filter is available.

For every page:

- reuse the connector's returned cursor or next offset;
- record the page number, requested position, returned count, next cursor, and errors;
- retain stable message ID, actual received timestamp, actual parent folder/labels, sender, subject, and the minimum body or preview evidence needed for classification;
- independently reject or flag messages outside the exact timestamp interval or target folder;
- deduplicate by stable provider message ID.

Continue until the connector explicitly reports no more results. Never infer completion from a short or empty page when a continuation cursor is present.

If pagination cannot be completed, report the exact stopping point and do not call the audit complete.

### 3. Inspect unsubscribe evidence

Where supported, inspect `List-Unsubscribe` and `List-Unsubscribe-Post` on at least the latest message from every distinct sending address that may represent a list. Expand sampling when:

- one address appears to operate several publications or campaigns;
- the same sender mixes marketing and transactional mail;
- header methods vary across samples;
- classification remains uncertain.

Record only sanitised evidence:

- method: HTTPS, HTTPS one-click, mailto, preference centre, footer link, or unknown;
- header presence and one-click support;
- provider or host domain without path, query, address, or token;
- evidence message ID.

Do not store the raw header targets in generated deliverables.

### 4. Group and classify

Group by the actual publication, programme, notification stream, or list when identifiable. A sender address is evidence, not automatically the grouping key.

Keep these outcomes separate:

- subscriptions and marketing for review;
- optional service or feedback notifications for review;
- operational and transactional mail excluded from recommendations;
- suspicious or impersonating senders, where unsubscribe links should not be used;
- prior unsubscribe tests or previously actioned subscriptions, with their supplied status.

Split mixed streams before counting. For example, order confirmations and purchase-review requests from one address are different streams.

### 5. Calculate and report

For each consolidated stream, calculate:

- observed message count after deduplication;
- average weekly frequency as `count * 7 / inclusive calendar days`;
- latest received date and subject;
- sender names and addresses;
- platform;
- unsubscribe method;
- evidence and confidence;
- editable decision, defaulting to `Review`.

Sort the review list by observed frequency descending unless the user requests another order.

Report method and coverage controls, including:

- exact date and folder scope;
- pages requested and completed;
- unique messages;
- duplicates removed;
- folder/time mismatches;
- header samples and method counts;
- pagination gaps and failures;
- earliest and latest observed receipts;
- counts by classification.

### 6. State limitations precisely

Always disclose that counts cover messages available in the audited folder. Deleted, moved, junked, archived, or otherwise unavailable mail is outside coverage unless those locations were explicitly included.

Distinguish:

- exact observed counts from estimates;
- fully verified classification from sampled classification;
- verified headers from footer/provider inference;
- complete pagination from partial connector coverage.

## Deliverables

Prefer a structured review table plus a concise conversation preview. When spreadsheet creation is available, provide:

1. Summary and coverage.
2. Review list with `Review`, `Keep`, and `Unsubscribe` decision values.
3. Prior actions/tests.
4. Suspicious senders.
5. Operational and transactional streams.
6. A sanitised message inventory when useful for traceability.

Do not include private unsubscribe targets in any deliverable.

For a later execution workflow, pass only selected list identity, classification, confidence, sanitised method type, and an evidence message ID. The executor must privately re-fetch and revalidate the message; never place raw unsubscribe targets in the handoff.

When normalised audit JSON is available and Python can run, use:

`python scripts/build_review.py INPUT_JSON OUTPUT_DIRECTORY`

The script produces portable CSV, JSON, and Markdown outputs. Spreadsheet generation may be added by the host when supported.

## Completion criteria

The audit is complete only when:

- the target account, folder, dates, and timezone are explicit;
- every returned message is checked against actual time and folder evidence;
- pagination reaches an explicit end or the exact gap is disclosed;
- message IDs are deduplicated;
- mixed senders are split where evidence supports it;
- subscription, operational, suspicious, and prior-action results are separated;
- counts and weekly rates reconcile to the sanitised inventory;
- unsubscribe tokens are absent from deliverables;
- no mailbox state was changed.
