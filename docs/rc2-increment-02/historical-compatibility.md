# Increment 02 historical compatibility

| Contract | Verification | Result |
| --- | --- | --- |
| PAY `historical-v1` | The signed AMGB happy bundle verifies with the explicit v1 profile. The current default rejects that bundle, and the v1 profile rejects a signed current bundle. | PASS |
| PAY `historical-rc1` | An isolated copy of frozen commit `3498db8c0ccb7dc5a677901de59a90c906ce1a19` created a synthetic PAY happy fixture. Current CLI audit selected `historical-rc1` and recomputed its recorded v2 approvals, claim and policy decision. The audit output reported the same ledger root and `merged: true` as the recorded fixture. It reported `current_authorization: false` and `merge_authority: false`. | PASS |
| PAY `current` and counterfactual | Current signed bundles retain recorded decisions. The identity replay keeps the allow and deny outcomes. The supported policy change produces hypothetical eligibility with fresh authorization still required. Invalid profile, mixed envelopes and malformed recorded context are rejected. | PASS |
| AMGB v1 | Offline replay of the 19 archived signed bundles produced `report.json`, `report.html`, `strategies.csv` and `scenario-matrix.csv`. All four files matched their archived bytes. | PASS |
| Operational v1 | The local operational demo produced `report.json` and `report.html` with identical archived bytes. | PASS |
| Integrated v1 | Both library and CLI tests reproduced the retained integrated receipt under its explicit archival profile. | PASS |

Generated outputs used temporary directories. The candidate inventory checks the archived source and all `examples/` files against the preserved checkpoint, including signed artifacts and reports. The standalone original RC1 review package and raw probes remained unavailable. [Historical byte comparison](../rc2-distribution/provenance.md#rc2-increment-02) (artifact `results/rc2-increment-02/historical-byte-comparison.log`) · [Frozen RC1 audit](../rc2-distribution/provenance.md#rc2-increment-02) (artifact `results/rc2-increment-02/historical-rc1-audit.log`) · [Qualification](qualification.md)
