import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from intent_merge.approval_registry import ApprovalRegistry, ChallengeRejected, trust_digest
from intent_merge.approvals import decision_context, sign_approval
from intent_merge.core import digest, load_config
from intent_merge.local_approval import evaluate_request, issue_request

ROOT = Path(__file__).resolve().parents[1]


class LocalApprovalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.now = 100
        self.registry = ApprovalRegistry(self.root / "challenges.sqlite", create=True,
                                         clock=lambda: self.now)
        self.spec = load_config(ROOT / "examples/spec.toml")
        self.policy = load_config(ROOT / "examples/policy.toml")
        self.binding = {
            "head": "a" * 40,
            "base": "b" * 40,
            "spec": digest(self.spec),
            "policy": digest(self.policy),
            "harness": "c" * 64,
            "path_semantics": "segment-v2",
        }
        self.signers = {actor: Ed25519PrivateKey.generate()
                        for actor in ("reviewer", "security", "agent")}
        self.keys = {actor: self.public_key(key) for actor, key in self.signers.items()}
        self.checks = dict.fromkeys(self.policy["required_checks"], True)

    @staticmethod
    def public_key(key):
        return "ed25519-public:" + key.public_key().public_bytes_raw().hex()

    def issue(self, **overrides):
        return issue_request(self.registry, **{
            "binding": self.binding, "author": "agent", "trusted_public_keys": self.keys,
            **overrides,
        })

    def sign(self, request, actor, *, role=None, key=None, **overrides):
        request = {**request, **overrides}
        return sign_approval(
            actor, role or self.policy["approvers"][actor], request["author"],
            request["binding"], decision_context(request["nonce"], request["issued_at"]),
            self.signers[actor] if key is None else key,
            issued_at=request["issued_at"], expires_at=request["expires_at"],
        )

    def evaluate(self, request, envelopes, **overrides):
        return evaluate_request(self.spec, self.policy, **{
            "registry": self.registry,
            "nonce": request["nonce"],
            "binding": self.binding,
            "trusted_public_keys": self.keys,
            "author": "agent",
            "approvals": envelopes,
            "paths": ["app/payments.py"],
            "checks": self.checks,
            "termination": "passed",
            "current_head": self.binding["head"],
            "current_base": self.binding["base"],
            "eval_binding": self.binding,
            **overrides,
        })

    def registry_states(self):
        with closing(sqlite3.connect(self.registry.path.as_uri() + "?mode=ro", uri=True)) as db:
            return {nonce: (state, reason) for nonce, state, reason in db.execute(
                "SELECT nonce, state, reason FROM challenges"
            )}

    def test_t1_separate_fixture_issuance_and_public_verification(self):
        request = self.issue()
        envelopes = [self.sign(request, actor) for actor in ("reviewer", "security")]
        decision = self.evaluate(request, envelopes)["policy_decision"]
        self.assertTrue(decision["authorized"])
        self.assertEqual(decision["verified_roles"], ["engineering", "security"])

    def test_t1_designated_trust_required_and_public_only(self):
        request = self.issue()
        envelopes = [self.sign(request, actor) for actor in ("reviewer", "security")]
        invalid = (None, {}, [], {"reviewer": "malformed"},
                   {**self.keys, "reviewer": "ed25519-private:" + "0" * 64},
                   {**self.keys, "reviewer": self.signers["reviewer"]})
        for trust in invalid:
            with self.subTest(trust=trust):
                with self.assertRaisesRegex(ValueError, "trust"):
                    self.evaluate(request, envelopes, trusted_public_keys=trust)
                self.assertEqual(self.registry_states(), {request["nonce"]: ("ISSUED", None)})
            with self.subTest(issue_trust=trust), self.assertRaisesRegex(ValueError, "trust"):
                self.issue(trusted_public_keys=trust)
        self.assertTrue(self.evaluate(request, envelopes)["policy_decision"]["authorized"])

    def test_t1_unregistered_keys_and_unassigned_roles_cannot_count(self):
        for case in ("unregistered key", "unassigned role", "missing actor"):
            with self.subTest(case=case):
                keys = self.keys.copy()
                if case == "missing actor":
                    del keys["security"]
                request = self.issue(trusted_public_keys=keys)
                envelope = self.sign(
                    request, "security",
                    role="engineering" if case == "unassigned role" else None,
                    key=Ed25519PrivateKey.generate() if case == "unregistered key" else None,
                )
                outcome = self.evaluate(request, [self.sign(request, "reviewer"), envelope],
                                        trusted_public_keys=keys)["policy_decision"]
                self.assertFalse(outcome["authorized"])
                self.assertIn("missing_approval:security", outcome["reasons"])

    def test_t2_approval_scope_required(self):
        cases = ("missing", "self", "shared", "binding", "author", "nonce", "audience", "expired")
        for case in cases:
            with self.subTest(case=case):
                keys = self.keys.copy()
                if case == "shared":
                    keys["security"] = keys["reviewer"]
                author = "reviewer" if case == "self" else "agent"
                request = self.issue(trusted_public_keys=keys, author=author)
                nonce = request["nonce"]
                self.assertEqual(request["trust_digest"], trust_digest(keys))
                self.assertEqual(self.registry_states()[nonce], ("ISSUED", None))
                reviewer = self.sign(request, "reviewer")
                security = self.sign(request, "security")
                if case == "shared":
                    security = self.sign(request, "security", key=self.signers["reviewer"])
                elif case == "binding":
                    security = self.sign(request, "security", binding={**self.binding, "head": "d" * 40})
                elif case == "author":
                    security = self.sign(request, "security", author="different-author")
                elif case == "nonce":
                    security = self.sign(request, "security", nonce="e" * 32)
                elif case == "audience":
                    security = {**security, "audience": "another-fixture"}
                elif case == "expired":
                    security = self.sign(request, "security", expires_at=self.now + 1)
                    self.now += 1
                envelopes = [reviewer] if case == "missing" else [reviewer, security]
                result = self.evaluate(request, envelopes, trusted_public_keys=keys, author=author)
                self.assertEqual(result["claim"], {
                    "context": decision_context(nonce, self.now), "state": "CONSUMED", "reason": None,
                })
                self.assertEqual(self.registry_states()[nonce], ("CONSUMED", None))
                self.assertFalse(result["policy_decision"]["authorized"])
                expected = {
                    "self": ["missing_approval:engineering"],
                    "shared": ["missing_approval:engineering", "missing_approval:security"],
                }
                self.assertEqual(result["policy_decision"]["reasons"],
                                 expected.get(case, ["missing_approval:security"]))

    def test_t2_collision_checks_use_only_configured_approvers_and_registered_author(self):
        cases = (
            ("author collision", {**self.keys, "agent": self.keys["reviewer"]},
             ["missing_approval:engineering"]),
            ("outside policy collision", {**self.keys, "observer": self.keys["reviewer"]}, []),
            ("author key omitted", {actor: self.keys[actor] for actor in ("reviewer", "security")}, []),
        )
        for case, keys, reasons in cases:
            with self.subTest(case=case):
                request = self.issue(trusted_public_keys=keys)
                nonce = request["nonce"]
                self.assertEqual(request["trust_digest"], trust_digest(keys))
                self.assertEqual(self.registry_states()[nonce], ("ISSUED", None))
                envelopes = [self.sign(request, actor) for actor in ("reviewer", "security")]
                result = self.evaluate(request, envelopes, trusted_public_keys=keys)
                self.assertEqual(result["claim"], {
                    "context": decision_context(nonce, self.now), "state": "CONSUMED", "reason": None,
                })
                self.assertEqual(result["policy_decision"]["authorized"], not reasons)
                self.assertEqual(result["policy_decision"]["reasons"], reasons)
                with self.assertRaisesRegex(ChallengeRejected, "^challenge_consumed$"):
                    self.evaluate(request, envelopes, trusted_public_keys=keys)
                self.assertEqual(self.registry_states()[nonce], ("CONSUMED", None))

    def test_t2_malformed_inputs_leave_challenge_issued(self):
        request = self.issue()
        envelopes = [self.sign(request, actor) for actor in ("reviewer", "security")]
        issued = {request["nonce"]: ("ISSUED", None)}
        cases = (
            ("binding", {}), ("author", " agent"), ("author", "\ud800"),
            ("approvals", None),
            ("paths", None), ("paths", "app/payments.py"), ("paths", [7]),
            ("paths", ["/app/payments.py"]), ("paths", ["app/../payments.py"]),
            ("checks", None), ("checks", {"scope": 1}), ("checks", {7: True}),
            ("checks", {" ": True}),
            ("termination", None), ("termination", " "),
            ("current_head", None), ("current_head", "A" * 40),
            ("current_base", "b" * 39), ("current_base", "z" * 40),
            ("eval_binding", []), ("eval_binding", {"head": self.binding["head"]}),
        )
        self.assertEqual(self.registry_states(), issued)
        with patch.object(self.registry, "claim", wraps=self.registry.claim) as claim:
            for field, value in cases:
                with self.subTest(field=field, value=value):
                    with self.assertRaisesRegex(ValueError, field):
                        self.evaluate(request, envelopes, **{field: value})
                    self.assertEqual(self.registry_states(), issued)
            claim.assert_not_called()
        self.assertTrue(self.evaluate(request, envelopes)["policy_decision"]["authorized"])
        self.assertEqual(self.registry_states(), {request["nonce"]: ("CONSUMED", None)})

    def test_t2_valid_inputs_can_produce_semantic_denials_after_claim(self):
        cases = (
            ({"paths": []}, "empty_change"),
            ({"paths": ["tests/test_payments.py"]}, "protected_path"),
            ({"checks": {}}, "check_failed:scope"),
            ({"termination": "iteration_budget"}, "not_converged"),
            ({"current_head": "d" * 40}, "stale_head"),
            ({"current_base": "d" * 40}, "stale_base"),
            ({"eval_binding": None}, "stale_evaluation"),
            ({"eval_binding": {**self.binding, "head": "d" * 40}}, "stale_evaluation"),
        )
        for inputs, reason in cases:
            with self.subTest(inputs=inputs):
                request = self.issue()
                envelopes = [self.sign(request, actor) for actor in ("reviewer", "security")]
                result = self.evaluate(request, envelopes, **inputs)
                self.assertIsNone(result["claim"]["reason"])
                self.assertEqual(result["claim"]["state"], "CONSUMED")
                self.assertFalse(result["policy_decision"]["authorized"])
                self.assertIn(reason, result["policy_decision"]["reasons"])
                self.assertEqual(self.registry_states()[request["nonce"]], ("CONSUMED", None))

    def test_t2_invalid_configuration_remains_a_post_claim_policy_denial(self):
        for field in ("spec", "policy"):
            with self.subTest(field=field), patch.object(self, field, {}):
                request = self.issue()
                result = self.evaluate(request, [])
                self.assertEqual(result["claim"]["state"], "CONSUMED")
                self.assertEqual(result["policy_decision"], {
                    "status": "INVALID_CONFIGURATION", "authorized": False, "risk": "unknown",
                    "required_roles": [], "verified_roles": [],
                    "reasons": ["invalid_configuration:invalid_scope_or_policy"],
                })
                self.assertEqual(self.registry_states()[request["nonce"]], ("CONSUMED", None))

    def test_t2_unexpected_policy_error_leaves_claim_consumed(self):
        request = self.issue()

        def fail_after_claim(*args, **kwargs):
            self.assertEqual(self.registry_states(), {request["nonce"]: ("CONSUMED", None)})
            raise RuntimeError("evaluation failed")

        with patch("intent_merge.local_approval.evaluate_policy",
                   side_effect=fail_after_claim) as evaluate_policy:
            with self.assertRaisesRegex(RuntimeError, "^evaluation failed$"):
                self.evaluate(request, [])
            self.assertEqual(self.registry_states(), {request["nonce"]: ("CONSUMED", None)})
            with self.assertRaisesRegex(ChallengeRejected, "^challenge_consumed$"):
                self.evaluate(request, [])
            evaluate_policy.assert_called_once()

    def test_t2_failed_claim_receipts_skip_policy_and_persist_outcome(self):
        cases = (
            ({"binding": {**self.binding, "head": "d" * 40}}, "REJECTED", "binding_mismatch"),
            ({"author": "other-author"}, "REJECTED", "author_mismatch"),
            ({}, "EXPIRED", "expired"),
        )
        for inputs, state, reason in cases:
            with self.subTest(reason=reason), patch("intent_merge.local_approval.evaluate_policy") as policy:
                request = self.issue()
                nonce = request["nonce"]
                self.assertEqual(self.registry_states()[nonce], ("ISSUED", None))
                if state == "EXPIRED":
                    self.now = request["expires_at"]
                result = self.evaluate(request, [], **inputs)
                self.assertEqual(result["claim"], {
                    "context": decision_context(nonce, self.now), "state": state, "reason": reason,
                })
                self.assertIsNone(result["policy_decision"])
                self.assertEqual(self.registry_states()[nonce], (state, reason))
                with self.assertRaisesRegex(ChallengeRejected, f"^challenge_{state.lower()}$"):
                    self.evaluate(request, [])
                policy.assert_not_called()

    def test_t2_unknown_and_invalid_nonces_raise_without_policy_or_new_state(self):
        request = self.issue()
        issued = {request["nonce"]: ("ISSUED", None)}
        replacement = "1" if request["nonce"][0] == "0" else "0"
        unknown = replacement + request["nonce"][1:]
        for nonce, reason in ((unknown, "unknown_challenge"), ("not-a-nonce", "invalid_nonce")):
            with self.subTest(reason=reason), patch("intent_merge.local_approval.evaluate_policy") as policy:
                self.assertEqual(self.registry_states(), issued)
                with self.assertRaisesRegex(ChallengeRejected, f"^{reason}$"):
                    self.evaluate(request, [], nonce=nonce)
                self.assertEqual(self.registry_states(), issued)
                policy.assert_not_called()

    def test_t2_changed_trust_denies_and_consumed_requests_need_fresh_nonce(self):
        request = self.issue()
        envelopes = [self.sign(request, actor) for actor in ("reviewer", "security")]
        # Even a collision outside policy changes the snapshot bound at issue.
        changed = {**self.keys, "observer": self.keys["reviewer"]}
        with patch("intent_merge.local_approval.evaluate_policy") as evaluate_policy:
            declined = self.evaluate(request, envelopes, trusted_public_keys=changed)
            self.assertEqual(declined["claim"]["state"], "REJECTED")
            self.assertEqual(declined["claim"]["reason"], "trust_mismatch")
            self.assertIsNone(declined["policy_decision"])
            self.assertEqual(self.registry_states()[request["nonce"]], ("REJECTED", "trust_mismatch"))
            with self.assertRaisesRegex(ChallengeRejected, "^challenge_rejected$"):
                self.evaluate(request, envelopes)
            evaluate_policy.assert_not_called()

        request = self.issue()
        envelopes = [self.sign(request, actor) for actor in ("reviewer", "security")]
        declined = self.evaluate(request, envelopes, checks={**self.checks, "scope": False})
        self.assertIn("check_failed:scope", declined["policy_decision"]["reasons"])
        self.assertFalse(declined["policy_decision"]["authorized"])
        with self.assertRaisesRegex(ChallengeRejected, "challenge_consumed"):
            self.evaluate(request, envelopes)

    def test_t3_result_has_only_diagnostic_purpose_and_public_references(self):
        with self.assertRaisesRegex(TypeError, "unexpected keyword argument"):
            self.evaluate(self.issue(), [], custody="verified")
        for approved in (True, False):
            with self.subTest(approved=approved):
                request = self.issue()
                envelopes = [self.sign(request, actor) for actor in ("reviewer", "security")]
                outcome = self.evaluate(request, envelopes if approved else [])
                self.assertEqual(outcome["policy_decision"]["authorized"], approved)
                self.assertEqual(outcome["custody"], "synthetic_local")
                self.assertEqual(outcome["binding"], self.binding)
                self.assertEqual(outcome["author"], request["author"])
                self.assertEqual(outcome["claim"]["context"]["nonce"], request["nonce"])
                self.assertEqual(outcome["public_trust_digest"], trust_digest(self.keys))
                for field in ("current_authorization", "organizational_authority_verified",
                              "merge_authority", "production_ready"):
                    self.assertIs(outcome[field], False)
                encoded = json.dumps(outcome)
                self.assertNotIn(str(self.root), encoded)
                for signer in self.signers.values():
                    self.assertNotIn(signer.private_bytes_raw().hex(), encoded)
                self.assertEqual({p.name for p in self.root.iterdir()}, {"challenges.sqlite"})

    def test_t4_other_requests_and_other_evidence_do_not_supply_roles(self):
        request = self.issue()
        other_request = self.issue()
        legacy_path = ROOT / "examples/amgb-v1/bundles/happy/evidence/ledger.jsonl"
        legacy_approvals = next(
            event["payload"]["approvals"]
            for event in map(json.loads, legacy_path.read_text().splitlines())
            if event["kind"] == "approvals"
        )
        unrelated_evidence = [
            {"control": "verification", "head": self.binding["head"], "passed": True},
            {"trust_profile": "synthetic-historical-v1", "merged": True},
            {"purpose": "finding_disposition", "action": "accept", "actor": "security"},
        ]
        approvals = [self.sign(request, "reviewer"), self.sign(other_request, "security"),
                     *legacy_approvals, *unrelated_evidence]
        decision = self.evaluate(request, approvals)["policy_decision"]
        self.assertEqual(decision["verified_roles"], ["engineering"])
        self.assertFalse(decision["authorized"])
        self.assertIn("missing_approval:security", decision["reasons"])
