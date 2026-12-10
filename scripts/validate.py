#!/usr/bin/env python3
"""Validate paper JSON, inputs, predictions, annotations, or reviews against JSON schemas and paper bids."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.validation import (
    validate_annotations_file,
    validate_inputs_file,
    validate_paper_file,
    validate_predictions_file,
    validate_reviews_file,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate SciAudit JSON/JSONL files.")
    parser.add_argument(
        "--kind",
        required=True,
        choices=["paper", "input", "prediction", "annotation", "review"],
        help="Schema kind to validate against.",
    )
    parser.add_argument("--path", required=True, help="Path to target JSON/JSONL file.")
    parser.add_argument(
        "--inputs",
        default=None,
        help="Optional path to inputs.jsonl for cross-checking instance_id and paper bid existence.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    target = Path(args.path)
    inputs_path = Path(args.inputs) if args.inputs else None

    if args.kind == "paper":
        errors = validate_paper_file(target)
    elif args.kind == "input":
        errors = validate_inputs_file(target, root_dir=ROOT_DIR)
    elif args.kind == "prediction":
        errors = validate_predictions_file(target, inputs_path=inputs_path, root_dir=ROOT_DIR)
    elif args.kind == "annotation":
        errors = validate_annotations_file(target, inputs_path=inputs_path, root_dir=ROOT_DIR)
    elif args.kind == "review":
        errors = validate_reviews_file(target, inputs_path=inputs_path, root_dir=ROOT_DIR)
    else:
        raise ValueError(f"Unsupported kind: {args.kind}")

    if errors:
        print(f"[FAIL] {len(errors)} validation error(s) in {target}:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        sys.exit(1)

    print(f"[OK] {target} passed '{args.kind}' validation.")


if __name__ == "__main__":
    main()
