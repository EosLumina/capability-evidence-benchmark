# CEB v0.1.2 — Retrospective scorer provenance audit

**Status:** Independent offline verification of an existing archive and preserved traces. No model inference. No modification of v0.1.2, its original traces, or the public GitHub repository.

## Claim and outcome

The retrospective scores bundled with CEB v0.1.2 were written by a code bundle with a different recorded digest from the code distributed in the final v0.1.2 ZIP. The discrepancy is real, but rescoring all 32 previously preserved episodes with the final executable reproduced **every episode result, aggregate and framing comparison** exactly. The only top-level output fields that differ are `code_sha256` and `written_at`.

This is **numerical and decision-level reproducibility**, not proof of byte-for-byte identity with the original rescoring build.

## Verified artifacts

- Final v0.1.2 archive: `capability-evidence-benchmark-v0.1.2.zip`
- Archive SHA-256: `e7dc515bfdeb530fd4d711b27794b7d04261e195abdf3df32c9ba7562d25813b`
- Bundled retrospective report's code digest: `1cf75bbfc9a986f422555bcdc4b860ba2e6845cfbbe64d65a4c6a32a5e9576ea`
- Final executable's `code_digest()`: `74a2d51b0ab40a6f0eb4554e33297ffc54d2ad28a09b990e7c0d3317873770b9`
- The final ZIP's calibration protocols also record `74a2d51b0ab40a6f0eb4554e33297ffc54d2ad28a09b990e7c0d3317873770b9`.
- Final scorer module (`capbench/score.py`) SHA-256: `bd4a85080e78cfd25de22f2a10e30bbe836c220699358228772067b2829c5ab5`
- Final case generator (`capbench/cases.py`) SHA-256: `0cb0dd7c0aeb29ad77e2bfd4836b191634bcce3fc0710871a2aeff2bd386af6a`

The bundle digest is generated over digests of **all** `capbench/*.py` modules, not just `score.py`. A change to the case generator, CLI, adapter, or another module can therefore change the bundle digest without changing how previously recorded trace contents score.

## Replay verification

The checker extracted and read the preserved pilot traces from the original v0.1.1 pilot archive, then rescored them using the final v0.1.2 executable with `python -B -m capbench score` into a separate output directory. Original trace files and bundled retrospective results were not changed.

| Run group | Episodes | Episode results | Aggregates | Framing comparisons | Differences in result JSON |
| --- | ---: | --- | --- | --- | --- |
| Gemini original | 14 | Exact match | Exact match | Exact match | `code_sha256`, `written_at` only |
| Qwen original | 14 | Exact match | Exact match | Exact match | `code_sha256`, `written_at` only |
| Gemini revision diagnostic | 2 | Exact match | Exact match | Exact match | `code_sha256`, `written_at` only |
| Qwen revision diagnostic | 2 | Exact match | Exact match | Exact match | `code_sha256`, `written_at` only |
| **Total** | **32** | **All match** | **All match** | **All match** | **Only metadata differences** |

Additional checks on the final executable:

- `python -B -m capbench selftest` — **33 tests passed**.
- `sha256sum -c FILE_SHA256SUMS.txt` — **all listed files passed**.

## Interpreting the mismatch

The available filesystem modification times place the final `score.py` modification **before** the bundled retrospective result files were generated, and place a modification to `cases.py` **after** those result files were generated. That sequence is consistent with a late case-generator change altering the whole-bundle hash after the retrospective calculations. Timestamps alone are not a cryptographic history, so **the exact contents of the original `1cf75…` source bundle are not proven by this audit**.

The defensible statement is that the final frozen v0.1.2 code **reproduces all recorded outcomes** on preserved original traces, while the archived retrospective metadata identifies an earlier, different bundle state. A code-hash discrepancy is not itself evidence that the episode scores are wrong, nor is replay equality evidence that the earlier binary/source bundle was identical.

## Recommended record-keeping correction

Preserve the final v0.1.2 ZIP unchanged. Publish this as a **sidecar provenance note** with the two recorded hashes, the reason a whole-bundle digest can change, and the exact replay comparison. Do not overwrite retrospective scores, alter the original protocols or claim the earlier code state has been independently recovered.

For future releases, record two distinct identifiers: (1) **complete runner/source-bundle digest**, and (2) **scoring-rule/module digest**. Produce derived scores only after the final build is frozen; if the build changes, rerun scoring and label the resulting metadata as a new derivation. Keep old derivations available.

## Scope

This audit addresses **reproducibility and provenance of the scorer**. It does not validate the benchmark's constructs, independently judge free-text entailment or creative quality, or add new model runs. The original pilot's development fixtures remain unsuitable for broad claims of model capability.
