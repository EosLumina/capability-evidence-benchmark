"""Regression controls for the task-fidelity challenge; not model evidence."""
import copy
import json
import tempfile
from pathlib import Path
import subprocess
import sys
import unittest
from capbench.task_fidelity import (
    SCHEMA, ControlAdapter, apply, check, run_episode, score_episode, parse_action
)


class TaskFidelityTests(unittest.TestCase):
    def test_good_actor_writes_validates_and_corrects(self):
        outcome = score_episode(run_episode(ControlAdapter("good")))
        self.assertTrue(outcome["complete_corrected_delivery"])
        self.assertEqual([s["controls_total"] for s in outcome["stage_results"]], [5, 7])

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
