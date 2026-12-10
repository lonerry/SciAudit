"""Unified LLM client supporting Google Gemini API and OpenRouter Chat Completions API."""
from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

DEFAULT_PROVIDER = os.environ.get("LLM_PROVIDER", "gemini").strip().lower()
DEFAULT_MODEL = (
    os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
    if DEFAULT_PROVIDER == "gemini"
    else os.environ.get("OPENROUTER_MODEL", "nvidia/nemotron-3.5-super-vl:free")
)
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


@dataclass
class LLMCallStats:
    total_calls: int = 0
    prompt_tokens: int = 0
    candidate_tokens: int = 0
    total_tokens: int = 0
    latencies_sec: list = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_calls": self.total_calls,
            "prompt_tokens": self.prompt_tokens,
            "candidate_tokens": self.candidate_tokens,
            "total_tokens": self.total_tokens,
            "avg_latency_sec": round(sum(self.latencies_sec) / max(1, len(self.latencies_sec)), 3),
        }


def _extract_json(text: str) -> Dict[str, Any]:
    text = text.strip()
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        obj = json.loads(text)
        if isinstance(obj, dict):
            return obj
    except json.JSONDecodeError:
        pass
    m = re.search(r"\{.*\}", text, re.S)
    if m:
        obj = json.loads(m.group(0))
        if isinstance(obj, dict):
            return obj
    raise ValueError(f"Could not parse JSON object from LLM response: {text[:300]}")


class LLMClient:
    """Thin REST client supporting Gemini (default) and OpenRouter."""

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        provider: Optional[str] = None,
        api_key: Optional[str] = None,
        temperature: float = 0.0,
        max_output_tokens: int = 2048,
        timeout: int = 60,
        max_retries: int = 8,
        request_delay_sec: float = 0.25,
    ) -> None:
        self.model = model
        self.provider = (provider or DEFAULT_PROVIDER).strip().lower()
        if self.provider == "gemini":
            self.api_key = api_key or os.environ.get("GEMINI_API_KEY", "")
            if not self.api_key:
                raise RuntimeError("GEMINI_API_KEY is not set in .env or environment.")
        elif self.provider == "openrouter":
            self.api_key = api_key or os.environ.get("OPENROUTER_API_KEY", "")
            if not self.api_key:
                raise RuntimeError("OPENROUTER_API_KEY is not set in .env or environment.")
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")

        self.temperature = temperature
        self.max_output_tokens = max_output_tokens
        self.timeout = timeout
        self.max_retries = max_retries
        self.request_delay_sec = request_delay_sec
        self.stats = LLMCallStats()

    def _call_gemini(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent?key={self.api_key}"
        )
        payload = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {
                "temperature": self.temperature,
                "maxOutputTokens": self.max_output_tokens,
                "responseMimeType": "application/json",
            },
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        usage = body.get("usageMetadata", {})
        self.stats.prompt_tokens += int(usage.get("promptTokenCount", 0))
        self.stats.candidate_tokens += int(usage.get("candidatesTokenCount", 0))
        self.stats.total_tokens += int(usage.get("totalTokenCount", 0))
        candidates = body.get("candidates", [])
        if not candidates:
            raise RuntimeError(f"Empty candidates from Gemini: {body}")
        parts = candidates[0].get("content", {}).get("parts", [])
        raw_text = "".join(p.get("text", "") for p in parts)
        return _extract_json(raw_text)

    def _call_openrouter(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": self.temperature,
            "max_tokens": self.max_output_tokens,
            "reasoning": {"enabled": False},
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/sciaudit-student",
            "X-Title": "SciAudit-Student",
        }
        req = urllib.request.Request(
            OPENROUTER_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        if "error" in body:
            raise RuntimeError(f"OpenRouter error: {body['error']}")
        usage = body.get("usage", {})
        self.stats.prompt_tokens += int(usage.get("prompt_tokens", 0))
        self.stats.candidate_tokens += int(usage.get("completion_tokens", 0))
        self.stats.total_tokens += int(usage.get("total_tokens", 0))
        choices = body.get("choices", [])
        if not choices:
            raise RuntimeError(f"Empty choices from OpenRouter: {body}")
        raw_text = choices[0].get("message", {}).get("content", "") or ""
        return _extract_json(raw_text)

    def generate_json(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        last_err: Optional[Exception] = None
        for attempt in range(1, self.max_retries + 1):
            t0 = time.time()
            try:
                if self.provider == "gemini":
                    parsed = self._call_gemini(system_prompt, user_prompt)
                else:
                    parsed = self._call_openrouter(system_prompt, user_prompt)
                self.stats.total_calls += 1
                self.stats.latencies_sec.append(time.time() - t0)
                if self.request_delay_sec > 0:
                    time.sleep(self.request_delay_sec)
                return parsed
            except urllib.error.HTTPError as e:
                err_body = e.read().decode("utf-8", errors="ignore")[:300]
                last_err = RuntimeError(f"HTTP {e.code}: {err_body}")
                if e.code in (429, 500, 502, 503, 504) and attempt < self.max_retries:
                    time.sleep(min(25.0, 2.5 * attempt))
                    continue
                raise last_err
            except Exception as e:
                last_err = e
                if attempt < self.max_retries:
                    time.sleep(min(20.0, 2.0 * attempt))
                    continue
                raise RuntimeError(
                    f"{self.provider} API call failed after {self.max_retries} attempts: {e}"
                ) from e
        raise RuntimeError(f"{self.provider} API call failed: {last_err}")


# Backwards-compatible aliases
GeminiClient = LLMClient
OpenRouterClient = LLMClient
