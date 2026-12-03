# Production limitations

Publication as research software is not production approval. The following are blocking for any production claim: independent administration of all control identities and signer; isolated hostile candidate execution and independently trustworthy observation; service authentication and key lifecycle; real independent human approval and revocation, remote state reconciliation, merge-group enforcement and non-atomic race mitigation; externally administered monotonic journal anchors; independent security review and supply-chain review (including images, build tools and CLI providers). Legacy executors do not inherit RC.6 bounded capture. No test corpus is representative of every real agent failure.

The research package itself must still meet the [public release checklist](public-release.md). No permission to merge is created by publication.

## Open findings

| Finding | Current scope |
| --- | --- |
| F-01 — Partially remediated | The qualified fixture binds observations to declared verification contexts. Context coverage and external observation trust remain limited. |
| F-03 — Open | The approval handoff demonstrates synthetic custody. Independent organizational approval and revocation remain unqualified. |
| F-06 — Open | Registry continuity is relative to a supplied checkpoint. Trusted time and external witnessing remain open. |
| F-07 — Open | The release verifier checks bytes and Git identities under supplied trust. Independent signer authentication and organizational artifact custody remain open. |

See the [RC2 technical qualification](rc2-final-technical-qualification.md) for historical dispositions and the [RC.6 threat model](rc6-security-review.md) for the scoped controls.
