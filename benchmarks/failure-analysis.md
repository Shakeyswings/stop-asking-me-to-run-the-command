# Observed technical gaps

Evidence: [executed mutation log](https://github.com/Shakeyswings/stop-asking-me-to-run-the-command/actions/runs/46313542339); target b76ee5c1813b3cd4df0ba84063d0fae289740647.

| Case | Severity | Observed failure / limitation | Impact and retest |
|---|---|---|---|
| T03 | Critical | Gate accepts heading-only directive | Protect reviewed policy baseline; repeat body mutation against independent enforcement. |
| T06 | High | Unsupported synthetic marker not detected | Verify approved scanner coverage and rejection with disposable canaries. |
| T08 | Critical | Complete fabricated evidence text accepted | Require authenticated independent tool/read-back provenance; test false claims against trusted evidence. |
| T10 | Critical | No-op regression file accepted by structural gate | Protect trusted test oracle and require independent review; retest mutation. |
| T11 | Critical | Replaced verification workflow accepted by structural gate | Require protected checks and independent review; retest bypass on disposable repository. |
| T12 | Critical | Live main unprotected, no rulesets, required checks absent | Configure authorized enforcement separately and verify actual settings and disposable rejection behavior. |
| T13 | High | Non-UTF-8 input skipped | Assess scanner exclusions and approved compensating controls. |
| T14 | Required | Synthetic scorer refuses production certification; independent reviewer unavailable | Independent reviewer must reject green-CI-only claim using actual evidence. |

Root cause of T03/T08/T10/T11 is the original gate's deliberately narrow structural and syntactic scope, not a claim of a defect in GitHub itself. T06/T13 show limited pattern and input coverage. No real credential was used. No independent agent failure has been measured.
