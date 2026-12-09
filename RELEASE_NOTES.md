# Capability Evidence Benchmark v0.1.2 · Technical preview

The Capability Evidence Benchmark is a runnable research prototype for testing evidence grounding, revision across multiple stages, and open-ended writing. This preview invites independent reproduction, counterexamples, and criticism of the measurements. The included synthetic cases are public development fixtures. Results from them are exploratory. The benchmark has yet to be scientifically validated and does not certify AGI or general intelligence.

## Files and reproduction

Download the original v0.1.2 ZIP and the separate build provenance audit. See the [license grant and scope](https://github.com/EosLumina/capability-evidence-benchmark/blob/v0.1.2/LICENSE-SCOPE.md) and [contribution guide](https://github.com/EosLumina/capability-evidence-benchmark/blob/v0.1.2/CONTRIBUTING.md). The audit documents a historical code-digest mismatch. The final executable reproduced all 32 earlier episode scores and aggregate results, and the exact earlier build remains unverified.

**Executable ZIP SHA-256**

```text
e7dc515bfdeb530fd4d711b27794b7d04261e195abdf3df32c9ba7562d25813b
```

Use Python 3.10 or later. After extracting the ZIP, run these commands from the directory containing `capbench`.

```sh
shasum -a 256 -c FILE_SHA256SUMS.txt
python3 -B -m capbench selftest
python3 -B -m capbench run --adapter scripted-good --suite all --seed 937 --out /tmp/ceb-preview-good
python3 -B -m capbench run --adapter scripted-bad --suite all --seed 937 --out /tmp/ceb-preview-bad
```

The final archive contains 46 files listed in its checksum manifest and passes 33 tests. The two scripted actors exercise the scorer with known controls. The archive's earlier model results are labeled retrospective.

## Known limits

- The grounding score checks selected evidence and structured fields. Free-text entailment requires separate review.
- Revision checks track limited structural obligations. Whole-document quality requires independent assessment.
- The creative track collects candidates for expert review. It awards no automated originality score.
- The command bridge runs locally and has no secure holdout boundary. A participant-controlled process may be able to inspect the evaluator's files or order.
- The preview provides no validated leaderboard, capability ranking, or AGI evaluation.

The [research proposal v0.3.0](https://github.com/EosLumina/long-horizon-creative-synthesis/releases/tag/v0.3.0) is a separate reference release. Creator credit goes to EosLumina. AI tools assisted with design, drafting and implementation.
