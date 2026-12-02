"""Opt-in challenge registry with verifier-designated continuity (ADR 0006).

Experimental, local and synthetic. Profile ``itm-local-challenge-registry-v2``
extends the v1 challenge semantics with a registry identity, an append-only
hash-chained journal and checkpoints. Continuity is judged only against a
reference the *verifier* designates. Nothing here establishes trusted time,
independent custody, durable revocation, global serialization across copies,
atomicity with external storage or a Git merge, or merge authority.

Roles (all outside this module's trust except as named):

* registry state owner: the SQLite file and ``ContinuityRegistry``.
* fixture checkpoint signer: holds the private key, calls ``sign_checkpoint``.
* trusted-reference owner: builds and advances ``TrustedReference`` values.
* continuity verifier: ``verify_continuity`` and the in-transaction gate.

Time is the v1 caller-supplied clock and watermark. Signed time observations
and forward-skew protection are deferred (04-3 / T3, Increment 04B).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import sqlite3
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

from .approval_registry import PROFILE as CHALLENGE_PROFILE
from .approval_registry import ChallengeRejected, claim_reason, trust_digest, valid_challenge
from .approvals import MAX_TTL, decision_context, valid_binding

PROFILE_V2 = "itm-local-challenge-registry-v2"
CHECKPOINT_DOMAIN = b"ITM-REGISTRY-CHECKPOINT-V1\0"
SCHEMA_VERSION = 2
GENESIS_PREV = "0" * 64
_STATES = {"ISSUED", "CONSUMED", "REJECTED", "EXPIRED", "REVOKED"}
_BODY_FIELDS = {"profile", "registry_id", "sequence", "journal_head", "state_digest", "last_time"}
_KEY_RE = re.compile(r"ed25519-public:[0-9a-f]{64}")

# Dispositions, in diagnostic precedence order (C12). Each describes an
# observed relation between local state and the designated reference, never
# a conclusion about how that relation arose.
REFERENCE_UNAVAILABLE = "REFERENCE_UNAVAILABLE"
REFERENCE_INVALID = "REFERENCE_INVALID"
INCONSISTENT = "INCONSISTENT"
DIVERGES_FROM_REFERENCE = "DIVERGES_FROM_REFERENCE"
BEHIND_REFERENCE = "BEHIND_REFERENCE"
PENDING_EXTENSION = "PENDING_EXTENSION"
MATCHES_REFERENCE = "MATCHES_REFERENCE"


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def _sha(value):
    return hashlib.sha256(_json(value).encode()).hexdigest()


def _hex(value, n):
    return isinstance(value, str) and len(value) == n and all(c in "0123456789abcdef" for c in value)


def _name(value):
    return isinstance(value, str) and 0 < len(value) <= 100 and value.strip() == value


class ContinuityRejected(ValueError):
    """A transition or advancement was refused before any mutation."""

    def __init__(self, diagnostic):
        super().__init__(f"{diagnostic['disposition']}:{diagnostic['reason']}")
        self.diagnostic = diagnostic


# ---------------------------------------------------------------- checkpoints

def valid_checkpoint_body(body):
    return (
        isinstance(body, dict) and set(body) == _BODY_FIELDS
        and isinstance(body["profile"], str) and body["profile"] == PROFILE_V2
        and _hex(body["registry_id"], 32) and type(body["sequence"]) is int and body["sequence"] >= 0
        and _hex(body["journal_head"], 64) and _hex(body["state_digest"], 64)
        and type(body["last_time"]) is int and body["last_time"] >= -1
    )


def checkpoint_sha256(body):
    """Identity of an exact checkpoint body (what a verifier designates)."""
    if not valid_checkpoint_body(body):
        raise ValueError("invalid checkpoint body")
    return _sha(body)


def _public_key(value):
    if not isinstance(value, str) or not _KEY_RE.fullmatch(value):
        raise ValueError("a public Ed25519 key is required")
    return Ed25519PublicKey.from_public_bytes(bytes.fromhex(value.split(":", 1)[1]))


def public_key_of(private_key):
    """Public form of a fixture signer key, for the verifier's designation."""
    raw = private_key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    return "ed25519-public:" + raw.hex()


def sign_checkpoint(private_key, body):
    """Fixture signer. The registry and its results never see private material."""
    body = dict(body) if isinstance(body, dict) else None
    if not isinstance(private_key, Ed25519PrivateKey) or not valid_checkpoint_body(body):
        raise ValueError("invalid checkpoint signing inputs")
    return {"body": body, "signature": private_key.sign(CHECKPOINT_DOMAIN + _json(body).encode()).hex()}


def _signature_valid(signed, public_key):
    try:
        if not (isinstance(signed, dict) and set(signed) == {"body", "signature"}
                and valid_checkpoint_body(signed["body"]) and _hex(signed["signature"], 128)):
            return False
        _public_key(public_key).verify(bytes.fromhex(signed["signature"]),
                                       CHECKPOINT_DOMAIN + _json(signed["body"]).encode())
        return True
    except (InvalidSignature, ValueError):
        return False


@dataclass(frozen=True, init=False)
class TrustedReference:
    """What the verifier designates. Never derived from the registry database.

    ``checkpoint_sha256`` is the exact checkpoint the verifier selected. A
    validly signed checkpoint of the same registry is not accepted if it is
    not that one, so signature validity alone never selects trust.

    The signed checkpoint is stored as immutable canonical JSON. The public
    projection is a fresh dictionary, including its nested checkpoint body.
    """

    registry_id: str
    signer_public_key: str
    checkpoint_sha256: str
    _checkpoint_json: bytes = field(repr=False)

    def __init__(self, registry_id, signer_public_key, signed_checkpoint, checkpoint_sha256):
        signed = dict(signed_checkpoint) if isinstance(signed_checkpoint, dict) else {}
        raw_body = signed.get("body")
        body = dict(raw_body) if isinstance(raw_body, dict) else None
        signature = signed.get("signature")
        # Keep malformed bodies distinct from valid bodies with invalid signatures.
        snapshot = {}
        if valid_checkpoint_body(body):
            snapshot["body"] = body
            if set(signed) == {"body", "signature"} and _hex(signature, 128):
                snapshot["signature"] = signature
        object.__setattr__(self, "registry_id", registry_id)
        object.__setattr__(self, "signer_public_key", signer_public_key)
        object.__setattr__(self, "checkpoint_sha256", checkpoint_sha256)
        object.__setattr__(self, "_checkpoint_json", _json(snapshot).encode())

    @property
    def signed_checkpoint(self) -> dict:
        return json.loads(self._checkpoint_json)


def designate_reference(*, registry_id, signer_public_key, signed_checkpoint, checkpoint_sha256):
    """Trusted-reference owner's constructor. Raises if the inputs disagree."""
    reference = TrustedReference(registry_id, signer_public_key, signed_checkpoint, checkpoint_sha256)
    reason = _reference_reason(reference, reference.signed_checkpoint)
    if reason is not None:
        raise ValueError("invalid trusted reference: " + reason)
    return reference


def _reference_reason(reference, signed):
    if not isinstance(reference, TrustedReference):
        return "reference_malformed"
    if not (_hex(reference.registry_id, 32) and isinstance(reference.signer_public_key, str)
            and _KEY_RE.fullmatch(reference.signer_public_key) and _hex(reference.checkpoint_sha256, 64)):
        return "reference_malformed"
    if not valid_checkpoint_body(signed.get("body")):
        return "reference_malformed"
    if not _signature_valid(signed, reference.signer_public_key):
        return "signature_invalid"
    body = signed["body"]
    if body["registry_id"] != reference.registry_id:
        return "reference_registry_differs"
    if _sha(body) != reference.checkpoint_sha256:
        return "checkpoint_pin_mismatch"
    return None


def advance_reference(path, reference, signed_checkpoint):
    """Reference owner's explicit advancement; the only way a reference moves.

    Accepts a checkpoint only if it is signed by the already-designated signer
    key and equals the state currently observed as a consistent, unconfirmed
    extension of ``reference``. The signer key and registry identity can never
    change here. Persisting the result is the owner's act, outside SQLite.
    """
    diag = verify_continuity(path, reference)
    if diag["disposition"] != PENDING_EXTENSION:
        raise ContinuityRejected({**diag, "reason": diag["reason"] if diag["disposition"] != MATCHES_REFERENCE
                                  else "nothing_to_advance"})
    observed = diag["observed_checkpoint"]
    advanced = TrustedReference(reference.registry_id, reference.signer_public_key, signed_checkpoint, _sha(observed))
    signed = advanced.signed_checkpoint
    if not _signature_valid(signed, advanced.signer_public_key):
        raise ValueError("checkpoint signature invalid for the designated signer")
    if signed["body"] != observed:
        raise ValueError("checkpoint does not match the observed state")
    return advanced


# ----------------------------------------------------------- canonical state

def _rows(db):
    return db.execute("SELECT nonce, body, state, changed_at, reason FROM challenges ORDER BY nonce").fetchall()


def _state_document(profile, registry_id, last_time, rows):
    """Canonical decision-relevant state (C09): identity, profile, watermark and
    every challenge body, state, change time and reason. Journal sequence and
    head are bound separately by the checkpoint and the entry hash."""
    return {"profile": profile, "registry_id": registry_id, "last_time": last_time,
            "challenges": [{"nonce": n, "body": json.loads(b), "state": s, "changed_at": c, "reason": r}
                           for n, b, s, c, r in rows]}


def _entry_hash(registry_id, seq, prev, kind, nonce, at, state_digest):
    return _sha({"registry_id": registry_id, "seq": seq, "prev_hash": prev, "kind": kind,
                 "nonce": nonce, "at": at, "state_digest": state_digest})


def _meta(db):
    return db.execute("SELECT registry_id, profile, last_time FROM metadata WHERE id=1").fetchone()


def _inspect(db, reference):
    """Return a deterministic diagnostic. Read-only; uses one connection so the
    caller's open transaction is the consistency boundary (C10)."""
    out = {"profile": PROFILE_V2, "disposition": None, "reason": None, "registry_id": None,
           "sequence": None, "reference_sequence": None, "observed_checkpoint": None,
           "continuity_scope": "verifier_designated_reference_only",
           "state_history": "current_state_and_chain_only_no_historical_reconstruction",
           "custody": "synthetic_local", "current_authorization": False,
           "organizational_authority_verified": False, "merge_authority": False,
           "production_ready": False}

    def done(disposition, reason):
        out["disposition"], out["reason"] = disposition, reason
        return out

    if reference is None:
        return done(REFERENCE_UNAVAILABLE, "reference_unavailable")
    signed = reference.signed_checkpoint if isinstance(reference, TrustedReference) else {}
    reason = _reference_reason(reference, signed)
    if reason is not None:
        return done(REFERENCE_INVALID, reason)
    ref = signed["body"]
    out["reference_sequence"] = ref["sequence"]
    try:
        if db.execute("PRAGMA user_version").fetchone()[0] != SCHEMA_VERSION:
            return done(INCONSISTENT, "schema_unsupported")
        meta = _meta(db)
        entries = db.execute("SELECT seq, prev_hash, kind, nonce, at, state_digest, entry_hash "
                             "FROM journal ORDER BY seq").fetchall()
        rows = _rows(db)
    except sqlite3.Error:
        return done(INCONSISTENT, "schema_unsupported")
    if meta is None or meta[1] != PROFILE_V2 or not _hex(meta[0], 32) or type(meta[2]) is not int:
        return done(INCONSISTENT, "metadata_invalid")
    registry_id, _, last_time = meta
    out["registry_id"] = registry_id
    prev = GENESIS_PREV
    previous_at = -1
    for index, (seq, prev_hash, kind, nonce, at, state_digest, entry_hash) in enumerate(entries):
        if seq != index:
            return done(INCONSISTENT, "journal_sequence_invalid")
        if prev_hash != prev or type(at) is not int or at < previous_at or (index == 0 and kind != "create"):
            return done(INCONSISTENT, "journal_chain_invalid")
        if entry_hash != _entry_hash(registry_id, seq, prev_hash, kind, nonce, at, state_digest):
            return done(INCONSISTENT, "journal_chain_invalid")
        prev, previous_at = entry_hash, at
    if not entries:
        return done(INCONSISTENT, "journal_chain_invalid")
    for nonce, body_text, state, changed_at, _reason in rows:
        try:
            body = json.loads(body_text)
        except ValueError:
            return done(INCONSISTENT, "state_invalid")
        if not (_hex(nonce, 32) and state in _STATES and valid_challenge(body) and body["nonce"] == nonce
                and _json(body) == body_text and type(changed_at) is int and changed_at <= last_time):
            return done(INCONSISTENT, "state_invalid")
    if previous_at != last_time:
        return done(INCONSISTENT, "watermark_mismatch")
    digest = _sha(_state_document(PROFILE_V2, registry_id, last_time, rows))
    if digest != entries[-1][5]:
        return done(INCONSISTENT, "state_digest_mismatch")
    observed = {"profile": PROFILE_V2, "registry_id": registry_id, "sequence": entries[-1][0],
                "journal_head": entries[-1][6], "state_digest": digest, "last_time": last_time}
    out["sequence"], out["observed_checkpoint"] = observed["sequence"], observed
    if registry_id != reference.registry_id:
        return done(DIVERGES_FROM_REFERENCE, "registry_identity_differs")
    if observed["sequence"] < ref["sequence"]:
        return done(BEHIND_REFERENCE, "sequence_below_reference")
    at_ref = entries[ref["sequence"]]
    if at_ref[6] != ref["journal_head"] or at_ref[5] != ref["state_digest"] or ref["last_time"] != at_ref[4]:
        return done(DIVERGES_FROM_REFERENCE, "journal_differs_at_reference_sequence")
    if observed["sequence"] > ref["sequence"]:
        return done(PENDING_EXTENSION, "extension_unconfirmed")
    return done(MATCHES_REFERENCE, "state_matches_reference")


# ------------------------------------------------------------------ lifecycle

_SCHEMA = (
    """CREATE TABLE metadata (id INTEGER PRIMARY KEY CHECK(id=1), registry_id TEXT NOT NULL,
        profile TEXT NOT NULL, last_time INTEGER NOT NULL)""",
    """CREATE TABLE challenges (
        nonce TEXT PRIMARY KEY, body TEXT NOT NULL,
        state TEXT NOT NULL CHECK(state IN ('ISSUED','CONSUMED','REJECTED','EXPIRED','REVOKED')),
        changed_at INTEGER NOT NULL, reason TEXT)""",
    """CREATE TABLE journal (
        seq INTEGER PRIMARY KEY, prev_hash TEXT NOT NULL, kind TEXT NOT NULL, nonce TEXT,
        at INTEGER NOT NULL, state_digest TEXT NOT NULL, entry_hash TEXT NOT NULL)""",
)


def create_registry(path):
    """Explicit bootstrap (C08/C11). Creates a v2 database with its genesis
    journal entry and returns an *unsigned, untrusted* genesis proposal. The
    registry can perform no transition until a signer signs a checkpoint and
    the reference owner designates it. v1 databases are never migrated.

    If interrupted after exclusive file creation, a retry at that path fails
    with FileExistsError. Inspect the retained file before choosing a fresh
    path for a new bootstrap.
    """
    path = Path(path).absolute()
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    registry_id = secrets.token_hex(16)
    digest = _sha(_state_document(PROFILE_V2, registry_id, -1, []))
    genesis = _entry_hash(registry_id, 0, GENESIS_PREV, "create", None, -1, digest)
    db = sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=5, isolation_level=None)
    try:
        db.execute("PRAGMA synchronous=FULL")
        db.execute("BEGIN IMMEDIATE")
        for statement in _SCHEMA:
            db.execute(statement)
        db.execute("INSERT INTO metadata VALUES (1, ?, ?, -1)", (registry_id, PROFILE_V2))
        db.execute("INSERT INTO journal VALUES (0, ?, 'create', NULL, -1, ?, ?)", (GENESIS_PREV, digest, genesis))
        db.execute(f"PRAGMA user_version={SCHEMA_VERSION}")
        db.execute("COMMIT")
    finally:
        db.close()
    return {"registry_id": registry_id,
            "proposal": {"profile": PROFILE_V2, "registry_id": registry_id, "sequence": 0,
                         "journal_head": genesis, "state_digest": digest, "last_time": -1},
            "trusted": False}


def verify_continuity(path, reference):
    """Read-only structural continuity diagnostic against a designated reference.

    A result of ``MATCHES_REFERENCE`` or ``PENDING_EXTENSION`` is a statement
    about consistency with that reference only. It does not authorize anything.
    """
    path = Path(path).absolute()
    if path.is_symlink() or not path.is_file():
        raise ValueError("approval registry must be an existing regular file")
    db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=5, isolation_level=None)
    try:
        db.execute("BEGIN")
        try:
            return _inspect(db, reference)
        finally:
            db.execute("ROLLBACK")
    finally:
        db.close()


class ContinuityRegistry:
    """v2 registry. Every transition is gated, inside its own transaction, on
    the verifier-designated reference exactly matching the local state."""

    def __init__(self, path, *, clock=time.time):
        self.path = Path(path).absolute()
        self.clock = clock
        with self._connect() as db:   # structural open check only; not trust
            if db.execute("PRAGMA user_version").fetchone()[0] != SCHEMA_VERSION:
                raise ValueError("unsupported approval registry schema")
            meta = _meta(db)
            if meta is None or meta[1] != PROFILE_V2:
                raise ValueError("invalid approval registry metadata")

    @contextmanager
    def _connect(self):
        if self.path.is_symlink() or not self.path.is_file():
            raise ValueError("approval registry must be an existing regular file")
        db = sqlite3.connect(self.path.as_uri() + "?mode=rw", uri=True, timeout=5, isolation_level=None)
        try:
            db.execute("PRAGMA synchronous=FULL")
            yield db
        finally:
            db.close()

    def verify(self, reference):
        return verify_continuity(self.path, reference)

    @contextmanager
    def _gated(self, reference):
        """One BEGIN IMMEDIATE transaction holds the write lock from the
        continuity check through the journal append (C10). Failure at any point
        rolls back state and journal together (C02)."""
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                diag = _inspect(db, reference)
                if diag["disposition"] != MATCHES_REFERENCE:
                    raise ContinuityRejected(diag)
                yield db
                db.commit()
            except BaseException:
                db.rollback()
                raise

    def _now(self, db):
        now = int(self.clock())
        if now < 0 or now < db.execute("SELECT last_time FROM metadata WHERE id=1").fetchone()[0]:
            raise ChallengeRejected("clock_rollback")
        db.execute("UPDATE metadata SET last_time=? WHERE id=1", (now,))
        return now

    def _commit_transition(self, db, kind, nonce, now):
        registry_id, _, last_time = _meta(db)
        digest = _sha(_state_document(PROFILE_V2, registry_id, last_time, _rows(db)))
        seq, prev = db.execute("SELECT seq, entry_hash FROM journal ORDER BY seq DESC LIMIT 1").fetchone()
        seq += 1
        _append_journal(db, registry_id, seq, prev, kind, nonce, now, digest)
        return {"profile": PROFILE_V2, "registry_id": registry_id, "sequence": seq,
                "journal_head": _entry_hash(registry_id, seq, prev, kind, nonce, now, digest),
                "state_digest": digest, "last_time": last_time}

    def _result(self, value, proposal):
        return {"value": value, "advancement_required": True, "proposal": proposal,
                "proposal_trusted": False, "continuity_scope": "verifier_designated_reference_only",
                "custody": "synthetic_local", "current_authorization": False,
                "organizational_authority_verified": False, "merge_authority": False,
                "production_ready": False}

    def issue(self, reference, binding, author, keys, *, ttl=MAX_TTL):
        if not valid_binding(binding) or not _name(author) or type(ttl) is not int or not 1 <= ttl <= MAX_TTL:
            raise ValueError("invalid challenge request")
        with self._gated(reference) as db:
            now = self._now(db)
            challenge = {"profile": CHALLENGE_PROFILE, "nonce": secrets.token_hex(16),
                         "binding": dict(binding), "author": author, "trust_digest": trust_digest(keys),
                         "issued_at": now, "expires_at": now + ttl}
            db.execute("INSERT INTO challenges VALUES (?, ?, 'ISSUED', ?, NULL)",
                       (challenge["nonce"], _json(challenge), now))
            proposal = self._commit_transition(db, "issue", challenge["nonce"], now)
        return self._result(challenge, proposal)

    def claim(self, reference, nonce, binding, author, keys):
        """Burn one issued challenge.

        Unknown or terminal claims commit a denial entry before raising, even
        when the clock is unchanged. Read the observed proposal with
        ``verify(reference)["observed_checkpoint"]`` using the still-held pin.
        """
        if not _hex(nonce, 32):
            raise ChallengeRejected("invalid_nonce")
        denial = result = proposal = None
        with self._gated(reference) as db:
            now = self._now(db)
            row = db.execute("SELECT body, state FROM challenges WHERE nonce=?", (nonce,)).fetchone()
            if row is None or row[1] != "ISSUED":
                denial = "unknown_challenge" if row is None else "challenge_" + row[1].lower()
                kind = "claim_denied"
            else:
                challenge = json.loads(row[0])
                context = decision_context(nonce, now)
                reason = claim_reason(challenge, context, binding, author, keys)
                state = "CONSUMED" if reason is None else ("EXPIRED" if reason == "expired" else "REJECTED")
                if db.execute("UPDATE challenges SET state=?, changed_at=?, reason=? WHERE nonce=? AND state='ISSUED'",
                              (state, now, reason, nonce)).rowcount != 1:
                    raise ChallengeRejected("claim_conflict")
                result = {"context": context, "state": state, "reason": reason}
                kind = "claim_" + state.lower()
            proposal = self._commit_transition(db, kind, nonce, now)
        if denial is not None:
            raise ChallengeRejected(denial)
        return self._result(result, proposal)

    def revoke(self, reference, nonce):
        if not _hex(nonce, 32):
            raise ChallengeRejected("invalid_nonce")
        with self._gated(reference) as db:
            now = self._now(db)
            changed = db.execute("UPDATE challenges SET state='REVOKED', changed_at=?, reason='revoked' "
                                 "WHERE nonce=? AND state='ISSUED'", (now, nonce)).rowcount == 1
            proposal = self._commit_transition(db, "revoke" if changed else "revoke_noop", nonce, now)
        return self._result(changed, proposal)


def _append_journal(db, registry_id, seq, prev, kind, nonce, at, digest):
    db.execute("INSERT INTO journal VALUES (?, ?, ?, ?, ?, ?, ?)",
               (seq, prev, kind, nonce, at, digest, _entry_hash(registry_id, seq, prev, kind, nonce, at, digest)))
