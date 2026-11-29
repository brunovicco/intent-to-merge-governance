# RC2 Increment 01B.1 — Finding disposition capture and audit

Alternative B is accepted for local finding disposition capture and audit only. The profile records an assessment and a decision on one exact observation with self-declared reviewer and maintainer attribution. [ADR 0002](adr/0002-finding-disposition-governance.md) Those records are available independently of the automated classifier output and qualification checkpoint.

## Domain model and responsibilities

| Record | Required fields and responsibility |
| --- | --- |
| Observation | The evidence custodian records the scanner name and version, scan context, candidate and scan snapshot references, original report reference and exact entry, artifact reference, rule, and line/column span. The classifier result is a separate evidence reference when available. |
| Assessment | The assessment records the observation content ID, self-declared reviewer attribution, UTC timestamp, conclusion, rationale and at least one supporting evidence reference. Supported conclusions are `false_positive`, `confirmed_concern`, and `indeterminate`. |
| Decision | The decision records the assessment content ID, asserted maintainer attribution, UTC timestamp, action, rationale, provenance reference, fixed audit purpose and optional predecessor. Actions are `accept`, `reject`, `request_review`, and `withdraw`. Acceptance records asserted agreement with the assessment, including a confirmed concern where applicable. |
| Audit view | The auditor verifies the bundle structure, links and referenced bytes. The view lists the records and their asserted attribution. It reports `recorded_provenance_only` for decision assurance. |

An evidence reference contains `path` relative to a caller-supplied evidence root and `sha256` for the file's original bytes. Use a redacted scanner report and supporting evidence. The custodian records the scan mode, rules/configuration and run identity in the referenced scan context. It also supplies the relationship between the candidate, scan snapshot and affected artifact. The verifier checks the linked bytes and entry selection. Interpretation of scanner-specific fields and external records remains with the reviewer.

A report entry is an object at a zero-based index in a root array or in a named top-level array (for example `results`). The report digest pins the whole file and the entry digest pins its canonical JSON value. A duplicate reference to the same scan context, report and entry is rejected. Scanner, rule, location and artifact are recorded metadata. To capture an observation again after a source or run change, record a new exact binding. The historical observation and decisions keep their original IDs.

Revisions use a new assessment record. A successor decision can refer to that assessment when it addresses the same observation. Decision histories have one root per observation and at most one successor per record. Successors use strictly later timestamps. Withdrawals refer to a predecessor and use the same assessment. The audit view sorts decisions by recorded UTC timestamp, breaking ties by decision content ID. Observations and assessments appear in bundle order. Save a new bundle when appending records and retain the earlier bundle to read its original history. The reader detects missing referenced predecessors and conflicting successors within the bundle.

## Interfaces

Import `intent_merge.finding_disposition` in a local capture tool or Python session. Construct a bundle with the following required keys. Field names and realistic synthetic values are shown in the [functional fixture](../tests/test_finding_disposition.py).

| Interface | Behavior |
| --- | --- |
| `record_id(record)` | Computes SHA-256 over the repository's canonical JSON representation. Use this for entry hashes, observation links, assessment links and predecessor links. File references use raw file bytes instead. |
| `encode(bundle)` | Validates record fields and relationships. Returns canonical UTF-8 JSON with a trailing newline. The caller saves it as a separate capture artifact. |
| `decode(data)` | Reads a v1 bundle from UTF-8 JSON bytes and checks record structure and relationships without current external state. |
| `audit(bundle, evidence_root)` | Checks referenced files and report entries and returns a JSON-ready view with content IDs. It reads evidence without modifying it. |

The top-level object contains `profile: "itm-finding-disposition-v1"` and arrays named `observations`, `assessments`, and `decisions`. Every record field is explicit. Use JSON null for `report_collection` when the report itself is an array, for `classifier_result` when unrecorded, for both columns when unavailable, and for `predecessor` on the first decision. Timestamps use `YYYY-MM-DDTHH:MM:SSZ`. Paths use normalized relative components and regular files beneath the evidence root. Duplicate JSON properties and unsupported profiles are rejected.

With evidence files under a local directory, run the read-only audit from a locked checkout.

```sh
uv run --locked python -m intent_merge.finding_disposition capture.json --evidence-root ./evidence
```

The command prints a JSON view and exits 0 when the bundle validates. Invalid data or missing evidence returns exit 2 and no view. Python callers can inspect validation errors directly. The view lists the classifier artifact reference alongside the observation. Read that artifact under its own contract to see the automated status. Keep captured rationales free of matched secret values. The audit omits original report entry bodies.

## Requirement-to-test traceability

| Requirement | Functional evidence |
| --- | --- |
| Record an assessment independently | `test_valid_assessment_without_decision` |
| Record a separate decision, rationale and provenance | `test_valid_decision_round_trip_and_provenance` |
| Enforce fields, versions, formats and record relationships | `test_every_record_field_is_required`, `test_invalid_profile_values_and_json`, `test_missing_relationship_and_early_decision` |
| Read historical snapshots and detect inconsistent lineage | `test_history_remains_readable_after_withdrawal`, `test_conflicting_and_broken_history` |
| Pin the exact report entry and verify supporting and classifier evidence | `test_report_entry_binding_and_duplicate_observation`, `test_evidence_validation_detects_drift_missing_files_and_symlinks`, `test_classifier_result_digest_mismatch_rejects_audit` |
| Preserve original records and the automated result | `test_audit_cli_preserves_observation_and_automated_result` and existing static-review and qualification regressions |
| Keep report entry bodies out of CLI output | `test_audit_cli_omits_synthetic_report_value` |
| Return failure for incomplete capture | `test_audit_cli_returns_error_for_invalid_capture` |

## Compatibility and residual limitations

The new profile is standalone. Existing scan formats, classifier outputs and exit codes, source-review requirements, historical replay inputs and acceptance semantics, qualification records and authority gates keep their existing contracts. Increment 01's earlier pending assessment and later record of asserted maintainer acceptance remain readable in their archived formats. This increment keeps those records in place and exercises v1 capture with synthetic fixtures. [Increment 01 status](rc2-increment-01-qualification/qualification-status.json) · [Local-only evidence — recorded Gitleaks disposition](rc2-distribution/provenance.md#rc2-increment-01b1-final-review) (artifact `results/rc2-increment-01b1-final-review/historical/MAINTAINER-GITLEAKS-DECISION.md`)

Evidence digests prove byte integrity relative to supplied references. The local reader relies on the caller's custody of the bundle and evidence directory. It cannot prove an actor's identity, authority or organizational independence, or detect removal of an unreferenced tail of decision history. It assumes files are stable during audit and checks references without interpreting scanner or provenance formats. The audit reports historical records without resolving current applicability, expiry, risk acceptance or eligibility for any gate. Existing Increment 01 residuals remain in force. [Preserved residual register](rc2-increment-01-qualification/residual-limitations.md)

## Proposed Increment 02 scope

Keep capture and audit as a local evidence tool. Subject to maintainer approval, Increment 02 could define an independently reviewable authority and provenance contract, retention and history-completeness checks, and a read-only compatibility exercise against preserved evidence. Decide separately whether formal qualification consumption is needed. Scope independent Increment 02 work on its own merits. This proposal confers no approval to begin those changes.
