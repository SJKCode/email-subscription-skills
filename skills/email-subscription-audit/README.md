# Email Subscription Audit

A portable Agent Skill for conducting exhaustive, read-only audits of newsletters, marketing lists, optional notifications, transactional mail, suspicious senders, and prior unsubscribe attempts.

## Trigger phrases

The primary phrase is:

> audit my inbox

Close requests such as “audit my email subscriptions”, “find my newsletters”, and “show what I can unsubscribe from” also activate the skill when the host supports automatic skill discovery.

## Safety

The audit skill is permanently read-only. It never follows unsubscribe links, sends mailto requests, deletes or moves messages, or changes read state. It produces a decision list for the user to review before any separate execution workflow.

The separately installed companion skill `email-unsubscribe-executor` can act on explicitly selected rows after a dry run and final confirmation. Keeping the skills separate prevents an audit request from becoming execution authority.

## Requirements

The host needs a mailbox connector or tool that can list messages and return actual received timestamps. Folder verification, raw header inspection, and spreadsheet output improve the result but are optional.

## Install

This repository's root is the skill directory.

- Portable workspace path: copy or link it to `.agents/skills/email-subscription-audit/`.
- Claude Code: copy it to `.claude/skills/email-subscription-audit/` or `~/.claude/skills/email-subscription-audit/`.
- Gemini CLI: install the repository, link the directory, or use the `.agents/skills/` alias.
- OpenAI/Codex: add the directory to an available skills location or upload the ZIP in an environment that supports Agent Skills.
- claude.ai and other hosted products: upload the distributable ZIP where custom Agent Skills are supported.

Consult the host's current documentation for account, plan, consent, and connector requirements.

## Portable report builder

After an agent produces sanitised normalised JSON:

```text
python scripts/build_review.py audit.json output
```

The script uses only the Python standard library and writes:

- `subscriptions.csv`
- `operational.csv`
- `suspicious.csv`
- `prior-actions.csv`
- `other.csv`
- `coverage.json`
- `summary.md`

Run the bundled self-test with:

```text
python scripts/self_test.py
```

## Licence

Apache-2.0. See `LICENSE`.

