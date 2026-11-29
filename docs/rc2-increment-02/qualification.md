# RC2 Increment 02 local qualification

ADR 0003 was accepted for F-05. The candidate separates current decision evaluation from profile-aware replay. Local functional and historical compatibility checks passed. Exact-source review and overall automated qualification remain **`REVIEW_REQUIRED`**. [Accepted ADR](../adr/0003-decision-authority-boundary.md) · [Decision contracts](../rc2-decision-contracts.md) · [Traceability matrix](traceability.md) · [Status record](qualification-status.json)

## Checkpoint and candidate

Before editing, the branch and frozen RC1 HEAD matched the requested baseline. The index diff was empty. All 756 checkpoint paths matched by bytes and mode, all 75 indexed evidence entries matched, and the archive matched its recorded SHA-256. The two architecture proposal files were already present. The recorded 465 telemetry passes, 59 reconciled Bandit findings and eight exact-source passes belong to Increment 01B.1. [Pre-implementation check](../rc2-distribution/provenance.md#rc2-increment-02) (artifact `results/rc2-increment-02/checkpoint.log`) · [Preserved 01B.1 report](../rc2-increment-01b1-local-qualification/local-qualification-report.md)

The candidate delta consists of nine edited files and seven additions relative to that checkpoint and the two architecture files. The candidate inventory records Git-visible paths, bytes, SHA-256 hashes and modes. All archived example artifacts and 75 indexed evidence files verified after implementation. [Candidate inventory](../rc2-distribution/provenance.md#rc2-increment-02) (artifact `results/rc2-increment-02/candidate-inventory.json`) · [Exact Git diff summary](../rc2-distribution/provenance.md#rc2-increment-02) (artifact `results/rc2-increment-02/exact-git-diff-summary.txt`) · [Patch](../rc2-distribution/provenance.md#rc2-increment-02) (artifact `results/rc2-increment-02/exact-increment-02.patch`)

## Local validation

| Check | Outcome | Exit |
| --- | --- | ---: |
| Focused approval, policy, registry, runner, audit, bundle and trust tests | 116 passed | 0 |
| Minimal full regression | 467 passed, two exact-source failures, one expected telemetry skip | 1 |
| Telemetry full regression | 468 passed, two exact-source failures | 1 |
| Standalone exact-source assertion suite | Six passed, two failed | 1 |
| Offline lock check | Eight packages resolved from the existing lock | 0 |
| Scoped Ruff and compilation | Ruff 0.17.6 had 135 diagnostics on checkpoint files and 116 on candidate files, with zero new diagnostics. Both lint invocations exited 1. The delta comparison and compilation of six Python files passed. | 0 |
| Historical PAY and integrated tests | One explicit legacy PAY test and two explicit integrated replay tests passed. | 0 |
| Frozen RC1 fixture generation and candidate historical audit | Both commands passed. Recorded v2 decision and claim replay verified. | 0 |
| Archived AMGB and operational reproduction | Six generated files matched archived bytes. Historical counterfactual replay preserved the identity outcomes and fresh-authorization markers. | 0 |
| Local current denial | A missing approval left the synthetic repository's main ref at its base. Recorded denial audited successfully. | 0 |
| Checkpoint integrity and Git whitespace | Candidate delta and prior evidence verified. Both Git whitespace checks passed. | 0 |

Tests ran on CPython 3.11.11, using a disposable minimal environment and the worktree telemetry environment. Runtime dependency versions matched the lock in each environment. The telemetry suite set `ITM_REQUIRE_TELEMETRY=1`. The execution index records argv, cwd, environment overrides, exit codes and output hashes. Its scoped Ruff retry records the initial comparison script error caused by the macOS temporary-path alias. [Execution index](../rc2-distribution/provenance.md#rc2-increment-02) (artifact `results/rc2-increment-02/execution-index.json`) · [Evidence checksums](../rc2-distribution/provenance.md#rc2-increment-02) (artifact `results/rc2-increment-02/SHA256SUMS`) · [Historical compatibility](historical-compatibility.md)

## Exact-source review

The unchanged `test_exact_baseline` and `test_source_without_diagnostic_requires_review` assertions failed in both suites against the prior exact-source baseline. Classifying the retained 01B.1 Bandit report against this candidate returned exit 2 and `REVIEW_REQUIRED`. Of 59 retained diagnostics, 52 still matched and seven runner diagnostics required source-pin renewal. The proposal lists six changed or added source pins and seven mechanically mapped runner anchors. The mapped diagnostic line text matches the prior hashes. The active baseline still uses the prior source identities. [Exact-source log](../rc2-distribution/provenance.md#rc2-increment-02) (artifact `results/rc2-increment-02/exact-source.log`) · [Classifier output](../rc2-distribution/provenance.md#rc2-increment-02) (artifact `results/rc2-increment-02/historical-source-classifier.log`) · [Proposed amendment](proposed-source-review.json)

## Residual limitations and completion recommendation

The architecture assessment had a retained review summary and source trace. The standalone original review package and raw probes were unavailable and their reproduction remains `NOT_RUN`. The tests use repository-owned synthetic fixtures. Same-custody approval keys, caller-supplied time and per-database challenge continuity retain their existing limits. The retained Gitleaks classifier result remains `REVIEW_REQUIRED`. Fresh candidate Bandit, fresh Gitleaks and the inherited restricted checks are recorded as `NOT_RUN`. [Assessment](../rc2-increment-02-authority-boundary.md) · [Qualification status](qualification-status.json)

Submit the F-05 implementation candidate for focused independent review of the approval boundary, historical compatibility and exact-source amendment. F-05 awaits independent disposition. F-04 remains open for the separate publication lifecycle increment. F-01 remains `PARTIALLY_REMEDIATED` and F-02 remains `REMEDIATED_WITHIN_TESTED_SCOPE`. Integration authorization, publication readiness, production readiness and merge authority remain false.
