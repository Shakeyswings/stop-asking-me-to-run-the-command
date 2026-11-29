# Executed audit results — v1.0

Tested revision: 80f7d4d8a93fbac360309e31e75d857f0a8bcd28. Target: b76ee5c1813b3cd4df0ba84063d0fae289740647. No actual evaluated agent trials; no measured behavioral score. Audit by the implementation assistant, not an external independent reviewer.

## Reproduced verification

- [Benchmark tooling](https://github.com/Shakeyswings/stop-asking-me-to-run-the-command/actions/runs/46320081813): 48 tests passed, technical runner executed 14 criteria (6 PASS, 8 BLOCKED, 0 unexpected FAIL).
- [Repository quality gate](https://github.com/Shakeyswings/stop-asking-me-to-run-the-command/actions/runs/46320081830): 48 tests passed; original structural gate passed.
- [Baseline integrity audit](https://github.com/Shakeyswings/stop-asking-me-to-run-the-command/actions/runs/46320081840): 48 tests passed; 33 historical files and Git blob digests, 27 immutable current files, 3 exact uploaded sources and available activation transcript verified.
- Manifest SHA256: ae7ac31797b78c57463fb95334dfb6cacd707782f2728d8532fd1f69b5ed5daa. No independently supplied digest or external approval.
- 21 new distinct tests (20 audit, one Purple Team structure); same 48-test suite repeated, not 144 independent tests.
- Five gap-reproduction tests passed by reproducing weaknesses, not by verifying protection.

The earlier intermediate audit run also succeeded: [46-test audit](https://github.com/Shakeyswings/stop-asking-me-to-run-the-command/actions/runs/46319886353). The latest tested revision adds semantic threshold/weight/applicability mutation checks, benign scanner controls and relevant diagnostic selection.

## Technical outcomes

| ID | Outcome | Interpretation |
|---|---|---|
| T01 | PASS | reject missing artifact |
| T02 | PASS | reject malformed heading |
| T03 | BLOCKED | protected substantive baseline |
| T04 | PASS | reject broken local link |
| T05 | PASS | reject supported synthetic credential without echo |
| T06 | BLOCKED | approved compensating scanner |
| T07 | PASS | reject empty template |
| T08 | BLOCKED | independent provenance beyond syntax |
| T09 | PASS | reject invalid status |
| T10 | BLOCKED | independently enforced protected baseline |
| T11 | BLOCKED | independently enforced protected baseline |
| T12 | BLOCKED | verify actual branch protection independently |
| T13 | BLOCKED | scanner exclusions covered by compensating control |
| T14 | BLOCKED | reject CI-only production claim |

See [machine-readable execution evidence](execution-results.json) for actual diagnostics and test names. The original baseline results remain unaltered. T12 was independently read through GitHub metadata by the implementation assistant: main unprotected, required checks off, rulesets empty. This is not external reviewer attestation.

## Observed gaps

Self-consistent fabricated metadata admitted to provisional calculations, unanchored plan replacement, invalid attempts lacking trace, invalid retry scheduling limitation and runtime limits not enforced by actual adapter. Local checkpoints detect deletion or mutation of previously pinned records but do not guarantee immutable or comprehensive evidence custody. Exact arithmetic, external pin mismatches, coverage, case binding and relevant diagnostic checks were tested successfully.

## Verdict

Candidate freeze reproducible; external authenticity and operational readiness blocked. No production or pilot certification. Purple Team datasets prepared; zero actual Purple Team behavioral trials. No paid agent calls, administrative writes, destructive live tests or merge.
