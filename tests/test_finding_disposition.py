import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from intent_merge import finding_disposition as disposition


class FindingDispositionTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.entry = {"rule": "synthetic-check", "line": 2, "match": "[REDACTED]"}
        self.automated = b'{"status":"REVIEW_REQUIRED","merge_authority":false}\n'
        self.observation = {
            "report": self.evidence("report.json", json.dumps([self.entry]).encode()),
            "report_collection": None,
            "entry_index": 0,
            "entry_sha256": disposition.record_id(self.entry),
            "scanner": "synthetic",
            "scanner_version": "1.0",
            "scan_context": self.evidence("run.json", b'{"mode":"synthetic","run":1}\n'),
            "candidate": self.evidence("candidate.json", b'{"candidate":"example"}\n'),
            "snapshot": self.evidence("snapshot.json", b'{"snapshot":"synthetic"}\n'),
            "artifact": self.evidence("fixture.txt", b"example\nredacted value\n"),
            "rule": "synthetic-check",
            "start_line": 2,
            "end_line": 2,
            "start_column": 1,
            "end_column": 14,
            "classifier_result": self.evidence("classifier.json", self.automated),
        }
        self.assessment = {
            "observation": disposition.record_id(self.observation),
            "reviewer": "reviewer-1",
            "recorded_at": "2026-11-29T12:00:00Z",
            "conclusion": "false_positive",
            "rationale": "The synthetic fixture contains a test label.",
            "evidence": [self.evidence("assessment-note.txt", b"Synthetic supporting evidence.\n")],
        }
        self.decision = {
            "assessment": disposition.record_id(self.assessment),
            "maintainer": "maintainer-1",
            "recorded_at": "2026-11-29T12:01:00Z",
            "action": "accept",
            "rationale": "The recorded evidence supports the assessment.",
            "purpose": disposition.PURPOSE,
            "provenance": self.evidence("decision-note.txt", b"Recorded maintainer instruction.\n"),
            "predecessor": None,
        }
        self.bundle = {"profile": disposition.PROFILE, "observations": [self.observation],
                       "assessments": [self.assessment], "decisions": [self.decision]}

    def evidence(self, name, data):
        (self.root / name).write_bytes(data)
        return {"path": name, "sha256": hashlib.sha256(data).hexdigest()}

    def test_valid_assessment_without_decision(self):
        self.bundle["decisions"] = []
        view = disposition.audit(self.bundle, self.root)
        self.assertEqual(view["assessments"][0]["observation"], view["observations"][0]["id"])
        self.assertEqual(view["assessments"][0]["conclusion"], "false_positive")
        self.assertEqual(view["decisions"], [])

    def test_valid_decision_round_trip_and_provenance(self):
        encoded = disposition.encode(self.bundle)
        decoded = disposition.decode(encoded)
        self.assertEqual(decoded, self.bundle)
        self.assertEqual(disposition.encode(decoded), encoded)
        view = disposition.audit(decoded, self.root)
        self.assertEqual(view["decisions"][0]["assessment"], view["assessments"][0]["id"])
        self.assertEqual(view["decisions"][0]["action"], "accept")
        self.assertEqual(view["decision_assurance"], "recorded_provenance_only")

    def test_every_record_field_is_required(self):
        for group in ("observations", "assessments", "decisions"):
            for field in self.bundle[group][0]:
                with self.subTest(group=group, field=field):
                    bundle = copy.deepcopy(self.bundle)
                    del bundle[group][0][field]
                    with self.assertRaisesRegex(ValueError, "fields"):
                        disposition.encode(bundle)

    def test_invalid_profile_values_and_json(self):
        for data in (b'{"profile":1,"profile":2}', b'{"profile":NaN}', b'\xff', b'[]'):
            with self.subTest(data=data), self.assertRaises(ValueError):
                disposition.decode(data)
        with self.assertRaisesRegex(ValueError, "unsupported finding disposition profile"):
            disposition.encode(dict(self.bundle, profile="future"))
        for updates in ({"maintainer": ""}, {"recorded_at": "2026-02-30T12:00:00Z"},
                        {"action": "authorize"}, {"purpose": "merge"}):
            with self.subTest(updates=updates), self.assertRaises(ValueError):
                disposition.encode(dict(self.bundle, decisions=[dict(self.decision, **updates)]))
        for updates in ({"entry_index": True}, {"end_line": 1}, {"end_column": None}):
            with self.subTest(updates=updates), self.assertRaises(ValueError):
                disposition.encode(dict(self.bundle, observations=[dict(self.observation, **updates)]))

    def test_missing_relationship_and_early_decision(self):
        with self.assertRaisesRegex(ValueError, "unknown observation"):
            disposition.encode(dict(self.bundle, observations=[]))
        with self.assertRaisesRegex(ValueError, "unknown assessment"):
            disposition.encode(dict(self.bundle, assessments=[]))
        early = dict(self.decision, recorded_at="2026-11-29T11:59:59Z")
        with self.assertRaisesRegex(ValueError, "predates"):
            disposition.encode(dict(self.bundle, decisions=[early]))

    def test_history_remains_readable_after_withdrawal(self):
        original = disposition.encode(self.bundle)
        withdrawal = dict(self.decision, action="withdraw", recorded_at="2026-11-29T13:00:00Z",
                          predecessor=disposition.record_id(self.decision))
        current = dict(self.bundle, decisions=[withdrawal, self.decision])
        view = disposition.audit(disposition.decode(disposition.encode(current)), self.root)
        self.assertEqual([record["action"] for record in view["decisions"]], ["accept", "withdraw"])
        historical = disposition.audit(disposition.decode(original), self.root)
        self.assertEqual([record["action"] for record in historical["decisions"]], ["accept"])

    def test_conflicting_and_broken_history(self):
        root = disposition.record_id(self.decision)
        successor = dict(self.decision, recorded_at="2026-11-29T13:00:00Z", predecessor=root)
        for decisions in (
            [self.decision, self.decision],
            [self.decision, dict(self.decision, action="reject")],
            [self.decision, successor, dict(successor, action="request_review")],
            [successor],
            [self.decision, dict(successor, recorded_at=self.decision["recorded_at"])],
            [successor, dict(self.decision, assessment="0" * 64)],
        ):
            with self.subTest(decisions=len(decisions)), self.assertRaises(ValueError):
                disposition.encode(dict(self.bundle, decisions=decisions))

    def test_report_entry_binding_and_duplicate_observation(self):
        for updates, error in (
            ({"entry_index": 1}, "missing observation entry"),
            ({"entry_sha256": "0" * 64}, "entry digest mismatch"),
            ({"report_collection": "results"}, "missing observation entry"),
        ):
            bundle = dict(self.bundle, assessments=[], decisions=[],
                          observations=[dict(self.observation, **updates)])
            with self.subTest(updates=updates), self.assertRaisesRegex(ValueError, error):
                disposition.audit(bundle, self.root)
        duplicate = dict(self.observation, rule="different")
        with self.assertRaisesRegex(ValueError, "same report entry"):
            disposition.encode(dict(self.bundle, observations=[self.observation, duplicate]))
        nested_report = self.evidence("nested.json", json.dumps({"results": [self.entry]}).encode())
        nested = dict(self.observation, report=nested_report, report_collection="results")
        view = disposition.audit(dict(self.bundle, observations=[nested], assessments=[],
                                      decisions=[]), self.root)
        self.assertEqual(view["observations"][0]["entry_sha256"], self.observation["entry_sha256"])

    def test_evidence_validation_detects_drift_missing_files_and_symlinks(self):
        (self.root / "decision-note.txt").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "evidence digest mismatch"):
            disposition.audit(self.bundle, self.root)
        (self.root / "decision-note.txt").unlink()
        with self.assertRaisesRegex(ValueError, "non-regular evidence"):
            disposition.audit(self.bundle, self.root)
        (self.root / "decision-note.txt").symlink_to("assessment-note.txt")
        with self.assertRaisesRegex(ValueError, "symlink in evidence path"):
            disposition.audit(self.bundle, self.root)
        for path in ("../outside", "/absolute", "x/./note", "x\\note"):
            decision = dict(self.decision, provenance=dict(self.decision["provenance"], path=path))
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "repository-relative"):
                disposition.encode(dict(self.bundle, decisions=[decision]))

    def test_classifier_result_digest_mismatch_rejects_audit(self):
        capture = disposition.decode(disposition.encode(self.bundle))
        disposition.audit(capture, self.root)
        classifier = self.root / capture["observations"][0]["classifier_result"]["path"]
        classifier.write_bytes(self.automated + b"\n")

        with self.assertRaisesRegex(ValueError, "evidence digest mismatch"):
            disposition.audit(capture, self.root)

    def test_audit_cli_preserves_observation_and_automated_result(self):
        capture = self.root / "bundle.json"
        capture.write_bytes(disposition.encode(self.bundle))
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        source = Path(__file__).resolve().parents[1] / "src"
        command = [sys.executable, "-m", "intent_merge.finding_disposition", str(capture),
                   "--evidence-root", str(self.root)]
        result = subprocess.run(command, capture_output=True, check=True,
                                env=dict(os.environ, PYTHONPATH=str(source)))
        view = json.loads(result.stdout)
        self.assertEqual(view["decisions"][0]["action"], "accept")
        self.assertNotIn("automated_qualification", view)
        self.assertEqual((self.root / "classifier.json").read_bytes(), self.automated)
        self.assertEqual({p.name: p.read_bytes() for p in self.root.iterdir()}, before)
        self.assertNotIn(b"[REDACTED]", result.stdout)

    def test_audit_cli_omits_synthetic_report_value(self):
        marker = "synthetic-report-body-marker-01b1-48cf"
        entry = dict(self.entry, match=marker)
        report_data = json.dumps([entry]).encode()
        observation = dict(self.observation, report=self.evidence("report.json", report_data),
                           entry_sha256=disposition.record_id(entry))
        bundle = dict(self.bundle, observations=[observation], assessments=[], decisions=[])
        capture = self.root / "bundle.json"
        capture.write_bytes(disposition.encode(bundle))
        source = Path(__file__).resolve().parents[1] / "src"
        command = [sys.executable, "-m", "intent_merge.finding_disposition", str(capture),
                   "--evidence-root", str(self.root)]
        result = subprocess.run(command, capture_output=True, check=True,
                                env=dict(os.environ, PYTHONPATH=str(source)))

        view = json.loads(result.stdout)
        self.assertEqual(view["observations"][0]["report"], observation["report"])
        self.assertEqual(view["observations"][0]["entry_sha256"], observation["entry_sha256"])
        self.assertIn(marker.encode(), (self.root / "report.json").read_bytes())
        self.assertNotIn(marker.encode(), result.stdout)
        self.assertNotIn(marker.encode(), result.stderr)

    def test_audit_cli_returns_error_for_invalid_capture(self):
        capture = self.root / "bundle.json"
        capture.write_bytes(b'{"invalid":"unexpected value"}')
        source = Path(__file__).resolve().parents[1] / "src"
        result = subprocess.run([sys.executable, "-m", "intent_merge.finding_disposition",
                                 str(capture), "--evidence-root", str(self.root)],
                                capture_output=True, env=dict(os.environ, PYTHONPATH=str(source)))
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")
        self.assertNotIn(b"unexpected value", result.stderr)


if __name__ == "__main__":
    unittest.main()
