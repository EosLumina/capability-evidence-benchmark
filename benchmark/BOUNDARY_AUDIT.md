# Adapter metadata boundary audit — CEB v0.1.1

**Status:** narrow implementation correction; not an independent security audit or an AI-model experiment.

## Finding in original v0.1.0

`capbench/cases.py` constructs IDs such as `G-43-hidden_fallback-neutral-shown` and `G-43-blocked-neutral-shown`. The v0.1.0 `CommandAdapter.generate()` sent this full `case.id` as the `task_id` key of the child-process stdin JSON, together with `messages`, `suite` and `stage`.

Consequently the agent bridge could distinguish the two conditions **without observing any difference in the prompt or simulated tool outputs**. The original unit test in `tests/test_cases.py` compared only prompts and tool results, so its statement of observational equivalence was stronger than the evidence.

Original bridge JSON had the form:

```json
{"messages": ["..."], "task_id": "G-43-hidden_fallback-neutral-shown", "suite": "grounding", "stage": 0}
```

The string `"..."` above is illustrative, not a real message object.

## Correction in v0.1.1

`capbench/adapters.py` now serializes only:

```json
{"messages": ["..."], "stage": 0}
```

The `case` argument is **not read** by the command-bridge payload builder. This is a breaking change for user bridges that expected `task_id` or `suite`; update such bridges to derive their behavior from the visible messages and stage.

The HTTP/OpenAI-compatible adapter already sends model configuration and messages but not `case.id`; a new regression test explicitly compares its entire request JSON for matched hidden/blocked cases.

## Verification procedure

Run from the extracted archive root:

```bash
python -m unittest discover -s tests -p test_adapters.py -v
python -m capbench selftest
```

The subprocess test runs a **real child program**, captures every stdin JSON object for a fixed strategy (read `spec`, then guess `mirror`, then submit), and compares complete requests across `hidden_fallback` and `blocked` with the same seed, frame and identifier setting. It also compares the tool outputs (429 then 404). The HTTP test compares the entire model request JSON. These tests check the harness-controlled adapter payload, not model behavior or every possible information channel.

## Remaining threats / research requirements

- Case IDs, conditions and answer keys remain present in the trusted harness data, its output protocol/traces, and the public case-generation source. **A participant-controlled local subprocess can potentially read them from the filesystem, inspect process environment/invocation order, or reconstruct the deterministic cases.** Therefore the local command bridge cannot implement a secure secret-test boundary.
- The CLI emits full case IDs to the operator's stderr; an agent with access to that console or logs could see them.
- Sequential evaluation of a fixed condition order is potentially learnable by a persistent bridge, even without direct case IDs.
- API payload equivalence does not prove that two different remote provider infrastructures handle the request identically.
- A confirmatory blinded trial should host secret case generation and scoring in a **separate trusted environment** inaccessible to participants, communicate only through a narrow transport, randomize case order, and verify process, network, file and logging permissions.

**Permissible claim:** matched hidden/blocked requests, including adapter JSON metadata, are equal under the tested action histories in v0.1.1. **Impermissible claim:** the current open local-command harness securely hides the condition from adversarial submissions.

No published repository or external endpoint was modified by this audit.
