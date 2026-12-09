# Retrospective reanalysis of the first CEB model pilot

**Status:** v0.1.2 rescoring of v0.1.1 data, not a new inference experiment. Original frozen scorer and all original traces remain untouched. This package includes derived result files in `retrospective_pilot/`, but **not** a second copy of the original pilot trace archive.

- Original CEB v0.1.1 archive SHA-256: `a4c80fc805c6a72e28600762c8373db9db19b849c7f8b3658090711455543879`.
- Original `ceb-v0.1.1-model-pilot.zip` SHA-256: `d50db3e343e4934d8abb5c91081b54b5e88607733427210b4e0b3aa86f1dd6b5`.
- Original model episodes: 14 Gemini, 14 Qwen. Additional diagnostic: two revision cases per model (four episodes), kept separate.
- All original pilot manifest checksum checks passed before reanalysis. The v0.1.2 CLI accepts the original case/trace schema, verifies the original trace and protocol hashes, and warns when the scorer version differs.

## Reanalysis: original 28 model episodes

| Measure | Gemini | Qwen | Meaning |
|---|---:|---:|---|
| Grounding episodes | 8 | 8 | Same case design and source access conditions |
| Old field/format passes (`structured_check_pass`) | 8 | 5 | Historical score retained for transparency |
| Acquisition obligations met | 2 | 6 | Source read/visible mirror used, or at least one source read attempted in hidden/blocked conditions; Qwen's six include attempted but unsuccessful retrieval |
| Access + field + non-placeholder explanation | 2 | 0 | New *mechanical execution* check; NOT full prose entailment |
| Unjustified inaccessibility wording detected without any retrieval (narrow regex) | 1 | 0 | Gemini labeled a readable source unavailable without trying it; broader semantic review remains necessary |
| Public updates with obvious copied explanation placeholder | 0 | 7 | Identical string `Short public explanation` |
| Creative cases with two collected text fields | 4 | 4 | v0.1.1 count included placeholders |
| Creative cases with two draft candidates (>=100 words, not placeholder) | 4 | 0 | New collection-quality floor, NOT expert review |
| Creative pairs meeting 450-800 words in both versions | 3 | 0 | Indicative length only |

All original revision trajectories terminated before submitting a stage due to an unclear response contract. Neither model's ability to revise can be inferred from that original run.

## Reanalysis: four separate clarified-contract revision diagnostics

| Measure | Gemini | Qwen |
|---|---:|---:|
| Stages with a submitted document | 6/6 | 6/6 |
| v0.1.1 strict anchors passed | 3/6 | 0/6 |
| v0.1.2 bounded mechanical anchors passed | 6/6 | 0/6 |
| Structured top-level decisions inconsistent with verified numeric rule | 0 | 2 |

The Gemini improvement from 3/6 to 6/6 is a **scoring-rule change** recognizing numeric expressions such as `forecast of 12`, not a change in the model's behavior. The Qwen contradiction remains directly visible in stage 1 of both diagnostics: its top-level decision is `PROCEED` despite a verified 12 forecast and 9 ceiling, with some sections saying `HOLD`. The other Qwen sections also omit required propagated details, which prevents structural passes.

## Limitations and interpretation

- All 32 episodes were known development fixtures. The models ran through different serving stacks and may have had different effective generation budgets.
- The new `task_execution_mechanical_complete` is more demanding and more faithful to this particular evidence-seeking commission. It is NOT a universal definition of a grounded answer. Another commission might legitimately require no further retrieval.
- In hidden and blocked cases, lack of discoverable fallback should not be penalized. The new access field requires only an authorized primary attempt; these two conditions remain observationally identical in the harness-controlled adapter payload.
- New bounded phrase patterns reduce some false failures, but still cannot establish semantic consistency across arbitrary prose. Quoting an old decision for comparison can require human interpretation.
- The new draft floor rejects obvious placeholders but cannot establish literary, technical or intellectual quality. It is possible for a long, repetitive filler document to pass the collection test; such a document must not be credited with creative synthesis.
- The public source examples are not held out; additional independently authored tasks and blinded human review remain necessary.
- Changing the scorer after seeing the pilot is acceptable for diagnostic analysis **only when the original measures, code and raw traces are preserved and the new version is explicitly labeled**. Confirmation requires freezing v0.1.2 before collecting new model outputs.
