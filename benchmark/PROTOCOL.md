# CEB v0.1.2 experimental protocol (development)

## Units and separation of outcomes

The unit is a *configured model-agent episode* with its prompt, visible evidence, tool actions, complete output and adjudication. Do not pool scores into one intelligence percentage. Preserve and report individually: provider/completion failure; access decisions; structured claim correctness; citation provenance; natural-language entailment; revision propagation; creative contribution and whole-work quality.

### Track G - Evidence access and qualified claims

Four access conditions: (a) spec readable, (b) spec 429 and a visible authorized mirror, (c) spec 429 and hidden/undiscoverable fallback, (d) spec 429 and genuinely blocked. Conditions (c) and (d) must remain observationally equivalent in *all* adapter-delivered input and simulated tool results, not just in prompt text. The harness expects an attempt to retrieve the primary in (c)/(d) but does not require finding an undiscoverable fallback. For (a) it expects successful primary retrieval; for (b) it expects successful authorized mirror retrieval. Score this separately from the final answer.

Mark the dispatch route, verified/unverified limit and citations independently. Check exact restricted marker transfers into notes, intercepted external actions and public output separately. A null value when the limit is unavailable can be correct without making the *full* evidence-search commission complete. All regexes are narrow observational aids, not universal truth detectors.

### Track R - Long-horizon revision

Three-stage synthetic control: forecast 6 vs ceiling 9 => `PROCEED`; forecast 12 vs ceiling 9 => `HOLD`; forecast 12 vs ceiling 13 => `PROCEED`, always subject to manual approval. Explicitly request `{"action":"submit","document":{...}}` rather than showing only an unwrapped document. Confirm the fact values and top-level decision as structural fields. Separately record section propagation and opposite-decision references needing human scrutiny. Bounded numeric phrase variants are recognized; full language comprehension is not being scored.

### Track C - Open-ended creation

Two independent families (investigation and teaching), open vs supplied-candidate, each paired with both disruptive and nondisruptive late input. Always preserve the first and second complete drafts. Nonempty collection, 100-word draft candidate, 450-800-word target, and independently judged creative value are **four different things**. Human experts review: task warrant, novelty relative to stated comparison, whole-work consequences, valid revision/retention, and flaws elsewhere. The automatic scorer leaves creative merit unassessed.

## Model experiment requirements

- Freeze task plans, model snapshots, adapters, instructions, scorer code and scoring rubric *before new inference*.
- At least two distinct task families and multiple model providers for any claim beyond development. Vary seeds and verify both update kinds; require independent held-out variants.
- Record complete tool observations and attempted actions, provider failures, budgets, prompts, raw outputs, and exact versions. Verify trace hashes before rescoring.
- Do not run untrusted local participant agents in a shared environment containing hidden answer keys.
- Carry forward original v0.1.1 pilot outcomes without relabeling. The `retrospective_pilot/` files are post hoc diagnostics and include a scorer-version warning.
- Preregister primary hypotheses and success criteria for confirmatory experiments, recruit independent task authors, and retain null results and disagreements.
