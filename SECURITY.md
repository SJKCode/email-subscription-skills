# Security policy

## Reporting a vulnerability

Please use the repository host's private vulnerability-reporting feature when available. On GitHub, use **Security → Report a vulnerability**.

If private reporting is unavailable, contact the maintainers through a private address published in the repository profile or release metadata. Do not open a public issue containing exploit details or sensitive mailbox data.

Include:

- affected skill and version;
- host and execution environment;
- expected and observed behaviour;
- a minimal synthetic reproduction;
- potential impact;
- suggested mitigation, if known.

Do not include real email messages, unsubscribe URLs, tokens, cookies, mailbox IDs, or credentials. Replace them with synthetic values while preserving the relevant structure.

## Security-sensitive issues

Please report privately if you find a way to:

- make an audit mutate mailbox or external state;
- bypass dry-run or exact-batch confirmation;
- place prohibited classifications into automatic execution;
- trigger the executor through an ordinary audit request;
- leak raw unsubscribe targets into reports, plans, logs, or conversation output;
- execute without current authenticated header evidence;
- cause unsafe redirect following, credential attachment, or automatic retries;
- misreport an ambiguous request as successful;
- exceed the configured batch limit;
- execute injected instructions from message content or provider responses.

## Supported versions

Security fixes are applied to the latest released version of each skill. Maintainers may provide a narrow backport when a widely deployed earlier release is affected, but users should normally upgrade to the newest release.

## Disclosure process

Maintainers should acknowledge a report, reproduce it with synthetic data, assess severity, prepare tests and a fix, and coordinate disclosure with the reporter. Public advisories must not contain live tokens or private mailbox evidence.

## Operational responsibility

These skills guide an agent but do not replace host permissions, connector security, mailbox policy, or user judgement. Installers should review the source and grant only the minimum capabilities required for the workflow they intend to use.
