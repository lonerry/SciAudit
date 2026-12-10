#!/usr/bin/env python3
"""Convert downloaded PDFs into structured paper JSON files (schemas/paper.schema.json)
and generate data/submission/paper_sources.jsonl.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent

PAPERS_META: List[Dict[str, Any]] = [
    {
        "paper_id": "P17",
        "pdf": "raw_pdfs/P17.pdf",
        "title": "MCPTox: A Benchmark for Tool Poisoning Attack on Real-World MCP Servers",
        "source_url": "https://ojs.aaai.org/index.php/AAAI/article/view/40895",
        "arxiv_url": "https://arxiv.org/abs/2508.14925",
        "doi": "10.48550/arXiv.2508.14925",
        "authors": [
            "Zhiqiang Wang",
            "Yichao Gao",
            "Yanting Wang",
            "Suyuan Liu",
            "Haifeng Sun",
            "Haoran Cheng",
            "Guanquan Shi",
            "Haohua Du",
            "Xiang-Yang Li",
        ],
        "year": 2026,
        "version": "arXiv:2508.14925 (AAAI 2026 camera-ready preprint)",
    },
    {
        "paper_id": "P50",
        "pdf": "raw_pdfs/P50.pdf",
        "title": "Flaw or Artifact? Rethinking Prompt Sensitivity in Evaluating LLMs",
        "source_url": "https://aclanthology.org/2025.emnlp-main.1006/",
        "arxiv_url": "https://aclanthology.org/2025.emnlp-main.1006.pdf",
        "doi": "10.18653/v1/2025.emnlp-main.1006",
        "authors": [
            "Andong Hua",
            "Kenan Tang",
            "Chenhe Gu",
            "Jindong Gu",
            "Eric Wong",
            "Yao Qin",
        ],
        "year": 2025,
        "version": "EMNLP 2025 Main Conference (pp. 19889-19899)",
    },
]

SECTION_RE = re.compile(
    r"^(?:(?:Abstract|ABSTRACT|Introduction|Related Work|Background|Methodology|Method|Experiments?|Results?|Discussion|Conclusion|Conclusions|Limitations|Ethics Statement|Ethical Considerations|Acknowledgments?|References|Appendix)\b|(?:[1-9][0-9]?(?:\.[0-9]+)?|[A-F](?:\.[0-9]+)?)\s+[A-Z][A-Za-z0-9 ,:\-/\(\)&]{2,80})$"
)
TABLE_RE = re.compile(r"^(Table\s+\d+[a-zA-Z]?)\s*[:.]?\s*(.*)$")
FIGURE_RE = re.compile(r"^(Fig(?:ure)?\.?\s+\d+[a-zA-Z]?)\s*[:.]?\s*(.*)$")


def clean_text(raw: str) -> str:
    # Fix soft hyphens and line-break hyphenations
    text = raw.replace("\u00ad", "").replace("\r", "\n")
    text = re.sub(r"([A-Za-z])-\n([a-z])", r"\1\2", text)
    # Collapse multiple spaces within lines
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.split("\n")]
    return "\n".join(lines)


def split_page_into_chunks(page_text: str, page_num: int, current_section: str) -> Tuple[List[Dict[str, Any]], str]:
    cleaned = clean_text(page_text)
    lines = [ln for ln in cleaned.split("\n") if ln]
    if not lines:
        return [], current_section

    chunks: List[Dict[str, Any]] = []
    buf: List[str] = []
    buf_kind = "text"
    buf_label: Optional[str] = None
    buf_section = current_section

    def flush():
        nonlocal buf, buf_kind, buf_label
        if not buf:
            return
        joined = " ".join(buf).strip()
        joined = re.sub(r"\s{2,}", " ", joined)
        if len(joined) >= 15:
            blk: Dict[str, Any] = {
                "kind": buf_kind,
                "section": buf_section,
                "page": page_num,
                "text": joined,
            }
            if buf_label:
                blk["label"] = buf_label
            chunks.append(blk)
        buf = []
        buf_kind = "text"
        buf_label = None

    for ln in lines:
        # Skip standalone page numbers or running headers
        if re.fullmatch(r"\d{1,5}", ln):
            continue

        # Check Table start
        m_tab = TABLE_RE.match(ln)
        if m_tab:
            flush()
            buf_kind = "table"
            buf_label = m_tab.group(1)
            buf_section = current_section
            buf.append(ln)
            continue

        # Check Figure caption start
        m_fig = FIGURE_RE.match(ln)
        if m_fig:
            flush()
            buf_kind = "caption"
            buf_label = m_fig.group(1)
            buf_section = current_section
            buf.append(ln)
            continue

        # Check Section heading
        if SECTION_RE.match(ln) and len(ln) <= 90 and not ln.endswith("."):
            flush()
            current_section = ln
            buf_section = current_section
            chunks.append(
                {
                    "kind": "heading",
                    "section": current_section,
                    "page": page_num,
                    "text": ln,
                }
            )
            continue

        # If we are collecting a table or caption, stop when a new prose paragraph clearly starts or length gets large
        cur_len = sum(len(x) for x in buf)
        if buf_kind == "caption" and cur_len > 450 and ln[0].isupper() and (buf[-1].endswith(".") or buf[-1].endswith(")")):
            flush()
            buf_section = current_section
        elif buf_kind == "table" and cur_len > 1400:
            flush()
            buf_section = current_section
        elif buf_kind == "text" and cur_len > 900 and buf and buf[-1].endswith("."):
            flush()
            buf_section = current_section

        buf.append(ln)

    flush()
    return chunks, current_section


def build_paper(meta: Dict[str, Any]) -> Dict[str, Any]:
    pdf_path = ROOT / meta["pdf"]
    reader = PdfReader(str(pdf_path))
    blocks: List[Dict[str, Any]] = []
    current_section = "Title / Header"

    for page_idx, page in enumerate(reader.pages, start=1):
        txt = page.extract_text() or ""
        page_chunks, current_section = split_page_into_chunks(txt, page_idx, current_section)
        blocks.extend(page_chunks)

    # Assign stable sequential bid
    numbered_blocks: List[Dict[str, Any]] = []
    for i, blk in enumerate(blocks, start=1):
        item: Dict[str, Any] = {
            "bid": f"b{i:03d}",
            "kind": blk["kind"],
            "section": blk["section"],
            "page": blk["page"],
            "text": blk["text"],
        }
        if "label" in blk:
            item["label"] = blk["label"]
        numbered_blocks.append(item)

    paper_obj: Dict[str, Any] = {
        "paper_id": meta["paper_id"],
        "title": meta["title"],
        "source": {
            "url": meta["source_url"],
            "doi": meta["doi"],
            "authors": meta["authors"],
            "year": meta["year"],
        },
        "blocks": numbered_blocks,
    }
    return paper_obj


def main() -> None:
    out_dir = ROOT / "data" / "papers"
    out_dir.mkdir(parents=True, exist_ok=True)

    sources_records: List[Dict[str, Any]] = []
    for meta in PAPERS_META:
        paper = build_paper(meta)
        out_path = out_dir / f"{meta['paper_id']}.json"
        out_path.write_text(json.dumps(paper, ensure_ascii=False, indent=2), encoding="utf-8")

        kinds: Dict[str, int] = {}
        for b in paper["blocks"]:
            kinds[b["kind"]] = kinds.get(b["kind"], 0) + 1
        print(f"{meta['paper_id']}: {len(paper['blocks'])} blocks -> {kinds}")

        sources_records.append(
            {
                "paper_id": meta["paper_id"],
                "title": meta["title"],
                "source": meta["source_url"],
                "doi": meta["doi"],
                "authors": meta["authors"],
                "year": meta["year"],
                "version": meta["version"],
            }
        )

    sources_path = ROOT / "data" / "submission" / "paper_sources.jsonl"
    sources_path.parent.mkdir(parents=True, exist_ok=True)
    with sources_path.open("w", encoding="utf-8") as f:
        for rec in sources_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"Wrote {sources_path} ({len(sources_records)} papers)")


if __name__ == "__main__":
    main()
