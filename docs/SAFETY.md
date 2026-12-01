# Safety model

Email unsubscription is externally mutating and is usually difficult to reverse. This project therefore separates evidence gathering, user choice, and execution into different authorization states.

## Core invariant

**An audit is never authorization to unsubscribe.**

The audit skill may identify methods and produce a decision column, but it cannot follow links, send mail, submit forms, change message state, or invoke the executor on the user's behalf.

## Authorization states

1. **Audited:** the mailbox was inspected read-only.
2. **Selected:** the user marked one or more distinct lists `Unsubscribe`.
3. **Planned:** the executor validated the selections and produced a sanitised dry run.
4. **Confirmed:** the user approved the exact automatic batch represented by that plan.
5. **Executed:** each eligible request was attempted once and recorded.

A later state cannot be inferred from an earlier one. Any change to the selected rows invalidates confirmation and requires a new plan.

## Data minimisation

Audit and execution deliverables may contain sender addresses and stable message references when needed for review. They must not contain:

- raw `List-Unsubscribe` values;
- recipient-specific URLs or query strings;
- opaque provider tokens;
- mailto target addresses extracted from unsubscribe metadata;
- cookies, session data, authorization headers, or browser state;
- provider response bodies containing subscriber data.

The executor re-fetches private header targets only at the moment of revalidation. It does not print or persist them.

## Classification boundary

The executor rejects operational, transactional, security, billing, account-access, delivery, legal, suspicious, impersonating, prior-action, unknown, and ambiguous streams.

Optional service notifications are eligible only when clearly separate from required service mail. Mixed streams must be split before selection.

## Automated method boundary

Version 1 automates only RFC 8058 one-click requests when all required evidence is available:

- the selected item has high-confidence audit evidence;
- current list identity matches the reviewed stream;
- `List-Unsubscribe` contains the one-click HTTPS target;
- `List-Unsubscribe-Post` has the required one-click value;
- a valid DKIM signature covers both headers;
- the user confirmed this exact item in the current plan.

The executor sends the prescribed HTTPS POST without a preliminary GET, cookies, browser credentials, or unrelated request context.

## Manual methods

- **Mailto:** draft only until the user separately approves sending that exact draft.
- **Preference centre:** manual handoff because it may affect several lists or communication channels.
- **Ordinary footer link:** manual handoff because it is not equivalent to authenticated one-click metadata.
- **Suspicious message:** never follow an unsubscribe mechanism; use a security or junk-reporting workflow instead.

## Batch controls

- Default automatic limit: 10 items.
- User-specified and reconfirmed maximum: 50 items.
- One attempt per item.
- No automatic retry after a timeout, reset, redirect, or ambiguous result.
- No automatic substitution of another unsubscribe method after failure.

These limits reduce the impact of incorrect classification, compromised metadata, provider outages, and stale audit evidence.

## Stop conditions

The executor stops rather than guessing when:

- the plan lacks current confirmation;
- a message or list identity changed;
- authentication evidence is missing;
- an endpoint redirects unexpectedly;
- sign-in, CAPTCHA, payment, or unrelated personal data is requested;
- the response is ambiguous;
- the batch limit is reached;
- the user interrupts or changes the request.

Ambiguous outcomes are recorded as `needs-review`, never success.

## Threat model

### Accidental activation

Mitigation: separate skills and trigger phrases, an explicit-only OpenAI policy for the executor, and an in-skill refusal to act without exact-batch confirmation.

### Misclassified transactional mail

Mitigation: prohibited classification gates, distinct-stream grouping, high confidence for automation, and immediate revalidation.

### Malicious or spoofed unsubscribe headers

Mitigation: valid DKIM coverage of both RFC 8058 headers is required for automation. Suspicious mail is excluded.

### Link scanners or browser previews causing side effects

Mitigation: never GET, preview, or open a one-click endpoint. Use only the defined POST after confirmation.

### Token leakage

Mitigation: reject raw targets in portable plan inputs, avoid targets in reports and logs, and use synthetic test fixtures.

### Duplicate or ambiguous submission

Mitigation: one attempt, no blind retry, confirmation fingerprint, stable evidence message ID, and `needs-review` for unclear responses.

### Preference-centre overreach

Mitigation: manual handling and no automatic choices affecting lists or channels beyond the selected stream.

## Host limitations

Invocation controls and mailbox evidence differ between hosts. Product-specific metadata strengthens the boundary where supported, but the workflow does not rely solely on host behaviour. The executor's own instructions must still refuse unsafe or unconfirmed execution.

## Reporting a safety issue

Do not publish real unsubscribe tokens, messages, mailbox identifiers, or exploit details in a public issue. Follow [SECURITY.md](../SECURITY.md).
