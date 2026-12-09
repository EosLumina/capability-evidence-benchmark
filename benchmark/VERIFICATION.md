# Verification record: CEB v0.1.2

This file records **offline** checks of the corrected harness. No external model inference was performed for v0.1.2.

- Inspected first model pilot: 28 original synthetic model episodes and four separate revision diagnostic episodes; verified its archive manifest and additional plan/diagnostic checksum lists.
- Verified v0.1.1 original archive digest: `a4c80fc805c6a72e28600762c8373db9db19b849c7f8b3658090711455543879`.
- Preserved original raw traces. v0.1.2 re-scored them into a separate directory with warnings about modified scorer code.
- Added tests for source-access credit, fallback obligation, placeholder explanations, explicit revision envelope, numeric phrase variants, contradictory top-level decisions, creative placeholders, matched late-input coverage and hidden/blocked prompt equality.
- `python -m capbench selftest`: 33 tests passed.
- `python -m capbench run --adapter scripted-good --suite all --seed 937`: all 18 synthetic calibration episodes completed. Scripted-good is not an independent AI model.
- `python -m capbench run --adapter scripted-bad --suite all --seed 937`: completed the same 18 synthetic episodes, demonstrating known negative controls.
- `python -m capbench score` verified stored original trace integrity in all four external-pilot output folders and produced separate diagnostic profiles.
- New suite has eight grounding, two revision, and eight creative cases per seed. Creative cases include two update kinds for both domains and both open/specified commissions.

The packaged `FILE_SHA256SUMS.txt` is generated after documentation and files are finalized, excluding itself. Package extraction and checksum verification are repeated before delivery. This does not establish that scorer heuristics are unbiased or comprehensive.
