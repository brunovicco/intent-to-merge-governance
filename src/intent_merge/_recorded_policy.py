"""Interpret recorded approvals after audit or signed-bundle profile validation."""

import hmac

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from .approvals import verified_approval_actors
from .core import _evaluate_decision, _require_current_approval_inputs, approval, canonical
from .evidence_profile import HISTORICAL_V1


def _legacy_actors(policy, binding, approvals, keys, author):
    verified = set()
    for envelope in approvals:
        actor = envelope.get("actor")
        if (actor == author or actor in verified or actor not in policy["approvers"]
                or actor not in keys or envelope.get("binding") != binding):
            continue
        key = keys[actor]
        try:
            if key.startswith("ed25519-public:"):
                public = Ed25519PublicKey.from_public_bytes(bytes.fromhex(key.split(":", 1)[1]))
                public.verify(bytes.fromhex(envelope["signature"]),
                              canonical({"actor": actor, "binding": binding}))
            elif key.startswith("ed25519-") or not hmac.compare_digest(
                approval(actor, binding, keys)["signature"], str(envelope.get("signature", ""))
            ):
                continue
        except (InvalidSignature, ValueError, KeyError, TypeError):
            continue
        verified.add(actor)
    return verified


def _recorded_actors(profile, policy, binding, approvals, keys, author, approval_context):
    if profile == HISTORICAL_V1:
        return _legacy_actors(policy, binding, approvals, keys, author)
    return verified_approval_actors(policy, binding, approvals, keys, author, approval_context)


def _evaluate_recorded_policy(spec, policy, paths, checks, binding, approvals, *, keys, author,
                              termination, current_head, current_base, eval_binding,
                              profile, semantics, approval_context=None):
    actors = _recorded_actors(profile, policy, binding, approvals, keys, author, approval_context)
    decision = _evaluate_decision(
        spec, policy, paths, checks, binding if isinstance(binding, dict) else {}, actors,
        termination=termination, current_head=current_head, current_base=current_base,
        eval_binding=eval_binding, semantics=semantics,
    )
    if profile != HISTORICAL_V1:
        return _require_current_approval_inputs(decision, binding, approval_context)
    return decision
