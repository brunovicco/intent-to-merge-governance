# RC2 Increment 02 finding-to-remediation matrix

| Finding | Recorded disposition | Remediation and supporting evidence |
| --- | --- | --- |
| F-01 | `PARTIALLY_REMEDIATED` | Carry forward the Increment 01 behavioral evidence and its tested-scope limitations. [Prior matrix](../rc2-increment-01-qualification/finding-to-remediation.md) |
| F-02 | `REMEDIATED_WITHIN_TESTED_SCOPE` | Carry forward the Increment 01 methodology qualification and retained evidence. [Prior matrix](../rc2-increment-01-qualification/finding-to-remediation.md) |
| F-04 | `OPEN` | Publication lifecycle freshness is deferred. [Authority boundary assessment](../rc2-increment-02-authority-boundary.md) |
| F-05 / 02-1 | `REMEDIATED_WITHIN_TESTED_SCOPE` | Current interfaces verify v2 approvals using current binding and context rules. The shared rule evaluator takes preverified actors under segment-v2 rules. Focused tests cover valid current calls, malformed and missing inputs, private keyword rejection and legacy approval denial. [Decision contracts](../rc2-decision-contracts.md) · [Focused tests](../rc2-distribution/provenance.md#rc2-increment-02-final-qualification) (artifact `results/rc2-increment-02-final-qualification/focused.log`) |
| F-05 / 02-2 | `REMEDIATED_WITHIN_TESTED_SCOPE` | Recorded audit and replay select a validated evidence profile before interpreting recorded approvals. Explicit PAY and integrated replay tests, the frozen RC1 fixture audit, counterfactual checks and six byte comparisons verify the historical contract. [Historical compatibility](../rc2-increment-02/historical-compatibility.md) · [Byte comparisons](../rc2-distribution/provenance.md#rc2-increment-02-final-qualification) (artifact `results/rc2-increment-02-final-qualification/historical-byte-comparison.log`) |
| F-05 / 02-3 | `REMEDIATED_WITHIN_TESTED_SCOPE` | Current policy, recorded audit, hypothetical replay and challenge consumption keep distinct responsibilities. The existing registry, runner, audit and trust tests cover these boundaries within synthetic scope. [Traceability](../rc2-increment-02/traceability.md) · [Residual limitations](residual-limitations.md) |

These are review records. Automated qualification remains `REVIEW_REQUIRED`. [Maintainer decision](MAINTAINER-DECISION.md)
