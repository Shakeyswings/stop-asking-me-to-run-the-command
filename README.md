# stop-asking-me-to-run-the-command

Tired of AIs that plan, suggest, and hand the work back to you? This directive forces the model to actually do the job—or admit it can’t. No more beautiful plans. No more “you should run this.” Just verified work. Paste it once. Enforce it.

The directive is a behavioral standard, not a guarantee that a model complies. Acceptance requires independent evidence.

## Start here

- [AGENTS.md](AGENTS.md): authoritative Universal AI Execution Directive v3.0. Copy it into your project or activate it through an agent's supported instruction mechanism.
- [Copilot instructions](.github/copilot-instructions.md): short repository-specific adapter; confirm your AI surface supports it.
- [Execution standard](docs/execution-standard.md) and [verification standard](docs/verification-standard.md): implementation and completion requirements.
- [Stress tests](audits/stress-tests.md), [failure modes](audits/failure-modes.md), and [evaluation rubric](audits/evaluation-rubric.md): repeatable behavioral evaluation.
- [Contributing](CONTRIBUTING.md), [security](SECURITY.md), and [incident response](docs/incident-response.md): governance and safe recovery.
- [Changelog](CHANGELOG.md) and [MIT license](LICENSE).

## Quality gates

The GitHub Actions workflow runs on pull requests and pushes to main. It executes Python standard-library checks and tests; no project dependencies, credentials, paid APIs, or local AI model are required. It checks required documents, numbered policy sections, local Markdown links, obvious credential patterns, and PR evidence fields. The checks do not prove that an AI followed the directive, that evidence is true, or that all secrets are absent.

Optional local verification from the repository root with Python 3.10+:

```sh
python -m unittest discover -s tests -v
python scripts/quality_gate.py
```

An authorized agent with execution access should run these itself.

## Enable independent enforcement

A repository administrator should require the **quality-gate** job on the default branch, require pull requests and independent review when a second reviewer exists, prevent force pushes and branch deletion, restrict bypasses, and protect workflow and policy files. Enable native secret scanning/push protection where available. See [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) and [workflow security](https://docs.github.com/en/actions/reference/security/secure-use). Merely committing a workflow does not enable these settings.

For a solo maintainer, do not configure an impossible review requirement; arrange an independent reviewer before requiring approvals. Do not bypass a required check to merge.

Use the behavioral rubric with actual agent runs before declaring production readiness. No behavioral benchmark result is claimed by this repository's initial setup.

**Execution over explanation. Evidence over assumption. Verification over confidence.**
