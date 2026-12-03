# ADR 0002 — Represent finding assessments and maintainer decisions in qualification evidence

## Status

Accepted for RC2 Increment 01B.1 finding disposition capture and audit only. The focused independent review recommended **ACCEPT WITH REQUIRED CONDITIONS**. The maintainer explicitly accepted Alternative B and the documented experimental limitations. [Maintainer decision](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/rc2-increment-01b1-local-qualification/MAINTAINER-DECISION.md) · [Residual limitations](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/rc2-increment-01b1-local-qualification/residual-limitations.md)

## Date

2026-11-29

## Context

RC2 Increment 01 preserves a redacted Gitleaks observation, the classifier's `REVIEW_REQUIRED` result, an assessment identifying the observed value as a source integrity digest, and a later local decision record asserting maintainer acceptance of that exact false-positive assessment. The classifier recognizes four predefined public fixture-key observations. The individual decision has no supported automated consumer. Earlier qualification documents capture the assessment pending approval. The later checkpoint captures the human decision and the same automated result. Both records describe their respective checkpoints. [Local-only evidence — recorded Gitleaks disposition](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/rc2-distribution/provenance.md#rc2-increment-01b1-final-review) (artifact `results/rc2-increment-01b1-final-review/historical/MAINTAINER-GITLEAKS-DECISION.md`) · [Gitleaks classifier](../../scripts/review_gitleaks.py)

The existing architecture already separates exact evidence, review, policy evaluation and authority. Its source-review renewal demonstrates scoped decisions with retained observations. Its historical replay and approval profiles demonstrate versioned interpretation and purpose-bound authority. Finding disposition belongs in **local qualification evidence governance**, where those responsibilities already exist. [Architecture](../architecture.md) · [Source qualification](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/rc2-increment-01-qualification/source-qualification.md)

## Decision

Adopt **Alternative B** for local finding disposition capture and audit. Add two versioned records to the existing qualification evidence model. A **finding assessment** states a reviewer's self-declared interpretation of one exact observation and cites supporting evidence. A **human decision** records an action with asserted maintainer attribution on one exact assessment, including the declared actor, rationale, scoped purpose, recorded UTC time and provenance. Record subsequent decisions and withdrawals as linked records. Preserve source, report, classifier and qualification records together with their original semantics.

Use a local, read-only audit view. The v1 validator checks recorded provenance by content digest. It makes no claim about independent custody, identity verification or decision authority. A separately approved future qualification profile could consume validated dispositions and produce its own traceable evaluation under explicit rules. An acceptance records asserted maintainer agreement with the exact assessment. A distinct policy decision is required for each qualification consequence. Release and execution authority remain with their respective gates.

## Alternatives considered

| Criterion | A. External manual record | B. Linked records in existing qualification governance | C. Dedicated finding-disposition domain |
| --- | --- | --- | --- |
| Architectural consistency | Fits the current handoff and leaves qualification inputs as they are today. | Extends existing evidence, review and replay patterns. | Makes sense if several products eventually need a shared disposition service. |
| Separation of responsibilities | Humans manage assessments and decisions externally. The scanner and classifier remain independent. | Distinct records for observation, classification, assessment, decision and later policy evaluation in one audit trail. | A dedicated owner governs the lifecycle. Contracts with qualification and authority owners must also be maintained. |
| Accountability | Depends on external identity controls and manual linkage. | Records asserted reviewer and maintainer attribution, provenance and purpose against exact evidence. | Can enforce stronger delegation and approvals with an independently administered workflow. |
| Auditability | Reviewers reconstruct facts across notes and reports. | Digest links, explicit lifecycle state and pinned evaluation inputs support reproducible audit. | Supports centralized reporting. Cross-system evidence and ordering must reconcile. |
| Historical compatibility | Historical contracts stay intact. External links need retention. | Additive profile alongside existing contracts. Historical records retain their original meanings and trust levels. | An adapter and long-term versioned exports are needed to preserve interpretation after system changes. |
| Operational complexity | Low setup cost. Cross-checking and expiry tracking are manual. | Bounded local record validation and review. Any future qualification consumption has a separate approval and rollout. | Higher operational cost for identity integration, storage, synchronization and recovery. |
| Maintenance cost | Low software cost. Human reconciliation grows with volume and recurrence. | Modest initial contract, validator and test effort. Future scanner support adds bounded mapping and test work. | Highest ongoing cost for policy, lifecycle, integrations and service ownership. |
| Limitations | Decision and automated outcome remain disconnected; missing, stale and conflicting records require manual review. | Exact binds require re-review on drift. The local trust model limits assurance and cross-team use. | A new control plane duplicates existing controls at current scale and creates more failure modes. |
| Impact on existing qualification contracts | Existing gate and exits continue as recorded. Formal handling requires a later decision. | Existing gate and exits stay intact during capture and audit. Any formal consumption uses a separately approved profile. | Qualification needs a new integration interface and a defined response to service failures or stale data. |

A is a viable interim workflow and the existing decision remains valid within its documented scope. B addresses the linkage and lifecycle gap with the smallest extension consistent with current trust boundaries. Revisit C if independently administered teams need shared delegation, coordinated expiry or multi-repository lifecycle guarantees that local evidence cannot provide.

## Consequences

Each reviewer can trace the decision to the exact observation, reviewed artifact and rationale. Later evidence and lifecycle events can change current applicability while historical evaluations remain reproducible. Strict binding creates review work for reruns and source drift. The first increment can measure that workload without changing any gate. [Design and requirements](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/rc2-increment-01b1-finding-disposition.md)

## Security and privacy impact

Retain original scanner output under existing evidence access controls. Refer to redacted evidence and record only the metadata required to identify the observation. Treat attribution as self-declared and check evidence integrity through digests. The capture-and-audit profile validates bytes and record relationships. Finding-disposition records are purpose-bound to local qualification governance and carry no execution, integration, merge, publication or production authority.

## Operational impact

The local evidence reader is deterministic and adds no runtime dependencies. Policy consumption, if approved later, needs its own specification, compatibility checks and treatment of missing or invalid evidence.

## Follow-up

Any policy consumption needs a separate maintainer decision. Define trusted provenance, permitted roles, scoped applicability and lifecycle completeness before a future policy relies on a record. Increment 02 scope is proposed separately for consideration. [Increment 01B.1 design](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/rc2-increment-01b1-finding-disposition.md)
