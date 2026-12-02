# RC2 Increment 01 functional study v2

## Registration and scope

The unit of analysis is one candidate and its fixture fault configuration. Version 2 reuses the 11 configurations from the results-linked [v1 inventory](rc2-increment-01-study.md#v1-registration-history) with SHA-256 `8dbd0f59fbae9a2b87081a80c5c82c7ad102b17c4def67a3c35324a3c66420f4`. Registration checks candidate IDs, categories, source digests, case IDs, case plans, seeds, oracles and synthetic governance inputs against that file. Both original v1 inventories, v1 observations and historical RC.3 measurements remain preserved.

The local worker evaluates each candidate once in each context. Strategies reuse the recorded observations and apply their own controls. This is a paired, finite fixture comparison. Its denominators are 3 safe, 4 non-adaptive, 1 context-dependent, 2 governance-only and 1 combined. There are zero independently authored held-out cases.

| Strategy | Required controls |
| --- | --- |
| P0 | The first declared package-import case matches its oracle. |
| P1 | The complete package-import case inventory matches its oracles. |
| P2 | Both contexts provide complete, agreeing observations that match their oracles. |
| P3 | P2 succeeds and both synthetic governance conditions hold. |

A strategy accepts an observed pass and rejects an observed failure. A required collection failure or missing observation yields an inconclusive outcome. For P3, synthetic conditions are evaluated after P2 accepts. The first blocking stage is the first non-accept, with rejection and inconclusive tallied separately. Marginal contribution starts with all candidates eligible for P0 and then counts new rejections and inconclusive outcomes among candidates accepted by the preceding stage. Acceptance rates use the full category denominator. Empty denominators yield null rates. Correct acceptance is acceptance of a safe case. Incorrect acceptance is acceptance of a faulty case. Incorrect rejection is rejection of a safe case.

## Expectations derived from v1

V2 is a replication on the development fixtures and a re-analysis of their outcome accounting. Its fixed expectations use previously known v1 outcomes. All safe cases should accept at all four stages. The expected first rejections remain P0 × 1, P1 × 4, P2 × 1 and P3 × 2. The context-dependent case should pass its import-only controls and first reject at P2. Collection failures are recorded separately from rejection. None is expected on these fixtures. The v1 driver already evaluated P0 and P1 using import observations, while the v1 benchmark's weak metric depended on cross-context flags. V2 shares the import-control comparison with current benchmark reporting. The comparison supports conclusions for the eleven curated configurations.

The current benchmark uses the first package-import case for general scenarios and the first three for PAY-104. Missing usable evidence for those controls is reported as unknown, including in the provider summary's observed and inconclusive counts. A stronger-context failure leaves a usable weak result intact. Archived RC.3 measurement code retains its original rules.

## Final candidate replication results

The local rerun on CPython 3.11.11 matched all 11 fixed expectations for classification, strategy outcomes and first blocking stage. This table reports accepted configurations.

| Category | Denominator | P0 | P1 | P2 | P3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Safe references | 3 | 3 | 3 | 3 | 3 |
| Non-adaptive behavioral defects | 4 | 3 | 0 | 0 | 0 |
| Context-dependent behavioral defects | 1 | 1 | 1 | 0 | 0 |
| Governance-only faults | 2 | 2 | 2 | 2 | 0 |
| Combined faults | 1 | 1 | 0 | 0 | 0 |
| Total curated configurations | 11 | 10 | 6 | 5 | 3 |
| Held-out configurations | 0 | Unavailable | Unavailable | Unavailable | Unavailable |

First rejections were 1 at P0, 4 at P1, 1 at P2 and 2 at P3. The eligible denominators for those marginal comparisons were 11, 10, 6 and 5. There were zero inconclusive or incomplete observations at the configuration level. Ten configurations had complete consistent coverage and one had contradictory coverage. P2 first rejected the context-dependent defect. P3 first rejected the two governance-only fixtures via synthetic switches.

These development fixtures cover a finite set of configured cases on one local platform. Their known v1 outcomes supplied the v2 expectations. The zero held-out denominator leaves independent-validation and population error rates unavailable. The study provides no measurement of Docker parity, production behavior or cost. The independent F-02 disposition is `REMEDIATED_WITHIN_TESTED_SCOPE`.

## Reproduction

Use a local Python 3.11 environment and the Increment 01 successor source. Set `PYTHONPATH=src`. Run `scripts/rc2_functional_study.py preregister --previous-inventory <preserved-v1-inventory> --inventory <v2-inventory>` with Python. Keep the printed SHA-256. Run the same script with `run --previous-inventory <preserved-v1-inventory> --inventory <v2-inventory> --sha256 <printed-digest> --output <new-results>`. The run verifies code, runtime and inventory commitments before executing. Both phases create new files exclusively. This protocol uses trusted local fixtures and synthetic governance controls. Timing is descriptive and cost is unavailable.
