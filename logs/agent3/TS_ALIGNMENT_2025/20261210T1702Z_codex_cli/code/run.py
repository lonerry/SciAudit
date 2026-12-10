#!/usr/bin/env python3
"""Unified CLI entrypoint for SciAudit baseline and multi-step agent."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

from src.agent import run_agent_instance
from src.baseline import run_baseline_instance
from src.llm_client import DEFAULT_MODEL, GeminiClient
from src.paper_loader import PaperDocument, load_jsonl, load_paper, save_jsonl

ROOT_DIR = Path(__file__).resolve().parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run scientific claim verification (single-pass baseline or multi-step agent)."
    )
    parser.add_argument(
        "--method",
        required=True,
        choices=["baseline", "agent"],
        help="Execution method: single-pass 'baseline' or multi-step 'agent'.",
    )
    parser.add_argument("--input", required=True, help="Path to inputs.jsonl.")
    parser.add_argument("--output", required=True, help="Path to output predictions JSONL.")
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"Gemini model name (default: {DEFAULT_MODEL}).",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=10,
        help="Number of top retrieved blocks for agent Stage 1 (default: 10).",
    )
    parser.add_argument(
        "--no-self-check",
        action="store_true",
        help="Disable Stage 3 self-check in agent mode (for ablation studies).",
    )
    parser.add_argument(
        "--log-dir",
        default="logs",
        help="Directory to store step-by-step execution logs (default: logs).",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Resume from existing partial output file, skipping already completed instance_ids.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)
    log_dir = Path(args.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)

    inputs = load_jsonl(input_path)
    if not inputs:
        print(f"No records found in {input_path}", file=sys.stderr)
        sys.exit(1)

    client = GeminiClient(model=args.model, temperature=0.0)
    paper_cache: Dict[str, PaperDocument] = {}
    predictions: List[Dict] = []
    trace_logs: List[Dict] = []

    run_tag = f"{args.method}{'_noselfcheck' if args.no_self_check else ''}_{output_path.stem}"
    trace_path = log_dir / f"{run_tag}_trace.jsonl"

    done_ids = set()
    if args.resume and output_path.exists():
        predictions = load_jsonl(output_path)
        done_ids = {p["instance_id"] for p in predictions}
        if trace_path.exists():
            trace_logs = load_jsonl(trace_path)
        print(f"Resuming: loaded {len(done_ids)} completed predictions from {output_path}.", flush=True)

    for idx, inst in enumerate(inputs, start=1):
        if inst["instance_id"] in done_ids:
            continue
        art_path = inst["article_path"]
        if art_path not in paper_cache:
            paper_cache[art_path] = load_paper(art_path, root_dir=ROOT_DIR)
        paper = paper_cache[art_path]

        if args.method == "baseline":
            pred, log_rec = run_baseline_instance(client, paper, inst)
        else:
            pred, log_rec = run_agent_instance(
                client,
                paper,
                inst,
                top_k=args.top_k,
                enable_self_check=not args.no_self_check,
            )

        predictions.append(pred)
        trace_logs.append(log_rec)
        save_jsonl(output_path, predictions)
        save_jsonl(trace_path, trace_logs)
        print(
            f"[{idx}/{len(inputs)}] {inst['instance_id']} -> {pred['verdict']} "
            f"(conf={pred['confidence']:.2f}, eids={pred['predicted_eids']})",
            flush=True,
        )

    save_jsonl(output_path, predictions)
    save_jsonl(trace_path, trace_logs)

    meta = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "method": args.method,
        "enable_self_check": not args.no_self_check,
        "model": args.model,
        "temperature": 0.0,
        "top_k": args.top_k,
        "input_path": str(input_path),
        "output_path": str(output_path),
        "num_instances": len(predictions),
        "llm_stats": client.stats.to_dict(),
    }
    meta_path = log_dir / f"{run_tag}_meta.json"
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    print(
        f"Done. Saved {len(predictions)} predictions to {output_path}. "
        f"LLM calls={client.stats.total_calls}, total_tokens={client.stats.total_tokens}."
    )


if __name__ == "__main__":
    main()
