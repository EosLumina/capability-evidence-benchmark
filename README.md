# Capability Evidence Benchmark

**v0.1.2 technical preview**

Capability Evidence Benchmark is an open research prototype designed to expose the difference between apparent task success and demonstrated reliability. It has yet to be scientifically validated. It does not certify AGI or general intelligence.

The benchmark runs synthetic exercises in evidence grounding and revision, and collects creative drafts for independent review. Automated checks cover designated structured fields and limited requirements. Independent assessments are needed for claim support, whole-document quality and originality.

## Run the offline checks

Use Python 3.10 or later. From the [benchmark directory](benchmark/), run:

```sh
shasum -a 256 -c FILE_SHA256SUMS.txt
python3 -B -m capbench selftest
python3 -B -m capbench run --adapter scripted-good --suite all --seed 937 --out /tmp/ceb-preview-good
```

The scripted actors test the harness. Public cases are development material. Treat model runs on these cases as exploratory and retain complete authorized traces, model and adapter settings, and endpoint errors.

The [v0.1.2 technical preview](https://github.com/EosLumina/capability-evidence-benchmark/releases/tag/v0.1.2) contains the original executable ZIP. The [release notes](RELEASE_NOTES.md) give its SHA-256 and reproduction instructions. The [provenance audit](BUILD_PROVENANCE_AUDIT.md) explains why the earlier retrospective reports and the final executable record different build digests even though all 32 episode outcomes reproduce.

## Help us challenge the way AI capabilities are measured

We welcome independent reproduction, counterexamples, criticism and improvements. Show us a false pass, false failure, information leak, or invalid assumption, and include enough detail for someone else to reproduce it. See the [contribution guide](CONTRIBUTING.md) and join [GitHub Discussions](https://github.com/EosLumina/capability-evidence-benchmark/discussions).

## Attribution and licenses

**Creator:** EosLumina. AI tools assisted with benchmark design, drafting, and implementation. See the [license grant and scope](LICENSE-SCOPE.md).
