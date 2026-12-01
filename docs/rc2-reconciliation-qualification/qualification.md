# RC2 Increment 05 and 06 reconciliation

The maintainer accepted both increments as complete within their tested scopes. The combined candidate retains the offline release authenticity verifier and the maintenance changes to validation interfaces, approval characterization and exact-source diagnostics.

| Input | Commit | Tree |
| --- | --- | --- |
| Common ancestor | `c9e6dac11cb224f10b8865cdbbc7c8e3ff5a63f4` | `6098b24a796354ccb229d0ed61991f0988e2339a` |
| Increment 05, `hardening/rc2` | `18237e7607dc45a0279310a5c142b8ae9c6179c2` | `98c4c06170f38e27c0fb07d9f5f8f341f62f3916` |
| Increment 06, `hardening/rc2-maintenance` | `a58f561431a34175fcb68bd6c69e7f226ef8aca6` | `ac9606d0a2e47ac050c28d1331f1e877e024a20f` |

Both parent signatures verified under the approved maintainer fingerprint `595963A633AD2B1C51CEB5128D68A79E8E42285E`. The frozen RC1 commit and tag and the private qualification checkpoint were verified and preserved. The earlier qualification records retain their original results and restrictions as of each checkpoint. [Increment 05C qualification](../rc2-increment-05c-qualification/qualification.md) · [Increment 06 qualification](../rc2-increment-06-final-qualification/local-qualification-report.md)

## Source reconciliation and review

The local three-way merge combined the Increment 06 isolated diagnostic fixtures with the Increment 05 fixed assertion of 64 reviewed findings. Git merged the test cleanly. The source baseline and generated inventory conflicted. The baseline resolution derived the pin map from the ancestor and two amendments, retained both amendment references and preserved the full Increment 05 findings array. The inventory was regenerated from the combined tracked content using the existing file walker and serialization. The evidence package retains the three-way comparison and conflict stages.

The independently reviewed test SHA-256 is `14cee9c3eb2f05a83150870560fa5804ae11a76ead38357d5c988710b394d45e`. All 104 pins match. The canonical map SHA-256 is `1231a3c0d6f8f27840d0d391869092f3d7fe4c6eb207dec1984ff8d6b18b31d1`. The classifier and all 64 active and five archived dispositions match their retained identities. A separate Codex review agent accepted the 21-file source reconciliation with no mandatory corrections. Its exact identity table and review are in the separately sealed evidence package. [Combined source-review amendment](applied-source-review-amendment.json)

Bandit 1.8.6 on CPython 3.11.11 scanned `src` and `scripts`. The fresh result contained 64 findings and zero scanner errors. Classification was `REVIEWED_LAB_BASELINE` with 64 reviewed, zero unresolved, zero missing anchors and zero changed source paths. All four classifier authority flags were false. Raw scan SHA-256 is `f44a619a235f59d4c8becd808acf3248093d173ab813854bb1e7df2774d47c00`. The classifier receipt SHA-256 is `98ff8c3d06bf628f15161a0326e4f84184e7d059ac7195082e02f0b0409c83e4`.

The retained genuine OpenPGP observations apply to the exact verifier `a4b075d96473e27d6ffb5a00496cc9b00b21bb849811cf93f991fb7112706bb8`, verifier tests `059066bbdd12d92f49343b63abc2be767f258a7431c9e8f5bc0a3d2454164bd5` and trusted inventory module `93f817461ea0fe1c291cbf4df7eee623cef6856c19b034ab30f77d0eafb6494d`. The 307-entry 05B manifest and its listed files verified locally. The retained integration used synthetic signer identities. Authenticity of actual distributed RC2 bytes, externally authenticated signer identity, production custody, and off-host retrieval remain unestablished.

## Regression and compatibility

The static catalog contains 568 test definitions. Exact IDs were inspected before loading. Each locked offline environment executed and passed 245 selected tests, with zero failures, skips and errors. The 323 definitions outside the selection are recorded individually. Both explicit exclusions stayed out of execution. The retained Increment 06 committed telemetry run covers 321 of the omitted tests through their identical relevant code, tests, fixtures and lockfile. The original focused review covers the excluded filesystem-push fixture on the same relevant bytes. Retained 05B supplies genuine OpenPGP failure evidence within its tested scope. The excluded GnuPG test method itself remains outside fresh execution. The combined run includes every shared exact-source test and all 25 permitted standalone verifier tests.

The historical RC1 PAY audit verified integrity and policy replay with current authorization and merge authority false. Its current-profile control refused the retained fixture. Historical-v1 bundle, integrated replay and bounded operational replay passed. All six archived report files matched byte for byte. Four AMGB outputs were freshly regenerated. The two operational outputs were the checksum-verified Increment 06 regenerations applicable to the unchanged operational source and fixtures. A fresh missing-assertion replay with simulated transport and an existing public key matched its archived row. Bounded metadata and telemetry-provider checks, Ruff undefined-name checks, offline lock consistency and exact inventory verification passed.

Fresh Gitleaks, network advisory audits, Docker qualification, remote CI, genuine OpenPGP integration repeats and synthetic signing key generation remain `NOT_RUN`. The separate local evidence package contains the catalog, selections and per-test results, exact-source applicability map, manifest verification, independent review and historical replay receipts. Its detached manifest and signature receipt can be used for local readback. Off-host backup and retrieval by digest remain pending.

## Governance

| Property | State |
| --- | --- |
| F-01 | PARTIALLY_REMEDIATED |
| F-02, F-04, F-05 | REMEDIATED_WITHIN_TESTED_SCOPE |
| F-03, F-06, F-07 | OPEN |
| automated_qualification | REVIEW_REQUIRED |
| integration_authorized, publication_ready, production_ready, merge_authority, execution_authorized | false |
| First push | BLOCKED |
| Draft PR | NOT_CREATED |
