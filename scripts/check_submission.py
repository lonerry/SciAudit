#!/usr/bin/env python3
"""Check completeness and cross-file consistency of a SciAudit submission directory."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Set

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.paper_loader import load_jsonl
from src.validation import (
    validate_annotations_file,
    validate_inputs_file,
    validate_paper_file,
    validate_predictions_file,
    validate_reviews_file,
)

REQUIRED_FILES = [
    "paper_sources.jsonl",
    "inputs.jsonl",
    "manual.jsonl",
    "llm_raw.jsonl",
    "llm_corrected.jsonl",
    "agent_raw.jsonl",
    "agent_corrected.jsonl",
    "reviews.jsonl",
    "final_annotations.jsonl",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check completeness of data/submission directory.")
    parser.add_argument(
        "--data-dir",
        default="data/submission",
        help="Path to submission data directory (default: data/submission).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    data_dir = Path(args.data_dir)
    if not data_dir.is_absolute():
        data_dir = ROOT_DIR / data_dir

    errors: List[str] = []
    for fname in REQUIRED_FILES:
        fpath = data_dir / fname
        if not fpath.exists():
            errors.append(f"Missing required file: {fpath}")
        elif fpath.stat().st_size == 0:
            errors.append(f"Required file is empty: {fpath}")

    if errors:
        for e in errors:
            print(f"[FAIL] {e}", file=sys.stderr)
        sys.exit(1)

    inputs_path = data_dir / "inputs.jsonl"
    errors.extend(validate_inputs_file(inputs_path, root_dir=ROOT_DIR))

    inputs = load_jsonl(inputs_path)
    expected_ids: Set[str] = {r["instance_id"] for r in inputs}
    paper_paths = sorted({r["article_path"] for r in inputs})
    for ap in paper_paths:
        full_ap = Path(ap) if Path(ap).is_absolute() else ROOT_DIR / ap
        errors.extend(validate_paper_file(full_ap))

    # Validate predictions
    for pred_name in ("llm_raw.jsonl", "agent_raw.jsonl"):
        p = data_dir / pred_name
        errors.extend(validate_predictions_file(p, inputs_path=inputs_path, root_dir=ROOT_DIR))
        ids = {r["instance_id"] for r in load_jsonl(p)}
        if ids != expected_ids:
            errors.append(f"{pred_name}: instance_ids mismatch (missing={expected_ids - ids}, extra={ids - expected_ids})")

    # Validate annotations
    method_map = {
        "manual.jsonl": "manual",
        "llm_corrected.jsonl": "llm_corrected",
        "agent_corrected.jsonl": "agent_corrected",
        "final_annotations.jsonl": "final",
    }
    for ann_name, expected_method in method_map.items():
        p = data_dir / ann_name
        errors.extend(validate_annotations_file(p, inputs_path=inputs_path, root_dir=ROOT_DIR))
        recs = load_jsonl(p)
        ids = {r["instance_id"] for r in recs}
        if ids != expected_ids:
            errors.append(f"{ann_name}: instance_ids mismatch (missing={expected_ids - ids}, extra={ids - expected_ids})")
        for r in recs:
            if r.get("method") != expected_method:
                errors.append(f"{ann_name} ({r['instance_id']}): method='{r.get('method')}' expected '{expected_method}'")
            if expected_method == "final":
                if r.get("review_status") not in ("agreed", "resolved"):
                    errors.append(f"final_annotations.jsonl ({r['instance_id']}): review_status must be agreed/resolved")
                if not r.get("reviewer_id") or r.get("reviewer_id") == r.get("annotator_id"):
                    errors.append(f"final_annotations.jsonl ({r['instance_id']}): reviewer_id must be a different team member")

    # Validate reviews
    rev_path = data_dir / "reviews.jsonl"
    errors.extend(validate_reviews_file(rev_path, inputs_path=inputs_path, root_dir=ROOT_DIR))
    rev_ids = {r["instance_id"] for r in load_jsonl(rev_path)}
    if rev_ids != expected_ids:
        errors.append(f"reviews.jsonl: instance_ids mismatch (missing={expected_ids - rev_ids}, extra={rev_ids - expected_ids})")

    # Validate paper_sources covers all paper_ids
    sources = load_jsonl(data_dir / "paper_sources.jsonl")
    source_pids = {s.get("paper_id") for s in sources}
    input_pids = {r["paper_id"] for r in inputs}
    if not input_pids.issubset(source_pids):
        errors.append(f"paper_sources.jsonl missing paper_ids: {input_pids - source_pids}")

    if errors:
        print(f"[FAIL] Submission check found {len(errors)} issue(s):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    print(
        f"[OK] Submission directory {data_dir} is complete and valid: "
        f"{len(expected_ids)} claims across {len(input_pids)} papers ({sorted(input_pids)})."
    )


if __name__ == "__main__":
    main()
