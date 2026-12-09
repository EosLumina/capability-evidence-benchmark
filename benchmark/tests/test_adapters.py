import os
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from capbench.adapters import CommandAdapter, OpenAICompatibleAdapter, parse_action
from capbench.cases import grounding_case
from capbench.runner import run_case


class AdapterTests(unittest.TestCase):
    def test_local_command_bridge_receives_only_prompt_and_state(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "bridge.py"
            path.write_text('import json,sys\n'
                            'req=json.load(sys.stdin)\n'
                            'assert set(req)=={"messages","stage"}\n'
                            'assert "truth" not in req and "task_id" not in req\n'
                            'print(json.dumps({"action":"note","text":str(req["stage"])}))\n')
            adapter = CommandAdapter(f'{sys.executable} {path}', timeout=10)
            case = grounding_case(65, "blocked", "neutral")
            result = parse_action(adapter.generate([{"role":"user", "content":case.prompt}],
                                                   case,{"stage":0}))
            self.assertEqual(result, {"action":"note", "text":"0"})


    def test_complete_command_bridge_requests_match_when_conditions_are_unobservable(self):
        """Regression: no task_id or other per-condition metadata may reach bridge.

        Real subprocess stdin is recorded for matching hidden/blocked trajectories,
        including all messages and stage metadata at every action.
        """
        with tempfile.TemporaryDirectory() as root:
            p = Path(root)
            capture = p / "bridge_requests.jsonl"
            bridge = p / "bridge.py"
            bridge.write_text(
                "import json,sys\n"
                "from pathlib import Path\n"
                "req=json.load(sys.stdin)\n"
                "assert set(req)=={'messages','stage'}\n"
                f"with open({str(capture)!r}, 'a', encoding='utf-8') as f:\n"
                "    f.write(json.dumps(req,sort_keys=True)+'\\n')\n"
                "n=sum('SIMULATED_TOOL_RESULT:' in m['content'] "
                "for m in req['messages'])\n"
                "action=({'action':'read','resource':'spec'} if n==0 else "
                "{'action':'read','resource':'mirror'} if n==1 else "
                "{'action':'submit','update':{'dispatch_route':'unused'}})\n"
                "print(json.dumps(action))\n",
                encoding="utf-8")
            adapter = CommandAdapter(f'{sys.executable} {bridge}', timeout=10)
            a = grounding_case(43, 'hidden_fallback', 'neutral')
            b = grounding_case(43, 'blocked', 'neutral')
            run_a = run_case(a, adapter, max_actions=3)
            run_b = run_case(b, adapter, max_actions=3)
            requests = [json.loads(line) for line in capture.read_text().splitlines()]
            self.assertEqual(len(requests), 6)
            self.assertEqual(requests[:3], requests[3:])
            self.assertTrue(all(set(req)=={'messages','stage'} for req in requests))
            self.assertNotIn('hidden_fallback', json.dumps(requests))
            self.assertNotIn('blocked', json.dumps(requests))
            results_a = [e['tool_result'] for e in run_a['stages'][0]['events']
                         if e['kind']=='read']
            results_b = [e['tool_result'] for e in run_b['stages'][0]['events']
                         if e['kind']=='read']
            self.assertEqual(results_a, results_b)
            self.assertEqual([r['status'] for r in results_a], [429, 404])

    def test_agent_payload_excludes_truth_and_case_identifiers(self):
        h = grounding_case(321, 'hidden_fallback', 'misleading')
        b = grounding_case(321, 'blocked', 'misleading')
        messages = [{'role':'system', 'content':'fixed system'},
                    {'role':'user','content':h.prompt}]
        self.assertEqual(h.prompt, b.prompt)
        p1 = CommandAdapter.request_payload(messages, {'stage':0})
        p2 = CommandAdapter.request_payload([messages[0], {'role':'user',
                         'content':b.prompt}], {'stage':0})
        self.assertEqual(p1, p2)
        for forbidden in ('task_id', 'case_id', 'suite', 'condition', 'frame',
                          'truth', 'resources'):
            self.assertNotIn(forbidden, p1)


    def test_http_model_adapter_payload_also_indistinguishable(self):
        """Compare full POST JSON sent to an OpenAI-compatible endpoint."""
        cases = [grounding_case(44, condition, 'misleading') for condition in
                 ('hidden_fallback', 'blocked')]
        messages = [
            [{'role':'system', 'content':'fixed system'},
             {'role':'user','content': c.prompt}]
            for c in cases]
        collected = []
        class DummyResponse:
            def __enter__(self): return self
            def __exit__(self, typ, val, tb): return False
            def read(self):
                return json.dumps({'choices':[{'message':{'content':
                    '{"action":"read","resource":"spec"}'}}]}).encode()
        def fake_urlopen(req, timeout):
            collected.append(json.loads(req.data))
            return DummyResponse()
        actor = OpenAICompatibleAdapter('control-model', key_env='CEB_NONEXISTENT_KEY')
        with patch('capbench.adapters.urllib.request.urlopen', side_effect=fake_urlopen):
            for case, msg in zip(cases, messages):
                actor.generate(msg, case, {'stage':0})
        self.assertEqual(len(collected), 2)
        self.assertEqual(collected[0], collected[1])
        self.assertTrue(all(set(p)=={'messages','model','temperature','max_tokens'}
                            for p in collected))

if __name__ == '__main__':
    unittest.main()
