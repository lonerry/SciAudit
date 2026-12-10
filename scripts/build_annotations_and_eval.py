#!/usr/bin/env python3
"""Read-only summary of recorded human annotations; never generates human work."""
from pathlib import Path
import sys
import json
from collections import Counter
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from src.paper_loader import load_jsonl


def main():
    sub = ROOT / "data/submission"
    manual = load_jsonl(sub / "manual.jsonl")
    reviews = load_jsonl(sub / "reviews.jsonl")
    final = load_jsonl(sub / "final_annotations.jsonl")
    expected = {r["instance_id"] for r in final}
    if not expected or len(expected) != len(final):
        raise ValueError("Empty or duplicate final annotations")
    def index(name):
        rows = load_jsonl(sub / (name + ".jsonl"))
        indexed = {r["instance_id"]: r for r in rows}
        if set(indexed) != expected or len(indexed) != len(rows):
            raise ValueError(f"Incomplete or duplicate records in {name}")
        return indexed
    index("manual")
    index("reviews")
    result = {"n": len(expected), "review_counts": dict(Counter(r["reviewer_id"] for r in reviews)),
              "verdict_distribution": dict(Counter(r["verdict"] for r in final)),
              "recorded_manual_minutes": sum(r["human_minutes"] for r in manual)/len(manual),
              "timing_caveat": "Recorded values only; actual human timing and review provenance must be confirmed by participants."}
    for method, raw_name in [("llm_corrected", "llm_raw"), ("agent_corrected", "agent_raw")]:
        corrected, raw = index(method), index(raw_name)
        result[method] = {"verdict_changes": sum(corrected[i]["verdict"] != raw[i]["verdict"] for i in expected),
                          "evidence_changes": sum(set(corrected[i]["supporting_eids"]) != set(raw[i]["predicted_eids"]) for i in expected),
                          "recorded_minutes": sum(x["human_minutes"] for x in corrected.values())/len(expected)}
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
