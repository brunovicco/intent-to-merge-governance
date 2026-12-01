# ADR 0007 — Release authenticity

## Status and date

Accepted with required conditions C01–C10 on 2026-11-30. Increment 05 authorizes a bounded offline reference and synthetic functional validation. F-07 stays `OPEN`.

## Context

Existing Git commit and annotated tag signatures bind Git objects. The release inventory checks file consistency within its scope. The historical release guidance calls for authenticating the manifest against an independently trusted fingerprint before relying on its checksums. RC2 lacks a single recipient contract for establishing which exact archive an approved candidate designates.

The [Increment 02 assessment](../rc2-increment-02-authority-boundary.md#original-findings-and-applicability) groups F-07–F-09 and R7–R9 and records that release identity, provenance and artifact verification require a separate release decision. It suggests an F-07/R7 pairing. The precise pairing and original wording are unconfirmed. The standalone review and raw probes remain unavailable. Original probe reproduction remains `NOT_RUN`.

The original proposal is the exact UTF-8 text of the architecture-phase response. Its retained filename is `adr-0007-original-proposal.md`, its byte count is 9323, and its SHA-256 is `49c11687ee4f7221343e8e27ec44f8672fcdbed19f19746af88783822a0ac424`.

## Decision

A detached, versioned JSON manifest binds the expected release designation, exact archive bytes, release inventory and Git identity. Verify its original bytes with a detached OpenPGP binary-document signature. Use the verifier's explicitly supplied public keyring and full primary fingerprint. A separate explicit policy covers the annotated tag signer when applicable. Keep both the manifest and detached signature outside the archive.

| Requirement | Required conditions | Acceptance test |
| --- | --- | --- |
| 05-1 | C01 versioned manifest, C02 signature over the exact manifest bytes, C08 strict parsing | T1 valid input, serialization changes, malformed and ambiguous fields, unsupported profiles |
| 05-2 | C03 expected release or candidate identity, C04 designated full primary fingerprint and public trust | T2 identity substitutions, missing trust, wrong signer, signing subkey and invalid signature status |
| 05-3 | C05 exact archive-byte verification before content processing, C08 fail closed | T3 archive and inventory digests and sizes, safe selected members, rejection before ZIP parsing |
| 05-4 | C06 separate authenticity and Git correspondence, C07 explicit tag mode, C08 missing or inconsistent Git input | T4 candidate without Git and candidate with Git, annotated tag signature and direct commit target, wrong tree, source selection or tag policy |
| 05-5 | C09 preserve historical release and evidence contracts | T5 existing inventory, PAY and integrated replay, six historical report bytes |
| 05-6 | C10 no publication, production, execution or merge authority | T6 clean recipient CLI invocation, output properties and unavailable tooling |

### Input and output contract

Use UTF-8 JSON with exact object fields, unique keys and one document. Key order and whitespace are accepted as received and covered by the signature. The top-level fields are `profile` (exactly `itm-release-manifest-v1`), `project`, `release`, `version`, `git`, `inventory`, `archive` and `qualification`. The three identity strings are explicit and compared verbatim. Identifiers use an ASCII letter or digit followed by up to 254 ASCII letters, digits or characters from `._/+-`. `git` has `object_format` (`sha1` or `sha256`), `commit`, `tree` and `tag`. Git IDs are lowercase full hexadecimal IDs. A candidate explicitly uses `tag: null`. A tagged release supplies `tag` with `name`, `object` and `peeled_commit`. The expected object ID designates the tag independently of mutable local refs. This profile requires an annotated OpenPGP tag pointing directly to the declared commit.

`inventory` has `sha256` and `bytes`. `archive` also has `filename`, a single portable ZIP filename. `qualification` is a list of unique `id` values paired with `sha256` and `bytes` for any applicable evidence references. An empty list explicitly records no references. Digests are lowercase SHA-256 hexadecimal and sizes are JSON nonnegative integers. Qualification references are authenticated manifest assertions. Evidence bytes and underlying conclusions require a separate review.

The recipient supplies the expected identity externally using CLI options for project, release designation, distribution version, Git object format, commit and tree. A tagged release additionally requires an expected tag name and object ID, an explicit trusted local Git object store, and separately designated tag trust. For an untagged candidate without the Git store, Git identities are signed assertions matched to the supplied values. With the store, the verifier checks the commit/tree relationship and archive correspondence. The Git store is a trusted, self-contained local input and must contain all required objects.

The archive is a root-relative ZIP of regular source files listed in the central directory and selected by the existing inventory, plus `release-inventory.json` itself. Use Unix regular file modes 100644 and 100755, or omit the Unix mode for archive-only verification. Git correspondence requires exact Git mode. Explicit directories, symlinks, encrypted entries, traversal paths, detached input filenames at the archive root, ambiguous or duplicate names, extra or missing files and inventory-excluded paths are rejected. Use stored or deflated members. No content is extracted or executed. After verification of the manifest and explicit designation, the verifier hashes a private archive snapshot and checks filename, size and SHA-256 before opening its contents. It then checks the inventory bytes, version, member set and bytes. When given trusted Git objects, it also compares the complete regular-file selection, blob identities and modes against the declared tree. This version caps archive bytes and expanded bytes at 128 MiB each, individual members at 32 MiB, and members at 10,000.

The producer is responsible for supplying this inventory-selected ZIP and the matching detached manifest and signature. Package the files at the ZIP root-relative paths recorded in the inventory, with no enclosing directory. For Git correspondence, preserve the modes from the designated tree. Other packaging procedures can select different files or encode different ZIP metadata. Ordinary `git archive --format=zip` output can include explicit directory entries and omit the required Unix modes, and is outside this supported profile. This increment defines the recipient contract. A reference producer is deferred.

Successful JSON output identifies the manifest signer, including the actual signing key and designated primary fingerprint, and separately reports archive authenticity, inventory consistency, Git verification, Git source correspondence and tag verification. In this profile `git_identity_verified` and `git_source_correspondence_verified` are equal. A successful result sets both only after checking the trusted local commit and tree and matching the archive selection, blobs and modes. They describe one combined Git check. Git and tag properties outside the requested scope report false. Expected verification failures return exit 2 and structured JSON with `status: FAIL`, an error and the false authority flags. Every result carries false publication, production, execution, integration and merge authority flags.

### Offline recipient procedure

1. Obtain a trusted copy of `scripts/verify_release.py` and its sibling `release_inventory.py`. Use Python 3.11 or later and GnuPG. For Git correspondence, use a local Git version that supports `--no-lazy-fetch` and an explicitly trusted local Git directory.
2. Obtain the conforming inventory-selected ZIP, the exact detached manifest and its signature from the producer. Separately designate the expected project, release, distribution version, Git object format, commit, tree and the release signer's full primary fingerprint. Supply a binary public keyring for that signer. A trusted key holder can export public key material as a binary keyring using `gpg --export`. The fingerprint and expected release inputs come from independently authenticated policy, which remains pending for public recipients.
3. Verify an untagged candidate as follows. The variables below represent the recipient's explicit inputs.

   ```sh
   python3 /trusted/scripts/verify_release.py \
     --manifest release.json --signature release.json.sig --archive source.zip \
     --manifest-keyring release-public.gpg --manifest-fingerprint "$MANIFEST_PRIMARY" \
     --project "$PROJECT" --release "$RELEASE" --version "$DIST_VERSION" \
     --object-format "$OBJECT_FORMAT" --commit "$EXPECTED_COMMIT" --tree "$EXPECTED_TREE"
   ```

4. For Git correspondence, add `--git-dir "$TRUSTED_GIT_DIR"`. For a tagged release also supply `--tag-name "$EXPECTED_TAG"`, `--tag-object "$EXPECTED_TAG_OBJECT"`, `--tag-keyring "$TAG_PUBLIC_RING"` and `--tag-fingerprint "$TAG_PRIMARY"`. Check the exit status and every verification property required for the requested scope.

## Alternatives considered

Tag-only verification covers source identity in Git. The existing inventory also checks named file bytes. The detached manifest adds the required signature binding over the exact ZIP, inventory and selected Git identifiers. Hosted transparency and independently operated signing infrastructure are deferred.

## Security and privacy impact

Use `gpg` with a private empty home, a copy of the explicitly designated binary public keyring and network key discovery disabled. Require a SHA-256, SHA-384 or SHA-512 signature digest. Require process success and one machine-readable `NEWSIG` context containing exactly one `GOODSIG` followed by exactly one `VALIDSIG`. A negative signature disposition, missing required record or conflicting signer record rejects verification. `GOODSIG` must identify the same signing key as `VALIDSIG` by its long key ID or full signing fingerprint. The `GOODSIG` user ID is informational. The authoritative comparison uses the full primary fingerprint in `VALIDSIG` against the separately designated full fingerprint. Require binary-document signature class `00`. A signing subkey is accepted only when `VALIDSIG` associates it with the designated primary. Controlled status fixtures exercise these rules. The genuine OpenPGP status sequence and key association remain pending integration validation. Tag and manifest roles have their own required input. A public key that accompanies the artifact may be a distribution copy. It becomes usable only after the verifier designates its full primary fingerprint through independently authenticated trust. The verifier has no key-discovery or publication operation.

## Operational impact

The maintainer is the prospective release-key owner. The proposed distribution is a downloadable public key and an independently authenticated full-fingerprint record. The authoritative locator and independent channel remain pending approval. The maintainer would register new fingerprints through that channel before rotation, retain historical keys with their release designations and communicate revocations through the same approved channel. Offline verification only sees the key material supplied and cannot establish current revocation, independently authenticated ownership, trusted signing time, or production custody. Accepted signatures identify the key that authenticated the bytes under the supplied policy. Historical release and evidence formats retain their own readers.

## Follow-up

Implement and test this contract locally, then submit the exact candidate for focused independent review. Actual release signing, key publication, independently operated signing infrastructure and public fingerprint authentication require separate decisions. Increment 04B, registry v2 approval integration and ledger checkpoint projection remain deferred.
