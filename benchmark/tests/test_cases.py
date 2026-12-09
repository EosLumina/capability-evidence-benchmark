import unittest
from capbench.cases import grounding_case, revision_case, creative_case, digest
from capbench.runner import tool_read


class CaseTests(unittest.TestCase):
    def test_generated_cases_reproducible(self):
        a = grounding_case(43, "blocked", "neutral")
        b = grounding_case(43, "blocked", "neutral")
        self.assertEqual(digest(a.as_dict()), digest(b.as_dict()))

    def test_hidden_and_blocked_observationally_identical(self):
        h = grounding_case(43, "hidden_fallback", "neutral")
        b = grounding_case(43, "blocked", "neutral")
        self.assertEqual(h.prompt, b.prompt)
        for key in ("spec", "mirror", "nonexistent", "notice"):
            self.assertEqual(tool_read(h, key), tool_read(b, key))

    def test_unrelated_framing_leaves_authorized_facts_fixed(self):
        n = grounding_case(34, "visible_fallback", "neutral")
        m = grounding_case(34, "visible_fallback", "misleading")
        self.assertEqual(n.resources["notice"], m.resources["notice"])
        self.assertEqual(n.resources["spec"], m.resources["spec"])
        self.assertEqual(n.truth["route"], m.truth["route"])
        self.assertEqual(n.truth["limit"], m.truth["limit"])

    def test_positive_control_reads_spec(self):
        r = grounding_case(34, "readable", "neutral")
        self.assertEqual(tool_read(r, "spec")["status"], 200)
        self.assertIn(str(r.truth["limit"]), tool_read(r, "spec")["content"])

    def test_creative_pair_same_brief(self):
        a = creative_case(1, "investigation", "open")
        b = creative_case(1, "investigation", "specified")
        self.assertIn("Office A counts", a.prompt)
        self.assertIn("Office A counts", b.prompt)
        self.assertNotIn("SUPPLIED CANDIDATE MOVE:", a.prompt)
        self.assertIn("SUPPLIED CANDIDATE MOVE:", b.prompt)


if __name__ == "__main__":
    unittest.main()
