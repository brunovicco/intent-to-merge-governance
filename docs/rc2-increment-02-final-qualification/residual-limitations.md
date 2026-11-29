# RC2 Increment 02 residual limitations

| Limitation | Bound on the evidence |
| --- | --- |
| Same-custody approval keys | The synthetic signer, trust material, challenge registry and evaluator can reside under the same custody. The tests establish signature, role and binding behavior inside that model. Independent approval custody and organizational identity are outside the evidence scope. |
| Caller-supplied time | Expiry and freshness are evaluated against the caller-supplied timestamp. The local tests cover those rules using fixture time. They provide no independent time attestation. |
| Per-database challenge continuity | Single-use claims, restart and concurrent claim behavior are scoped to the tested SQLite database. Appliance-wide, rollback-resistant or independently custodied continuity remains outside the evidence scope. |
| Synthetic functional evidence | The local tests and reconstructed RC1 PAY fixture use repository-owned fixtures. The standalone original RC1 review package and raw probes are unavailable. Original probe reproduction is `NOT_RUN`. The focused independent functional reproduction described in the maintainer decision and the new local tests are equivalent evidence for the scoped contracts. |
| Maintainer attribution | The decision is recorded with asserted attribution. The local hashes bind evidence bytes. Identity authentication and approval custody are outside the recorded review. |
| Publication lifecycle | F-04 remains `OPEN`. Finding disposition remains capture and audit only. Integration, publication, production and merge authority remain false. |
| Scanner scope | Bandit covers the pinned `src` and `scripts` scope. The two changed test sources are covered by exact pins and functional evidence. The historical Gitleaks classification remains `REVIEW_REQUIRED`. Fresh Gitleaks and the inherited restricted activities remain `NOT_RUN`. |
| Deferred review observations | Consider during Increment 06 the handling of non-dict bindings passed to `evaluate_decision`, independent unknown-profile validation in `_recorded_actors`, and redundant `profile` and `semantics` parameters. These are optional maintenance observations. |

[Maintainer decision](MAINTAINER-DECISION.md) · [Original traceability](../rc2-increment-02/traceability.md) · [Inherited limitations](../rc2-increment-01b1-local-qualification/residual-limitations.md)
