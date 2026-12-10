"""Isolated non-interactive CLI inference; never resumes a previous chat."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from src.llm_client import LLMCallStats, _extract_json


class CodexClient:
    def __init__(self, model: str, log_dir: Path, timeout: int = 300):
        self.model = model
        self.provider = "codex-cli/openai"
        self.log_dir = Path(log_dir) / "calls"
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.timeout = timeout
        self.stats = LLMCallStats()
        self.call_count = 0
        self.instance_id = "unknown"

    def generate_json(self, system_prompt: str, user_prompt: str) -> dict:
        self.call_count += 1
        dest = self.log_dir / f"{self.call_count:03d}_{self.instance_id}"
        dest.mkdir(exist_ok=False)
        (dest / "system.txt").write_text(system_prompt, encoding="utf-8")
        (dest / "user.txt").write_text(user_prompt, encoding="utf-8")
        prompt = ("Perform only the inference requested below. Use only supplied context. "
                  "Do not call tools, read files, search the web, or delegate. "
                  "Return only the requested JSON object with brief checkable explanations; "
                  "do not provide private reasoning.\n\nSYSTEM TASK:\n" + system_prompt
                  + "\n\nINPUT:\n" + user_prompt)
        executable = shutil.which("codex")
        if not executable:
            raise RuntimeError("codex executable unavailable")
        with tempfile.TemporaryDirectory(prefix="sciaudit-inference-") as cwd:
            command = [executable, "exec", "--ignore-user-config", "--ephemeral",
                       "--skip-git-repo-check", "--sandbox", "read-only", "--json",
                       "--color", "never", "--model", self.model, "-C", cwd,
                       "--disable", "shell_tool", "--disable", "apps", "-"]
            start = time.monotonic()
            env = dict(os.environ, PYTHONIOENCODING="utf-8")
            result = subprocess.run(command, input=prompt, text=True, encoding="utf-8",
                                    capture_output=True, timeout=self.timeout, env=env, cwd=cwd)
        elapsed = time.monotonic() - start
        # CLI stream is retained before JSON extraction; no credentials are requested.
        (dest / "stdout.jsonl").write_text(result.stdout, encoding="utf-8")
        (dest / "stderr.txt").write_text(result.stderr, encoding="utf-8")
        events = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
        items = [e.get("item", {}) for e in events if e.get("type") == "item.completed"]
        forbidden = [i.get("type") for i in items if i.get("type") not in ("agent_message", "reasoning", "error")]
        usage = next((e.get("usage") for e in events if e.get("type") == "turn.completed"), None)
        meta = {"command": ["<codex>" if x == executable else "<isolated-temp>" if x == cwd else x for x in command],
                "model_requested": self.model, "provider": self.provider, "elapsed_sec": elapsed,
                "returncode": result.returncode, "usage": usage, "cost": None,
                "tool_items": forbidden, "fresh_context": True, "context_budget": None}
        (dest / "metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        if result.returncode or forbidden:
            raise RuntimeError(f"CLI inference failed or used tools; inspect {dest}")
        messages = [i["text"] for i in items if i.get("type") == "agent_message"]
        if not messages:
            raise RuntimeError(f"No final CLI answer; inspect {dest}")
        (dest / "response.txt").write_text(messages[-1], encoding="utf-8")
        parsed = _extract_json(messages[-1])
        (dest / "parsed.json").write_text(json.dumps(parsed, ensure_ascii=False, indent=2), encoding="utf-8")
        self.stats.total_calls += 1
        self.stats.latencies_sec.append(elapsed)
        if usage:
            self.stats.prompt_tokens += usage.get("input_tokens", 0)
            self.stats.candidate_tokens += usage.get("output_tokens", 0)
            self.stats.total_tokens += usage.get("input_tokens", 0) + usage.get("output_tokens", 0)
        return parsed
