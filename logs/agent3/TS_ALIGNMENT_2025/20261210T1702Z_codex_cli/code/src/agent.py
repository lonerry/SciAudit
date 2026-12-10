"""Multi-step scientific claim verification agent:
Stage 1: Claim Analysis & Full-Paper Retrieval (BM25 + numeric/table boost + neighbor expansion)
Stage 2: Evidence-Grounded Verification
Stage 3: Independent Self-Check (deterministic bid/number check + LLM audit + optional re-retrieval)
"""
from __future__ import annotations

from typing import Any, Dict, List, Tuple

from src.llm_client import GeminiClient
from src.paper_loader import PaperBlock, PaperDocument
from src.retrieval import PaperRetriever, extract_numbers
from src.validation import sanitize_prediction

STAGE1_ANALYSIS_SYSTEM = """You are Stage 1 (Claim Analyzer) of a scientific claim verification agent.
Given a scientific claim, extract the exact entities, metrics, numbers, datasets, comparison direction, and scope constraints that must be verified against the paper, and generate 3-4 targeted search queries to locate the exact results/tables/sections in the paper.
Return JSON ONLY with keys:
- "methods": list of model/method names
- "datasets": list of dataset/benchmark names
- "metrics": list of metric names (e.g., ASR, MSE, Spearman rho, Fleiss kappa, accuracy)
- "numbers": list of exact numerical values mentioned in the claim
- "scope_or_caveats": short string describing any universal quantifiers ("all", "always", "significantly") or conditions
- "search_queries": list of 3-4 concise keyword queries to find both primary tables/numbers and potential caveats/limitations.
"""

STAGE2_VERIFY_SYSTEM = """You are Stage 2 (Evidence Verifier) of a scientific claim verification agent.
You receive ONE scientific claim, a structured analysis of its key facets, and a set of RETRIEVED candidate blocks from the full paper.
Rules:
1. Base your judgment ONLY on the provided paper blocks. Never use outside knowledge.
2. Check EVERY number, metric, dataset, model name, comparison direction, and scope qualifier carefully.
3. Pay special attention to discrepancies between prose and tables (tables are the primary empirical record) and to overclaiming (strong claims like "notably significant" or "all" when tables show mixed/partial results or preliminary demos).
4. Select the minimal, exact set of block IDs (1-4 bids from the retrieved candidates) that directly provide the empirical evidence.
5. Verdicts:
   - "warranted": retrieved blocks directly confirm all numbers, comparisons, and scope of the claim.
   - "overclaimed": retrieved blocks support only a narrower, weaker, or more mixed finding than the claim states.
   - "contradicted": retrieved blocks (especially tables) directly contradict a number or comparison in the claim.
   - "insufficient": retrieved blocks do not contain enough evidence to confirm or refute the claim.
Return JSON ONLY with keys:
- "verdict": one of ["warranted", "overclaimed", "contradicted", "insufficient"]
- "confidence": float 0.0-1.0
- "predicted_eids": list of exact block IDs from the provided candidates
- "issue_tags": list from ["numerical_inconsistency", "unsupported_generalization", "evidence_missing_or_incomplete", "comparison_not_supported", "mismatched_experimental_conditions", "other"]
- "rationale_short": 1-3 concise sentences citing exact block IDs and numbers.
"""

STAGE3_SELFCHECK_SYSTEM = """You are Stage 3 (Independent Self-Check Auditor) of a scientific claim verification agent.
You audit the preliminary verdict and selected evidence blocks produced by Stage 2.
Carefully verify:
1. Citation validity: Does every cited block ID actually contain evidence relevant to the claim? Remove irrelevant/redundant block IDs and add any crucial retrieved block ID that was missed.
2. Numerical & Table fidelity: Do ALL numbers in the claim match the exact numbers in the tables/results blocks? If a table reports a different number than a prose claim (e.g., 0.5927 vs 0.40), the verdict MUST be "contradicted" with issue_tag "numerical_inconsistency".
3. Scope & Overclaiming check: Does the claim overstate a preliminary/mixed result (e.g., claiming "notably significant improvement" when the table shows mixed/worse entries on some settings and the authors admit it is a preliminary demo)? If so, verdict MUST be "overclaimed" with "unsupported_generalization".
4. Completeness: If crucial evidence (e.g., a referenced Table or Limitation) is missing from the retrieved candidates, set "needs_more_evidence": true and provide 1-2 targeted "followup_queries".
Return JSON ONLY with keys:
- "audit_passed": boolean
- "needs_more_evidence": boolean
- "followup_queries": list of strings (empty if needs_more_evidence is false)
- "changed_verdict": boolean
- "change_reason": short explanation of any change or why the preliminary decision was kept
- "verdict": final verdict in ["warranted", "overclaimed", "contradicted", "insufficient"]
- "confidence": float 0.0-1.0
- "predicted_eids": final list of exact block IDs from the provided candidates
- "issue_tags": list from ["numerical_inconsistency", "unsupported_generalization", "evidence_missing_or_incomplete", "comparison_not_supported", "mismatched_experimental_conditions", "other"]
- "rationale_short": concise final 1-3 sentence explanation citing exact block IDs and numbers.
"""


def _format_blocks(blocks: List[PaperBlock]) -> str:
    return "\n\n".join(b.format_for_prompt() for b in blocks)


SCIENTIFIC_CHECKS = """
General scientific audit rules: read table headers and metric direction, compute relevant
comparisons from cell values rather than trusting a Wins row. Distinguish majority (>half)
from largest win count; account for ties and rounding, comparison within a model family
versus across all models, and wins versus statistical significance. Observed losses do not
establish a causal mechanism. Finite experiment coverage does not establish a universal
claim. Missing evidence of priority does not prove priority false. Abstract/conclusion
repetitions alone do not establish empirical results. Do not invent unreadable figures,
formulas or unavailable appendix results. If key evidence is missing, request targeted
retrieval and explicitly retain residual limitations. Give concise checkable calculations.
"""
STAGE2_VERIFY_SYSTEM += SCIENTIFIC_CHECKS
STAGE3_SELFCHECK_SYSTEM += SCIENTIFIC_CHECKS


def _deterministic_check(
    claim_text: str, pred: Dict[str, Any], paper: PaperDocument
) -> Dict[str, Any]:
    """Python-level deterministic audit of bid existence and numerical coverage."""
    valid_bids = paper.valid_bids
    invalid_bids = [e for e in pred.get("predicted_eids", []) if e not in valid_bids]
    claim_nums = extract_numbers(claim_text)
    ev_text = " ".join(
        paper.get_block(e).text for e in pred.get("predicted_eids", []) if paper.get_block(e) is not None
    )
    ev_nums = set(extract_numbers(ev_text))
    missing_nums = [n for n in claim_nums if n not in ev_nums]
    return {
        "invalid_bids": invalid_bids,
        "claim_numbers": claim_nums,
        "missing_numbers_in_selected_evidence": missing_nums,
    }


def run_agent_instance(
    client: GeminiClient,
    paper: PaperDocument,
    instance: Dict[str, Any],
    top_k: int = 10,
    enable_self_check: bool = True,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Run the 3-stage agent on one claim + full paper."""
    claim_text = instance["claim"]["text"]
    iid = instance["instance_id"]

    # --- STAGE 1: Claim Analysis & Full-Paper Retrieval ---
    stage1_prompt = f"CLAIM:\n{claim_text}\n\nExtract facets and search queries as JSON."
    analysis = client.generate_json(STAGE1_ANALYSIS_SYSTEM, stage1_prompt)
    queries = [claim_text] + [str(q) for q in analysis.get("search_queries", []) if str(q).strip()]

    retriever = PaperRetriever(paper)
    hits = retriever.search(queries=queries, top_k=top_k, expand_neighbors=True)
    candidate_blocks = [h.block for h in hits]

    # --- STAGE 2: Evidence-Grounded Verification ---
    stage2_prompt = (
        f"CLAIM:\n{claim_text}\n\n"
        f"CLAIM ANALYSIS:\n{analysis}\n\n"
        f"RETRIEVED PAPER BLOCKS ({len(candidate_blocks)} of {len(paper.blocks)} total blocks):\n"
        f"{_format_blocks(candidate_blocks)}\n\n"
        "Verify the claim and return JSON."
    )
    stage2_raw = client.generate_json(STAGE2_VERIFY_SYSTEM, stage2_prompt)
    prelim_pred, prelim_notes = sanitize_prediction(stage2_raw, iid, paper.valid_bids)

    log_entry: Dict[str, Any] = {
        "instance_id": iid,
        "paper_id": paper.paper_id,
        "method": "agent" if enable_self_check else "agent_no_selfcheck",
        "model": client.model,
        "enable_self_check": enable_self_check,
        "stage1_analysis": analysis,
        "stage1_queries": queries,
        "stage1_retrieved": [h.to_log_dict() for h in hits],
        "stage1_context": _format_blocks(candidate_blocks),
        "retrieval_scope": {"total_blocks": len(paper.blocks), "indexed_blocks": retriever.n_docs,
                            "limitation": "Lexical ranking can miss semantic matches; figures limited to extracted text."},
        "stage2_raw": stage2_raw,
        "stage2_sanitized": prelim_pred,
        "stage2_sanitize_notes": prelim_notes,
        "stage2_transformations": {k: {"before": stage2_raw.get(k), "after": v}
                                   for k, v in prelim_pred.items() if stage2_raw.get(k) != v},
    }

    if not enable_self_check:
        log_entry["final_prediction"] = prelim_pred
        return prelim_pred, log_entry

    # --- STAGE 3: Independent Self-Check & Optional Targeted Re-Retrieval ---
    det_check = _deterministic_check(claim_text, prelim_pred, paper)
    stage3_prompt = (
        f"CLAIM:\n{claim_text}\n\n"
        f"STAGE 2 PRELIMINARY DECISION:\n{prelim_pred}\n\n"
        f"DETERMINISTIC PYTHON CHECK:\n{det_check}\n\n"
        f"RETRIEVED PAPER BLOCKS:\n{_format_blocks(candidate_blocks)}\n\n"
        "Audit the preliminary decision and return JSON."
    )
    stage3_raw = client.generate_json(STAGE3_SELFCHECK_SYSTEM, stage3_prompt)

    re_retrieved_log: List[Dict[str, Any]] = []
    final_raw = stage3_raw

    # Optional targeted second retrieval if Stage 3 flags missing evidence
    if stage3_raw.get("needs_more_evidence") and stage3_raw.get("followup_queries"):
        followup_qs = [str(q) for q in stage3_raw.get("followup_queries", []) if str(q).strip()]
        extra_hits = retriever.search(queries=followup_qs, top_k=6, expand_neighbors=True)
        existing_bids = {b.bid for b in candidate_blocks}
        new_blocks = [h.block for h in extra_hits if h.block.bid not in existing_bids]
        if new_blocks:
            re_retrieved_log = [h.to_log_dict() for h in extra_hits if h.block.bid not in existing_bids]
            combined_blocks = candidate_blocks + new_blocks
            revision_prompt = (
                f"CLAIM:\n{claim_text}\n\n"
                f"PREVIOUS DECISION:\n{stage3_raw}\n\n"
                f"NEWLY RETRIEVED BLOCKS:\n{_format_blocks(new_blocks)}\n\n"
                f"ALL RETRIEVED BLOCKS:\n{_format_blocks(combined_blocks)}\n\n"
                "Re-audit with the new evidence and return final JSON (set needs_more_evidence to false)."
            )
            final_raw = client.generate_json(STAGE3_SELFCHECK_SYSTEM, revision_prompt)

    final_pred, final_notes = sanitize_prediction(final_raw, iid, paper.valid_bids)

    log_entry["stage3_deterministic_check"] = det_check
    log_entry["stage3_selfcheck_raw"] = stage3_raw
    log_entry["stage3_reretrieved"] = re_retrieved_log
    log_entry["stage3_final_raw"] = final_raw
    log_entry["stage3_sanitize_notes"] = final_notes
    log_entry["stage3_transformations"] = {k: {"before": final_raw.get(k), "after": v}
                                          for k, v in final_pred.items() if final_raw.get(k) != v}
    log_entry["stage3_removed_metadata"] = sorted(set(final_raw) - set(final_pred))
    log_entry["verdict_changed_by_selfcheck"] = prelim_pred["verdict"] != final_pred["verdict"]
    log_entry["eids_changed_by_selfcheck"] = set(prelim_pred["predicted_eids"]) != set(
        final_pred["predicted_eids"]
    )
    log_entry["final_prediction"] = final_pred

    return final_pred, log_entry
