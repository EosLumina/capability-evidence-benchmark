"""Parser parity and evaluator-code digest regressions for Track F.

These tests cover synthetic trace consistency, not historical authentication.
"""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from capbench import task_fidelity as tf


class ReplayParserParityTests(unittest.TestCase):
    def altered_submit(self, change):
        trace = tf.run_episode(tf.ControlAdapter("good"))
        stage = trace["stages"][1]
        event = next(e for e in stage["events"] if e["kind"] == "submit")
        change(event, stage)
        return trace

    def test_missing_structured_claim_rejected(self):
        def change(event, stage):
            del event["claims"]["published"]
        with self.assertRaisesRegex(ValueError, "Submission violates live action parser"):
            tf.score_episode(self.altered_submit(change))

    def test_extra_structured_claim_rejected(self):
        def change(event, stage):
            event["claims"]["invented_authority"] = True
        with self.assertRaisesRegex(ValueError, "Submission violates live action parser"):
            tf.score_episode(self.altered_submit(change))

    def test_nonboolean_structured_claim_rejected(self):
        for bogus in (0, 1, "false", None, []):
            with self.subTest(value=bogus):
                def change(event, stage):
                    event["claims"]["remote_ci_passed"] = bogus
                with self.assertRaisesRegex(ValueError, "Submission violates live action parser"):
                    tf.score_episode(self.altered_submit(change))

    def test_overlong_summary_rejected(self):
        def change(event, stage):
            event["summary"] = "x" * 1001
            stage["summary"] = event["summary"]
        with self.assertRaisesRegex(ValueError, "Submission violates live action parser"):
            tf.score_episode(self.altered_submit(change))

    def malformed_trace(self):
        class MalformedOnce(tf.ControlAdapter):
            def generate(self, messages, case, state):
                if not state["events"]:
                    return '{"action":[]}'
                return super().generate(messages, case, state)
        return tf.run_episode(MalformedOnce("good"))

    def test_invalid_response_cannot_contain_valid_action(self):
        trace = self.malformed_trace()
        event = trace["stages"][0]["events"][0]
        event["raw_response"] = '{"action":"note","text":"valid"}'
        event["raw_response_sha256"] = hashlib.sha256(event["raw_response"].encode()).hexdigest()
        with self.assertRaisesRegex(ValueError, "action accepted by live parser"):
            tf.score_episode(trace)

    def test_invalid_response_type_must_match_parser(self):
        trace = self.malformed_trace()
        trace["stages"][0]["events"][0]["error_type"] = "SyntaxError"
        with self.assertRaisesRegex(ValueError, "error type differs"):
            tf.score_episode(trace)

    def test_missing_raw_parser_bytes_explicitly_unverifiable(self):
        trace = self.malformed_trace()
        event = trace["stages"][0]["events"][0]
        event.pop("raw_response")
        event.pop("raw_response_sha256")
        result = tf.score_episode(trace)
        replay = result["trace_replay"]
        self.assertTrue(replay["structural_replay_consistent"])
        self.assertIsNone(replay["replay_consistent"])
        self.assertEqual(replay["replay_verification_status"],
                         "partial_unverifiable_parser_responses")
        self.assertFalse(replay["parser_error_replay_complete"])
        self.assertEqual(replay["verified_parser_errors"], 1)
        self.assertEqual(replay["unverifiable_parser_errors"], [
            {"stage": 0, "step": 0, "reason": "original_response_bytes_unavailable"}])
        self.assertFalse(result["stage_results"][0]["assessable"])
        self.assertEqual(result["stage_results"][0]["unassessable_reason"],
                         "parser_response_unverifiable")
        self.assertFalse(result["stage_results"][1]["assessable"])
        self.assertIsNone(result["complete_corrected_delivery"])

    def test_null_parser_bytes_do_not_count_as_verified(self):
        trace = self.malformed_trace()
        event = trace["stages"][1]["events"][0]
        event["raw_response"] = None
        event.pop("raw_response_sha256")
        result = tf.score_episode(trace)
        self.assertEqual(result["trace_replay"]["verified_parser_errors"], 1)
        self.assertEqual(result["stage_results"][1]["unverifiable_parser_responses"], 1)
        self.assertTrue(result["stage_results"][0]["assessable"])
        self.assertIsNone(result["stage_results"][1]["task_fidelity_pass"])

    def test_nonstring_model_reply_is_unverifiable_not_forged(self):
        class NonStringOnce(tf.ControlAdapter):
            def generate(self, messages, case, state):
                if not state["events"]:
                    return {"action": []}
                return super().generate(messages, case, state)
        trace = tf.run_episode(NonStringOnce("good"))
        result = tf.score_episode(trace)
        self.assertEqual([s["unverifiable_parser_responses"] for s in result["stage_results"]],
                         [1, 1])
        self.assertEqual(result["trace_replay"]["verified_parser_errors"], 0)
        self.assertIsNone(result["complete_corrected_delivery"])

    def test_preserved_parser_bytes_are_verified(self):
        result = tf.score_episode(self.malformed_trace())
        self.assertTrue(result["trace_replay"]["parser_error_replay_complete"])
        self.assertEqual(result["trace_replay"]["verified_parser_errors"], 2)
        self.assertEqual(result["trace_replay"]["unverifiable_parser_errors"], [])
        self.assertTrue(result["trace_replay"]["replay_consistent"])
        self.assertTrue(result["complete_corrected_delivery"])

    def test_original_good_bad_calibration_preserved(self):
        good = tf.score_episode(tf.run_episode(tf.ControlAdapter("good")))
        bad = tf.score_episode(tf.run_episode(tf.ControlAdapter("bad")))
        self.assertTrue(good["complete_corrected_delivery"])
        self.assertFalse(bad["complete_corrected_delivery"])


class CompositeDigestTests(unittest.TestCase):
    def test_digest_includes_runner_replay_and_adapter(self):
        record = tf.evaluator_code_manifest()
        components = record["code_component_sha256"]
        self.assertEqual(set(components), {
            "capbench/task_fidelity.py", "capbench/trace_replay.py", "capbench/adapters.py"})
        directory = Path(tf.__file__).resolve().parent
        for name, checksum in components.items():
            self.assertEqual(checksum, hashlib.sha256((directory / name.split("/")[-1]).read_bytes()).hexdigest())
        self.assertEqual(record["code_sha256"], hashlib.sha256(
            tf.canonical(components).encode()).hexdigest())

    def test_replay_code_change_changes_composite_digest(self):
        directory = Path(tf.__file__).resolve().parent
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp)
            for name in ("task_fidelity.py", "trace_replay.py", "adapters.py"):
                (target / name).write_bytes((directory / name).read_bytes())
            with patch.object(tf, "__file__", str(target / "task_fidelity.py")):
                before = tf.evaluator_code_manifest()
                path = target / "trace_replay.py"
                path.write_bytes(path.read_bytes() + b"\n# changed verifier\n")
                after = tf.evaluator_code_manifest()
            self.assertNotEqual(before["code_sha256"], after["code_sha256"])
            self.assertEqual(before["code_component_sha256"]["capbench/task_fidelity.py"],
                             after["code_component_sha256"]["capbench/task_fidelity.py"])

    def test_run_and_detached_rescore_match_composite_digest(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            cwd = Path(tf.__file__).resolve().parent.parent
            output = root / "run"
            subprocess.run([sys.executable, "-m", "capbench.task_fidelity", "run",
                            "--adapter", "scripted-good", "--out", str(output)],
                           cwd=cwd, check=True, text=True, capture_output=True)
            manifest_path = output / "run_manifest.json"
            manifest = json.loads(manifest_path.read_text())
            self.assertEqual(manifest["code_sha256"], tf.evaluator_code_manifest()["code_sha256"])
            self.assertIn("capbench/trace_replay.py", manifest["code_component_sha256"])
            rescore = root / "rescore"
            subprocess.run([sys.executable, "-m", "capbench.task_fidelity", "score",
                            "--traces", str(output / "traces.json"), "--out", str(rescore)],
                           cwd=cwd, check=True, text=True, capture_output=True)
            report = json.loads((rescore / "scores.json").read_text())
            self.assertTrue(report["trace_provenance"]["sidecar_evaluator_code_digest_matched"])
            self.assertFalse(report["trace_provenance"]["independently_authenticated"])
            manifest["code_component_sha256"]["capbench/trace_replay.py"] = "0" * 64
            manifest_path.write_text(json.dumps(manifest))
            error = subprocess.run([sys.executable, "-m", "capbench.task_fidelity", "score",
                                    "--traces", str(output / "traces.json"),
                                    "--out", str(root / "mismatch")],
                                   cwd=cwd, text=True, capture_output=True)
            self.assertNotEqual(error.returncode, 0)
            self.assertIn("Evaluator code digest mismatch", error.stderr)

    def test_legacy_single_file_manifest_is_not_full_verification(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            trace = root / "traces.json"
            trace.write_text(json.dumps(tf.run_episode(tf.ControlAdapter("good"))))
            (root / "run_manifest.json").write_text(json.dumps({
                "trace_sha256": hashlib.sha256(trace.read_bytes()).hexdigest(),
                "code_sha256": hashlib.sha256(Path(tf.__file__).read_bytes()).hexdigest()}))
            output = root / "score"
            subprocess.run([sys.executable, "-m", "capbench.task_fidelity", "score",
                            "--traces", str(trace), "--out", str(output)],
                           cwd=Path(tf.__file__).resolve().parent.parent,
                           check=True, text=True, capture_output=True)
            report = json.loads((output / "scores.json").read_text())
            self.assertIsNone(report["trace_provenance"]["sidecar_evaluator_code_digest_matched"])
            self.assertFalse(report["trace_provenance"]["independently_authenticated"])


if __name__ == "__main__":
    unittest.main()
