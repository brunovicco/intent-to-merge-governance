# ADR 0001 — Qualify behavioral evidence at the verification boundary

## Status

Implemented in RC2 Increment 01. Exact-source qualification is `REVIEW_REQUIRED`. See the [checkpoint](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/rc2-increment-01.md).

## Date

2026-11-28

## Context

PAY-104 tests payment validation, idempotency, conflict handling, and authorization preservation. Its application's import path is `app.payments`. `verification.WORKER` executes one flattened source file under a synthetic module identity. The PAY fixture runner, exact-Git operational verifier, and mutation paths use this worker. `live_benchmark.WORKER` independently applies the same loading convention and a different observation format to fixtures such as AUTH-201 in `app.solution`. The integrated lab uses that second evaluator through the RC6 executor adapter. The adversarial evaluator has separate payment and general fixture paths. The exact-Git checks establish identity, while both worker contracts omit ordinary package import semantics. Neither signed bytes nor current commit identity can repair that gap.

Candidate code can affect function returns, exception types, mutated state and the in-process observation transport. Host-side oracle comparisons are only as relevant as the exercised contexts and trustworthy as the observation pipeline. Existing AST checks preserve selected syntax and imports.

## Decision

Extend the existing executor, fixture definitions and verifier result. Define fixed, versioned context requirements in the trusted fixture configuration. Materialize the supported application tree in a disposable directory. Run the declared application module through a normal package import and through Python module-launch semantics in separate processes. Confirm that the resolved module originates from the declared source path. Require package-relative imports to resolve correctly for the representative context. Preserve exact Git blob bytes and bind the candidate commit, tree, path and source SHA-256 at exact-Git entry points. Reject unsupported tree shapes or required contexts explicitly. Label source-only mutations as synthetic. Exact-Git PAY-104 supports regular Python source blobs under `app/`, including unchanged package companions, with one changed target. The integrated AUTH-201 fixture retains its single-file Git tree contract.

Retain each fixture oracle and validate raw observation shape, case identities and cardinality before matching typed requirements. Bind spec, oracle and plan identities, backend, required variants, outcome coverage and cross-context agreement. Ignore only differences excluded from the specification. Missing required coverage is INCOMPLETE. A timeout, failed worker or malformed result is INCONCLUSIVE. A well-formed mismatch or contradictory outcome is INADMISSIBLE. Full matching, consistent evidence is ADMISSIBLE. Require admissible candidate observations and the applicable differential checks at the host-side handoff to convergence or synthetic authorization. Contradictions block qualification and mark coverage incomplete. Keep ordinary module metadata and package imports available unless the fixture contract gives a reason to restrict them.

Preserve explicit replay paths for historical schemas. The audit currently recomputes the oracle, matches the verification and decision harvest, and includes the verifier source file hash in the harness digest. Verify frozen historical artifacts through `historical-v1` or `historical-rc1` using pinned harness identities and the original observation rules. Integrated v1 receipts have an explicit offline verification profile. Current verification requires the new profile and reconciles the candidate, configuration and observed results. A current result requires the new evidence profile and an exact report binding. Historical evidence remains readable only under an explicitly selected replay contract and does not satisfy the current behavioral requirement.

Execution details and scope are specified in the [application fixture contract](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/rc2-application-fixture-contract.md).

## Alternatives considered

An AST-only restriction would still leave the application context untested. Updating the operational verifier alone would leave the fixture, integrated and benchmark paths with different behavior. Reusing old pass booleans for replay and current qualification would discard the context and coverage requirements.

## Consequences

The host decides admissibility before policy consumes verification. Evidence integrity concerns bytes and digest, authenticity concerns the signer, freshness concerns time and current head, behavioral validity concerns the oracle, relevance concerns the specification and execution context, admissibility concerns required evidence, and authorization remains a separate policy decision. The extra fresh process adds measurable latency. Local and Docker transport apply the same contexts without a backend fallback. The [fixture contract](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/rc2-application-fixture-contract.md) records the observed lifecycle divergence and its qualification scope.

## Security and privacy impact

Use trusted local fixtures and synthetic data. Candidate code and output remain untrusted. Finite coverage and in-process observations limit the result. The design grants no publication, production or merge authority. Synthetic fixture approvals use fixture keys.

## Operational impact

Keep `uv.lock`, `pyproject.toml`, the published release and historical evidence intact. Version the new study separately. No production configuration or infrastructure changes are required for this proposal.

## Follow-up

The independent review found different descendant lifecycle behavior across the backends. Formal Docker/Compose and exact-source qualification require separate maintainer review.
