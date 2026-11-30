# ADR 0006 — Registry continuity and trusted evaluation time (F-06 / R6)

Status: **Accepted with required conditions C01–C12 for RC2 Increment 04A by the maintainer.** Alternative B covers a bounded, experimental local continuity reference. Alternative C defers independently operated custody and authorities. The time-witness extension is deferred to Increment 04B consideration. F-03 and F-06 remain `OPEN`. Previously restricted activities remain `NOT_RUN`.

> **Provenance.** The section "Original assessment draft (preserved)" is the original draft, retained verbatim except for annotations marked **[Amended]**. The original draft was 10,379 bytes with SHA-256 `54322b6f3274d1bffd2aff135666c8a10ded713d74f15e9e47b135abd93e455e`. The transferred bytes were verified identical before this amendment. The draft's statement "No source, test, inventory or pin was changed" described the assessment phase only.

## Accepted scope and amendments (Increment 04A)

### Decision

Adopt **B** for an experimental local continuity reference and **C** for independently operated custody and authorities. Implement in a separate `registry_continuity` module under the explicitly selected `itm-local-challenge-registry-v2` profile. Preserve registry v1, the default PAY-104 runner, the ADR 0005 public-only handoff, approval envelope semantics, policy contracts, historical replay and archived bytes. The profile is not connected to operational publication, integrated readiness or any merge-authority path. Source-review pins and sealed inventories are preserved until separate qualification authorization.

**[Amended] Module resolution.** The draft described both a same-module profile (alternatives table) and a new module (risks). The accepted decision is the separate module. No existing source file is modified. It reuses the v1 challenge validation and claim semantics (`valid_challenge`, `claim_reason`, `trust_digest`, `ChallengeRejected`) and the v2 approval context.

**[Amended after independent review, M2] Standalone scope.** Increment 04A qualifies only the standalone, opt-in registry v2 continuity reference. The original design provisions for opt-in `local_approval` integration, continuity projection in `local_approval` results, and a checkpoint digest in the ledger are deferred to a separate future integration decision. Existing approval consumers continue to use their existing interfaces and receive no registry v2 continuity guarantee. Registry v1, the default PAY-104 runner, the ADR 0005 handoff, current policy evaluation, historical audit and replay, and existing evidence formats are preserved.

### Required conditions

| Condition | Contract in this increment |
| --- | --- |
| C01 | v1 schema, `ApprovalRegistry`, the runner and `local_approval` are unchanged. A v1 file never opens as v2 and a v2 file never opens as v1 (`user_version` 1 versus 2). There is no migration. |
| C02 | Every transition (`issue`, `claim`, `revoke`) persists its journal entry, observed watermark and any challenge row changes in one `BEGIN IMMEDIATE` transaction. This includes persisted denials (`claim_denied`), expiry and rejection outcomes, and no-op revocations. `clock_rollback` persists nothing. Failures inside the transaction roll back state and journal together. See the M3 amendment for denials raised after commit. |
| C03 | A checkpoint body binds `profile`, `registry_id`, `sequence`, `journal_head`, `state_digest` and `last_time`. |
| C04 | Every v2 transition and every advancement requires a verifier-designated `TrustedReference`. There is no default and no database-derived fallback. |
| C05 | See "Checkpoint lifecycle, interruption and recovery". |
| C06 | Continuity statements are limited to the independently supplied reference the verifier holds, reported as `continuity_scope: verifier_designated_reference_only`. |
| C07 | F-06 stays `OPEN`. |
| C08 | Structural consistency is distinct from eligibility. Only `MATCHES_REFERENCE` permits a transition. A consistent extension is `PENDING_EXTENSION` and blocks further transitions until the reference owner explicitly advances. |
| C09 | See "Canonical state representation". |
| C10 | The continuity check runs inside the same write transaction as the mutation, on every transition, not only at open. |
| C11 | v2 has a separate bootstrap (`create_registry`) and gated transition contracts. A missing reference fails closed (`REFERENCE_UNAVAILABLE`). Signature validity is separate from the exact checkpoint the verifier selected (`checkpoint_sha256`). The signer key and registry identity are fixed by the designation and cannot change through advancement. Private signer material never enters the registry, reference or results. |
| C12 | Deterministic dispositions and precedence, below. Classification fields are implementation-controlled constants. |

### Roles

| Role | Holds | Never holds |
| --- | --- | --- |
| Registry state owner | The SQLite file; `ContinuityRegistry` | The signer private key; trust derived from its own state |
| Fixture checkpoint signer | Ed25519 private key; `sign_checkpoint` | Registry file access is not required |
| Trusted-reference owner | `TrustedReference`; `designate_reference`, `advance_reference`; persistence of the reference outside SQLite | n/a |
| Continuity verifier | `verify_continuity` and the in-transaction gate | Authority to adopt observed state |

In this fixture one operator can play every role. That is a test convenience and carries no independence claim.

### Canonical state representation (C09)

The state digest is SHA-256 of canonical JSON (sorted keys, compact separators) of `{profile, registry_id, last_time, challenges[]}`. `challenges` is sorted by nonce, and each element carries `nonce`, the parsed challenge `body` (binding, author, trust digest and lifetime), `state`, `changed_at` and `reason`. Stored challenge text must equal its canonical form. Each journal entry hash binds `registry_id`, `seq`, `prev_hash`, `kind`, `nonce`, `at` and the post-transition state digest. The checkpoint adds the journal head and sequence.

Three verifications are distinct: (1) **current state**: the recomputed digest equals the head entry's digest and rows are structurally valid; (2) **journal integrity**: contiguous sequence, hash chain, non-decreasing time, and head `at` equal to the watermark; (3) **extension of the reference**: the entry at the reference sequence has the referenced head hash, digest and time. **Historical state reconstruction is not provided.** Intermediate entries carry digests, not state diffs, and challenge rows are updated in place, so only the current state and the chain can be checked. Outside the contract: file metadata, SQLite pages and freelist content, and anything not in the challenge, metadata and journal tables.

**[Amended after independent review, M1] Reference ownership.** A designation holds an immutable canonical JSON snapshot of the signed checkpoint. Signature validation, exact body pinning and registry comparison use one value per check. Advancement validates a detached snapshot against the observed state and returns a stable designation. The caller can change the original input or a later dictionary projection, including its nested body, without changing the held designation. The signature bytes and exact body digest retain their existing canonical encoding.

### Dispositions and precedence (C12)

Evaluated in this order. Each names an observed relation, never a historical cause.

| Order | Disposition | Reasons |
| --- | --- | --- |
| 1 | `REFERENCE_UNAVAILABLE` | `reference_unavailable` |
| 2 | `REFERENCE_INVALID` | `reference_malformed`, `signature_invalid`, `reference_registry_differs`, `checkpoint_pin_mismatch` |
| 3 | `INCONSISTENT` | `schema_unsupported`, `metadata_invalid`, `journal_sequence_invalid`, `journal_chain_invalid`, `state_invalid`, `watermark_mismatch`, `state_digest_mismatch` |
| 4 | `DIVERGES_FROM_REFERENCE` | `registry_identity_differs`, `journal_differs_at_reference_sequence` |
| 5 | `BEHIND_REFERENCE` | `sequence_below_reference` |
| 6 | `PENDING_EXTENSION` | `extension_unconfirmed` |
| 7 | `MATCHES_REFERENCE` | `state_matches_reference` |

### Checkpoint lifecycle, interruption and recovery (C05, C08)

**[Amended after independent review, M3]**

| Situation | Behavior |
| --- | --- |
| Initial bootstrap | `create_registry` makes a v2 file with a genesis journal entry and returns an **untrusted** proposal. No transition is possible until a signer signs it and the reference owner designates it with its exact `checkpoint_sha256`. The proposal comes from the creator, so trust in it exists only through the owner's out-of-band designation, not through this library. |
| Interrupted bootstrap | Exclusive file creation happens before the genesis transaction. An interruption can leave a file even if genesis rolled back. Retrying the same path raises `FileExistsError`. Inspect the retained file to determine whether initialization committed. If bootstrap must be repeated, use a fresh path for a new identity. An existing file requires its own explicitly designated genesis to become eligible. |
| Input rejected before a persisted operation | An invalid issue request or malformed claim or revoke nonce fails before the write transaction. |
| Transaction fails | The write gate refuses an ineligible reference. Clock rollback or an exception during a transition, such as a failed journal append, rolls back the challenge, watermark and journal changes together. |
| Transaction succeeds and returns | With `MATCHES_REFERENCE`, the operation can commit and return an unsigned, untrusted checkpoint proposal with `advancement_required: true`. |
| Unknown or terminal claim commits and raises | The transaction records `claim_denied` before raising `ChallengeRejected`, even when the observed clock equals the watermark. The exception carries no proposal. Use `registry.verify(held_reference)["observed_checkpoint"]` or the corresponding `verify_continuity` diagnostic to read the proposal against the still-held pin. |
| Committed extension awaits confirmation | `PENDING_EXTENSION` refuses transitions without mutation. After interruption, verification against the held pin exposes the observed proposal whether signing was skipped or the signed proposal exists but adoption was interrupted. Recovery preserves the committed state, including consumed challenges. |
| Explicit reference advancement and adoption | The designated signer may sign the observed proposal. `advance_reference` checks the signature and exact match with observed state, then returns the new designation. The trusted-reference owner must explicitly adopt it for later transitions and is responsible for storing it outside SQLite. The old reference still yields `PENDING_EXTENSION`. |
| State behind the reference | `BEHIND_REFERENCE`. Transitions and advancement are refused. The registry cannot recover this, and re-designation is the reference owner's out-of-band decision. This library never replaces a pin. |
| Inconsistent state, wrong registry identity, divergence at the referenced sequence | Fail closed with the dispositions above. |
| Missing or invalid reference | Fail closed. Verification is never silently skipped. |

SQLite transactions provide atomicity only for the registry file. There is **no atomicity** across the SQLite commit, checkpoint signing, reference storage or any later Git operation, and no global serialization across independently operated copies of the registry.

### Temporal scope

Time keeps the v1 behavior: a caller-supplied clock (`time.time` by default) and a watermark held in the same database. Signed time observations and the forward-skew bound are **not** implemented (04-3 / T3, Increment 04B consideration). Remaining limits: the watermark is not trusted time; one forward-skewed reading can still raise it and block later claims (`clock_rollback`) until the clock catches up; a restored state is detected only through the reference, not through time. No trusted time or forward-clock remediation is claimed.

### Requirement and acceptance map

| Requirement | Increment | Acceptance and added conditions (test classes in `tests/test_registry_continuity.py`) |
| --- | --- | --- |
| 04-1 Registry identity and journal | **04A** | T1: `IdentityAndJournal` (bootstrap, lifecycle chain, every state-changing operation, rollback persists nothing, atomic state and journal, tamper reasons, no cause claim). C02, C03, C09. |
| 04-2 Rollback, restore and fork detection | **04A** | T2: `RestoreAndDivergence` (restored older copy, fork, fresh registry, truncation, consumed stays consumed). C06, C12. |
| 04-3 Bounded trusted time | **Deferred to 04B** | T3 is not implemented or run. No time-witness, signed-observation or skew code exists (`ClaimsBoundary.test_no_time_witness_in_this_increment` guards the scope). |
| 04-4 Checkpoint custody handoff | **04A** | T4: `DesignatedReferences` (unsigned, wrong signer, validly signed but not the selected checkpoint, registry mismatch, private or malformed key material, missing reference, no database-derived trust, implementation-controlled results). C04, C11. |
| 04-5 Compatibility and scope | **04A** | T5: `Compatibility`, the existing suite and the historical byte comparisons. C01. |
| 04-6 Honest claims | **04A** | T6: `ClaimsBoundary`, result fields and this section. C06, C07. |
| C05, C08 lifecycle | **04A** | `AdvancementLifecycle` (dispositions, pending blocks transitions, interrupted advancement, reference ahead of database, signer and exact-state checks, nothing to advance, precedence). |
| C10 transaction boundary | **04A** | `TransactionBoundary` (concurrent claims under the gate, verification not cached from open). |

### Residual limits after acceptance

- Detection is relative to the latest checkpoint the verifier holds. A withheld or stale reference is not detected.
- Changes after the referenced sequence that are consistent with the chain appear only as an unconfirmed extension.
- A same-user attacker who can write both the database and the reference store can rewrite both.
- Signer and reference owner are fixtures. No trusted time, independent custody, organizational authority, durable revocation, execution atomicity or merge authority is established.
- F-03 and F-06 remain `OPEN`. Increment 04B and Increment 05 are not started.

## Original assessment draft (preserved)

**Original status line (preserved):** PROPOSED, assessment only. No source, test, inventory or pin was changed. Previously restricted activities remain `NOT_RUN`. F-03 and F-06 remain `OPEN`.


## Baseline observed (read-only)

- `hardening/rc2` = `d3cd2fab00fcc8df9b89cf7638c67904d9514065`, parent `b18218e5…`, GPG status `G`, 809 tracked paths. Checked out in `/private/tmp/itm-rc2-distribution-worktree`, clean.
- `hardening/rc2-evidence-qualification` (this worktree) = `4cd288a`, preserved and untouched.
- Not re-verified here: the 808/808 inventory, 100% qualification figures and every `NOT_RUN` entry. Those come from the recorded evidence. The prompt was cut off after "100", so constraints past that point were taken from ADR 0005 and the roadmap row.

## Source findings (`src/intent_merge/approval_registry.py`, 175 lines)

| # | Observation | Consequence |
|---|---|---|
| S1 | Schema v1 has `metadata(last_time)` and `challenges(nonce, body, state, changed_at, reason)`. There is no registry identity, sequence, or integrity binding of rows. | A different DB, a restored snapshot, a forked copy and a freshly created DB are indistinguishable to a caller. |
| S2 | Restoring an older copy turns `CONSUMED` back to `ISSUED`. Same-user edits can do the same. | An approval challenge can be consumed twice across copies. `test_consumed_cannot_be_revoked_or_restored` covers in-DB paths only. |
| S3 | Deleting rows (unreferenced tail) or the DB leaves no trace. `create=True` is the only guard, and it is per-path. | History truncation is undetectable. |
| S4 | The clock is a constructor-injected callable (`time.time` by default). The watermark is `last_time` inside the same DB. | Rollback is detected only against that DB's own history. A restored DB resets the watermark. One forward-skewed observation permanently raises the watermark, so every later claim fails `clock_rollback` until the clock catches up. This is a self-inflicted denial of service. |
| S5 | `verify_recorded_claim` recomputes from ledger events and "does not inspect a live database". The runner uses a fresh DB per run (`runner.py:212`) and writes it outside exported evidence. | No audit path ties a ledger's recorded claim to registry state. Continuity matters for any long-lived registry. Today that is the opt-in `local_approval` handoff. |
| S6 | Revocation is a state in the same DB. Post-consumption revocation is documented as not established. | Revocation is only as durable as the file. |
| S7 | `audit-anchored` already uses caller-supplied pins, with `pin_provenance: caller_supplied_not_independently_attested`. | There is a repo-native pattern for externally held latest state. It is reusable. |

Other `time.time` users (`control_plane`, `hardening`, `operational`, `integrated`) have their own owners and clock latches. They are out of scope unless the maintainer extends it.

## Alternatives

| | A. Document only | B. Local reference: chained journal + external checkpoint + witnessed time **[Amended: accepted without the witnessed-time component, deferred to 04B]** | C. Defer to operated custody (external log / trusted timestamp service / DB with independent admin) |
|---|---|---|---|
| What | Restate limits | New opt-in registry profile (v2) in the same module **[Amended: implemented in a separate `registry_continuity` module]** | Define interface only |
| Detects restore/rollback/truncation/fork | No | Yes, relative to the latest checkpoint the verifier holds | Yes, if the operator provides it |
| Trusted time | No | Bounded-skew, witness-signed observations (synthetic witness) | Real source |
| Cost | ~0.5 day | ~4–6 engineer-days plus review | Highest, outside repo |
| Residual | All S1–S6 | The checkpoint store, the witness and the test operator can be one party | Needs a separate decision and qualification |

**Recommendation: B for a local reference, with C for independently operated time and latest-state custody.** This mirrors ADR 0005. Detection claims are scoped to "relative to a verifier-held checkpoint". They do not cover staleness beyond the latest checkpoint, and no independently operated store is established.

## Proposed design (B)

1. **Profile.** New `itm-local-challenge-registry-v2`, `PRAGMA user_version=2`, selected explicitly. v1 code path, v1 DB reading and the default runner are unchanged. There is no in-place v1 upgrade. A v1 file opened as v2 fails closed.
2. **Identity.** `registry_id` (random 128-bit) generated at create. It is stored in metadata and is part of every journal entry and checkpoint.
3. **Journal.** An append-only `journal(seq, prev_hash, kind, nonce, at, state_digest, entry_hash)` row is written in the same `BEGIN IMMEDIATE` transaction as every issue, claim and revoke. This includes denied claims that advance the watermark. Genesis binds `registry_id`.
4. **Checkpoint.** `{profile, registry_id, seq, head_hash, last_time}` canonical JSON. A fixture custodian signs it with Ed25519. The private key never touches the DB or the registry process. The verifier supplies the public key and the pin.
5. **Continuity verification.** `verify_continuity(path, trusted_checkpoint, custodian_pub)` checks:
   - schema and identity;
   - chain integrity;
   - that the DB extends the checkpoint (`seq` ≥ checkpoint, and the entry at checkpoint `seq` has `head_hash`);
   - that the watermark is ≥ checkpoint `last_time`;
   - that each row's state matches its journal digest.
   Distinct denial reasons: `registry_mismatch`, `chain_broken`, `rollback`, `fork`, `truncated`, `state_mismatch`.
6. **Opt-in gating.** `ApprovalRegistry(..., expected_checkpoint=…)`. When set, open fails closed on any continuity failure. Each transition returns a new unsigned checkpoint body for the custodian to sign. A claim never authorizes anything about the next claim without the caller persisting it, and the docs say so.
7. **Trusted time.** `time_witness` fixture. It signs `{registry_id, observed_at, nonce}` statements. The registry requires the observation to be ≥ `last_time`, to have a fresh nonce, and to be within a configured `max_forward_skew` of the previous accepted observation, so one forward-skewed observation cannot poison the watermark. Out-of-bound observations are rejected without advancing the watermark. The caller clock remains for the v1 path.
8. **Handoff.** `local_approval.issue_request` and `evaluate_request` gain optional v2 parameters. Defaults and v1 signatures are unchanged. The result projection keeps `current_authorization: false` and `merge_authority: false`. It adds `continuity: "synthetic_local_checkpointed"` and the checkpoint digest, with no caller-controlled assurance label.
9. **Audit.** `verify_recorded_claim` is unchanged. The ledger records the checkpoint digest only for opt-in v2 runs. Historical bundles and the six archived reports stay byte-identical.

## Requirements and acceptance

| ID | Requirement | Acceptance (functional check, synthetic fixtures, temp DB, deterministic clock) |
|---|---|---|
| 04-1 | Registry identity and journal (S1, S3) | T1: create, issue, claim and revoke yield a verifiable chain. Wrong `registry_id`, a deleted tail row, an edited row and a reordered row each fail closed with the distinct reason. |
| 04-2 | Rollback, restore and fork detection (S2) | T2: restore an older copy and `CONSUMED` → `ISSUED` fail `rollback` against a newer checkpoint. A divergent fork fails `fork`. A fresh DB under the old path fails `registry_mismatch`. A consumed nonce cannot be claimed from a restored copy once the checkpoint is held. |
| 04-3 | Bounded trusted time (S4) | T3: a skewed forward observation is rejected and the watermark is unchanged. A reused witness nonce, a wrong registry, a bad signature and a regression are rejected. A valid observation advances. Expiry boundary tests match v1 semantics. |
| 04-4 | Checkpoint custody handoff | T4: only a custodian-signed checkpoint is accepted. A private key in any input or result is rejected. The result carries no ref-write or remote effect. |
| 04-5 | Compatibility and scope | T5: v1 tests, the default runner, `local_approval` v1 calls and `verify_recorded_claim` are unchanged. The six historical report matches and the explicit frozen PAY audit are preserved. A v1 DB opened as v2 fails closed. |
| 04-6 | Honest claims | T6: results and docs state the limits (below). The result carries no organizational, production or merge assurance. |

## Required limits to state

- Detection is relative to the latest checkpoint the verifier holds. Staleness beyond it, such as a checkpoint withheld from the verifier, is not detected.
- A same-user attacker with write access to the DB and the checkpoint store can rewrite both.
- The time witness and custodian are fixtures. They do not establish a trusted time source or independent custody.
- Registry consumption remains non-atomic with any Git merge. There is no post-consumption revocation.
- F-03 and F-06 stay `OPEN` after successful fixture validation.

## Compatibility, risk, effort

- Additive. No dependency or version change. No persisted schema change to v1 evidence.
- Touching `approval_registry.py` and `local_approval.py` changes exact-source review pins and the inventory. Source-review renewal and a candidate inventory each need a separate maintainer authorization, as in Increment 03.
- Risks:
  - complexity growth in a 175-line module (put the journal and checkpoint in a new module to keep the registry reviewable) **[Amended: adopted]**;
  - the pre-existing O1 duplicate-key validation and private-helper coupling (`_hex`, `_parts`) in `local_approval.py`, deferred to Increment 06;
  - checkpoint operations that are easy to misread as independence.
- Effort: 4–6 engineer-days, 1–2 of them on journal and verification, 1–2 on time witness, 1 on handoff, 1–2 on tests, compatibility and docs. Independent review is additional.

## Decisions requested from the maintainer

1. Accept B (local reference) with C (operated custody deferred)?
2. New module `registry_continuity.py` plus v2 profile, rather than extending v1 in place? (Recommended: yes.)
3. Include the synthetic time witness in this increment, or defer time and ship continuity first? (Recommended: include, with a skew bound.)
4. Authorize exact-source review renewal and the inventory update for the changed and new paths at implementation time?
5. Keep the default fixture runner on v1 and make v2 opt-in only? (Recommended: yes.)
