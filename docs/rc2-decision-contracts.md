# RC2 current decisions and historical replay

| Interface | Inputs and owner | Meaning of a positive result |
| --- | --- | --- |
| `core.evaluate_policy` | The caller supplies observed checks and paths, expected head and base, evaluation binding, v2 envelopes, trusted public keys, author and decision context. The binding covers head, base, spec, policy, harness and segment-v2 semantics. The context covers profile, audience, nonce and caller-supplied evaluation time. | The current policy checks passed for those inputs. The call is stateless. |
| `core.verified_actors` | Lower-level v2 verification with the same binding and context. It returns the identities whose envelopes verify. | The trusted keys and configured roles match the approvals and expected scope. The envelope is valid when `issued_at <= evaluated_at < expires_at`. |
| `core.evaluate_decision` | Pure segment-v2 policy rules over caller-supplied, already verified actors. The caller owns approval verification. | The supplied observations and actors meet the rules. |
| PAY-104 fixture runner | The runner builds the binding and context, issues and claims the challenge in its local registry, and applies behavioral evidence admissibility. | The runner can update the fixture's local ref after all gates pass. |
| Audit and signed-bundle verification | `runner.audit`, `bundle.verify` and the trust adapters validate the selected profile and evidence integrity. The audit replays recorded checks, time and approvals. The trust adapters report their applicable trust claims. | The recorded outcome can be recomputed. A `merged` value describes the recorded fixture state. |
| Signed-bundle counterfactual replay | `replay.replay` verifies the bundle under the selected profile. It holds historical observations and identities fixed and re-evaluates supported rule changes. | Hypothetical eligibility under the proposed policy. Rows retain `requires_fresh_authorization: true`. |
| Integrated readiness and operational publication | The integrated journal owns receipt status and reconciliation. The operational worker owns check intent, freshness, confirmation and uncertainty. | Readiness describes local receipt state. A matched publication response records check correlation. GitHub's native rules govern remote merges. |

Current Python signatures keep existing documented arguments. Passing the former private `_historical_semantics` keyword to a current decision or actor verification function raises `TypeError`. In `evaluate_policy`, a missing or invalid approval context produces `invalid_approval_context`. Malformed candidate bindings, including absent fields or a value other than a dictionary, produce `invalid_approval_binding`. Invalid spec or policy configuration retains the existing `INVALID_CONFIGURATION` result. Legacy envelopes cannot fill required roles during current evaluation. Valid v2 callers retain the same result fields and reason ordering. A caller needing single-use approval must use the challenge registry workflow. [Approval v2 envelope](approval-envelope-v2-draft.md) · [Challenge registry](approval-challenge-registry-draft.md)

| PAY evidence profile | Path and approval contract | Evidence gates |
| --- | --- | --- |
| `current` (default for audit and bundle verification) | Segment-v2 and recorded v2 approval context | Recorded challenge plus current behavioral admissibility |
| `historical-rc1` | Segment-v2 and recorded v2 approval context | Recorded challenge plus the RC1 behavioral verifier |
| `historical-v1` | Fnmatch-v1 and legacy approvals | Local historical audit supports applicable legacy Ed25519 and HMAC. Signed bundle trust still requires public Ed25519 keys. |

Select historical profiles explicitly through the audit or replay library keyword `profile=` or the matching CLI `--profile` option. Mixed evidence and incorrect profile selections fail validation. Integrated v1 receipts keep their separate explicit replay selector. [Evidence profiles](../src/intent_merge/evidence_profile.py) · [Integrated replay](rc5-runbook.md#evidence-and-lifecycle)

Increment 02 implements the F-05 decision-contract scope. F-04 remains open and belongs to the deferred publication lifecycle increment. Independent approval custody, finding disposition and release qualification each retain their existing scope. [ADR 0003](adr/0003-decision-authority-boundary.md) · [Architecture assessment and deferred acceptance](rc2-increment-02-authority-boundary.md)
