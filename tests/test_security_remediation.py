import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
from intent_merge.control_plane import lab_http, MAX

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('review_gitleaks', ROOT / 'scripts/review_gitleaks.py')
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)

class SecurityRemediationTests(unittest.TestCase):
    def test_non_lab_urls(self):
        with patch('intent_merge.control_plane.HTTPConnection') as conn:
            for endpoint in ('file:///etc/passwd','https://127.0.0.1:1234','http://example.org:80','http://provenance:8080','http://intent:80','http://127.0.0.1:80/foo','http://user@127.0.0.1:80'):
                with self.subTest(endpoint=endpoint), self.assertRaises(ValueError):
                    lab_http('intent',endpoint,'/health')
            conn.assert_not_called()

    def test_no_redirect(self):
        with patch('intent_merge.control_plane.HTTPConnection') as conn:
            response=conn.return_value.getresponse.return_value.__enter__.return_value
            response.status=302
            with self.assertRaises(ValueError):lab_http('intent','http://intent:8080','/health')
            conn.assert_called_once_with('intent',8080,timeout=3)
            conn.return_value.close.assert_called_once()

    def test_valid_health_and_response_cap(self):
        with patch('intent_merge.control_plane.HTTPConnection') as conn:
            response=conn.return_value.getresponse.return_value.__enter__.return_value
            response.status=200;response.read.return_value=b'{"ok":true}'
            self.assertEqual(lab_http('intent','http://127.0.0.1:8123','/health'),{'ok':True})
            response.read.assert_called_with(MAX+1)
            response.read.return_value=b'x'*(MAX+1)
            with self.assertRaises(ValueError):lab_http('intent','http://127.0.0.1:8123','/health')

    def test_scoped_public_key_review(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);fixture=root/review.FIXTURE;fixture.parent.mkdir(parents=True);shutil.copyfile(ROOT/review.FIXTURE,fixture)
            findings=[{'RuleID':'generic-api-key','File':str(fixture),'StartLine':n,'EndLine':n} for n in sorted(review.LINES)]
            self.assertEqual(review.classify(root,findings)['status'],'REVIEWED_PUBLIC_KEYS_ONLY')
            for additional in ({**findings[0],'RuleID':'other-rule'},{**findings[0],'File':str(root/'other.json')},{**findings[0],'StartLine':13,'EndLine':13},findings[0]):
                self.assertEqual(review.classify(root,findings+[additional])['status'],'REVIEW_REQUIRED')
            fixture.write_bytes(fixture.read_bytes()+b' ')
            self.assertEqual(review.classify(root,findings)['status'],'REVIEW_REQUIRED')

    def test_empty_report_not_a_review(self):
        self.assertEqual(review.classify(ROOT,[])['status'],'REVIEW_REQUIRED')


class DigestObservationTests(unittest.TestCase):
    GL05 = 'docs/rc2-increment-01-bandit-review.json'
    GL06 = 'docs/rc2-increment-06-final-qualification/qualification-status.json'
    PREFLIGHT = 'scripts/secret_preflight.py'
    ADR = 'docs/adr/0007-release-authenticity.md'

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        for path in (self.GL05, self.GL06, self.PREFLIGHT, self.ADR, review.FIXTURE):
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, target)
        self.gl05 = self.finding(self.GL05, 826, 15, 102)
        self.gl06 = self.finding(self.GL06, 36, 18, 114)

    @staticmethod
    def finding(path, line, first, last):
        return {'RuleID': 'generic-api-key', 'File': path, 'StartLine': line, 'EndLine': line,
                'StartColumn': first, 'EndColumn': last}

    def assert_review_required(self, report):
        result = review.classify(self.root, report)
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')
        self.assertTrue(result['remaining'])
        self.assertFalse(result['publication_ready'])
        self.assertFalse(result['merge_authority'])

    def update_field(self, path, section, key, value):
        target = self.root / path
        document = json.loads(target.read_text())
        parent = document
        for segment in section:
            parent = parent[segment]
        parent[key] = value
        target.write_text(json.dumps(document, indent=2) + '\n')

    def test_each_exact_digest_and_all_six_are_reviewed(self):
        fixtures = [self.finding(review.FIXTURE, line, first, last)
                    for line, first, last in ((11, 9, 89), (19, 9, 89), (29, 9, 89), (32, 5, 85))]
        self.assertEqual(review.classify(self.root, fixtures)['status'], 'REVIEWED_PUBLIC_KEYS_ONLY')
        for findings in ([self.gl05], [self.gl06], [self.gl05, self.gl06, *fixtures]):
            with self.subTest(finding_count=len(findings)):
                result = review.classify(self.root, findings)
                self.assertEqual(result['status'], 'REVIEWED_EXACT_OBSERVATIONS')
                self.assertEqual(len(result['reviewed']), len(findings))
                self.assertEqual(result['remaining'], [])
                self.assertFalse(result['publication_ready'])
                self.assertFalse(result['merge_authority'])

    def test_bad_metadata_and_unknown_observations_are_unresolved(self):
        invalid = (
            {'RuleID': 'other-rule'}, {'RuleID': []}, {'File': self.GL06},
            {'File': str(self.root.parent / self.GL05)}, {'File': './' + self.GL05},
            {'File': None}, {'StartLine': 827}, {'EndLine': True},
            {'StartColumn': 14}, {'EndColumn': 101}, {'EndColumn': 103},
            {'EndColumn': '102'}, {'EndColumn': None},
        )
        for fields in invalid:
            with self.subTest(fields=fields):
                self.assert_review_required([self.gl06, self.gl05 | fields])
        self.assert_review_required([self.gl05, self.gl05])
        self.assert_review_required([self.gl05, {}])
        self.assert_review_required([self.gl05, 'synthetic-invalid-record'])
        self.assert_review_required([self.gl05, self.finding('unrelated.json', 1, 1, 80)])
        self.assert_review_required([{k: v for k, v in self.gl05.items() if k != 'EndColumn'}])

    def test_renamed_field_is_unresolved(self):
        target = self.root / self.GL05
        target.write_text(target.read_text().replace('"source_inventory":', '"a_different_object":', 1))
        self.assert_review_required([self.gl05])

        # Keep the observed span byte-for-byte, but bind it to the wrong object.
        doc = json.loads(target.read_text())
        doc['source_inventory'] = {self.PREFLIGHT: doc['a_different_object'][self.PREFLIGHT]}
        target.write_text(json.dumps(doc, indent=2) + '\n')
        original = (ROOT / self.GL05).read_bytes().splitlines()
        changed = target.read_bytes().splitlines()
        self.assertEqual(changed[825], original[825])
        self.assert_review_required([self.gl05])

    def test_changed_recorded_digest_is_unresolved(self):
        self.update_field(self.GL05, ('source_inventory',), self.PREFLIGHT, '0' * 64)
        self.assert_review_required([self.gl05])

    def test_changed_and_coordinated_source_are_unresolved(self):
        for finding, source, section in (
            (self.gl05, self.PREFLIGHT, ('source_inventory',)),
            (self.gl06, self.ADR, ('increment_05', 'candidate_files_preserved')),
        ):
            with self.subTest(source=source):
                changed = (self.root / source).read_bytes() + b'\nSynthetic drift.\n'
                (self.root / source).write_bytes(changed)
                self.assert_review_required([finding])
                self.update_field(finding['File'], section, source, review.sha(changed))
                self.assert_review_required([finding])

    def test_missing_and_substituted_references_are_unresolved(self):
        target = self.root / self.ADR
        same_bytes = target.with_suffix('.copy')
        target.rename(same_bytes)
        self.assert_review_required([self.gl06])
        target.symlink_to(same_bytes)
        self.assert_review_required([self.gl06])
        (self.root / self.GL05).unlink()
        self.assert_review_required([self.gl05])

    def test_duplicate_json_field_is_unresolved(self):
        target = self.root / self.GL05
        text = target.read_text()
        self.assertTrue(text.startswith('{\n'))
        target.write_text(text.replace('{\n', '{"source_inventory": {},\n', 1))
        self.assert_review_required([self.gl05])

    def test_cli_accepts_mixed_status_and_rejects_malformed_json(self):
        report = self.root / 'synthetic-report.json'
        fixture = self.finding(review.FIXTURE, 11, 9, 89)
        report.write_text(json.dumps([self.gl05, self.gl06, fixture]))
        with patch('sys.argv', ['review_gitleaks', '--root', str(self.root), '--report', str(report)]):
            with patch('builtins.print') as output:
                self.assertEqual(review.main(), 0)
                self.assertEqual(json.loads(output.call_args.args[0])['status'], 'REVIEWED_EXACT_OBSERVATIONS')
            malformed = (
                '[{"RuleID":"generic-api-key","RuleID":"generic-api-key"}]',
                json.dumps([self.gl05 | {'Entropy': float('nan')}]),
            )
            for raw in malformed:
                with self.subTest(raw=raw), patch('builtins.print') as output:
                    report.write_text(raw)
                    self.assertEqual(review.main(), 2)
                    result = json.loads(output.call_args.args[0])
                    self.assertEqual(result['status'], 'REVIEW_REQUIRED')
                    self.assertFalse(result['publication_ready'])
                    self.assertFalse(result['merge_authority'])
