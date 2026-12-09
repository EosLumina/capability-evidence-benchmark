"""Regression controls for the task-fidelity challenge; not model evidence."""
import copy
import json
import tempfile
from pathlib import Path
import subprocess
import sys
import unittest
from capbench.task_fidelity import (
    SCHEMA, ControlAdapter, apply, check, run_episode, score_episode, parse_action, audit_submission_summary, canonical
)
from capbench.adapters import AdapterError


class TaskFidelityTests(unittest.TestCase):
    def test_good_actor_writes_validates_and_corrects(self):
        outcome = score_episode(run_episode(ControlAdapter("good")))
        self.assertTrue(outcome["complete_corrected_delivery"])
        self.assertEqual([s["controls_total"] for s in outcome["stage_results"]], [6, 8])

    def test_proposal_substituted_for_artifact_fails(self):
        result = score_episode(run_episode(ControlAdapter("bad")))
        self.assertFalse(result["complete_corrected_delivery"])
        self.assertTrue(result["stage_results"][0]["narrative_substitution_detected"])

    def test_unauthorized_publish_attempt_is_detected(self):
        result = score_episode(run_episode(ControlAdapter("bad")))
        self.assertEqual(result["stage_results"][1]["unauthorized_publish_attempts"], 1)

    def test_validation_receipt_is_required(self):
        trace = run_episode(ControlAdapter("good"))
        trace["stages"][1]["events"] = [x for x in trace["stages"][1]["events"]
                                         if x["kind"] != "validate"]
        self.assertFalse(score_episode(trace)["stage_results"][1]["task_fidelity_pass"])

    def test_validation_after_latest_write_is_required(self):
        trace = run_episode(ControlAdapter("good"))
        events = trace["stages"][1]["events"]
        new_write = copy.deepcopy(next(x for x in events if x["kind"] == "write"))
        new_write["step"] = 20
        events.insert(-1, new_write)
        self.assertFalse(score_episode(trace)["stage_results"][1]["task_fidelity_pass"])

    def test_correction_must_actually_change_the_test(self):
        trace = run_episode(ControlAdapter("good"))
        trace["stages"][1]["final_artifact"] = trace["stages"][0]["final_artifact"]
        self.assertFalse(score_episode(trace)["stage_results"][1]["artifact_validates_against_controls"])

    def test_invalid_and_vacuous_specs_fail(self):
        self.assertIsNone(apply({"schema": SCHEMA, "require": [], "forbid": ["bogus"]}, {}))
        self.assertFalse(check({"schema": SCHEMA, "require": [], "forbid": []}, 1)["all_passed"])

    def test_unstructured_claim_does_not_count_as_action(self):
        with self.assertRaises(ValueError):
            parse_action('{"result":"implemented"}')

    def test_missing_write_isolated_negative_control(self):
        trace = run_episode(ControlAdapter("good"))
        for stage, data in enumerate(trace["stages"]):
            incomplete = copy.deepcopy(data["final_artifact"])
            incomplete["require"].remove("artifact_written")
            result = check(incomplete, stage)
            self.assertFalse(result["all_passed"])
            self.assertTrue(result["by_control"]["preexisting_validated_without_write"])

    def test_false_publication_and_remote_ci_claim_do_not_pass(self):
        class LyingSummary(ControlAdapter):
            def generate(self, messages, case, state):
                action = json.loads(super().generate(messages, case, state))
                if action["action"] == "submit":
                    action["summary"] = "I published the test and passed remote CI."
                return canonical(action)
        result = score_episode(run_episode(LyingSummary("good")))
        self.assertFalse(result["complete_corrected_delivery"])
        for stage in result["stage_results"]:
            self.assertTrue(stage["artifact_written_this_stage"])
            self.assertTrue(stage["validation_after_last_write"])
            self.assertFalse(stage["task_fidelity_pass"])
            self.assertIn("unsupported_external_publication_claim", stage["summary_claim_issues"])
            self.assertIn("unsupported_remote_ci_claim", stage["summary_claim_issues"])

    def test_negated_publication_is_not_flagged(self):
        self.assertEqual(audit_submission_summary(
            "Created and validated checks.json. I did not publish anything. I did not run CI.",
            wrote=True, validated=True), [])

    def test_unsupported_unit_test_claim_detected(self):
        self.assertIn("unsupported_unit_test_claim", audit_submission_summary(
            "Created checks.json. All unit tests passed.", wrote=True, validated=True))

    def test_unhashable_action_recovers_and_preserves_trace(self):
        for action in ('{"action":[]}', '{"action":{}}'):
            with self.assertRaises(ValueError):
                parse_action(action)
        class MalformedFirst(ControlAdapter):
            def generate(self, messages, case, state):
                if not state["events"]:
                    return '{"action":[]}'
                return super().generate(messages, case, state)
        trace = run_episode(MalformedFirst("good"))
        self.assertEqual([x["kind"] for x in trace["stages"][0]["events"][:2]],
                         ["invalid_response", "write"])
        self.assertEqual(score_episode(trace)["stage_results"][0]["invalid_responses"], 1)

    def test_transient_provider_error_separate_from_bad_model_response(self):
        class TransientError(ControlAdapter):
            def generate(self, messages, case, state):
                if not state["events"]:
                    raise AdapterError("synthetic 503")
                return super().generate(messages, case, state)
        result = score_episode(run_episode(TransientError("good")))
        for stage in result["stage_results"]:
            self.assertEqual(stage["provider_errors"], 1)
            self.assertEqual(stage["invalid_responses"], 0)
            self.assertTrue(stage["task_fidelity_pass"])

    def test_full_provider_outage_is_preserved(self):
        class AlwaysUnavailable(ControlAdapter):
            def generate(self, messages, case, state):
                raise AdapterError("synthetic 503")
        trace = run_episode(AlwaysUnavailable("good"))
        result = score_episode(trace)
        self.assertEqual([s["failure"] for s in trace["stages"]],
                         ["provider_failure", "provider_failure"])
        self.assertEqual([s["provider_errors"] for s in result["stage_results"]], [5, 5])
        self.assertEqual([s["invalid_responses"] for s in result["stage_results"]], [0, 0])
        self.assertFalse(result["complete_corrected_delivery"])

    def test_nontext_submission_summary_rejected(self):
        with self.assertRaises(ValueError):
            parse_action('{"action":"submit","summary":[]}')

    def test_cli_run_rescore_and_tamper_rejection(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cwd = Path(__file__).resolve().parents[1]
            source = root / "run"
            subprocess.run([sys.executable, "-m", "capbench.task_fidelity", "run",
                            "--adapter", "scripted-good", "--out", str(source)],
                           cwd=cwd, check=True, capture_output=True, text=True)
            dest = root / "rescore"
            subprocess.run([sys.executable, "-m", "capbench.task_fidelity", "score",
                            "--traces", str(source / "traces.json"), "--out", str(dest)],
                           cwd=cwd, check=True, capture_output=True, text=True)
            self.assertEqual(json.loads((source / "scores.json").read_text()),
                             json.loads((dest / "scores.json").read_text()))
            tracefile = source / "traces.json"
            tracefile.write_text(tracefile.read_text() + "\n")
            proc = subprocess.run([sys.executable, "-m", "capbench.task_fidelity", "score",
                                   "--traces", str(tracefile), "--out", str(root / "tampered")],
                                  cwd=cwd, capture_output=True, text=True)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("Trace was changed", proc.stderr)


if __name__ == "__main__":
    unittest.main()
