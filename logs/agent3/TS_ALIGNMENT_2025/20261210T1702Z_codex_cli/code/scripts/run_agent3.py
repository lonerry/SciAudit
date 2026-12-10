r"""Frozen, auditable execution of the existing three-stage agent via Codex CLI.

Windows: .venv\Scripts\python.exe scripts/run_agent3.py --run-id <new-id>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.agent import run_agent_instance
from src.codex_client import CodexClient
from src.paper_loader import load_jsonl, load_paper, save_jsonl


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--model", default="gpt-6.2-sol")
    parser.add_argument("--top-k", type=int, default=24)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    if Path(args.run_id).name != args.run_id:
        raise ValueError("run-id must be a single path component")
    dest = ROOT / "logs/agent3/TS_ALIGNMENT_2025" / args.run_id
    inp = ROOT / "data/drafts/TS_ALIGNMENT_2025/inputs.jsonl"
    corpus = ROOT / "data/papers/TS_ALIGNMENT_2025.json"
    out = inp.parent / "agent_raw.jsonl"
    code = [ROOT / "run.py", *sorted((ROOT / "src").glob("*.py")), Path(__file__), ROOT / "requirements.txt"]
    config = {"model": args.model, "provider": "codex-cli/openai", "top_k": args.top_k,
              "self_check": True, "temperature": None, "reasoning_effort": "CLI default (probe: none)",
              "context_budget": None, "max_output_tokens": None, "max_technical_attempts": 1,
              "corpus_sha256": sha(corpus), "inputs_sha256": sha(inp),
              "code_sha256": {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in code}}
    inputs = load_jsonl(inp)
    predictions, traces = [], []
    if args.resume:
        previous = json.loads((dest / "manifest.json").read_text(encoding="utf-8"))
        if config != previous["config"]:
            raise ValueError("Resume rejected: inputs/corpus/code/settings changed")
        if (dest / "predictions.jsonl").exists():
            predictions = load_jsonl(dest / "predictions.jsonl")
            traces = load_jsonl(dest / "trace.jsonl")
    else:
        dest.mkdir(parents=True, exist_ok=False)
        if out.exists():
            archive = dest / "previous_agent_raw"
            archive.mkdir()
            shutil.copyfile(out, archive / (sha(out) + ".jsonl"))
        shutil.copyfile(inp, dest / "frozen_inputs.jsonl")
        shutil.copyfile(corpus, dest / "frozen_corpus.json")
        for p in code:
            target = dest / "code" / p.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, target)
        manifest = {"run_id": args.run_id, "created_utc": datetime.now(timezone.utc).isoformat(),
                    "base_commit": subprocess.check_output(["git", "-c", f"safe.directory={ROOT.as_posix()}", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                    "config": config, "status": "running", "python": sys.version, "platform": platform.platform(),
                    "human_review": "pending", "independence": "Only current claim, frozen article blocks and current-stage outputs are passed to inference."}
        dump(dest / "manifest.json", manifest)
        (dest / "pip_freeze.txt").write_bytes(subprocess.check_output([sys.executable, "-m", "pip", "freeze"]))
    manifest = json.loads((dest / "manifest.json").read_text(encoding="utf-8"))
    client = CodexClient(args.model, dest)
    # Continue numbering without resuming any model conversation.
    client.call_count = len(list((dest / "calls").glob("*")))
    start = time.monotonic()
    try:
        for inst in inputs:
            if inst["instance_id"] in {p["instance_id"] for p in predictions}:
                continue
            client.instance_id = inst["instance_id"]
            paper = load_paper(inst["article_path"], ROOT)
            pred, trace = run_agent_instance(client, paper, inst, args.top_k)
            predictions.append(pred)
            traces.append(trace)
            save_jsonl(dest / "predictions.jsonl", predictions)
            save_jsonl(dest / "trace.jsonl", traces)
            print(inst["instance_id"], pred["verdict"], pred["predicted_eids"], flush=True)
        assert sha(corpus) == config["corpus_sha256"] and sha(inp) == config["inputs_sha256"]
        save_jsonl(out, predictions)
        manifest.update(status="complete", output_sha256=sha(out))
        dump(inp.parent / "agent_selected_run.json", {"run_id": args.run_id, "manifest": str(dest.relative_to(ROOT)).replace('\\','/') + "/manifest.json", "output_sha256": sha(out)})
    except Exception as exc:
        manifest.update(status="failed", error=str(exc))
        raise
    finally:
        manifest.update(program_elapsed_sec=time.monotonic() - start, llm_stats=client.stats.to_dict(), cost=None)
        dump(dest / "manifest.json", manifest)


if __name__ == "__main__":
    main()
