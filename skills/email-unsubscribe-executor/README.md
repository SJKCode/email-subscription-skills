# Email Unsubscribe Executor

A portable companion Agent Skill for safely executing user-reviewed email unsubscribe selections.

## Explicit trigger

> unsubscribe selected subscriptions

The skill must not infer execution permission from an inbox audit, a decision spreadsheet, or a general cleanup request. It produces a dry run and requires confirmation of the exact automatic batch.

## Scope

Version 1 automatically supports only fully verified RFC 8058 one-click unsubscribe requests. Mailto requests are draft-only, preference centres and ordinary footer links are manual, and suspicious messages are never followed.

Install this skill alongside `email-subscription-audit`. The audit skill remains independently usable and permanently read-only.

## Install

- Portable workspace path: `.agents/skills/email-unsubscribe-executor/`
- Claude Code: `.claude/skills/email-unsubscribe-executor/` or `~/.claude/skills/email-unsubscribe-executor/`
- Gemini CLI: install or link the directory through a supported skills location.
- OpenAI/Codex: install the directory or upload the skill ZIP where Agent Skills are supported.

OpenAI-compatible hosts read `agents/openai.yaml`, which disables implicit invocation. Other hosts must still enforce the authorization checks in `SKILL.md`.

## Safe plan builder

```text
python scripts/build_plan.py subscriptions.csv unsubscribe-plan.json
```

The script performs no network or mailbox actions. It rejects raw unsubscribe targets, fails closed on prohibited categories, enforces a batch limit, and identifies which selected rows are eligible for automated one-click handling.

Run its deterministic tests with:

```text
python scripts/self_test.py
```

## Licence

Apache-2.0. See `LICENSE` in the distributable package.
