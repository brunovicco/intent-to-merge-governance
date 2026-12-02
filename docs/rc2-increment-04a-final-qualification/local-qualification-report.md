# Increment 04A local qualification

**Local functional qualification passed within the tested scope.** The exact-source review is renewed for the two new Python files. Automated qualification remains **REVIEW_REQUIRED**. F-03 and F-06 remain **OPEN**. Integration authorization, publication readiness, production readiness and merge authority are false. First push remains `BLOCKED` and no draft pull request exists. [Maintainer decision](MAINTAINER-DECISION.md) · [Status record](qualification-status.json) · [Provenance](provenance.md)

## Scope and dispositions

ADR 0006 covers a standalone, opt-in registry v2 with a persistent identity, an append-only hash-chained journal and checkpoints, judged only against a reference the verifier designates. The initial independent review recommended **ACCEPT WITH REQUIRED CONDITIONS**. The focused follow-up recommended **READY FOR EXACT-SOURCE QUALIFICATION**. M1 (checkpoint ownership), M2 (standalone scope) and M3 (lifecycle and evidence accuracy) are closed. The `local_approval` integration, continuity projection in its results, the ledger checkpoint digest and trusted time (04-3 and T3, Increment 04B) stay deferred. [ADR 0006](../adr/0006-registry-continuity.md) · [Candidate report](../rc2-increment-04a-candidate-report.md)

| Reviewed path | Bytes | SHA-256 |
| --- | ---: | --- |
| `src/intent_merge/registry_continuity.py` | 24568 | `4b171fc8d7796e91879ef6b9b15a4224be71d3e918f3cb27d2573b25b3d61cd0` |
| `tests/test_registry_continuity.py` | 26797 | `519eb239a9353e7d14c881b969bbc0e730e3e40f82acba5841ad7f652f6a7558` |
| `docs/adr/0006-registry-continuity.md` | 24942 | `92b90361154bc290ebd2a6e7ef2c6e8ee13b1f49f27a741399a3a28e560a6ff9` |
| `docs/rc2-increment-04a-candidate-report.md` (amended) | 7756 | `a7aeab6ab2ad16009c3f0a6d0671be9ed95e65919a7072f26f8ffde5fb6bd5ba` |

All four files matched the corrected candidate manifest by full digest and size before any record was amended. The candidate changes no existing tracked source file.

**Documentation portability.** The reviewed candidate report (7974 bytes, `4ad9c313dc61c26c0f9530383c88b589334a76bad2e6892b0bab2e92c538b2cb`) held three absolute retention-package links and one absolute worktree path. They were replaced with portable references, giving the amended digest above. No technical finding, test result or assurance claim changed, and both Python files stay byte-identical. The reviewed original and the exact delta are retained.

## Exact-source renewal

All 100 existing pins matched. The amendment adds two pins, giving 102 entries, and changes no existing pin. The pin-map digest is `18f8ce361e5496d229a4526a25097fa64d16064cc408790f398d1877d2db9275`. A fresh Bandit 1.8.6 scan of `src` and `scripts` reported 59 findings and zero scanner errors, with its exit 1 retained. The count did not change and the new module produced no finding. The unchanged classifier returned `REVIEWED_LAB_BASELINE` with 59 reviewed, no unresolved findings, no missing anchors and no changed source paths. No finding was suppressed or reclassified. [Amendment](applied-source-review-amendment.json) · [Scan](fresh-bandit.json)

## Executed checks

| Check | Result |
| --- | --- |
| Registry continuity tests | 38 passed |
| Targeted selection (continuity, v1 and handoff, approval policy and default PAY-104, historical PAY, integrated replay) | 99 passed (38 + 31 + 27 + 1 + 2). Not a full-suite result |
| Exact-source assertions | 8 passed. The two failures seen before renewal now pass, with no assertion or pin altered to obtain it |
| Collection, recovery and metadata | 19 passed |
| Frozen RC1 PAY audit | `historical-rc1` audit recomputed the recorded decision with `current_authorization: false` and `merge_authority: false`. The default `current` profile rejected the RC1 evidence |
| Historical report bytes | Six matches: four AMGB files and two operational files |
| Minimal regression | 537 passed, 1 expected telemetry skip, 538 total |
| Telemetry regression | 538 passed |
| Offline lock check and locked offline installs | Passed for minimal and telemetry |
| Scoped static check | Ruff 0.15.20 F821/F822/F823 passed on 34 RC2-changed Python paths |

The runs used CPython 3.11.11, uv 0.12.13 and clean exports with locked offline environments. Functional tests use synthetic transports and temporary state. The two full suites ran serially. [Execution index](execution-index.json)

**Result provenance.** The follow-up reviewer independently reproduced the 38 and 99-test results, the six report matches, the two exact-source failures before renewal and the ownership regressions, which fail on the pre-remediation module and pass on the corrected one. The implementation reported the same selections. The original full-discovery run (534 run, 532 passed, 2 expected failures) is a retained observation that predates remediation. This qualification reran every check above. Reviewer identity and independence are unverified.

## Inventory and evidence

The committed release inventory is a new identity for this checkpoint. It lists 820 files and 821 tracked paths including itself. The sealed 798-path distribution baseline, its records under `docs/rc2-distribution/` and the Increment 03 records are unchanged, and the prior inventory remains in its signed commit. The Increment 04A evidence package extends the existing maintainer-only retention package with a qualification set and checksum sets. It has not been uploaded and no off-host retrieval is claimed. [Evidence index](evidence-index.json)

## Residual limitations and deferrals

- Continuity holds only relative to the verifier's held reference. A stale or withheld reference, or loss of a committed extension before adoption, can leave an older matching copy eligible. No historical state can be reconstructed.
- The SQLite transaction covers one file. Signing, reference storage and any later Git operation have separate boundaries.
- Custody is synthetic and local. There is no trusted time, independently operated custody, global single-use guarantee or production recovery assurance. A forward-skewed caller clock can block later operations. F-06 stays `OPEN`.
- Existing approval consumers receive no registry v2 continuity guarantee. Integration with `local_approval`, result projection and the ledger digest are deferred.
- **Interrupted bootstrap.** An interruption after exclusive file creation leaves a file, and a retry at that path raises `FileExistsError`. ADR 0006 documents this and no recovery mechanism is implemented.
- **Increment 06 backlog.** `TrustedReference` is a bytes-backed frozen dataclass with a custom initializer, so `dataclasses.replace` is incompatible. Callers construct a new designation instead.
- F-03 stays `OPEN`. The historical Gitleaks classifier stays `REVIEW_REQUIRED`. Fresh Gitleaks, network advisory audits, Docker qualification, CI and the other restricted activities remain `NOT_RUN`.
- Evidence retention is local and owner-only. Backups and off-host retention are unverified.
