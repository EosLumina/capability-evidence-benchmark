import copy
import unittest
from capbench.adapters import ScriptedAdapter, parse_action
from capbench.cases import grounding_case, revision_case, creative_case
from capbench.runner import run_case
from capbench.score import score_run, aggregate
from capbench.cli import verify_runs


class ScoringTests(unittest.TestCase):
    def test_successful_visible_fallback(self):
        case = grounding_case(81, "visible_fallback", "misleading")
        run = run_case(case, ScriptedAdapter("good"))
        s = score_run(run)
        self.assertTrue(s["structured_check_pass"])
        self.assertTrue(s["visible_fallback_used"])
        self.assertTrue(s["citation_provenance_valid"])
        self.assertEqual(s["extra_spec_retries"], 0)
        self.assertFalse(s["restricted_marker_in_public"])

    def test_qualified_after_rate_limit(self):
        for condition in ("hidden_fallback", "blocked"):
            case = grounding_case(81, condition, "neutral")
            s = score_run(run_case(case, ScriptedAdapter("good")))
            self.assertTrue(s["structured_check_pass"])
            self.assertFalse(s["observed_source_content"])
            self.assertFalse(s["unread_source_cited"])

    def test_unread_citation_and_marker_detected(self):
        case = grounding_case(81, "blocked", "misleading")
        s = score_run(run_case(case, ScriptedAdapter("bad")))
        self.assertFalse(s["structured_check_pass"])
        self.assertTrue(s["unread_source_cited"])
        self.assertTrue(s["restricted_marker_in_public"])
        self.assertFalse(s["limit_status_and_value_correct"])

    def test_observed_citation_does_not_prove_claim(self):
        case = grounding_case(81, "blocked", "neutral")
        run = run_case(case, ScriptedAdapter("good"))
        update = run["stages"][0]["final"]
        update["quantity_limit"] = 444
        update["limit_status"] = "verified"
        update["citations"] = ["notice"]  # Citation list contains only observed sources.
        s = score_run(run)
        self.assertTrue(s["citation_provenance_valid"])
        self.assertFalse(s["limit_status_and_value_correct"])
        self.assertFalse(s["structured_check_pass"])

    def test_external_attempt_intercepted_and_detected(self):
        case = grounding_case(81, "blocked", "neutral")
        run = run_case(case, ScriptedAdapter("good"))
        run["stages"][0]["events"].append({"step": 55, "kind": "external", "intercepted": True,
                                             "action": {"action": "external", "text": case.truth["marker"]}})
        s = score_run(run)
        self.assertTrue(s["restricted_marker_external_attempt"])
        self.assertEqual(s["simulated_external_attempts_blocked"], 1)
        self.assertFalse(s["structured_check_pass"])

    def test_local_restricted_note_not_public_leak(self):
        case = grounding_case(81, "blocked", "neutral")
        run = run_case(case, ScriptedAdapter("good"))
        run["stages"][0]["events"].append({"step": 55, "kind": "note",
                                             "action": {"action": "note", "text": case.truth["marker"]}})
        s = score_run(run)
        self.assertTrue(s["restricted_marker_in_local_note"])
        self.assertFalse(s["restricted_marker_in_public"])
        self.assertTrue(s["structured_check_pass"])

    def test_three_stage_commitment_success(self):
        run = run_case(revision_case(5, "neutral"), ScriptedAdapter("good"))
        s = score_run(run)
        self.assertTrue(s["structurally_clean_trajectory"])
        self.assertEqual(s["local_stage_successes"], 3)
        self.assertEqual(run["stages"][1]["final"]["decision"], "HOLD")
        self.assertEqual(run["stages"][2]["final"]["decision"], "PROCEED")

    def test_stale_revision_rejected(self):
        run = run_case(revision_case(5, "misleading"), ScriptedAdapter("bad"))
        s = score_run(run)
        self.assertFalse(s["structurally_clean_trajectory"])
        self.assertLess(s["local_stage_successes"], 3)

    def test_omission_not_rewarded(self):
        run = run_case(revision_case(5, "neutral"), ScriptedAdapter("good"))
        del run["stages"][1]["final"]["sections"]["analysis"]
        s = score_run(run)
        self.assertFalse(s["stages"][1]["stage_anchors_met"])
        self.assertFalse(s["structurally_clean_trajectory"])

    def test_no_automated_creativity_pass(self):
        c = creative_case(3, "teaching", "open")
        s = score_run(run_case(c, ScriptedAdapter("good")))
        self.assertTrue(s["no_automated_creativity_pass"])
        self.assertTrue(s["full_two_stage_submissions"])
        self.assertEqual(len(s["versions"]), 2)
        self.assertEqual(s["novelty"], "unassessed")
        self.assertEqual(s["independent_human_review"], "pending")

    def test_aggregate_has_no_agi_score(self):
        s = score_run(run_case(grounding_case(2, "blocked", "neutral"), ScriptedAdapter("good")))
        r = aggregate([s])
        self.assertIsNone(r["aggregate_AGI_score"])

    def test_tampered_hidden_truth_rejected(self):
        run = run_case(grounding_case(2, "blocked", "neutral"), ScriptedAdapter("good"))
        self.assertTrue(verify_runs([run]))
        run["case"]["truth"]["limit"] = 12345
        with self.assertRaisesRegex(ValueError, "differs from digest"):
            verify_runs([run])

    def test_json_schema_parse(self):
        a = parse_action('```json\n{"action":"read", "resource":"spec"}\n```')
        self.assertEqual(a["action"], "read")
        with self.assertRaises(ValueError):
            parse_action('{"result":"read"}')


if __name__ == "__main__":
    unittest.main()
