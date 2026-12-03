# Security model and reporting

ITM is an experimental research reference. Use synthetic fixtures and separate, disposable identities for any live agent experiments. Keep production credentials, sensitive repositories and control-plane keys outside agent workspaces. The project makes no production or merge authority claim.

## Trust boundaries

- The verifier ties observations to an exact candidate and declared execution context. The candidate and worker share an interpreter. Process separation and resource-limited Docker provide bounded fixture execution, with hostile-code isolation unqualified.
- The synthetic approval handoff and distributed controls use designated keys and fixture inputs. Real organizational approvals, withdrawal and independently administered control identities remain unqualified.
- Lifecycle and registry checks depend on a trusted current checkpoint. Local SQLite records and caller-supplied time leave rollback, trusted time and independent witnessing outside the established guarantee.
- The GitHub adapter observes remote reviews, checks, head and base, then rechecks before a diagnostic publication. Race windows remain. GitHub’s native branch and merge rules are the remote enforcement boundary.
- Signed release verification binds Git and distribution bytes under explicitly supplied signer trust. Verify signer identity independently. The artifact keyring leaves independent organizational trust and revocation outside the verified scope.

| Finding | Remaining limitation |
| --- | --- |
| F-01, partially remediated | Behavioral observations are bound to declared contexts. Coverage and independent observation trust remain limited. |
| F-03, open | Approval handoff establishes synthetic custody. Independent organizational approval and revocation remain unqualified. |
| F-06, open | Registry continuity is relative to a supplied checkpoint. Trusted time and external witnessing remain open. |
| F-07, open | Verification authenticates bytes under supplied trust. Organizational key and artifact custody remain open. |

Production claim prerequisites include independent control identities, isolated hostile-code execution, service authentication and key lifecycle, actual approval and revocation enforcement, remote reconciliation, merge-queue and race mitigation, off-host monotonic anchors, and independent supply-chain review. The Python runtime audit covers its locked dependency graph. Container base, OS and build tooling have separate assurance needs.

See the [current architecture](docs/architecture.md), [release qualification and disclosure checks](docs/public-release.md#supply-chain-and-disclosure-checks), and [historical RC.6 threat model](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/rc6-security-review.md).

## Private reporting

Report suspected vulnerabilities privately to the repository maintainer using a private security advisory if enabled. Keep credentials, raw agent logs, vulnerability details and sensitive repository information out of public issues. Check availability of the private reporting route before publication. The package configures no reporting channel or response SLA.
