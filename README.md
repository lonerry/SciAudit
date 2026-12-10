# SciAudit Student — От научной статьи к проверенной разметке с помощью LLM-агента

Реализация исследовательского проекта по поиску доказательств (`evidence retrieval`) и проверке научных утверждений (`scientific claim verification`) по полным текстам **3 научных статей (18 утверждений)**:
- **`P17`** (№17) — *MCPTox: A Benchmark for Tool Poisoning Attack on Real-World MCP Servers* (AAAI 2026, 74 блока)
- **`TS_ALIGNMENT_2025`** (№28) — *Understanding Why Large Language Models Can Be Ineffective in Time Series Analysis: The Impact of Modality Alignment* (KDD 2025, 186 блоков)
- **`P50`** (№50, **планируемая контрольная статья; независимость не подтверждена**) — *Flaw or Artifact? Rethinking Prompt Sensitivity in Evaluating LLMs* (EMNLP 2025, 75 блоков)

**Команда:** Валлисту Ева (`student_01`), Зарина Сибгатуллина (`student_02`), Кистанов Денис (`student_03`).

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
```

## Команды запуска и воспроизведения

```bash
# 1. Однопроходный LLM-baseline (18 утверждений)
python run.py --method baseline --input data/submission/inputs.jsonl --output outputs/llm_raw.jsonl

# 2. Многошаговый LLM-агент (Stage 1: Analysis+BM25 -> Stage 2: Verification -> Stage 3: Self-Check)
python run.py --method agent --input data/submission/inputs.jsonl --output outputs/agent_raw.jsonl

# 3. Абляция (отключение Stage 3 self-check)
python run.py --method agent --no-self-check --input data/submission/inputs.jsonl --output outputs/agent_no_selfcheck.jsonl

# 4. Проверка устойчивости (8 утверждений x 2 преобразования = 16 вариантов)
python run.py --method agent --input data/robustness/inputs.jsonl --output data/robustness/predictions.jsonl

# 5. Валидация схем и ссылок на bid
python scripts/validate.py --kind paper --path data/papers/P17.json
python scripts/validate.py --kind paper --path data/papers/TS_ALIGNMENT_2025.json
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

# 7. Модульные тесты (15/15)
pytest -v
```

## Основные материалы
- **Отчёт:** [reports/report.md](reports/report.md)
- **Вклад участников:** [reports/contributions.md](reports/contributions.md)
- **Презентация (15 слайдов):** [reports/SciAudit_Presentation.pptx](reports/SciAudit_Presentation.pptx)
- **Логи промежуточных шагов агента:** `logs/`

## Исправления и статус
Код исправлен после исходных экспериментов. Сохранённые результаты относятся к прежней версии; повторных API-вызовов не было. P50 требует новой независимой контрольной оценки. Записи human_minutes и независимых проверок сохранены без изменений; фактическое происхождение необходимо подтвердить. Денису нужно выполнить независимую проверку чужих claims.
