# RC2 distribution provenance

The distribution branch starts at frozen RC1 3498db8c0ccb7dc5a677901de59a90c906ce1a19. Its source and test bytes are drawn from the preserved private checkpoint 4cd288af31c86b5c44134c4d4d74c70ac3b24bb5. The three private RC2 commits remain on the qualification branch. Included work covers 01, 01B.1, 02 and 02B.

The [evidence index](evidence-index.json) records byte identity, availability and original consumers. Use its artifact IDs to look up a referenced item. A controlled entry has a store-relative locator for the repository maintainer. Local readback was verified by SHA-256 and byte count. Off-host access and backup restoration remain unverified. No public locator was verified.

The original Increment 02 maintainer decision remains byte-identical because a source-review amendment binds its digest. Its two historical links resolve by artifact ID through the controlled index. A verifier can materialize verified copies at the original relative paths in a disposable export. Structured decisions and proposals retain their original historical path and digest values.

The root [release inventory](../../release-inventory.json) gives all selected paths and bytes, excluding itself as required by the existing verifier. The detached local receipt binds the final tree, committed index, status and inventory to the signed commit.

## Retained private records

The maintainer holds the two intact 02B checksum sets and original execution and development inventories, supporting logs, the superseded private PR draft, original link-corrected document bytes and local historical artifacts. The controlled index identifies them by path and digest. Original signatures remain on their original Git objects. See the [qualification report](qualification.md) for limitations and gates.

## Historical evidence references

A group lists the original artifact ID, the availability observed at its original location, and the current retrieval class. The machine-readable index preserves every original link occurrence.

### itm-rc2-increment-01-independent-review-01

| Artifact ID | Original location | Current retrieval |
| --- | --- | --- |
| `results/itm-rc2-increment-01-independent-review-01/FINDINGS.md` | Unavailable | unavailable |
| `results/itm-rc2-increment-01-independent-review-01/FUNCTIONAL-IMPLEMENTATION-REVIEW.md` | Unavailable | unavailable |
| `results/itm-rc2-increment-01-independent-review-01/REVIEW-DECISION.md` | Unavailable | unavailable |
| `results/itm-rc2-increment-01-independent-review-01/logs/bandit-full-source.json` | Unavailable | unavailable |

### rc2-increment-01-final-consolidation

| Artifact ID | Original location | Current retrieval |
| --- | --- | --- |
| `results/rc2-increment-01-final-consolidation` | Unavailable | unavailable |
| `results/rc2-increment-01-final-consolidation/focused.log` | Unavailable | unavailable |
| `results/rc2-increment-01-final-consolidation/replay-and-local-journal.json` | Unavailable | unavailable |

### rc2-increment-01-maintainer-decision

| Artifact ID | Original location | Current retrieval |
| --- | --- | --- |
| `results/rc2-increment-01-maintainer-decision/independent-review-02-transcript-excerpt.md` | Unavailable | unavailable |

### rc2-increment-01-post-renewal

| Artifact ID | Original location | Current retrieval |
| --- | --- | --- |
| `results/rc2-increment-01-post-renewal/SHA256SUMS` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/authorized-candidate-verification.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/bandit-final.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/bandit-reconciliation-final.log` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/compilation-final.execution.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/current-source-inventory-final.log` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/development-inventory-final.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/development-inventory-verification-final.log` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/exact-git-diff-summary-final.txt` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/exact-source-assertion-final.execution.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/execution-index.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/focused-exact-git-final.execution.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/focused-final.execution.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/frozen-rc1-inventory.log` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/gitleaks-classification-final.log` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/gitleaks-digest-triage.log` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/gitleaks-directory-final.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/historical-integrated.execution.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/historical-pay.execution.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/lockfile-retry.execution.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/lockfile.execution.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/minimal-final.execution.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/replay-and-study-comparison.log` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/ruff-functional-with-length.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/ruff-functional.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/ruff-qualification-final.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/secret-preflight-final.log` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/static-analysis-comparison.log` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/study-results.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/study-run.execution.json` | Unavailable | unavailable |
| `results/rc2-increment-01-post-renewal/telemetry-final.execution.json` | Unavailable | unavailable |

### rc2-increment-01b1-architecture-checkpointtargz

| Artifact ID | Original location | Current retrieval |
| --- | --- | --- |
| `results/rc2-increment-01b1-architecture-checkpoint.tar.gz` | Present locally | controlled_access |

### rc2-increment-01b1-final-review

| Artifact ID | Original location | Current retrieval |
| --- | --- | --- |
| `results/rc2-increment-01b1-final-review/historical/INCREMENT-01-QUALIFICATION-REPORT.md` | Present locally | controlled_access |
| `results/rc2-increment-01b1-final-review/historical/MAINTAINER-GITLEAKS-DECISION.md` | Present locally | controlled_access |
| `results/rc2-increment-01b1-final-review/historical/baseline-exact-source.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-final-review/historical/checkpoint.json` | Present locally | controlled_access |
| `results/rc2-increment-01b1-final-review/historical/current-exact-source.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-final-review/historical/delta-verification.txt` | Present locally | controlled_access |
| `results/rc2-increment-01b1-final-review/historical/focused.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-final-review/historical/increment-01-development-checkpoint.tar.gz` | Present locally | controlled_access |
| `results/rc2-increment-01b1-final-review/historical/increment-01b1.patch` | Present locally | controlled_access |
| `results/rc2-increment-01b1-final-review/historical/rc2-increment-01b1-qualification-report.md` | Present locally | controlled_access |
| `results/rc2-increment-01b1-final-review/historical/regression.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-final-review/historical/security-regression.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-final-review/review-summary-as-supplied.md` | Present locally | controlled_access |

### rc2-increment-01b1-local-qualification

| Artifact ID | Original location | Current retrieval |
| --- | --- | --- |
| `results/rc2-increment-01b1-local-qualification/SHA256SUMS` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/bandit.execution.json` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/bandit.json` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/candidate-verify.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/capture-audit.execution.json` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/capture-audit.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/classifier-actual.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/compile.execution.json` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/development-inventory.json` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/exact-git-diff-summary.txt` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/exact-source.execution.json` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/exact-source.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/execution-index.json` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/final-inventory.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/historical-byte-comparison.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/historical-gitleaks-evidence.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/historical-integrated.execution.json` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/historical-integrated.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/historical-pay.execution.json` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/historical-pay.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/lockfile.execution.json` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/minimal-full.execution.json` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/minimal-full.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/minimal-setup.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/preserved/rc2-increment-01-bandit-review.json` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/related.execution.json` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/related.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/ruff.execution.json` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/source-reconciliation.json` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/telemetry-environment.log` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/telemetry-full.execution.json` | Present locally | controlled_access |
| `results/rc2-increment-01b1-local-qualification/telemetry-full.log` | Present locally | controlled_access |

### rc2-increment-02

| Artifact ID | Original location | Current retrieval |
| --- | --- | --- |
| `results/rc2-increment-02/SHA256SUMS` | Present locally | controlled_access |
| `results/rc2-increment-02/candidate-inventory.json` | Present locally | controlled_access |
| `results/rc2-increment-02/checkpoint.log` | Present locally | controlled_access |
| `results/rc2-increment-02/exact-git-diff-summary.txt` | Present locally | controlled_access |
| `results/rc2-increment-02/exact-increment-02.patch` | Present locally | controlled_access |
| `results/rc2-increment-02/exact-source.log` | Present locally | controlled_access |
| `results/rc2-increment-02/execution-index.json` | Present locally | controlled_access |
| `results/rc2-increment-02/historical-byte-comparison.log` | Present locally | controlled_access |
| `results/rc2-increment-02/historical-rc1-audit.log` | Present locally | controlled_access |
| `results/rc2-increment-02/historical-source-classifier.log` | Present locally | controlled_access |

### rc2-increment-02-architecture-checkpointtargz

| Artifact ID | Original location | Current retrieval |
| --- | --- | --- |
| `results/rc2-increment-02-architecture-checkpoint.tar.gz` | Present locally | controlled_access |

### rc2-increment-02-final-qualification

| Artifact ID | Original location | Current retrieval |
| --- | --- | --- |
| `results/rc2-increment-02-final-qualification/SHA256SUMS` | Present locally | controlled_access |
| `results/rc2-increment-02-final-qualification/candidate-verification.log` | Present locally | controlled_access |
| `results/rc2-increment-02-final-qualification/development-inventory.json` | Present locally | controlled_access |
| `results/rc2-increment-02-final-qualification/exact-git-diff-summary.txt` | Present locally | controlled_access |
| `results/rc2-increment-02-final-qualification/exact-maintainer-qualification.patch` | Present locally | controlled_access |
| `results/rc2-increment-02-final-qualification/execution-index.json` | Present locally | controlled_access |
| `results/rc2-increment-02-final-qualification/focused.log` | Present locally | controlled_access |
| `results/rc2-increment-02-final-qualification/fresh-bandit-active-classifier.log` | Present locally | controlled_access |
| `results/rc2-increment-02-final-qualification/fresh-bandit-final-classifier.log` | Present locally | controlled_access |
| `results/rc2-increment-02-final-qualification/fresh-bandit.execution.json` | Present locally | controlled_access |
| `results/rc2-increment-02-final-qualification/fresh-bandit.json` | Present locally | controlled_access |
| `results/rc2-increment-02-final-qualification/historical-byte-comparison.log` | Present locally | controlled_access |
| `results/rc2-increment-02-final-qualification/historical-source-classifier.log` | Present locally | controlled_access |
| `results/rc2-increment-02-final-qualification/proposed-source-verification.log` | Present locally | controlled_access |

### rc2-increment-02b

| Artifact ID | Original location | Current retrieval |
| --- | --- | --- |
| `results/rc2-increment-02b/SHA256SUMS` | Present locally | controlled_access |
| `results/rc2-increment-02b/candidate-delta.json` | Present locally | controlled_access |
| `results/rc2-increment-02b/exact-source.log` | Present locally | controlled_access |
| `results/rc2-increment-02b/focused.log` | Present locally | controlled_access |
| `results/rc2-increment-02b/historical-byte-comparison.log` | Present locally | controlled_access |
| `results/rc2-increment-02b/historical-integrated.log` | Present locally | controlled_access |
| `results/rc2-increment-02b/historical-pay.log` | Present locally | controlled_access |
| `results/rc2-increment-02b/minimal-environment.json` | Present locally | controlled_access |
| `results/rc2-increment-02b/minimal.log` | Present locally | controlled_access |
| `results/rc2-increment-02b/qualification-fixture.log` | Present locally | controlled_access |
| `results/rc2-increment-02b/telemetry-environment.json` | Present locally | controlled_access |
| `results/rc2-increment-02b/telemetry.log` | Present locally | controlled_access |
