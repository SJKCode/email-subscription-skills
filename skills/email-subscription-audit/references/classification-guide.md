# Classification guide

Classify streams, not merely addresses.

## Reviewable subscription

Typical evidence:

- recurring newsletter or digest;
- retail, product, event, or business marketing;
- loyalty programme promotions;
- job or property alerts the user can opt out of;
- explicit subscription or preference wording;
- List-Unsubscribe metadata.

Default decision: `Review`.

## Optional service or feedback

Examples:

- order-review requests;
- product-feedback surveys;
- non-essential appointment or renewal reminders;
- optional activity reports.

Keep these in the review list but label them separately from marketing.

## Operational or transactional

Examples:

- receipts, invoices, statements, delivery updates, booking confirmations;
- authentication, security, password, or account-change notices;
- order confirmations and payment updates;
- replies from people;
- legally required service notices.

Exclude from unsubscribe recommendations even when a generic footer or preference link is present.

## Prior action

Keep previously actioned subscriptions separate. Record:

- request submitted;
- user reports successful;
- failed or still receiving;
- unknown outcome.

Do not propose them again unless the user asks to recheck.

## Suspicious sender

Indicators include:

- displayed brand does not match the sending domain;
- implausible prize, gift-card, account, or urgency claims;
- lookalike or unrelated domains;
- requests for credentials or payment;
- inconsistent sender identity.

Do not recommend using unsubscribe links from suspicious messages. Suggest the mailbox's spam/phishing controls only if the user asks for action.

## Splitting mixed senders

Split an address into multiple streams when subjects, headers, or content show distinct purposes.

Examples:

- order confirmations versus order-review requests;
- device battery alerts versus retail promotions;
- a named campaign versus a general newsletter;
- separate publications sent by one creator or company.

When evidence is insufficient, retain one row and note that multiple streams may be combined.

## Platform evidence

Prefer evidence in this order:

1. Header unsubscribe host or authenticated sending domain.
2. Sender domain that is specific to a platform.
3. Consistent tracking/footer domains across samples.
4. Body content naming the platform.

Body content can mention unrelated platforms and produce false positives. Do not identify a provider from a single incidental article reference.

Common signals include:

| Platform | Typical signal |
| --- | --- |
| Substack | sender or unsubscribe host under `substack.com` |
| Beehiiv | sending/tracking hosts under `beehiiv.com` |
| Klaviyo | `kmail-lists.com`, `klaviyomail.com`, or consistent Klaviyo tracking |
| Kit / ConvertKit | `convertkit.com` or `convertkit-mail.com` |
| Iterable | `iterable.com` or a consistent branded Iterable redirect host |
| Mailchimp | `list-manage.com`, Mailchimp, or Mandrill infrastructure |
| Amazon SES / Sendy | consistent SES tracking plus Sendy footer evidence |
| Salesforce Marketing Cloud | ExactTarget/SFMC or consistent branded click hosts |
| Braze | Braze sending or asset infrastructure |
| Customer.io | Customer.io sending or tracking infrastructure |
| Marketo | `mktomail.com`, `mktoresp.com`, or consistent Marketo infrastructure |
| HubSpot | HubSpot email or tracking infrastructure |
| SendGrid | SendGrid sending or tracking infrastructure |

Provider mappings are evidence, not proof of consent or legitimacy.
