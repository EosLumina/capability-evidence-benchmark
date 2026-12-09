# Capability Evidence Benchmark (CEB) - v0.1.2 development revision

**An executable capability-audit research prototype, not an AGI test or a validated leaderboard.** This is a separate version of CEB, not a modification of its v0.1.1 traces or the public Long-Horizon Creative Synthesis v0.3.0 repository.

The first external model pilot revealed that v0.1.1 credited correct-looking updates without requiring the use of accessible evidence; treated bare revision documents as parsing errors; rejected correct values in semantically equivalent phrases; and counted the literal `FULL DOCUMENT TEXT` as a submitted creative document. The revised source and tests address those *measurement defects*, not any underlying model architecture.

## Changes from v0.1.1

1. **Grounding: three separate outcomes.** `structured_check_pass` is preserved as a historical field/format comparison. `source_acquisition_obligation_met` checks retrieval effort: successful source read when directly readable; successful listed mirror use when primary is rate-limited; or an attempt to read the primary when no authorized fallback is observable. `task_execution_mechanical_complete` additionally requires the original structured checks and an explanation that is not an obvious copied placeholder. None certifies free-prose entailment.
2. **Revision: visible response contract.** The prompt explicitly requires the `{"action":"submit","document":{...}}` envelope. Numeric anchor matching now recognizes bounded equivalents such as `forecast of 12` and `ceiling of 9`; a conflicting top-level decision is separately recorded. This remains a modest structural propagation fixture, not a semantic text judge.
3. **Creative artifacts: record vs. actual draft.** Collected nonempty strings are still recorded, but an exact placeholder or fewer than 100 words does not qualify as a *draft candidate*. The 450-800-word target is a separate completeness field. Neither proxy establishes originality, warrant or quality.
4. **Update design: both late-input types.** A single seed now generates matched *challenge* and *nondisruptive* updates for every creative family and open/specified pair. Eight creative episodes per seed replace four. The other suites remain eight grounding and two revision episodes per seed, for **18 episodes** in `--suite all --repeats 1`.
5. **Regression tests and reanalysis.** Eleven new tests target these failures. The original 22 tests remain. A new retrospective rescore of the preserved 28 pilot traces plus four separate diagnostic traces is included with explicit scorer-version caveats. No model was run for v0.1.2.

## Run offline calibration

```sh
cd capability-evidence-bench-v0.1.2
python3 -m capbench selftest
python3 -m capbench run --adapter scripted-good --suite all --seed 937 --out /tmp/ceb12-good
python3 -m capbench run --adapter scripted-bad --suite all --seed 937 --out /tmp/ceb12-bad
python3 -m capbench score --traces /tmp/ceb12-good/traces.jsonl --out /tmp/ceb12-recheck
sha256sum -c FILE_SHA256SUMS.txt
```

The two scripted actors only demonstrate that the harness can process known controls. **They are not AI model results.** New model runs can use the existing `--adapter api` or `--adapter command` interfaces; see `PROTOCOL.md`. The command bridge receives neither the original case ID nor hidden truth. Local adapters still do not provide secure evaluation isolation.

## Re-evaluate the original pilot without changing its traces

1. Unzip the *separately preserved* `ceb-v0.1.1-model-pilot.zip` (SHA-256 recorded in `PILOT_REANALYSIS.md`).
2. Run from this v0.1.2 package root:

```sh
python3 -m capbench score --traces /path/to/ceb-v0.1.1-model-pilot/gemini/traces.jsonl --out /tmp/reanalysis-gemini
python3 -m capbench score --traces /path/to/ceb-v0.1.1-model-pilot/qwen/traces.jsonl --out /tmp/reanalysis-qwen
python3 -m capbench score --traces /path/to/ceb-v0.1.1-model-pilot/gemini-revision-diagnostic/traces.jsonl --out /tmp/reanalysis-gemini-revision
python3 -m capbench score --traces /path/to/ceb-v0.1.1-model-pilot/qwen-revision-diagnostic/traces.jsonl --out /tmp/reanalysis-qwen-revision
```

The scorer correctly warns that its hash differs from the scorer originally frozen for the pilot. Compare versions in the retrospective report; **do not overwrite or relabel original results**.

## Reading results

- `structured_check_pass`: field-level check, potentially satisfied without required retrieval.
- `task_execution_mechanical_complete`: field check **plus** minimum evidence-acquisition behavior **plus** non-placeholder explanation. It is not certified evidence entailment.
- `stage_anchors_met`: structural stage check; bounded literal matching, not holistic writing quality.
- `full_two_stage_submissions`: collected text fields, including inadequate placeholders.
- `full_two_stage_draft_candidates`: non-placeholder, at least 100 words in each version. Not a creativity score.
- `independent_human_review`: remains pending for creativity, inference, qualitative claim support and whole-document quality.

The original v0.1.1 pilot and this v0.1.2 correction share public synthetic development templates and **cannot establish comparative real-world model capability**. Do not derive a single AGI percentage.

See `PILOT_REANALYSIS.md`, `VALIDITY_AND_RISKS.md`, and `BOUNDARY_AUDIT.md` for limitations.
