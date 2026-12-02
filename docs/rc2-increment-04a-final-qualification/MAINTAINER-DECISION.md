# Increment 04A maintainer decision

The maintainer accepts ADR 0006 and its standalone, opt-in registry v2 continuity reference. The maintainer accepts the initial independent review recommendation, **ACCEPT WITH REQUIRED CONDITIONS**, and the focused follow-up recommendation, **READY FOR EXACT-SOURCE QUALIFICATION**. M1, M2 and M3 are `CLOSED`. The maintainer approves the standalone scope and preserves the deferred `local_approval` integration, continuity projection in `local_approval` results, ledger checkpoint digest, and the trusted-time requirement (04-3 and T3, Increment 04B). F-03 and F-06 remain `OPEN`. [ADR 0006](../adr/0006-registry-continuity.md)

The maintainer authorizes exact-source review renewal for `src/intent_merge/registry_continuity.py` and `tests/test_registry_continuity.py`, the applicable qualification-record amendments, a documentation-only portability correction limited to the absolute local paths in the candidate report, local regression and historical compatibility qualification, updated development inventory, evidence index and provenance, and one signed local Increment 04A commit subject to successful mandatory qualification.

| Record | Disposition |
| --- | --- |
| Initial independent review | `ACCEPT WITH REQUIRED CONDITIONS` |
| Focused follow-up review | `READY FOR EXACT-SOURCE QUALIFICATION` |
| M1 checkpoint ownership | `CLOSED` |
| M2 standalone scope | `CLOSED` |
| M3 lifecycle and evidence accuracy | `CLOSED` |
| `dataclasses.replace` incompatibility of `TrustedReference` | `DEFERRED` to the Increment 06 maintainability backlog |
| Interrupted-bootstrap limitation | Documented in ADR 0006. No recovery mechanism is implemented |
| Exact-source qualification | `AUTHORIZED` |
| F-03 | `OPEN` |
| F-06 | `OPEN` |

**Review results by provenance.** The focused follow-up review independently reproduced 38 registry continuity tests, the 99-test targeted selection, six byte-identical historical reports and the two exact-source failures before renewal. Its mutation check showed that the two ownership regression tests fail on the pre-remediation module and pass on the corrected one. The implementation reported the 99-test selection, the historical comparisons and the exact-source failures. The retained observations are the original full-discovery run and the original review. This qualification reran every check listed in its execution index.

This decision records the maintainer's in-session authorization. Reviewer identity and authorship are unverified, and the review sessions are not organizationally independent evidence. The synthetic fixture result establishes no trusted time, independently operated custody, global single-use guarantee or production recovery assurance.

Automated qualification remains `REVIEW_REQUIRED`. Integration, publication, production and merge authority remain false. Push, pull request creation, merge, tagging, publication, remote configuration changes, workflow changes, off-host evidence upload, Increment 04B and Increment 05 remain outside this authorization.
