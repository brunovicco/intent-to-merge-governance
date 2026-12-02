# Finding-to-remediation matrix

| Finding | Disposition | Implementation and current evidence | Residual |
| --- | --- | --- | --- |
| F-01 · Behavioral evidence admissibility | `PARTIALLY_REMEDIATED` | Both adapters return `INADMISSIBLE` for confirmed missing targets when collection succeeds. The source-review renewal and local regressions pass. | Backend-specific behavior, unqualified parity, shared observation interpreter, and declared coverage. |
| F-02 · Study and evidence claims | `REMEDIATED_WITHIN_TESTED_SCOPE` | V1 history and evidence boundaries are documented. The fixed v2 comparisons reproduced all 11 classifications, outcomes, and first blocks. | Zero held-out cases and unresolved historical provenance. |
| F-NEW-01 · Missing-target classification | Addressed in tested scope | The worker maps an absent declared target to `application_failed`. Focused tests cover both adapters and distinguish a missing target from an expected business exception. | Collection failures can still yield `INCONCLUSIVE`. |
| F-NEW-02 · Study terminology and chronology | Addressed in documentation | The two v1 inventories and the v2 replication are identified distinctly. | The chronology and rationale for the intervening code edits remain unverified. |
| F-NEW-03 · Historical CLI compatibility | Addressed in tested scope | Explicit integrated v1 replay verifies the archived receipt. Omission gives an actionable error with exit 2. PAY-104 explicit history and archived AMGB and operational outputs pass. | Library and CLI callers must opt into integrated v1. |
| F-NEW-04 · Lifecycle and parity | Local regression verified, difference open | The local timeout cases pass for a running worker and a descendant holding the pipe. | Candidate 01 P16 divergence persists as a residual. Docker parity is `NOT_RUN`. |
| F-NEW-05 · Stale documentation counts | Addressed | The checkpoint distinguishes the Candidate 01, pre-renewal Candidate 02, and post-renewal results. | Historical execution timing anomaly remains unverified. |
| F-NEW-06 · Bandit B102 | Accepted residual | Exact B102 record renewed for `application_worker.py:66`. The new post-renewal scan and focused module-launch regressions confirm the finding and its tested role. | Worker process privileges and shared interpreter remain. |
| F-NEW-07 · Maintainability | Open, informational | Reviewed source and qualifying record changes are bound separately. | The reviewed implementation observations remain. |
| F-NEW-08 · Reproducibility | Open, informational | Fresh run logs carry command, environment, timestamps, exit codes, and digests. | Historical setup, lint totals, and identical reported timing remain unreconciled. |
| Exact-source renewal | Completed locally | Twenty-three renewed active anchors, six file reviews and one new B102 record. Post-renewal findings match 59/59. | Further source or finding drift requires review. |

[Independent findings](../rc2-distribution/provenance.md#itm-rc2-increment-01-independent-review-01) (artifact `results/itm-rc2-increment-01-independent-review-01/FINDINGS.md`) · [Historical remediation matrix](../rc2-increment-01-final-consolidation.md) · [Post-renewal regression](post-renewal-regression.md) · [Static reconciliation](static-analysis-reconciliation.md)
