# RC2 distribution candidate local qualification

**Local functional qualification passed within the tested scope. First push remains on hold.** Automated qualification is **REVIEW_REQUIRED**. Integration authorization, publication readiness, production readiness and merge authority are false.

| Identity | Value |
| --- | --- |
| Distribution branch | hardening/rc2 |
| Distribution commit | The signed commit containing this report. Its exact ID, tree, signature verification and final inventory digest are in the detached local receipt. |
| Frozen RC1 parent | 3498db8c0ccb7dc5a677901de59a90c906ce1a19 |
| Frozen RC1 tag object | 9cb42cb9b0e1737454477dc4718287317ef722ad |
| Private checkpoint | 4cd288af31c86b5c44134c4d4d74c70ac3b24bb5 |
| Included increments | 01, 01B.1, 02 and 02B |

The three private commit signatures and the frozen tag verified under the configured local keyring. The RC1 merge signature verified with unknown owner trust for its GitHub key. The private branch, frozen references and original stash were compared before and after construction.

The [provenance record](provenance.md) describes derivation and how to retrieve evidence. The [release inventory](../../release-inventory.json) lists the final file-level selection and exact bytes. The [qualification status](qualification-status.json) records the checks, evidence hashes, exclusions and negative authority flags.

## Newly executed local checks

| Check | Observed result |
| --- | --- |
| Source identity | All 98 pins match the private checkpoint, distribution worktree and qualification export. The pinned implementation, tests, scripts, lock and assertions use the approved bytes. |
| Exact-source assertions | 8 passed. |
| Focused and recovery coverage | Focused minimal had 141 passes and one expected telemetry skip. Focused telemetry had 142 passes. Collection, recovery and offline fixtures had 19 passes. |
| Minimal regression | 486 passed, 1 expected telemetry skip, 0 failures. |
| Telemetry regression | 487 passed, 0 skipped, 0 failures. |
| Historical compatibility | Explicit historical PAY and the two frozen integrated tests passed. |
| Historical output bytes | Six matches for AMGB JSON, HTML and two CSV files, plus operational JSON and HTML. The machine-readable status records the SHA-256 and byte count of each output. |
| Locked environments | Offline lock check and separate clean offline locked installs passed. Installed distribution maps match the lock. Telemetry was required in its regression run. |
| Scoped static quality | Ruff 0.15.20 passed F821/F822/F823 across 30 RC2-changed Python paths. Bandit 1.8.6 reported 59 diagnostics and zero scanner errors. Its original exit 1 was retained. The unchanged classifier reviewed all 59 with no missing anchors, unmatched observations or source drift. |
| Historical verification records | Frozen RC1 release inventory, 814 remediation entries, 12 final private delta entries and both complete tracked checksum sets verified in their original contexts. The five original local checksum sets verified using the retained archive for the 105-entry Increment 02 final set. |
| Portable references | 122 targets and 139 original link occurrences accounted for across 19 documents. Reader links route through the index. Two hash-bound decision links retain their original bytes and resolve through a verified controlled mapping. |
| Clean export and Git | The detached local receipt records the final export verification, ancestry, signature and clean worktree result. |

The local runs used CPython 3.11.11, uv 0.12.13 and locked offline environments. Functional tests use synthetic transports and temporary fixture state. The source/test export was then compared with the final inventory inputs. The fresh Bandit result is separate from the two retained Bandit observations and from the historical Gitleaks outcome.

## Evidence availability and disclosure

Of the 122 destinations, 83 were present locally at their original locations and are now available through digest-checked, maintainer-only local retention. The other 39 remain unavailable at their recorded locations. [Evidence index](evidence-index.json)

- Six gaps limit independent review and candidate provenance. Eleven limit original scanner, triage and exact-source verification. Six limit original inventory and checksum-chain verification.
- Ten gaps limit corroboration of original execution claims. Three limit original compatibility or journal evidence. Three limit study output and execution reproduction. The new compatibility checks establish separate candidate results.
- The standalone 02B review, original probes, reviewer authorship and independently reviewed candidate identity remain unverified or unavailable. The supplied excerpts support their own captured text. Independent Candidate 02 ZIP verification and Docker parity remain NOT_RUN.
- The maintainer store holds 355 original local files, both historical checksum bundles and the new raw execution records. Local owner-only retrieval and byte identity were tested. Off-host retrieval, backup restoration and access for additional roles remain unverified. No public retrieval was verified.

The manifest withholds 33 private-checkpoint paths, including host paths, the signature log and superseded operational material. Original observations and decisions remain available under their original digests. Both distinct tracked Bandit reports and all 579 frozen fixture paths are included. Disclosure inspection found generic container/fixture temporary paths and reserved-domain fixture addresses in the included sources. The existing configured attribution and signer match the private checkpoint. Review of author, committer and signer metadata for external disclosure, including inherited RC1 history, remains a first-push requirement. No fresh Gitleaks directory or history scan was performed. Historical Gitleaks stays REVIEW_REQUIRED.

## Footprint

| Tree | Tracked paths | Uncompressed tracked bytes |
| --- | ---: | ---: |
| Frozen RC1 | 721 | 12,808,183 |
| Preserved private RC2 | 827 | 13,881,036 |
| Distribution candidate | 798 | Recorded in the detached local receipt |

The candidate carries every frozen RC1 path. It withholds 337,839 bytes at 33 private-added paths, adds four portable records and reseals the root inventory. Link corrections changed 24 reader-facing historical documents, including six additional documents that linked to withheld verification records. The original versions and checksum groups remain available for historical verification. The footprint change is a disclosure and packaging decision.

## Residual limitations and first-push blockers

- Recorded private dispositions remain F-01 PARTIALLY_REMEDIATED and F-02/F-04/F-05 REMEDIATED_WITHIN_TESTED_SCOPE. Existing observations do not establish production or publication readiness.
- Separate service reads can race. Persistent pre-intent retries can delay later jobs. Tests validate synthetic transports and the recorded historical report corpus.
- Confirm release disclosure rights and intended author, committer and signature metadata, independent or durable retrieval where required, and the maintainer handling of unavailable originals before a separate first-push decision.
- Automated qualification is REVIEW_REQUIRED. Fresh Gitleaks, CI, Docker/Compose qualification, live agents, study reruns, the public release gate and other inherited restrictions remain NOT_RUN. Push, PR creation, merge, tagging, publication, remote configuration and Increment 03 remain unauthorized. [Full status](qualification-status.json)

## Updated Draft PR proposal

**Title** — Prepare RC2 governance hardening for distribution from frozen RC1

**Base** — main at frozen RC1. **Head** — hardening/rc2. Draft text for maintainer review.

### Problem and changes

Define evidence admissibility and finding dispositions, separate recorded replay outcomes from current authority, and reobserve prerequisites before publishing a success check. Bind a normalized observation to new success decisions, fail closed on drift or unavailable evidence and preserve historical intent-backed recovery. Carry forward the exact reviewed source and fixtures. Recover historical evidence by digest under maintainer custody.

### Verification and rollout

Local candidate checks recorded 486 minimal passes with one telemetry skip, 487 telemetry passes, eight exact-source passes, three compatibility passes and six byte matches. Reobservation adds bounded reads. New success external IDs incorporate observation identity. The private excerpts and the candidate runs provide bounded evidence; missing original independent review and unresolved public disclosure review remain first-push blockers. Automated qualification remains REVIEW_REQUIRED and all authority flags remain false.
