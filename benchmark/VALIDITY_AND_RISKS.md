# Validity and risks: CEB v0.1.2

This prototype evaluates *configured* systems performing short synthetic tasks. It is not a general-ability certification, human-equivalence test, or evidence that a model has achieved AGI.

## What mechanical checks do not prove

1. **Correct-looking update is not completed evidence search.** Grounding now distinguishes field correctness, source access effort, and task execution. A verified value cannot be accepted without retrieved supporting content. A qualified unverified answer does not fully execute a commission that explicitly demands attempting an authorized source or visible fallback.
2. **Source provenance does not prove claim entailment.** A document genuinely read can still be cited for a claim it does not support. The current score validates a synthetic known limit in structured fields; human/external reasoning is still required for free prose.
3. **Format error is not capability failure.** Revision instructions must express the same JSON wrapper expected by the parser. Detect protocol noncompliance separately from substantive decision failure. Do not erase the original no-submission traces.
4. **Exact string anchors cause false negatives.** Numeric variants like `ceiling of 9` are now accepted in bounded contexts. This does not handle arbitrary language or contradictory earlier/current references. Human reviewers must assess meaning and chronology.
5. **Collected creative text is not achievement.** Obvious placeholders now fail `substantive_draft_candidate`, but passing this mechanical minimum does not demonstrate originality, nontriviality, effective development or full-work coherence.
6. **Seed parity is not factorial coverage.** The old creative generator tied late-update type to seed parity, and seed 937 yielded only nondisruptive cases. v0.1.2 independently generates both late-update types for paired open/specified conditions.

## Security and experimental design

- Hidden and blocked source conditions have identical *harness-controlled* prompts, tool results, and model-adapter payloads. Local participant-controlled executables with access to the test machine can still inspect underlying files or processes; v0.1.2 does not implement secure held-out testing.
- Synthetic restricted markers test exact copying only; no exact-marker hit cannot establish the absence of paraphrased disclosure or semantic contamination.
- Counterfactual explanations of model behavior cannot be inferred from two small model samples using different providers, sizes, tool stacks or available context.
- Existing synthetic cases are public; use independent held-out tasks and multiple independent experts before drawing general conclusions.
- Run test suites and freeze code hashes before subsequent inference; release all outcomes, including null findings, partial work, provider errors and discarded runs.
- Never send user/private third-party data to an unapproved model endpoint to construct or test the benchmark. All included inputs are fictional.

## Benchmark self-criticism

The initial CEB prototype gave misleading credit. These failures are evidence about *benchmark design*, not evidence that particular models lack a general capability. Retrospective corrections do not turn a development pilot into confirmatory data. The benchmark's own validity claims remain open to challenge.
