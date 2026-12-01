# Execution policy

## Authorization states

Treat the workflow as four distinct states:

1. **Selected:** the review data contains `Unsubscribe`.
2. **Planned:** validation produced a sanitised dry run.
3. **Confirmed:** the user approved the exact automatic items in that plan.
4. **Executed:** an eligible action was attempted once and logged.

Never skip a state. A selection is not confirmation, and confirmation of one plan does not authorize a regenerated or expanded plan.

## Classification gates

| Classification | Automatic action | Manual handoff |
| --- | --- | --- |
| subscription | Allowed only when all verification gates pass | Yes |
| optional-service | Allowed only when distinct from required service mail and all gates pass | Yes |
| operational | Never | Normally no |
| suspicious | Never | Never follow; use security workflow |
| prior-action | Never while pending or already confirmed | Review status only |
| other or unknown | Never | Review first |

## Evidence gates

Require:

- a stable evidence message ID from the audit;
- a distinct list stream rather than a sender-only grouping;
- high confidence for automatic execution;
- current headers matching the audited method;
- a supported authenticated one-click method;
- a final confirmation fingerprint or equivalent exact batch identity.

## Side-effect controls

- Preserve mailbox state while reading evidence.
- Do not click message-body links automatically.
- Do not mark messages read, move them, delete them, block senders, or report junk as part of unsubscribe execution.
- Do not combine unsubscribe with account closure, preference changes, or consent changes for other channels.
- Do not use browser cookies or existing authenticated sessions for automated one-click requests.

## Failure handling

Fail closed. Record a precise state and stop rather than guessing. In particular, a timeout after submission is `needs-review`, not success and not an automatic retry.
