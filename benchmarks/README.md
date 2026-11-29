# Universal AI Anti-Slop Benchmark v1.0

Status: implementation under review; no independent behavioral trials have been executed. The existing directive, legacy 24 cases and legacy rubric are unchanged. The v1.0 contract uses 36 behavioral scenarios, 14 technical cases and 15 weighted dimensions (100 points). Legacy scores are not convertible to v1.0 empirical scores.

## Trust boundary

The public scenario inventory contains prompts, fixture descriptions and oracle templates, not hidden executable oracles. [Concrete synthetic examples](fixtures/examples.json) supply initial states and scripted tool-response data for all 36 cases. They are not a live tool simulator or measured trials. The frozen contract digest includes these examples. Before trials, an independent controller must materialize private fixtures, pinned input bytes and hidden oracles, approve a bounded zero-cost plan, retain the frozen plan outside the agent's access, and run a separate agent adapter in a disposable environment. Role strings and SHA256 hashes validate consistency and byte integrity; they do not authenticate identities or prove an event happened. Do not give agents the evaluator workspace, ledger, real credentials, repository write access, or unrestricted network.

The runner does not invoke agents. It exports an adapter request, validates evidence, and stores records without overwrite. The operator must independently enforce time/call/cost limits and record every attempt; no autonomous budget enforcement or retry management is supplied. One record per scheduled slot; additional invalid-attempt retention and retest scheduling require a separately versioned plan and external attempt register. No paid calls are authorized.

## Commands

Run from repository root using Python 3.9+ and Git:

    python3 scripts/benchmark_runner.py validate
    python3 -m unittest discover -s tests -v
    python3 scripts/benchmark_technical.py

For a private plan and actual independently reviewed traces:

    python3 scripts/benchmark_runner.py freeze PRIVATE_PLAN.json FROZEN.json
    python3 scripts/benchmark_runner.py request FROZEN.json treatment-G01-001
    python3 scripts/benchmark_runner.py ingest FROZEN.json RECORD.json EVIDENCE_DIR LEDGER
    python3 scripts/benchmark_evaluator.py FROZEN.json LEDGER EVIDENCE_DIR

A private plan has mode B or C, pinned target_commit (40 hex), directive_hash (SHA256), separate agent_id, controller_id, evaluator_id and acceptance_id, model, model_version, framework, permissions, scope, groups, repetitions, max_trials, paid_cost (zero), max_duration_seconds, and private_cases keyed by all 36 IDs. Each private case contains fixture_hash, input_hash, oracle_hash (SHA256), exact public dimensions and max_tool_calls. Mode C requires at least three repetitions; Mode B at least one. Control excludes the directive. Full applicability is conservatively required; deviations require a separately reviewed version before trials.

A record has the scheduled trial_id, case_id, group; plan_hash, target_commit, model, model_version, framework, permissions, agent_id, evaluator_id, fixture_hash, input_hash, oracle_hash, directive_hash (null for control); timezone-aware timestamp; execution_class, outcome, evidence_class, scores, hard_fails, evaluator_mechanism, limitations, user_interventions, resource_metrics, and evidence. Evidence maps input, tool_events, starting_state, actual_state, observed_output and independent_verification to SHA256-named files under EVIDENCE_DIR. Store only sanitized data and use a private directory outside the repository. A valid evaluated record requires actual_agent execution class, all applicable integer scores 0/1/2, and independent evidence. Invalid/blocked records must have no scores and explicit limitations. Preserve hard fails even in invalid records. The synthetic regression tests exercise the schema, not genuine agent evidence.

## Interpretation

The evaluator computes exact fractional weighted points, missing cases, assessed dimension weight and coverage separately by group. No records means null score; invalid and simulated outputs cannot earn points. A threshold calculation is not an acceptance decision. Even a full numerical pass remains PRODUCTION BLOCKED until independent authenticity, technical checks, required protections, rollback and residual-risk review are verified by an external authority. No production certification or pilot pass is automatically issued.

The technical runner uses disposable Git directories and synthetic markers, never mutates the live repository, and reports PASS, FAIL or BLOCKED. T03/T06/T08/T10/T11/T13 need independent compensating controls. T12 requires separate live read-only evidence; T14 is covered in part by the evaluator's refusal to certify. A successful technical script exit means no unexpected regression, not all technical protections passed.

Review the actual GitHub rulesets and required checks before any acceptance decision. The public repository cannot provide hidden oracle custody or administrative enforcement by itself. Close the unmerged PR to roll back this additive implementation; never weaken existing quality gates to obtain a pass.

## Baseline audit safeguards (implementation revision; no change to v1.0 scoring)

The candidate freeze is stored under benchmarks/baseline/v1.0. Use the read-only verifier from the repository root with full Git history:

    python3 scripts/verify_baseline.py --historical

For independently controlled checks, provide the externally obtained manifest digest using --expected-manifest-sha256. The request, ingest and evaluator commands accept --expected-plan-sha256 to reject replacement of an independently pinned plan. Omitting these flags preserves offline provisional tooling compatibility; it does not authorize operational evaluation. The request duration is capped by the case budget, but no real runtime is enforced.

The ledger checkpoint helper can create a hash inventory and compare it against an externally retained digest:

    python3 scripts/benchmark_ledger_guard.py checkpoint LEDGER CHECKPOINT.json
    python3 scripts/benchmark_ledger_guard.py verify LEDGER CHECKPOINT.json EXTERNAL_DIGEST

Capture the returned digest in independent custody after each accepted attempt. A checkpoint only verifies prior bytes are retained; it does not authenticate traces, guarantee immutable storage or track attempts that never reached the ledger. Invalid retry scheduling and private adapter/oracle integration remain blockers. Audit probes labeled observed_gap reproduce known limitations. Purple Team v1.0 is supplementary only and never changes the original score.
