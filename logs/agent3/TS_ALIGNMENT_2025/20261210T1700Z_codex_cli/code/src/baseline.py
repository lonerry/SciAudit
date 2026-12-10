"""Single-pass LLM baseline for full-paper scientific claim verification."""
from __future__ import annotations

from typing import Any, Dict, Tuple

from src.llm_client import GeminiClient
from src.paper_loader import PaperDocument
from src.validation import sanitize_prediction

BASELINE_SYSTEM_PROMPT = """You are a scientific fact-checking assistant.
You are given the FULL text of a scientific paper split into blocks with stable IDs (e.g., b001, b002, ...) and ONE scientific claim.
Your task in a SINGLE pass is to:
1. Find the exact block IDs (bid) in the paper that serve as primary evidence for or against the claim.
2. Decide one of four verdicts:
   - "warranted": the paper's evidence directly supports the claim (numbers, comparisons, conditions, and scope match).
   - "overclaimed": the paper contains related evidence, but the claim is broader, stronger, or omits important caveats/exceptions.
   - "contradicted": the paper's data/tables directly contradict the claim (e.g., wrong number, opposite comparison).
   - "insufficient": after checking the paper, there is not enough evidence to confirm or refute the claim.
3. Return ONLY valid JSON with keys:
   - "verdict": one of ["warranted", "overclaimed", "contradicted", "insufficient"]
   - "confidence": float between 0.0 and 1.0
   - "predicted_eids": list of 1-4 exact existing block IDs (e.g. ["b024", "b030"]) from the paper; empty list [] allowed only for "insufficient"
   - "issue_tags": list from ["numerical_inconsistency", "unsupported_generalization", "evidence_missing_or_incomplete", "comparison_not_supported", "mismatched_experimental_conditions", "other"] (use [] if warranted with no issues)
   - "rationale_short": concise 1-3 sentence explanation citing exact block IDs and numbers from the paper.
"""


def run_baseline_instance(
    client: GeminiClient,
    paper: PaperDocument,
    instance: Dict[str, Any],
    max_paper_chars: int = 120000,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Run single-pass baseline on one claim + full paper."""
    full_text = paper.render_full_text(include_headings=True)
    truncated = len(full_text) > max_paper_chars
    context_text = full_text[:max_paper_chars]

    claim_text = instance["claim"]["text"]
    user_prompt = (
        f"CLAIM TO VERIFY:\n{claim_text}\n\n"
        f"FULL PAPER BLOCKS (cite exact bid values like b001, b002):\n{context_text}\n\n"
        "Respond with JSON only."
    )

    raw_response = client.generate_json(BASELINE_SYSTEM_PROMPT, user_prompt)
    prediction, sanitize_notes = sanitize_prediction(
        raw_response, instance["instance_id"], paper.valid_bids
    )

    log_entry = {
        "instance_id": instance["instance_id"],
        "paper_id": paper.paper_id,
        "method": "baseline",
        "model": client.model,
        "context_chars": len(context_text),
        "total_paper_chars": len(full_text),
        "truncated": truncated,
        "raw_response": raw_response,
        "sanitize_notes": sanitize_notes,
        "final_prediction": prediction,
    }
    return prediction, log_entry
