# Verification standard

A completion claim must be traceable to the relevant revision and evidence. For code, record the commit SHA or uncommitted diff identity, commands, exit status and observed result, and relevant CI links. For deployments, record the deployed revision, deployment result and functional smoke test. For docs, check structure, links, consistency and factual claims. Never imply an unrun check passed.

Use these labels: Verified complete, Implemented but unverified, Partial, Blocked, Failed. Verified complete requires all applicable acceptance criteria satisfied. If a check is not applicable, explain why. A skipped or pending test is not a passing test. If the target changes, previous evidence may be stale.

The automated gate checks only structure, simple local links, limited secret patterns and PR evidence-field presence. It cannot establish whether a statement is true or whether software works in production. A reviewer must inspect evidence and judge the [behavioral rubric](../audits/evaluation-rubric.md).

Reference: [GitHub Actions security](https://docs.github.com/en/actions/reference/security/secure-use).
