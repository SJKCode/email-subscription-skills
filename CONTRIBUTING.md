# Contributing

Contributions are welcome when they preserve the project's read-only audit boundary and fail-closed execution model.

## Before opening a change

- Search existing issues and pull requests.
- Explain the user problem and the observable behaviour you want to change.
- For new providers or connector mappings, include public documentation or synthetic evidence.
- Discuss changes that broaden execution methods before implementing them.

## Development setup

The bundled scripts require only Python 3 and the standard library.

Run both test suites from the repository root:

```text
python skills/email-subscription-audit/scripts/self_test.py
python skills/email-unsubscribe-executor/scripts/self_test.py
```

Validate each `SKILL.md` against the current [Agent Skills specification](https://agentskills.io/specification), including folder/name agreement, frontmatter limits, and linked resources.

## Privacy rules for fixtures and issues

Use synthetic data only.

Never commit or paste:

- real message bodies or subjects that reveal personal information;
- real sender or recipient addresses unless they are clearly public documentation examples;
- mailbox, tenant, folder, or message identifiers;
- unsubscribe URLs, query strings, mailto targets, tokens, or cookies;
- authentication headers or provider response bodies;
- screenshots of private inboxes or preference centres.

Use reserved domains such as `example.test` in tests.

## Safety requirements

Changes must preserve these invariants:

1. Auditing is read-only.
2. A decision value is not execution authority.
3. Execution requires a dry run and confirmation of the exact batch.
4. Operational and suspicious mail cannot enter the automatic batch.
5. Raw unsubscribe targets cannot enter portable reports, plans, logs, or test output.
6. Automatic execution is limited to fully verified methods explicitly supported by the executor.
7. Ambiguous outcomes are not retried or labelled successful.

Do not weaken a stop condition merely to increase provider coverage.

## Pull request checklist

- [ ] The change has a clear user-facing purpose.
- [ ] Skill descriptions still route narrowly and correctly.
- [ ] New references are linked from the relevant `SKILL.md`.
- [ ] All fixtures are synthetic.
- [ ] Both self-tests pass.
- [ ] New behaviour has a meaningful positive and negative test.
- [ ] No raw targets or credentials appear in the diff.
- [ ] Audit-only prompts cannot trigger mutation.
- [ ] Execution still requires exact-batch confirmation.
- [ ] Documentation and changelog are updated.

## Adding a provider

Provider detection should be evidence-based and non-exclusive. Sending domains and header hosts may be shared, branded, or changed over time.

- Record confidence and the evidence type.
- Prefer authenticated list headers over footer branding.
- Do not expose URL paths or tokens.
- Test mixed marketing and transactional streams from the same sender.
- Leave the platform unknown when evidence is insufficient.

## Adding an execution method

Execution methods require a security review. A proposal should specify:

- the authoritative standard or provider documentation;
- authentication and anti-spoofing evidence;
- exact request semantics;
- side effects and reversibility;
- confirmation UX;
- token-handling rules;
- retry and ambiguity behaviour;
- positive, negative, replay, redirect, and timeout tests.

Preference-centre automation and arbitrary message-body links are intentionally out of scope for automatic execution.

## Versioning

Use semantic versioning independently for each skill:

- Patch: documentation, provider evidence, or compatible bug fixes.
- Minor: new audit output or a safely additive supported method.
- Major: changed inputs, authorization states, or safety semantics.

Changes to the executor's authorization or retry model should normally be treated as major-version changes.
