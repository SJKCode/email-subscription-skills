# Verified RFC 8058 method

Use this method only for automated one-click execution.

## Required message evidence

All conditions must be true:

- exactly one relevant `List-Unsubscribe` header is present;
- it contains an HTTPS URI suitable for one-click use;
- `List-Unsubscribe-Post` is present with the exact value `List-Unsubscribe=One-Click`;
- the message has a valid DKIM signature;
- the DKIM signature covers both list headers;
- the selected list identity and sanitised method match the audit;
- the evidence is current enough to represent the selected stream;
- the user confirmed this exact item in the current plan.

If the connector cannot prove DKIM validity and header coverage, do not automate the request.

## Request construction

- Send an HTTPS `POST` to the private header target.
- Use a form body containing `List-Unsubscribe=One-Click`.
- Do not issue a preliminary `GET`, preview, browser open, HEAD request, or link-safety fetch.
- Do not include cookies, HTTP authentication, browser credentials, referrer data, or unrelated context.
- Do not print or persist the target.
- Do not follow a cross-host redirect. Treat any redirect as requiring review unless the execution environment can prove that following it preserves the verified RFC 8058 semantics and the user reconfirms a new plan.

## Response handling

Record only a response class and sanitised confirmation summary.

- Clear success: `confirmed-unsubscribed` or `request-submitted`, depending on the response.
- Clear rejection: `failed`.
- Timeout, reset, redirect, challenge, or unclear body: `needs-review`.

Do not retry an ambiguous request. The private URI normally contains recipient and list identity, so replay can create unintended or misleading results.

Normative references:

- RFC 8058, Signaling One-Click Functionality for List Email Headers.
- RFC 2369, The Use of URLs as Meta-Syntax for Core Mail List Commands.
