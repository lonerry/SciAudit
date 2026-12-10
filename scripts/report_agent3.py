"""Validate and document a completed run without loading human annotations."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.paper_loader import load_jsonl, load_paper, save_jsonl
from src.validation import validate_predictions_file


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(run_id):
    dest = ROOT / "logs/agent3/TS_ALIGNMENT_2025" / run_id
    report = ROOT / "reports/agent3/TS_ALIGNMENT_2025"
    report.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((dest / "manifest.json").read_text(encoding="utf-8"))
    wall_elapsed = (datetime.fromtimestamp((dest / "manifest.json").stat().st_mtime, timezone.utc)
                    - datetime.fromisoformat(manifest["created_utc"])).total_seconds()
    prior = json.loads((dest / "pre_resume_manifest.json").read_text(encoding="utf-8")) if (dest / "pre_resume_manifest.json").exists() else None
    assert manifest["status"] == "complete"
    inputs = ROOT / "data/drafts/TS_ALIGNMENT_2025/inputs.jsonl"
    output = inputs.parent / "agent_raw.jsonl"
    corpus = ROOT / "data/papers/TS_ALIGNMENT_2025.json"
    assert sha(inputs) == sha(dest / "frozen_inputs.jsonl") == manifest["config"]["inputs_sha256"]
    assert sha(corpus) == sha(dest / "frozen_corpus.json") == manifest["config"]["corpus_sha256"]
    assert sha(output) == manifest["output_sha256"]
    for name, digest in manifest["config"]["code_sha256"].items():
        assert sha(dest / "code" / name) == digest
    insts, preds, traces = load_jsonl(inputs), load_jsonl(output), load_jsonl(dest / "trace.jsonl")
    expected = [f"ts_alignment_{i:02}" for i in range(1,7)]
    assert [r["instance_id"] for r in insts] == [r["instance_id"] for r in preds] == expected
    assert [r["instance_id"] for r in traces] == expected
    assert not validate_predictions_file(output, inputs)
    paper = load_paper(corpus)
    assert len(paper.blocks) == 186
    calls = sorted((dest / "calls").iterdir())
    completed_calls = []
    failed_calls = []
    usage = []
    for call in calls:
        if (call / "timeout.json").exists():
            failed_calls.append(call.name)
            continue
        meta = json.loads((call / "metadata.json").read_text(encoding="utf-8"))
        assert meta["returncode"] == 0 and not meta["tool_items"]
        assert (call / "response.txt").exists() and (call / "parsed.json").exists()
        usage.append(meta["usage"])
        completed_calls.append(call)
    for inst, trace in zip(insts, traces):
        instance_calls = [c for c in completed_calls if c.name.endswith(inst["instance_id"])]
        assert len(instance_calls) >= 3
        assert trace["retrieval_scope"]["indexed_blocks"] == 186
        assert trace["stage1_queries"] and trace["stage1_retrieved"]
        assert "stage2_raw" in trace and "stage3_deterministic_check" in trace and "stage3_selfcheck_raw" in trace
        candidates = {h["bid"] for h in trace["stage1_retrieved"] + trace["stage3_reretrieved"]}
        assert set(trace["final_prediction"]["predicted_eids"]) <= candidates
        for call in instance_calls:
            user = (call / "user.txt").read_text(encoding="utf-8")
            assert user.startswith("CLAIM:\n" + inst["claim"]["text"])
            assert not re.search(r"manual\.jsonl|final_annotations\.jsonl|llm_corrected\.jsonl|reviews\.jsonl", user)
    # Scan only this run and new code/report artifacts, never human-answer files.
    secret_patterns = [r"sk-[A-Za-z0-9_-]{20,}", r"AIza[A-Za-z0-9_-]{25,}",
                       r"gh[pousr]_[A-Za-z0-9_]{20,}", r"Bearer\s+[A-Za-z0-9._-]{20,}",
                       r"[?&]key=[A-Za-z0-9_-]{12,}"]
    # Frozen source contains templates/variable names, not real keys.
    for p in dest.rglob("*"):
        if p.is_file():
            text = p.read_text(encoding="utf-8", errors="replace")
            assert not any(re.search(pattern, text) for pattern in secret_patterns), f"possible secret: {p}"
    checks = {}
    for label, command in [
        ("prediction_schema", ["scripts/validate.py", "--kind", "prediction", "--path", str(output), "--inputs", str(inputs)]),
        ("existing_submission", ["scripts/check_submission.py", "--data-dir", "data/submission"]),
        ("tests", ["-m", "pytest", "-q"]),
    ]:
        proc = subprocess.run([sys.executable, "-X", "utf8", *command], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        checks[label] = {"returncode": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr}
        assert proc.returncode == 0, checks[label]
    checks.update(integrity="pass", six_ordered_unique_ids="pass", all_186_blocks_indexed="pass",
                  stages_and_clean_context="pass", secret_scan="pass", frozen_code_hashes="pass")
    (report / "validation.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2), encoding="utf-8")
    pending = [{"instance_id": r["instance_id"], "status": "pending", "human_verdict": None,
                "human_evidence": None, "human_rationale": None, "annotator_id": None,
                "reviewer_id": None, "human_minutes": None, "changes_from_raw": None} for r in insts]
    save_jsonl(report / "human_review_pending.jsonl", pending)
    lines = ["# Automatic agent experiment (human review pending)", "",
             f"Run: `{run_id}`. Source code base: `{manifest['base_commit']}`; exact executed files and hashes are frozen under the run's `code/` directory.",
             "", "## Environment and reproduction", "",
             f"Python: {manifest['python']}. Platform: {manifest['platform']}.",
             "Dependencies: `logs/agent3/TS_ALIGNMENT_2025/" + run_id + "/pip_freeze.txt`.",
             "", "Windows PowerShell from repository root:", "", "```powershell",
             r"& C:\Users\USER\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe -m venv .venv",
             r".\.venv\Scripts\python.exe -m pip install -r requirements.txt",
             r".\.venv\Scripts\python.exe -X utf8 scripts/run_agent3.py --run-id NEW_UNIQUE_RUN_ID --model gpt-6.2-sol --top-k 24",
             r".\.venv\Scripts\python.exe -X utf8 scripts/report_agent3.py NEW_UNIQUE_RUN_ID", "```", "",
             "Backend: Codex CLI v0.174.0-alpha.17, existing ChatGPT login, OpenAI provider. An isolated smoke test's CLI banner selected `gpt-6.2-sol`; the experiment explicitly requests that model. The JSON event interface does not expose a server model revision. No Gemini/OpenRouter keys were available. Authentication secrets are not copied. CLI defaults: reasoning effort none (smoke-test banner), temperature/output cap/context window unknown. No explicit context truncation is applied by Python. Each prompt's exact content is logged.",
             "", f"Latest program segment time: {manifest['program_elapsed_sec']:.2f} seconds (the resumed segment only). Completed CLI calls in selected-run logs, including earlier partial-instance work: {len(completed_calls)}; timed-out calls: {failed_calls}. Available per-call usage totals: {json.dumps({k:sum(u.get(k,0) for u in usage if u) for k in ['input_tokens','cached_input_tokens','output_tokens','reasoning_output_tokens']})}. Timeout usage and cost unavailable (`null`); totals exclude unknown timeout usage. Usage includes CLI system instructions and cached tokens; it is not just article text.",
             "", f"Observed wall interval from manifest creation to its final write: {wall_elapsed:.2f} seconds, including the timeout and pause before resume. Earlier failed adapter run and smoke test are separate. Pre-resume segment active time: {prior['program_elapsed_sec'] if prior else 'unknown'} seconds, preserved in `pre_resume_manifest.json`; add it to latest-segment time for total measured program time.",
             "", "## Pipeline and changes", "",
             "Each claim has separate fresh CLI calls: facet/query analysis, verification, and self-check. Python ranks all 186 frozen blocks with BM25 plus numeric/table boosts, selects top 24 and expands neighbors (up to 28 candidates). Self-check includes deterministic bid/number coverage checks and a separate model audit; requested follow-up queries search the same full corpus, then a further fresh audit receives added blocks. Numerical coverage checks are lexical diagnostics, not proof of numerical agreement.",
             "", "The CLI adapter uses a new empty temporary cwd per stage, ignores user configuration, disables shell/apps, does not resume conversations, and rejects tool-execution events. Exact system/user prompts, original CLI stdout/stderr, final answer before parsing, parsed JSON, metadata, candidate scores/context and normalization differences are retained. The agent receives only the current claim, article candidates and that claim's current-stage results. Historical human/LLM answers are not used. Retrieval now indexes headings as well. Generic scientific checking instructions cover ties, majority, metric direction, statistical and causal limits.",
             "", "The first attempt `20261210T1700Z_codex_cli` stopped after its first analysis call: the adapter mistook a transport-warning item for a tool call. All files remain preserved. The replacement run uses a corrected adapter, fresh run_id and fresh calls; results were not selected against labels. WebSocket 403 warnings trigger the CLI's successful built-in HTTPS fallback. These transport retries are distinct from repeated scientific decisions.",
             "", "The replacement run's call 007 exceeded its 300-second timeout during a follow-up audit of claim 02. Its prompts and an explicit timeout record are retained; partial process stdout was not persisted by that adapter version, and no final response is claimed. A single technical resume checked unchanged hashes/settings, skipped completed claim 01 and restarted incomplete claim 02 with fresh calls. Previous responses remain available. The final manifest's llm_stats/time describe only the last segment; the totals above aggregate available call metadata. This logging gap is an explicit reproducibility limitation.",
             "", "`--resume` compares exact input, corpus, executed-code and settings hashes before loading completed records. New runs refuse reused log directories and archive any prior raw output by SHA-256 without inspecting it. The selected-run manifest binds the canonical output to this run. Frozen files are byte-preserved through `.gitattributes`.",
             "", "## Automatically obtained results", "", "| Instance | Verdict | Evidence | Self-check |", "|---|---|---|---|"]
    for pred, trace in zip(preds, traces):
        lines.append(f"| {pred['instance_id']} | {pred['verdict']} | {', '.join(pred['predicted_eids'])} | {'changed' if trace['verdict_changed_by_selfcheck'] else 'retained'}; follow-up blocks: {len(trace['stage3_reretrieved'])} |")
    for pred, trace in zip(preds, traces):
        lines += ["", "### " + pred["instance_id"], "", pred["rationale_short"], "",
                  "Self-check: " + trace["stage3_final_raw"].get("change_reason", "Not supplied"), ""]
        for bid in pred["predicted_eids"]:
            block = paper.get_block(bid)
            lines += [f"**{bid}** — section {block.section}; PDF page {block.page}; {block.label}", "",
                      *["> " + line for line in block.text.splitlines()], ""]
    lines += ["## Validation and limits", "",
              "JSON Schema and bid checks passed; exactly six unique ordered IDs match frozen inputs. Corpus/input/output hashes match. All claims have retrieval, verification and deterministic/model self-check traces, and evidence IDs come from retrieved candidates. The existing 12-claim P17/P50 submission passes its checker; nine tests pass, including transport-warning acceptance, tool-use rejection and heading retrieval. New logs pass a credential-pattern scan. Existing submission and human materials are unchanged.",
              "", "These are automatic raw predictions, not human-verified annotations. Finite lexical retrieval can miss evidence. The fixed text corpus limits access to images/formulas and unavailable appendices; author assertions of priority or causality cannot substitute for missing experiments. An unresolved model request for evidence remains a limitation. No baseline metrics are recomputed, and no scientific verdict is hardcoded in tests.",
              "", "A person must check all six claims, selected excerpts and calculations against the original PDF, record actual corrections and time, and obtain independent review before final annotation/submission. `human_review_pending.jsonl` is only a blank review form, not a valid human annotation. No corrected/review/final records were created."]
    (report / "reproduction.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"run_id": run_id, "calls": len(calls), "checks": "passed", "results": preds}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
