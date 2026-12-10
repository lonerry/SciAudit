"""Full-paper BM25 + numerical/entity/table-aware evidence retriever."""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple

from src.paper_loader import PaperBlock, PaperDocument

STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "with", "by",
    "as", "is", "are", "was", "were", "be", "been", "being", "that", "this",
    "these", "those", "it", "its", "from", "at", "into", "than", "then", "also",
    "we", "our", "their", "they", "which", "while", "when", "where", "can",
    "may", "might", "shows", "show", "using", "used", "use", "across", "all",
}

TOKEN_RE = re.compile(r"[a-zA-Z0-9]+(?:[._-][a-zA-Z0-9]+)*%?")
NUM_RE = re.compile(r"\b\d+(?:\.\d+)?%?\b")


def tokenize(text: str) -> List[str]:
    raw_tokens = TOKEN_RE.findall(text.lower())
    out: List[str] = []
    for tok in raw_tokens:
        clean = tok.strip("._-")
        if not clean or clean in STOPWORDS:
            continue
        out.append(clean)
        # Also index numeric prefix without trailing % for matching 72.8% vs 72.8
        if clean.endswith("%") and len(clean) > 1:
            out.append(clean[:-1])
    return out


def extract_numbers(text: str) -> List[str]:
    nums = []
    for m in NUM_RE.findall(text):
        nums.append(m.rstrip("%"))
    return list(dict.fromkeys(nums))


@dataclass
class RetrievalHit:
    block: PaperBlock
    score: float
    bm25_score: float
    numeric_bonus: float
    kind_bonus: float
    matched_numbers: List[str]

    def to_log_dict(self) -> Dict[str, object]:
        return {
            "bid": self.block.bid,
            "kind": self.block.kind,
            "section": self.block.section,
            "page": self.block.page,
            "score": round(self.score, 4),
            "bm25_score": round(self.bm25_score, 4),
            "numeric_bonus": round(self.numeric_bonus, 4),
            "kind_bonus": round(self.kind_bonus, 4),
            "matched_numbers": self.matched_numbers,
        }


class PaperRetriever:
    """Indexes all non-heading blocks of a PaperDocument and ranks evidence candidates."""

    def __init__(self, paper: PaperDocument, k1: float = 1.5, b: float = 0.75) -> None:
        self.paper = paper
        self.k1 = k1
        self.b = b
        self.docs: List[PaperBlock] = list(paper.blocks)
        self.tokenized_docs: List[List[str]] = [
            tokenize(f"{blk.section} {blk.label} {blk.text}") for blk in self.docs
        ]
        self.doc_freqs: List[Counter] = [Counter(toks) for toks in self.tokenized_docs]
        self.doc_lens: List[int] = [len(toks) for toks in self.tokenized_docs]
        self.avgdl: float = sum(self.doc_lens) / max(1, len(self.doc_lens))
        self.df: Counter = Counter()
        for cnt in self.doc_freqs:
            for term in cnt:
                self.df[term] += 1
        self.n_docs = len(self.docs)

    def _bm25(self, query_tokens: Sequence[str], doc_idx: int) -> float:
        score = 0.0
        dl = self.doc_lens[doc_idx]
        if dl == 0:
            return 0.0
        tf_map = self.doc_freqs[doc_idx]
        for q in query_tokens:
            tf = tf_map.get(q, 0)
            if tf == 0:
                continue
            df = self.df.get(q, 0)
            idf = math.log(1.0 + (self.n_docs - df + 0.5) / (df + 0.5))
            denom = tf + self.k1 * (1.0 - self.b + self.b * (dl / max(1e-9, self.avgdl)))
            score += idf * (tf * (self.k1 + 1.0)) / denom
        return score

    def search(
        self,
        queries: Sequence[str],
        top_k: int = 10,
        expand_neighbors: bool = True,
    ) -> List[RetrievalHit]:
        """Rank all blocks using multi-query BM25 + numeric overlap + table/results boost."""
        combined_text = " ".join(queries)
        query_nums = extract_numbers(combined_text)
        tokenized_queries = [tokenize(q) for q in queries if q.strip()]

        hits: List[RetrievalHit] = []
        for idx, blk in enumerate(self.docs):
            # Take max + damped sum across queries so sub-queries complement each other
            q_scores = sorted((self._bm25(qt, idx) for qt in tokenized_queries), reverse=True)
            bm25 = q_scores[0] + 0.35 * sum(q_scores[1:]) if q_scores else 0.0

            # Exact number match bonus (crucial for scientific tables & results)
            blk_nums = set(extract_numbers(blk.text))
            matched_nums = [n for n in query_nums if n in blk_nums]
            numeric_bonus = 2.5 * len(matched_nums)

            # Slight boost for tables/captions and penalty for References
            kind_bonus = 0.0
            if blk.kind in ("table", "caption"):
                kind_bonus += 0.6
            if "reference" in blk.section.lower():
                kind_bonus -= 3.0

            total = bm25 + numeric_bonus + kind_bonus
            hits.append(
                RetrievalHit(
                    block=blk,
                    score=total,
                    bm25_score=bm25,
                    numeric_bonus=numeric_bonus,
                    kind_bonus=kind_bonus,
                    matched_numbers=matched_nums,
                )
            )

        hits.sort(key=lambda h: h.score, reverse=True)
        top_hits = hits[:top_k]

        if not expand_neighbors:
            return top_hits

        # Neighbor expansion: if a table or caption is in top hits, include adjacent non-heading block
        # because PDF extraction often places table numbers immediately before/after the Table caption.
        seen_bids = {h.block.bid for h in top_hits}
        extra: List[RetrievalHit] = []
        for h in top_hits[:6]:
            if h.block.kind in ("table", "caption") or "table" in h.block.text.lower():
                for nb in self.paper.get_neighbors(h.block.bid, window=1):
                    if nb.kind != "heading" and nb.bid not in seen_bids and "reference" not in nb.section.lower():
                        seen_bids.add(nb.bid)
                        extra.append(
                            RetrievalHit(
                                block=nb,
                                score=max(0.0, h.score - 0.5),
                                bm25_score=0.0,
                                numeric_bonus=0.0,
                                kind_bonus=0.0,
                                matched_numbers=[],
                            )
                        )
        return (top_hits + extra)[: top_k + 4]
