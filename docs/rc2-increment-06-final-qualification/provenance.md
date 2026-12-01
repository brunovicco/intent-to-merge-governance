# Increment 06 provenance

The Increment 06 checkpoint is one signed local commit on `hardening/rc2-maintenance` whose parent is the qualified distribution-line checkpoint `c9e6dac11cb224f10b8865cdbbc7c8e3ff5a63f4`. That commit descends from frozen RC1 `3498db8c0ccb7dc5a677901de59a90c906ce1a19`. The preserved private checkpoint `4cd288af31c86b5c44134c4d4d74c70ac3b24bb5` is not in this ancestry and was left unchanged. The Increment 05 candidate files were not read into or committed on this branch.

## Baseline relationship

The sealed distribution records, the Increment 03 and 04A records and their inventories remain unmodified. This checkpoint modifies six reviewed files, the source-review baseline (five pins and a renewal pointer) and the root [release inventory](../../release-inventory.json), which is regenerated as a new identity. It adds the eight records in this directory. The prior inventory remains in its signed parent commit. The detached local commit receipt binds this commit's tree and inventory.

## Derivation

- The six candidate files were verified by full digest against the candidate manifest and the independent review before and after qualification.
- The independent review (`review.md`, 23368 bytes) and its package manifest and checksum set are retained as files. Their digests are in the [amendment](applied-source-review-amendment.json). Reviewer identity and independence are unverified.
- Source-review renewal followed the established procedure used by earlier increments. The amendment records the prior baseline identity, the five exact renewals and the fresh scan.
- The inventory was regenerated with the repository's own file walker after all records were present. The same procedure reproduces the previous committed inventory byte for byte when applied to the previous checkpoint.
- Execution records use path aliases and exclude workstation paths. The [execution index](execution-index.json) lists every command, including the first driver attempt that stopped before any test ran.

## Retained evidence

The package `increment-06-qualification` is held in the maintainer's local private retention store. It labels each record as original, regenerated or derived. Its digests and sizes are in the [evidence index](evidence-index.json). Local readback verified every digest. The package was not uploaded and retrieval from any other location is unverified. The signature verification receipt is detached from the repository and held in the same package.

## Limitations

Raw logs contain host-specific paths and stay out of the repository.
