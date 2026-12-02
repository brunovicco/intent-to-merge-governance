import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
import warnings
import zipfile
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    import verify_release as release
finally:
    sys.path.pop(0)


PRIMARY = "A" * 40
SUBKEY = "B" * 40
TAG_PRIMARY = "C" * 40
REJECTED = "D" * 40
SIGNATURE = b"synthetic detached signature input"
TAG_SIGNATURE = b"-----BEGIN PGP SIGNATURE-----\nfixture\n-----END PGP SIGNATURE-----\n"
SCRIPT = Path(release.__file__).resolve()


def status(primary=PRIMARY, signing_key=SUBKEY, signature_class="00", digest="8", *, good_id=None):
    if good_id is None:
        good_id = signing_key[-16:] if len(signing_key) == 40 else signing_key[:16]
    return (
        "[GNUPG:] NEWSIG\n"
        f"[GNUPG:] GOODSIG {good_id} Fixture %25 User\n"
        f"[GNUPG:] VALIDSIG {signing_key} 2026-11-30 1796000000 0 4 0 1 {digest} {signature_class} {primary}\n"
    )


def record(data):
    return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


class ReleaseVerificationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.manifest_path = self.root / "release.json"
        self.signature_path = self.root / "release.sig"
        self.signature_path.write_bytes(SIGNATURE)
        self.keyring = self.root / "release.gpg"
        self.keyring.write_bytes(b"synthetic keyring input")
        tag_keyring = self.root / "tag.gpg"
        tag_keyring.write_bytes(b"synthetic tag keyring input")
        self.tag_trust = release.Trust(tag_keyring, TAG_PRIMARY)
        self.trust = release.Trust(self.keyring, PRIMARY)
        self.archive = self.root / "fixture.zip"
        self.repository = self.root / "trust.git"
        self.files = {
            "pyproject.toml": b'[project]\nversion = "2.0.0rc1"\n',
            "uv.lock": b"version = 1\n",
            "src/sample.py": b"pass\n",
        }
        self.inventory = {
            "profile": release.INVENTORY_PROFILE,
            "release": "2.0.0rc1",
            "files": {name: record(data) for name, data in self.files.items()},
        }
        self.designation = {
            "project": "example/fixture",
            "release": "candidate-05",
            "version": "2.0.0rc1",
            "git": {"object_format": "sha1", "commit": "1" * 40, "tree": "2" * 40, "tag": None},
        }
        self.write_archive()
        self.write_manifest()

    def write_archive(self, extra=(), mode=0o100644, *, compression=zipfile.ZIP_STORED, system=3):
        members = self.files | {release.INVENTORY: json.dumps(self.inventory).encode()}
        with zipfile.ZipFile(self.archive, "w") as archive:
            for name, data in [*members.items(), *extra]:
                info = zipfile.ZipInfo(name)
                info.create_system = system
                info.external_attr = mode << 16
                info.compress_type = compression
                archive.writestr(info, data)
        return members

    def write_manifest(self, **changes):
        manifest = {
            "profile": release.PROFILE, **self.designation,
            "inventory": record(json.dumps(self.inventory).encode()),
            "archive": record(self.archive.read_bytes()) | {"filename": self.archive.name},
            "qualification": [{"id": "synthetic/receipt", **record(b"fixture evidence")}],
        } | changes
        self.manifest_bytes = json.dumps(manifest, indent=2).encode()
        self.manifest_path.write_bytes(self.manifest_bytes)

    def verify(self, *, expected=None, repository=None, tag_trust=None, mock=True):
        def gpg_receipt(payload, signature, trust):
            self.assertIn(signature, (SIGNATURE, TAG_SIGNATURE))
            primary = PRIMARY if signature == SIGNATURE else TAG_PRIMARY
            return release.signature_identity(status(primary), 0, trust.primary_fingerprint)

        signing = patch.object(release, "verify_signature", side_effect=gpg_receipt)
        with signing if mock else contextlib.nullcontext():
            return release.verify_release(
                self.manifest_path, self.signature_path, self.archive,
                self.designation if expected is None else expected,
                self.trust, repository=repository, tag_trust=tag_trust,
            )

    def git(self, *arguments, data=None):
        return subprocess.run(
            ["git", f"--git-dir={self.repository}", *arguments],
            input=data, capture_output=True, check=True,
        ).stdout.strip().decode("ascii")

    def write_git_objects(self, object_format="sha1"):
        subprocess.run(["git", "init", "--bare", f"--object-format={object_format}", str(self.repository)],
                       capture_output=True, check=True)
        files = self.write_archive()
        listing = []
        for name, data in files.items():
            blob = self.git("hash-object", "-w", "--stdin", data=data)
            listing.append(f"100644 blob {blob}\t{name}\n")
        root_entries = [entry for entry in listing if "\tsrc/" not in entry]
        subtree_entries = [entry.replace("\tsrc/", "\t") for entry in listing if "\tsrc/" in entry]
        subtree = self.git("mktree", data="".join(subtree_entries).encode())
        root_entries.append(f"040000 tree {subtree}\tsrc\n")
        tree = self.git("mktree", data="".join(root_entries).encode())
        raw_commit = (
            f"tree {tree}\nauthor Fixture <fixture@example.invalid> 1796000000 +0000\n"
            "committer Fixture <fixture@example.invalid> 1796000000 +0000\n\nSynthetic fixture\n"
        ).encode()
        commit = self.git("hash-object", "-w", "-t", "commit", "--stdin", data=raw_commit)
        self.designation["git"].update(object_format=object_format, tree=tree, commit=commit)
        self.write_manifest()

    def annotate(self, *, actual_name="v-fixture", actual_target=None, signed=True):
        commit = self.designation["git"]["commit"]
        target = actual_target or commit
        body = (
            f"object {target}\ntype commit\ntag {actual_name}\n"
            "tagger Fixture <fixture@example.invalid> 1796000000 +0000\n\nSynthetic tag object\n"
        ).encode()
        oid = self.git("hash-object", "-w", "-t", "tag", "--stdin",
                       data=body + (TAG_SIGNATURE if signed else b""))
        self.designation["git"]["tag"] = {"name": "v-fixture", "object": oid, "peeled_commit": commit}
        self.write_manifest()
        return body

    def test_t1_original_manifest_bytes_reach_gpg(self):
        original = self.manifest_bytes

        def gpg(command, **kwargs):
            home = Path(command[command.index("--homedir") + 1])
            keyring = home / "release.gpg"
            signature = home / "detached.sig"
            self.assertEqual(command, [
                "gpg", "--no-options", "--homedir", str(home), "--batch", "--no-tty",
                "--no-autostart", "--disable-dirmngr", "--no-auto-key-locate",
                "--no-auto-key-retrieve", "--no-auto-key-import", "--no-default-keyring",
                "--keyring", str(keyring), "--no-auto-check-trustdb", "--trust-model",
                "always", "--status-fd", "1", "--verify", "--", str(signature), "-",
            ])
            self.assertEqual(kwargs, {"input": original, "capture_output": True, "timeout": 30, "check": False})
            self.assertNotEqual(home, Path(os.environ["GNUPGHOME"]))
            self.assertEqual(set(home.iterdir()), {keyring, signature})
            self.assertEqual(keyring.read_bytes(), self.keyring.read_bytes())
            self.assertEqual(signature.read_bytes(), SIGNATURE)
            return subprocess.CompletedProcess(command, 0, stdout=status().encode())

        with (
            patch.dict(os.environ, {"GNUPGHOME": str(self.root / "unused-gnupg")}),
            patch.object(release.subprocess, "run", side_effect=gpg),
        ):
            self.assertTrue(self.verify(mock=False)["archive_authentic"])
        self.manifest_path.write_bytes(original + b"\n")
        with patch.object(release.subprocess, "run", return_value=subprocess.CompletedProcess(
            [], 1, stdout=b"[GNUPG:] NEWSIG\n[GNUPG:] BADSIG fixture\n",
        )) as process:
            with self.assertRaises(release.Rejected):
                self.verify(mock=False)
            self.assertEqual(process.call_args.kwargs["input"], original + b"\n")

    def test_t1_strict_manifest(self):
        original = self.manifest_bytes
        manifest = json.loads(original)
        inventory = manifest["inventory"]
        archive = manifest["archive"]
        git = manifest["git"]
        qualification = manifest["qualification"]
        cases = (
            (original.replace(b'"profile":', b'"profile": null, "profile":', 1), "duplicate JSON key"),
            (json.dumps(manifest | {"unexpected": 1}).encode(), "expected fields: profile"),
            (json.dumps({key: value for key, value in manifest.items() if key != "qualification"}).encode(),
             "expected fields: profile"),
            (json.dumps(manifest | {"profile": "unknown"}).encode(), "unsupported release manifest profile"),
            (json.dumps(manifest | {"project": " invalid"}).encode(), "invalid identity string"),
            (json.dumps(manifest | {"git": git | {"tag": False}}).encode(), "expected fields: name"),
            (json.dumps(manifest | {"git": git | {"object_format": "unknown"}}).encode(), "unsupported Git"),
            (json.dumps(manifest | {"git": git | {"commit": "a" * 39}}).encode(), "full hexadecimal"),
            (json.dumps(manifest | {"git": git | {"tag": {
                "name": "v-fixture", "object": "a" * 40, "peeled_commit": "b" * 40,
            }}}).encode(), "tag target differs"),
            (original + b"{}", "Extra data"),
            (b"\xef\xbb\xbf" + original, "UTF-8 BOM"),
            (json.dumps(manifest | {"inventory": inventory | {"bytes": float("nan")}}).encode(),
             "invalid JSON constant"),
            (json.dumps(manifest | {"inventory": inventory | {"bytes": True}}).encode(), "invalid byte count"),
            (json.dumps(manifest | {"inventory": inventory | {"bytes": -1}}).encode(), "invalid byte count"),
            (json.dumps(manifest | {"inventory": inventory | {"sha256": "A" * 64}}).encode(), "full hexadecimal"),
            (json.dumps(manifest | {"archive": archive | {"filename": "fixture.tar"}}).encode(), "ZIP basename"),
            (json.dumps(manifest | {"archive": archive | {"filename": "dir/fixture.zip"}}).encode(), "ZIP basename"),
            (json.dumps(manifest | {"qualification": {}}).encode(), "invalid qualification references"),
            (json.dumps(manifest | {"qualification": qualification * 2}).encode(), "duplicate qualification reference"),
        )
        for data, error in cases:
            with self.subTest(error=error), self.assertRaisesRegex(release.Rejected, error):
                self.manifest_path.write_bytes(data)
                self.verify()

    def test_t2_primary_and_subkey(self):
        self.assertEqual(self.verify()["manifest_signer"], {
            "primary_fingerprint": PRIMARY, "signing_fingerprint": SUBKEY, "signing_subkey": SUBKEY,
        })
        direct = release.signature_identity(status(PRIMARY, PRIMARY), 0, PRIMARY.lower())
        self.assertIsNone(direct["signing_subkey"])
        for expected in (SUBKEY, REJECTED, PRIMARY[-16:]):
            with self.subTest(expected=expected), self.assertRaises(release.Rejected):
                release.signature_identity(status(), 0, expected)

    def test_t2_required_signature_statuses(self):
        records = status().splitlines(keepends=True)
        for index, missing in enumerate(records):
            for replacements in ([], [missing, missing]):
                receipt = "".join(records[:index] + replacements + records[index + 1:])
                with self.subTest(receipt=receipt), self.assertRaisesRegex(release.Rejected, "ambiguous"):
                    release.signature_identity(receipt, 0, PRIMARY)
        for receipt, code in (
            (status(), 1), (status() * 2, 0), ("gpg: Good signature\n", 0),
            ("".join([records[0], records[2], records[1]]), 0),
        ):
            with self.subTest(receipt=receipt, code=code), self.assertRaisesRegex(release.Rejected, "ambiguous"):
                release.signature_identity(receipt, code, PRIMARY)
        for keyword in release.FAILED_SIGNATURE:
            with self.subTest(keyword=keyword), self.assertRaisesRegex(release.Rejected, "ambiguous"):
                release.signature_identity(status() + f"[GNUPG:] {keyword} fixture\n", 0, PRIMARY)

    def test_t2_digest_and_binary_class(self):
        for digest in ("8", "9", "10"):
            with self.subTest(digest=digest):
                self.assertEqual(release.signature_identity(status(digest=digest), 0, PRIMARY)["signing_subkey"], SUBKEY)
        for receipt in (
            status(signature_class="01"), status(digest="2"),
            status().replace(f" {PRIMARY}\n", "\n"),
        ):
            with self.subTest(receipt=receipt), self.assertRaisesRegex(release.Rejected, "binary-document"):
                release.signature_identity(receipt, 0, PRIMARY)

    def test_t2_goodsig_correlates_with_signing_key(self):
        wide_subkey = "B" * 16 + "D" * 48
        for signing_key, good_id in ((SUBKEY, SUBKEY.lower()), (wide_subkey, "B" * 16), (wide_subkey, wide_subkey)):
            with self.subTest(signing_key=signing_key, good_id=good_id):
                receipt = status(signing_key=signing_key, good_id=good_id)
                self.assertEqual(release.signature_identity(receipt, 0, PRIMARY)["signing_subkey"], signing_key)
        for signing_key, good_id in (
            (SUBKEY, PRIMARY), (SUBKEY, PRIMARY[-16:]), (SUBKEY, SUBKEY[-8:]),
            (SUBKEY, ""), (wide_subkey, wide_subkey[-16:]),
        ):
            with self.subTest(signing_key=signing_key, good_id=good_id):
                with self.assertRaisesRegex(release.Rejected, "GOODSIG identity"):
                    release.signature_identity(status(signing_key=signing_key, good_id=good_id), 0, PRIMARY)
        incomplete = status().replace(" Fixture %25 User", "")
        with self.assertRaisesRegex(release.Rejected, "GOODSIG identity"):
            release.signature_identity(incomplete, 0, PRIMARY)

    def test_t2_expected_identity_substitution(self):
        for key in ("project", "release", "version"):
            with self.subTest(key=key), self.assertRaisesRegex(release.Rejected, "verifier designation"):
                self.verify(expected=self.designation | {key: "other"})
        self.trust = release.Trust(self.keyring, REJECTED)
        with self.assertRaisesRegex(release.Rejected, "designated signer"):
            self.verify()

    def test_t3_archive_must_match_before_zip_is_opened(self):
        original = self.archive.read_bytes()
        self.archive.write_bytes(b"?" + original[1:])
        with patch.object(release.zipfile, "ZipFile") as unzip:
            with self.assertRaisesRegex(release.Rejected, "archive digest"):
                self.verify()
            unzip.assert_not_called()
        self.archive.write_bytes(original + b"x")
        with self.assertRaisesRegex(release.Rejected, "archive byte count"):
            self.verify()

    def test_t3_resource_limits(self):
        with (
            patch.object(release, "MAX_ARCHIVE", self.archive.stat().st_size - 1),
            patch.object(release.zipfile, "ZipFile") as unzip,
        ):
            with self.assertRaisesRegex(release.Rejected, "declared size"):
                self.verify()
            unzip.assert_not_called()

        self.files["src/sample.py"] = b"x" * 4096
        self.inventory["files"]["src/sample.py"] = record(self.files["src/sample.py"])
        self.write_archive(compression=zipfile.ZIP_DEFLATED)
        self.write_manifest()
        with patch.object(release, "MAX_ARCHIVE", len(self.files["src/sample.py"])):
            with self.assertRaisesRegex(release.Rejected, r"disallowed .*src/sample\.py"):
                self.verify()
        with patch.object(release, "MAX_MEMBER", len(self.files["src/sample.py"]) - 1):
            with self.assertRaisesRegex(release.Rejected, r"disallowed .*src/sample\.py"):
                self.verify()
        with patch.object(release, "MAX_MEMBERS", len(self.files)):
            with self.assertRaisesRegex(release.Rejected, "too many ZIP members"):
                self.verify()
        self.assertTrue(self.verify()["inventory_consistent"])

    def test_t3_zip_member_types_and_modes(self):
        for member_type in ("symlink", "directory", "encrypted", "bzip2"):
            info = zipfile.ZipInfo("entry")
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            if member_type == "symlink":
                info.external_attr = 0o120777 << 16
            elif member_type == "directory":
                info.external_attr |= 0x10
            elif member_type == "encrypted":
                info.flag_bits = 1
            else:
                info.compress_type = zipfile.ZIP_BZIP2
            fixture = Mock()
            fixture.infolist.return_value = [info]
            with self.subTest(member_type=member_type), self.assertRaisesRegex(release.Rejected, "disallowed"):
                release.source_members(fixture)

        self.write_git_objects()
        self.write_archive(system=0)
        self.write_manifest()
        self.assertTrue(self.verify()["inventory_consistent"])
        with self.assertRaisesRegex(release.Rejected, "archive mode or Git blob"):
            self.verify(repository=self.repository)

    def test_t3_inventory_and_member_binding(self):
        self.write_manifest(inventory=record(b"other inventory"))
        with self.assertRaisesRegex(release.Rejected, "inventory digest"):
            self.verify()
        self.files["src/sample.py"] = b"content changed\n"
        self.write_archive()
        self.write_manifest()
        with self.assertRaisesRegex(release.Rejected, "member .* digest"):
            self.verify()

    def test_t3_unsafe_or_unselected_zip_members(self):
        for name in ("../escape", "uv.lock", "UV.LOCK", "results/file", "extra.txt", "src", self.manifest_path.name, self.signature_path.name):
            with self.subTest(name=name), warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                self.write_archive(extra=[(name, b"fixture")])
                self.write_manifest()
                with self.assertRaises(release.Rejected):
                    self.verify()

    def test_t4_untagged_archive_scope(self):
        report = self.verify()
        self.assertEqual(report["scope"], "untagged_candidate")
        self.assertTrue(report["archive_authentic"])
        self.assertTrue(report["inventory_consistent"])
        for key in ("git_identity_verified", "git_source_correspondence_verified", "tag_verified",
                    "qualification_evidence_verified", *release.AUTHORITY):
            self.assertFalse(report[key], key)
        with self.assertRaisesRegex(release.Rejected, "untagged candidate"):
            self.verify(tag_trust=self.tag_trust)

    def test_t4_candidate_with_git_and_wrong_tree(self):
        self.write_git_objects()
        report = self.verify(repository=self.repository)
        self.assertTrue(report["git_identity_verified"])
        self.assertTrue(report["git_source_correspondence_verified"])
        self.assertFalse(report["tag_verified"])
        self.designation["git"]["tree"] = "3" * 40
        self.write_manifest()
        with self.assertRaisesRegex(release.Rejected, "commit/tree"):
            self.verify(repository=self.repository)

    def test_t4_sha256_git_objects_and_format_mismatch(self):
        self.write_git_objects("sha256")
        report = self.verify(repository=self.repository)
        self.assertTrue(report["git_identity_verified"])
        self.assertTrue(report["git_source_correspondence_verified"])
        git = self.designation["git"]
        git.update(object_format="sha1", commit=git["commit"][:40], tree=git["tree"][:40])
        self.write_manifest()
        with self.assertRaisesRegex(release.Rejected, "object format mismatch"):
            self.verify(repository=self.repository)

    def test_t4_missing_required_git_objects(self):
        self.write_git_objects()
        self.annotate()
        git = self.designation["git"]
        for kind, oid in (("commit", git["commit"]), ("tree", git["tree"]), ("tag", git["tag"]["object"])):
            path = self.repository / "objects" / oid[:2] / oid[2:]
            moved = self.root / kind
            path.rename(moved)
            try:
                with self.subTest(kind=kind), self.assertRaisesRegex(release.Rejected, r"input unavailable .*cat-file"):
                    self.verify(repository=self.repository, tag_trust=self.tag_trust)
            finally:
                moved.rename(path)

    def test_t4_annotated_tag_passes_exact_payload_and_independent_policy(self):
        self.write_git_objects()
        payload = self.annotate()
        with patch.object(release, "verify_signature", return_value={"signing_subkey": None}) as verify_signature:
            release.verify_git(self.repository, self.designation["git"], self.tag_trust)
        verify_signature.assert_called_once_with(payload, TAG_SIGNATURE, self.tag_trust)

    def test_t4_git_modes_and_bytes_are_independent_of_inventory(self):
        self.write_git_objects()
        self.write_archive(mode=0o100755)
        self.write_manifest()
        self.assertTrue(self.verify()["inventory_consistent"])
        with self.assertRaisesRegex(release.Rejected, "archive mode or Git blob"):
            self.verify(repository=self.repository)
        self.files["src/sample.py"] = b"# alternate tracked content\n"
        self.inventory["files"]["src/sample.py"] = record(self.files["src/sample.py"])
        self.write_archive()
        self.write_manifest()
        self.assertTrue(self.verify()["inventory_consistent"])
        with self.assertRaisesRegex(release.Rejected, "archive mode or Git blob"):
            self.verify(repository=self.repository)

    def test_t4_tagged_scope_and_separate_tag_trust(self):
        self.write_git_objects()
        self.annotate()
        for repo, trust in ((None, None), (self.repository, None), (None, self.tag_trust)):
            with self.subTest(repo=repo, trust=trust), self.assertRaisesRegex(release.Rejected, "explicit tag"):
                self.verify(repository=repo, tag_trust=trust)
        with self.assertRaisesRegex(release.Rejected, "designated signer"):
            self.verify(repository=self.repository, tag_trust=self.trust)
        report = self.verify(repository=self.repository, tag_trust=self.tag_trust)
        self.assertEqual(report["scope"], "tagged_release")
        self.assertTrue(report["tag_verified"])
        self.assertEqual(report["tag_signer"]["primary_fingerprint"], TAG_PRIMARY)

    def test_t4_wrong_tag_name_target_or_missing_signature(self):
        self.write_git_objects()
        for kwargs in ({"actual_name": "other"}, {"actual_target": "4" * 40}, {"signed": False}):
            with self.subTest(kwargs=kwargs):
                self.annotate(**kwargs)
                with self.assertRaisesRegex(release.Rejected, "annotated tag identity"):
                    self.verify(repository=self.repository, tag_trust=self.tag_trust)

    def cli_arguments(self):
        return [
            str(SCRIPT), "--manifest", str(self.manifest_path), "--signature", str(self.signature_path),
            "--archive", str(self.archive), "--manifest-keyring", str(self.keyring),
            "--manifest-fingerprint", PRIMARY, "--project", self.designation["project"],
            "--release", self.designation["release"], "--version", self.designation["version"],
            "--object-format", "sha1", "--commit", self.designation["git"]["commit"],
            "--tree", self.designation["git"]["tree"],
        ]

    def test_t6_clean_recipient_cli_with_controlled_gpg_status(self):
        tools = self.root / "bin"
        tools.mkdir()
        gpg = tools / "gpg"
        gpg.write_text(
            f"#!{sys.executable}\nimport sys\n"
            f"if sys.stdin.buffer.read() != {self.manifest_bytes!r}:\n    raise SystemExit(1)\n"
            f"sys.stdout.write({status()!r})\n"
        )
        gpg.chmod(0o700)
        completed = subprocess.run(
            [sys.executable, *self.cli_arguments()], cwd=self.root,
            env={"PATH": str(tools), "HOME": str(self.root), "PYTHONDONTWRITEBYTECODE": "1"},
            capture_output=True, check=True,
        )
        report = json.loads(completed.stdout)
        self.assertTrue(report["archive_authentic"])
        self.assertFalse(report["git_source_correspondence_verified"])
        for key in release.AUTHORITY:
            self.assertIs(report[key], False, key)
        self.assertFalse((self.root / ".gnupg").exists())

    def test_t6_missing_tools_files_or_tag_arguments_fail_closed(self):
        args = self.cli_arguments()
        with patch.object(sys, "argv", args + ["--tag-name", "incomplete"]):
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(release.main(), 2)
            self.assertIn("together", json.loads(output.getvalue())["error"])
        for keyring_present in (True, False):
            if not keyring_present:
                self.keyring.unlink()
            completed = subprocess.run(
                [sys.executable, *args], cwd=self.root, env={"PATH": "", "HOME": str(self.root)},
                capture_output=True, check=False,
            )
            self.assertEqual(completed.returncode, 2)
            report = json.loads(completed.stdout)
            self.assertEqual(report["status"], "FAIL")
            self.assertNotIn("archive_authentic", report)
            self.assertFalse(report["execution_authorized"])

    def test_t6_archive_failures_have_structured_result(self):
        args = self.cli_arguments()
        for error in (EOFError("stream ended"), zipfile.BadZipFile("CRC mismatch"), zlib.error("invalid stream")):
            output = io.StringIO()
            with (
                self.subTest(error=error),
                patch.object(sys, "argv", args),
                patch.object(release, "verify_signature"),
                patch.object(zipfile.ZipFile, "read", side_effect=error) as read,
                patch.object(zipfile.ZipFile, "extract") as extract,
                patch.object(zipfile.ZipFile, "extractall") as extractall,
                contextlib.redirect_stdout(output),
            ):
                self.assertEqual(release.main(), 2)
                read.assert_called_once()
                extract.assert_not_called()
                extractall.assert_not_called()
                self.assertEqual(json.loads(output.getvalue()), {
                    "status": "FAIL", "error": f"cannot read ZIP member {release.INVENTORY!r}: {error}",
                    **release.AUTHORITY,
                })

    def test_t6_bad_zip_and_invalid_project_metadata_have_structured_result(self):
        self.archive.write_bytes(b"plain text rather than a ZIP")
        self.write_manifest()
        for error in ("cannot open ZIP archive", "invalid pyproject.toml", "Python distribution version"):
            output = io.StringIO()
            with (
                self.subTest(error=error),
                patch.object(sys, "argv", self.cli_arguments()),
                patch.object(release, "verify_signature"),
                contextlib.redirect_stdout(output),
            ):
                self.assertEqual(release.main(), 2)
                report = json.loads(output.getvalue())
                self.assertIn(error, report["error"])
                self.assertEqual(report, {"status": "FAIL", "error": report["error"], **release.AUTHORITY})
            if error != "Python distribution version":
                project = b"[project" if error == "cannot open ZIP archive" else b"project = true"
                self.files["pyproject.toml"] = project
                self.inventory["files"]["pyproject.toml"] = record(project)
                self.write_archive()
                self.write_manifest()

    def test_t6_internal_failure_propagates(self):
        with (
            patch.object(sys, "argv", self.cli_arguments()),
            patch.object(release, "verify_signature"),
            patch.object(release, "source_members", side_effect=TypeError("internal fixture failure")),
            self.assertRaisesRegex(TypeError, "internal fixture failure"),
        ):
            release.main()

    @unittest.skipUnless(shutil.which("gpg"), "local GnuPG unavailable")
    def test_t6_real_gpg_rejects_unverifiable_material(self):
        with self.assertRaisesRegex(release.Rejected, "OpenPGP signature verification"):
            self.verify(mock=False)


if __name__ == "__main__":
    unittest.main()
