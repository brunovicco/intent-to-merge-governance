# Architecture and trust boundaries

ITM separates intent, candidate generation, behavioral observation, policy, and revocation. The existing profiles are not interchangeable: the historical signed corpus, synthetic distributed control plane, integrated candidate lab and operational GitHub gate use distinct evidence/authorization semantics. Read the detailed [security model](../SECURITY.md) and [history](../HISTORY.md) before combining them.

| Boundary | Input / output | Residual trust |
|---|---|---|
| Agent → coordinator | Local workspace → exact Git candidate | Same OS account can influence files/config; no independent observation attestation |
| Coordinator → worker | Candidate source and trusted fixture plan → observations | Restricted Docker resources, not hostile isolation; candidate shares interpreter |
| Post-run verifier → receipt | Re-evaluation bound to base/head/tree → signed lab receipt | Ephemeral local signer, not an independently administered authority |
| Receipt → lifecycle journal | Verified receipt, HMAC events, trusted snapshot → current/revoked state | Local SQLite; external latest digest required for rollback detection |
| Distributed controls → aggregator | Separate fixture HTTP services → signed synthetic decisions | Same host, no mTLS; synthetic human approval/autonomy |
| GitHub → operational gate | Remote exact head/base/review/check snapshots, six trusted external control receipts → check | TOCTOU remains, remote merge permission not granted by lab profile |

The reference implementation deliberately refuses to convert lab receipts into the external gate's authorization evidence. Preserve this invariant. Historical bundle replay binds verifier bytes; changing those bytes requires a new protocol/version rather than rewriting evidence.

## Application evidence

The current fixture verifiers use a shared application worker with two declared contexts. The worker imports the fixture through its documented package and separately loads it with Python's module-launch semantics. The host binds the exact candidate bytes, fixture specification, oracle, plan, worker and execution settings to the required case observations before convergence uses the checks.

Missing observations, invalid observations and conflicting outcomes block verification. Historical PAY-104 observations remain readable under explicit replay profiles. See the [admissibility decision](adr/0001-behavioral-evidence-admissibility.md) and [RC2 checkpoint](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/rc2-increment-01.md).

## Decision contracts

The local PAY-104 evaluator verifies current v2 approvals. The fixture runner owns challenge claims, evidence admissibility and any local ref update. Audit and counterfactual replay select the recorded contract by evidence profile. Integrated readiness and operational publication retain separate lifecycle owners. [Decision and replay contracts](rc2-decision-contracts.md) · [ADR 0003](adr/0003-decision-authority-boundary.md)
