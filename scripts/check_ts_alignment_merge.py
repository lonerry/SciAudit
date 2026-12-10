#!/usr/bin/env python3
"""Validate the merged draft and immutable imports without certifying a baseline run."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scripts.check_ts_alignment_draft import main as check_manual
from src.paper_loader import load_jsonl, load_paper
from src.validation import get_validator, validate_predictions_file

PID = "TS_ALIGNMENT_2025"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if check_manual():
        return 1
    report = ROOT / "reports" / "ts_alignment_2025"
    manifest = json.loads((report / "merge_manifest.json").read_text(encoding="utf-8"))
    renumber = json.loads((report / "id_mapping.json").read_text(encoding="utf-8"))
    mapping = renumber["mapping"]
    errors = []
    for rec in manifest["records"]:
        path = (ROOT / rec["repository_path"]).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file() or sha(path) != rec["sha256"]:
            errors.append(f"Imported bytes changed or missing: {rec['repository_path']}")
    for rel, expected in manifest["manual_priority_hashes"].items():
        if sha(ROOT / rel) != expected:
            errors.append(f"Manual-priority file changed: {rel}")
    for rec in renumber["normalized_files"]:
        if sha(ROOT / rec["original_path"]) != rec["original_sha256"]:
            errors.append(f"Pre-renumber original changed: {rec['original_path']}")
        if rec["path"].endswith(".jsonl"):
            before = load_jsonl(ROOT / rec["original_path"])
            after = load_jsonl(ROOT / rec["path"])
            expected = [{**r, "instance_id": mapping.get(r.get("instance_id"), r.get("instance_id"))} for r in before]
            if after != expected:
                errors.append(f"Fields other than instance_id changed: {rec['path']}")
    draft = ROOT / "data" / "drafts" / PID
    historical = ROOT / "logs" / "llm2" / PID
    raw = draft / "llm_raw.jsonl"
    frozen = json.loads((historical / "frozen_raw.json").read_text(encoding="utf-8"))
    original_raw = ROOT / "logs/merge_ts_alignment_2025/before_renumber/data/drafts" / PID / "llm_raw.jsonl"
    if sha(original_raw) != frozen["llm_raw_sha256"]:
        errors.append("Historical raw SHA-256 differs from frozen_raw.json")
    original = json.loads((historical / "original_responses" / "batch.json").read_text(encoding="utf-8"))
    raw_rows = load_jsonl(raw)
    mapped_original = [{**r, "instance_id": mapping[r["instance_id"]]} for r in original]
    if mapped_original != raw_rows:
        errors.append("Historical JSONL field values differ from original JSON array")
    if len(raw_rows) != 6 or len({r.get("instance_id") for r in raw_rows}) != 6:
        errors.append("Expected six unique historical raw records")
    for row in raw_rows:
        errors.extend(f"Raw schema: {e.message}" for e in get_validator("prediction").iter_errors(row))
    canonical = load_paper(ROOT / "data" / "papers" / f"{PID}.json")
    old = load_paper(historical / "contexts" / "paper.json")
    old_bids = old.valid_bids
    bad = [(r["instance_id"], bid) for r in raw_rows for bid in r.get("predicted_eids", []) if bid not in old_bids]
    if bad != [("ts_alignment_03", "p02-right-009")]:
        errors.append(f"Unexpected historical unknown-bid errors: {bad}")
    old_inputs = load_jsonl(historical / "contexts" / "inputs.jsonl")
    new_inputs = load_jsonl(draft / "inputs.jsonl")
    if {mapping[r["instance_id"]] for r in old_inputs} != {r["instance_id"] for r in new_inputs}:
        errors.append("Instance ID sets differ between historical and canonical inputs")
    content_changes = [b.bid for b in canonical.blocks if b.__dict__ != old.get_block(b.bid).__dict__] if canonical.valid_bids == old_bids else []
    if len(content_changes) != 10 or old_inputs == new_inputs:
        errors.append("Expected documented corpus/input differences are not reproduced")
    forms = load_jsonl(ROOT / "reports" / "llm2" / PID / "human_review_form.jsonl")
    if len(forms) != 6 or any(r.get("human_confirmed") is not False for r in forms):
        errors.append("Historical human review must remain pending at import")
    if (draft / "llm_corrected.jsonl").read_bytes():
        errors.append("Expected the imported corrected placeholder to remain empty")
    if errors:
        print("[FAIL]\n" + "\n".join(errors), file=sys.stderr)
        return 1
    print(f"[OK] {len(manifest['records'])} imported files verified byte-for-byte; manual common files retained.")
    print("[OK] Sequential IDs 01–06; raw and annotation fields unchanged except instance_id.")
    print("[EXPECTED RAW ERROR] ts_alignment_03: nonexistent p02-right-009; original response preserved.")
    print("[NOT COMPARABLE] 10 corpus blocks differ; historical inputs differ from canonical manual inputs.")
    print("[PENDING] Human review, a baseline on canonical inputs and a real agent run are still required.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
