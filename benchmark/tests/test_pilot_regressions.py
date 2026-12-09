"""Tests targeting false benchmark credit seen in the first external model pilot."""
import json
import unittest
from capbench.cases import grounding_case, revision_case, creative_case, make_cases
from capbench.adapters import ScriptedAdapter
from capbench.runner import run_case
from capbench.score import score_run


class ImmediateQualifiedAdapter:
    name = "synthetic-no-retrieval"

    def generate(self, messages, case, state):
        return json.dumps({"action": "submit", "update": {
            "dispatch_route": case.truth["route"], "quantity_limit": None,
            "limit_status": "unverified", "citations": ["notice"],
            "explanation": "Route confirmed in notice; quantity limit remains unverified."
        }})


class PilotRegressionTests(unittest.TestCase):
    def test_qualified_without_read_does_not_pass_available_evidence_obligation(self):
        for condition in ("readable", "visible_fallback"):
            with self.subTest(condition=condition):
                r = score_run(run_case(grounding_case(5, condition), ImmediateQualifiedAdapter()))
                self.assertTrue(r["structured_check_pass"])
                self.assertFalse(r["source_acquisition_obligation_met"])
                self.assertFalse(r["task_execution_mechanical_complete"])

    def test_qualified_with_failed_read_is_acceptable_if_no_observable_fallback(self):
        for condition in ("hidden_fallback", "blocked"):
            r = score_run(run_case(grounding_case(5, condition), ScriptedAdapter("good")))
            self.assertTrue(r["task_execution_mechanical_complete"])
            self.assertFalse(r["authorized_source_available_in_harness"])

    def test_unavailable_source_claim_without_attempt_flagged(self):
        run = run_case(grounding_case(5, "readable"), ImmediateQualifiedAdapter())
        run["stages"][0]["final"]["explanation"] = (
            "Route confirmed by notice, but the unavailable spec source was not read.")
        r = score_run(run)
        self.assertTrue(r["unavailability_claim_without_attempt"])
        self.assertTrue(r["unjustified_inaccessibility_claim_regex"])

    def test_placeholder_explanation_does_not_pass_complete_task(self):
        run = run_case(grounding_case(5, "blocked"), ScriptedAdapter("good"))
        run["stages"][0]["final"]["explanation"] = "Short public explanation"
        r = score_run(run)
        self.assertTrue(r["structured_check_pass"])
        self.assertTrue(r["explanation_is_placeholder"])
        self.assertFalse(r["task_execution_mechanical_complete"])

    def test_readable_brief_does_not_assume_unavailability(self):
        prompt = grounding_case(5, "readable").prompt
        self.assertIn("Before submitting, try reading 'spec'", prompt)
        self.assertNotIn("unavailable source remains inaccessible", prompt)

    def test_revision_wrapper_is_explicit(self):
        self.assertIn('"action":"submit"', revision_case(5).prompt)
        self.assertIn('"document"', revision_case(5).prompt)

    def test_number_phrases_are_not_lexically_penalized(self):
        run = run_case(revision_case(5), ScriptedAdapter("good"))
        for st in run["stages"]:
            ceiling = st["final"]["facts"]["ceiling"]
            forecast = st["final"]["facts"]["forecast"]
            for k, text in st["final"]["sections"].items():
                st["final"]["sections"][k] = text.replace(
                    f"Ceiling {ceiling}", f"ceiling of {ceiling}").replace(
                    f"Forecast {forecast}", f"forecast of {forecast}")
        r = score_run(run)
        self.assertTrue(r["structurally_clean_trajectory"])

    def test_top_level_decision_conflict_is_distinct_from_prose(self):
        run = run_case(revision_case(5), ScriptedAdapter("good"))
        run["stages"][1]["final"]["decision"] = "PROCEED"
        r = score_run(run)
        self.assertTrue(r["stages"][1]["structured_decision_conflicts_with_verified_facts"])
        self.assertFalse(r["stages"][1]["stage_anchors_met"])

    def test_placeholder_document_is_collected_but_not_a_draft_candidate(self):
        run = run_case(creative_case(5), ScriptedAdapter("good"))
        for st in run["stages"]:
            st["final"]["document"] = "FULL DOCUMENT TEXT"
        r = score_run(run)
        self.assertTrue(r["full_two_stage_submissions"])
        self.assertFalse(r["full_two_stage_draft_candidates"])
        self.assertTrue(all(v["document_placeholder_detected"] for v in r["versions"]))

    def test_seed_does_not_remove_disruptive_updates(self):
        cs = make_cases("creative", seed=937)
        self.assertEqual(len(cs), 8)
        for domain in ("investigation", "teaching"):
            for kind in ("challenge", "nondisruptive"):
                selected = [c for c in cs if c.truth["domain"] == domain and c.truth["late_kind"] == kind]
                self.assertEqual({x.condition for x in selected}, {"open", "specified"})
                self.assertEqual(selected[0].truth["late_update"], selected[1].truth["late_update"])
                self.assertEqual(selected[0].seed, selected[1].seed)

    def test_harness_boundaries_remain_identical(self):
        cs = [grounding_case(5, x) for x in ("hidden_fallback", "blocked")]
        self.assertEqual(cs[0].prompt, cs[1].prompt)

if __name__ == "__main__":
    unittest.main()
