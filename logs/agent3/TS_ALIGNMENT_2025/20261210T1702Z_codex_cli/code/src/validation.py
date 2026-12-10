"""Schema validation and paper block-ID (bid) integrity checks."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from jsonschema import Draft202012Validator

from src.paper_loader import load_jsonl, load_paper

ROOT_DIR = Path(__file__).resolve().parent.parent
SCHEMAS_DIR = ROOT_DIR / "schemas"

SCHEMA_FILES = {
    "paper": SCHEMAS_DIR / "paper.schema.json",
    "input": SCHEMAS_DIR / "claim_input.schema.json",
    "prediction": SCHEMAS_DIR / "prediction.schema.json",
    "annotation": SCHEMAS_DIR / "student_annotation.schema.json",
    "review": SCHEMAS_DIR / "review.schema.json",
}

VALID_VERDICTS = {"warranted", "overclaimed", "contradicted", "insufficient"}
VALID_ISSUE_TAGS = {
    "numerical_inconsistency",
    "unsupported_generalization",
    "evidence_missing_or_incomplete",
    "comparison_not_supported",
    "mismatched_experimental_conditions",
    "other",
}


def get_validator(kind: str) -> Draft202012Validator:
    if kind not in SCHEMA_FILES:
        raise ValueError(f"Unknown schema kind '{kind}'. Expected one of {sorted(SCHEMA_FILES)}")
    schema = json.loads(SCHEMA_FILES[kind].read_text(encoding="utf-8"))
    return Draft202012Validator(schema)


def validate_paper_file(paper_path: Path) -> List[str]:
    errors: List[str] = []
    validator = get_validator("paper")
    try:
        data = json.loads(paper_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"{paper_path}: failed to parse JSON ({exc})"]

    for err in validator.iter_errors(data):
        loc = ".".join(str(x) for x in err.absolute_path)
        errors.append(f"{paper_path} [{loc}]: {err.message}")

    # Check unique bids
    bids = [b.get("bid") for b in data.get("blocks", []) if isinstance(b, dict)]
    if len(bids) != len(set(bids)):
        errors.append(f"{paper_path}: duplicate bid values found in blocks")
    return errors


def validate_inputs_file(inputs_path: Path, root_dir: Path = ROOT_DIR) -> List[str]:
    errors: List[str] = []
    validator = get_validator("input")
    records = load_jsonl(inputs_path)
    seen_ids = set()
    for idx, rec in enumerate(records, start=1):
        for err in validator.iter_errors(rec):
            loc = ".".join(str(x) for x in err.absolute_path)
            errors.append(f"{inputs_path} line {idx} [{loc}]: {err.message}")
        iid = rec.get("instance_id")
        if iid in seen_ids:
            errors.append(f"{inputs_path} line {idx}: duplicate instance_id '{iid}'")
        seen_ids.add(iid)
        art_path = rec.get("article_path", "")
        full_art = Path(art_path) if Path(art_path).is_absolute() else root_dir / art_path
        if not full_art.exists():
            errors.append(f"{inputs_path} line {idx}: article_path does not exist: {art_path}")
    return errors


def _build_paper_bid_map(inputs_path: Path, root_dir: Path = ROOT_DIR) -> Dict[str, set]:
    inputs = load_jsonl(inputs_path)
    cache: Dict[str, set] = {}
    instance_to_bids: Dict[str, set] = {}
    for rec in inputs:
        art_path = rec["article_path"]
        if art_path not in cache:
            doc = load_paper(art_path, root_dir=root_dir)
            cache[art_path] = doc.valid_bids
        instance_to_bids[rec["instance_id"]] = cache[art_path]
    return instance_to_bids


def validate_predictions_file(
    pred_path: Path,
    inputs_path: Optional[Path] = None,
    root_dir: Path = ROOT_DIR,
) -> List[str]:
    errors: List[str] = []
    validator = get_validator("prediction")
    records = load_jsonl(pred_path)
    bid_map = _build_paper_bid_map(inputs_path, root_dir=root_dir) if inputs_path else {}

    seen_ids = set()
    for idx, rec in enumerate(records, start=1):
        for err in validator.iter_errors(rec):
            loc = ".".join(str(x) for x in err.absolute_path)
            errors.append(f"{pred_path} line {idx} [{loc}]: {err.message}")
        iid = rec.get("instance_id")
        if iid in seen_ids:
            errors.append(f"{pred_path} line {idx}: duplicate instance_id '{iid}'")
        seen_ids.add(iid)
        if inputs_path:
            if iid not in bid_map:
                errors.append(f"{pred_path} line {idx}: instance_id '{iid}' not found in {inputs_path}")
            else:
                valid_bids = bid_map[iid]
                for eid in rec.get("predicted_eids", []):
                    if eid not in valid_bids:
                        errors.append(
                            f"{pred_path} line {idx} ({iid}): predicted_eid '{eid}' does not exist in paper"
                        )
    return errors


def validate_annotations_file(
    ann_path: Path,
    inputs_path: Optional[Path] = None,
    root_dir: Path = ROOT_DIR,
) -> List[str]:
    errors: List[str] = []
    validator = get_validator("annotation")
    records = load_jsonl(ann_path)
    bid_map = _build_paper_bid_map(inputs_path, root_dir=root_dir) if inputs_path else {}

    seen_ids = set()
    for idx, rec in enumerate(records, start=1):
        for err in validator.iter_errors(rec):
            loc = ".".join(str(x) for x in err.absolute_path)
            errors.append(f"{ann_path} line {idx} [{loc}]: {err.message}")
        iid = rec.get("instance_id")
        if iid in seen_ids:
            errors.append(f"{ann_path} line {idx}: duplicate instance_id '{iid}'")
        seen_ids.add(iid)
        if inputs_path and iid in bid_map:
            valid_bids = bid_map[iid]
            for eid in rec.get("supporting_eids", []):
                if eid not in valid_bids:
                    errors.append(
                        f"{ann_path} line {idx} ({iid}): supporting_eid '{eid}' does not exist in paper"
                    )
    return errors


def validate_reviews_file(
    rev_path: Path,
    inputs_path: Optional[Path] = None,
    root_dir: Path = ROOT_DIR,
) -> List[str]:
    errors: List[str] = []
    validator = get_validator("review")
    records = load_jsonl(rev_path)
    bid_map = _build_paper_bid_map(inputs_path, root_dir=root_dir) if inputs_path else {}

    for idx, rec in enumerate(records, start=1):
        for err in validator.iter_errors(rec):
            loc = ".".join(str(x) for x in err.absolute_path)
            errors.append(f"{rev_path} line {idx} [{loc}]: {err.message}")
        if rec.get("author_id") == rec.get("reviewer_id"):
            errors.append(
                f"{rev_path} line {idx} ({rec.get('instance_id')}): author_id and reviewer_id must be different"
            )
        iid = rec.get("instance_id")
        if inputs_path and iid in bid_map:
            valid_bids = bid_map[iid]
            for eid in rec.get("suggested_eids", []):
                if eid not in valid_bids:
                    errors.append(
                        f"{rev_path} line {idx} ({iid}): suggested_eid '{eid}' does not exist in paper"
                    )
    return errors


def sanitize_prediction(raw: Dict[str, Any], instance_id: str, valid_bids: set) -> Tuple[Dict[str, Any], List[str]]:
    """Ensure a model output conforms strictly to prediction.schema.json and valid paper bids."""
    notes: List[str] = []
    verdict = str(raw.get("verdict", "insufficient")).strip().lower()
    if verdict not in VALID_VERDICTS:
        notes.append(f"invalid verdict '{verdict}' -> 'insufficient'")
        verdict = "insufficient"

    try:
        conf = float(raw.get("confidence", 0.5))
    except (TypeError, ValueError):
        conf = 0.5
    conf = max(0.0, min(1.0, round(conf, 4)))

    raw_eids = raw.get("predicted_eids", [])
    if not isinstance(raw_eids, list):
        raw_eids = []
    cleaned_eids: List[str] = []
    for eid in raw_eids:
        s = str(eid).strip()
        if s in valid_bids and s not in cleaned_eids:
            cleaned_eids.append(s)
        elif s not in valid_bids:
            notes.append(f"dropped nonexistent bid '{s}'")

    raw_tags = raw.get("issue_tags", [])
    if not isinstance(raw_tags, list):
        raw_tags = []
    cleaned_tags: List[str] = []
    for t in raw_tags:
        s = str(t).strip()
        if s in VALID_ISSUE_TAGS and s not in cleaned_tags:
            cleaned_tags.append(s)

    rationale = str(raw.get("rationale_short", "")).strip() or "No rationale provided."

    return {
        "instance_id": instance_id,
        "verdict": verdict,
        "confidence": conf,
        "predicted_eids": cleaned_eids,
        "issue_tags": cleaned_tags,
        "rationale_short": rationale,
    }, notes
