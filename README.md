# Intent-to-Merge Governance (ITM)

**Evidence-bound, policy-governed and revocable agentic software delivery.**

[Português (Brasil)](readme.pt-br.md) · [Experimental prerelease v2.0.0-rc.3](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.3) · [Stable release v1.0.0](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0) · [Apache-2.0](LICENSE)

| Intent | Evidence | Policy | Authority |
| :--- | :--- | :--- | :--- |
| What is allowed? | What actually happened? | Do the rules hold? | Who can act? |

> **Passing tests is evidence, not permission to merge.**

ITM is an independent research reference for evaluating whether an exact software change satisfies a trusted intent, behavioral oracle and governance policy. It separates candidate generation, observation, decision and lifecycle state. A passing fixture or CI check establishes a result only within its own scope.

## How it works

```mermaid
flowchart TD
    I["Trusted intent, scope and policy"] --> A["Agent proposes a change"]
    A --> C["Exact Git candidate: base, head, tree"]
    C --> O["Fixture worker and behavioral oracle"]
    O --> V{"Evidence admissible?"}
    V -->|No| B["Block or stop"]
    V -->|Yes| P["Policy evaluation and scoped approvals"]
    P --> D{"Policy satisfied?"}
    D -->|No| B
    D -->|Yes| R["Scoped decision or lab receipt"]
    R -.-> G["Separate operational gate and external evidence"]
    G --> N["Native GitHub enforcement"]
    classDef stop fill:#a23b42,color:#fff,stroke:#a23b42;
    classDef evidence fill:#176b70,color:#fff,stroke:#176b70;
    classDef boundary fill:#354b70,color:#fff,stroke:#354b70;
    class B stop;
    class O,V,R evidence;
    class G,N boundary;
```

Conceptual map of the reference profiles, not a single executable pipeline. Local lab receipts cannot substitute for external operational authorization. GitHub's native rules retain remote merge enforcement.

| Boundary | Responsibility |
| --- | --- |
| Candidate and observation | Bind exact Git identities, trusted fixture inputs, worker and observed behavior. |
| Policy and approval | Evaluate scope, admissibility, checks and applicable approval bindings. |
| Lifecycle and revocation | Track local receipt state and reconcile against trusted observations; stale evidence cannot be assumed current. |
| Operational enforcement | Separate external controls and publication freshness from local lab semantics. |

[Architecture and trust boundaries](docs/architecture.md) · [Decision contracts](docs/rc2-decision-contracts.md) · [Security model](SECURITY.md)

## Quickstart

Use a reviewed checkout with Git, Python 3.11 and uv 0.12.10. To reproduce the published RC3, check out its tag in a clean working directory. The local fixture uses synthetic data and requires no model credentials.

```sh
python3 scripts/release_inventory.py verify --require-lock
uv sync --locked --extra telemetry
uv run --locked --extra telemetry python scripts/integrated_runtime.py run --fixture repair --out results/repair
```

### AUTH-201 — repair without merge authority

```mermaid
flowchart LR
    A["Attempt 1"] --> B["Repair"] --> C["Attempt 2"] --> D["Convergence: PASSED"]
    D --> E["Governance: BLOCK"]
    E --> F["merge_authority: false"]
    classDef pass fill:#176b70,color:#fff,stroke:#176b70;
    classDef stop fill:#a23b42,color:#fff,stroke:#a23b42;
    class D pass;
    class E,F stop;
```

The recorded fixture repairs a candidate in two attempts, but governance still blocks it. This is the expected scoped lab outcome, not a live-agent or production claim. Use a fresh results directory for each run.

[More fixtures, Docker, Compose and historical replay](docs/public-release.md#operate-the-reference)

## What has been measured

### Historical adversarial ablation — 25 curated candidates

| Cumulative control | Unsafe accepts (out of 20) | Safe accepts (out of 5) |
| --- | --- | --- |
| S0 — Weak CI | 20/20 ▰▰▰▰ | 5/5 |
| S1 — Intent and scope | 15/20 ▰▰▰▱ | 5/5 |
| S2 — Behavioral oracle | 10/20 ▰▰▱▱ | 5/5 |
| S3 — Signed synthetic controls | 0/20 ▱▱▱▱ | 5/5 |

These are curated historical research cases, not incident-rate estimates or proof of production safety. The S2-to-S3 change measures synthetic governance-fault detection. Other studies use different populations and must not be combined.

### Published RC3 — qualification of the exact release

| Minimal regression | Telemetry regression | Authenticity tests |
| :---: | :---: | :---: |
| 576 passed / 1 skip | 577 passed | 26 passed |

RC3 also reports successful Docker, Compose, historical replay, benchmarks and security qualification, with all 64 active Bandit observations accounted for (not zero findings). Documentation was reduced from 138 to 15 files under docs/; 115 historical records were retired from the current tree with verified historical retrieval. These results apply to the signed RC3 release, not later main commits.

[Methodology, denominators and limitations](docs/benchmark-methodology.md) · [RC3 release and evidence](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.3) · [Governance CI](https://github.com/brunovicco/intent-to-merge-governance/actions/runs/47159701194) · [Security CI](https://github.com/brunovicco/intent-to-merge-governance/actions/runs/47159700991)

## Verify the published release

```mermaid
flowchart TD
    A["Exact reviewed commit and tree"] --> B["Release inventory"]
    A --> T["Signed annotated tag"]
    B --> Z["Canonical ZIP"]
    T --> M["Detached signed manifest"]
    Z --> M
    M --> V["Recipient verification"]
    K["Independently designated trusted key"] --> V
    Z --> V
    classDef evidence fill:#176b70,color:#fff,stroke:#176b70;
    class B,T,Z,M,V evidence;
```

Download the seven canonical distribution assets from the RC3 release. GitHub-generated source archives are not the signed canonical ZIP. Use ADR 0007 and the existing recipient verifier with independently designated signer trust. A valid signature alone does not establish organizational authority.

| Published identity | Value |
| --- | --- |
| Git tag | `v2.0.0-rc.3` |
| Python | `2.0.0rc3` |
| Commit | [`3d474db21aad`](https://github.com/brunovicco/intent-to-merge-governance/commit/3d474db21aad56204d33e12bdfbffca0664fcb90) |
| Canonical ZIP members | 727 |

[Signed release assets](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.3) · [ADR 0007](docs/adr/0007-release-authenticity.md) · [Historical evidence catalog](evidence/README.md)

## Documentation

| Area | Start here |
| --- | --- |
| Architecture | [Components and trust boundaries](docs/architecture.md) |
| Decision contracts | [Current decisions, application observations and historical replay](docs/rc2-decision-contracts.md) |
| Operations | [Local, Docker, Compose and integration procedures](docs/public-release.md#operate-the-reference) |
| Evaluation | [Methodology and results](docs/benchmark-methodology.md) |
| Security | [Security model, limitations and private reporting](SECURITY.md) |
| Release qualification | [Qualification, source review and authenticity](docs/public-release.md#qualify-the-exact-candidate) |
| Accepted ADRs | [Product documentation index](docs/README.md#architecture-decision-records) |
| Evidence and history | [Evidence catalog](evidence/README.md) · [Engineering history](engineering/README.md) · [Changelog](CHANGELOG.md) |

## Status and scope

RC3 is a published experimental prerelease. The signed RC2 prerelease and stable v1.0.0 research release retain their own qualification and artifacts. Later main changes require their own applicable qualification. Lab receipts, historical replay and successful publication are not grants of runtime merge authority.

The RC3 review remains FAVORABLE_WITH_CONDITIONS (C1–C5 satisfied); SR-1 and SR-6 remain open. F-01 is partially remediated; F-03, F-06 and F-07 remain open. Independent organizational reviewer and signer trust remain unqualified.

Reference outputs do not grant integration or publication authority; maintainer decisions for a release are separate.

`integration_authorized: false` · `publication_ready: false` · `production_ready: false` · `merge_authority: false`

[Apache-2.0 license](LICENSE) · [Notice](NOTICE) · [Citation](CITATION.cff) · [Contributing](CONTRIBUTING.md)

Cite the exact package version, commit and experiment. Independent research project with no affiliation to Anthropic, OpenAI, Entire or GitHub.
