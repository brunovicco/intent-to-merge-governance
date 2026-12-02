import contextlib
import copy
import io
import json
import unittest
from functools import partial
from unittest.mock import patch

import test_operational
import test_publication_lifecycle
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

from intent_merge import cli, ops_cli
from intent_merge.cli_errors import failure
from intent_merge.core import digest
from intent_merge.github import GitHub, GitHubObservationError, PublicationObservationError, policy_from, preflight
from intent_merge.operational import gate, make_publication_intent, publication_scope, work_once
from test_integration_v05 import BASE, HEAD, ROOT, FixtureAPI

REPO = 'OWNER/REPO'


class ObservationIdentityTests(unittest.TestCase):
    def setUp(self):
        self.api = FixtureAPI()
        self.policy = policy_from(ROOT / 'examples/github-policy.toml')

    def assess(self, **kwargs):
        return preflight(self.api, REPO, 1, self.policy, **kwargs)

    def test_canonical_projection_and_public_report(self):
        report = self.assess(for_publication=True)
        expected = {
            'version': 1, 'repository': REPO, 'pr': 1, 'policy_digest': digest(self.policy),
            'pr_identity': [HEAD, BASE, 'main', 'open', False, REPO, REPO, 1, 99],
            'reviews': [[1, 10001, 'User', 'APPROVED', HEAD], [2, 10002, 'User', 'APPROVED', HEAD]],
            'checks': [[3, 'trusted-ci', 12345, HEAD, 'completed', 'success']],
        }
        self.assertEqual(report.pop('observation_digest'), digest(expected))
        self.assertEqual(report, self.assess())
        self.assertFalse(self.api.posts)

    def test_scope_of_projection(self):
        self.policy['required_roles']['engineering'].append(10003)
        for field, update in (
            ('review id', {'id': 7}),
            ('reviewer', {'user': {'id': 10003, 'type': 'User'}}),
            ('review actor type', {'user': {'id': 10001, 'type': 'Bot'}}),
            ('review state', {'state': 'DISMISSED'}),
            ('reviewed head', {'commit_id': BASE}),
        ):
            with self.subTest(field=field):
                api = FixtureAPI()
                # The later approval still satisfies the role under every change.
                api.reviews.append({**api.reviews[0], 'id': 10})
                with patch.object(self, 'api', api):
                    before = self.assess(for_publication=True)
                    api.reviews[0].update(update)
                    after = self.assess(for_publication=True)
                self.assertEqual((before['decision'], after['decision']), ('PASS', 'PASS'))
                self.assertNotEqual(before['observation_digest'], after['observation_digest'])

    def test_required_runs_and_irrelevant_metadata(self):
        self.api.checks.append({**self.api.checks[0], 'id': 5})
        baseline = self.assess(for_publication=True)
        updates = (
            {'id': 4}, {'app': {'id': 7}}, {'head_sha': BASE},
            {'status': 'queued', 'conclusion': None}, {'conclusion': 'failure'},
        )
        for update in updates:
            with self.subTest(update=update):
                checks = [{**self.api.checks[0], **update}, self.api.checks[1]]
                with patch.object(self.api, 'checks', checks):
                    current = self.assess(for_publication=True)
                self.assertEqual(current['decision'], 'PASS')
                self.assertNotEqual(current['observation_digest'], baseline['observation_digest'])

        self.api.checks[0]['external_id'] = 'unrelated-correlation'
        self.api.checks.append({**self.api.checks[0], 'id': 8, 'name': 'ITM / PR preflight'})
        self.api.reviews.extend([
            {**self.api.reviews[0], 'id': 6, 'state': 'COMMENTED'},
            {**self.api.reviews[0], 'id': 7, 'state': 'PENDING'},
            {**self.api.reviews[0], 'id': 8, 'user': {'id': 99, 'type': 'User'}},
        ])
        self.assertEqual(self.assess(for_publication=True), baseline)

    def test_both_collections_can_move_between_pages(self):
        self.api.reviews.append({**self.api.reviews[0], 'id': 6})
        self.api.checks.extend({**self.api.checks[0], 'id': n} for n in (4, 5))
        original = self.api.request

        def request(path, payload=None):
            if '/reviews?' in path or '/check-runs?' in path:
                rows = self.api.reviews if '/reviews?' in path else self.api.checks
                page = int(path.rsplit('page=', 1)[1])
                portion = rows[(page - 1) * 2:page * 2]
                if '/reviews?' in path:
                    return portion
                return {'total_count': len(rows), 'check_runs': portion}
            if '/files?' in path:
                return self.api.files
            return original(path, payload)

        with patch('intent_merge.github.PAGE_SIZE', 2), patch.object(self.api, 'request', request), \
                patch.object(self.api, 'pages', partial(GitHub.pages, self.api)):
            before = self.assess(for_publication=True)
            self.api.reviews.reverse()
            self.api.checks.reverse()
            self.assertEqual(self.assess(for_publication=True), before)

    def test_known_no_attempt_on_incomplete_or_invalid_collections(self):
        original = self.api.request

        def request(path, payload=None):
            response = original(path, payload)
            if '/check-runs?' in path:
                response['total_count'] += 1
            return response

        cases = (
            patch.object(self.api, 'request', request),
            patch.object(self.api, 'reviews', [*self.api.reviews, {'unrelated': 'malformed'}]),
            patch.object(self.api, 'checks', [*self.api.checks, {**self.api.checks[0], 'id': 9,
                                                                'name': 'unrelated', 'app': {}}]),
        )
        for context in cases:
            with context, self.assertRaises(GitHubObservationError) as exc:
                self.assess(publish=True)
            error = failure('github-preflight', exc.exception, remote_write_possible=True)
            self.assertEqual(error['reason'], 'publication_observation_unavailable')
            self.assertIs(error['publication_attempted'], False)
            self.assertFalse(self.api.posts)

    def test_target_validation_matches_read_only_and_publish(self):
        for repo, pr in ((None, 1), (REPO, True), ('OTHER/REPO', 1), (REPO, 1.0)):
            for publish in (False, True):
                with self.subTest(repo=repo, pr=pr, publish=publish), self.assertRaises(ValueError):
                    preflight(self.api, repo, pr, self.policy, publish=publish)
        self.assertEqual(self.api.reads, 0)
        self.assertFalse(self.api.posts)

    def test_success_correlation_binds_the_assessed_digest(self):
        assessed = self.assess(for_publication=True)
        result = self.assess(publish=True)
        self.assertEqual(result['observation_digest'], assessed['observation_digest'])
        self.assertEqual(result['published_external_id'], digest(assessed))
        self.assertEqual(len(self.api.posts), 1)

    def test_valid_negative_assessment_preserves_failure_check(self):
        self.api.checks.clear()
        report = self.assess(publish=True)
        self.assertEqual(report['decision'], 'BLOCK')
        self.assertEqual(report['reasons'], ['check:trusted-ci'])
        self.assertNotIn('observation_digest', report)
        self.assertEqual([payload['conclusion'] for _, payload in self.api.posts], ['failure'])

    def test_cli_reports_no_attempt_after_unavailable_final_read(self):
        original = self.api.request

        def request(path, payload=None):
            if '/check-suites?' in path and self.api.reads >= 3:
                raise OSError('private fixture detail')
            return original(path, payload)

        argv = ['intent-merge', 'github-preflight', '--repo', REPO, '--pr', '1',
                '--policy', str(ROOT / 'examples/github-policy.toml'), '--publish',
                '--app-id', '789', '--installation', '1', '--app-key', 'unused.pem']
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch.object(self.api, 'request', request), patch.object(cli, 'installation_client', return_value=self.api), \
                patch('sys.argv', argv), contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr), \
                self.assertRaises(SystemExit) as exc:
            cli.main()
        self.assertEqual(exc.exception.code, 1)
        self.assertEqual(stdout.getvalue(), '')
        self.assertNotIn('private', stderr.getvalue())
        report = json.loads(stderr.getvalue())
        self.assertEqual(report['decision'], 'BLOCK')
        self.assertEqual(report['reason'], 'publication_observation_unavailable')
        self.assertEqual(report['remote_state'], 'NOT_ASSESSED')
        self.assertIs(report['publication_attempted'], False)
        self.assertNotIn('publication', report)
        self.assertFalse(self.api.posts)

    def test_direct_final_comparison_distinguishes_changed_support(self):
        for boundary, change in (
            (2, lambda api: api.checks.append({**api.checks[0], 'id': 20})),
            (2, lambda api: api.reviews.clear()),
            (3, lambda api: api.pr.update(draft=True)),
        ):
            self.api = FixtureAPI()
            original = self.api.request

            def request(path, payload=None):
                if path.endswith('/pulls/1') and self.api.reads == boundary:
                    change(self.api)
                return original(path, payload)

            with patch.object(self.api, 'request', request), self.assertRaises(PublicationObservationError) as exc:
                self.assess(publish=True)
            self.assertEqual(exc.exception.reason, 'publication_observation_changed')
            self.assertFalse(self.api.posts)


class WorkerObservationTests(unittest.TestCase):
    def operational_fixture(self):
        fixture = test_operational.OpsTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        fixture.assertion()
        return fixture

    def strict_fixture(self):
        fixture = test_publication_lifecycle.PublicationLifecycleTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        return fixture

    def test_same_verdict_drift_during_worker_refresh_requeues(self):
        f = self.operational_fixture()
        original = f.api.request
        reads = 0

        def request(path, payload=None):
            nonlocal reads
            if '/check-runs?' in path:
                reads += 1
                if reads == 2:
                    f.api.checks.append({**f.api.checks[0], 'id': 20})
            return original(path, payload)

        with patch.object(f.api, 'request', request), self.assertRaises(PublicationObservationError) as exc:
            f.work(publish=True)
        report = failure('worker', exc.exception, remote_write_possible=True)
        self.assertEqual(report['reason'], 'publication_observation_changed')
        self.assertIs(report['publication_attempted'], False)
        self.assertEqual(f.j.get('d1')['state'], 'QUEUED')
        self.assertFalse(f.api.posts)

    def test_unavailable_worker_final_read_blocks_after_intent(self):
        f = self.operational_fixture()
        original = f.api.request

        def request(path, payload=None):
            if '/check-runs?' in path and f.j.get('d1')['state'] == 'PUBLISHING':
                raise OSError('unavailable fixture')
            return original(path, payload)

        with patch.object(f.api, 'request', request):
            result = f.work(publish=True)
        row = f.j.get('d1')
        self.assertEqual(row['state'], 'BLOCKED_BEFORE_PUBLICATION')
        self.assertIsNone(row['external_id'])
        self.assertEqual(result, json.loads(row['report']))
        self.assertIn('publication_observation_unavailable', result['reasons'])
        self.assertIs(result['publication_attempted'], False)
        self.assertFalse(f.api.posts)

    def test_custom_success_must_supply_observation_identity(self):
        f = self.operational_fixture()
        ordinary_report_gate = partial(gate, for_publication=False)
        with self.assertRaises(PublicationObservationError) as exc:
            f.work(publish=True, gate_fn=ordinary_report_gate)
        self.assertEqual(exc.exception.reason, 'publication_observation_identity_invalid')
        self.assertEqual(f.j.get('d1')['state'], 'QUEUED')
        self.assertFalse(f.api.posts)
        self.assertNotIn('observation_digest', f.work(publish=False))

    def test_strict_worker_checks_again_after_intent(self):
        f = self.strict_fixture()
        transition = f.journal.transition

        def commit(*args, **kwargs):
            transition(*args, **kwargs)
            if args[2] == 'PUBLISHING':
                # The highest run is still successful, with a different identity.
                f.api.checks.append({**f.api.checks[0], 'id': 20})

        with patch.object(f.journal, 'transition', commit):
            report = f.publish()
        row = f.journal.get(f.job['id'])
        self.assertEqual(row['state'], 'BLOCKED_BEFORE_PUBLICATION')
        self.assertIsNone(row['external_id'])
        self.assertEqual(report['reasons'], ['publication_observation_changed'])
        self.assertIs(report['publication_attempted'], False)
        self.assertFalse(f.posts)

    def test_expiry_is_checked_after_final_observation(self):
        f = self.operational_fixture()
        f.assertion(expires_at=test_operational.NOW + 1)
        clock = [test_operational.NOW]
        original = f.api.request

        def request(path, payload=None):
            if '/check-runs?' in path and f.j.get('d1')['state'] == 'PUBLISHING':
                clock[0] += 1
            return original(path, payload)

        with patch.object(f.api, 'request', request), patch('intent_merge.operational.time.time', lambda: clock[0]):
            result = work_once(f.j, f.api, f.policy, f.root, f.key.public_key(),
                               app_id=test_operational.APP, now=test_operational.NOW, publish=True)
        self.assertEqual(result['reasons'], ['evidence_expired_before_publication'])
        self.assertEqual(f.j.get('d1')['state'], 'BLOCKED_BEFORE_PUBLICATION')
        self.assertFalse(f.api.posts)

    def test_strict_cli_records_the_observation_digest_in_the_intent(self):
        f = self.strict_fixture()
        fixture = f.fixture
        trust, key = fixture.root / 'trust.json', fixture.root / 'verifier.pub'
        trust.write_text(json.dumps(fixture.trust))
        key.write_bytes(fixture.key.public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo))
        argv = ['itm-ops', 'worker', '--db', str(f.db), '--policy', str(ROOT / 'examples/github-policy.toml'),
                '--app-id', '77', '--installation', '42', '--app-key', 'unused.pem', '--publish',
                '--verifier-key', str(key), '--control-trust', str(trust),
                '--assertions', str(fixture.a), '--receipts', str(fixture.r)]
        stdout = io.StringIO()
        with patch('sys.argv', argv), patch.object(ops_cli, 'installation_client', return_value=f.api), \
                patch('intent_merge.operational.time.time', return_value=test_publication_lifecycle.NOW), \
                contextlib.redirect_stdout(stdout):
            ops_cli.main()
        result = json.loads(stdout.getvalue())
        row = f.journal.get(f.job['id'])
        self.assertEqual(result['decision'], 'PASS')
        self.assertEqual(row['state'], 'DONE')
        self.assertEqual(result['observation_digest'], json.loads(row['report'])['observation_digest'])
        self.assertEqual(json.loads(row['publication_intent'])['external_id'], f.posts[0]['external_id'])
        self.assertEqual(len(f.posts), 1)

    def test_recovery_accepts_intent_with_an_older_report_shape(self):
        f = self.strict_fixture()
        report = f.fixture.gate(now=test_publication_lifecycle.NOW)
        self.assertNotIn('observation_digest', report)
        intent = make_publication_intent(f.journal.claim(), report, publication_scope(f.api, 77, 42))
        f.journal.transition(f.job['id'], 'RUNNING', 'PUBLISHING', report=json.dumps(report),
                             publication_intent=json.dumps(intent), external_id=intent['external_id'])
        f.api.checks.append({**copy.deepcopy(intent), 'id': 41, 'app': {'id': 77}})
        f.reopen()
        self.assertEqual(f.reconcile(), {'state': 'DONE', 'check_id': 41})
        self.assertFalse(f.posts)


if __name__ == '__main__':
    unittest.main()
