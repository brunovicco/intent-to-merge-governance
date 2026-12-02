# Increment 02B final local qualification

**Local functional qualification passed within the tested scope.** The maintainer decision and verified exact-source renewal support F-04 as `REMEDIATED_WITHIN_TESTED_SCOPE`. Automated qualification remains `REVIEW_REQUIRED`. Integration authorization, publication readiness, production readiness and merge authority remain false. [Maintainer decision](MAINTAINER-DECISION.md) · [Status](qualification-status.json)

The clean RC2 remediation baseline `72a4603fb0dabcba91939223a326c8304efa0dde` directly follows checkpoint `4115cb1bb014a9cd04ac8d0c575fe442dddb937d` and frozen RC1 `3498db8c0ccb7dc5a677901de59a90c906ce1a19`. Git verified the two RC2 commits, the frozen RC1 merge and the annotated RC1 tag. The local GPG keyring reported a valid signature by the GitHub key on the RC1 merge with unknown owner trust. Both main references and the peeled tag pointed to frozen RC1. Verified 775 checkpoint paths, 815 baseline paths, 38 tracked remediation checksums and 252 retained checksums across the four original evidence sets. The retained Increment 02 archive contained 869 unique regular members, including all 772 verified original inventory identities. [Execution index](execution-index.json)

## Final results

| Check | Observed result | Exit |
| --- | --- | ---: |
| Focused functional | 142 passed | 0 |
| Exact-source post-renewal | Eight passed | 0 |
| Minimal regression | 486 passed, one expected telemetry skip | 0 |
| Telemetry regression | 487 passed, zero skipped | 0 |
| Check collection, changeset recovery and offline fixture | 19 passed | 0 |
| Historical PAY and integrated compatibility | One PAY and two frozen integrated tests passed | 0 |
| Historical report reproduction | AMGB JSON, HTML and two CSV files and operational JSON and HTML matched the six tracked files byte-for-byte | 0 |
| Offline locked installations and lockfile consistency | Installed maps match the lock for both environments. Lock check resolved eight packages. | 0 |
| Scoped quality | Ruff 0.15.20 checked F821, F822 and F823 across all 30 RC2-changed Python paths. Git whitespace checks passed. | 0 |
| Development inventory and checksums | Verified the parent-based inventory, staged path identities, final evidence checksums and preserved historical evidence | 0 |

The regression suites used separate fresh, offline, locked CPython 3.11.11 environments on arm64 macOS, with package versions verified against `uv.lock`. Telemetry was required in the telemetry run. Focused and historical runs used the retained CPython 3.11.11 interpreter with the exported source. Tests exercised synthetic transports and temporary fixture state. The first telemetry environment comparison exited 1 because the helper only lowercased distribution names. Normalizing underscores to hyphens resolved the metadata spelling difference, and the corrected comparison passed. [Commands, environments, exit codes and output digests](execution-index.json)

## Exact-source renewal

Bandit 1.8.6 freshly scanned `src` and `scripts`. Its exit 1 accompanied 59 findings and zero scanner errors. The prior classifier returned `REVIEW_REQUIRED`, exit 2, with 54 reviewed, five unresolved and five missing anchors. All 98 source identities, including nine replacements and one addition, matched the signed checkpoint, signed remediation baseline and test snapshot. The five renewed diagnostics matched one-to-one by path, rule, severity, confidence and line digest. Existing dispositions, rationales and earlier approval records were verified and preserved. The unchanged classifier against the renewed metadata returned `REVIEWED_LAB_BASELINE`, exit 0, with all 59 reviewed, zero unmatched, zero missing anchors and zero changed source paths. [Applied amendment](applied-source-review-amendment.json) · [Fresh scanner report](fresh-bandit.json)

## Evidence and authority

The tracked inventory uses a delta against the signed parent and records how to reconstruct the final inventory. The evidence index carries portable path aliases and hashes. Exact host-specific command records and raw logs are retained in the worktree's ignored `results/rc2-increment-02b-final-qualification/` directory under a separate hashed manifest. [Inventory](../rc2-distribution/provenance.md#retained-private-records) (artifact `git:docs/rc2-increment-02b-final-qualification/development-inventory.json`) · [Tracked checksums](../rc2-distribution/provenance.md#retained-private-records) (artifact `git:docs/rc2-increment-02b-final-qualification/SHA256SUMS`)

Historical Gitleaks classification remains `REVIEW_REQUIRED`. Restricted checks remain `NOT_RUN`. The original standalone review and probes remain unavailable, with reviewer authorship and independent candidate identity unverified. The evidence retrieval and disclosure issues in the repository assessment require resolution before a first push. [Residual limitations](residual-limitations.md) · [Repository assessment](evidence-repository-assessment.md) · [Completion recommendation](completion-recommendation.md)
