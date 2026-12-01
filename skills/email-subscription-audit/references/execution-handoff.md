# Execution handoff

Use this handoff only after the user has reviewed the audit and explicitly selected subscriptions for removal.

## Safe boundary

The audit remains read-only. A decision value is review data, not execution authority. Never invoke an unsubscribe endpoint, send an unsubscribe email, or open a preference centre from this skill.

## Handoff fields

Pass only:

- subscription or list name;
- decision;
- classification;
- confidence;
- sanitised unsubscribe method type;
- platform when known;
- latest subject and received time when useful for recognition;
- evidence message ID;
- action status and non-sensitive notes.

Do not pass raw `List-Unsubscribe` values, URLs, query strings, mailto targets, subscriber addresses encoded in targets, cookies, authentication material, or provider tokens.

## Executor contract

The execution workflow must:

1. accept only rows explicitly marked `Unsubscribe`;
2. reject operational, transactional, suspicious, prior-action, ambiguous, or missing-evidence rows;
3. privately re-fetch the evidence message and current headers;
4. build a dry run without exposing unsubscribe targets;
5. obtain final user confirmation for the exact batch;
6. execute only the confirmed methods;
7. log sanitised outcomes without tokens;
8. stop rather than guess when identity, authentication, redirects, or confirmation are unclear.

The companion `email-unsubscribe-executor` skill implements this contract. An audit can be used without installing the executor.
