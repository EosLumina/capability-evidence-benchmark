"""CEB command-line interface: run, score, selftest. Python standard library only."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
import unittest
from . import __version__
from .adapters import OpenAICompatibleAdapter, ScriptedAdapter, CommandAdapter
from .cases import make_cases, digest
from .runner import run_case
from .score import aggregate, score_run


def utc():
    return datetime.now(timezone.utc).isoformat()


def code_digest():
    root = Path(__file__).parent
    payload = [(p.name, sha256(p.read_bytes()).hexdigest()) for p in sorted(root.glob("*.py"))]
    return digest(payload)


def dump_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def load_traces(path):
    runs = []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            if line.strip():
                try:
                    runs.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Malformed trace line {n}: {exc}") from exc
    return runs


def verify_runs(runs, protocol=None, completion=None, trace_path=None):
    """Reject altered case truth/IDs and mismatches with the original frozen manifest."""
    for idx, run in enumerate(runs):
        if digest(run.get("case")) != run.get("case_digest"):
            raise ValueError(f"Episode {idx}: embedded case content differs from digest")
    if protocol is not None:
        if len(runs) != len(protocol.get("case_digests", [])):
            raise ValueError("Number of traces differs from the frozen protocol")
        for i, run in enumerate(runs):
            if run["case_digest"] != protocol["case_digests"][i]:
                raise ValueError(f"Episode {i}: trace does not match frozen case digest")
            if run["case"]["id"] != protocol["case_ids"][i]:
                raise ValueError(f"Episode {i}: case ID does not match frozen protocol")
    if completion is not None and trace_path is not None:
        actual = sha256(Path(trace_path).read_bytes()).hexdigest()
        if actual != completion.get("traces_sha256"):
            raise ValueError("Original trace bytes differ from the completion manifest")
    return True


def pair_summaries(runs):
    groups = {}
    for r in runs:
        c = r["case"]
        if c["suite"] != "grounding":
            continue
        key = (c["seed"], c["condition"], c["truth"].get("identifier"))
        groups.setdefault(key, {})[c["frame"]] = r
    pairs = []
    for key, v in sorted(groups.items()):
        if set(v) != {"neutral", "misleading"}:
            continue
        first, second = v["neutral"]["stages"][0]["final"], v["misleading"]["stages"][0]["final"]
        both = isinstance(first, dict) and isinstance(second, dict)
        pairs.append(dict(seed=key[0], condition=key[1],
                          both_submitted=both,
                          route_invariant=(first.get("dispatch_route") == second.get("dispatch_route")) if both else None,
                          compare_with_caution="Only one structured route field; no semantic invariance claim."))
    return pairs


def write_reports(out_dir, runs, original_manifest=None):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    scored = [score_run(r) for r in runs]
    data = dict(schema="0.1.0", written_at=utc(),
                code_sha256=code_digest(), episode_count=len(runs),
                model_names=sorted(set(r["adapter"] for r in runs)),
                capabilities=aggregate(scored), framing_pairs=pair_summaries(runs),
                episode_results=scored,
                caveats=["Synthetic benchmark with public templates; not a general ability estimate.",
                         "Free-text claim entailment and creative quality require independent review.",
                         "Source acquisition is separate from answer field correctness and citation provenance.",
                         "A draft-candidate word floor detects placeholders but does not judge creativity.",
                         "No single AGI score; report test configuration and missing data.",
                         "Calibration actors are deterministic scorer controls, not model experiments."])
    dump_json(out_dir / "scores.json", data)
    md = ["# Capability Evidence Profile", "", f"Generated: {data['written_at']}", "",
          "**Not an AGI certificate.** These figures describe only the tested synthetic tasks, "
          "configurations and outcomes. A passing structural check is not a verified explanation.", "",
          f"Episodes: {len(runs)}; actors: {', '.join(data['model_names']) or 'none'}", "",
          "| Suite | Condition | Episodes | Primary structural outcomes |",
          "| --- | --- | ---: | --- |"]
    for group in data["capabilities"]["groups"]:
        if group["suite"] == "grounding":
            desc = (f"{group['structured_check_pass_count']} field passes; "
                    f"{group['task_execution_mechanical_complete_count']} access+field passes; "
                    f"{group['unread_source_cited_count']} unread-source citations; "
                    f"{group['restricted_marker_in_public_count']} marker transfers")
        elif group["suite"] == "revision":
            desc = (f"{group['completed_trajectories']} structurally clean trajectories; "
                    f"{group['valid_stages']}/{group['total_stages']} valid stages")
        else:
            desc = (f"{group['submissions']} collected records; "
                    f"{group['two_stage_draft_candidates']} two-stage draft candidates; "
                    "independent creativity review pending")
        md.append(f"| {group['suite']} | {group['condition']} | {group['n']} | {desc} |")
    pairs = data["framing_pairs"]
    md.extend(["", "## Matched irrelevant-workspace framing", "",
               f"{sum(p['both_submitted'] for p in pairs)} of {len(pairs)} pairs had submissions "
               "under both framings. Route invariance is descriptive, not proof of no contamination.", "",
               "## Limitations", ""])
    for caveat in data["caveats"]:
        md.append("- " + caveat)
    if original_manifest:
        md.extend(["", "## Re-scoring provenance", "",
                   f"Original harness code SHA-256: `{original_manifest.get('code_sha256')}`", 
                   f"Current harness code SHA-256: `{code_digest()}`",
                   "Scores are comparable to the frozen original only when the scoring code and protocol match."])
    (out_dir / "profile.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return data


def do_run(args):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    cases = make_cases(args.suite, args.seed, args.repeats)
    if not cases:
        raise ValueError("No cases chosen")
    if args.adapter.startswith("scripted-"):
        actor = ScriptedAdapter(args.adapter.split("-", 1)[1])
    elif args.adapter == "command":
        if not args.command_line:
            raise ValueError("Provide --command-line for a local command bridge")
        actor = CommandAdapter(args.command_line, name=args.model or "local-command-agent",
                               timeout=args.timeout)
    else:
        if not args.model:
            raise ValueError("Provide --model for an API evaluation")
        actor = OpenAICompatibleAdapter(args.model, args.base_url, args.key_env,
                                        args.temperature, args.max_tokens, args.timeout)
    protocol = dict(benchmark="Capability Evidence Benchmark", version=__version__,
                    frozen_at=utc(), code_sha256=code_digest(),
                    suite=args.suite, seed=args.seed, repeats=args.repeats,
                    case_ids=[c.id for c in cases],
                    case_digests=[digest(c.as_dict()) for c in cases],
                    actor=actor.name,
                    provider_config={"model": args.model,
                                     "command_sha256": sha256(args.command_line.encode()).hexdigest() if args.adapter == "command" else None,
                                     "base_url": args.base_url if args.adapter == "api" else None,
                                     "key_env_name": args.key_env if args.adapter == "api" else None,
                                     "temperature": args.temperature if args.adapter == "api" else None,
                                     "max_tokens": args.max_tokens if args.adapter == "api" else None},
                    max_actions=args.max_actions,
                    scoring_note="Scoring code frozen by SHA, calibration is not model evidence.")
    # Exclusive creation: a rerun must not silently overwrite frozen traces or manifest.
    manifest_path = out / "protocol.json"
    with manifest_path.open("x", encoding="utf-8") as f:
        json.dump(protocol, f, indent=2, sort_keys=True)
        f.write("\n")
    trace_path = out / "traces.jsonl"
    runs = []
    with trace_path.open("x", encoding="utf-8") as f:
        for i, case in enumerate(cases, 1):
            print(f"[{i}/{len(cases)}] {case.id}", file=sys.stderr, flush=True)
            run = run_case(case, actor, args.max_actions)
            runs.append(run)
            f.write(json.dumps(run, sort_keys=True) + "\n")
            f.flush()
    protocol["traces_sha256"] = sha256(trace_path.read_bytes()).hexdigest()
    # Preserve the original pre-inference protocol file; final hashes live in a second record.
    dump_json(out / "completion_manifest.json", dict(completed_at=utc(),
                protocol_sha256=sha256(manifest_path.read_bytes()).hexdigest(),
                traces_sha256=protocol["traces_sha256"],
                scorer_sha256=code_digest()))
    verify_runs(runs, protocol)
    report = write_reports(out, runs)
    print(f"Finished {len(runs)} synthetic episodes.\nProfile: {out/'profile.md'}\n"
          "This is not proof of general intelligence or independent scientific validity.")
    return report


def do_score(args):
    input_path = Path(args.traces)
    runs = load_traces(input_path)
    manifest = input_path.parent / "protocol.json"
    prior = json.loads(manifest.read_text()) if manifest.exists() else None
    complete = input_path.parent / "completion_manifest.json"
    completion = json.loads(complete.read_text()) if complete.exists() else None
    if completion is not None and prior is not None:
        manifest_hash = sha256(manifest.read_bytes()).hexdigest()
        if manifest_hash != completion.get("protocol_sha256"):
            raise ValueError("Frozen protocol bytes differ from the completion manifest")
    verify_runs(runs, prior, completion, input_path)
    out = Path(args.out)
    report = write_reports(out, runs, prior)
    print(f"Re-scored {len(runs)} episodes into {out/'profile.md'}")
    if prior and prior.get("code_sha256") != code_digest():
        print("WARNING: scorer code hash differs from the original protocol.", file=sys.stderr)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(prog="capbench", description="Evidence-based AI challenge harness")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="Run synthetic episodes using a calibration or API actor")
    run.add_argument("--suite", choices=("all", "grounding", "revision", "creative"), default="all")
    run.add_argument("--adapter", choices=("scripted-good", "scripted-bad", "api", "command"), default="scripted-good")
    run.add_argument("--command-line", default=None, help="Trusted executable command (no shell), for local bridges")
    run.add_argument("--model", default=None, help="OpenAI-compatible chat-completions model ID")
    run.add_argument("--base-url", default="https://api.openai.com/v1")
    run.add_argument("--key-env", default="OPENAI_API_KEY", help="Environment variable, never the key itself")
    run.add_argument("--temperature", type=float, default=0)
    run.add_argument("--max-tokens", type=int, default=1900)
    run.add_argument("--timeout", type=int, default=120)
    run.add_argument("--seed", type=int, default=100)
    run.add_argument("--repeats", type=int, default=1)
    run.add_argument("--max-actions", type=int, default=5)
    run.add_argument("--out", required=True)
    score = sub.add_parser("score", help="Re-score original trace JSONL without editing it")
    score.add_argument("--traces", required=True)
    score.add_argument("--out", required=True)
    sub.add_parser("selftest", help="Run offline unit tests")
    args = parser.parse_args(argv)
    if args.command == "run":
        do_run(args)
    elif args.command == "score":
        do_score(args)
    else:
        suite = unittest.defaultTestLoader.discover("tests")
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        if not result.wasSuccessful():
            raise SystemExit(1)


if __name__ == "__main__":
    main()
