"""No inference calls: adapter transport and isolation contract tests."""
import json
from types import SimpleNamespace

import pytest

from src.codex_client import CodexClient
from src.paper_loader import PaperDocument
from src.retrieval import PaperRetriever


def test_cli_accepts_transport_warning_preserves_raw_and_isolates(monkeypatch, tmp_path):
    events = [
        {"type": "item.completed", "item": {"type": "error", "message": "HTTP fallback"}},
        {"type": "item.completed", "item": {"type": "agent_message", "text": '{"answer":42}'}},
        {"type": "turn.completed", "usage": {"input_tokens": 9, "output_tokens": 3}},
    ]
    def run(command, **kw):
        assert kw["cwd"] != str(tmp_path)
        assert "--ephemeral" in command and "--ignore-user-config" in command
        assert "resume" not in command
        assert "only supplied context" in kw["input"]
        return SimpleNamespace(stdout="\n".join(map(json.dumps, events)), stderr="", returncode=0)
    monkeypatch.setattr("src.codex_client.shutil.which", lambda _: "codex")
    monkeypatch.setattr("src.codex_client.subprocess.run", run)
    client = CodexClient("test", tmp_path)
    assert client.generate_json("task", "claim") == {"answer": 42}
    assert (tmp_path / "calls/001_unknown/response.txt").read_text() == '{"answer":42}'
    assert client.stats.total_tokens == 12


def test_cli_rejects_tool_use(monkeypatch, tmp_path):
    monkeypatch.setattr("src.codex_client.shutil.which", lambda _: "codex")
    monkeypatch.setattr("src.codex_client.subprocess.run", lambda *a, **k: SimpleNamespace(
        stdout=json.dumps({"type":"item.completed", "item":{"type":"command_execution"}}),
        stderr="", returncode=0))
    with pytest.raises(RuntimeError, match="used tools"):
        CodexClient("test", tmp_path).generate_json("task", "claim")
    assert (tmp_path / "calls/001_unknown/stdout.jsonl").exists()


def test_retrieval_indexes_headings_too():
    paper = PaperDocument({"paper_id":"synthetic", "title":"test", "blocks":[
        {"bid":"b1", "kind":"heading", "text":"uniqueheading"},
        {"bid":"b2", "kind":"text", "text":"body"}]})
    retriever = PaperRetriever(paper)
    assert retriever.n_docs == 2
    assert retriever.search(["uniqueheading"], top_k=1)[0].block.bid == "b1"
