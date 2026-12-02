# Increment 05C qualification

The reduced local qualification selections passed against the amended candidate. The maintainer accepted those selections and retained evidence within the tested local scope. Broader combined-tree regression remains a requirement for future reconciliation and final RC2 qualification, subject to applicable restrictions.

ADR 0007 defines offline verification of an inventory-selected ZIP, a detached OpenPGP manifest signature and optional Git correspondence with independently designated tag trust. The four reviewed candidate files are bound to the exact identities below. The applicable manual evidence also binds the exact sibling inventory module used by the verifier.

## Inputs and preservation

| Input | Identity |
| --- | --- |
| Worktree and branch | `/private/tmp/itm-rc2-distribution-worktree`, `hardening/rc2` |
| Starting commit | `c9e6dac11cb224f10b8865cdbbc7c8e3ff5a63f4` |
| Starting tree | `6098b24a796354ccb229d0ed61991f0988e2339a` |
| Increment 06 checkpoint and tree | `a58f561431a34175fcb68bd6c69e7f226ef8aca6`, `ac9606d0a2e47ac050c28d1331f1e877e024a20f` |
| Frozen RC1 and annotated tag object | `3498db8c0ccb7dc5a677901de59a90c906ce1a19`, `9cb42cb9b0e1737454477dc4718287317ef722ad` |
| Preserved private checkpoint | `4cd288af31c86b5c44134c4d4d74c70ac3b24bb5` |

All five candidate identities below matched the retained integration record. All four additions also matched the corrected candidate package. The trusted sibling matched the starting tree and the copy used by the manual verifier. The other worktrees and earlier sealed records were preserved.

| Path | SHA-256 |
| --- | --- |
| `docs/adr/0007-release-authenticity.md` | `923aed620dcb301d4a132e7917d2e6c935b7e8de63e21b5110e8604e139d47c9` |
| `docs/rc2-increment-05-candidate-report.md` | `8c908b864ef437eb40c1f2135bef53662d20f930792f958df26d81fc91f5d375` |
| `scripts/verify_release.py` | `a4b075d96473e27d6ffb5a00496cc9b00b21bb849811cf93f991fb7112706bb8` |
| `tests/test_verify_release.py` | `059066bbdd12d92f49343b63abc2be767f258a7431c9e8f5bc0a3d2454164bd5` |
| `scripts/release_inventory.py` | `93f817461ea0fe1c291cbf4df7eee623cef6856c19b034ab30f77d0eafb6494d` |

| Candidate path | Original SHA-256 | Corrected SHA-256 |
| --- | --- | --- |
| `docs/adr/0007-release-authenticity.md` | `a93cc38e5a564db71cdf5392ba2c3abb4e55c79a323bd9e82c59da0dd02fa03d` | `923aed620dcb301d4a132e7917d2e6c935b7e8de63e21b5110e8604e139d47c9` |
| `docs/rc2-increment-05-candidate-report.md` | `6ddee5df7c4b3ef557654cabc30a8a243f8bfc27dde64bae0d936ea1e90635a9` | `8c908b864ef437eb40c1f2135bef53662d20f930792f958df26d81fc91f5d375` |
| `scripts/verify_release.py` | `467f7eef1876330421abbbec85b1a4f40c0a565283491ce9b60b18d58c9ba138` | `a4b075d96473e27d6ffb5a00496cc9b00b21bb849811cf93f991fb7112706bb8` |
| `tests/test_verify_release.py` | `6c0a00eebb250e43ddfe08b4e0c47f73d1e1191e7b451bd677cfa4ad9b75b7d0` | `059066bbdd12d92f49343b63abc2be767f258a7431c9e8f5bc0a3d2454164bd5` |

The initial independent review recommended acceptance with required conditions. The focused review found R05-01 through R05-03 resolved within the controlled-status scope, subject to identified advisory coverage gaps. R05-04 documents the combined Git check. R05-05 established inventory renewal using the repository file walker and the prior serialization. R05-06 documents producer responsibilities and defers a reference producer. R05-07 is addressed by the new execution records and import-location evidence. R05-08 and R05-09 remain advisories on Git tooling and the trusted sibling. The prior reviews and candidate packages remain in their original locations.

| Retained package manifest | Entries verified | SHA-256 of SHA256SUMS |
| --- | ---: | --- |
| increment-05-release-authenticity | 26 | `c968cf29920de5e90efbbe66164e23e1aac98faf90841e6d02734c8d2c880b8f` |
| increment-05-independent-review | 17 | `0254842cfb668f9a1279102314f5a15788d670867d997d497cc19b5c6c7be27f` |
| increment-05a-independent-review-remediation | 215 | `3e3cfe8537e06c9abde0c923e35025de7632b58919dafa1547ae0cd9f15134bf` |
| increment-05a-focused-independent-review | 53 | `35d5281cc928a777bf44b8a02451af76d26bfa630ad189784dfe2425286bc0de` |
| increment-05b-manual-20261201T033328Z | 307 | `93d0e7b130e4fa42697867f20f3a980dbb67308fd72f4dd9a8d93794718fd871` |

## Manual OpenPGP integration

The maintainer ran the retained script manually using `--confirm-permitted`. The execution is attributed to the maintainer decision and the script's verified argument precondition. The review checked all 83 execution JSON records against their stdout and stderr identities, then evaluated the actual CLI outputs, exits and raw GnuPG statuses. Original `summary.json` and `results.json` remain byte-identical. The summary records evidence readiness and `REVIEW_REQUIRED`. The maintainer's scoped integration acceptance applies to the reviewed evidence. The detailed receipt review and original file digests are in the earlier retained qualification package.

The seven requirements were exercised by the retained cases as follows.

1. A real detached binary-document signature over the exact synthetic manifest passed with its designated primary signer (E01).
2. A real signing subkey passed, with the full signing-subkey and primary fingerprints correlated to the raw stream (E02).
3. A one-byte change produced `BADSIG`. Wrong, shortened and absent designations were refused (E03).
4. Expiry, primary-key revocation, SHA-1, class 01, multiple signatures and a missing key each caused refusal (E04a–E04f).
5. An annotated fixture tag with a genuine signature passed under separate tag trust. Wrong tag trust, wrong keyring and an altered tag message were refused (E05).
6. A clean recipient invocation with isolated empty HOME and a conflicting GNUPGHOME passed. The script recorded both directories empty before and after (E06).
7. The version receipt identifies GnuPG 2.4.7, with libgcrypt 1.11.0 (E07).

| Case | Disposition | Observed result |
| --- | --- | --- |
| E01-primary | PASS | Raw exit 0, ordered NEWSIG, GOODSIG, VALIDSIG, digest 8, class 00. CLI exit 0, PASS with the primary as signing key. |
| E02-subkey | PASS | Raw exit 0, positive status sequence, digest 8, class 00. CLI exit 0, PASS with matching primary and signing subkey. |
| E03-byte-and-designation | PASS | Raw exit 1 with BADSIG. Changed, wrong-primary and short-fingerprint CLI cases each exit 2 and emit FAIL. Missing fingerprint exits 2 with empty stdout and argparse diagnostic `verify_release.py: error: the following arguments are required: --manifest-fingerprint`. |
| E04a-expired | PASS | Raw exit 0 with KEYEXPIRED and EXPKEYSIG alongside VALIDSIG. CLI exit 2 and FAIL. |
| E04b-revoked | PASS | Raw exit 0 with REVKEYSIG alongside VALIDSIG. CLI exit 2 and FAIL. |
| E04c-sha1 | PASS | Raw exit 0 with VALIDSIG digest 2 and class 00. CLI exit 2 and FAIL. |
| E04d-textmode | PASS | Raw exit 0 with VALIDSIG class 01. CLI exit 2 and FAIL. |
| E04e-two-signatures | PASS | Raw exit 0 with two NEWSIG and two VALIDSIG records. CLI exit 2 and FAIL for ambiguity. |
| E04f-missing-key | PASS | Raw exit 2 with ERRSIG and NO_PUBKEY. CLI exit 2 and FAIL. |
| E05-tag | PASS | Separate positive receipt 069 records exit 0, PASS and scope tagged_release, with tag, Git identity and Git source correspondence verified. Wrong tag trust and wrong keyring each exit 2. Changed-tag raw receipt 072 exits 1 with BADSIG. The expected negative CLI result in receipt 075 exits 2 and emits FAIL. This last result is the detail stored in E05-tag. |
| E06-clean-recipient | PASS | CLI exit 0 and PASS, including Git source correspondence. Retained script assertions record empty isolated directories before and after. |
| E07-version | PASS | Version exit 0 and GnuPG 2.4.7 recorded. |
| candidate-preservation | PASS | Before and after status and HEAD matched. The five identities above were separately checked. |

The exercise used synthetic signer identities. Raw status captures came from separate genuine GnuPG invocations. The record contains no operating-system-level write or network trace. GnuPG and Git offline options and the checked directory state define the demonstrated boundary. Independently authenticated public signer identity, production signing custody, current public revocation assurance and verification of actual distributed RC2 release bytes remain unestablished. Off-host retrieval verification is pending. F-07 remains OPEN.

## Source review and scanner classification

The first amendment added the two reviewed verifier and verifier-test pins to the original 102. Its canonical sorted compact JSON pin-map SHA-256 was `18f8ce361e5496d229a4526a25097fa64d16064cc408790f398d1877d2db9275` before and `6dcbe96cb865663444ee0191763302d8ceb0eecd0f3a4ba94eed2faeb81cc02a` after. Its original receipt is retained (SHA-256 `89b42e2b492be47dcb07c94f30e779cc4ce2f8162612d16d0f6b9c9fe7007418`).

A separate review agent independently accepted the one-line fixed count change in `tests/test_final_release.py` before the test pin was renewed. All other test bytes, including the full-tree classifier invocation, scanner errors, missing and unresolved records, duplicate checks, source-pin checks and false-publication assertion, matched. The test SHA-256 changed from `d28b534949b1a9997900175e458fffab748231f5295e4e53e35915c2bab3ed89` to `c205c298c1619ad88838a45c0dd6b20bac46c20fd1fadf54e755c3f9f77cc2be`. The final map contains 104 valid pins, with SHA-256 `78658f427ed47e71e3063ab0e07255901e4a565ac62eb50f43ac344dae3ba15b`. [Exact findings, pin renewal and review digests](applied-source-review-amendment.json)

Bandit 1.8.6 on CPython 3.11.11 originally observed 64 findings and zero scanner errors in `src` and `scripts`. Its report SHA-256 is `b523c58612033d96b1bed3b5f429d0d3d5969b6f5a4f333167c235e461314b78`. The original classifier exited 2 and recorded `REVIEW_REQUIRED`, 59 matches, five unresolved findings and zero missing anchors. Its SHA-256 is `3836d3bce6df04b850eee41771192613202662afa83e740e253b5cb6947c6387`. The continuation preserved both originals and verified that all 64 scanned Python input files retained their scope and bytes.

The maintainer added these exact finding-specific dispositions, each LOW severity and HIGH confidence, for `scripts/verify_release.py`. All 59 earlier active dispositions and all archived entries were preserved.

| Rule and line | Disposition | Experimental scope and residual risk |
| --- | --- | --- |
| B404 · 11 | reviewed_import | The import enables the separately reviewed Git and GnuPG boundaries. Importing the module launches no process. |
| B603 · 204 | accepted_lab_residual | The GnuPG call uses structured argv, fixed temporary names, stdin, offline-oriented options, a timeout and explicit status/exit checks. Processing still requires trusted GnuPG and safe handling of supplied cryptographic inputs. Operating-system isolation remains unestablished. |
| B607 · 204 | accepted_lab_residual | GnuPG resolution through PATH makes tool and environment trust prerequisites. A substituted executable could fabricate results. |
| B603 · 221 | accepted_lab_residual | Git uses structured argv for local reads and ref-format checks, restricts configuration, replacement objects, lazy fetch and prompts, and checks object identities. Trusted Git and a trusted caller-designated object store remain prerequisites. |
| B607 · 221 | accepted_lab_residual | Git is resolved through the caller's PATH or os.defpath when PATH is absent. Substitution would invalidate the correspondence check's assumptions. |

The unchanged classifier exited 0 against the retained report and final approved baseline. It returned `REVIEWED_LAB_BASELINE`, 64 reviewed, zero unresolved, zero missing reviewed anchors, zero changed source paths and all authority flags false. SHA-256 of the separate reclassification receipt is `98ff8c3d06bf628f15161a0326e4f84184e7d059ac7195082e02f0b0409c83e4`.

## Regression and historical compatibility

The earlier eight exact-source tests used synthetic observations assembled from the 59 active entries in the prior 104-pin baseline. The amended assertions used synthetic observations from the amended 64-active-finding baseline. The preserved Bandit report was classified separately against that same on-disk baseline. The earlier standalone verifier selection passed 25 and excluded one, inventory compatibility passed seven, and reduced minimal and telemetry selections each passed 79 and excluded one. Their original Ruff and offline lock records passed.

The continuation ran exact, pre-inspected test IDs using locked local environments and a clean candidate export.

| Selection | Discovered | Selected | Executed | Passed | Skipped | Failed / errors | Filtered after loading | Static NOT_RUN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Exact-source | 8 | 8 | 8 | 8 | 0 | 0 / 0 | 0 | 556 |
| Reduced minimal | 80 | 79 | 79 | 79 | 0 | 0 / 0 | 1 | 485 |
| Reduced telemetry | 80 | 79 | 79 | 79 | 0 | 0 / 0 | 1 | 485 |

The static catalog lists 564 test definitions from source syntax without importing omitted modules. Static NOT_RUN includes exclusions and all definitions outside the selection. The exact-source run overlaps both regressions. The prohibited `test_nested_change_rejected_before_any_ref_update` was omitted before loading. `test_t6_real_gpg_rejects_unverifiable_material` was loaded and filtered in each reduced regression. The executed selections include the 25 controlled verifier cases, seven inventory cases, registry v1, approval policy, path checks, collection contract and both integrated historical replay tests. No broad discovery ran.

Additional omitted key-generating paths include the approval envelope, local approval, autonomy, governance, hardening, registry v2 signing and RC4–RC6 signing fixtures, the ordinary operational signing and telemetry-workflow fixtures, and helper-driven changeset, historical audit, evidence patch, intent and trust fixtures. Full operational and qualification-metadata generators and fresh historical PAY fixture production also generate synthetic keys. The continuation retains the exact selected and static NOT_RUN IDs and identifies the associated modules.

The historical PAY audit verified integrity and policy replay under the explicit historical RC1 profile, with current authorization and merge authority false. Its current-profile control refused the retained fixture. Historical-v1 bundle and integrated replay checks passed. All six report comparisons passed. Four AMGB reports were regenerated in the continuation. Two operational reports were compared against previously regenerated, checksum-verified outputs applicable to the unchanged operational sources and fixtures. The fresh bounded missing-assertion operational replay matched its archived row with a simulated transport and an existing public key. The bounded metadata and telemetry-provider checks passed, as did scoped Ruff and offline lock consistency.

## Provenance and governance

The separate owner-only continuation package `increment-05c-continuation-20261201T035720Z` retains the exact count diff, the independent review, the test catalog, complete execution receipts, the committed-export checks and the detached checkpoint receipt when available. The earlier incomplete record stays intact. Its 102-entry manifest SHA-256 is `759e09b43554b3aa1bd3ac9efe80f85dcc3486691d6c6c8f46aa925ffdde3ec7`. Raw workstation logs and private paths stay outside this repository. This qualification retains synthetic-signer evidence and makes no off-host retrieval claim.

Future reconciliation must preserve both the Increment 05C count of 64 and Increment 06's isolation of the focused diagnostic tests alongside the full-tree qualification assertion in `tests/test_final_release.py`. The combined file requires a newly reviewed source identity and combined-tree regression.

| Property | State |
| --- | --- |
| F-01 | PARTIALLY_REMEDIATED |
| F-02 | REMEDIATED_WITHIN_TESTED_SCOPE |
| F-03 | OPEN |
| F-04 | REMEDIATED_WITHIN_TESTED_SCOPE |
| F-05 | REMEDIATED_WITHIN_TESTED_SCOPE |
| F-06 | OPEN |
| F-07 | OPEN |
| automated_qualification | REVIEW_REQUIRED |
| integration_authorized, publication_ready, production_ready, merge_authority, execution_authorized | false |
| First push | BLOCKED |
| Draft PR | NOT_CREATED |

Fresh Gitleaks, network advisory audits, Docker and remote CI remain NOT_RUN. The genuine OpenPGP qualification and its synthetic key generation were outside the continuation.
