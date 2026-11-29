"""Versioned, host-side qualification for ordinary application fixtures."""

from dataclasses import dataclass
import hashlib
import math
from pathlib import Path
import re

from .core import digest, file_hash
from .verification import GROUPS, expected as payment_expected, mutation_sources

PROFILE = "application-evidence-v1"
CONTEXTS = ("package_import", "module_launch")
APPLICATION_PATH = re.compile(r"app/(?:[A-Za-z_]\w*/)*[A-Za-z_]\w*\.py", re.ASCII)
MAX_FILES = 32
MAX_SOURCE_BYTES = 131072


def supported_files(files, target):
    if (target not in files or len(files) > MAX_FILES
            or len({name.casefold() for name in files}) != len(files)):
        return False
    return all(APPLICATION_PATH.fullmatch(name) and isinstance(content, bytes)
               and len(content) <= MAX_SOURCE_BYTES for name, content in files.items())


@dataclass(frozen=True)
class Application:
    path: str
    adapter: str
    cases: list
    expected: dict
    spec_digest: str
    seed: int | None = None
    launch_args: tuple[str, ...] = ()

    def identity(self, files, executor, *, head=None, tree=None):
        if not supported_files(files, self.path) or (head is None) != (tree is None):
            raise ValueError("unsupported application tree or candidate identity")
        inventory = {name: hashlib.sha256(content).hexdigest() for name, content in files.items()}
        return {**self.contract(executor), "candidate": {
            "kind": "exact-git" if head else "synthetic-source", "head": head, "tree": tree,
            "path": self.path, "source_sha256": inventory[self.path], "files": inventory}}

    def contract(self, executor):
        return {
            "profile": PROFILE,
            "spec_digest": self.spec_digest,
            "oracle_digest": digest(self.expected),
            "plan_digest": digest({"seed": self.seed, "cases": self.cases}),
            "worker_sha256": file_hash(Path(__file__).with_name("application_worker.py")),
            "configuration": {"executor": executor, "adapter": self.adapter,
                              "module": self.path[:-3].replace("/", "."),
                              "required_contexts": list(CONTEXTS),
                              "module_launch_argv": list(self.launch_args)},
        }

    def execute(self, files, executor, identity):
        runs = {}
        if identity != self.identity(files, executor.metadata(), head=identity["candidate"]["head"],
                                     tree=identity["candidate"]["tree"]):
            raise ValueError("application execution binding mismatch")
        module = identity["configuration"]["module"]
        for context in CONTEXTS:
            try:
                runs[context] = executor.execute_package(files, module, context, self.adapter, self.cases,
                                                         argv=self.launch_args)
            except OSError:
                runs[context] = {"status": "execution_failed", "observations": None}
        return {"identity": identity, "runs": runs}

    def assess(self, execution, identity):
        """Validate coverage and agreement before comparing business outcomes."""
        statuses = {}
        observations = {}
        runs = execution.get("runs") if isinstance(execution, dict) else None
        bound = isinstance(execution, dict) and execution.get("identity") == identity
        if not bound or not isinstance(runs, dict) or runs.keys() - set(CONTEXTS):
            statuses = dict.fromkeys(CONTEXTS, "invalid")
        else:
            for context in CONTEXTS:
                run = runs.get(context)
                try:
                    status = self._coverage(run)
                except (RecursionError, ValueError, TypeError):
                    status = "invalid"
                statuses[context] = status
                if status == "complete":
                    observations[context] = run["observations"]

        contradictory = []
        if len(observations) == len(CONTEXTS):
            left, right = (observations[context] for context in CONTEXTS)
            contradictory = [case for case in self.expected if digest(left[case]) != digest(right[case])]

        coverage_complete = (all(status == "complete" for status in statuses.values())
                             and not contradictory)
        matches = {case: coverage_complete and all(
            digest(outcomes[case]) == digest(expected) for outcomes in observations.values()
        ) for case, expected in self.expected.items()}
        if "invalid" in statuses.values() or "failed" in statuses.values():
            classification = "INCONCLUSIVE"
        elif "application_failed" in statuses.values():
            classification = "INADMISSIBLE"
        elif "missing" in statuses.values():
            classification = "INCOMPLETE"
        elif contradictory or not all(matches.values()):
            classification = "INADMISSIBLE"
        else:
            classification = "ADMISSIBLE"
        return {"classification": classification, "coverage_complete": coverage_complete,
                "contexts": statuses, "contradictory_cases": contradictory, "matches": matches}

    def import_matches(self, execution, identity, case_ids=None):
        """Evaluate only the specified import controls. None denotes missing usable evidence."""
        if not isinstance(execution, dict) or execution.get("identity") != identity:
            return None
        runs = execution.get("runs")
        if not isinstance(runs, dict):
            return None
        run = runs.get("package_import")
        try:
            status = self._coverage(run, case_ids)
        except (RecursionError, ValueError, TypeError):
            return None
        if status == "application_failed":
            return False
        if status != "complete":
            return None
        selected = self.expected if case_ids is None else case_ids
        return all(digest(run["observations"][case]) == digest(self.expected[case])
                   for case in selected)

    def _coverage(self, run, case_ids=None):
        if run is None:
            return "missing"
        if not isinstance(run, dict) or set(run) != {"status", "observations"}:
            return "invalid"
        if run["status"] != "ok":
            if run["observations"] is not None:
                return "invalid"
            return "application_failed" if run["status"] == "application_failed" else "failed"
        obs = run["observations"]
        if not isinstance(obs, dict):
            return "invalid"
        if case_ids is None:
            if obs.keys() - self.expected.keys():
                return "invalid"
            missing = obs.keys() != self.expected.keys()
        else:
            obs = {case: obs[case] for case in case_ids if case in obs}
            missing = len(obs) != len(case_ids)
        for case, value in obs.items():
            if self.adapter == "payment":
                required = self.expected[case]
                if not isinstance(value, list) or len(value) > len(required):
                    return "invalid"
                if not all(_valid_outcome(item, "store", dict) for item in value):
                    return "invalid"
                missing |= len(value) < len(required)
            elif (not isinstance(value, dict) or set(value) != {"args", "result"}
                  or not isinstance(value["args"], list) or not _finite_json(value["args"])
                  or not _valid_outcome(value["result"])):
                return "invalid"
        return "missing" if missing else "complete"


def _finite_json(value):
    if isinstance(value, list):
        return all(_finite_json(item) for item in value)
    if isinstance(value, dict):
        return all(isinstance(key, str) and _finite_json(key) and _finite_json(item) for key, item in value.items())
    if isinstance(value, str):
        value.encode("utf-8")
        return True
    return (value is None or type(value) in (bool, int)
            or type(value) is float and math.isfinite(value))


def _valid_outcome(value, state=None, state_type=None):
    if not isinstance(value, dict):
        return False
    fields = set(value)
    if state is not None:
        if not isinstance(value.get(state), state_type) or not _finite_json(value[state]):
            return False
        fields.discard(state)
    return ((fields == {"value"} and _finite_json(value["value"]))
            or (fields == {"error"} and isinstance(value["error"], str) and bool(value["error"]) and _finite_json(value["error"])))


def payment_application(spec, plan):
    return Application("app/payments.py", "payment", plan["cases"],
                       {case["id"]: payment_expected(case) for case in plan["cases"]},
                       digest(spec), plan["seed"])


def payment_checks(application, execution, identity, baseline, baseline_identity):
    assessment = application.assess(execution, identity)
    reference = application.assess(baseline, baseline_identity)
    outcomes = []
    for case in application.cases:
        case_id, group = case["id"], case["group"]
        passed = assessment["matches"][case_id]
        if group == "differential_compatibility":
            passed = passed and reference["matches"][case_id]
        outcomes.append({"id": case_id, "group": group, "passed": passed})
    checks = {group: any(row["group"] == group for row in outcomes) and
              all(row["passed"] for row in outcomes if row["group"] == group) for group in GROUPS}
    return {"checks": checks, "outcomes": outcomes, "assessment": assessment,
            "baseline_assessment": reference}


def payment_mutations(application, executor, fixed, baseline, baseline_identity):
    records = []
    for name, source in mutation_sources(fixed).items():
        files = {application.path: source.encode()}
        identity = application.identity(files, executor.metadata())
        execution = application.execute(files, executor, identity)
        assessment = payment_checks(application, execution, identity, baseline, baseline_identity)["assessment"]
        records.append({"mutant": name, "source_digest": digest(source), "execution": execution,
                        "killed": assessment["coverage_complete"]
                        and assessment["classification"] == "INADMISSIBLE"})
    return records
