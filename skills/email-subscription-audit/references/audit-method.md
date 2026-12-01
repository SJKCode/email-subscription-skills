# Audit method

## Calendar window

Treat user dates as calendar dates in the user's timezone. Use a half-open interval so the whole end date is included without relying on timestamp precision.

Example:

- User window: 29 September through 29 November in Europe/London.
- Start instant: 29 September 00:00 local.
- End instant: 30 November 00:00 local.
- Convert each instant separately to UTC because daylight-saving offsets can change inside the window.

Never construct the end bound by adding a fixed number of UTC hours to the start bound.

## Exhaustive pagination

Record a page ledger with:

- page number;
- input cursor or offset;
- requested page size;
- returned message count;
- next cursor or offset;
- provider continuation flag;
- error and retry details.

Follow the returned continuation value exactly. A connector may return fewer messages than requested because of response-size limits while still having more results.

Stop only when:

- the provider explicitly reports no more results; or
- the same blocking failure persists and the exact incomplete coverage is reported.

## Message verification

For each returned record:

1. Parse actual received timestamp.
2. Check the half-open interval.
3. Check the parent folder or labels where exposed.
4. Retain the stable message ID.
5. Deduplicate before frequency calculations.

Keep mismatch counts even if mismatched records are excluded from the subscription analysis.

## Unsubscribe sampling

Sample the latest message from every distinct sending address that appears to represent a subscription or optional notification. Sample additional messages when:

- sender names change;
- subject prefixes suggest separate publications;
- footer/platform evidence differs;
- operational and promotional subjects share an address;
- the latest message lacks headers that older messages may contain.

Header inspection is evidence sampling. It does not make every message's classification verified unless every relevant message was checked.

## Frequency

Use:

`average per week = observed deduplicated count * 7 / inclusive calendar days`

The denominator is the agreed window, not the span between first and last observed messages.

## Evidence levels

- **High:** List-Unsubscribe or equivalent authoritative metadata verified on a representative sample, or a clear first-party stream with consistent evidence.
- **Medium:** Footer unsubscribe/preference evidence or strong provider-domain evidence, but no authoritative header on the sampled message.
- **Low:** Recurring promotional content or sender pattern only.

Confidence describes classification and method evidence, not sender legitimacy. Suspiciousness is a separate classification.

## Coverage language

Use “complete for messages returned from the specified folder and dates” only after pagination explicitly ends and no unresolved cursor gap remains.

Always state that deleted, moved, junked, archived, or unavailable messages are excluded unless their locations were separately audited.

