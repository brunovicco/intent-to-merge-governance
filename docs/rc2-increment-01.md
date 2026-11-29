# RC2 Increment 01 checkpoint

The maintainer accepted RC2 Increment 01 Candidate 02 with explicit residual limitations. The exact-source review was renewed for RC2 development and the local acceptance gate remains open for one Gitleaks disposition. Integration remains a separate maintainer decision. [Maintainer decision](rc2-increment-01-qualification/MAINTAINER-DECISION.md) · [Completion recommendation](rc2-increment-01-qualification/completion-recommendation.md)

Candidate 01 was independently reviewed over frozen RC1 commit `3498db8c0ccb7dc5a677901de59a90c906ce1a19`. The independent review recommended **ACCEPT WITH REQUIRED CONDITIONS**, scored it 3.65/5 and reported no critical or high findings. The Candidate 02 follow-up verified the successor worktree and patch. [Historical consolidation](rc2-increment-01-final-consolidation.md) · [Final candidate source verification](rc2-increment-01-qualification/source-qualification.md)

## Evidence qualification

The current PAY-104 runner, the exact-Git verifier and the integrated fixture verifier use the same bounded application transport. The worker exercises normal package import and module launch in distinct processes and checks that module resolution points to the declared source. The host compares named cases, per-case operation counts, typed values, exceptions and required state. Exact-object PAY-104 reads the selected commit's Python files under `app/` from regular Git blobs. The integrated AUTH-201 lab continues to accept its documented single-file tree. Source-only fixture runs and mutations are labelled synthetic.

The evidence binds the specification, plan, oracle and worker, the executor configuration, the required contexts and exact source bytes. Git-backed evidence includes the commit, tree and source path. Missing cases or operations in otherwise usable observations produce `INCOMPLETE`. Invalid output and failed execution produce `INCONCLUSIVE`. Wrong business outcomes, contradictory results and a confirmed missing declared function produce `INADMISSIBLE` when collection succeeds. Contradictory coverage cannot qualify. The existing PAY-104 differential checks also require matching reference observations. See the [fixture contract](rc2-application-fixture-contract.md) and [architecture decision](adr/0001-behavioral-evidence-admissibility.md).

Historical PAY evidence replays under `historical-v1` or `historical-rc1`. Integrated v1 replay requires explicit profile selection in the CLI and library. The CLI prints the profile option when it detects the omission. The current verification path requires the application evidence profile. See the [replay command](rc5-runbook.md#evidence-and-lifecycle).

## Qualification

The reviewed Candidate 01 figures below were reproduced by the independent reviewer on CPython 3.11.11. The historical Python 3.14.3 RC1 baseline remains 427 telemetry passes and 426 minimal passes with one expected skip.

| Reviewed Candidate 01 suite | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| Focused application and exact-Git regressions | 29 | 0 | 0 |
| Minimal | 446 | 1 | 1 |
| Telemetry enabled | 447 | 1 | 0 |

Both Candidate 01 full suites exited 1. Their sole failure was `test_final_release.FinalReleaseTests.test_exact_baseline`. The frozen review returns `REVIEW_REQUIRED` on changed source. The same assertion passed on the frozen export with Python 3.11.11.

The Candidate 01 evidence records byte-for-byte matches for four AMGB and two operational reports. Historical RC.3 replay reproduced the three category counts. Frozen PAY-104 and integrated v1 evidence passed explicit historical replay.

### Pre-renewal Candidate 02 results

The final candidate rerun used CPython 3.11.11 on macOS 27.2.1 arm64. The minimal suite used the existing offline environment created from the lockfile. The telemetry suite used the existing environment with the locked telemetry dependencies.

| Successor suite | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| Focused application and exact-Git regressions | 32 | 0 | 0 |
| Minimal | 449 | 1 | 1 |
| Telemetry enabled | 450 | 1 | 0 |

Both successor full suites ran 451 tests and exited 1 at the same exact-source assertion. The minimal skip was the optional telemetry test. The focused total comprises 23 application tests and nine exact-Git tests. Explicit archived v1 replay and default current v2 replay verified their respective receipts. Each replay returned a `BLOCK` decision with merge authority false.

**F-NEW-05 addressed.** The superseded 23 focused, 440 minimal and 441 telemetry passes described an earlier checkpoint. The Candidate 01 table records the independent rerun, and the successor table records the final candidate. Historical reports are preserved.

The successor's v2 replication matched all 11 fixed expectations derived from v1. P0 through P3 accepted 10, 6, 5 and 3 configurations. All three safe configurations were accepted at every stage. Requiring both contexts blocked the one context-dependent API defect and the synthetic switches blocked the two governance-only configurations. The study has zero held-out cases. See the [v1 artifact history](rc2-increment-01-study.md) and [v2 protocol](rc2-increment-01-study-v2.md).

The independent reviewer completed locked dependency installs for Candidate 01 after the original packaging run recorded a download block. Successor regression environments use locked runtime versions. Formal Docker and Compose qualification, Candidate 02 Docker parity, live agents, remote operations, CI qualification, and AV-90, AV-91 and both AV-92 cases remain `NOT_RUN`. The post-renewal scoped scans are recorded below.

## Backend lifecycle

The reviewer observed a local timeout and Docker success when a child kept an output pipe open after its worker exited. The successor's benign local regressions cover a sleeping worker and a child retaining a capture pipe. Both produce `timeout` and `INCONCLUSIVE`. The difference follows the process-group and container lifecycle boundaries documented in the [fixture contract](rc2-application-fixture-contract.md). A fixture that relies on a child outliving its worker is outside cross-backend qualification. Docker parity remains unestablished.

## Post-renewal qualification

The focused functional suites passed 32 tests. The minimal suite passed 451 with the documented optional telemetry skip. The telemetry suite passed 452 with no skips. Historical replay remained compatible and the functional study reproduced 11 of 11 curated configurations with zero held-out cases. [Fresh regression evidence](rc2-increment-01-qualification/post-renewal-regression.md)

The approved amendment renewed 23 active records across five files and bound 14 reviewed Python paths. It includes three manually reviewed anchors and six additional file-level reviews. B102 is the sole new diagnostic relative to RC1 and remains an accepted experimental limitation. The final Bandit scan matched all 59 active findings. A separate Gitleaks directory scan flagged a SHA-256 source inventory value, which was verified and awaits an explicit disposition. The development inventory passed, and the frozen RC1 Bandit records and release inventory were preserved. [Source qualification](rc2-increment-01-qualification/source-qualification.md) · [Static reconciliation](rc2-increment-01-qualification/static-analysis-reconciliation.md) · [Development inventory](rc2-increment-01-qualification/development-inventory.md)

F-01 remains `PARTIALLY_REMEDIATED`. F-02 remains `REMEDIATED_WITHIN_TESTED_SCOPE`. [Finding matrix](rc2-increment-01-qualification/finding-to-remediation.md) · [Residual limitations](rc2-increment-01-qualification/residual-limitations.md)

`integration_authorized: false` · `publication_ready: false` · `production_ready: false` · `merge_authority: false`
