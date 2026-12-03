import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

class FinalReleaseTests(unittest.TestCase):
    def setUp(self):
        self.mod = load('review_bandit')
        self.baseline = json.loads((ROOT / self.mod.CURRENT_BASELINE).read_text())
        self.expected = [f for f in self.baseline['findings'] if f['disposition'] != 'remediated_pending_rescan']
        self.report = {'errors': [], 'results': [dict(filename=f['file'], line_number=f['line'], test_id=f['rule'], issue_severity=f['severity'], issue_confidence=f['confidence']) for f in self.expected]}

    def test_exact_baseline(self):
        r = self.mod.classify(ROOT, self.report, self.baseline)
        self.assertEqual(r['status'], 'REVIEWED_LAB_BASELINE')
        self.assertEqual(len(r['reviewed']), 64)
        self.assertEqual(r['unresolved'], [])
        self.assertEqual(r['missing_reviewed_findings'], [])
        self.assertEqual(r['changed_source_paths'], [])
        self.assertFalse(r['publication_ready'])

    def test_locked_wheels(self):
        mod = load('locked_docker_requirements')
        text = mod.requirements(ROOT / 'uv.lock')
        self.assertEqual(len(text.splitlines()), 7)
        self.assertIn('cryptography==50.0.2 --hash=sha256:', text)
        self.assertEqual(text.count('=='), 7)

    def test_locked_wheels_require_rc3_project_version(self):
        mod = load('locked_docker_requirements')
        lock = (ROOT / 'uv.lock').read_text()
        rc3 = 'version = "2.0.0rc3"'
        self.assertEqual(lock.count(rc3), 1)
        self.assertEqual(len(mod.requirements(ROOT / 'uv.lock').splitlines()), 7)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'uv.lock'
            for version in ('2.0.0rc1', '2.0.0rc2', '2.0.0'):
                with self.subTest(version=version):
                    path.write_text(lock.replace(rc3, f'version = "{version}"'))
                    with self.assertRaisesRegex(ValueError, '^unexpected project version$'):
                        mod.requirements(path)

    def test_reject_lock_with_unknown_source(self):
        mod = load('locked_docker_requirements')
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'uv.lock'
            p.write_text((ROOT / 'uv.lock').read_text().replace('https://pypi.org/simple', 'https://invalid.example/simple'))
            with self.assertRaises(ValueError):
                mod.requirements(p)

    def test_demo_condition_is_explicit(self):
        from intent_merge.operations_demo import require_demo
        with self.assertRaises(ValueError):
            require_demo(False, 'fail')


class ExactSourceDiagnosticsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.mod = load('review_bandit')
        self.anchored = 'src/anchored.py'
        self.quiet = 'src/quiet.py'
        self.source = b'value = 1\n'
        (self.root / 'src').mkdir()
        for name in (self.anchored, self.quiet):
            (self.root / name).write_bytes(self.source)
        source_hash = '585c93666fcb046b7b264d3fa73202aa2a38254ae82a4b3ba19e873c2d5a9886'
        self.finding = {
            'file': self.anchored, 'line': 1, 'rule': 'B101', 'severity': 'LOW',
            'confidence': 'HIGH',
        }
        self.reviewed = self.finding | {'disposition': 'accepted_lab_risk'}
        self.baseline = {
            'profile': self.mod.CURRENT_PROFILE,
            'source_inventory': dict.fromkeys((self.anchored, self.quiet), source_hash),
            'findings': [self.reviewed | {
                'source_sha256': source_hash,
                'line_sha256': 'e143e5f6659bcb8a0a4d4122c60359c1d100a5e4d2a5bd7b8c3f8afa4efe76b7',
            }],
        }
        self.diagnostic = {
            'filename': self.anchored, 'line_number': 1, 'test_id': 'B101',
            'issue_severity': 'LOW', 'issue_confidence': 'HIGH',
        }
        self.report = {'errors': [], 'results': [self.diagnostic]}

    def test_matching_fixture_has_no_authority(self):
        result = self.mod.classify(self.root, self.report, self.baseline)
        self.assertEqual(result, {
            'status': 'REVIEWED_LAB_BASELINE', 'reviewed': [self.reviewed],
            'unresolved': [], 'missing_reviewed_findings': [], 'changed_source_paths': [],
            'publication_ready': False, 'production_ready': False, 'merge_authority': False,
            'integration_authorized': False,
        })

    def test_source_without_diagnostic_requires_review(self):
        source = self.root / self.quiet
        added = self.root / 'src/added.py'
        target = self.root / 'reference.py'
        target.write_bytes(self.source)
        for change in ('changed', 'added', 'missing', 'symlinked'):
            with self.subTest(change=change):
                source.unlink(missing_ok=True)
                added.unlink(missing_ok=True)
                if change == 'changed':
                    source.write_bytes(b'value = 2\n')
                elif change == 'added':
                    source.write_bytes(self.source)
                    added.write_bytes(self.source)
                elif change == 'symlinked':
                    source.symlink_to(target)
                result = self.mod.classify(self.root, self.report, self.baseline)
                self.assertEqual(result['status'], 'REVIEW_REQUIRED')
                self.assertEqual(result['changed_source_paths'],
                                 ['src/added.py' if change == 'added' else self.quiet])
                self.assertEqual(result['reviewed'], [self.reviewed])
                self.assertEqual(result['unresolved'], [])
                self.assertEqual(result['missing_reviewed_findings'], [])

    def test_new_duplicate_and_missing_findings(self):
        for case, results, unresolved, missing in (
            ('new', [self.diagnostic, self.diagnostic | {'test_id': 'B999'}],
             [self.finding | {'rule': 'B999'}], []),
            ('duplicate', [self.diagnostic, self.diagnostic], [self.finding], []),
            ('missing', [], [], self.baseline['findings']),
        ):
            with self.subTest(case=case):
                result = self.mod.classify(self.root, {'errors': [], 'results': results}, self.baseline)
                self.assertEqual(result['status'], 'REVIEW_REQUIRED')
                self.assertEqual(result['changed_source_paths'], [])
                self.assertEqual(result['unresolved'], unresolved)
                self.assertEqual(result['missing_reviewed_findings'], missing)

    def test_duplicate_baseline_finding_is_rejected(self):
        baseline = self.baseline | {'findings': self.baseline['findings'] * 2}
        with self.assertRaisesRegex(ValueError, '^duplicate reviewed finding$'):
            self.mod.classify(self.root, self.report, baseline)

    def test_changed_finding_source_hash(self):
        baseline = copy.deepcopy(self.baseline)
        baseline['findings'][0]['source_sha256'] = '0' * 64
        result = self.mod.classify(self.root, self.report, baseline)
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')
        self.assertEqual(result['changed_source_paths'], [])
        self.assertEqual(result['reviewed'], [])
        self.assertEqual(result['unresolved'], [self.finding])
        self.assertEqual(result['missing_reviewed_findings'], baseline['findings'])

    def test_high_severity_still_requires_review_with_matching_anchor(self):
        baseline = copy.deepcopy(self.baseline)
        baseline['findings'][0]['severity'] = 'HIGH'
        report = self.report | {'results': [self.diagnostic | {'issue_severity': 'HIGH'}]}
        result = self.mod.classify(self.root, report, baseline)
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')
        self.assertEqual(result['changed_source_paths'], [])
        self.assertEqual(result['reviewed'], [])
        self.assertEqual(result['unresolved'], [self.finding | {'severity': 'HIGH'}])
        self.assertEqual(result['missing_reviewed_findings'], baseline['findings'])

    def test_scanner_error(self):
        with self.assertRaisesRegex(ValueError, '^missing results or scanner errors$'):
            self.mod.classify(self.root, self.report | {'errors': [{'reason': 'failed'}]}, self.baseline)
