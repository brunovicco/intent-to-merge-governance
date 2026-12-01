#!/usr/bin/env python3
"""Verify an explicitly designated release archive offline."""
import argparse
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import tomllib
import zipfile
import zlib

from release_inventory import EXCLUDED, INVENTORY, PROFILE as INVENTORY_PROFILE


PROFILE = "itm-release-manifest-v1"
MAX_ARCHIVE = 128 * 1024 * 1024
MAX_MEMBER = 32 * 1024 * 1024
MAX_MEMBERS = 10_000
MAX_CONTROL = 1024 * 1024
CHUNK = 1024 * 1024
AUTHORITY = {
    "integration_authorized": False,
    "publication_ready": False,
    "production_ready": False,
    "execution_authorized": False,
    "merge_authority": False,
}
FAILED_SIGNATURE = {
    "BADSIG", "ERRSIG", "NO_PUBKEY", "EXPSIG", "EXPKEYSIG", "REVKEYSIG",
    "KEYEXPIRED", "KEYREVOKED", "SIGEXPIRED", "NODATA", "FAILURE", "ERROR",
}


class Rejected(ValueError):
    """A required release verification property could not be established."""


@dataclass(frozen=True)
class Trust:
    keyring: Path
    primary_fingerprint: str


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Rejected(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def invalid_constant(value):
    raise Rejected(f"invalid JSON constant: {value}")


def parse_json(data):
    try:
        return json.loads(
            data.decode("utf-8"), object_pairs_hook=unique_object,
            parse_constant=invalid_constant,
        )
    except Rejected:
        raise
    except (ValueError, RecursionError) as exc:
        # JSON can also raise ValueError for an oversized integer literal.
        raise Rejected(f"invalid JSON: {exc}") from exc


def fields(value, *names):
    if not isinstance(value, dict) or value.keys() != set(names):
        raise Rejected(f"expected fields: {', '.join(names)}")
    return value


def identity(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/+-]{0,254}", value):
        raise Rejected("invalid identity string")


def hex_id(value, length):
    if not isinstance(value, str) or not re.fullmatch(f"[0-9a-f]{{{length}}}", value):
        raise Rejected("invalid full hexadecimal identity")


def digest_record(record, *other_fields):
    fields(record, "sha256", "bytes", *other_fields)
    hex_id(record["sha256"], 64)
    if type(record["bytes"]) is not int or record["bytes"] < 0:
        raise Rejected("invalid byte count")


def check_path(name):
    if not isinstance(name, str) or not name.isascii() or len(name) > 1024:
        raise Rejected("invalid source path")
    parts = name.split("/")
    if any(
        not part or part == "." or part.endswith((".", " "))
        or any(ord(char) < 32 or ord(char) == 127 or char in '\\:*?"<>|' for char in part)
        for part in parts
    ):
        raise Rejected(f"invalid source path: {name!r}")
    return parts


def parse_manifest(data):
    manifest = fields(
        parse_json(data), "profile", "project", "release", "version",
        "git", "inventory", "archive", "qualification",
    )
    if manifest["profile"] != PROFILE:
        raise Rejected("unsupported release manifest profile")
    for name in ("project", "release", "version"):
        identity(manifest[name])
    git = fields(manifest["git"], "object_format", "commit", "tree", "tag")
    if git["object_format"] not in ("sha1", "sha256"):
        raise Rejected("unsupported Git object format")
    length = 40 if git["object_format"] == "sha1" else 64
    hex_id(git["commit"], length)
    hex_id(git["tree"], length)
    if git["tag"] is not None:
        tag = fields(git["tag"], "name", "object", "peeled_commit")
        identity(tag["name"])
        hex_id(tag["object"], length)
        if tag["peeled_commit"] != git["commit"]:
            raise Rejected("tag target differs from source commit")
    digest_record(manifest["inventory"])
    archive = manifest["archive"]
    digest_record(archive, "filename")
    if len(check_path(archive["filename"])) != 1 or not archive["filename"].endswith(".zip"):
        raise Rejected("expected a ZIP basename")
    qualification = manifest["qualification"]
    if not isinstance(qualification, list):
        raise Rejected("invalid qualification references")
    references = set()
    for reference in qualification:
        digest_record(reference, "id")
        identity(reference["id"])
        if reference["id"] in references:
            raise Rejected("duplicate qualification reference")
        references.add(reference["id"])
    return manifest


def read_control(path):
    with path.open("rb") as stream:
        data = stream.read(MAX_CONTROL + 1)
    if not data or len(data) > MAX_CONTROL:
        raise Rejected(f"empty or oversized verification input: {path.name}")
    return data


def fingerprint(value):
    if not isinstance(value, str) or not re.fullmatch(r"(?:[0-9A-Fa-f]{40}|[0-9A-Fa-f]{64})", value):
        raise Rejected("expected full OpenPGP fingerprint")
    return value.upper()


def signature_identity(status, exit_code, expected):
    records = [line.split()[1:] for line in status.splitlines() if line.startswith("[GNUPG:] ")]
    signature_records = [
        record for record in records if record and record[0] in {"NEWSIG", "GOODSIG", "VALIDSIG"}
    ]
    if (
        exit_code != 0
        or [record[0] for record in signature_records] != ["NEWSIG", "GOODSIG", "VALIDSIG"]
        or any(record and record[0] in FAILED_SIGNATURE for record in records)
    ):
        raise Rejected("OpenPGP signature verification failed or was ambiguous")
    _, good, valid = signature_records
    signature = valid[1:]
    # VALIDSIG includes the signing fingerprint and the OpenPGP primary fingerprint.
    if len(signature) != 10 or signature[8] != "00" or signature[7] not in {"8", "9", "10"}:
        raise Rejected("expected one binary-document OpenPGP signature with a supported digest")
    signing_key = fingerprint(signature[0])
    primary = fingerprint(signature[9])
    # Correlate GOODSIG with the actual signing key. The UID carries no trust.
    long_key_id = signing_key[-16:] if len(signing_key) == 40 else signing_key[:16]
    if len(good) < 3 or good[1].upper() not in {signing_key, long_key_id}:
        raise Rejected("GOODSIG identity differs from the valid signing key")
    if primary != fingerprint(expected):
        raise Rejected("signature primary fingerprint differs from the designated signer")
    return {
        "primary_fingerprint": primary,
        "signing_fingerprint": signing_key,
        "signing_subkey": signing_key if signing_key != primary else None,
    }


def verify_signature(payload, signature, trust):
    expected = fingerprint(trust.primary_fingerprint)
    public_ring = read_control(trust.keyring)
    with tempfile.TemporaryDirectory(prefix="itm-release-gpg-") as directory:
        home = Path(directory)
        ring_path = home / "release.gpg"
        ring_path.write_bytes(public_ring)
        sig_path = home / "detached.sig"
        sig_path.write_bytes(signature)
        result = subprocess.run(
            ["gpg", "--no-options", "--homedir", directory, "--batch", "--no-tty",
             "--no-autostart", "--disable-dirmngr", "--no-auto-key-locate",
             "--no-auto-key-retrieve", "--no-auto-key-import", "--no-default-keyring",
             "--keyring", str(ring_path), "--no-auto-check-trustdb", "--trust-model",
             "always", "--status-fd", "1", "--verify", "--", str(sig_path), "-"],
            input=payload, capture_output=True, timeout=30, check=False,
        )
    return signature_identity(result.stdout.decode("ascii", errors="replace"), result.returncode, expected)


def git_read(repository, *arguments):
    env = {
        "PATH": os.defpath if "PATH" not in os.environ else os.environ["PATH"],
        "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_TERMINAL_PROMPT": "0", "GIT_NO_LAZY_FETCH": "1",
    }
    result = subprocess.run(
        ["git", "--no-replace-objects", "--no-lazy-fetch", f"--git-dir={repository}", *arguments],
        env=env, capture_output=True, timeout=30, check=False,
    )
    if result.returncode:
        raise Rejected(f"trusted Git input unavailable or inconsistent ({arguments[0]})")
    return result.stdout


def blob_id(data, object_format, kind="blob"):
    header = f"{kind} {len(data)}\0".encode("ascii")
    digest = hashlib.new(object_format, header, usedforsecurity=False)
    digest.update(data)
    return digest.hexdigest()


def verify_git(repository, binding, tag_trust):
    object_format = binding["object_format"]
    if git_read(repository, "rev-parse", "--show-object-format").strip().decode("ascii") != object_format:
        raise Rejected("Git object format mismatch")
    commit = binding["commit"]
    raw_commit = git_read(repository, "cat-file", "commit", commit)
    expected_header = f"tree {binding['tree']}\n".encode("ascii")
    if blob_id(raw_commit, object_format, "commit") != commit or not raw_commit.startswith(expected_header):
        raise Rejected("source commit/tree mismatch")
    raw_tree = git_read(repository, "cat-file", "tree", binding["tree"])
    if blob_id(raw_tree, object_format, "tree") != binding["tree"]:
        raise Rejected("declared source tree identity mismatch")
    tag_signer = None
    tag = binding["tag"]
    if tag is not None:
        git_read(repository, "check-ref-format", f"refs/tags/{tag['name']}")
        raw_tag = git_read(repository, "cat-file", "tag", tag["object"])
        header = f"object {commit}\ntype commit\ntag {tag['name']}\n".encode("ascii")
        marker = b"-----BEGIN PGP SIGNATURE-----"
        start = raw_tag.rfind(b"\n" + marker)
        if (
            blob_id(raw_tag, object_format, "tag") != tag["object"]
            or not raw_tag.startswith(header) or start < 0
            or raw_tag.count(marker) != 1
            or not raw_tag.rstrip(b"\n").endswith(b"-----END PGP SIGNATURE-----")
        ):
            raise Rejected("annotated tag identity, name, direct target or signature mismatch")
        tag_signer = verify_signature(raw_tag[:start + 1], raw_tag[start + 1:], tag_trust)

    tree = {}
    listing = git_read(repository, "ls-tree", "-r", "-z", "--full-tree", binding["tree"])
    for entry in listing.rstrip(b"\0").split(b"\0") if listing else ():
        meta, name = entry.split(b"\t", 1)
        mode, kind, oid = meta.decode("ascii").split()
        if kind != "blob" or mode not in {"100644", "100755"}:
            raise Rejected("source tree includes an unsupported Git entry")
        tree[name.decode("utf-8")] = (int(mode, 8), oid)
    return tree, tag_signer


def snapshot_archive(archive, expected, destination):
    if archive.name != expected["filename"] or not 0 < expected["bytes"] <= MAX_ARCHIVE:
        raise Rejected("archive filename or declared size mismatch")
    digest = hashlib.sha256()
    size = 0
    with archive.open("rb") as source, destination.open("xb") as snapshot:
        while block := source.read(CHUNK):
            size += len(block)
            if size > expected["bytes"]:
                raise Rejected("archive byte count mismatch")
            digest.update(block)
            snapshot.write(block)
    if size != expected["bytes"] or digest.hexdigest() != expected["sha256"]:
        raise Rejected("archive digest or byte count mismatch")


def source_members(archive):
    members = {}
    folded = set()
    total = 0
    infos = archive.infolist()
    if len(infos) > MAX_MEMBERS:
        raise Rejected("too many ZIP members")
    for info in infos:
        name = info.filename
        parts = check_path(name)
        mode = info.external_attr >> 16 if info.create_system == 3 else 0
        total += info.file_size
        if (
            info.orig_filename != name or name.casefold() in folded
            or mode not in (0, 0o100644, 0o100755) or info.external_attr & 0x10
            or info.flag_bits & 1 or info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
            or info.file_size > MAX_MEMBER or total > MAX_ARCHIVE
            or any(part in EXCLUDED or part.endswith(".egg-info") for part in parts)
            or Path(name).suffix.lower() in {".pem", ".key", ".sqlite", ".db", ".pyc", ".p12", ".pfx"}
            or parts[-1] == ".env" or parts[-1].startswith(".env.")
        ):
            raise Rejected(f"disallowed or ambiguous ZIP member: {name!r}")
        folded.add(name.casefold())
        members[name] = (info, mode)
    for name in folded:
        parents = Path(name).parents
        if any(parent.as_posix() in folded for parent in parents):
            raise Rejected("ZIP member collides with a parent path")
    return members


def check_bytes(data, record, label):
    if len(data) != record["bytes"] or hashlib.sha256(data).hexdigest() != record["sha256"]:
        raise Rejected(f"{label} digest or byte count mismatch")


def read_zip_member(archive, info):
    try:
        return archive.read(info)
    except (EOFError, zipfile.BadZipFile, zlib.error, NotImplementedError) as exc:
        raise Rejected(f"cannot read ZIP member {info.filename!r}: {exc}") from exc


def verify_archive_contents(snapshot, manifest, tree, detached_names):
    try:
        archive = zipfile.ZipFile(snapshot)
    except (EOFError, zipfile.BadZipFile, NotImplementedError) as exc:
        raise Rejected(f"cannot open ZIP archive: {exc}") from exc
    with archive:
        members = source_members(archive)
        if detached_names & members.keys():
            raise Rejected("manifest and detached signature must be outside the archive")
        if INVENTORY not in members:
            raise Rejected("release inventory is missing from the ZIP")
        inventory_bytes = read_zip_member(archive, members[INVENTORY][0])
        check_bytes(inventory_bytes, manifest["inventory"], "inventory")
        inventory = parse_json(inventory_bytes)
        if (
            not isinstance(inventory, dict) or inventory.get("profile") != INVENTORY_PROFILE
            or inventory.get("release") != manifest["version"] or not isinstance(inventory.get("files"), dict)
        ):
            raise Rejected("release inventory profile, version or file map mismatch")
        records = inventory["files"]
        if INVENTORY in records or members.keys() != records.keys() | {INVENTORY}:
            raise Rejected("archive member selection differs from the inventory")
        if not {"pyproject.toml", "uv.lock"} <= records.keys():
            raise Rejected("inventory must cover pyproject.toml and uv.lock")
        if tree is not None and members.keys() != tree.keys():
            raise Rejected("archive member selection differs from the Git tree")
        for name, (info, mode) in members.items():
            data = inventory_bytes if name == INVENTORY else read_zip_member(archive, info)
            if name != INVENTORY:
                digest_record(records[name])
                check_bytes(data, records[name], f"member {name!r}")
            if name == "pyproject.toml":
                try:
                    project = tomllib.loads(data.decode("utf-8")).get("project")
                except (UnicodeError, tomllib.TOMLDecodeError) as exc:
                    raise Rejected(f"invalid pyproject.toml: {exc}") from exc
                if not isinstance(project, dict) or project.get("version") != manifest["version"]:
                    raise Rejected("Python distribution version mismatch")
            if tree is not None and tree[name] != (mode, blob_id(data, manifest["git"]["object_format"])):
                raise Rejected(f"archive mode or Git blob mismatch for {name!r}")


def verify_release(manifest_path, signature_path, archive, expected, manifest_trust, *, repository=None, tag_trust=None):
    manifest_bytes = read_control(manifest_path)
    signer = verify_signature(manifest_bytes, read_control(signature_path), manifest_trust)
    manifest = parse_manifest(manifest_bytes)
    designation = {key: manifest[key] for key in ("project", "release", "version", "git")}
    if designation != expected:
        raise Rejected("signed release identity differs from the verifier designation")
    tagged = manifest["git"]["tag"] is not None
    if tagged and (repository is None or tag_trust is None):
        raise Rejected("tagged release requires trusted Git objects and explicit tag signer trust")
    if not tagged and tag_trust is not None:
        raise Rejected("untagged candidate cannot have tag signer trust")
    with tempfile.TemporaryDirectory(prefix="itm-release-archive-") as directory:
        snapshot = Path(directory) / "source.zip"
        snapshot_archive(archive, manifest["archive"], snapshot)
        tree, tag_signer = (None, None)
        if repository is not None:
            tree, tag_signer = verify_git(repository, manifest["git"], tag_trust)
        verify_archive_contents(snapshot, manifest, tree, {manifest_path.name, signature_path.name})
    return {
        "status": "PASS",
        "scope": "tagged_release" if tagged else "untagged_candidate",
        "identity": designation,
        "manifest_signer": signer,
        "tag_signer": tag_signer,
        "archive_authentic": True,
        "inventory_consistent": True,
        "git_identity_verified": tree is not None,
        "git_source_correspondence_verified": tree is not None,
        "tag_verified": tag_signer is not None,
        "qualification_evidence_verified": False,
        **AUTHORITY,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("manifest", "signature", "archive", "manifest-keyring"):
        parser.add_argument(f"--{option}", required=True, type=Path)
    for option in ("manifest-fingerprint", "project", "release", "version", "commit", "tree"):
        parser.add_argument(f"--{option}", required=True)
    parser.add_argument("--object-format", choices=("sha1", "sha256"), required=True)
    parser.add_argument("--git-dir", type=Path)
    parser.add_argument("--tag-name")
    parser.add_argument("--tag-object")
    parser.add_argument("--tag-keyring", type=Path)
    parser.add_argument("--tag-fingerprint")
    args = parser.parse_args()
    tag = None
    tag_trust = None
    try:
        tag_inputs = (args.tag_name, args.tag_object, args.tag_keyring, args.tag_fingerprint)
        if any(value is not None for value in tag_inputs):
            if not all(tag_inputs):
                raise Rejected("supply the tag name, object, public keyring and fingerprint together")
            tag = {"name": args.tag_name, "object": args.tag_object, "peeled_commit": args.commit}
            tag_trust = Trust(args.tag_keyring, args.tag_fingerprint)
        expected = {
            "project": args.project, "release": args.release, "version": args.version,
            "git": {"object_format": args.object_format, "commit": args.commit, "tree": args.tree, "tag": tag},
        }
        report = verify_release(
            args.manifest, args.signature, args.archive, expected,
            Trust(args.manifest_keyring, args.manifest_fingerprint),
            repository=args.git_dir, tag_trust=tag_trust,
        )
    except (Rejected, OSError, UnicodeError, subprocess.SubprocessError) as exc:
        report = {"status": "FAIL", "error": str(exc), **AUTHORITY}
    print(json.dumps(report, indent=2))
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
