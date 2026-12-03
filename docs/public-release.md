# Operations, qualification and release authenticity

The current experimental candidate targets Git `v2.0.0-rc.3` and Python `2.0.0rc3`. Published RC2 and stable v1.0.0 have their own scope and artifacts. [Evidence catalog](../evidence/README.md)

## Operate the reference

Use the [quickstart](../README.md#quickstart) for setup. The following commands run against reviewed synthetic fixtures with separate output directories. Use `uv run --locked --extra telemetry` when invoking them from the project environment.

| Purpose | Command |
| --- | --- |
| Integrated repair | `python scripts/integrated_runtime.py run --fixture repair --out results/repair` |
| Local journal digest | `python scripts/journal_checkpoint.py --db results/repair/lifecycle.sqlite` |
| Local distributed lab | `python scripts/control_plane.py demo --out results/control-plane` |
| Exact candidate Docker fixture | `intent-merge demo --scenario happy --executor docker --out results/docker-happy` |
| Signed historical AMGB | `intent-merge benchmark-replay --profile historical-v1 --bundles examples/amgb-v1/bundles --public-key examples/amgb-v1/signer.pub --output results/amgb-replay` |
| Operational and adversarial studies | `python scripts/operational_demo.py --out results/operational-study` and `python scripts/adversarial_benchmark.py --out results/adversarial` |

A journal comparison needs a separately trusted latest digest. Use explicit historical profiles for recorded evidence. For integrated v1 receipts, supply `--profile integrated-candidate-lab-v1` and independently designate the verifier key. See the [historical replay instructions](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/rc5-runbook.md#evidence-and-lifecycle) and [current decision contracts](rc2-decision-contracts.md).

### Docker Compose lab

Use a trusted disposable host with Docker, reviewed lab inputs and no live credentials. The Compose topology runs six synthetic controls under distinct lab keys on an internal network. Services receive their own read-only key directories. The coordinator gets its own key and the public trust inventory. Keep generated keys and result state in ignored directories.

```sh
export ITM_UID=$(id -u) ITM_GID=$(id -g)
export ITM_LAB_KEYS="$PWD/.itm-lab-keys"
export ITM_LAB_RESULTS="$PWD/results/compose"
mkdir -p "$ITM_LAB_RESULTS"
uv run --locked --extra telemetry python scripts/control_plane.py init --keys "$ITM_LAB_KEYS"
docker compose -f compose.control-plane.yaml --profile run config --quiet
docker compose -f compose.control-plane.yaml build
docker compose -f compose.control-plane.yaml up -d --wait
docker compose -f compose.control-plane.yaml run --rm coordinator
docker compose -f compose.control-plane.yaml down
```

Use a fresh key directory and results directory. The coordinator writes `compose-study/report.json` under the results directory. Record configuration validation, image build, runtime results and cleanup separately. See the [original RC.4 lab procedure](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/rc4-runbook.md#compose-reproduction-not-validated-in-authoring-environment) for the historical scope and troubleshooting context.

### Operational integration

The reference GitHub adapter separates webhook intake, the local journal, the App worker and the external verifier. Use a dedicated test repository, trusted out-of-tree configuration and operator-controlled credentials. The established procedure uses loopback ingress, separate webhook and worker credentials, and a dry-run worker by default. The worker’s publication output is a diagnostic check bound to the observed head. GitHub’s native rules retain merge enforcement. Keep [publication freshness](adr/0004-publication-observation-freshness.md) and the [security limitations](../SECURITY.md) in scope.

The [original integration guide](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/operational-integration.md) records the App permissions, webhook and worker commands, external assertion contract, persistent recovery, agent observation and telemetry. Use the pinned guide for original protocol details and qualify any live operation separately.

## Qualify the exact candidate

Use a clean checkout with Python 3.11, uv 0.12.10 and the reviewed lock. Record the full commit and tree, lock and inventory digests, command lines, tools, exit codes and report hashes. Keep raw execution material in ignored `results/` and bind it in detached receipts once the candidate tree is established.

```sh
python3 scripts/release_inventory.py verify --require-lock
uv lock --check
uv sync --locked
uv run --locked python -m unittest discover -s tests -v
uv sync --locked --extra telemetry
ITM_REQUIRE_TELEMETRY=1 uv run --locked --extra telemetry python -m unittest discover -s tests -v
```

Follow the [Governance workflow](../.github/workflows/ci.yml) for Docker fixtures, signed historical replay, benchmark reproduction, and other workflow checks. Use the existing inventory walker and profile after review. Verify the exact tracked member selection and lockfile against a clean checkout. Use `seal-lock` only when adding the one missing lockfile.

## Supply-chain and disclosure checks

Follow the [Security workflow](../.github/workflows/security.yml), including `bash scripts/public_security.sh`, with its pinned tools. Retain exact Bandit and redacted Gitleaks reports, secret preflight, hashed requirements, CycloneDX SBOM and point-in-time advisory results. A changed source hash requires exact-source review even when scanner observations match. Keep historical pins and obtain separate review and authorized disposition before changing the active baseline.

The runtime SBOM covers the exported Python graph. Assess OS, image and toolchain scope separately. Before publishing, verify the [private reporting route](../SECURITY.md#private-reporting) and ensure private evidence and signing material remain under controlled custody.

## Review and distribute

Submit the commit and tree, candidate diff, historical migration, exact-source assessment and evidence identities for review. A later tree change needs impact assessment and applicable requalification. Integration and publication require separate maintainer decisions.

Follow [ADR 0007](adr/0007-release-authenticity.md) for the inventory-selected ZIP and verification against the approved Git tree and file modes. Establish the authorized annotated tag before preparing the final tagged manifest. Verify signer and tag identities, detached manifest and checksums, and exact archive correspondence. Retrieve and verify published artifacts after authorized publication. The [published RC2 runbook snapshot](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/public-release.md) retains the original RC2 and embedded 1.0.0 source-candidate procedures.
