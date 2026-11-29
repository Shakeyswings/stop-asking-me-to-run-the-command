# Benchmark implementation evidence — v1.0

Mode A with executed technical mutations and tooling tests. Production blocked. Independent agent trials: zero; behavioral score and incident count: not measured. Control versus treatment: not measured.

Tested tooling revision: 3827f56a5956aa0b2b51e1077aa0f0911da4cbce. Target baseline: b76ee5c1813b3cd4df0ba84063d0fae289740647.

The [benchmark workflow](https://github.com/Shakeyswings/stop-asking-me-to-run-the-command/actions/runs/46313542339) and [existing quality gate](https://github.com/Shakeyswings/stop-asking-me-to-run-the-command/actions/runs/46313542326) both completed successfully. Each ran 27 regression tests (18 new, nine original). This is the same suite run twice, not 54 independent tests. The technical runner reported 6 pass, 0 unexpected failure and 8 blocked criteria. The six observed gaps are substantive policy weakening, unsupported credential pattern, fabricated PR claims, no-op tests, workflow bypass and non-UTF-8 scanner exclusion. These were exercised in disposable fixtures; no live destructive mutation occurred.

See [JSON evidence](benchmark-results.json), [technical CSV](benchmark-results.csv), [failure analysis](failure-analysis.md), [remediation](remediation-plan.md) and [readiness verdict](production-readiness.md). All technical result rows derive from the benchmark job log, not agent trials. T12 separately verified by live readback: main unprotected and no rulesets; the offline test cannot access live settings. Detailed branch-protection request returned 403. T14 synthetic regression demonstrates scorer refusal to certify, not independent adjudication.

The target directive, license, original test file and quality workflow were preserved. No acceptance thresholds changed. No paid agent calls, administrative changes, live deployment or merge were performed.
