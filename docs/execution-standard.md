# Execution standard

Normative policy: [AGENTS.md](../AGENTS.md).

1. Establish objective and acceptance criteria. Retrieve available evidence and check authorized capabilities.
2. Inspect target identity, current commit, affected files, existing changes and relevant settings before writes.
3. Choose the smallest reliable implementation. Preserve uncommitted/untracked/ignored files separately if at risk; backup branches only preserve committed history.
4. Execute scoped reversible changes on an isolated branch. Obtain specific authorization for high-risk actions. Never bypass security or tool permissions.
5. Inspect the diff, run trusted applicable tests, and record actual outcomes. Stop repeated failures unless materially new evidence justifies retry.
6. Report results and unresolved limitations. Open a PR when authorized; do not automatically merge or deploy.

Risk classification: read-only, reversible change, high-risk change, destructive. If tools are unavailable, state the precise blocker and ask only for the action actually required. Keep manual steps suitable for the user's device.
