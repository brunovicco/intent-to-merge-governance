# Increment 06 local qualification report

**INCREMENT 06 MAINTENANCE CANDIDATE QUALIFIED WITHIN ITS TESTED LOCAL SCOPE.** This is a local functional and exact-source qualification of one maintenance checkpoint. It is not a publication, integration, merge or production decision. `automated_qualification` remains `REVIEW_REQUIRED`.

## Identity

The checkpoint builds on `c9e6dac11cb224f10b8865cdbbc7c8e3ff5a63f4` (tree `6098b24a796354ccb229d0ed61991f0988e2339a`) on `hardening/rc2-maintenance`. Frozen RC1 is `3498db8c0ccb7dc5a677901de59a90c906ce1a19` and the preserved private checkpoint is `4cd288af31c86b5c44134c4d4d74c70ac3b24bb5`. The six reviewed paths match their retained identities by full SHA-256 and byte count, listed in [qualification-status.json](qualification-status.json). The independent review recommended **READY FOR EXACT-SOURCE QUALIFICATION** with no mandatory correction. The [maintainer decision](MAINTAINER-DECISION.md) accepts 06A, 06B and 06C.

## Source review

The classifier `scripts/review_bandit.py` is unchanged. Before renewal it returned `REVIEW_REQUIRED` with exactly the five modified Python paths in `changed_source_paths`, 59 reviewed findings, and nothing unresolved or missing. The [amendment](applied-source-review-amendment.json) renews exactly those five pins and no others. The pin map keeps 102 entries, with 97 unaffected entries preserved. Its canonical digest changes from `18f8ce361e5496d229a4526a25097fa64d16064cc408790f398d1877d2db9275` to the value in the amendment. No path was added or removed, and no finding anchor changed.

A fresh Bandit 1.8.6 scan of `src` and `scripts` found 59 observations and 0 errors. A control scan of the unmodified checkpoint with the same tool reproduced the retained Increment 04A observation, and the candidate scan has identical findings to the control. None of the 59 anchors lies on a changed path. The classifier returns `REVIEWED_LAB_BASELINE` for the renewed baseline, and the full-tree exact-source assertion `test_exact_baseline` now passes. The [scan](fresh-bandit.json) is retained unmodified.

## Regression

All runs used clean exports, the locked offline minimal and telemetry environments (CPython 3.11.11, cryptography 50.0.2, SQLite 3.54.1) and serial execution. Counts are in [qualification-status.json](qualification-status.json) and every command is in the [execution index](execution-index.json).

| Selection | Result |
| --- | --- |
| Exact-source module (full-tree assertion and isolated diagnostics) | 11 passed |
| Approval envelopes and handoff | 35 passed, including all 14 handoff tests |
| Path policy, eleven of twelve methods | 11 passed |
| Registry v1 and v2 continuity | 56 passed |
| Collection and qualification metadata | 19 passed |
| Frozen RC1 PAY audit, explicit historical profile | verified. The current profile is refused as expected. |
| Historical PAY and integrated replay tests | 1 and 2 passed |
| AMGB and operational replay | six reports byte-identical to the archived corpus |
| Scoped static check | passed |
| Offline lockfile check | passed |
| Discovery, minimal environment | 542 discovered, 541 executed, 540 passed, 1 skipped (optional telemetry extra), 0 failed |
| Discovery, telemetry environment | 542 discovered, 541 executed, 541 passed, 0 skipped, 0 failed |

## Scope deviation and exclusion

The independent review's execution included `test_changeset_path_policy.ChangeSetPathPolicyTests.test_nested_change_rejected_before_any_ref_update`. That test builds temporary local fixture repositories and runs one `git push` between two of them, entirely under a temporary directory. It is not a repository publication, a remote operation or a GitHub operation. This qualification excluded that one test before execution and did not run it. The test and its assertions are unmodified. **The discovery results above are reduced-selection results and not complete-suite results.** The excluded test passed once in the reviewer's run, which is retained separately.

## Not run

Fresh Gitleaks, network advisory audits, Docker qualification, remote CI, genuine OpenPGP release integration, Increment 05B and every previously restricted activity remain `NOT_RUN`. No mutation campaign was run. The review's observed result was 14 of 16 selected mutants detected, which is not a repository-wide score. The missing line-hash-only assertion and the surviving cases are deferred to the post-RC2 backlog.

## Inventory and evidence

The release inventory is a new development identity for this checkpoint, regenerated after all records were present. The seven modified inventoried paths (the six reviewed files and the source-review baseline) are updated and the eight record paths are added. Entry and tracked-path counts, and the inventory digest, are in the status record and the detached receipt. The sealed Increment 04A inventory and earlier identities are preserved in their commits. Raw logs, regenerated replay output and receipts stay in the maintainer-only package described in the [evidence index](evidence-index.json) and were not uploaded.

## Limitations

Reviewer identity and independence are unverified. Results cover macOS arm64 and CPython 3.11.11. The maintenance candidate and the separately reviewed Increment 05 candidate are not a qualified combined candidate. Reconciliation needs a shared source-review baseline (the two new Increment 05 Python paths would join the 102 pins), a new inventory identity, new combined qualification records and a full regression on the combined tree.
