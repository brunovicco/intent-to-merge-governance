# Accepted residual limitations

The maintainer accepted the limits below for local, experimental use with trusted, repository-owned fixtures. Finding dispositions are retained. [Maintainer decision](MAINTAINER-DECISION.md) · [Finding matrix](finding-to-remediation.md)

| Residual | Scope and consequence |
| --- | --- |
| B102 `exec_used` | The reviewed call executes the resolved fixture module as `__main__` and retains the initialized namespace for declared calls. The fixture initializer runs with worker permissions. Bandit still reports medium severity and high confidence at `src/intent_merge/application_worker.py:66`. |
| Backend-specific lifecycle | Candidate 01 P16 was `INCONCLUSIVE` locally and `ADMISSIBLE` on Docker when a descendant retained an output pipe. Candidate 02's local tests reproduce timeout and `INCONCLUSIVE` with a sleeping worker and an open descendant pipe. Descendant cleanup has no independent assertion in that regression. |
| Unqualified local and Docker parity | Candidate 02 evidence is local. Formal Docker and Compose qualification and Candidate 02 parity are `NOT_RUN`. The prior Candidate 01 backend sample is historical. |
| Shared-interpreter observation | Application code and the observation channel share the worker interpreter. Local isolation is `none_fixture_only`. The evidence covers typed host-oracle comparisons with trusted fixtures. |
| Eleven curated configurations and zero held-out cases | V2 fixes expectations using known v1 outcomes. Results describe the curated configurations and synthetic governance inputs. Held-out performance and generalization remain unmeasured. |
| Historical study provenance | Both v1 inventories survive and carry different study-code hashes. The dates of first registration and outcome access, the earlier code bytes, and the rationale for the intervening edits remain unverified. |
| Declared-function coverage | The shipped PAY-104 plan exercises both `authorize` and `register`. A reduced custom plan can leave a missing operation unobserved. The function adapter and payment adapter have distinct wire observations. |
| Informational maintainability and reproducibility | F-NEW-07 and F-NEW-08 remain open. The review documents positional command construction, legacy executor conversion, naming and signing-domain documentation, and historical setup and analysis record gaps. Fresh runs establish the current outcomes. The identical timing in two historical consolidation logs and differing absolute Ruff totals remain historically unexplained. |

Integrated v1 replay requires the explicit archival profile. The current v2 default and the explicit CLI and library selectors are documented in the runbook. [Integrated replay runbook](../rc5-runbook.md#evidence-and-lifecycle)

[Fixture contract](../rc2-application-fixture-contract.md) · [Historical consolidation](../rc2-increment-01-final-consolidation.md) · [Study provenance](../rc2-increment-01-study.md) · [Study replication](../rc2-increment-01-study-v2.md) · [Independent findings](../rc2-distribution/provenance.md#itm-rc2-increment-01-independent-review-01) (artifact `results/itm-rc2-increment-01-independent-review-01/FINDINGS.md`) · [Review 02 transcript excerpt](../rc2-distribution/provenance.md#rc2-increment-01-maintainer-decision) (artifact `results/rc2-increment-01-maintainer-decision/independent-review-02-transcript-excerpt.md`)
