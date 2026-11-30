# Increment 03 provenance

The Increment 03 checkpoint is one signed local commit on `hardening/rc2` whose parent is the distribution commit `b18218e5a3dea911d2f62a029b647736a82502b3`. That commit descends from frozen RC1 `3498db8c0ccb7dc5a677901de59a90c906ce1a19`. The preserved private checkpoint `4cd288af31c86b5c44134c4d4d74c70ac3b24bb5` is not in this ancestry and was left unchanged.

## Baseline relationship

The sealed distribution records under [`docs/rc2-distribution/`](../rc2-distribution/qualification.md) describe the 798-path baseline and remain unmodified. This checkpoint adds 11 tracked paths: the four-path candidate set minus the one modified file, plus eight qualification records. The root [release inventory](../../release-inventory.json) is regenerated as a new inventory identity. The baseline version, SHA-256 `866c9118ccc6392ba5c133eae8b3764b0a2d1230d554f0e5932a1e7d187b9228`, is preserved in the parent commit. The detached local commit receipt binds this commit's tree and inventory.

## Derivation

- The four candidate files were verified by full digest against the corrected candidate manifest, which was retained from the focused follow-up review.
- The ADR 0005 proposal was preserved before amendment and is retained with the pre-remediation candidate copies.
- The initial independent review is retained as a file. The focused follow-up review is not. Its disposition is in the [maintainer decision](MAINTAINER-DECISION.md).
- Source-review renewal followed the established procedure. The [amendment](applied-source-review-amendment.json) records the prior baseline identity, the two additions and the fresh scan.
- Execution records use path aliases and exclude workstation paths. The [execution index](execution-index.json) lists every command.

## Retained evidence

The evidence package `increment-03-qualification` is held in the maintainer's local private retention store as 56 files with a checksum set. It contains the initial review, the corrected candidate manifest and patch, pre-remediation copies, execution and regression logs, scan output, environment logs and the check runner. Its digests and sizes are in the [evidence index](evidence-index.json). Local readback verified every digest. The package was not uploaded. The existing off-host retention package for earlier increments is unchanged. Retrieval of Increment 03 evidence from any other location is unverified.

## Limitations

Reviewer authorship and independence are unverified. The original standalone review package and raw probes remain unavailable. Raw logs contain host-specific paths and stay out of the repository.
