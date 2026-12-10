# Черновик: способ 2 для TS_ALIGNMENT_2025

Статус: **pending_human_review**. Подготовлены 6 фиксированных claims и 6 исходных ответов LLM по статье Zheng et al., KDD 2025, DOI 10.1145/3711896.3737169. Человеческой проверки ещё не было. Это дополнение по одной статье, а не выполнение всех способов командного проекта.

## Файлы

| Путь от корня репозитория | Содержание |
| --- | --- |
| `data/papers/TS_ALIGNMENT_2025.json` | Полный доступный корпус, 186 прежних bid |
| `data/drafts/TS_ALIGNMENT_2025/inputs.jsonl` | 6 неизменных входов, article_path относительно корня репозитория |
| `data/drafts/TS_ALIGNMENT_2025/paper_sources.jsonl` | Название, все авторы, DOI/URL, версия |
| `data/drafts/TS_ALIGNMENT_2025/llm_raw.jsonl` | 6 неизменённых ответов модели |
| `data/drafts/TS_ALIGNMENT_2025/llm_corrected.jsonl` | Пуст: реальная проверка не выполнена |
| `outputs/llm2/TS_ALIGNMENT_2025/llm_review_draft.jsonl` | Только черновики модели, LLM_DRAFT_NOT_HUMAN, human_minutes=0 |
| `reports/llm2/TS_ALIGNMENT_2025/` | Форма, очередь, review packet, ограничения извлечения, ошибки и отчёт проверки |
| `logs/llm2/TS_ALIGNMENT_2025/` | Исторические логи, контексты, первоначальный ответ и хеши |
| `prompts/llm2/TS_ALIGNMENT_2025/baseline.txt` | Общий промпт baseline |
| `sources/TS_ALIGNMENT_2025/` | Оригинальный PDF и задание запуска |

Общие `data/submission/*.jsonl` и ранее опубликованные метрики оставлены как были. Если просто дописать туда эти входы, scripts/check_submission.py потребует для них также manual, agent, reviews и final, которых в способе 2 ещё нет. Черновики нельзя автоматически выдавать за человеческие решения. Новые записи не участвуют в существующих score-файлах.

## Проверки из корня репозитория

```bash
python -m pip install -r requirements.txt
python scripts/validate.py --kind paper --path data/papers/TS_ALIGNMENT_2025.json
python scripts/validate.py --kind input --path data/drafts/TS_ALIGNMENT_2025/inputs.jsonl
python scripts/validate.py --kind prediction --path data/drafts/TS_ALIGNMENT_2025/llm_raw.jsonl --inputs data/drafts/TS_ALIGNMENT_2025/inputs.jsonl
python scripts/check_submission.py --data-dir data/submission
```

Проверка prediction **ожидаемо завершается с одной ошибкой**: ts_alignment_03 содержит несуществующий p02-right-009. Это исходная ошибка модели, сохранённая без изменения. Её отмечают baseline_format_errors.json и review_packet.md. Встроенный sanitize_prediction удаляет несуществующие bid: применять его к этим историческим raw запрещено, иначе исходный ответ будет потерян. Остальные результаты проверки и хеши приведены в validation_report.json и import_manifest.json.

## Что осталось человеку

Откройте review_packet.md и PDF; используйте любые bid полного корпуса. В human_review_form.jsonl внесите решение, evidence, обоснование, реальные annotator_id/reviewer_id и фактические минуты; только после проверки установите human_confirmed=true. Ноль в модельных черновиках означает отсутствие человеческой работы. Raw и корпус уже заморожены — меняется только человеческая разметка.

В этом черновике не добавлен новый код применения формы. Применение человеческих решений выполняется после реальной проверки с валидацией student_annotation.schema.json и вычислением changes_from_raw; прежний apply_human_review.py из исходного ZIP рассчитан на корень того пакета, его нельзя запускать здесь без адаптации путей. После завершения разметки согласуйте состав общей сдачи: данные способа 2 можно переносить в общие файлы по instance_id, сохраняя текущие записи; для полного check_submission необходимо выполнить и остальные требуемые способы. До этого сохраняйте раздельный статус черновика.

## Происхождение и ограничения

Текущая сессия, один пакетный проход: current_session_single_pass_batch; независимых вызовов выбранной модели нет. GPT-6.1 High — запрошенная, независимо не подтверждённая конфигурация. Ни новая LLM-разметка, ни повторный научный вердикт при импорте не выполнялись. Пути внутри исторических логов относятся к исходному ZIP; import_manifest.json отображает их на пути этого репозитория. Все скопированные JSON/JSONL сохранены побайтно. Исходные схемы репозитория не менялись.

PDF: Liangwei Nathan Zheng, Chang Dong, Wei Emma Zhang, Lin Yue, Miao Xu, Olaf Maennel, Weitong Chen (2025), Understanding Why Large Language Models Can Be Ineffective in Time Series Analysis: The Impact of Modality Alignment. DOI: https://doi.org/10.1145/3711896.3737169 ; https://hdl.handle.net/2440/148367 . На первой странице указана CC BY 4.0: https://creativecommons.org/licenses/by/4.0/ . PDF включён без изменений; JSON — преобразованное представление с ограничениями, описанными в extraction_quality.md. PDF 1–12 соответствует печатным 4026–4037. Не все формулы и графические элементы воспроизводятся текстом, полные результаты Appendix D отсутствуют в этой версии.


## Последовательные ID

По запросу автора рабочие записи перенумерованы как `ts_alignment_01`–`ts_alignment_06` в порядке шести утверждений. Тексты утверждений, вердикты, evidence и обоснования не изменялись. Таблица перехода — `reports/ts_alignment_2025/id_mapping.json`. Старые ID остаются только в исходных снимках и журналах происхождения; для чтения рабочего набора используйте новые ID.

В рабочем представлении импортированного raw изменён только `instance_id`. Его исходная копия до перенумерации сохранена в `logs/merge_ts_alignment_2025/before_renumber/data/drafts/TS_ALIGNMENT_2025/llm_raw.jsonl`; старый замороженный хеш относится к этой исходной копии. Формы проверки используют новые ID, но хеши raw и корпуса по-прежнему относятся к исходному историческому запуску. Перенумерация не является новым запуском или человеческим исправлением модельных выводов.
