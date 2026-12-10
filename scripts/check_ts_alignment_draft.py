#!/usr/bin/env python3
"""Read-only validation of the TS_ALIGNMENT_2025 draft, not submission completion."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.paper_loader import load_jsonl, load_paper
from src.validation import get_validator, validate_inputs_file, validate_paper_file

PAPER_ID = "TS_ALIGNMENT_2025"
DRAFT = ROOT / "data" / "drafts" / PAPER_ID
EXPECTED_IDS = {f"ts_alignment_{s}" for s in ("01", "02", "03", "04", "05", "06")}


def main() -> int:
    inputs_path = DRAFT / "inputs.jsonl"
    inputs = load_jsonl(inputs_path)
    annotations = load_jsonl(DRAFT / "manual.pending.jsonl")
    sources = load_jsonl(DRAFT / "paper_sources.jsonl")
    errors = validate_inputs_file(inputs_path, root_dir=ROOT)
    paper_path = ROOT / "data" / "papers" / f"{PAPER_ID}.json"
    errors.extend(validate_paper_file(paper_path))
    paper = load_paper(paper_path)
    for label, rows in (("inputs", inputs), ("annotations", annotations)):
        ids = [r.get("instance_id") for r in rows]
        if set(ids) != EXPECTED_IDS or len(ids) != len(EXPECTED_IDS):
            errors.append(f"{label}: expected exactly the six unique TS_ALIGNMENT instance IDs")
    if paper.paper_id != PAPER_ID:
        errors.append("Article paper_id does not match the draft")
    for r in inputs:
        if r.get("paper_id") != PAPER_ID or r.get("article_path") != f"data/papers/{PAPER_ID}.json":
            errors.append(f"{r.get('instance_id')}: unexpected paper_id or article_path")
        if not any(r["claim"]["text"] in b.text for b in paper.blocks):
            errors.append(f"{r.get('instance_id')}: claim is not an exact article substring")
    if len(sources) != 1 or sources[0].get("paper_id") != PAPER_ID:
        errors.append("paper_sources must contain exactly this article")
    elif any(not sources[0].get(k) for k in ("title", "source", "authors", "year", "version")):
        errors.append("paper_sources lacks required bibliographic information")

    validator = get_validator("annotation")
    pending = []
    human_fields = {"annotator_id", "human_minutes"}
    for row in annotations:
        iid = row.get("instance_id")
        missing = human_fields - row.keys()
        # Validate all supplied values and every other required field with the
        # unchanged project schema. Only truly absent human metadata is pending.
        for error in validator.iter_errors(row):
            if error.validator == "required" and not error.path:
                allowed = {f"'{field}' is a required property" for field in missing}
                if error.message in allowed:
                    continue
            errors.append(f"{iid}: {error.message}")
        for field in sorted(missing):
            pending.append(f"{iid}: {field}")
        if row.get("method") != "manual" or row.get("review_status") != "draft" or row.get("reviewer_id") is not None:
            errors.append(f"{iid}: expected manual draft without a claimed independent reviewer")
        for bid in row.get("supporting_eids", []):
            if bid not in paper.valid_bids:
                errors.append(f"{iid}: nonexistent evidence bid {bid}")
    if errors:
        print("[FAIL]\n" + "\n".join(errors), file=sys.stderr)
        return 1
    print(f"[OK] Article: {len(paper.blocks)} unique blocks; six inputs and all evidence references valid.")
    if pending:
        print(f"[PENDING] {len(pending)} mandatory human values absent:")
        print("\n".join(pending))
    else:
        print("[OK] Manual draft satisfies the full annotation schema.")
    print("[DRAFT] Separate article package only; this does not certify full project submission.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
