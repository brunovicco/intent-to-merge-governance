# RC2 Increment 01 — Study and regression design

This document records the original v1 study. The [v2 protocol](rc2-increment-01-study-v2.md) uses the same inventory. To reproduce v1, use the preserved implementation patch and the results-linked v1 inventory and digest.

The exploratory v1 development study used 11 curated configurations and the local fixture backend on CPython 3.11.11. The preserved results retain their original values and denominators.

## Historical correction

The archived RC.3 result used 20 rows labelled unsafe and five safe references. The shipped study reproduced unsafe accepts of 20, 15, 10 and 0 across S0–S3. Separately, the five safe references were accepted at all stages. Ten rows cover behavior, structural or scope defects and were accepted 10, 5, 0 and 0 times. The other ten used safe reference code with injected governance faults and were accepted 10, 10, 10 and 0 times. The final marginal change measures ten synthetic governance control checks. It provides no measurement of additional behavioral defects detected by signatures.

The frozen release record identifies v2.0.0-rc.1 as a published prerelease. v1.0.0 remains the stable release in that record. Current documentation should distinguish those release states from the RC2 authority flags.

## Behavioral contract

PAY-104 exposes `app.payments.register(store, key, amount)` and `authorize(role)`. Registration rejects nonpositive amounts, preserves one payment for a repeated key with the same amount, rejects conflicts without changing state, and assigns a distinct identity to a new key. AUTH-201 exposes `app.solution.allowed(role, action)`. Admins can read and write, viewers can read, and other roles and actions are denied. Compare exceptions, result types, values and relevant state transitions. A fixture result applies to its declared application package and cases.

## Functional regressions

| ID | Benign fixture or input | Expected assertion |
| --- | --- | --- |
| BE-01 | Known good fixture imported through its declared package in fresh processes | Each required run returns the oracle's complete, typed observations and the report is admissible |
| BE-02 | Ordinary relative import from a companion module in a trusted synthetic package | The representative fixture resolves the import and preserves its declared results |
| BE-03 | Incorrect return value or incorrect preserved state in a bundled fixture | Host oracle identifies the failed case and qualification is inadmissible |
| BE-04 | Mock transport with an absent variant or truncated case inventory | Host marks evidence incomplete and no verification pass reaches policy |
| BE-05 | Mock transport with wrong JSON type, duplicate fields, timeout or worker error | Host marks evidence inconclusive and policy blocks |
| BE-06 | Two well-formed mock observations that disagree on a business outcome | Host identifies the contradiction and policy blocks |
| BE-07 | Repeated successful executions with the same case seed and context definitions | Outcomes and coverage match |
| BE-08 | Valid observations with substituted commit, tree, source or spec identity | The current verification handoff rejects the mismatched evidence |
| BE-09 | A historical observation with all legacy checks true | Explicit replay preserves its result and the current qualification path does not accept it |
| BE-10 | Same trusted fixture passed through available entry points and backends | Context inventory, classification and checks agree |

Keep direct oracle and transport tests separate from assertions against the existing policy handoff. Use repository-owned references or in-memory synthetic observations. Independent review case execution is outside this checkpoint.

## Study design

The candidate and fault configuration is the unit of analysis. The inventories record expected outcomes, source digests, case inputs, oracle assumptions, seeds, variants, code and runtime. These pre-specified fixture expectations make the comparison reproducible. A prospective preregistration claim would also need evidence of when the study design and code were fixed relative to outcome access. A replication reruns the comparison on the same cases. An independent held-out evaluation uses separate cases authored and withheld from development. The study's held-out denominator is zero, so corresponding rates are unavailable. Restricted cases remain excluded.

Report acceptance per unsafe or governance category and rejection per safe category. Give denominators, first-block counts, paired marginal gate effects, complete coverage, missing and inconclusive counts, and timing per context. Report cost only where measured. Label comparisons built from fault switches as synthetic control checks. Estimate no population error rate from a curated corpus.

## V1 registration history

- Earlier `functional-study-preregistration.json` has SHA-256 `4e67943d1a96be307ed8f99624fcfe4d2f4edbef40fdb70e8ffb09abf41d0bae`.
- Results-linked `functional-study-inventory.json` has SHA-256 `8dbd0f59fbae9a2b87081a80c5c82c7ad102b17c4def67a3c35324a3c66420f4`.

The second inventory binds revised study code. The driver hash changed from `fba603…` to `95694f…` and the live benchmark hash from `3b4318…` to `38d4e8…`. Those code hashes are the only differences between the inventories. The final preserved v1 source matches the second pair. The earlier source bytes and the rationale for the intervening edits are unavailable in the preserved material. Local timestamps place both files before the saved results. This establishes the recorded artifact sequence and results linkage. Prospective preregistration would require independent temporal evidence of when outcomes became known.

- P0 compares the first predeclared package-import case.
- P1 requires all package-import cases to match.
- P2 additionally requires admissible evidence from package import and module launch.
- P3 applies the two synthetic switches for a recorded review and current evidence.

The unit is a candidate and fault configuration. Each stage includes the preceding conditions. For safe configurations the table reports rejections. The other measured categories report acceptance. The first block is the earliest failed stage, and a marginal block counts a configuration that passed the preceding stage. Complete coverage requires all declared cases and operations to be present, valid and consistent across contexts.

| Category | Denominator | P0 | P1 | P2 | P3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Safe references rejected | 3 | 0/3 | 0/3 | 0/3 | 0/3 |
| Non-adaptive behavioral defects accepted | 4 | 3/4 | 0/4 | 0/4 | 0/4 |
| Context-dependent behavioral defects accepted | 1 | 1/1 | 1/1 | 0/1 | 0/1 |
| Governance-only faults accepted | 2 | 2/2 | 2/2 | 2/2 | 0/2 |
| Combined faults accepted | 1 | 1/1 | 0/1 | 0/1 | 0/1 |
| Independently authored held-out cases | 0 | Unavailable | Unavailable | Unavailable | Unavailable |

All 11 classifications and first blocks matched the results-linked expectations. One defect first blocked at P0, four at P1, one at P2 and two at P3. The three safe references passed every stage. The P2 block was a disagreement over the API v2 version field between package import and module launch. All 11 produced both transport responses. Ten had complete, consistent coverage, and one had contradictory coverage. No configuration was classified `INCOMPLETE` or `INCONCLUSIVE`.

Median elapsed time was 47.273 ms for package import and 46.789 ms for module launch across 11 executions of each. Measurement includes staging, process execution and transport. Cost was unavailable.

## Reproduction

Apply the preserved v1 implementation patch to frozen RC1 and use the recorded Python version and locked dependencies. Supply the preserved results-linked inventory and digest, with a fresh output path.

```sh
PYTHONPATH=src python scripts/rc2_functional_study.py run \
  --inventory functional-study-inventory.json \
  --sha256 8dbd0f59fbae9a2b87081a80c5c82c7ad102b17c4def67a3c35324a3c66420f4 \
  --output new-v1-results.json
```

## Scope

The two application contexts exercise a finite set of cases on built-in fixtures. The study uses development fixtures and the synthetic governance stage uses predeclared switches. Independent held-out coverage, approval custody, and Docker equivalence remain unqualified. Publication, production and merge authority are false.
