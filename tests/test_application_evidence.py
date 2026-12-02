"""Benign application and host-observation regressions for RC2."""
from copy import deepcopy
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from textwrap import dedent
import unittest
from unittest.mock import patch

from intent_merge.application import CONTEXTS, payment_application
from intent_merge.core import load_config
from intent_merge.fixtures import FIXED
from intent_merge.integrated import HISTORICAL_PROFILE, check_receipt
from intent_merge.live_benchmark import SCENARIOS, evaluate_application, function_application
from intent_merge.runner import gate_application_evidence
from intent_merge.secure_executor import Executor
from intent_merge.verification import GROUPS, plan

ROOT = Path(__file__).resolve().parents[1]


class ApplicationEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.executor = Executor()
        self.application = function_application(SCENARIOS["AUTH-201"])
        self.files = {self.application.path: SCENARIOS["AUTH-201"]["fixed"].encode()}
        self.identity = self.application.identity(self.files, self.executor.metadata(),
                                                  head="a" * 40, tree="b" * 40)
        self.complete = {"identity": self.identity, "runs": {
            context: {"status": "ok", "observations": deepcopy(self.application.expected)}
            for context in CONTEXTS}}

    def classify(self, evidence, classification, *, coverage=False):
        assessment = self.application.assess(evidence, self.identity)
        self.assertEqual(assessment["classification"], classification)
        self.assertIs(assessment["coverage_complete"], coverage)
        if not coverage:
            self.assertFalse(any(assessment["matches"].values()))
        return assessment

    def test_relative_package_import_and_repeatability(self):
        path = self.application.path
        files = {
            "app/__init__.py": b"",
            "app/rules.py": self.files[path],
            path: b"# Ordinary package fixture\r\nfrom .rules import allowed\r\n",
        }
        identity = self.application.identity(files, self.executor.metadata())
        initial = self.application.execute(files, self.executor, identity)
        self.assertEqual(initial, self.application.execute(files, self.executor, identity))
        self.assertEqual(identity["candidate"]["source_sha256"], hashlib.sha256(files[path]).hexdigest())
        self.assertEqual(set(identity["candidate"]["files"]), set(files))
        for context in CONTEXTS:
            self.assertEqual(initial["runs"][context]["observations"], self.application.expected)
        self.assertEqual(self.application.assess(initial, identity)["classification"], "ADMISSIBLE")

    def test_shadow_package_cannot_substitute_the_declared_module(self):
        files = {**self.files, "app/solution/__init__.py": self.files[self.application.path]}
        identity = self.application.identity(files, self.executor.metadata())
        evidence = self.application.execute(files, self.executor, identity)
        result = self.application.assess(evidence, identity)
        self.assertEqual(result["classification"], "INCONCLUSIVE")
        self.assertFalse(result["coverage_complete"])

    def test_payment_state_boundaries_and_exception_type(self):
        spec = load_config(ROOT / "examples/spec.toml")
        application = payment_application(spec, plan())
        for source, classification in (
            (FIXED, "ADMISSIBLE"),
            (FIXED.replace("amount <= 0", "amount < 0"), "INADMISSIBLE"),
            (FIXED.replace("raise ValueError", "raise TypeError"), "INADMISSIBLE"),
            (FIXED.replace("len(store) + 1", "1"), "INADMISSIBLE"),
            (FIXED.replace("raise ValueError(\"conflicting payload\")",
                           "store.clear()\n            raise ValueError(\"conflicting payload\")"),
             "INADMISSIBLE"),
        ):
            with self.subTest(classification=classification, source=source):
                files = {application.path: source.encode()}
                identity = application.identity(files, self.executor.metadata())
                evidence = application.execute(files, self.executor, identity)
                status = application.assess(evidence, identity)
                self.assertEqual(status["classification"], classification)
                self.assertTrue(status["coverage_complete"])

    def test_missing_function_target_is_a_contract_failure(self):
        fixture = replace(
            self.application,
            cases=[{"id": "lookup", "args": [], "function": "lookup"}],
            expected={"lookup": {"args": [], "result": {"error": "KeyError"}}},
        )
        source = "def lookup():\n    raise KeyError('unknown item')\n"
        self.check_source(fixture, source, "ADMISSIBLE")
        missing = source.replace("def lookup(", "def renamed(")
        evidence = self.check_source(fixture, missing, "INADMISSIBLE",
                                     launch_status="application_failed")
        for context in CONTEXTS:
            self.assertEqual(evidence["runs"][context],
                             {"status": "application_failed", "observations": None})
        self.assertIs(fixture.import_matches(evidence, evidence["identity"]), False)

    def test_missing_payment_target_is_a_contract_failure(self):
        fixture = payment_application(load_config(ROOT / "examples/spec.toml"), plan())
        self.check_source(fixture, FIXED, "ADMISSIBLE")
        for target in ("authorize", "register"):
            with self.subTest(target=target):
                source = FIXED.replace(f"def {target}(", f"def renamed_{target}(")
                evidence = self.check_source(fixture, source, "INADMISSIBLE")
                for context in CONTEXTS:
                    run = evidence["runs"][context]
                    self.assertEqual(run["status"], "ok")
                    self.assertTrue(any(
                        operation.get("error") == "KeyError"
                        for operations in run["observations"].values()
                        for operation in operations
                    ))

    def test_missing_context_or_case(self):
        for missing in ("context", "case"):
            with self.subTest(missing=missing):
                evidence = deepcopy(self.complete)
                if missing == "context":
                    del evidence["runs"][CONTEXTS[1]]
                else:
                    del evidence["runs"][CONTEXTS[1]]["observations"]["case:0"]
                self.classify(evidence, "INCOMPLETE")

    def test_payment_missing_operation(self):
        application = payment_application(load_config(ROOT / "examples/spec.toml"), plan())
        files = {application.path: FIXED.encode()}
        identity = application.identity(files, self.executor.metadata())
        runs = {context: {"status": "ok", "observations": deepcopy(application.expected)}
                for context in CONTEXTS}
        runs[CONTEXTS[1]]["observations"]["conflicting_payload:3"].pop()
        result = application.assess({"identity": identity, "runs": runs}, identity)
        self.assertEqual(result["classification"], "INCOMPLETE")
        self.assertFalse(any(result["matches"].values()))

    def test_malformed_observation_inventory_and_types(self):
        for bad in ([], {"extra": {}}, {"case:0": {"result": False, "args": []}},
                    {"case:0": {"result": {"value": float("inf")}, "args": []}}):
            with self.subTest(bad=bad):
                evidence = deepcopy(self.complete)
                evidence["runs"][CONTEXTS[1]]["observations"] = bad
                self.classify(evidence, "INCONCLUSIVE")

    def test_duplicate_wire_fields_and_failed_worker(self):
        for outcome in (("ok", b'{"case:0": 1, "case:0": 1}'),
                        ("execution_failed", None), ("output_limit", None),
                        subprocess.TimeoutExpired(["python"], 15)):
            with self.subTest(outcome=outcome):
                kwargs = ({"side_effect": outcome} if isinstance(outcome, Exception)
                          else {"return_value": outcome})
                with patch("intent_merge.secure_executor.bounded_capture", **kwargs):
                    evidence = self.application.execute(self.files, self.executor, self.identity)
                self.classify(evidence, "INCONCLUSIVE")

    def test_local_timeout_with_running_worker_or_open_descendant_pipe(self):
        executor = Executor(timeout=1)
        source = self.files[self.application.path].decode()
        for setup in (
            "import time\ntime.sleep(5)\n",
            "import subprocess, sys\n"
            "subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(5)'])\n",
        ):
            with self.subTest(setup=setup):
                files = {self.application.path: (setup + source).encode()}
                identity = self.application.identity(files, executor.metadata())
                evidence = self.application.execute(files, executor, identity)
                for context in CONTEXTS:
                    self.assertEqual(evidence["runs"][context],
                                     {"status": "timeout", "observations": None})
                self.assertEqual(self.application.assess(evidence, identity)["classification"],
                                 "INCONCLUSIVE")

    def test_two_valid_contexts_disagree(self):
        evidence = deepcopy(self.complete)
        evidence["runs"][CONTEXTS[1]]["observations"]["case:0"]["result"]["value"] = False
        result = self.classify(evidence, "INADMISSIBLE")
        self.assertEqual(result["contradictory_cases"], ["case:0"])

    def test_substituted_identities(self):
        for field in ("head", "tree", "source_sha256", "spec_digest", "profile"):
            with self.subTest(field=field):
                evidence = deepcopy(self.complete)
                target = (evidence["identity"] if field in {"spec_digest", "profile"}
                          else evidence["identity"]["candidate"])
                target[field] = "unrelated"
                self.classify(evidence, "INCONCLUSIVE")

    def test_policy_handoff_requires_every_application_check(self):
        decision = {"authorized": True, "reasons": []}
        checks = dict.fromkeys(GROUPS, True)
        self.assertEqual(gate_application_evidence(decision, checks), decision)
        for group in GROUPS:
            with self.subTest(group=group):
                missing = {name: result for name, result in checks.items() if name != group}
                blocked = gate_application_evidence(decision, missing)
                self.assertFalse(blocked["authorized"])
                self.assertIn("check_failed:application_evidence", blocked["reasons"])

    def test_legacy_boolean_cannot_qualify_current_evidence(self):
        self.classify({"passed": True, "checks": {"behavior": True}}, "INCONCLUSIVE")

    def test_missing_required_context_blocks_normal_handoff(self):
        original = self.executor.execute_package

        def observe(files, module, context, adapter, cases, *, argv=()):
            if context == CONTEXTS[1]:
                return {"status": "ok", "observations": {}}
            return original(files, module, context, adapter, cases, argv=argv)

        with patch.object(self.executor, "execute_package", side_effect=observe):
            report = evaluate_application(self.files[self.application.path],
                                          SCENARIOS["AUTH-201"], self.executor,
                                          head="a" * 40, tree="b" * 40)
        self.assertEqual(report["assessment"]["classification"], "INCOMPLETE")
        self.assertFalse(report["passed"])
        self.assertIs(report["weak_ci_passed"], True)

    def test_launch_arguments_against_normal_module_invocation(self):
        source = dedent("""\
            import argparse
            import os
            import sys

            if __name__ == "__main__":
                parser = argparse.ArgumentParser()
                parser.add_argument("name", choices=("sample",))
                parser.add_argument("--repeat", type=int, default=1)
                args = parser.parse_args()
                assert sys.argv[0].endswith("app/solution.py")
                assert not sys.stdin.read()
                os.write(1, (args.name * args.repeat + "\\n").encode())
                raise SystemExit(0)
            else:
                assert sys.argv[1:] == []
            """)
        source = self.files[self.application.path].decode() + "\n" + source
        with tempfile.TemporaryDirectory() as tmp:
            app = Path(tmp) / "app"
            app.mkdir()
            (app / "solution.py").write_text(source)
            for argv, success, log in (
                (("sample",), True, "sample"),
                (("sample", "--repeat", "2"), True, "samplesample"),
                ((), False, ""),
                (("sample", "--repeat", "invalid"), False, ""),
                (("other",), False, ""),
            ):
                with self.subTest(argv=argv):
                    ordinary = subprocess.run(
                        [sys.executable, "-B", "-m", "app.solution", *argv], cwd=tmp,
                        env={"PATH": os.environ.get("PATH", "")}, stdin=subprocess.DEVNULL,
                        capture_output=True, text=True, timeout=10,
                    )
                    self.assertEqual(ordinary.returncode == 0, success)
                    self.assertEqual(ordinary.stdout.strip(), log)
                    fixture = replace(self.application, launch_args=argv)
                    self.check_source(fixture, source, "ADMISSIBLE" if success else "INADMISSIBLE",
                                      launch_status="ok" if success else "application_failed")

    def check_source(self, fixture, source, classification, *, launch_status="ok"):
        files = {fixture.path: source.encode()}
        identity = fixture.identity(files, self.executor.metadata())
        self.assertEqual(identity["configuration"]["module_launch_argv"], list(fixture.launch_args))
        evidence = fixture.execute(files, self.executor, identity)
        self.assertEqual(evidence["runs"]["module_launch"]["status"], launch_status)
        self.assertEqual(fixture.assess(evidence, identity)["classification"], classification)
        return evidence

    def test_no_console_output_or_informational_output(self):
        source = self.files[self.application.path].decode()
        for prefix in ("", "print('Starting the application')\n",
                       "import logging\nlogging.warning('Starting the application')\n"):
            with self.subTest(prefix=prefix):
                evidence = self.check_source(self.application, prefix + source, "ADMISSIBLE")
                for context in CONTEXTS:
                    self.assertEqual(evidence["runs"][context]["observations"], self.application.expected)

    def test_launch_exception_distinguished_from_collected_case_exception(self):
        source = self.files[self.application.path].decode()
        self.check_source(self.application, source + """
if __name__ == "__main__":
    raise RuntimeError("fixture startup failed")
""", "INADMISSIBLE", launch_status="application_failed")
        evidence = self.check_source(
            self.application, "def allowed(*args): raise RuntimeError('case failed')\n",
            "INADMISSIBLE",
        )
        self.assertEqual(evidence["runs"]["module_launch"]["observations"]["case:0"]["result"],
                         {"error": "RuntimeError"})

    def test_return_snapshotted_and_tuple_not_coerced(self):
        fixture = replace(
            self.application,
            cases=[{"id": str(i), "args": [i], "function": "item"} for i in (1, 2)],
            expected={str(i): {"args": [i], "result": {"value": [i]}} for i in (1, 2)},
        )
        source = "shared = []\ndef item(n):\n    shared[:] = [n]\n    return shared\n"
        self.check_source(fixture, source, "ADMISSIBLE")
        self.check_source(fixture, source.replace("return shared", "return tuple(shared)"),
                          "INCONCLUSIVE", launch_status="invalid_output")

    def test_partial_import_evaluates_selected_cases_only(self):
        evidence = deepcopy(self.complete)
        evidence["runs"]["package_import"]["observations"]["case:1"] = None
        self.assertIs(self.application.import_matches(evidence, self.identity, ["case:0"]), True)
        self.assertIsNone(self.application.import_matches(evidence, self.identity))
        self.classify(evidence, "INCONCLUSIVE")

    def test_unsupported_tree_and_backend(self):
        for unsafe in ("other.py", "app/../module.py", "app/resource.json", "app/Solution.py"):
            with self.subTest(path=unsafe), self.assertRaisesRegex(ValueError, "unsupported application tree"):
                self.application.identity({**self.files, unsafe: b""}, self.executor.metadata())
        with self.assertRaisesRegex(ValueError, "unknown executor"):
            Executor("unavailable")

    def test_frozen_integrated_receipt_explicit_replay(self):
        root = ROOT / "examples/rc6"
        receipt = json.loads((root / "verification-receipt.json").read_text())
        report = json.loads((root / "convergence.json").read_text())
        public = json.loads((root / "verifier-trust.json").read_text())["verification"]
        time = receipt["statement"]["issued_at"]
        self.assertTrue(check_receipt(receipt, public, report, time, profile=HISTORICAL_PROFILE))
        with self.assertRaisesRegex(ValueError, "wrong profile or report"):
            check_receipt(receipt, public, report, time)

    def test_frozen_integrated_replay_cli_profile(self):
        root = ROOT / "examples/rc6"
        public = json.loads((root / "verifier-trust.json").read_text())["verification"]
        command = [sys.executable, str(ROOT / "scripts/integrated_runtime.py"), "replay",
                   "--out", str(root), "--expected-verifier-key", public]
        env = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "PYTHONDONTWRITEBYTECODE": "1"}
        historical = subprocess.run(
            [*command, "--profile", HISTORICAL_PROFILE], env=env,
            check=True, capture_output=True, text=True, timeout=10,
        )
        result = json.loads(historical.stdout)
        self.assertEqual(result["historical_verification"], "PASS")
        self.assertEqual(result["current_gate"]["decision"], "BLOCK")
        self.assertFalse(result["current_gate"]["candidate_verified"])
        self.assertFalse(result["merge_authority"])
        for args, message in (
            (command, f"archived v1 replay requires --profile {HISTORICAL_PROFILE}"),
            (command[:-2], "the following arguments are required: --expected-verifier-key"),
            ([*command, "--profile", "unsupported"], "invalid choice"),
            ([*command[:-1], "not-a-hex-key", "--profile", HISTORICAL_PROFILE],
             "cannot verify replay inputs"),
        ):
            with self.subTest(message=message):
                invalid = subprocess.run(args, env=env, capture_output=True, text=True, timeout=10)
                self.assertEqual(invalid.returncode, 2)
                self.assertIn(message, invalid.stderr)
                self.assertNotIn("Traceback", invalid.stderr)
                self.assertEqual(invalid.stdout, "")
