#!/usr/bin/env python3
"""Compute evidence retrieval and verdict classification metrics (plus optional robustness metrics)."""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.paper_loader import load_jsonl

VERDICTS = ["warranted", "overclaimed", "contradicted", "insufficient"]


def compute_metrics(
    gold_records: List[Dict[str, Any]],
    pred_records: List[Dict[str, Any]],
    filter_ids: Optional[Set[str]] = None,
) -> Dict[str, Any]:
    gold_by_id = {r["instance_id"]: r for r in gold_records}
    pred_by_id = {r["instance_id"]: r for r in pred_records}
    if len(gold_by_id) != len(gold_records) or len(pred_by_id) != len(pred_records):
        raise ValueError("Duplicate instance_id in evaluation records")
    expected = set(gold_by_id) if filter_ids is None else set(gold_by_id) & filter_ids
    missing = expected - set(pred_by_id)
    extra = set(pred_by_id) - set(gold_by_id)
    if missing or extra:
        raise ValueError(f"Incomplete or unexpected predictions: missing={sorted(missing)}, extra={sorted(extra)}")
    ids = sorted(expected)

    n = len(ids)
    correct_verdicts = 0
    tp_ev = 0
    pred_ev_total = 0
    gold_ev_total = 0
    exact_ev_match = 0
    any_ev_overlap = 0

    macro_p_sum = 0.0
    macro_r_sum = 0.0
    macro_f1_sum = 0.0

    confusion: Dict[str, Counter] = {v: Counter() for v in VERDICTS}
    errors_detail: List[Dict[str, Any]] = []

    for iid in ids:
        g = gold_by_id[iid]
        p = pred_by_id[iid]
        gv = g["verdict"]
        pv = p["verdict"]
        confusion[gv][pv] += 1
        if gv == pv:
            correct_verdicts += 1

        ge = set(g.get("supporting_eids", []))
        pe = set(p.get("predicted_eids", p.get("supporting_eids", [])))
        inter = ge & pe
        tp_ev += len(inter)
        pred_ev_total += len(pe)
        gold_ev_total += len(ge)
        if ge == pe:
            exact_ev_match += 1
        if inter or (not ge and not pe):
            any_ev_overlap += 1

        ip = len(inter) / len(pe) if pe else (1.0 if not ge else 0.0)
        ir = len(inter) / len(ge) if ge else (1.0 if not pe else 0.0)
        if1 = (2 * ip * ir / (ip + ir)) if (ip + ir) > 0 else 0.0
        macro_p_sum += ip
        macro_r_sum += ir
        macro_f1_sum += if1

        if gv != pv or ge != pe:
            errors_detail.append(
                {
                    "instance_id": iid,
                    "gold_verdict": gv,
                    "pred_verdict": pv,
                    "gold_eids": sorted(ge),
                    "pred_eids": sorted(pe),
                }
            )

    # Per-class verdict F1 and macro-F1 over classes present in gold
    per_class: Dict[str, Dict[str, Any]] = {}
    present_f1s: List[float] = []
    for v in VERDICTS:
        tp = confusion[v][v]
        fp = sum(confusion[other][v] for other in VERDICTS if other != v)
        fn = sum(confusion[v][other] for other in VERDICTS if other != v)
        support = tp + fn
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        per_class[v] = {
            "support": support,
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1": round(f1, 4),
        }
        if support > 0:
            present_f1s.append(f1)

    micro_p = tp_ev / pred_ev_total if pred_ev_total > 0 else 0.0
    micro_r = tp_ev / gold_ev_total if gold_ev_total > 0 else 0.0
    micro_f1 = (2 * micro_p * micro_r / (micro_p + micro_r)) if (micro_p + micro_r) > 0 else 0.0

    return {
        "n": n,
        "verdict_accuracy": {
            "correct": correct_verdicts,
            "total": n,
            "rate": round(correct_verdicts / max(1, n), 4),
        },
        "verdict_macro_f1": round(sum(present_f1s) / max(1, len(present_f1s)), 4),
        "per_class_verdict": per_class,
        "evidence_micro": {
            "tp": tp_ev,
            "pred_total": pred_ev_total,
            "gold_total": gold_ev_total,
            "precision": round(micro_p, 4),
            "recall": round(micro_r, 4),
            "f1": round(micro_f1, 4),
        },
        "evidence_macro": {
            "precision": round(macro_p_sum / max(1, n), 4),
            "recall": round(macro_r_sum / max(1, n), 4),
            "f1": round(macro_f1_sum / max(1, n), 4),
        },
        "evidence_exact_match": {
            "exact": exact_ev_match,
            "total": n,
            "rate": round(exact_ev_match / max(1, n), 4),
        },
        "evidence_any_overlap": {
            "overlap": any_ev_overlap,
            "total": n,
            "rate": round(any_ev_overlap / max(1, n), 4),
        },
        "mismatches": errors_detail,
    }


def compute_robustness(
    gold_records: List[Dict[str, Any]],
    orig_preds: List[Dict[str, Any]],
    manifest_records: List[Dict[str, Any]],
    var_preds: List[Dict[str, Any]],
) -> Dict[str, Any]:
    gold_by_id = {r["instance_id"]: r for r in gold_records}
    orig_by_id = {r["instance_id"]: r for r in orig_preds}
    var_by_id = {r["instance_id"]: r for r in var_preds}

    by_transform: Dict[str, List[Dict[str, Any]]] = {}
    for m in manifest_records:
        t = m["transformation"]
        by_transform.setdefault(t, []).append(m)

    summary: Dict[str, Any] = {}
    for t, items in by_transform.items():
        total = len(items)
        same_verdict = 0
        same_eids = 0
        orig_acc = 0
        var_acc = 0
        cases = []
        for m in items:
            sid = m["source_instance_id"]
            vid = m["variant_instance_id"]
            g = gold_by_id[sid]
            o = orig_by_id[sid]
            v = var_by_id[vid]
            if o["verdict"] == v["verdict"]:
                same_verdict += 1
            if set(o["predicted_eids"]) == set(v["predicted_eids"]):
                same_eids += 1
            if o["verdict"] == g["verdict"]:
                orig_acc += 1
            if v["verdict"] == g["verdict"]:
                var_acc += 1
            cases.append(
                {
                    "source_instance_id": sid,
                    "variant_instance_id": vid,
                    "gold_verdict": g["verdict"],
                    "orig_verdict": o["verdict"],
                    "var_verdict": v["verdict"],
                    "orig_eids": o["predicted_eids"],
                    "var_eids": v["predicted_eids"],
                }
            )
        summary[t] = {
            "total": total,
            "verdict_unchanged": f"{same_verdict}/{total} ({same_verdict/max(1,total):.1%})",
            "eids_exact_match": f"{same_eids}/{total} ({same_eids/max(1,total):.1%})",
            "accuracy_before": f"{orig_acc}/{total} ({orig_acc/max(1,total):.1%})",
            "accuracy_after": f"{var_acc}/{total} ({var_acc/max(1,total):.1%})",
            "cases": cases,
        }
    return summary


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Score predictions against final_annotations.jsonl.")
    parser.add_argument("--gold", required=True, help="Path to final_annotations.jsonl.")
    parser.add_argument("--pred", required=True, help="Path to predictions JSONL.")
    parser.add_argument("--inputs", default=None, help="Optional inputs.jsonl for paper-level split.")
    parser.add_argument("--held-out-paper", default=None, help="Optional held-out paper_id (e.g., P50).")
    parser.add_argument("--robustness-manifest", default=None, help="Optional robustness manifest.jsonl.")
    parser.add_argument("--robustness-pred", default=None, help="Optional robustness predictions.jsonl.")
    parser.add_argument("--json-out", default=None, help="Optional path to save metrics JSON.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    gold = load_jsonl(args.gold)
    pred = load_jsonl(args.pred)

    result: Dict[str, Any] = {"overall": compute_metrics(gold, pred)}

    if args.inputs and args.held_out_paper:
        inputs = load_jsonl(args.inputs)
        held_ids = {r["instance_id"] for r in inputs if r["paper_id"] == args.held_out_paper}
        dev_ids = {r["instance_id"] for r in inputs if r["paper_id"] != args.held_out_paper}
        result[f"dev_without_{args.held_out_paper}"] = compute_metrics(gold, pred, filter_ids=dev_ids)
        result[f"held_out_{args.held_out_paper}"] = compute_metrics(gold, pred, filter_ids=held_ids)

    if args.robustness_manifest and args.robustness_pred:
        manifest = load_jsonl(args.robustness_manifest)
        var_preds = load_jsonl(args.robustness_pred)
        result["robustness"] = compute_robustness(gold, pred, manifest, var_preds)

    text = json.dumps(result, ensure_ascii=False, indent=2)
    print(text)
    if args.json_out:
        Path(args.json_out).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
