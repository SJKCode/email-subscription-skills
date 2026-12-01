---
name: email-unsubscribe-executor
description: Execute a reviewed email unsubscribe batch only when the user explicitly says "unsubscribe selected subscriptions", explicitly invokes this skill, or unmistakably confirms a prepared unsubscribe plan. Require prior audit evidence, a dry run, and final confirmation. Do not use for inbox discovery, ordinary cleanup, suspicious mail, operational mail, or unreviewed bulk actions.
license: Apache-2.0
compatibility: Requires read access to the source email and, for automated RFC 8058 execution, a tool that can verify DKIM-covered list headers and make a controlled HTTPS POST. Browser and email-compose capabilities are optional manual fallbacks.
metadata:
  version: "1.0.0"
---

# Email unsubscribe executor

Execute only the subscriptions a user deliberately selected after a read-only audit. Treat unsubscription as an external, usually irreversible action.

## Invocation and authorization

Use this skill only when the user explicitly says **"unsubscribe selected subscriptions"**, explicitly invokes `$email-unsubscribe-executor`, or unmistakably confirms a previously presented execution plan.

Loading the skill, supplying a spreadsheet, or setting a decision cell to `Unsubscribe` is not final authorization. Before any external action:

1. validate the selections;
2. present a sanitised dry run;
3. ask for confirmation of that exact batch;
4. execute no more than the confirmed batch.

Do not treat an earlier audit request, a general inbox-cleanup request, or consent to inspect headers as permission to unsubscribe.

## Read the relevant references

- Read [references/execution-policy.md](references/execution-policy.md) before preparing or executing a batch.
- Read [references/rfc8058-method.md](references/rfc8058-method.md) before any automated one-click request.
- Read [references/action-schema.md](references/action-schema.md) when producing a plan or outcome log.

## Accepted input

Prefer the review CSV produced by `email-subscription-audit`. Accept equivalent structured data only when it contains:

- list or subscription identity;
- decision;
- classification;
- confidence;
- sanitised unsubscribe method type;
- evidence message ID;
- current action status.

Never accept raw unsubscribe URLs or tokens as a deliverable. Re-fetch the evidence message privately after confirmation planning.

When Python is available, prepare the safe plan with:

`python scripts/build_plan.py SUBSCRIPTIONS_CSV PLAN_JSON`

The planner selects only rows marked `Unsubscribe`, fails closed on prohibited classifications, identifies automatic versus manual handling, enforces the batch limit, and rejects embedded raw targets.

## Fail-closed eligibility rules

Never unsubscribe:

- operational, transactional, security, billing, legal, account-access, or delivery mail;
- suspicious, impersonating, phishing, or spoofed senders;
- a prior action still pending or already confirmed;
- a list with missing identity or evidence;
- a mixed sender that was not split into a distinct stream;
- an unreviewed row or a row not explicitly selected;
- a request whose current headers conflict with the audit.

Automatic action additionally requires high confidence. Lower-confidence selections may be presented for manual review but must not be executed automatically.

## Dry run

Before acting, show one row per selected subscription with:

- list name;
- classification;
- sender or platform for recognition;
- proposed method;
- automatic eligibility or manual reason;
- evidence message reference;
- expected batch size.

Do not show raw URLs, tokens, mailto targets, cookies, or encoded recipient data.

Ask the user to confirm the exact automatic items. Manual items are not included in that execution confirmation.

If the user changes any selection after the dry run, regenerate the plan and obtain a new confirmation.

## Revalidation immediately before execution

For each confirmed automatic item:

1. re-fetch the cited evidence message by stable ID;
2. confirm it belongs to the same mailbox, list stream, and user-reviewed audit;
3. confirm the classification is still eligible;
4. retrieve current list headers without changing mailbox state;
5. validate the complete RFC 8058 conditions in [references/rfc8058-method.md](references/rfc8058-method.md);
6. compare a sanitised endpoint host and method with the audit evidence;
7. stop on any mismatch.

Do not substitute a different sender or list merely because the selected message disappeared. Report `needs-review` instead.

## Execution methods

### Automated: verified RFC 8058 one-click only

Automate only a fully verified RFC 8058 HTTPS POST. Never open or GET the one-click target. Do not attach cookies, credentials, browser state, or unrelated context.

Treat redirects, authentication challenges, unexpected response content, network ambiguity, or missing confirmation as failures requiring review. Do not retry automatically after an ambiguous outcome.

### Mailto

Draft only. Show the destination host or domain, subject, and sanitised body summary without exposing private target parameters. Sending the unsubscribe email requires a separate explicit confirmation for that draft.

### Preference centre or ordinary footer link

Manual handoff only. Open nothing until the user asks to proceed. Use browser takeover for sign-in, CAPTCHA, account-wide choices, or any page that requires judgement. Never automate choices affecting more lists than the selected stream.

### Suspicious mail

Never use its unsubscribe mechanism. Keep it outside the unsubscribe batch and suggest the host's report-junk, block, or security workflow separately.

## Batch and retry controls

- Default maximum automatic batch: 10 subscriptions.
- A larger batch requires the user to specify the higher limit and reconfirm the regenerated plan.
- Never exceed 50 automatic actions in one run.
- Attempt each confirmed item once.
- Do not retry timeouts, connection resets, or unclear server responses automatically.
- Do not replace a failed method with another method without a new plan and confirmation.

## Outcome log

Record one sanitised result per selected list:

- `confirmed-unsubscribed` only when the receiving system clearly confirms success;
- `request-submitted` when acceptance is clear but completion is not confirmed;
- `draft-created` for an unsent mailto draft;
- `manual-required` for preference centres and ordinary links;
- `needs-review` for changed or ambiguous evidence;
- `failed` for a clear rejection;
- `not-attempted` when the batch stopped before that item.

Include timestamp, list identity, method type, evidence message ID, response class or confirmation summary, and a non-sensitive note. Never record a raw endpoint, token, cookie, mailto address, or subscriber identifier extracted from a target.

## Stop conditions

Stop the current item, and stop the batch when the problem may affect other items, if:

- final confirmation is missing or no longer matches the plan;
- the message or list identity changed;
- required authentication evidence is unavailable;
- a redirect crosses hosts or requires browser state;
- a page requests sign-in, CAPTCHA, payment, or unrelated personal data;
- the server response is ambiguous;
- the configured batch limit is reached;
- the user interrupts or changes the request.

Report what was attempted and what was not. Never describe an ambiguous request as successful.

## Completion criteria

The execution is complete only when:

- the input came from reviewed selections;
- prohibited categories were excluded;
- the dry run was confirmed without subsequent changes;
- each automatic item was revalidated immediately before action;
- only supported methods were used;
- retries and batch limits were respected;
- every selected item has a sanitised outcome;
- no private unsubscribe target appears in the plan, log, or conversation.
