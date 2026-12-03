# Evidence custody

| Release or record | Scope and provenance |
| --- | --- |
| RC3 candidate | Target designation `v2.0.0-rc.3`, Python version `2.0.0rc3`. Candidate execution and review records are retained locally under ignored `results/` and bind the exact candidate identity through detached receipts. See the [release runbook](../docs/public-release.md). |
| Published RC2 | The experimental prerelease was published on December 2, 2026. The signed annotated tag designates integrated commit `15846b7b89ae6c072dc235d9e4a09e0c60a66154` and tree `af542db6f6a3034afeaa0bad38ebd04d4d48aa6e`. The release carries the canonical ZIP and detached verification artifacts. [Release and integrated qualification](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.2) |
| RC2 distribution checkpoint | Original [evidence index](../docs/rc2-distribution/evidence-index.json), [provenance and retrieval classes](../docs/rc2-distribution/provenance.md), and [qualification status](../docs/rc2-distribution/qualification-status.json). These records describe the earlier distribution assessment and retain its approval and execution status. |
| RC2 technical checkpoints | [Final technical baseline](../docs/rc2-final-technical-qualification.md) and [reconciliation](../docs/rc2-reconciliation-qualification/qualification.md) describe their technical scopes. The [active exact-source review baseline](../docs/rc2-increment-01-bandit-review.json) stays at the path used by the Bandit classifier. |
| Published RC1 | The historical experimental prerelease and its [qualification record](../docs/qualification-v2-rc1.md). [Published artifacts](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.1) |
| Stable v1.0.0 | Stable research release and its [earlier source-candidate record](../docs/final-qualification.md). [Published scope and artifacts](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0) |

Historical evidence remains under its original Git identities. Use the original commit or tag when interpreting referenced paths and check the recorded digest and size. A digest for a controlled or unavailable item records its identity under the historical custody assessment. Access must come through the recorded custodian. Historical signed fixtures and report bytes remain under [examples](../examples).

Verify the RC2 archive under [ADR 0007 as published](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/adr/0007-release-authenticity.md). The stable and RC1 releases use their original checksum and tag contracts. Recipients must establish signer trust independently. Release publication confers no production or merge authority.
