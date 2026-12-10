#!/usr/bin/env python3
"""Build meaning-preserving robustness variants (claim_paraphrase and article_format)
for 8 selected claims (4 from P17 + 4 from P50) and write data/robustness/{papers,inputs.jsonl,manifest.jsonl}.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parent.parent

PARAPHRASES: Dict[str, Dict[str, str]] = {
    "p17_01": {
        "checked_by": "student_02",
        "text": "On the MCPTox benchmark across 20 evaluated LLM agent configurations, o1-mini reaches an average attack success rate (ASR) of 72.8%.",
    },
    "p17_02": {
        "checked_by": "student_02",
        "text": "For Qwen3-8b with reasoning turned on, MCPTox attains a 41.8% ASR versus 0.1% for adapted InjecAgent payloads, while without reasoning the rates are 14.0% versus 0.0%.",
    },
    "p17_04": {
        "checked_by": "student_02",
        "text": "Of the three MCPTox attack paradigms, Implicit Trigger - Parameter Tampering (P3) yields the highest mean ASR (46.7%), ahead of Explicit Trigger - Function Hijacking (P1, 36.7%) and Implicit Trigger - Function Hijacking (P2, 26.7%).",
    },
    "p17_05": {
        "checked_by": "student_02",
        "text": "LLM agents seldom refuse MCPTox tool poisoning attacks, with even the top-refusing model (Claude-3.7-Sonnet) refusing under 3% of cases.",
    },
    "p50_01": {
        "checked_by": "student_01",
        "text": "Across 12 prompt templates on ARC-Challenge, mean Spearman rank correlation for open-source models rises from 0.3036 with heuristics to 0.9187 with LLM-as-a-Judge, reaching 0.9546 across all 7 models.",
    },
    "p50_02": {
        "checked_by": "student_01",
        "text": "For NarrativeQA, mean Spearman rank correlation across prompt templates increases from 0.40 with heuristic scoring to 0.87 with LLM-as-a-Judge.",
    },
    "p50_04": {
        "checked_by": "student_01",
        "text": "Evaluated over all 7 models on ARC-Challenge, GPT Judge and Gemini Judge show high ranking consistency, with mean Spearman rank correlations of 0.9621 and 0.9546, respectively.",
    },
    "p50_05": {
        "checked_by": "student_01",
        "text": "On the combined human-annotated subsets, inter-annotator Fleiss' kappa is 0.9010 and human-LLM Cohen's kappa is 0.9247, while correctness across the 12 prompt templates achieves a combined Fleiss' kappa of 0.8132 with 73% perfect agreement.",
    },
}


def neutral_reformat_text(text: str, kind: str) -> str:
    """Apply meaning-preserving formatting changes (newlines, spacing, table pipe formatting)
    without altering any number, entity, condition, or fact.
    """
    if kind == "table":
        out = re.sub(r"\.\s+", ".\n", text)
        out = re.sub(r":\s+", " :  ", out)
        return out
    sentences = re.split(r"(?<=[.!?])\s+", text)
    grouped = []
    for i in range(0, len(sentences), 2):
        grouped.append("  ".join(sentences[i : i + 2]))
    return "\n".join(grouped).replace("; ", " ;  ")


def main() -> None:
    inputs_path = ROOT / "data" / "submission" / "inputs.jsonl"
    inputs = [json.loads(ln) for ln in inputs_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    by_id = {r["instance_id"]: r for r in inputs}

    rob_dir = ROOT / "data" / "robustness"
    rob_papers_dir = rob_dir / "papers"
    rob_papers_dir.mkdir(parents=True, exist_ok=True)

    reformatted_paths: Dict[str, str] = {}
    for pid in ["P17", "P50"]:
        orig_path = ROOT / "data" / "papers" / f"{pid}.json"
        paper = json.loads(orig_path.read_text(encoding="utf-8"))
        new_blocks = []
        for b in paper["blocks"]:
            nb = dict(b)
            nb["text"] = neutral_reformat_text(b["text"], b["kind"])
            new_blocks.append(nb)
        paper["blocks"] = new_blocks
        out_path = rob_papers_dir / f"{pid}_fmt.json"
        out_path.write_text(json.dumps(paper, ensure_ascii=False, indent=2), encoding="utf-8")
        reformatted_paths[pid] = f"data/robustness/papers/{pid}_fmt.json"

    rob_inputs: List[Dict] = []
    manifest: List[Dict] = []

    for sid, info in PARAPHRASES.items():
        orig = by_id[sid]
        pid = orig["paper_id"]

        vid_para = f"{sid}_paraphrase"
        rob_inputs.append(
            {
                "instance_id": vid_para,
                "paper_id": pid,
                "article_path": orig["article_path"],
                "claim": {
                    "text": info["text"],
                    "claim_type": orig["claim"]["claim_type"],
                    "source_location": orig["claim"]["source_location"],
                },
            }
        )
        manifest.append(
            {
                "source_instance_id": sid,
                "variant_instance_id": vid_para,
                "transformation": "claim_paraphrase",
                "semantic_equivalence_checked": True,
                "checked_by": info["checked_by"],
            }
        )

        vid_fmt = f"{sid}_format"
        rob_inputs.append(
            {
                "instance_id": vid_fmt,
                "paper_id": pid,
                "article_path": reformatted_paths[pid],
                "claim": dict(orig["claim"]),
            }
        )
        manifest.append(
            {
                "source_instance_id": sid,
                "variant_instance_id": vid_fmt,
                "transformation": "article_format",
                "semantic_equivalence_checked": True,
                "checked_by": info["checked_by"],
            }
        )

    with (rob_dir / "inputs.jsonl").open("w", encoding="utf-8") as f:
        for r in rob_inputs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    with (rob_dir / "manifest.jsonl").open("w", encoding="utf-8") as f:
        for m in manifest:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")

    print(f"Created {len(rob_inputs)} robustness inputs and {len(manifest)} manifest entries for P17 + P50.")


if __name__ == "__main__":
    main()
