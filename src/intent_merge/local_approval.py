"""Opt-in PAY-104 approval handoff for trusted, offline fixtures."""

from __future__ import annotations

import re

from .approval_registry import trust_digest
from .approvals import MAX_TTL, is_lowercase_hex, valid_binding
from .core import evaluate_policy
from .path_policy import split_repository_path


def _actor_name(value):
    return (isinstance(value, str) and 0 < len(value) <= 100 and value.strip() == value
            and not any(0xD800 <= ord(char) <= 0xDFFF for char in value))


def _public_snapshot(keys):
    if not isinstance(keys, dict) or not keys:
        raise ValueError("a public approval trust snapshot is required")
    snapshot = keys.copy()
    for actor, key in snapshot.items():
        if not _actor_name(actor):
            raise ValueError("invalid approval trust actor")
        if not isinstance(key, str) or not re.fullmatch(r"ed25519-public:[0-9a-f]{64}", key):
            raise ValueError("approval trust requires public Ed25519 keys")
    return snapshot


def issue_request(registry, *, binding, author, trusted_public_keys, ttl=MAX_TTL):
    """Issue a request with the verifier-side snapshot selected by the caller."""
    return registry.issue(binding, author, _public_snapshot(trusted_public_keys), ttl=ttl)


def _validate_decision_inputs(paths, checks, termination, current_head, current_base, eval_binding):
    if not isinstance(paths, list):
        raise ValueError("paths must be a list of repository-relative paths")
    for path in paths:
        try:
            split_repository_path(path)
        except ValueError as error:
            raise ValueError(f"invalid paths entry: {error}") from None
    if not isinstance(checks, dict) or any(
        not isinstance(name, str) or not name.strip() or type(result) is not bool
        for name, result in checks.items()
    ):
        raise ValueError("checks must map nonblank names to booleans")
    if not isinstance(termination, str) or not termination.strip():
        raise ValueError("termination must be a nonblank string")
    if not is_lowercase_hex(current_head, 40):
        raise ValueError("current_head must be a lowercase SHA-1 identity")
    if not is_lowercase_hex(current_base, 40):
        raise ValueError("current_base must be a lowercase SHA-1 identity")
    if eval_binding is not None and not valid_binding(eval_binding):
        raise ValueError("eval_binding must be a v2 approval binding or None")


def evaluate_request(spec, policy, *, registry, nonce, trusted_public_keys, author,
                     binding, approvals, paths, checks, termination, current_head,
                     current_base, eval_binding):
    """Claim a request and return a synthetic policy diagnostic without executing it.

    Structural input errors raise ValueError before claim. Rejected or expired
    claim receipts have no policy decision. Registry errors propagate. Once a
    claim succeeds, any evaluation denial or exception leaves it consumed.
    """
    keys = _public_snapshot(trusted_public_keys)
    if not valid_binding(binding):
        raise ValueError("invalid approval binding")
    if not _actor_name(author):
        raise ValueError("invalid approval author")
    if not isinstance(approvals, list):
        raise ValueError("approvals must be supplied as a list of envelopes")
    _validate_decision_inputs(paths, checks, termination, current_head, current_base, eval_binding)
    binding = binding.copy()
    claim = registry.claim(nonce, binding, author, keys)
    decision = None
    if claim["state"] == "CONSUMED" and claim["reason"] is None:
        decision = evaluate_policy(
            spec, policy, paths, checks, binding, approvals, keys,
            author=author, termination=termination, current_head=current_head,
            current_base=current_base, eval_binding=eval_binding,
            approval_context=claim["context"],
        )
    return {
        "custody": "synthetic_local",
        "binding": binding,
        "author": author,
        "public_trust_digest": trust_digest(keys),
        "claim": claim,
        "policy_decision": decision,
        "current_authorization": False,
        "organizational_authority_verified": False,
        "merge_authority": False,
        "production_ready": False,
    }
