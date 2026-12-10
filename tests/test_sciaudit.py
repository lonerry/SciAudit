"""Unit tests for paper_loader, retrieval, validation, scoring, and agent pipeline."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import pytest

from scripts.score import compute_metrics
from src.agent import run_agent_instance
from src.paper_loader import PaperDocument, load_paper
from src.retrieval import PaperRetriever, extract_numbers, tokenize
from src.validation import sanitize_prediction, validate_paper_file

ROOT = Path(__file__).resolve().parent.parent


class DummyLLMClient:
    """Deterministic mock LLM client for testing the 3-stage agent without network calls."""

    model = "dummy-test-model"

    def __init__(self, responses: List[Dict[str, Any]]) -> None:
        self._responses = list(responses)
        self.calls = 0

    def generate_json(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        self.calls += 1
        return self._responses.pop(0)


def test_load_example_paper_and_validate():
    p = ROOT / "data" / "examples" / "SYNTH_P01.json"
    assert validate_paper_file(p) == []
    doc = load_paper(p)
    assert doc.paper_id == "SYNTH_P01"
    assert "b003" in doc.valid_bids
    assert doc.get_block("b003") is not None


def test_tokenize_and_extract_numbers():
    toks = tokenize("Method Z reaches 82.0% accuracy on Dataset A.")
    assert "82.0%" in toks
    assert "82.0" in toks
    assert "method" in toks
    nums = extract_numbers("ASR rises from 14.0% to 41.8% (avg 72.8%).")
    assert nums == ["14.0", "41.8", "72.8"]


def test_retriever_finds_table_block_on_synthetic_paper():
    doc = load_paper(ROOT / "data" / "examples" / "SYNTH_P01.json")
    retriever = PaperRetriever(doc)
    hits = retriever.search(["Method Z achieves 82.0% accuracy on Dataset A."], top_k=3)
    top_bids = [h.block.bid for h in hits]
    assert "b003" in top_bids


def test_sanitize_prediction_drops_nonexistent_bids():
    valid = {"b001", "b002"}
    pred, notes = sanitize_prediction(
        {
            "verdict": "warranted",
            "confidence": 1.5,
            "predicted_eids": ["b002", "b999"],
            "issue_tags": ["unknown_tag", "numerical_inconsistency"],
            "rationale_short": "Matches Table 1.",
        },
        instance_id="test_01",
        valid_bids=valid,
    )
    assert pred["predicted_eids"] == ["b002"]
    assert pred["confidence"] == 1.0
    assert pred["issue_tags"] == ["numerical_inconsistency"]
    assert any("b999" in n for n in notes)


def test_agent_three_stage_pipeline_with_mock_llm():
    doc = load_paper(ROOT / "data" / "examples" / "SYNTH_P01.json")
    inst = {
        "instance_id": "demo_01",
        "paper_id": "SYNTH_P01",
        "article_path": "data/examples/SYNTH_P01.json",
        "claim": {"text": "Method Z achieves 82.0% accuracy on Dataset A."},
    }
    client = DummyLLMClient(
        [
            # Stage 1: analysis
            {
                "methods": ["Method Z"],
                "datasets": ["Dataset A"],
                "metrics": ["accuracy"],
                "numbers": ["82.0%"],
                "scope_or_caveats": "",
                "search_queries": ["Method Z Dataset A 82.0%"],
            },
            # Stage 2: preliminary verdict
            {
                "verdict": "warranted",
                "confidence": 0.9,
                "predicted_eids": ["b003", "b999"],
                "issue_tags": [],
                "rationale_short": "Table 1 in b003 reports 82.0% accuracy.",
            },
            # Stage 3: self-check
            {
                "audit_passed": True,
                "needs_more_evidence": False,
                "followup_queries": [],
                "changed_verdict": False,
                "change_reason": "Verified b003 matches 82.0%.",
                "verdict": "warranted",
                "confidence": 0.95,
                "predicted_eids": ["b003"],
                "issue_tags": [],
                "rationale_short": "Confirmed by b003 (Table 1): 82.0% on Dataset A.",
            },
        ]
    )
    pred, log = run_agent_instance(client, doc, inst, top_k=3, enable_self_check=True)
    assert client.calls == 3
    assert pred["verdict"] == "warranted"
    assert pred["predicted_eids"] == ["b003"]
    assert log["stage3_deterministic_check"]["invalid_bids"] == []


def test_compute_metrics():
    gold = [
        {"instance_id": "a", "verdict": "warranted", "supporting_eids": ["b001", "b002"]},
        {"instance_id": "b", "verdict": "contradicted", "supporting_eids": ["b003"]},
    ]
    pred = [
        {"instance_id": "a", "verdict": "warranted", "predicted_eids": ["b001"]},
        {"instance_id": "b", "verdict": "warranted", "predicted_eids": ["b003"]},
    ]
    m = compute_metrics(gold, pred)
    assert m["verdict_accuracy"]["correct"] == 1
    assert m["verdict_accuracy"]["total"] == 2
    assert m["evidence_micro"]["tp"] == 2
    assert m["evidence_micro"]["pred_total"] == 2
    assert m["evidence_micro"]["gold_total"] == 3
