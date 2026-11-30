# ADR 0005 — Independent Approval Custody

## Status

Accepted with required conditions for RC2 Increment 03 by the maintainer. Alternative B covers the opt-in local PAY-104 path and ordinary validation of 03-1 through 03-4 and T1–T4. Alternative C defers independently operated custody. F-03 remains `OPEN`.

## Date

2026-11-30

## Context

### Baseline

The local `hardening/rc2` ref resolves to `b18218e5a3dea911d2f62a029b647736a82502b3`, with frozen RC1 `3498db8c0ccb7dc5a677901de59a90c906ce1a19` as its direct parent. The supplied worktree is on `hardening/rc2-evidence-qualification` at the preserved checkpoint `4cd288af31c86b5c44134c4d4d74c70ac3b24bb5`. The architecture assessment read the distribution baseline directly from Git. Before amendment, the exact proposal was preserved and verified in the recreated distribution worktree on `hardening/rc2`. The private checkpoint worktree was restored to its prior clean state after that verification.

Read-only verification matched the tree and sealed records in the detached receipt, all 798 tracked paths (797 inventoried files plus the separately sealed inventory), all 98 source-review pins against both RC2 commits, and all 83 indexed retained destinations by size and SHA-256. The signed object and retained `VALIDSIG` record agree on the signing fingerprint. Fresh verification returned `NO_PUBKEY` with the current keyring, so cryptographic verification carries forward from the receipt. The sealed qualification status and retained logs record 486 minimal passes with one expected skip, 487 telemetry passes, eight exact-source assertions and three historical compatibility passes. All six retained historical outputs matched the recorded digests and baseline bytes. No functional qualification was rerun. Baseline records are under `hardening/rc2:docs/rc2-distribution/` and the detached receipt is in the maintainer retention store.

### F-03 applicability

The Increment 02 assessment identifies F-03 as an **unexercised positive authority boundary with independently held keys**. It points to the retained Increment 01 transcript `rollout-2026-11-28T12-42-37-01a222d2-9ce4-79a0-88ff-d6c96053d135.jsonl`, lines 70–72. Its roadmap associates R4 with identifying who issues and verifies approvals and defining a trust source and role and purpose bindings before an independently controlled exercise. The same roadmap row also covers F-06/R6, whose trusted-time and registry-continuity requirements belong to separate work. This assessment could read the earlier account but could not retrieve the transcript directly. Exact original wording and any detailed probe evidence remain unconfirmed. The standalone original review package and raw probes are unavailable. No original probe was reproduced. [Increment 02 assessment and roadmap](../rc2-increment-02-authority-boundary.md)

The finding still applies to the documented positive approval claim. The PAY-104 runner generates the author and approver keys, builds the trust map, signs the approvals, issues and claims the challenge, and evaluates policy in one local run. Its ledger marks approvals as simulated. The verifier rejects author self-approval and key collisions among configured approvers and the author when registered. Those checks enforce distinctions in the supplied data. One operator can still hold every distinct key and administer every role. The integrated decision has an explicit block for missing independent human approval and external controls. None of these source observations exercises a positive decision under independently administered custody. [Runner](../../src/intent_merge/runner.py#L138) · [Approval verifier](../../src/intent_merge/approvals.py#L120) · [Integrated decision](../../src/intent_merge/integrated.py#L155) · [RC1 qualification limits](../qualification-v2-rc1.md)

### Current architecture

| Responsibility | Implemented contract | Documented trust assumption or limit |
| --- | --- | --- |
| Identity and authentication | PAY uses actor and author identifiers, a policy mapping from actor to role, and registered Ed25519 public keys. Signature verification links the envelope to a configured key. GitHub preflight separately reads head-bound review identities and configured membership. The operational App and webhook authenticate their respective integration exchanges. | The local caller supplies the author, policy and trusted keys. Enrollment, identity proofing, role administration and who controls the keys are outside the PAY contract. App or webhook authentication establishes no PAY approver identity. [Approvals](../../src/intent_merge/approvals.py) · [GitHub preflight](../../src/intent_merge/github.py) · [Operational integration](../operational-integration.md) |
| Attribution and approval representation | A v2 approval signs the lab profile and audience, actor, author, role, key fingerprint, head/base/spec/policy/harness/path-semantics binding, nonce and issue/expiry. ADR 0002 captures reviewer and maintainer attribution in digest-linked observation, assessment and decision records. | A verified signature supports attribution to a configured key. ADR 0002 attribution is asserted and its purpose is qualification capture and audit. Neither record alone evidences an independently authorized human act. [Approval envelope v2](../approval-envelope-v2-draft.md) · [ADR 0002](0002-finding-disposition-governance.md) |
| Authorization and separation of responsibilities | `evaluate_policy` verifies current v2 envelopes and applies policy. `evaluate_decision` applies rules to actors the caller has already verified. The fixture runner owns challenge issue/claim, behavioral evidence gating and its local ref update. Integrated readiness, operational checks and changeset approvals have separate owners. | Direct policy evaluation is stateless. Single-use requires a trusted registry caller and applies within one database. A fixture authorization, readiness state or check publication carries no merge authority. [Current decision contracts](../rc2-decision-contracts.md) · [Registry](../approval-challenge-registry-draft.md) · [Multi-repository contract](../multi-repository.md) |
| Credential custody | The default runner holds all fixture private keys and supplies the public trust map. `audit-anchored` checks caller-provided pins for the anchor and public trust store. Strict operational gates can verify separately configured signed control receipts. | A pin must arrive through a trusted channel outside candidate control to establish the intended byte identity. Same-user files, separate processes and signed control receipts alone establish no independent administration, human review or custody. [Trust profiles](../trust-profiles-draft.md) · [Strict gate](../../src/intent_merge/hardening.py#L57) · [Production limitations](../production-limitations.md) |
| Evidence integrity and historical compatibility | Ledger-chain, manifest and anchor checks bind recorded inputs and outcomes. Recorded-claim verification uses the saved time and context. PAY `historical-v1` uses applicable legacy approvals, while `historical-rc1` and `current` audit use recorded v2 evidence. Integrated v1 has its own explicit replay selector. | Matching supplied bytes cannot establish who controlled them or whether they include the latest history. Replay and counterfactuals describe recorded or hypothetical outcomes and confer no current authority. [Runner audit](../../src/intent_merge/runner.py#L264) · [Historical compatibility](../rc2-increment-02/historical-compatibility.md) |

ADR 0003 supplies the current versus recorded interpretation boundary and keeps the challenge owner distinct from the stateless evaluator. The proposal uses the current evaluator and preserves the recorded interpreter. ADR 0002 supplies a precedent for scoped, digest-linked attribution with limited claims. Its records stay outside approval inputs and its policy consumption requires a separate decision. [ADR 0003](0003-decision-authority-boundary.md) · [ADR 0002](0002-finding-disposition-governance.md)

## Alternatives considered

| Alternative | Fit and responsibility separation | Dependencies and evidence | Compatibility, maintenance and complexity | Supported claim and residual limit |
| --- | --- | --- | --- | --- |
| A. Preserve the experimental model and constrain its claims | Fits the existing same-custody runner. Documentation explains its combined responsibilities. | Existing local fixtures and source evidence suffice. | Documentation only, minimal complexity and maintenance, existing interfaces and output bytes preserved. | Demonstrates internally consistent synthetic approvals. Leaves no exercised handoff between signing, trust input and decision. |
| B. Separate approval and custody interfaces with a local reference | Adds one explicit handoff under the existing PAY current decision contract. The producer signs, the trusted caller supplies public trust and claims the request, and the evaluator verifies and applies policy. | Existing crypto and registry, caller-supplied synthetic trust and signatures, and a focused local evidence record. | Additive local entry point, no migration. Modest contract and test maintenance. Existing runner and replay formats stay compatible. | Demonstrates a positive and negative decision with inputs supplied across a defined boundary. The same test operator can control both sides. |
| C. Defer independently operated custody to external integrations or a later version | Leaves custody operations with their eventual identity, key and audit owners. Requires a stable handoff and explicit operating responsibilities. | Independent trust provisioning, role administration, human consent evidence, revocation, trusted state and time, and separate qualification. | Lowest local effort if deferred entirely. Future adapter, lifecycle and evidence compatibility work has the highest integration and maintenance cost. | A future deployment could substantiate independent custody for its assessed scope. Deferral alone supplies no positive evidence. |

## Decision

The maintainer adopted **B for the PAY-104 local reference path, with C for independently operated custody**. The opt-in, offline library path accepts existing signed v2 approvals and a verifier-side public trust snapshot from the trusted fixture caller. The caller owns policy, author and candidate context, public trust selection and the challenge workflow. A separate fixture producer receives the exact request, signs with its own fixture credentials and returns only envelopes. The consumer receives public data and never takes signer private material or provisions trust from an envelope or candidate evidence. The handoff uses the existing envelope, registry and policy primitives. The result is diagnostic and has no ref-update or remote effect.

The default fixture runner retains its existing contract. The opt-in handoff validates structural inputs before calling the registry. Policy evaluation runs after a successful claim. A consumed challenge requires a fresh request if the decision must be retried. `policy_decision.authorized` describes the fixture policy outcome. `current_authorization` is always false and the result grants no execution authority. The fixture setup may control all credentials. [Opt-in library contract](../rc2-decision-contracts.md#opt-in-pay-104-approval-handoff)

### Original architectural acceptance conditions

| Condition | Requirement |
| --- | --- |
| C01 | Implement exclusively on `hardening/rc2` while preserving the private checkpoint. |
| C02 | Define the opt-in input and output contract. |
| C03 | Preserve trust snapshot consistency across issuance, claim and policy evaluation. |
| C04 | Use an implementation-controlled synthetic assurance classification. |
| C05 | Preserve F-03 as `OPEN` despite successful synthetic validation. |

### Requirements, acceptance and test traceability

The functional checks use repository-owned synthetic signatures, in-memory inputs and a temporary local registry with a deterministic caller clock. No exercise identified as `NOT_RUN` is part of acceptance.

| Requirement and F-03 motivation | Component and expected behavior | Acceptance and functional check | Compatibility, dependencies and residual limit |
| --- | --- | --- | --- |
| **03-1 · Define the signer and trust handoff.** Addresses F-03/R4 by making ownership of signing, role assignment and trust explicit. | Fixture producer and opt-in PAY entry point. The producer receives the v2 request and returns signed envelopes. The trusted decision caller supplies a validated public-only snapshot, the policy and the expected author. Approval claims cannot add a key or assign a role. Missing designated trust cannot fall back to fixture-generated or candidate-supplied trust. | **T1.** A producer with two synthetic signers supplies the required roles for a valid bound request. The consumer receives only public keys and envelopes. A missing or malformed trust snapshot, private-key material in the trust input, an unregistered key, or an approval carrying an unassigned role cannot yield a positive decision. | Existing v2 envelope and default caller behavior preserved. Depends on existing Ed25519 and local configuration contracts. Snapshot selection and author attribution remain trusted caller assertions. |
| **03-2 · Bind the handoff to the current decision.** Addresses F-03/R4 by making the verified role valid only for the intended request and purpose. | Opt-in PAY entry point, v2 verifier, registry and policy evaluator. Use the same snapshot for issue, claim and verification. Require the existing lab profile/audience, exact binding, author and nonce, caller evaluation time and lifetime. Reuse existing actor and shared-key restrictions. Consume through the existing registry before policy evaluation and retain required policy checks. | **T2.** A valid case with required approvals and passing checks permits the diagnostic policy result. Table cases for missing approval, self-approval, shared configured key, mismatched binding, author, nonce, audience, expired approval, changed trust at claim, already claimed request and a failing required check cannot permit it. Use ordinary application fixtures and the established claim contract. | Existing current API, result reasons and registry schema preserved. Depends on the existing registry and caller clock. Single-use is scoped to the supplied database, and the result does not establish trusted time, durable revocation or atomic execution. |
| **03-3 · Expose the assurance supported by the evidence.** Addresses F-03 by allowing a reviewer to distinguish a successful contract exercise from independently operated custody. | Opt-in result and PAY contract documentation. Provide a diagnostic result with an explicit synthetic custody label, decision binding, public trust digest, claim outcome and policy outcome. The run evidence can reference the supplied signed envelopes and configured actor/role inputs. Record no private credentials and make no positive organizational, current execution or merge authority claim. | **T3.** Inspect positive and denied fixture results for the documented purpose, evidence references and reason. Verify that result data contains no private key, credential locator or caller-controlled assurance label and that the entry point has no ref-write or publication effect. | Additive projection for the opt-in path. Existing persisted PAY, AMGB, integrated and operational outputs retain their contracts. Depends on existing hashing and public verification. The record demonstrates internal consistency under the fixture setup. |
| **03-4 · Preserve recorded semantics and purpose boundaries.** Addresses F-03 by preventing old evidence or evidence from another purpose from being treated as new custody evidence. | Current PAY entry point, audit/replay and their documented consumers. Only v2 envelopes for the supplied current request can count. Historical results, audit statements, verification/control receipts and ADR 0002 decisions keep their original purposes and supply no approval to the new path. | **T4.** Exercise the normal entry point with a retained approval for a different request and with ordinary fixture records from other purposes. None can satisfy a required approval. Check explicit historical PAY and integrated selectors, default/current audit, counterfactual authority fields, and all six recorded report byte comparisons. Check unchanged default v2 behavior and existing return/exit contracts. | Preserve legacy Ed25519 and applicable local HMAC interpretation, existing fixture evidence bytes and versioned readers. Depends on the frozen repository corpus. Old evidence cannot retroactively establish independently held keys. |

The implementation reported 120 focused passes on the pre-remediation candidate. The independent reviewer reproduced 119 passes using a different selection and reproduced the explicit frozen PAY audit and six historical report matches. The exact implementation selection was unavailable to the reviewer. Distribution qualification remains `REVIEW_REQUIRED`.

## Consequences

The increment makes the trust and signing handoff testable using established primitives. New callers that select it must supply explicit trusted inputs and handle missing inputs and consumed requests. Existing callers can continue using the synthetic runner and existing audit paths. Acceptance covers the functional contract. Evidence of separately controlled signing and trust administration is required for any later F-03 disposition.

## Security and privacy impact

Limit retained diagnostic data to fixture identifiers, public keys or fingerprints, exact binding and outcome evidence. Keep private credentials with the fixture producer and out of the candidate, logs and result. Distinct identifiers, separate code paths and valid signatures show that configured keys satisfied the contract. They do not demonstrate independently provisioned roles, deliberate human approval, exclusive key access, externally controlled evaluation time or complete, durable history.

## Operational impact

Estimated implementation effort is **3–5 engineer-days** after approval. Allow 1–2 days for the handoff and diagnostic result, 1–2 for focused contract tests and authorized compatibility verification, and one day for documentation and candidate evidence. Independent review and maintainer decision time are additional. Reuse the existing Python dependencies and temporary SQLite fixture. First push and Draft PR are independent of this local work.

## Follow-up

Review the local implementation against 03-1 through 03-4 and T1–T4. Any qualification beyond the approved local checks, including source-review approval for newly added paths, requires its applicable authorization. [Opt-in library contract](../rc2-decision-contracts.md#opt-in-pay-104-approval-handoff)

Actual independent custody requires a separately authorized design and evidence showing who provisioned the identity and roles, who controlled the signer and trust snapshot, how the author and candidate context were established, and a human approval bound to an exact request. It also requires observation of a positive decision and scoped denial under those separately operated responsibilities. F-06/R6 owns trusted time and registry continuity, including restart, restore and latest-state custody beyond current per-database guarantees. ADR 0002 policy consumption and release authenticity have their own later decisions. None is a prerequisite for the proposed fixture contract.

This proposal excludes external identity-provider integration, production credential infrastructure, finding-disposition policy integration, registry-continuity and release-authenticity implementation, scanner behavior, remote GitHub operations, workflow or remote configuration changes, a parallel governance control plane, previously restricted activities and unrelated refactoring.

| Governance record | Status |
| --- | --- |
| `automated_qualification` | `REVIEW_REQUIRED` |
| F-01 | `PARTIALLY_REMEDIATED` |
| F-02 | `REMEDIATED_WITHIN_TESTED_SCOPE` |
| F-03 | `OPEN` |
| F-04 | `REMEDIATED_WITHIN_TESTED_SCOPE` |
| F-05 | `REMEDIATED_WITHIN_TESTED_SCOPE` |
| `integration_authorized`, `publication_ready`, `production_ready`, `merge_authority` | `false` for each |
| Previously restricted activities | `NOT_RUN` |
| First push | `BLOCKED` |
| Draft PR | `NOT_CREATED` |
