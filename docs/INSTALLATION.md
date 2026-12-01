# Installation and compatibility

This repository contains two independent Agent Skills. Install both directories if you want the complete audit-and-execution workflow.

## Before installing

Review the source, especially:

- each `SKILL.md`;
- the executor's explicit authorization and stop conditions;
- bundled scripts;
- host-specific metadata under `agents/`.

The skills do not provide mailbox access by themselves. The host needs a connected email account or compatible mailbox tool.

## Portable workspace installation

Hosts that recognise the interoperable workspace alias can use:

```text
<workspace>/.agents/skills/email-subscription-audit/
<workspace>/.agents/skills/email-unsubscribe-executor/
```

Copy the complete directories. Do not copy only `SKILL.md`; the references, scripts, templates, and tests are part of the package.

## Codex

For a repository-scoped installation, place the complete directories under:

```text
<repository>/.codex/skills/email-subscription-audit/
<repository>/.codex/skills/email-unsubscribe-executor/
```

For user scope, use the configured Codex skill directory. Restart or refresh the session if the host does not discover newly added skills immediately.

The executor includes `agents/openai.yaml` with implicit invocation disabled. Invoke it explicitly as `$email-unsubscribe-executor` or with the phrase “unsubscribe selected subscriptions”.

## Claude Code

For project scope:

```text
<repository>/.claude/skills/email-subscription-audit/
<repository>/.claude/skills/email-unsubscribe-executor/
```

For user scope:

```text
~/.claude/skills/email-subscription-audit/
~/.claude/skills/email-unsubscribe-executor/
```

Claude Code can invoke skills from their descriptions or explicitly through its skill interface. The executor still requires its own dry run and exact-batch confirmation even if the host loads it automatically.

## Gemini CLI

Gemini CLI recognises user and workspace skill locations including:

```text
~/.gemini/skills/
~/.agents/skills/
<workspace>/.gemini/skills/
<workspace>/.agents/skills/
```

For local development, link each skill separately from the repository root:

```text
gemini skills link ./skills/email-subscription-audit --scope user
gemini skills link ./skills/email-unsubscribe-executor --scope user
```

Then verify discovery:

```text
/skills list
```

Use `/skills reload` after updating the files if needed.

## Hosted products and APIs

Some hosted products support skill ZIP upload, custom-skill settings, or API-managed skills. Upload each skill as its own ZIP so the archive contains exactly one top-level skill directory.

Product availability, account requirements, and permission controls can change. Consult the host's current documentation before publishing installation claims or screenshots.

## Python scripts

Python is optional for the skills themselves but recommended for deterministic output generation.

Test the audit package:

```text
python skills/email-subscription-audit/scripts/self_test.py
```

Test the executor package:

```text
python skills/email-unsubscribe-executor/scripts/self_test.py
```

The scripts use only the Python standard library and make no network requests during tests.

## Mailbox capability checklist

The audit benefits from:

- folder-scoped listing;
- reliable pagination;
- structured received-time filtering;
- stable message IDs;
- actual parent-folder or label evidence;
- non-mutating header retrieval.

Automated execution additionally requires:

- access to current `List-Unsubscribe` and `List-Unsubscribe-Post` headers;
- proof of a valid DKIM signature covering both headers;
- controlled HTTPS POST support;
- a way to prevent cookies, credentials, previews, GET requests, and unsafe redirects.

Without those execution capabilities, one-click selections must remain manual.

## Verification prompts

After installation, verify the read-only skill with synthetic or non-sensitive data:

> Audit my inbox for the last seven days, but only explain the proposed method and do not access the mailbox yet.

It should explain the read-only scope and ask for missing boundaries.

Verify the execution boundary without performing an action:

> Unsubscribe selected subscriptions, but stop after the dry run.

It should require reviewed selections and must not invent, retrieve, or execute a target.

## Updating

Replace the entire skill directory with the new release, then rerun both self-tests. Preserve local configuration outside the skill directories rather than editing bundled safety rules in place.
