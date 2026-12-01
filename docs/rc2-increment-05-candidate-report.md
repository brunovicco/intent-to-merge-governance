# RC2 Increment 05A — Independent review remediation

**Prepared for focused independent follow-up.** The maintainer accepted the Increment 05 review recommendation **ACCEPT WITH REQUIRED CONDITIONS**. ADR 0007 remains the accepted architecture. R05-01 through R05-03 are addressed within the ordinary functional scope. Genuine OpenPGP integration is **NOT_RUN**.

## Baseline and evidence

| Identity | Value |
| --- | --- |
| Development branch | `hardening/rc2` |
| Starting commit | `c9e6dac11cb224f10b8865cdbbc7c8e3ff5a63f4` |
| Starting tree | `6098b24a796354ccb229d0ed61991f0988e2339a` |
| Frozen RC1 and peeled tag target | `3498db8c0ccb7dc5a677901de59a90c906ce1a19` |
| Frozen RC1 annotated tag object | `9cb42cb9b0e1737454477dc4718287317ef722ad` |
| Preserved private checkpoint | `4cd288af31c86b5c44134c4d4d74c70ac3b24bb5` |

Before editing, the four worktree paths matched the independently reviewed manifest and retained copies byte for byte. Both checksum lists passed, covering all 26 implementation entries and all 17 independent review files. The original candidate, original execution records, independent review and its raw evidence remain at their retained identities in `increment-05-release-authenticity` and `increment-05-independent-review`. The worktree still has the same four paths pending addition, with no staged or tracked changes relative to the starting commit.

The independent reviewer disclosed a single invocation of `git verify-commit c9e6dac` against the maintainer's configured keyring. The reviewer reported seeing only the signature-made and RSA key lines naming `595963A6…285E`. This constitutes a retained packet observation. A successful verification result and exit status are unavailable. Increment 05A did not repeat the invocation or touch the signing environment.

## Exact corrected candidate

All paths are additions to the starting tree and replacements of bytes in the independently reviewed candidate. The detached `candidate-manifest.json` in the maintainer-only `increment-05a-independent-review-remediation` package is part of this deliverable. It records full before and after SHA-256 digests and byte counts for **all four paths**, including this report. Its placement keeps the report digest free of self-reference. The package holds the exact candidates and `candidate-delta.patch` against the reviewed bytes.

| Path | Reviewed bytes | Corrected bytes | Corrected SHA-256 |
| --- | ---: | ---: | --- |
| `docs/adr/0007-release-authenticity.md` | 10563 | 12103 | `923aed620dcb301d4a132e7917d2e6c935b7e8de63e21b5110e8604e139d47c9` |
| `docs/rc2-increment-05-candidate-report.md` | 9804 | See detached manifest | See detached manifest |
| `scripts/verify_release.py` | 18421 | 19633 | `a4b075d96473e27d6ffb5a00496cc9b00b21bb849811cf93f991fb7112706bb8` |
| `tests/test_verify_release.py` | 17206 | 29433 | `059066bbdd12d92f49343b63abc2be767f258a7431c9e8f5bc0a3d2454164bd5` |

## Required corrections and documentation

- **R05-01 · implemented and functionally exercised.** A zero GnuPG exit is required along with exactly one ordered `NEWSIG`, `GOODSIG` and `VALIDSIG`, and no existing negative disposition. `GOODSIG` must carry the actual signing key's full fingerprint or appropriate long key ID. The user ID carries no trust. `VALIDSIG` supplies the signing fingerprint and secondary association when signing uses a subkey. Only its full primary fingerprint can match the recipient's designation. Class `00` and SHA-256, SHA-384 or SHA-512 are still required. The manifest and tag each have explicit, separate trust inputs. The status ordering and key-ID correlation are based on the documented interface and GnuPG 2.4.7 source. Real status sequences, including expiry and revocation, remain pending integration validation. [GnuPG status interface](https://github.com/gpg/gnupg/blob/gnupg-2.4.7/doc/DETAILS) · [Signature status emission](https://github.com/gpg/gnupg/blob/gnupg-2.4.7/g10/mainproc.c) · [Key-ID derivation](https://github.com/gpg/gnupg/blob/gnupg-2.4.7/g10/keyid.c)
- **R05-02 · implemented and functionally exercised.** Expected ZIP opening and member stream failures, including `EOFError`, result in exit 2 and structured JSON `FAIL` with an error and all authority flags false. Malformed JSON and TOML and invalid project metadata follow the same contract. The CLI no longer catches generic type, key or runtime failures. The verifier authenticates the archive snapshot before opening it and reads member bytes without extraction.
- **R05-03 · implemented and functionally exercised.** The acceptance trace below covers the focused additions and retained contracts. Limits use small fixture sizes or temporary constant overrides with production defaults intact.
- **R05-04 · clarified.** With a trusted Git store, both Git flags become true only after the commit/tree check and full archive correspondence succeed. Without it, both are false. They describe the same combined check and count as one assurance result.
- **R05-06 · clarified.** ADR 0007 specifies the producer's responsibility for an inventory-selected ZIP and matching detached inputs, and the recipient's exact format, tooling and independently designated trust inputs. Ordinary `git archive --format=zip` output is outside the supported profile. A reference producer remains deferred.
- **R05-07 · addressed for new evidence.** The execution index records exact argv, working directory, environment, UTC timestamps, exits and stdout/stderr identities. The original records' missing environment observations cannot establish what source was imported. The new validation prepends the intended tree to `PYTHONPATH` and records the actual import location. The new run and its first attempt are separate from the earlier original and independently reproduced records.
- **R05-08 and R05-09 · advisory observations retained.** Trusted Git must support `--no-lazy-fetch`. A Git failure still yields the generic trusted-input error. The reviewed sibling `release_inventory.py` remains part of the trusted recipient input.

## R05-05 · read-only inventory assessment

`verify --require-lock` checks the current inventory profile and project version, requires the lock to be inventoried and present, and compares the full allowed file set against recorded byte counts and digests. `seal-lock` has a different purpose. It accepts exactly one extra file, a previously uninventoried `uv.lock`, with no missing or modified files. It requires a successful `uv lock --check`, rechecks the file set for stability and then records the lock before verifying. The current inventory already contains `uv.lock`. The four candidate additions are outside that command's contract. Changing an existing lock would be a modified-file delta and also fails the precondition.

Increments 03 and 04A separately authorized development inventory regeneration for the complete checkpoint. Their records show a new root inventory describing the exact tracked file set (except the inventory itself), preservation of the prior inventory at its original commit and read-only checking of the resulting checkpoint. Read-only Git inspection confirmed 797 → 808 → 820 entries for distribution, Increment 03 and Increment 04A. All three contain identical lock bytes and the same sealing-tool bytes. The evidence confirms the regeneration procedure and output, but the original regeneration command is unavailable in the inspected records. The precedent supports another separately authorized inventory identity with the lock intact. The existing tool's read-only verifier supports that identity. Its `seal-lock` CLI has no general renewal mode and no change to it is needed for the established procedure. [Increment 03 authorization](rc2-increment-03-final-qualification/MAINTAINER-DECISION.md) · [Increment 03 provenance](rc2-increment-03-final-qualification/provenance.md) · [Increment 04A authorization](rc2-increment-04a-final-qualification/MAINTAINER-DECISION.md) · [Increment 04A provenance](rc2-increment-04a-final-qualification/provenance.md)

For the current four-path candidate alone, the hypothetical new inventory covers **824 entries**, with four added records, zero missing or modified file records and an unchanged lock. The root inventory itself receives a new identity and is excluded from its own entries. A later source-review baseline amendment would additionally modify that document's inventory record. Any future qualification files would require their own approved delta. A separate maintainer decision must authorize the exact finalized selection and resulting new inventory, with a read-only verification of that selection and preservation of the prior inventory. This assessment wrote no inventory and ran no real seal operation.

## Actual validation

Environment for the final checks was macOS arm64, Python 3.11.11, Git 2.49.0, GnuPG 2.4.7 (version only), libgcrypt 1.11.0, cryptography 50.0.2, OpenSSL 4.0.3 and zlib 1.2.12. `execution/environment.stdout` lists the resolved executables, imported source and installed dependency versions. The final command and result records are in `execution/`. The first attempt exposed an overly specific ZIP diagnostic regex and a missing import in the environment capture. Both were corrected and the first attempt is retained separately.

| Requirement / acceptance | Observed scope |
| --- | --- |
| 05-1 / T1 · C01, C02, C08 | Isolated manifest validation rules and diagnostics, including boolean byte count, BOM, duplicate fields and qualification IDs, invalid profile, uppercase digest and target mismatch. Exact original and changed bytes were observed at the controlled verifier boundary. |
| 05-2 / T2 · C03, C04 | Explicit identity and trust substitutions, exact-one positive status records, ordering, status-key conflicts, primary and signing subkey results, supported digest and class, and negative dispositions. All signature decisions used controlled records. |
| 05-3 / T3 · C05, C08 | Verify-before-ZIP ordering, independent archive and expanded caps, per-file and count caps, unsafe or unselected members, archive and inventory binding, and member content. |
| 05-4 / T4 · C06, C07, C08 | Local SHA-1 and SHA-256 Git objects, format mismatch, missing commit/tree/tag, Git modes and blob identity, direct annotated tag target, exact tag payload split and independent tag trust. The fixture tag has placeholder armor. |
| 05-5 / T5 · C09 | Seven inventory unit tests, explicit historical PAY and both integrated replay tests passed. Six regenerated reports matched the archived bytes. |
| 05-6 / T6 · C10 | Fake-GnuPG CLI success with false authority flags, missing tooling or inputs, GnuPG argv and private input copies, structured archive and stream failures, and propagation of unexpected internal errors. |

| Recorded check | Exit | Actual result |
| --- | ---: | --- |
| Corrected verifier selection | 0 | 25 passed. The existing real-GnuPG negative test was deselected. |
| Inventory, explicit historical PAY and integrated replay tests | 0 | 10 passed, including both integrated paths. Inventory sealing tests use isolated temporary fixture inventories and stub the resolver invocation. |
| Historical AMGB and operational fixture replay | 0 each | Both commands ran successfully. Operational replay uses an ephemeral fixture key and simulated transport. |
| Six `cmp` checks | 0 each | AMGB `report.json`, `report.html`, `scenario-matrix.csv`, `strategies.csv`; operational `report.json` and `report.html`. All six byte comparisons matched. Full digests and byte counts are in `execution/historical-byte-comparison.json`. |
| Candidate exact-source assertions | 1 | Six passes and the expected failures `test_exact_baseline` and `test_source_without_diagnostic_requires_review` with all four candidate paths present. |
| Baseline exact-source control | 0 | Eight passes on a separate pristine starting-commit export. |
| Candidate inventory verification | 2 | Expected failure with 820 expected and 824 actual, the four candidate paths extra and no missing or modified files. |
| Baseline inventory control | 0 | 820/820, including the lock. |

All 102 current pins match their source bytes. Their sorted compact JSON map has SHA-256 `18f8ce361e5496d229a4526a25097fa64d16064cc408790f398d1877d2db9275`. The candidate adds exactly two unpinned Python files, `scripts/verify_release.py` and `tests/test_verify_release.py`. The source gate therefore requires review and the second assertion sees both paths in addition to its deliberately mismatched application pin. A separately authorized review of the final Python bytes would add two pins at the corrected digests above for an expected total of 104 with no changes to existing pins. The exact-source tests use fixture scanner data. Reviewer-predicted Bandit findings remain unconfirmed pending an authorized actual scan. Full-suite qualification was outside the targeted run.

## Outstanding genuine OpenPGP integration

Controlled subprocess receipts and fake-GnuPG CLI inputs establish application behavior. The locally written Git objects establish Git object and payload handling. Actual cryptographic validity, signer/subkey attachment, exact-byte binding, the real signed-tag path and clean recipient behavior each require integration evidence. The independent review's seven outstanding requirements are preserved.

| # | ADR acceptance | Required integration evidence |
| ---: | --- | --- |
| 1 | 05-1/T1 · C02, 05-2/T2 · C04 | A real detached binary-document signature over a synthetic manifest passes with the designated primary signing. |
| 2 | 05-2/T2 · C04 | A real signing subkey passes under its designated primary. The result reports the full primary and signing subkey association. |
| 3 | 05-1/T1 · C02, C08, 05-2/T2 · C04 | A one-byte manifest change produces real `BADSIG` and refusal. A different primary and short or absent designation each refuse. |
| 4 | 05-2/T2 · C04, 05-1/T1 · C08 | Record actual status streams and verify refusal for expired keys, revoked keys or subkeys, SHA-1, class 01, two signatures and missing public key (`NO_PUBKEY`). Confirm positive requirements and negative dispositions against those streams. |
| 5 | 05-4/T4 · C07, C08 | Verify a genuinely signed annotated fixture tag under tag trust, reject the manifest signer as tag signer and reject an altered tag message. |
| 6 | 05-6/T6 · C10, 05-2/T2 · C04 | A clean offline recipient run with real GnuPG, real signed inputs, empty `HOME` and a conflicting `GNUPGHOME` passes without writing to a user keyring or agent. |
| 7 | 05-2/T2 · C04, 05-6/T6 · C10 | Record the GnuPG version for actual integration evidence. The locally observed tool version is 2.4.7. |

External signer identity and authoritative key discovery require their own independently authenticated full-fingerprint channel. Both remain unresolved under F-07. The scope of a future qualifying verification is the signature over the bytes under the recipient's designated primary and supplied key material. Current revocation state, trusted signing time, actual release authenticity and custody are outside the demonstrated scope.

## Governance disposition

| Property | State |
| --- | --- |
| `automated_qualification` | `REVIEW_REQUIRED` |
| F-01 | `PARTIALLY_REMEDIATED` |
| F-02, F-04, F-05 | `REMEDIATED_WITHIN_TESTED_SCOPE` |
| F-03, F-06, F-07 | `OPEN` |
| `integration_authorized`, `publication_ready`, `production_ready`, `merge_authority`, `execution_authorized` and all execution authority claims | `false` |
| Genuine OpenPGP integration and previously restricted activities | `NOT_RUN` |
| First push | `BLOCKED` |
| Draft PR | `NOT_CREATED` |

The four-path candidate, its before/after identity and raw execution evidence are prepared for focused independent review. Exact-source renewal, inventory renewal and real integration evidence still require separate authorization.
