# Increment 06 maintainer decision

The maintainer accepts the focused independent review recommendation, **READY FOR EXACT-SOURCE QUALIFICATION**, for the Increment 06 maintenance candidate. The review found no mandatory correction. Increments 06A, 06B and 06C are `ACCEPTED` within their reviewed maintenance scope.

## Accepted scope and benefits

- 06A. Supported validation interfaces (`is_lowercase_hex`, `split_repository_path`) replace two cross-module private imports. Compatibility aliases keep the former private names. Function bodies, validation order and error messages are unchanged.
- 06A. Existing duplicate-key behavior is characterized without a new uniqueness policy. The characterization covers configured approver, author, out-of-policy and omitted-author cases and a previously issued snapshot.
- 06B. The focused exact-source diagnostics use an isolated fixture with declared inputs and pins. The classifier, the approved baseline, the 59-finding assertion and the full-tree acceptance assertion are unchanged.
- 06C. The maintained PAY decision contract states the characterized behavior and links the authoritative Increment 04A record by a portable relative reference.

## Authorization

The maintainer authorized exact-source renewal for the five modified Python files, permitted local scanner and regression qualification, the qualification and provenance records, a new development inventory identity and one signed local maintenance checkpoint conditional on successful mandatory qualification. The maintainer preserved the Increment 05 candidate and its outstanding integration requirements.

## Scope deviation recorded

During the independent review the reviewer also ran the complete path-policy module. That run included `test_changeset_path_policy.ChangeSetPathPolicyTests.test_nested_change_rejected_before_any_ref_update`. The test creates temporary local fixture repositories, commits a nested file and performs one `git push` of a branch between two temporary local repositories. It asserts that planning rejects the change and that no fixture ref moves. The push targets a filesystem path inside a temporary directory. It is not a repository publication, a remote operation or a GitHub operation. Its original execution evidence is preserved in the review package. This qualification does not repeat the operation and excludes that one test from execution.

## Deferred and not authorized

The maintainer defers to the post-RC2 maintenance backlog the missing line-hash-only diagnostic assertion and the surviving mutation cases. The observed result was 14 of 16 selected mutants detected. It is not a repository-wide mutation score. No new mutation campaign is authorized. Increment 05 verifier improvements, registry bootstrap recovery, canonicalization consolidation and trusted-time work stay outside this checkpoint.

## Governance

`automated_qualification` remains `REVIEW_REQUIRED`. F-01 is `PARTIALLY_REMEDIATED`. F-02, F-04 and F-05 are `REMEDIATED_WITHIN_TESTED_SCOPE`. F-03, F-06 and F-07 are `OPEN`. `integration_authorized`, `publication_ready`, `production_ready` and `merge_authority` are `false`. Increment 05A is `CLOSED`, Increment 05B is `BLOCKED` and Increment 05 completion is `INCOMPLETE`. Genuine OpenPGP integration, fresh Gitleaks, network advisory audits, Docker qualification, remote CI and every previously restricted activity remain `NOT_RUN`. The first push is `BLOCKED` and no draft pull request exists.
