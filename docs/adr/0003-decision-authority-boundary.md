# ADR 0003 — Separate current policy decisions from historical replay

## Status

Accepted by the maintainer on 2026-11-29 for Increment 02 and F-05 only. The acceptance covers library correctness, interface consistency, historical compatibility, functional regression tests, and related documentation. Independent review of the resulting candidate is pending.

## Date

2026-11-29

## Context

The independent RC1 review identified two low-severity defects. F-05 concerns a library policy evaluation that can admit legacy approvals without a current request context. F-04 concerns the freshness of GitHub reviews and required checks before check publication. They share a principle of context-bound decisions, but involve different evidence, consumers and transition points. The RC2 baseline retains both code paths. The standalone original review package and raw probes were unavailable to the architecture assessment. [Assessment, source trace and plan](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/rc2-increment-02-authority-boundary.md)

ADR 0001 governs admissibility of behavioral evidence. ADR 0002 governs finding disposition capture and audit with asserted attribution only. Neither supplies the current approval context, independent human authority or execution permission. [ADR 0001](0001-behavioral-evidence-admissibility.md) · [ADR 0002](0002-finding-disposition-governance.md)

## Decision

Scope Increment 02 to F-05 and the decision contract directly needed to resolve it. Use the existing policy rules with a single current approval interpretation. Keep an internal historical interpreter reached through the existing explicit, validated evidence profiles in audit and counterfactual replay. Current rules use verified v2 envelopes and the existing caller-owned challenge workflow where single-use applies. Historical and counterfactual results retain their existing meanings and formats. Document which component owns each decision, lifecycle transition and execution boundary.

Track F-04 separately as an operational publication lifecycle increment. It should use the existing preflight and publication journal, with local mocked acceptance covering decision-relevant review/check drift at the last practical pre-request observation. Keep custody-dependent design and qualification consumption as separate decisions.

## Alternatives considered

| Alternative | Maintainability and accountability | Complexity, compatibility and cost |
| --- | --- | --- |
| Consolidate documentation and add only a guard to the shared evaluator | Low effort. Clarifies owners and can close the known input case. A mixed entry point continues to require reviewers to reason about two approval contracts. | Lowest cost. Preserves signatures and outputs with a targeted denial, but the historic switch remains coupled to current evaluation. |
| Separate current evaluation from explicit replay while sharing policy rules | One owner per approval interpretation. Existing audit owns profile validation, and the runner owns challenge consumption and execution. | Small internal refactor plus compatibility verification. Valid fresh calls and retained artifacts keep their existing semantics. Recommended. |
| Implement F-04 and F-05 together and share a lifecycle engine | One work package, with different authorities and clocks still requiring domain-specific handling. Shared state would obscure accountability for publication and replay. | Higher cost and broader regression surface in direct preflight, journal, and audit. Coordinated planning is useful. Shared execution or storage is unnecessary. |
| Build independently authenticated approval custody now | Could support stronger actor accountability with real role administration, key custody and revocation. | Highest implementation and operating cost. Requires an approved identity and trust model, durable history, and separate qualification. Defer. |

## Consequences

The current Python API can express one approval contract. The historical interpretation stays internal and receives a validated profile from the read path. Unsupported direct callers that depended on private historical arguments must use the supported audit/replay interface. The maintainer deferred F-04 to a separate publication lifecycle increment. F-04 remains open.

## Security and privacy impact

Preserve exact candidate and evidence bindings, fixture-only approval semantics, and false remote authority claims. Historical signatures, local assertions of attribution, and a matched remote check response each retain their existing assurance level. Use synthetic approvals and redacted audit evidence. Platform restrictions and the checkpoint's `NOT_RUN` entries continue to apply.

## Operational impact

Reuse existing modules and offline interfaces. Plan no dependency, persistent schema or output format migration. A future implementation candidate needs its own exact inventory and review evidence. Its local verification, exact-source review renewal and any additional qualification each require their applicable approval and scope.

## Follow-up

Submit the Increment 02 candidate for focused independent review. Keep automated qualification at `REVIEW_REQUIRED` and integration, publication, production and merge authority flags false. F-04 and authenticated approval custody each require a separate decision. [Requirements and roadmap](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/rc2-increment-02-authority-boundary.md) · [Decision and replay contracts](../rc2-decision-contracts.md)
