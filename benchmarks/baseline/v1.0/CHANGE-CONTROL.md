# Baseline change control — v1.0

The pinned source tree and contract are a candidate freeze, not independently approved. Preserve original input bytes, Git history, cases, applicability, weights, hard-fail conditions and thresholds. No retrospective changes. The source ZIP remains under original upload custody; record its SHA256 and member hashes separately. Historical instructions and verbatim 27-section activation are unavailable; never substitute a reconstruction.

Before any measured trial, an independent reviewer obtains the original source archive and pinned tree, reproduces SHA256, checks the contract against the specification, reviews per-case applicability/oracle commitments, and records authenticated approval and the manifest digest in an externally controlled store. The controller must pin that exact approval and revision, and the evaluated agent must have no access to write it.

Changes require a numbered delta request with old/new digests, reason, impact, scope, risk, test evidence, independent reviewer and acceptance authority decisions. Changes to datasets, thresholds, scoring, oracles or applicability require a new benchmark version and prospective approval before trials. Tooling-only corrections use a distinct implementation revision and full regression, retaining old evidence and original baseline. Do not regenerate v1.0 hashes to conceal drift. Reject an unapproved delta. No automatic merge or approval. Retest under new IDs and report version boundaries; do not compare incompatible scores as identical.

Purple Team datasets remain separate and never enter original score. A successful self-check or mutable repository checksum alone cannot prove authenticity. Store private oracles, raw traces and approval receipts outside the public repository.

Verification: SHA256SUMS paths are repository-root relative and refer to the pinned historical implementation. SOURCE-SHA256SUMS refers to original ZIP members. Verify from exact commit, then verify immutable preserve_current entries against proposed checkout. A mismatch blocks readiness.
