import json
import shutil
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from threading import Barrier
from unittest import mock

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from intent_merge import registry_continuity as rc
from intent_merge.approval_registry import ApprovalRegistry, ChallengeRejected
from intent_merge.registry_continuity import (
    BEHIND_REFERENCE, DIVERGES_FROM_REFERENCE, INCONSISTENT, MATCHES_REFERENCE,
    PENDING_EXTENSION, REFERENCE_INVALID, REFERENCE_UNAVAILABLE, ContinuityRegistry,
    ContinuityRejected, TrustedReference, advance_reference, checkpoint_sha256,
    create_registry, designate_reference, public_key_of, sign_checkpoint, verify_continuity,
)

BINDING = {"head": "a" * 40, "base": "b" * 40, "spec": "c" * 64,
           "policy": "d" * 64, "harness": "e" * 64, "path_semantics": "segment-v2"}
KEYS = {"reviewer": "ed25519-public:" + "f" * 64}


KEEP = object()


class Fixture(unittest.TestCase):
    """Separates the four roles: registry owner, signer, reference owner, verifier."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.now = 100
        self.signer = Ed25519PrivateKey.generate()
        self.signer_pub = public_key_of(self.signer)
        self.path = self.dir / "registry.sqlite"
        self.boot = create_registry(self.path)
        self.registry = ContinuityRegistry(self.path, clock=lambda: self.now)
        self.ref = self.designate(self.boot["proposal"])

    def designate(self, body, signer=None, pub=KEEP):
        signed = sign_checkpoint(signer or self.signer, body)
        return designate_reference(registry_id=body["registry_id"], signer_public_key=self.signer_pub if pub is KEEP else pub,
                                   signed_checkpoint=signed, checkpoint_sha256=checkpoint_sha256(body))

    def step(self, result):
        """Signer signs the proposal; the reference owner explicitly advances."""
        self.ref = advance_reference(self.path, self.ref, sign_checkpoint(self.signer, result["proposal"]))
        return result

    def issue(self):
        return self.step(self.registry.issue(self.ref, BINDING, "agent", KEYS))["value"]

    def claim(self, challenge, **kw):
        args = dict(binding=BINDING, author="agent", keys=KEYS)
        args.update(kw)
        return self.registry.claim(self.ref, challenge["nonce"], **args)

    def sql(self, statement, *args, path=None):
        with closing(sqlite3.connect(path or self.path, isolation_level=None)) as db:
            db.execute(statement, args)

    def snapshot(self, name):
        target = self.dir / name
        shutil.copy(self.path, target)
        return target

    def rows(self, statement, *args):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute(statement, args).fetchall()

    def disposition(self, ref=KEEP, path=None):
        return verify_continuity(path or self.path, self.ref if ref is KEEP else ref)


class IdentityAndJournal(Fixture):  # 04-1 / T1
    def test_bootstrap_is_untrusted_until_designated(self):
        self.assertFalse(self.boot["trusted"])
        self.assertEqual(self.boot["proposal"]["sequence"], 0)
        self.assertEqual(self.disposition()["disposition"], MATCHES_REFERENCE)
        with self.assertRaises(ContinuityRejected) as c:
            self.registry.issue(None, BINDING, "agent", KEYS)
        self.assertEqual(c.exception.diagnostic["disposition"], REFERENCE_UNAVAILABLE)

    def test_lifecycle_chain_verifies(self):
        c = self.issue()
        self.now = 110
        r = self.step(self.claim(c))
        self.assertEqual(r["value"]["state"], "CONSUMED")
        d = self.disposition()
        self.assertEqual((d["disposition"], d["sequence"]), (MATCHES_REFERENCE, 2))
        c2 = self.issue()
        self.step(self.registry.revoke(self.ref, c2["nonce"]))
        self.assertEqual(self.disposition()["sequence"], 4)

    def test_every_state_changing_operation_is_journaled(self):
        c = self.issue()
        self.now = 101
        with self.assertRaisesRegex(ChallengeRejected, "unknown_challenge"):
            self.registry.claim(self.ref, "0" * 32, BINDING, "agent", KEYS)  # persists watermark
        d = self.disposition()
        self.assertEqual((d["disposition"], d["sequence"]), (PENDING_EXTENSION, 2))
        self.ref = advance_reference(self.path, self.ref, sign_checkpoint(self.signer, d["observed_checkpoint"]))
        self.step(self.registry.revoke(self.ref, "1" * 32))  # no-op revoke still moves watermark
        self.now = 500
        self.step(self.claim(c))  # expired
        self.step(self.registry.revoke(self.ref, c["nonce"]))
        kinds = self.rows("SELECT kind FROM journal ORDER BY seq")
        self.assertEqual(kinds, [("create",), ("issue",), ("claim_denied",), ("revoke_noop",),
                                 ("claim_expired",), ("revoke_noop",)])
        self.assertEqual(self.disposition()["disposition"], MATCHES_REFERENCE)

    def test_clock_rollback_persists_nothing(self):
        c = self.issue()
        self.now = 50
        before = self.rows("SELECT * FROM journal")
        with self.assertRaisesRegex(ChallengeRejected, "clock_rollback"):
            self.claim(c)
        self.assertEqual(self.rows("SELECT * FROM journal"), before)
        self.assertEqual(self.disposition()["disposition"], MATCHES_REFERENCE)

    def test_state_and_journal_are_atomic(self):  # C02
        challenge = self.issue()
        self.now += 1
        queries = ("SELECT * FROM journal ORDER BY seq", "SELECT * FROM challenges ORDER BY nonce",
                   "SELECT last_time FROM metadata")
        before = [self.rows(query) for query in queries]
        operations = {
            "issue": lambda: self.registry.issue(self.ref, BINDING, "agent", KEYS),
            "claim": lambda: self.claim(challenge),
            "revoke": lambda: self.registry.revoke(self.ref, challenge["nonce"]),
        }
        for name, operation in operations.items():
            with self.subTest(operation=name):
                with mock.patch.object(rc, "_append_journal", side_effect=sqlite3.OperationalError("injected")):
                    with self.assertRaisesRegex(sqlite3.OperationalError, "injected"):
                        operation()
                self.assertEqual([self.rows(query) for query in queries], before)
                self.assertEqual(self.disposition()["disposition"], MATCHES_REFERENCE)

    def test_state_digest_binds_reason_binding_and_timestamps(self):
        challenge = self.issue()
        self.now += 1
        self.step(self.registry.revoke(self.ref, challenge["nonce"]))
        new_binding = {**challenge["binding"], "spec": "0" * 64}
        statements = {
            "reason": ("UPDATE challenges SET reason=?", "different_reason"),
            "binding": ("UPDATE challenges SET body=?",
                        json.dumps({**challenge, "binding": new_binding}, sort_keys=True, separators=(",", ":"))),
            "changed_at": ("UPDATE challenges SET changed_at=?", self.now - 1),
            "expires_at": ("UPDATE challenges SET body=?",
                           json.dumps({**challenge, "expires_at": challenge["expires_at"] - 1},
                                      sort_keys=True, separators=(",", ":"))),
        }
        for field, (sql, value) in statements.items():
            with self.subTest(field=field):
                path = self.snapshot(field + ".sqlite")
                self.sql(sql, value, path=path)
                diagnostic = self.disposition(path=path)
                self.assertEqual((diagnostic["disposition"], diagnostic["reason"]),
                                 (INCONSISTENT, "state_digest_mismatch"))

    def test_tamper_detection(self):
        c = self.issue()
        cases = {
            "state_digest_mismatch": "UPDATE challenges SET state='REVOKED'",
            "journal_chain_invalid": "UPDATE journal SET entry_hash='%s' WHERE seq=1" % ("9" * 64),
            "journal_chain_invalid2": "UPDATE journal SET kind='revoke' WHERE seq=1",
            "state_invalid": "UPDATE challenges SET body='{}'",
            "watermark_mismatch": "UPDATE metadata SET last_time=last_time+1",
            "journal_sequence_invalid": "UPDATE journal SET seq=5 WHERE seq=1",
        }
        for label, statement in cases.items():
            with self.subTest(label):
                copy = self.snapshot(label + ".sqlite")
                self.sql(statement, path=copy)
                d = self.disposition(path=copy)
                self.assertEqual(d["disposition"], INCONSISTENT)
                self.assertEqual(d["reason"], label.rstrip("2"))
        copy = self.snapshot("deleted.sqlite")
        self.sql("DELETE FROM journal WHERE seq=1", path=copy)
        self.assertEqual(self.disposition(path=copy)["disposition"], INCONSISTENT)
        self.assertEqual(c["nonce"], self.rows("SELECT nonce FROM challenges")[0][0])

    def test_rewritten_consistent_history_is_not_a_cause_claim(self):
        # A fully rebuilt, self-consistent chain that differs at the referenced
        # sequence is reported only as a divergence, never as a named incident.
        other = self.dir / "other.sqlite"
        create_registry(other)
        d = verify_continuity(other, self.ref)
        self.assertEqual((d["disposition"], d["reason"]), (DIVERGES_FROM_REFERENCE, "registry_identity_differs"))
        self.assertNotIn("tamper", json.dumps(d).lower())
        self.assertNotIn("rollback", d["reason"])


class RestoreAndDivergence(Fixture):  # 04-2 / T2
    def test_restored_older_copy_is_behind_and_cannot_transition(self):
        c = self.issue()
        old = self.snapshot("old.sqlite")
        self.now = 110
        self.step(self.claim(c))
        shutil.copy(old, self.path)  # restore: challenge reads ISSUED again
        d = self.disposition()
        self.assertEqual((d["disposition"], d["reason"]), (BEHIND_REFERENCE, "sequence_below_reference"))
        with self.assertRaises(ContinuityRejected) as e:
            self.registry.claim(self.ref, c["nonce"], BINDING, "agent", KEYS)
        self.assertEqual(e.exception.diagnostic["disposition"], BEHIND_REFERENCE)
        self.assertEqual(self.rows("SELECT state FROM challenges"), [("ISSUED",)])  # nothing reactivated or changed

    def test_fork_at_same_sequence_diverges(self):
        fork = self.snapshot("fork.sqlite")  # copy of the genesis state
        self.issue()  # main line reaches sequence 1 and the reference follows it
        forked = ContinuityRegistry(fork, clock=lambda: 150)
        forked.issue(self.designate_genesis(), BINDING, "agent", KEYS)  # different sequence-1 entry
        d = verify_continuity(fork, self.ref)
        self.assertEqual((d["disposition"], d["reason"]),
                         (DIVERGES_FROM_REFERENCE, "journal_differs_at_reference_sequence"))

    def designate_genesis(self):
        return self.designate(self.boot["proposal"])

    def test_fresh_registry_at_same_path_differs(self):
        self.issue()
        self.path.unlink()
        create_registry(self.path)
        d = self.disposition()
        self.assertEqual((d["disposition"], d["reason"]), (DIVERGES_FROM_REFERENCE, "registry_identity_differs"))

    def test_truncated_tail_is_behind_or_inconsistent_never_matching(self):
        self.issue()
        self.issue()
        copy = self.snapshot("trunc.sqlite")
        self.sql("DELETE FROM journal WHERE seq=2", path=copy)
        self.assertNotEqual(self.disposition(path=copy)["disposition"], MATCHES_REFERENCE)

    def test_consumed_challenge_stays_consumed(self):
        c = self.issue()
        self.step(self.claim(c))
        self.now = 120
        with self.assertRaisesRegex(ChallengeRejected, "challenge_consumed"):
            self.claim(c)
        self.assertEqual(self.rows("SELECT state FROM challenges"), [("CONSUMED",)])


class DesignatedReferences(Fixture):  # 04-4 / T4, C11
    def test_designation_owns_signed_checkpoint_and_returns_detached_projection(self):
        body = self.boot["proposal"]
        signed = sign_checkpoint(self.signer, body)
        expected = sign_checkpoint(self.signer, body)
        reference = designate_reference(registry_id=body["registry_id"], signer_public_key=self.signer_pub,
                                        signed_checkpoint=signed, checkpoint_sha256=checkpoint_sha256(body))
        signed["body"]["sequence"] += 1
        signed["signature"] = "0" * 128
        projected = reference.signed_checkpoint
        projected["body"]["last_time"] = 0
        projected.clear()
        self.assertEqual(reference.signed_checkpoint, expected)
        self.assertEqual(self.disposition(reference)["disposition"], MATCHES_REFERENCE)

    def test_unsigned_or_wrong_signer_is_invalid(self):
        wrong = Ed25519PrivateKey.generate()
        body = self.boot["proposal"]
        with self.assertRaisesRegex(ValueError, "signature_invalid"):
            self.designate(body, signer=wrong)
        forged = TrustedReference(body["registry_id"], self.signer_pub,
                                  {"body": body, "signature": "0" * 128}, checkpoint_sha256(body))
        d = self.disposition(forged)
        self.assertEqual((d["disposition"], d["reason"]), (REFERENCE_INVALID, "signature_invalid"))

    def test_valid_signature_is_not_exact_identity(self):
        c = self.issue()
        older = sign_checkpoint(self.signer, self.boot["proposal"])  # genuinely signed, not the selected one
        stale = TrustedReference(self.ref.registry_id, self.signer_pub, older, self.ref.checkpoint_sha256)
        d = self.disposition(stale)
        self.assertEqual((d["disposition"], d["reason"]), (REFERENCE_INVALID, "checkpoint_pin_mismatch"))
        with self.assertRaises(ContinuityRejected):
            self.registry.claim(stale, c["nonce"], BINDING, "agent", KEYS)

    def test_reference_registry_must_match_signed_body(self):
        other = self.dir / "o.sqlite"
        boot = create_registry(other)
        mixed = TrustedReference("0" * 32, self.signer_pub, sign_checkpoint(self.signer, boot["proposal"]),
                                 checkpoint_sha256(boot["proposal"]))
        self.assertEqual(self.disposition(mixed)["reason"], "reference_registry_differs")

    def test_private_or_malformed_material_is_rejected(self):
        body = self.boot["proposal"]
        priv = self.signer.private_bytes_raw().hex()
        for key in (priv, "ed25519-private:" + priv, "", None):
            with self.assertRaises(ValueError):
                self.designate(body, pub=key)
        self.assertEqual(self.disposition(object())["disposition"], REFERENCE_INVALID)

    def test_missing_reference_never_disables_continuity(self):
        before = self.rows("SELECT * FROM journal")
        for call in (lambda: self.registry.issue(None, BINDING, "agent", KEYS),
                     lambda: self.registry.claim(None, "0" * 32, BINDING, "agent", KEYS),
                     lambda: self.registry.revoke(None, "0" * 32)):
            with self.assertRaises(ContinuityRejected) as e:
                call()
            self.assertEqual(e.exception.diagnostic["disposition"], REFERENCE_UNAVAILABLE)
        self.assertEqual(self.rows("SELECT * FROM journal"), before)

    def test_reference_is_never_derived_from_database(self):
        # Replace the database wholesale with a self-consistent one: the old
        # designation still rules; the new database cannot present its own trust.
        replacement = self.dir / "replacement.sqlite"
        create_registry(replacement)
        shutil.copy(replacement, self.path)
        self.assertEqual(self.disposition()["disposition"], DIVERGES_FROM_REFERENCE)
        for result in (self.disposition(), self.boot):
            text = json.dumps(result)
            self.assertNotIn(self.signer.private_bytes_raw().hex(), text)

    def test_results_carry_only_implementation_controlled_classification(self):
        d = self.disposition()
        self.assertEqual((d["custody"], d["current_authorization"], d["merge_authority"],
                          d["organizational_authority_verified"], d["production_ready"]),
                         ("synthetic_local", False, False, False, False))
        r = self.registry.issue(self.ref, BINDING, "agent", KEYS)
        self.assertFalse(r["proposal_trusted"])
        self.assertTrue(r["advancement_required"])
        self.assertEqual(r["continuity_scope"], "verifier_designated_reference_only")


class AdvancementLifecycle(Fixture):  # C05, C08
    def test_advancement_owns_signed_checkpoint_and_returns_detached_projection(self):
        proposal = self.registry.issue(self.ref, BINDING, "agent", KEYS)["proposal"]
        signed = sign_checkpoint(self.signer, proposal)
        expected = sign_checkpoint(self.signer, proposal)
        advanced = advance_reference(self.path, self.ref, signed)
        signed["body"]["sequence"] += 1
        signed["signature"] = "0" * 128
        projected = advanced.signed_checkpoint
        projected["body"]["last_time"] = -1
        projected.clear()
        self.assertEqual(advanced.signed_checkpoint, expected)
        self.assertEqual(advanced.checkpoint_sha256, checkpoint_sha256(proposal))
        self.assertEqual(self.disposition(advanced)["disposition"], MATCHES_REFERENCE)

    def test_dispositions(self):
        self.assertEqual(self.disposition()["disposition"], MATCHES_REFERENCE)
        r = self.registry.issue(self.ref, BINDING, "agent", KEYS)
        d = self.disposition()
        self.assertEqual((d["disposition"], d["reason"]), (PENDING_EXTENSION, "extension_unconfirmed"))
        self.assertEqual(d["observed_checkpoint"], r["proposal"])

    def test_consistent_extension_is_not_authorized_to_advance(self):
        self.registry.issue(self.ref, BINDING, "agent", KEYS)
        before = self.rows("SELECT * FROM journal")
        with self.assertRaises(ContinuityRejected) as e:
            self.registry.issue(self.ref, BINDING, "agent", KEYS)
        self.assertEqual(e.exception.diagnostic["disposition"], PENDING_EXTENSION)
        self.assertEqual(self.rows("SELECT * FROM journal"), before)

    def test_interrupted_advancement_recovers_without_reactivation(self):
        c = self.registry.issue(self.ref, BINDING, "agent", KEYS)["value"]
        # process "dies" here: nothing was signed or stored. Restart with the same pin.
        restarted = ContinuityRegistry(self.path, clock=lambda: self.now)
        d = restarted.verify(self.ref)
        self.assertEqual(d["disposition"], PENDING_EXTENSION)
        self.ref = advance_reference(self.path, self.ref, sign_checkpoint(self.signer, d["observed_checkpoint"]))
        self.now = 130
        self.assertEqual(restarted.claim(self.ref, c["nonce"], BINDING, "agent", KEYS)["value"]["state"], "CONSUMED")
        d = restarted.verify(self.ref)
        self.assertEqual(d["disposition"], PENDING_EXTENSION)
        self.ref = advance_reference(self.path, self.ref, sign_checkpoint(self.signer, d["observed_checkpoint"]))
        with self.assertRaisesRegex(ChallengeRejected, "challenge_consumed"):
            restarted.claim(self.ref, c["nonce"], BINDING, "agent", KEYS)

    def test_restart_after_signing_requires_adoption_and_preserves_consumption(self):
        challenge = self.issue()
        held = self.ref
        claimed = self.claim(challenge)
        signed = sign_checkpoint(self.signer, claimed["proposal"])
        restarted = ContinuityRegistry(self.path, clock=lambda: self.now)
        pending = restarted.verify(held)
        self.assertEqual(pending["disposition"], PENDING_EXTENSION)
        self.assertEqual(pending["observed_checkpoint"], signed["body"])
        with self.assertRaises(ContinuityRejected) as refused:
            restarted.claim(held, challenge["nonce"], BINDING, "agent", KEYS)
        self.assertEqual(refused.exception.diagnostic, pending)
        self.assertEqual(restarted.verify(held), pending)

        adopted = advance_reference(self.path, held, signed)
        self.assertEqual(restarted.verify(adopted)["disposition"], MATCHES_REFERENCE)
        with self.assertRaisesRegex(ChallengeRejected, "challenge_consumed"):
            restarted.claim(adopted, challenge["nonce"], BINDING, "agent", KEYS)
        denial = restarted.verify(adopted)
        self.assertEqual(denial["disposition"], PENDING_EXTENSION)
        observed = denial["observed_checkpoint"]
        self.assertEqual(observed["last_time"], signed["body"]["last_time"])
        self.assertEqual(observed["state_digest"], signed["body"]["state_digest"])
        self.assertEqual(observed["sequence"], signed["body"]["sequence"] + 1)
        self.assertEqual(self.rows("SELECT kind FROM journal WHERE seq=?", observed["sequence"]), [("claim_denied",)])
        self.assertEqual(self.rows("SELECT state FROM challenges"), [("CONSUMED",)])

    def test_reference_ahead_of_database_is_not_recoverable_by_registry(self):
        old = self.snapshot("old.sqlite")
        self.step(self.registry.issue(self.ref, BINDING, "agent", KEYS))
        shutil.copy(old, self.path)
        self.assertEqual(self.disposition()["disposition"], BEHIND_REFERENCE)
        with self.assertRaises(ContinuityRejected):
            advance_reference(self.path, self.ref, sign_checkpoint(self.signer, self.boot["proposal"]))

    def test_advance_requires_designated_signer_and_exact_observed_state(self):
        r = self.registry.issue(self.ref, BINDING, "agent", KEYS)
        with self.assertRaisesRegex(ValueError, "signature invalid"):
            advance_reference(self.path, self.ref, sign_checkpoint(Ed25519PrivateKey.generate(), r["proposal"]))
        wrong = {**r["proposal"], "sequence": 9}
        with self.assertRaisesRegex(ValueError, "observed state"):
            advance_reference(self.path, self.ref, sign_checkpoint(self.signer, wrong))
        with self.assertRaises(ContinuityRejected):  # inconsistent state is never promoted
            self.sql("UPDATE challenges SET state='REVOKED'")
            advance_reference(self.path, self.ref, sign_checkpoint(self.signer, r["proposal"]))

    def test_no_advancement_when_already_matching(self):
        with self.assertRaises(ContinuityRejected) as e:
            advance_reference(self.path, self.ref, sign_checkpoint(self.signer, self.boot["proposal"]))
        self.assertEqual(e.exception.diagnostic["reason"], "nothing_to_advance")

    def test_precedence(self):
        # reference problems outrank database problems; internal inconsistency outranks relation to the reference.
        self.sql("UPDATE journal SET kind='x' WHERE seq=0")
        self.assertEqual(self.disposition()["disposition"], INCONSISTENT)
        self.assertEqual(self.disposition(None)["disposition"], REFERENCE_UNAVAILABLE)
        bad = TrustedReference("x", "y", {}, "z")
        self.assertEqual(self.disposition(bad)["disposition"], REFERENCE_INVALID)


class TransactionBoundary(Fixture):  # C10
    def test_concurrent_claims_single_use_under_reference_gate(self):
        c = self.issue()
        barrier = Barrier(2)

        def attempt(_):
            reg = ContinuityRegistry(self.path, clock=lambda: 105)
            barrier.wait()
            try:
                reg.claim(self.ref, c["nonce"], BINDING, "agent", KEYS)
                return "ok"
            except ContinuityRejected as e:
                return e.diagnostic["disposition"]
            except ChallengeRejected as e:
                return str(e)

        with ThreadPoolExecutor(2) as pool:
            outcomes = sorted(pool.map(attempt, range(2)))
        self.assertEqual(outcomes, [PENDING_EXTENSION, "ok"])
        self.assertEqual(self.rows("SELECT state FROM challenges"), [("CONSUMED",)])

    def test_check_is_not_cached_from_open(self):
        c = self.issue()
        reg = ContinuityRegistry(self.path, clock=lambda: 105)  # opened while matching
        self.sql("UPDATE challenges SET state='REVOKED'")  # changed after open
        with self.assertRaises(ContinuityRejected) as e:
            reg.claim(self.ref, c["nonce"], BINDING, "agent", KEYS)
        self.assertEqual(e.exception.diagnostic["disposition"], INCONSISTENT)


class Compatibility(Fixture):  # 04-5 / T5, C01
    def test_profiles_do_not_open_each_other(self):
        v1 = self.dir / "v1.sqlite"
        ApprovalRegistry(v1, create=True)
        with self.assertRaisesRegex(ValueError, "unsupported approval registry schema"):
            ContinuityRegistry(v1)
        with self.assertRaisesRegex(ValueError, "unsupported approval registry schema"):
            ApprovalRegistry(self.path)
        d = verify_continuity(v1, self.ref)
        self.assertEqual((d["disposition"], d["reason"]), (INCONSISTENT, "schema_unsupported"))

    def test_v1_database_is_never_migrated_by_v2(self):
        v1 = self.dir / "v1.sqlite"
        ApprovalRegistry(v1, create=True)
        before = v1.read_bytes()
        with self.assertRaises(ValueError):
            ContinuityRegistry(v1)
        verify_continuity(v1, self.ref)
        self.assertEqual(v1.read_bytes(), before)

    def test_no_silent_database_reset_and_regular_file_only(self):
        with self.assertRaises(FileExistsError):
            create_registry(self.path)
        link = self.dir / "link.sqlite"
        link.symlink_to(self.path)
        with self.assertRaises(ValueError):
            ContinuityRegistry(link)
        with self.assertRaises(ValueError):
            verify_continuity(self.dir / "absent.sqlite", self.ref)

    def test_challenge_semantics_match_v1(self):
        c = self.issue()
        self.assertEqual(self.step(self.claim(c, author="other"))["value"]["reason"], "author_mismatch")
        c = self.issue()
        self.now = 100 + 300
        self.assertEqual(self.step(self.claim(c))["value"]["state"], "EXPIRED")
        c = self.issue()
        self.assertEqual(self.step(self.claim(c, keys={}))["value"]["reason"], "trust_mismatch")


class ClaimsBoundary(Fixture):  # 04-6 / T6
    def test_documentation_states_residual_limits(self):
        text = Path(rc.__file__).read_text() + Path(__file__).parents[1].joinpath(
            "docs/adr/0006-registry-continuity.md").read_text()
        for phrase in ("F-06", "caller-supplied clock", "forward", "reference", "Increment 04B"):
            self.assertIn(phrase, text)

    def test_no_time_witness_in_this_increment(self):
        self.assertFalse(any("witness" in name.lower() or "skew" in name.lower() for name in dir(rc)))


if __name__ == "__main__":
    unittest.main()
