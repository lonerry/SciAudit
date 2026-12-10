# Вклад участников команды (Contributions)

## Состав команды (3 участника)

### `student_01` — Валлисту Ева
- **Статья и подготовка полного текста:**
  - `P17` (*MCPTox: A Benchmark for Tool Poisoning Attack on Real-World MCP Servers*, AAAI 2026) → `data/papers/P17.json` (74 блока).
  - Скрипт извлечения и структурирования PDF → JSON: `scripts/build_papers.py`.
- **Формулировка claims и разметка:**
  - 6 содержательных утверждений `p17_01`–`p17_06` в `data/submission/inputs.jsonl`.
  - Ручная разметка (`data/submission/manual.jsonl`), проверка ответов baseline (`llm_corrected.jsonl`) и агента (`agent_corrected.jsonl`) для `P17`.
- **Независимая проверка:**
  - Полная проверка 6 утверждений `P50` (`p50_01`–`p50_06`) в `data/submission/reviews.jsonl`, разрешение расхождения на `p50_02`.
  - Проверка смысловой эквивалентности вариантов устойчивости для `P50` (`data/robustness/manifest.jsonl`).
- **Python-модули:** `src/paper_loader.py`, `src/retrieval.py`, `src/baseline.py`.

---

### `student_02` — Зарина Сибгатуллина
- **Статья и подготовка полного текста:**
  - `P50` (*Flaw or Artifact? Rethinking Prompt Sensitivity in Evaluating LLMs*, EMNLP 2025 — контрольная held-out статья) → `data/papers/P50.json` (75 блоков).
  - Метаданные источников: `data/submission/paper_sources.jsonl`.
- **Формулировка claims и разметка:**
  - 6 содержательных утверждений `p50_01`–`p50_06` в `data/submission/inputs.jsonl`.
  - Ручная разметка (`manual.jsonl`), проверка ответов baseline (`llm_corrected.jsonl`) и агента (`agent_corrected.jsonl`) для `P50`.
- **Независимая проверка:**
  - Полная проверка 6 утверждений `P17` (`p17_01`–`p17_06`) в `data/submission/reviews.jsonl`, разрешение расхождения на `p17_03`.
  - Проверка смысловой эквивалентности вариантов устойчивости для `P17` (`data/robustness/manifest.jsonl`).
- **Python-модули, эксперименты и отчёт:**
  - `src/llm_client.py`, `src/agent.py` (3 этапа + `--no-self-check`), `run.py`, `scripts/build_robustness.py`.
  - Эксперимент на устойчивость (8 утверждений × 2 преобразования = 16 вариантов), аналитический отчёт (`reports/report.md`) и презентация (`reports/SciAudit_Presentation.pptx`) совместно с Валлисту Евой.

---

### `student_03` — Кистанов Денис
- **Статья (в доработке, будет добавлена позже):**
  - Подготовка полного текста и разметки статьи **№28** (*Understanding Why Large Language Models Can Be Ineffective in Time Series Analysis: The Impact of Modality Alignment*, KDD 2025) для последующего объединения с общим набором.
- **Python-модули и валидация:**
  - `src/validation.py`, `scripts/validate.py`, `scripts/check_submission.py`, `scripts/score.py`, `tests/test_sciaudit.py`.
