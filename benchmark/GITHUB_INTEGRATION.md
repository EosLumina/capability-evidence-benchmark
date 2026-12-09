# Suggested GitHub integration — NOT performed

The existing published [v0.3.0 research proposal](https://github.com/EosLumina/long-horizon-creative-synthesis/releases/tag/v0.3.0) should remain a frozen reference. Do not overwrite a published tag or rewrite its release assets to insert the prototype.

Suggested sequence:

1. Place this package on a new review branch, e.g. `proposal/capability-evidence-benchmark`, or in a distinct repository if a wider umbrella programme is desired. Require explicit owner approval first.
2. Open a discussion that the prototype is unvalidated and invites challenges to its construct, especially semantic entailment and creative judging.
3. Review privacy scope, licenses, model-provider restrictions, third-party terms, and independent test authorship. The public package contains only synthetic examples; real participant data require separate governance.
4. Add CI running `python -m unittest discover -s tests -v`, followed by scripted calibration. CI should not present those results as model evaluation.
5. Require independent pilot runs with a declared model endpoint. Preserve provider errors, logs, inference costs, original scorer and changes after the protocol is frozen.
6. Create a new versioned pre-release only after human review of the dataset rights, attribution and methods. Publish both supported and falsifying outcomes.

This is an implementation recommendation, not an authorized GitHub modification. No repository, discussion, issue or release was created by this prototype.

## Boundary note for review

The v0.1.1 correction removed a condition-leaking `task_id` from the local command adapter; v0.1.2 retains that fix. See `BOUNDARY_AUDIT.md` before publishing or accepting blind-submission claims. Do not overwrite v0.1.0 experimental records; retain both releases and version the protocol.
