# Release and qualification runbook

## Release designations

The current experimental candidate targets `v2.0.0-rc.3` and Python distribution version `2.0.0rc3`. The most recent published experimental prerelease is RC2. The stable research release is v1.0.0. The [evidence custody index](../evidence/README.md) links to published artifacts and historical checkpoints.

## Qualify the exact candidate

Use a clean checkout with Python 3.11, uv 0.12.10 and the reviewed lock. Record the full commit and tree, lock and inventory digests, commands, tool versions, exit codes and report hashes. Keep raw execution material in ignored `results/` and bind it in detached receipts after establishing the candidate tree.

```sh
python3 scripts/release_inventory.py verify --require-lock
uv lock --check
uv sync --locked
uv run --locked python -m unittest discover -s tests -v
uv sync --locked --extra telemetry
ITM_REQUIRE_TELEMETRY=1 uv run --locked --extra telemetry python -m unittest discover -s tests -v
```

Follow the [Governance workflow](../.github/workflows/ci.yml) for Docker fixtures, historical replay, signature checks and benchmark reproduction. Use the [Compose lab procedure](rc4-runbook.md#compose-reproduction-not-validated-in-authoring-environment) with fresh lab keys and outputs. Record Compose configuration validation separately from a successful image build and runtime exercise.

After reviewing the intended changes, regenerate a candidate inventory with the existing file walker and profile. Compare the selection against the exact tracked tree, including the lockfile, and check the inventory again in a clean checkout. The `seal-lock` command applies only when adding the one missing lockfile.

## Supply-chain and disclosure checks

Run the [Security workflow](../.github/workflows/security.yml), including `bash scripts/public_security.sh`, with its pinned tool versions. Retain the raw Bandit and redacted Gitleaks observations, secret preflight, hashed runtime requirements, CycloneDX SBOM and point-in-time dependency audit. Run the separate redacted history scan when assessing history exposure. Reconcile every observation against its exact disposition. A changed source hash requires review even when the scanner output is unchanged. Preserve prior review pins and obtain independent review of the actual changed inputs before applying any authorized amendment.

The runtime SBOM covers the exported Python graph. Image, operating-system and build-tool dependencies require separate review. Check the reporting route in the [security policy](../SECURITY.md), review [remaining limitations](production-limitations.md), and keep private evidence and signing material in controlled custody.

## Review and distribute

Submit the exact tree and candidate diff, migration and source-review assessments, raw-evidence identities, and remaining limitations for independent review. Requalify after changes where required. A successful automated check covers its test scope. Integration and publication require separate maintainer decisions.

Use [ADR 0007](adr/0007-release-authenticity.md) to produce and verify the inventory-selected ZIP against the approved Git tree and file modes. For a tagged release, establish the authorized annotated tag object before preparing the final detached manifest. Verify the designated signer, manifest signature, signed checksums and Git correspondence. Retrieve and verify the actual release assets after authorized publication.

The original [RC2 runbook snapshot](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/public-release.md) preserves its prepublication language and the embedded 1.0.0 source-candidate procedures. The [published RC2 release](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.2) records the later publication decision.

## 1. Verify the exact package before installing anything

This heading preserves the reference from the Increment 01 inventory record. The original procedure and its 1.0.0 source-candidate scope are available at the [historical section](https://github.com/brunovicco/intent-to-merge-governance/blob/15846b7b89ae6c072dc235d9e4a09e0c60a66154/docs/public-release.md#1-verify-the-exact-package-before-installing-anything). Current candidate checks are in [Qualify the exact candidate](#qualify-the-exact-candidate).
