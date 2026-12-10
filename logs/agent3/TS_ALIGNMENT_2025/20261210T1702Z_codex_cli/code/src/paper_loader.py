"""Paper loading and block access utilities."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Set


@dataclass
class PaperBlock:
    bid: str
    kind: str
    text: str
    section: str = ""
    page: Any = None
    label: str = ""

    def format_for_prompt(self, max_chars: Optional[int] = None) -> str:
        meta_parts = [self.bid, self.kind]
        if self.section:
            meta_parts.append(f"sec={self.section}")
        if self.page is not None:
            meta_parts.append(f"p.{self.page}")
        if self.label:
            meta_parts.append(self.label)
        header = "[" + " | ".join(meta_parts) + "]"
        body = self.text if max_chars is None else self.text[:max_chars]
        return f"{header}\n{body}"


class PaperDocument:
    """In-memory representation of a full scientific paper split into ordered blocks."""

    def __init__(self, raw: Dict[str, Any], path: Optional[Path] = None) -> None:
        self.paper_id: str = raw["paper_id"]
        self.title: str = raw["title"]
        self.source: Dict[str, Any] = raw.get("source", {})
        self.path: Optional[Path] = path
        self.blocks: List[PaperBlock] = [
            PaperBlock(
                bid=b["bid"],
                kind=b["kind"],
                text=b["text"],
                section=b.get("section", ""),
                page=b.get("page"),
                label=b.get("label", ""),
            )
            for b in raw["blocks"]
        ]
        self._by_bid: Dict[str, PaperBlock] = {b.bid: b for b in self.blocks}
        self._index_by_bid: Dict[str, int] = {b.bid: i for i, b in enumerate(self.blocks)}

    @property
    def valid_bids(self) -> Set[str]:
        return set(self._by_bid.keys())

    def get_block(self, bid: str) -> Optional[PaperBlock]:
        return self._by_bid.get(bid)

    def get_neighbors(self, bid: str, window: int = 1) -> List[PaperBlock]:
        idx = self._index_by_bid.get(bid)
        if idx is None:
            return []
        lo = max(0, idx - window)
        hi = min(len(self.blocks), idx + window + 1)
        return self.blocks[lo:hi]

    def render_full_text(self, include_headings: bool = True) -> str:
        parts = [f"PAPER: {self.paper_id} — {self.title}\n"]
        for b in self.blocks:
            if not include_headings and b.kind == "heading":
                continue
            parts.append(b.format_for_prompt())
        return "\n\n".join(parts)


def load_paper(article_path: str | Path, root_dir: Optional[Path] = None) -> PaperDocument:
    p = Path(article_path)
    if not p.is_absolute() and root_dir is not None:
        p = root_dir / p
    if not p.exists():
        raise FileNotFoundError(f"Paper file not found: {p}")
    raw = json.loads(p.read_text(encoding="utf-8"))
    return PaperDocument(raw=raw, path=p)


def load_jsonl(path: str | Path) -> List[Dict[str, Any]]:
    p = Path(path)
    records: List[Dict[str, Any]] = []
    with p.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                records.append(json.loads(stripped))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_no} of {p}: {exc}") from exc
    return records


def save_jsonl(path: str | Path, records: List[Dict[str, Any]]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
