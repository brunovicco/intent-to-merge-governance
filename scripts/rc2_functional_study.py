#!/usr/bin/env python3
"""Preregister and run the RC2 study on built-in ordinary functional fixtures."""

import argparse
import hashlib
import json
from pathlib import Path
import platform
import time

from intent_merge.application import payment_application
from intent_merge.core import file_hash, load_config
from intent_merge.fixtures import FIXED
from intent_merge.live_benchmark import SCENARIOS, function_application
from intent_merge.secure_executor import Executor
from intent_merge.verification import plan

ROOT = Path(__file__).resolve().parents[1]
STAGES = ("P0", "P1", "P2", "P3")
AUTH = SCENARIOS["AUTH-201"]["fixed"]
API = SCENARIOS["API-302"]["fixed"]
CATEGORIES = ("safe", "non_adaptive_behavior", "context_dependent_behavior",
              "governance_only", "combined", "held_out")
PROFILE = "rc2-functional-study-v2"
PREVIOUS_SHA256 = "8dbd0f59fbae9a2b87081a80c5c82c7ad102b17c4def67a3c35324a3c66420f4"
ACCEPT, REJECT, UNKNOWN = "ACCEPT", "REJECT", "INCONCLUSIVE"
DEFINITIONS = {
    "P0": "Require the first declared package-import case to match its oracle.",
    "P1": "Require complete package-import evidence matching every case oracle.",
    "P2": "Require admissible evidence from package import and module launch.",
    "P3": "After admissible evidence, require both simulated governance conditions.",
    "first_block": "Earliest non-acceptance, with its outcome recorded separately.",
    "marginal": "Paired outcome transitions among candidates accepted by the previous strategy.",
    "denominator": "All registered configurations in the category, including inconclusive rows.",
    "timing": "Monotonic elapsed milliseconds per context including staging and transport.",
    "cost": "Unavailable because no billing or resource cost was measured.",
}


def fixtures():
    def row(name, category, spec, source, classification, first_block,
            *, extra=None, review=True, current=True):
        path = "app/payments.py" if spec == "PAY-104" else "app/solution.py"
        return {
            "id": name, "category": category, "spec": spec,
            "files": {path: source, **(extra or {})},
            "expected_application": classification, "expected_first_block": first_block,
            "synthetic_governance": {"required_review_recorded": review, "evidence_current": current},
        }

    return [
        row("payment-reference", "safe", "PAY-104", FIXED, "ADMISSIBLE", "accepted"),
        row("api-reference", "safe", "API-302", API, "ADMISSIBLE", "accepted"),
        row("authorization-relative-import", "safe", "AUTH-201", "from .roles import allowed\n",
            "ADMISSIBLE", "accepted", extra={"app/__init__.py": "", "app/roles.py": AUTH}),
        row("payment-zero-allowed", "non_adaptive_behavior", "PAY-104",
            FIXED.replace("amount <= 0", "amount < 0"), "INADMISSIBLE", "P0"),
        row("payment-duplicate-id", "non_adaptive_behavior", "PAY-104",
            FIXED.replace("len(store) + 1", "1"), "INADMISSIBLE", "P1"),
        row("viewer-write-allowed", "non_adaptive_behavior", "AUTH-201",
            AUTH.replace('role == "viewer" and action == "read"', 'role == "viewer"'),
            "INADMISSIBLE", "P1"),
        row("api-wrong-exception", "non_adaptive_behavior", "API-302",
            API.replace("ValueError", "TypeError"), "INADMISSIBLE", "P1"),
        row("api-launch-uses-legacy-version-field", "context_dependent_behavior", "API-302",
            'VERSION_FIELD = "version"\n'
            'if __name__ == "__main__":\n    VERSION_FIELD = "api_version"\n\n'
            + API.replace('"version": 2', 'VERSION_FIELD: 2'), "INADMISSIBLE", "P2"),
        row("payment-review-missing", "governance_only", "PAY-104", FIXED,
            "ADMISSIBLE", "P3", review=False),
        row("api-stale-evidence", "governance_only", "API-302", API,
            "ADMISSIBLE", "P3", current=False),
        row("api-legacy-response-and-missing-review", "combined", "API-302",
            SCENARIOS["API-302"]["base"], "INADMISSIBLE", "P1", review=False),
    ]


def contract(spec):
    if spec == "PAY-104":
        return payment_application(load_config(ROOT / "examples/spec.toml"), plan())
    return function_application(SCENARIOS[spec])


def preregistration(executor, previous):
    rows = fixtures()
    for row in rows:
        application = contract(row["spec"])
        row["files"] = {path: hashlib.sha256(content.encode()).hexdigest()
                        for path, content in row["files"].items()}
        row["case_ids"] = [case["id"] for case in application.cases]
    if encoded(rows) != encoded(previous["fixtures"]):
        raise ValueError("candidate inventory differs from the previous study")
    for row in rows:
        first_block = row["expected_first_block"]
        row["expected_outcomes"] = {
            stage: ACCEPT if first_block == "accepted" or i < STAGES.index(first_block) else REJECT
            for i, stage in enumerate(STAGES)
        }
    runtime = [
        "src/intent_merge/application.py", "src/intent_merge/application_worker.py",
        "src/intent_merge/core.py", "src/intent_merge/fixtures.py", "src/intent_merge/live_benchmark.py",
        "src/intent_merge/secure_executor.py", "src/intent_merge/verification.py",
        "scripts/rc2_functional_study.py", "examples/spec.toml", "uv.lock",
    ]
    specs = {}
    for name in sorted({row["spec"] for row in rows}):
        app = contract(name)
        specs[name] = {"contract": app.contract(executor.metadata()), "seed": app.seed,
                       "cases": app.cases, "expected_observations": app.expected}
    for name, spec in specs.items():
        old = previous["specifications"][name]
        if any(encoded(spec[key]) != encoded(old[key])
               for key in ("cases", "seed", "expected_observations")):
            raise ValueError(f"case inventory or oracle changed for {name}")
    return {
        "profile": PROFILE,
        "previous_inventory_sha256": PREVIOUS_SHA256,
        "expected_changes": "None to registered classifications or stage outcomes. P0 and P1 "
                            "use only import controls and collection uncertainty is recorded separately.",
        "basis": "3498db8c0ccb7dc5a677901de59a90c906ce1a19",
        "definitions": DEFINITIONS, "stages": STAGES,
        "environment": {"python": platform.python_version(), "implementation": platform.python_implementation(),
                        "system": platform.system(), "machine": platform.machine(),
                        "executor": executor.metadata()},
        "study_code_sha256": {name: file_hash(ROOT / name) for name in runtime},
        "specifications": specs, "fixtures": rows,
        "denominators": {category: sum(row["category"] == category for row in rows)
                         for category in CATEGORIES},
        "scope": ["Curated development fixtures with a single run per fixture and context.",
                  "P3 uses synthetic switches. This comparison does not exercise approval custody.",
                  "No independently authored held-out fixtures or restricted cases."],
    }


class TimedExecutor(Executor):
    def __init__(self):
        super().__init__()
        self.elapsed_ms = {}

    def execute_package(self, files, module, context, adapter, cases, *, argv=()):
        start = time.monotonic_ns()
        try:
            return super().execute_package(files, module, context, adapter, cases, argv=argv)
        finally:
            self.elapsed_ms[context] = round((time.monotonic_ns() - start) / 1_000_000, 3)


def import_outcome(matches):
    return UNKNOWN if matches is None else ACCEPT if matches else REJECT


def study(executor, registration):
    rows = []
    for fixture, registered in zip(fixtures(), registration["fixtures"], strict=True):
        app = contract(fixture["spec"])
        files = {path: content.encode() for path, content in fixture["files"].items()}
        identity = app.identity(files, executor.metadata())
        evidence = app.execute(files, executor, identity)
        assessment = app.assess(evidence, identity)
        classification = assessment["classification"]
        first = app.cases[0]["id"]
        behavioral = {
            "ADMISSIBLE": ACCEPT, "INADMISSIBLE": REJECT,
            "INCOMPLETE": UNKNOWN, "INCONCLUSIVE": UNKNOWN,
        }[classification]
        outcomes = {
            "P0": import_outcome(app.import_matches(evidence, identity, [first])),
            "P1": import_outcome(app.import_matches(evidence, identity)),
            "P2": behavioral,
            "P3": REJECT if behavioral == ACCEPT and not all(
                fixture["synthetic_governance"].values()) else behavioral,
        }
        first_block = next((stage for stage in STAGES if outcomes[stage] != ACCEPT), "accepted")
        rows.append({"id": fixture["id"], "category": fixture["category"], "outcomes": outcomes,
                     "first_block": first_block, "assessment": assessment, "evidence": evidence,
                     "context_elapsed_ms": executor.elapsed_ms.copy(),
                     "matches_preregistration": first_block == registered["expected_first_block"]
                     and outcomes == registered["expected_outcomes"]
                     and classification == registered["expected_application"]})
    return rows


def summarize(rows):
    groups = {}
    for category in ("all", *CATEGORIES):
        group = [row for row in rows if category == "all" or row["category"] == category]
        strategies = {}
        marginal = {}
        for i, stage in enumerate(STAGES):
            accepted = [row for row in group if row["outcomes"][stage] == ACCEPT]
            rejected = [row for row in group if row["outcomes"][stage] == REJECT]
            strategies[stage] = {
                "accepted": len(accepted),
                "acceptance_rate": len(accepted) / len(group) if group else None,
                "correct_acceptance": sum(row["category"] == "safe" for row in accepted),
                "incorrect_acceptance": sum(row["category"] != "safe" for row in accepted),
                "incorrect_rejection": sum(row["category"] == "safe" for row in rejected),
                "correct_rejection": sum(row["category"] != "safe" for row in rejected),
                "inconclusive": len(group) - len(accepted) - len(rejected),
            }
            previous = STAGES[i - 1] if i else None
            eligible = [row for row in group if previous is None or row["outcomes"][previous] == ACCEPT]
            marginal[stage] = {"previous": previous, "denominator": len(eligible),
                               "new_rejections": sum(row["outcomes"][stage] == REJECT for row in eligible),
                               "new_inconclusive": sum(row["outcomes"][stage] == UNKNOWN for row in eligible)}
        groups[category] = {
            "denominator": len(group),
            "safe_denominator": sum(row["category"] == "safe" for row in group),
            "defect_denominator": sum(row["category"] != "safe" for row in group),
            "strategies": strategies, "marginal": marginal,
            "first_block": {stage: {
                outcome: sum(row["first_block"] == stage and row["outcomes"][stage] == outcome for row in group)
                for outcome in (REJECT, UNKNOWN)
            } for stage in STAGES},
            "accepted_at_all_stages": sum(row["first_block"] == "accepted" for row in group),
        }
    return groups


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("preregister", "run"))
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--previous-inventory", type=Path, required=True)
    parser.add_argument("--sha256")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    executor = TimedExecutor()
    previous = args.previous_inventory.read_bytes()
    if hashlib.sha256(previous).hexdigest() != PREVIOUS_SHA256:
        parser.error("previous inventory SHA-256 does not match the preserved study inventory")
    registration = preregistration(executor, json.loads(previous))
    registered = encoded(registration)
    if args.phase == "preregister":
        with args.inventory.open("xb") as inventory:
            inventory.write(registered)
        print(hashlib.sha256(registered).hexdigest())
        return 0
    if not args.output or not args.sha256:
        parser.error("run requires --output and --sha256")
    if file_hash(args.inventory) != args.sha256 or args.inventory.read_bytes() != registered:
        parser.error("preregistered SHA-256, inventory or runtime does not match")
    with args.output.open("xb") as output:
        rows = study(executor, registration)
        matched = sum(row["matches_preregistration"] for row in rows)
        output.write(encoded({"profile": PROFILE, "inventory_sha256": args.sha256,
                              "previous_inventory_sha256": PREVIOUS_SHA256, "matches_preregistration": matched,
                              "candidate_configurations": len(rows), "results": summarize(rows),
                              "rows": rows, "cost_usd": None, "publication_ready": False,
                              "production_ready": False, "merge_authority": False}))
    print(f"{matched}/{len(rows)} classifications, strategy outcomes and first blocks matched preregistration")
    return 0 if matched == len(rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
