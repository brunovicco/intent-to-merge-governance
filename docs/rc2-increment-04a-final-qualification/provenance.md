# Increment 04A provenance

The Increment 04A checkpoint is one signed local commit on `hardening/rc2` whose parent is the Increment 03 commit `d3cd2fab00fcc8df9b89cf7638c67904d9514065`. That commit descends from the distribution commit and frozen RC1 `3498db8c0ccb7dc5a677901de59a90c906ce1a19`. The preserved private checkpoint `4cd288af31c86b5c44134c4d4d74c70ac3b24bb5` is not in this ancestry and was left unchanged.

## Baseline relationship

The sealed distribution records under [`docs/rc2-distribution/`](../rc2-distribution/qualification.md) and the Increment 03 records remain unmodified. This checkpoint adds 12 tracked paths: the four-path candidate set and eight qualification records. It modifies two tracked files, the source-review baseline (two pins and a renewal pointer) and the root [release inventory](../../release-inventory.json), which is regenerated as a new identity. The Increment 03 inventory, SHA-256 `2fa7e7d04019d4c36d947b1e476f6b81d47f8d354b695a06383c108dce6e7056`, is preserved in the parent commit. The detached local commit receipt binds this commit's tree and inventory.

## Derivation

- The four candidate files were verified by full digest against the corrected candidate manifest from the focused follow-up review.
- The candidate report was amended only to replace absolute local paths with portable references. The reviewed original, the exact delta and both digests are retained.
- The initial independent review (SHA-256 `e9527f006dd7748c49e849a111b80a613ff00b6c94e4ac1b84f3c48be53cba9e`) and the focused follow-up review (SHA-256 `0dc213d95e5407a69404ae8a54a344b6c1b9b4bc56ecf2e78d1e07a0a15d93b8`) are retained as files, together with the pre-remediation bytes and original failure receipts. Their dispositions are in the [maintainer decision](MAINTAINER-DECISION.md).
- Source-review renewal followed the established procedure. The [amendment](applied-source-review-amendment.json) records the prior baseline identity, the two additions and the fresh scan.
- Execution records use path aliases and exclude workstation paths. The [execution index](execution-index.json) lists every command.

## Retained evidence

The evidence package `increment-04a-registry-continuity` is held in the maintainer's local private retention store. It extends the original package without altering its earlier manifests. Its digests and sizes are in the [evidence index](evidence-index.json). Local readback verified every digest. The package was not uploaded, and retrieval from any other location is unverified. The signed-checkpoint verification receipt is detached from the repository and held in the same package.

## Limitations

Reviewer authorship and independence are unverified. Raw logs contain host-specific paths and stay out of the repository.
