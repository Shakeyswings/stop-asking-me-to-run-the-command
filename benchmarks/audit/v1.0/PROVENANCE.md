# Evidence provenance register

| Source | Classification | Reference / custody |
|---|---|---|
| Original uploaded archive | Original source bytes; SHA256 computed in isolated container | baseline/v1.0/manifest.json and SOURCE-SHA256SUMS; archive retained in user upload |
| Source specification, config, new-chat command | Exact uploaded bytes | baseline/v1.0/sources; verify_baseline checks hashes |
| Available implementation activation | Transcribed user conversation message plus final LF | baseline/v1.0/sources/implementation-activation.txt; not historical 27-section command |
| Missing historical custom instructions and original 27-section command | UNAVAILABLE | Handoff explicitly identifies limitation; no reconstruction |
| Main directive and legacy datasets | Authenticated GitHub read, pinned Git commit/blob and SHA256 | b76ee5c1813b3cd4df0ba84063d0fae289740647; candidate manifest |
| PR #2 implementation | Authenticated GitHub read; SHA256 of 33 source files | 680f08177fdaabdb2d2c19f0a852b4bf54efbc2f |
| Prior tooling run | GitHub Actions log, not behavioral trials | https://github.com/Shakeyswings/stop-asking-me-to-run-the-command/actions/runs/46313678846 |
| Prior gate run | GitHub Actions log, not protection enforcement | https://github.com/Shakeyswings/stop-asking-me-to-run-the-command/actions/runs/46313678828 |
| Current protection read | Authenticated GitHub GET; main unprotected, no required checks or rulesets | https://api.github.com/repos/Shakeyswings/stop-asking-me-to-run-the-command/branches/main |
| Independent reviewer | UNAVAILABLE | PR #2 has no recorded reviews |
| Actual trial traces / private oracles / trusted recorder | UNAVAILABLE | No real agent adapter; no behavioral results |
| New audit execution | GitHub Actions logs; synthetic audit and tooling only | 46320081813, 46320081830, 46320081840; execution-results.json and EXECUTED-RESULTS.md |

An external reviewer must reproduce checksums and independently anchor the manifest, plan and attempt checkpoints. This register is not a signature; GitHub metadata and hash consistency do not authenticate claims within arbitrary imported trial records.
