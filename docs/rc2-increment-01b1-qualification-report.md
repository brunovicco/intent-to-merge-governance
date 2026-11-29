# RC2 Increment 01B.1 — Local capture-and-audit validation

This corrected edition retains the original validation results. [Local-only evidence — original report, preserved byte for byte](rc2-distribution/provenance.md#rc2-increment-01b1-final-review) (artifact `results/rc2-increment-01b1-final-review/historical/rc2-increment-01b1-qualification-report.md`)

## Baseline and scope

Validated on `hardening/rc2-evidence-qualification` at HEAD `3498db8c0ccb7dc5a677901de59a90c906ce1a19`. Before adding files, all 743 entries of the Increment 01 development manifest matched their recorded sizes and SHA-256 digests. The local checkpoint archive also contains the frozen root release inventory, for 744 files total. Its SHA-256 is `4bb2997a5335db33f1507c1b70d46514e7de08c6f2a33afba0e37ded0dc7c56f`. [Local-only evidence — verified checkpoint archive](rc2-distribution/provenance.md#rc2-increment-01b1-final-review) (artifact `results/rc2-increment-01b1-final-review/historical/increment-01-development-checkpoint.tar.gz`) · [Local-only evidence — checkpoint metadata](rc2-distribution/provenance.md#rc2-increment-01b1-final-review) (artifact `results/rc2-increment-01b1-final-review/historical/checkpoint.json`) · [Increment 01 qualification checkpoint](rc2-increment-01.md) · [Local-only evidence — original Increment 01 qualification report](rc2-distribution/provenance.md#rc2-increment-01b1-final-review) (artifact `results/rc2-increment-01b1-final-review/historical/INCREMENT-01-QUALIFICATION-REPORT.md`)

## Actual local results

The existing CPython 3.11.11 environment was used with telemetry enabled for the full suite. The offline lockfile check passed and installed package versions matched `uv.lock`.

| Check | Result |
| --- | --- |
| New synthetic capture-and-audit tests | 11 passed, 0 failed, 0 skipped. [Local-only evidence — output](rc2-distribution/provenance.md#rc2-increment-01b1-final-review) (artifact `results/rc2-increment-01b1-final-review/historical/focused.log`) |
| Existing security remediation regression | 5 passed, including scoped public-key review and empty-report handling. [Local-only evidence — output](rc2-distribution/provenance.md#rc2-increment-01b1-final-review) (artifact `results/rc2-increment-01b1-final-review/historical/security-regression.log`) |
| Exact-source assertions on archived Increment 01 tree | 8 passed. [Local-only evidence — output](rc2-distribution/provenance.md#rc2-increment-01b1-final-review) (artifact `results/rc2-increment-01b1-final-review/historical/baseline-exact-source.log`) |
| Exact-source assertions on Increment 01B.1 tree | 6 passed, 2 failed. See below. [Local-only evidence — output](rc2-distribution/provenance.md#rc2-increment-01b1-final-review) (artifact `results/rc2-increment-01b1-final-review/historical/current-exact-source.log`) |
| Full locked-version suite with telemetry required | 461 passed, 2 failed, 0 skipped in 143.763 s. Both failures are the exact-source assertions listed above. [Local-only evidence — output](rc2-distribution/provenance.md#rc2-increment-01b1-final-review) (artifact `results/rc2-increment-01b1-final-review/historical/regression.log`) |
| Targeted Ruff E/F, excluding E501, and Git whitespace checks | Passed. |
| Historical Gitleaks artifacts | The original redacted report and classifier output matched the SHA-256 references in the later local record of the asserted maintainer decision. Its automated result remains `REVIEW_REQUIRED`. |

The exact-source test `test_exact_baseline` expects the full tree to match the frozen review inventory. The unchanged classifier correctly flags the new module and test file as outside that inventory. The test `test_source_without_diagnostic_requires_review` also sees those two additions alongside the deliberately changed pin. Running the same synthetic 59-finding input against both trees produced identical reviewed, unresolved and missing findings. Only the source inventory comparison differed. Resolving that comparison on the new tree requires a separately authorized exact-source review. This local report records the capture-and-audit test results.

## Exact Git diff summary

Relative to the preserved 744-path development checkpoint, the increment adds five unstaged files, with zero edits and zero deletions. All checkpoint files matched in content and mode.

| Path | Change |
| --- | --- |
| `docs/adr/0002-finding-disposition-governance.md` | Added the scope-limited ADR for Alternative B. The original report described it as accepted. The current ADR status records the need for explicit maintainer authorization. |
| `docs/rc2-increment-01b1-finding-disposition.md` | Added domain model, interfaces, traceability, compatibility, residual limits and proposed Increment 02 scope. |
| `docs/rc2-increment-01b1-qualification-report.md` | Added this local validation record. |
| `src/intent_merge/finding_disposition.py` | Added standalone v1 capture validation and audit reader. |
| `tests/test_finding_disposition.py` | Added 11 ordinary synthetic functional tests. |

[Local-only evidence — exact git patch](rc2-distribution/provenance.md#rc2-increment-01b1-final-review) (artifact `results/rc2-increment-01b1-final-review/historical/increment-01b1.patch`) · [Local-only evidence — path and digest inventory](rc2-distribution/provenance.md#rc2-increment-01b1-final-review) (artifact `results/rc2-increment-01b1-final-review/historical/delta-verification.txt`)

## Recorded governance state

```yaml
automated_qualification: REVIEW_REQUIRED
F-01: PARTIALLY_REMEDIATED
F-02: REMEDIATED_WITHIN_TESTED_SCOPE
integration_authorized: false
publication_ready: false
production_ready: false
merge_authority: false
```

Fresh scanner executions, study reproduction, a minimal-dependency suite and policy integration were outside this local validation. Previously restricted activities remain `NOT_RUN`: formal Docker and Compose qualification, Candidate 02 Docker parity, live agents, remote operations, CI and its security workflow, Gitleaks history, network dependency advisory audit, full public-security release gate, AV-90, AV-91, both AV-92 cases, and independent Candidate 02 ZIP verification. [Preserved qualification scope](rc2-increment-01-qualification/qualification-status.json)
