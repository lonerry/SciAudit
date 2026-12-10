# SciAudit Student — От научной статьи к проверенной разметке с помощью LLM-агента

Реализация исследовательского проекта по поиску доказательств (`evidence retrieval`) и проверке научных утверждений (`scientific claim verification`) по полным текстам научных статей **№17 (MCPTox, AAAI 2026)** и **№50 (Prompt Sensitivity, EMNLP 2025 — контрольная held-out статья)**.

## Установка и настройка

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Создайте файл `.env` в корне репозитория (исключён в `.gitignore`, ключи не коммитятся):

```bash
LLM_PROVIDER=gemini
GEMINI_API_KEY=<ваш_ключ>
GEMINI_MODEL=gemini-3.5-flash-lite
# Опционально поддерживается OpenRouter:
# LLM_PROVIDER=openrouter
# OPENROUTER_API_KEY=<ваш_ключ>
# OPENROUTER_MODEL=nvidia/nemotron-3.5-super-vl:free
```

## Команды запуска и воспроизведения

```bash
# 1. Однопроходный LLM-baseline
python run.py --method baseline --input data/submission/inputs.jsonl --output outputs/llm_raw.jsonl

# 2. Многошаговый LLM-агент (Stage 1: Analysis+BM25 -> Stage 2: Verification -> Stage 3: Self-Check)
python run.py --method agent --input data/submission/inputs.jsonl --output outputs/agent_raw.jsonl

# 3. Абляция (отключение Stage 3 self-check)
python run.py --method agent --no-self-check --input data/submission/inputs.jsonl --output outputs/agent_no_selfcheck.jsonl

# 4. Проверка устойчивости (8 утверждений x 2 преобразования = 16 вариантов)
python run.py --method agent --input data/robustness/inputs.jsonl --output data/robustness/predictions.jsonl

# 5. Валидация схем и ссылок на bid
python scripts/validate.py --kind paper --path data/papers/P17.json
python scripts/validate.py --kind paper --path data/papers/P50.json
python scripts/validate.py --kind input --path data/submission/inputs.jsonl
python scripts/validate.py --kind prediction --path data/submission/agent_raw.jsonl --inputs data/submission/inputs.jsonl
python scripts/check_submission.py --data-dir data/submission

# 6. Расчёт метрик (с разбивкой на контрольную статью P50 и устойчивость)
python scripts/score.py \
  --gold data/submission/final_annotations.jsonl \
  --pred data/submission/agent_raw.jsonl \
  --inputs data/submission/inputs.jsonl \
  --held-out-paper P50 \
  --robustness-manifest data/robustness/manifest.jsonl \
  --robustness-pred data/robustness/predictions.jsonl

# 7. Модульные тесты
pytest -v
```

## Основные материалы
- **Отчёт:** [reports/report.md](reports/report.md)
- **Вклад участников:** [reports/contributions.md](reports/contributions.md)
- **Презентация (15 слайдов):** [reports/SciAudit_Presentation.pptx](reports/SciAudit_Presentation.pptx)
- **Логи промежуточных шагов агента:** `logs/`

## Черновик статьи №28 (TS_ALIGNMENT_2025)

Добавлены [структурированная статья](data/papers/TS_ALIGNMENT_2025.json) и [отдельный пакет из шести утверждений](data/drafts/TS_ALIGNMENT_2025/README.md). Пакет сохраняет ID `TS_ALIGNMENT_2025` и пока не включён в общий набор P17/P50: ручная разметка ожидает подтверждённого `annotator_id` и фактического времени, запуски моделей и независимое ревью ещё не выполнены. Подробности перепроверки — в [дополнении к отчёту](reports/ts_alignment_2025/audit.md).

```bash
python scripts/check_ts_alignment_draft.py
```

Команды следующих реальных запусков и порядок объединения без перезаписи чужих записей приведены в README пакета. Существующие метрики, логи и файлы сдачи этим дополнением не меняются.

Пакет объединён с историческими материалами способа 2 другого агента. Общая статья, inputs и библиография сохранены из manual-части; исходные ответы baseline и снимки его другого корпуса сохранены без исправлений. Эти ответы не считаются результатом на текущем общем входе. См. [решения слияния и проверку по PDF](reports/ts_alignment_2025/MERGE.md), [поля для ручного заполнения](reports/ts_alignment_2025/MANUAL_FIELDS.md) и [проверку объединённого пакета](scripts/check_ts_alignment_merge.py).
