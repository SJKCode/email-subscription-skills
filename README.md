# Email Subscription Skills

Portable Agent Skills for auditing email subscriptions and safely acting on reviewed unsubscribe decisions.

The project deliberately separates **discovery** from **execution**:

- `email-subscription-audit` inventories newsletters and related email without changing the mailbox.
- `email-unsubscribe-executor` acts only on explicitly selected subscriptions after validation, a dry run, and final confirmation.

Both skills follow the [Agent Skills specification](https://agentskills.io/specification) and are designed for hosts that can provide access to an email account, including ChatGPT/Codex, Claude, Gemini CLI, and compatible agents.

## Why this project exists

Mailbox search results are often an unreliable basis for a subscription audit. Date tokens can be interpreted inconsistently, folder filters may be broader than expected, one sender can operate several mailing lists, and promotional and transactional messages frequently share an address.

These skills provide a repeatable workflow that:

- scans the requested folder and date window exhaustively;
- verifies actual received timestamps and folder identity;
- deduplicates messages before counting;
- groups messages by the real publication or notification stream where possible;
- distinguishes subscriptions from operational mail and suspicious senders;
- inspects recognised unsubscribe metadata without exposing private targets;
- gives the user a review table before any external action;
- keeps irreversible unsubscribe actions behind a separate confirmation boundary.

## The two skills

| Skill | Primary phrase | Purpose | Mailbox changes |
| --- | --- | --- | --- |
| `email-subscription-audit` | **audit my inbox** | Build a reviewable inventory and decision list | None |
| `email-unsubscribe-executor` | **unsubscribe selected subscriptions** | Validate and execute a confirmed selection | Confirmed unsubscribe requests only |

The audit skill never becomes an execution skill. A value in a decision column is not permission to act.

## How it works

```mermaid
flowchart LR
    A[Audit requested] --> B[Read-only mailbox scan]
    B --> C[Review CSV]
    C --> D[User selects Unsubscribe]
    D --> E[Sanitised dry run]
    E --> F{Exact batch confirmed?}
    F -- No --> C
    F -- Yes --> G[Revalidate current evidence]
    G --> H[Execute eligible one-click items]
    G --> I[Return manual items to user]
    H --> J[Sanitised outcome log]
```

### 1. Audit

Ask the agent:

> Audit my inbox from 1 September through 31 October, Inbox only. Include newsletters and marketing, separate transactional and suspicious messages, and do not unsubscribe from anything.

The skill records the exact scope, follows pagination to an explicit end, verifies timestamps and folders, samples list headers, and produces review-friendly outputs.

### 2. Review

Open `subscriptions.csv` and set each decision to one of:

- `Keep`
- `Unsubscribe`
- `Review`

Operational mail, suspicious senders, and prior unsubscribe actions are reported separately.

### 3. Prepare the execution plan

After reviewing the list, explicitly ask:

> Unsubscribe selected subscriptions.

The executor validates the selected rows and presents a sanitised dry run. It does not reveal recipient-specific unsubscribe URLs or tokens.

### 4. Confirm and execute

The user must confirm the exact automatic batch shown in the dry run. If any selection changes, a new plan and confirmation are required.

Version 1 automates only fully verified [RFC 8058](https://www.rfc-editor.org/rfc/rfc8058.html) one-click unsubscribe requests. Mailto methods are draft-only, preference centres and ordinary footer links require manual handling, and suspicious-message links are never used.

## Outputs

The audit report builder can produce:

- `subscriptions.csv` — the editable review list;
- `operational.csv` — required and transactional streams;
- `suspicious.csv` — messages whose unsubscribe links should not be followed;
- `prior-actions.csv` — previous or pending unsubscribe attempts;
- `other.csv` — uncategorised streams;
- `coverage.json` — method and coverage evidence;
- `summary.md` — a concise, readable summary.

The executor plan builder produces a sanitised JSON plan containing list identity, method type, evidence message reference, automatic eligibility, manual reasons, a batch limit, and a confirmation fingerprint.

## Safety model

Important controls include:

- read-only auditing;
- exact date, timezone, folder, pagination, and deduplication checks;
- no raw unsubscribe targets in reports or plans;
- separate audit and execution triggers;
- explicit final confirmation for the exact batch;
- high-confidence and authenticated-header requirements for automation;
- a default maximum of ten automatic actions and a hard maximum of fifty;
- one attempt per confirmed item, with no blind retries;
- no browser `GET` of one-click endpoints;
- no cookies, browser credentials, or account session attached to RFC 8058 requests;
- fail-closed handling for redirects, authentication challenges, timeouts, and ambiguous results.

See [Safety model](docs/SAFETY.md) for the complete boundary and threat model.

## Requirements

The host must provide appropriate mailbox access. Useful capabilities include:

- listing messages within a specific folder;
- cursor or offset pagination;
- actual received timestamps and stable message IDs;
- actual parent-folder identity or labels;
- read-only header retrieval;
- DKIM validation information for automated one-click execution;
- controlled HTTPS POST support for RFC 8058.

Python 3 is optional. The bundled standard-library scripts provide deterministic report and plan generation when Python is available.

If the host cannot verify a required capability, the skills disclose the gap and stop or fall back to manual review rather than claiming completeness.

## Installation

Install both skill directories separately. Their folder names must remain unchanged.

```text
skills/
├── email-subscription-audit/
└── email-unsubscribe-executor/
```

Common options include:

- Portable workspace installations: copy the folders under `.agents/skills/` when supported.
- Codex: copy them under `.codex/skills/` for repository scope or the configured user skill directory.
- Claude Code: copy them under `.claude/skills/` for project scope or `~/.claude/skills/` for user scope.
- Gemini CLI: use `.agents/skills/`, `.gemini/skills/`, or `gemini skills link`.
- Hosted products: upload each distributable skill ZIP using the product's current custom-skill interface or API.

See [Installation and compatibility](docs/INSTALLATION.md) for commands, verification, and host-specific notes.

## Repository structure

```text
.
├── skills/
│   ├── email-subscription-audit/
│   │   ├── SKILL.md
│   │   ├── assets/
│   │   ├── evals/
│   │   ├── references/
│   │   └── scripts/
│   └── email-unsubscribe-executor/
│       ├── SKILL.md
│       ├── agents/
│       ├── evals/
│       ├── references/
│       └── scripts/
├── docs/
│   ├── INSTALLATION.md
│   └── SAFETY.md
├── CONTRIBUTING.md
├── SECURITY.md
├── CHANGELOG.md
└── LICENSE
```

## Development and tests

The scripts use only the Python standard library. From the repository root:

```text
python skills/email-subscription-audit/scripts/self_test.py
python skills/email-unsubscribe-executor/scripts/self_test.py
```

All fixtures must be synthetic. Never commit real messages, email addresses, mailbox IDs, unsubscribe URLs, cookies, provider tokens, or recipient-specific data.

See [Contributing](CONTRIBUTING.md) before proposing behavioural changes.

## Current limitations

- Completeness depends on the mailbox connector and the messages still present in the requested folder.
- Deleted, moved, archived, or junked messages are outside an Inbox-only audit.
- Header availability and DKIM evidence vary by host.
- Provider identification is evidence-based and can remain unknown.
- Classification may require sampling when one sender operates several streams.
- Automated execution is deliberately narrower than the methods the audit can identify.
- Host-specific invocation and permission controls vary, so the skill instructions also enforce the safety boundary.

## Standards and platform references

- [Agent Skills specification](https://agentskills.io/specification)
- [OpenAI skills documentation](https://developers.openai.com/plugins/concepts/skills)
- [Claude Agent Skills documentation](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- [Gemini CLI Agent Skills documentation](https://geminicli.com/docs/cli/skills/)
- [RFC 8058: One-Click Unsubscribe](https://www.rfc-editor.org/rfc/rfc8058.html)
- [RFC 2369: List command headers](https://www.rfc-editor.org/rfc/rfc2369.html)

## Security

Do not open a public issue containing real mailbox data, private unsubscribe targets, or credentials. See [Security policy](SECURITY.md) for responsible reporting guidance.

## Licence

Apache License 2.0. See [LICENSE](LICENSE).
