# RC2 Increment 04A — Independent review remediation

The standalone registry v2 candidate on `hardening/rc2` is ready for focused independent follow-up on M1–M3. HEAD remains `d3cd2fab00fcc8df9b89cf7638c67904d9514065`. The separate private checkpoint remains `4cd288af31c86b5c44134c4d4d74c70ac3b24bb5`.

## Candidate and review identities

All four starting files matched the independently reviewed byte counts and complete SHA-256 identities. All 27 records in the original retention manifest verified. The corrected candidate comprises the same four added paths.

| Candidate path | Bytes | SHA-256 |
| --- | ---: | --- |
| `src/intent_merge/registry_continuity.py` | 24,568 | `4b171fc8d7796e91879ef6b9b15a4224be71d3e918f3cb27d2573b25b3d61cd0` |
| `tests/test_registry_continuity.py` | 26,797 | `519eb239a9353e7d14c881b969bbc0e730e3e40f82acba5841ad7f652f6a7558` |
| `docs/adr/0006-registry-continuity.md` | 24,942 | `92b90361154bc290ebd2a6e7ef2c6e8ee13b1f49f27a741399a3a28e560a6ff9` |
| `docs/rc2-increment-04a-candidate-report.md` | See manifest | See manifest |

The complete machine-readable manifest includes this report's own byte count and SHA-256, plus before-and-after identities for all four paths. The controlled package also contains the per-path diff, the original review and its original execution records, and the separately recorded remediation runs. The original candidate bytes, draft and failure receipts are in the original retained package. Complete candidate manifest: `follow-up-candidate/candidate-manifest.json` in the maintainer-only Increment 04A retention package. Original retained manifest: `MANIFEST.json` in the same package.

The sealed inventory has **808 expected entries, 812 actual files, four extras, zero missing and zero modified**. Its check exits 2 for the four extras. Git counts **809 tracked paths**, including the inventory file itself, which the inventory excludes. All tracked paths and the index match HEAD.

## Mandatory corrections and functional evidence

- **M1 — Checkpoint ownership.** The signed checkpoint is stored as immutable canonical JSON, detached from the caller's envelope and nested body. Each verification uses one decoded value for signature validation, exact pin checking and registry comparison. Advancement validates a detached signed value against the observed proposal and returns a stable designation. The projection is a fresh dictionary. Two ownership regressions fail on the reviewed module and pass on the corrected module. A fixed synthetic checkpoint produces identical canonical body digests and signatures in both implementations.
- **M2 — Standalone scope.** The ADR amendment records the maintainer's decision to defer opt-in `local_approval` integration, continuity projection in `local_approval` results and a ledger checkpoint digest to a separate future integration decision. Existing approval consumers receive no v2 continuity guarantee. The historical draft section is byte-identical to the independently reviewed ADR's preserved section.
- **M3 — Lifecycle and records.** ADR 0006 distinguishes input rejection, transaction rollback, a committed result with a proposal, a committed denial that raises, recovery, and explicit reference advancement. An unknown or terminal claim can journal a denial even at the same clock reading. The caller reads `verify(held_reference)["observed_checkpoint"]`. Transitions remain refused while the held pin yields `PENDING_EXTENSION`. An interrupted bootstrap can leave a file at the exclusive-create path. Repeating the call there raises `FileExistsError`.
- **Additional regressions.** Injected journal append failures during issue, claim and revoke leave the journal, challenge rows and watermark intact. Independent reason, binding, change-time and expiry changes produce a state-digest mismatch. Restart after signing still refuses transitions against the old pin. Explicit adoption preserves consumption, and a repeated claim at the same clock appends a denial and returns to pending.

## Validation

The run used the existing project virtual environment, CPython 3.11.11, cryptography 50.0.2 and SQLite 3.54.1 on macOS 27.2.1 arm64. The working directory was the candidate worktree root with `PYTHONPATH=src:tests` and `PYTHONDONTWRITEBYTECODE=1`. Exact argument lists, exit statuses and raw logs are in the execution records. The first ownership comparison invocation had a test import error. Its corrected invocation ran both assertions against the retained source and reproduced both expected failures. Execution records: `follow-up-candidate/remediation-execution/executions.json` in the same retention package.

| Explicit selection | Result |
| --- | --- |
| `test_registry_continuity` | 38 passed, including the two ownership regressions |
| `test_approval_registry`, `test_local_approval` | 31 passed |
| `test_approval_v2`, local current-policy tests and default PAY-104 fixture | 27 passed |
| Explicit historical PAY verification and frozen integrated replay | 1 PAY and 2 integrated tests passed |
| AMGB `historical-v1` replay and operational replay | Both commands exited 0. All six archived files matched byte-for-byte: AMGB JSON, HTML and both CSVs, plus operational JSON and HTML |
| Exact-source assertions with all candidate paths present | Both expected failures reproduced |
| Full discovery | The corrected candidate was checked with the selections above. The retained independent full discovery predates remediation and recorded 534 run, 532 passed, two failed |

## Exact-source renewal

- `test_exact_baseline` receives `REVIEW_REQUIRED` instead of `REVIEWED_LAB_BASELINE` because `src/intent_merge/registry_continuity.py` and `tests/test_registry_continuity.py` have no active pins.
- `test_source_without_diagnostic_requires_review` passes its `REVIEW_REQUIRED` status assertion. Its changed-source-path assertion expects only `src/intent_merge/application.py` after an in-memory pin change. The classifier also reports the two new Python paths, so the list assertion fails.

A separate authorization is required to renew exact-source qualification after follow-up review. Reconcile the corrected Python hashes and the 59 recorded finding anchors against the active baseline, record the prior and proposed baseline and pin-map identities and the exact delta, and rerun the applicable qualification on the full candidate. The proposed map would have 102 entries if the additions remain the only source differences. Bind future execution and evidence records to the corrected candidate, preserve all failure receipts, and give any later inventory its own identity.

## Residual limits and governance

Continuity is relative to the verifier's held reference. A stale or withheld reference, or loss of a committed extension before adoption, can leave an older matching copy eligible. Current-state and chain checks provide no historical-state reconstruction. The SQLite transaction covers one file. Signing, reference storage and any later Git operation have separate boundaries. Synthetic local custody gives no guarantee of independent latest-state custody, global single use, durable revocation or trusted evaluation time. A forward-skewed caller clock can still block later operations.

- `automated_qualification: REVIEW_REQUIRED`
- F-01 `PARTIALLY_REMEDIATED`, F-02 `REMEDIATED_WITHIN_TESTED_SCOPE`, F-03 `OPEN`, F-04 and F-05 `REMEDIATED_WITHIN_TESTED_SCOPE`, F-06 and F-07 `OPEN`
- `integration_authorized: false`, `publication_ready: false`, `production_ready: false`, `merge_authority: false`
- Previously restricted activities `NOT_RUN`. First push `BLOCKED`. Draft PR `NOT_CREATED`. Increment 04B, deferred handoff integration and Increment 05 remain outside this candidate.
