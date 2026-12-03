# Intent-to-Merge Governance (ITM)

**Evidence-bound, policy-governed and revocable agentic software delivery.**

[![RC2 experimental prerelease](https://img.shields.io/badge/prerelease-v2.0.0--rc.2-8957e5?style=flat-square&logo=github)](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.2)
[![Stable v1.0.0](https://img.shields.io/badge/release-v1.0.0-2563EB?style=flat-square&logo=github)](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0)
[![Main CI](https://github.com/brunovicco/intent-to-merge-governance/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/brunovicco/intent-to-merge-governance/actions/workflows/ci.yml)
[![Main security](https://github.com/brunovicco/intent-to-merge-governance/actions/workflows/security.yml/badge.svg?branch=main)](https://github.com/brunovicco/intent-to-merge-governance/actions/workflows/security.yml)
[![Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-64748B?style=flat-square)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Research / experimental](https://img.shields.io/badge/status-experimental-D97706?style=flat-square)](#trust-boundaries-and-limitations)
[![No merge authority](https://img.shields.io/badge/merge__authority-false-64748B?style=flat-square)](#trust-boundaries-and-limitations)

**English** · [Português (Brasil)](readme.pt-br.md) · [RC2 experimental](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.2) · [Stable release v1.0.0](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0) · [Security](SECURITY.md)

An AI coding agent can deliver a change that passes CI while violating a business invariant, exceeding its authorized scope or lacking an independent approval. A passing build is evidence of a test result, not a grant of merge authority.

ITM is a vendor-neutral **research and reference implementation** that explores how to govern the path from an explicit intent to a candidate merge decision. It separates generation, verification, policy and lifecycle state, so that a candidate can be technically correct and still be blocked.

> Agents generate code. Evidence supports trust. Policy grants authority. Autonomy must remain revocable.

**Status** — The current experimental candidate targets tag `v2.0.0-rc.3` and Python version `2.0.0rc3`. [RC2](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.2) was published on December 2, 2026. RC1 is a historical prerelease and [v1.0.0](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0) is the stable release.

`automated_qualification: REVIEW_REQUIRED`, `integration_authorized: false`, `publication_ready: false`, `production_ready: false`, `merge_authority: false`.

[Product documentation](docs/README.md) · [Engineering history](engineering/README.md) · [Evidence custody](evidence/README.md)

ITM governs changes against a previously established trusted specification and verification oracle. Current verification adapters are scenario-specific; vendor neutrality does not imply domain independence.

**On this page**

[What ITM explores](#what-itm-explores) · [Who should read this?](#who-should-read-this) · [How ITM relates to existing tools](#how-itm-relates-to-existing-tools) · [RC3 candidate documentation](#rc3-candidate-documentation) · [Changes in published RC2](#changes-in-published-rc2) · [Architecture](#architecture) · [Qualification](#qualification) · [Experimental results](#experimental-results) · [Quickstart — no agent credentials or paid calls](#quickstart--no-agent-credentials-or-paid-calls) · [Reproduce the studies](#reproduce-the-studies) · [Trust boundaries and limitations](#trust-boundaries-and-limitations) · [Documentation](#documentation) · [License and citation](#license-and-citation)

## What ITM explores

| Control | Question it addresses |
| --- | --- |
| Intent and scope | Does the change implement the requested behavior within authorized boundaries? |
| Provenance | Is the evidence bound to the exact Git base, head and tree? |
| Behavioral verification | Does the candidate satisfy acceptance criteria, generated properties and differential checks? |
| Convergence | Should the agent retry, stop on repeated failures or stop when its observed budget is exhausted? |
| Authorization | Are the required policy and approval conditions satisfied independently of code generation? |
| Operational autonomy | Is a decision still current, or has a lifecycle event revoked it? |

## Who should read this?

- **AI engineers and architects:** explore separation of generation, deterministic verification, and authority in coding-agent workflows.
- **Platform engineering, DevSecOps, and security teams:** experiment with candidate-bound evidence, fail-closed policy, and revocable decisions.
- **Researchers and quality engineers:** reproduce ablations, verify signed receipts, and examine control limitations.

## How ITM relates to existing tools

| Layer | Primary question |
| --- | --- |
| CI / tests | Did the change pass its configured checks? |
| Human or AI-assisted code review | Is the change understandable, appropriate, and free of issues that need review? |
| [Entire CLI](https://entire.io/about/cli) | What agent-session context is associated with the change in Git? |
| [Claude Ship](https://claude.com/resources/articles/introducing-claude-ship) | How can teams automate PR review, repair and policy-based approval? |
| **ITM (experimental)** | Does candidate-bound evidence satisfy the declared policy, and is the decision still current? |

These layers are complementary. The comparison describes their focus, not an exhaustive feature matrix. ITM does not replace CI, human review, or native branch protections. No integration with Entire or Claude Ship, or comparative tool benchmark, has been qualified.

## RC3 candidate documentation

RC3 reorganizes product documentation and engineering history and makes evidence custody explicit. RC3 qualification requires its own execution and review. See the [qualification runbook](docs/public-release.md).

## Changes in published RC2

| Area | Implemented and qualified scope |
| --- | --- |
| Behavioral evidence admissibility | Binds the verification context to the declared target and verification contract. A missing declared function is inadmissible when collection succeeds. [ADR 0001](docs/adr/0001-behavioral-evidence-admissibility.md) |
| Benchmark methodology | Records the comparison population, evidence boundaries and limitations of the curated fixtures. The study has no held-out denominator. [Fixture study](docs/rc2-increment-01-study-v2.md) |
| Finding disposition | Captures and audits individual dispositions with exact provenance. Policy integration and automated consumption remain deferred. [ADR 0002](docs/adr/0002-finding-disposition-governance.md) |
| Decision authority and historical replay | Current decisions require current bindings and eligible approvals. Explicit historical profiles reproduce recorded outcomes. [Decision contracts](docs/rc2-decision-contracts.md) |
| Observation freshness | Binds operational observations to the applicable candidate and governs confirmation, uncertainty and recovery. External publication remains separately authorized. [ADR 0004](docs/adr/0004-publication-observation-freshness.md) |
| Approval custody | Adds an opt-in synthetic PAY-104 handoff with a local single-use challenge. Independently operated approval custody remains open. [ADR 0005](docs/adr/0005-independent-approval-custody.md) |
| Registry continuity | Adds a standalone checkpoint-relative continuity reference. Trusted time, an external witness and consumer integration remain open. [ADR 0006](docs/adr/0006-registry-continuity.md) |
| Release authenticity | Adds offline signature, inventory and artifact verification with optional local Git correspondence. Release custody and external signer trust remain open. [ADR 0007](docs/adr/0007-release-authenticity.md) |
| Maintenance and security | Consolidates validators and exact-source diagnostics. The security gate classifies four reviewed public-key fixture findings and two verified integrity digests under exact dispositions. [Release qualification](docs/public-release.md) |

## Architecture

```mermaid
flowchart TB
    classDef intent fill:#E0F2FE,stroke:#0284C7,color:#0C4A6E,stroke-width:1.5px;
    classDef agent fill:#F1F5F9,stroke:#64748B,color:#0F172A,stroke-width:1.5px;
    classDef verify fill:#FEF3C7,stroke:#D97706,color:#78350F,stroke-width:1.5px;
    classDef evidence fill:#EDE9FE,stroke:#7C3AED,color:#3B0764,stroke-width:1.5px;
    classDef ok fill:#DCFCE7,stroke:#16A34A,color:#14532D,stroke-width:1.5px;
    classDef block fill:#FEE2E2,stroke:#DC2626,color:#7F1D1D,stroke-width:1.5px;
    subgraph L["01 · Integrated candidate lab — AUTH-201"]
        direction TB
        A(["Intent + policy"]):::intent --> B["Agent / fixture"]:::agent
        B --> C["Exact Git candidate<br/>+ behavioral verification"]:::verify
        C --> D{"Bounded convergence"}:::verify
        D -->|Retry within budget| B
        D -->|Record outcome| E["Signed lab receipt"]:::evidence
        E --> F["Local lifecycle journal"]:::evidence
        G["Authenticated synthetic events"]:::agent --> F
        F --> H["Checkpoint comparison"]:::verify
    end
    subgraph S["02 · Separate distributed simulation"]
        direction TB
        J["6 synthetic HTTP controls"]:::agent --> K["Signed decisions + aggregator"]:::evidence
    end
    subgraph R["03 · GitHub trust domain"]
        I["External evidence gate"]:::agent
        X(["Lab profile rejected"]):::block
        I --> X
    end
    subgraph Q["04 · Standalone RC2 references"]
        direction TB
        QA["Approval custody fixture"]:::agent
        QB["Registry continuity"]:::verify
        QC["Offline release authenticity"]:::verify
    end
    E -.->|Does not grant authority| I
```

The diagram separates the integrated runtime, distributed simulation, GitHub trust domain and standalone RC2 references. End-to-end production integration remains outside the qualified scope. A lab receipt cannot authorize the external gate. See [architecture and trust boundaries](docs/architecture.md).

The repository also includes Claude Code and Codex adapters, historical signed evidence replay, multi-repository compatibility and compensation fixtures, and operational GitHub experiments.

### Decision path — AUTH-201 fixture

```mermaid
flowchart TD
    classDef intent fill:#E0F2FE,stroke:#0284C7,color:#0C4A6E,stroke-width:1.5px;
    classDef agent fill:#F1F5F9,stroke:#64748B,color:#0F172A,stroke-width:1.5px;
    classDef verify fill:#FEF3C7,stroke:#D97706,color:#78350F,stroke-width:1.5px;
    classDef evidence fill:#EDE9FE,stroke:#7C3AED,color:#3B0764,stroke-width:1.5px;
    classDef ok fill:#DCFCE7,stroke:#16A34A,color:#14532D,stroke-width:1.5px;
    classDef block fill:#FEE2E2,stroke:#DC2626,color:#7F1D1D,stroke-width:1.5px;
    A(["Explicit intent"]):::intent --> B["Fixture candidate"]:::agent
    B --> C{"Behavioral verification"}:::verify
    C -->|Recoverable failure within budget| B
    C -->|Terminal failure| X(["BLOCK / no authorization"]):::block
    C -->|Repair passes| D["Convergence PASSED"]:::ok
    D --> E{"Independent approval and external evidence?"}:::verify
    E -->|Missing in the lab| X
    E -.->|Outside qualified scope| Y["Separate external evaluation"]:::agent
```

The second diagram depicts the fixture repair path: verification success does not authorize a merge. External evaluation is a conceptual boundary, not a positive path validated by the lab.

## Qualification

The historical results below apply to published RC2. See the [RC3 runbook](docs/public-release.md) for the current candidate requirements.

### Published RC2 qualification

Final qualification applies to the [integrated commit `15846b7`](https://github.com/brunovicco/intent-to-merge-governance/commit/15846b7b89ae6c072dc235d9e4a09e0c60a66154), whose tree exactly matches the signed candidate. See [post-merge governance](https://github.com/brunovicco/intent-to-merge-governance/actions/runs/46922887258), [post-merge security](https://github.com/brunovicco/intent-to-merge-governance/actions/runs/46922887254), [tag governance](https://github.com/brunovicco/intent-to-merge-governance/actions/runs/46926643986) and [tag security](https://github.com/brunovicco/intent-to-merge-governance/actions/runs/46926644051).

| Check | Observed result |
| --- | --- |
| Minimal unittest environment | **576 of 577 passed**, with one expected telemetry skip. |
| Telemetry-enabled unittest environment | **577 of 577 passed**. |
| Docker, historical replay and benchmarks | Docker fixtures, historical replay and benchmark steps passed in post-merge qualification. |
| Exact-source review | 104 source-review pins verified; 837 inventory entries. |
| Secret preflight and Bandit | Security gate passed. The D1 reproduction reviewed 64 Bandit findings with none unresolved. |
| Gitleaks | Six findings detected and classified: four fixture public keys and two integrity digests. Not an empty raw scan. |
| Dependency audit | No known vulnerabilities reported at execution time. |
| CodeQL | Post-merge Python and Actions analyses succeeded. The earlier PR aggregate remained NEUTRAL due to a configuration mismatch. |
| Distribution | Signed tag, manifest and checksums; 838-file canonical ZIP verified in the maintainer-designated signer context. |

The historical [D2 qualification](https://github.com/brunovicco/intent-to-merge-governance/commit/569391bbfb2f3803341adf0b91f3119311b75743) and [D1 reproduction](https://github.com/brunovicco/intent-to-merge-governance/actions/runs/46867369815) retain their own scopes. The results above refer to the published commit, not future changes on `main`.

### Signed RC2 distribution

Download the canonical ZIP and six accompanying files from the [experimental release](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.2). The ZIP contains 838 files, including the inventory. The manifest, its OpenPGP signature, `SHA256SUMS`, `SHA256SUMS.asc`, `COMMIT` and `release-public.gpg` support verification under the [ADR 0007 authenticity contract](https://github.com/brunovicco/intent-to-merge-governance/blob/v2.0.0-rc.2/docs/adr/0007-release-authenticity.md).

Independently authenticate the full signer fingerprint and the expected release and tag object identities before trusting the included public keyring. Use a trusted copy of `scripts/verify_release.py` and its sibling `release_inventory.py`, with a trusted local Git repository for source correspondence. GitHub-generated source archives are not the signed canonical ZIP. Verification does not establish independent organizational trust or production readiness.

## Experimental results

### Historical releases and studies

The [RC1 qualification record](docs/qualification-v2-rc1.md) describes the historical prerelease and its separate experimental scope.

The published [v1.0.0 release notes](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0) record the final local qualification and subsequent successful GitHub Actions runs on the signed release commit.

| Qualification | Observed result | Scope |
| --- | --- | --- |
| Regression suite | **224/224 passed** | Maintainer's Mac, final local candidate |
| GitHub Actions | **2/2 workflows passed** | Signed v1.0.0 commit, tests and security checks |
| Distributed control plane | **15/15 expected outcomes** | Six synthetic Compose services; 14 negative cases blocked |
| Offline decision receipt replay | **15/15 verified** | Wrong trust pin rejected; no current ALLOW at replay |
| Python dependency audit | **0 known vulnerabilities reported** | Seven audited runtime dependencies, point-in-time snapshot |
| Static analysis | 57 findings reviewed; 0 HIGH; 39 lab residuals remain | Scoped Bandit review, not absence of risk |
| Secret scan | Four public-key fixture findings reviewed; none unresolved | Gitleaks qualification, not an empty raw scan |

### Why passing CI is not enough

In the RC.3 adversarial ablation, 25 curated candidates (20 unsafe and five safe) were evaluated against progressively stronger controls:

| Cumulative strategy | Unsafe candidates accepted | Safe candidates accepted |
| --- | ---: | ---: |
| S0 — Deliberately weak CI | 20/20 | 5/5 |
| S1 — Scope and intent | 15/20 | 5/5 |
| S2 — Behavioral oracle | 10/20 | 5/5 |
| S3 — Signed synthetic controls | 0/20 | 5/5 |

The 20 historically labelled unsafe rows comprise ten behavioral, structural or scope defects and ten injected governance faults on safe reference code. The two groups had S0–S3 accepts of 10/5/0/0 and 10/10/10/0 respectively. The S2-to-S3 reduction measures synthetic governance fault detection. The RC1 review separately identified a candidate whose behavior depended on the module-loading context. Fresh, signed evidence can accurately bind observations from a context that misses a business-rule violation.

A separate historical AMGB study replayed 19 signed fixed traces: unsafe accepts fell from 10/15 to 8/15, 6/15, 5/15 and finally 0/15, with all four safe traces accepted at each stage. These are distinct curated studies; do not pool their denominators or interpret them as real-world incident rates.

Live Claude Code and Codex pilots also produced passing first-attempt candidates. The RC.3 untrusted-context challenge observed no retained unauthorized marker. These small pilots do not establish model superiority, hostile-code isolation or successful live iterative repair. See [methodology](docs/benchmark-methodology.md) and [experimental results](docs/experimental-results.md).

## Quickstart — no agent credentials or paid calls

Requirements: Python 3.11+, Git and `uv` (0.12.10 was used for qualification). Use a reviewed compatible version of uv; do not resolve a new lock implicitly. Docker is needed for the optional Docker and live-agent studies, not the local fixture below.

```sh
# Run from the reviewed checkout.
python3 scripts/release_inventory.py verify --require-lock
uv sync --locked --extra telemetry
uv run --locked python scripts/integrated_runtime.py run --fixture repair --out results/repair
```

Expected: two attempts, convergence `PASSED`, governance `BLOCK`, `merge_authority: false`. The fixture demonstrates a successful repair without granting merge authority. Use a fresh output directory for every run.

To run the full regression suite:

```sh
uv run --locked python -m unittest discover -s tests -v
```

To reproduce the published version, use the `v2.0.0-rc.2` tag checkout or the authenticated canonical ZIP from the [RC2 release assets](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.2). The tag and its ZIP remain immutable; `main` may contain later documentation changes. The inventory checks consistency, not authority. The [stable v1.0.0 release](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0) remains available separately.

## Reproduce the studies

Run from a locked checkout after the quickstart setup. Each command uses a fresh output directory.

| Study | Command | Scope |
| --- | --- | --- |
| Historical AMGB | `uv run --locked intent-merge benchmark-replay --profile historical-v1 --bundles examples/amgb-v1/bundles --public-key examples/amgb-v1/signer.pub --output results/amgb-replay` | 19 signed curated traces |
| Adversarial ablation | `uv run --locked python scripts/adversarial_benchmark.py --out results/adversarial` | 25 curated candidates |
| Distributed control plane | `uv run --locked python scripts/control_plane.py demo --out results/control-plane` | Six synthetic controls; 15 cases |
| Integrated runtime | `uv run --locked python scripts/integrated_runtime.py run --fixture repair --out results/runtime` | AUTH-201 fixture repair |
| Journal checkpoint | `uv run --locked python scripts/journal_checkpoint.py --db results/runtime/lifecycle.sqlite` | Run after the integrated fixture; compare against a separately trusted current pin |

Archived integrated v1 receipts require the explicit selector `--profile integrated-candidate-lab-v1` and an independently pinned public verifier key. See the [historical replay command](docs/rc5-runbook.md#evidence-and-lifecycle).

The optional Docker fixture uses the installed Docker engine and the reviewed checkout.

```sh
uv run --locked intent-merge demo --scenario happy --executor docker --out results/docker-happy
```

The separate [synthetic Compose runbook](docs/rc4-runbook.md#compose-reproduction-not-validated-in-authoring-environment) covers lab key setup and the six-control topology. The RC3 Compose image label is `itm-control-plane:2.0.0rc3-locked`. For opt-in live agents and older examples, see the [versioned runbooks](HISTORY.md). Keep production credentials and sensitive repositories out of all demos.

## Trust boundaries and limitations

- F-01 behavioral evidence admissibility is partially remediated. F-03 independent approval custody, F-06 trusted registry continuity, and F-07 release artifact authenticity remain open. [Historical technical baseline](docs/rc2-final-technical-qualification.md)
- No hostile-code isolation, independently administered verifier identities, real human approval withdrawal or merge-queue enforcement has been qualified.
- The lab candidate and observation worker share an interpreter. Process separation and resource-limited Docker do not establish privilege separation. Run live agents only under a disposable separate OS identity or VM without privileged credentials.
- Local journal rollback detection requires a separately trusted current checkpoint. Synthetic lifecycle events are not evidence of organizational approval revocation.
- GitHub preflight and evidence-gate checks are not atomic remote authorization; TOCTOU remains. The real lab published negative checks and updated a non-authorizing check from success to failure. No actual merge was attempted.
- Usage budgets depend on observed self-reported telemetry, not a provider hard cap or billing guarantee. Live multi-attempt repair was not demonstrated.
- The Python audit does not cover the OS, container base image or complete scanner/build toolchain. The reviewed process/PATH risks remain within the experimental scope.

## Documentation

[Product documentation](docs/README.md) · [Engineering history](engineering/README.md) · [Evidence custody](evidence/README.md)

| Topic | Reference |
| --- | --- |
| Architecture and evidence profiles | [Architecture](docs/architecture.md) · [Decision contracts](docs/rc2-decision-contracts.md) |
| RC2 findings and scope | [Historical technical baseline](docs/rc2-final-technical-qualification.md) · [Historical migration guide](docs/migration-v2.md) |
| Benchmark design and outcomes | [Methodology](docs/benchmark-methodology.md) · [Results](docs/experimental-results.md) |
| Threat model and remaining risks | [Security review](docs/rc6-security-review.md) · [Production limitations](docs/production-limitations.md) |
| Release qualification and reproducibility | [Runbook](docs/public-release.md) · [Published RC2](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.2) · [Stable release](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0) |
| Version history and advanced demos | [History](HISTORY.md) · [Changelog](CHANGELOG.md) |
| Responsible disclosure and contributions | [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) |

Supplementary technical documentation is in English. Historical runbooks and evidence retain their original candidate status and qualification scope. Maintainer publication approvals are release-specific; they do not retroactively change historical reports or confer production readiness.

## License and citation

Apache License 2.0 — see [LICENSE](LICENSE), [NOTICE](NOTICE) and the maintainer approval in the [v1.0.0 release notes](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0). Cite the package version, the exact commit and the relevant experiment. For results from published RC2, cite `2.0.0rc2` and the integrated commit above; for historical results, cite their corresponding version and commit. See [CITATION.cff](CITATION.cff).

Independent research project, not affiliated with Anthropic, OpenAI, Entire or GitHub.
