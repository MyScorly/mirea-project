# Справочник по ИИ-провайдерам Scorly

Документ составлен по коду версии 154 (рабочая копия `tutor-app`). Каждое число взято из указанного файла. Если значения в коде нет, написано «не найдено». Секреты и значения переменных окружения в документ не входят, только их имена.

Сокращения: `ai.js` = `server/src/ai.js`, `config.js` = `server/src/config.js`, `solve.js` = `server/src/solve.js`, `essay.js` = `server/src/essay.js`, `help.js` = `server/src/help.js`, `plans.js` = `server/src/plans.js`, `server.js` = `server/src/server.js`.

## 1. Провайдеры и как выбирается один из них

Провайдер задаётся переменной `AI_PROVIDER` (`config.aiProvider`, по умолчанию `mock`; `config.js`). Реализации лежат в объекте `providers` (`ai.js`).

| Провайдер | Функция в `providers` | Модели по умолчанию (`config.js`) | Запасные модели |
|---|---|---|---|
| `mock` | `providers.mock` → `mockAnswer` (`mock-ai.js`) | нет (тестовые ответы) | нет |
| `yandexgpt` (основной в бою; пример в `server/.env.example`: `AI_PROVIDER=yandexgpt`) | `providers.yandexgpt` | `modelComplex` и `modelDefault` = `deepseek-v4.1-flash`; `modelLight` = `qwen3.6-35b-a3b` | цепочки `YA_MAIN` и `YA_LIGHT` (раздел 3) |
| `anthropic` | `providers.anthropic` | `modelComplex` = `claude-opus-5-5`; `modelDefault` = `claude-sonnet-5-5` | нет |
| `gigachat` | `providers.gigachat` | `modelComplex` = `GigaChat-Max`; `modelDefault` = `GigaChat-Pro` | нет |
| `openai` (любой OpenAI-совместимый API) | `providers.openai` | `modelComplex`, `modelDefault` по умолчанию пустые, задаются через env | нет |

Дополнительно:

- Если `AI_PROVIDER` не совпадает ни с одним ключом `providers`, запросы падают с `AIError("not_configured", "Неизвестный AI_PROVIDER …")` (`askJSON`, `askModelJSON`, `askModelText`, `askRaw` в `ai.js`).
- `assertProductionSafe()` (`config.js`) предупреждает, если `AI_PROVIDER=mock` стоит на адресе с `https://`.
- Для провайдера `yandexgpt` запрос идёт в Yandex AI Studio. Один ключ и один каталог обслуживают все модели: DeepSeek, Qwen, Alice AI, YandexGPT.
- Уровень запроса `tier` (`complex`, `default`, `light`) выбирает модель. В `anthropic`, `gigachat`, `openai` уровень `light` не различается: используется `modelDefault`. Отдельный `modelLight` есть только у Яндекса.

## 2. Какая функция какой моделью обслуживается

Для провайдера `yandexgpt` с настройками по умолчанию. Уровень `tier` и вызывающий код указаны по исходникам.

| Функция | Где вызывается | `tier` | Модель по умолчанию | Откат |
|---|---|---|---|---|
| Решение своей задачи, аналоги | `solve.js`, `askModelJSON(... tier: "complex", reasoning: hard ? "high" : "medium")` (строки ~251–259) | `complex` | `deepseek-v4.1-flash` | цепочка `YA_MAIN` |
| Определение номера задания по фото или тексту | `solve.js`, `askModelJSON(detectPrompt ...)` (`tier: "default"`, `reasoning: "low"`); выбор типа второй части: `tier: "complex"` или `"default"` | `default` / `complex` | `deepseek-v4.1-flash` | `YA_MAIN` |
| Решение по информатике | `solve.js`, `askModelText(infSolvePrompt ... tier: "complex")` | `complex` | `deepseek-v4.1-flash` | `YA_MAIN` |
| Вопрос к готовому решению (математика, русский) | `solve.js`, строка ~264 | `light` (`solve.js:264`, `reasoning: "low"`); списывается из лимита помощника, не из генераций | `qwen3.6-35b-a3b` | `YA_LIGHT` |
| Вопрос к решению по информатике | `solve.js`, `askModelText(infAskPrompt ... tier: "light")` | `light` | `qwen3.6-35b-a3b` | `YA_LIGHT` |
| Сочинение: предварительная проверка ИИ | `essay.js`, `aiCheck()`: `askModelJSON(prompt, { tier: "default" (в mock — "light"), reasoning: "low" })` | `default` | `deepseek-v4.1-flash` (`config.yandex.modelDefault`) | `YA_MAIN`: Alice AI LLM, затем YandexGPT Pro 5.1, затем Qwen |
| Помощник (подсказки, разбор задач банка и ДЗ) | `help.js`, `askModelJSON(... { tier: "light", reasoning: "low" })` | `light` | `qwen3.6-35b-a3b` (`modelLight`) | `YA_LIGHT` |
| Урок с ИИ | `ai.js`, `askJSON()`: делится на 2 части, каждая с `reasoning: "low"` | по запросу (`complex` или `default`) | `deepseek-v4.1-flash` | `YA_MAIN` |
| Задания генератора («похожие», вторая часть) | `ai.js`, `pickType()` (`tier: "complex"`) и `askJSON()`; при `TASKS_SOURCE=bank` (по умолчанию) задания берутся из банка без ИИ | `complex` / `default` | `deepseek-v4.1-flash` | `YA_MAIN` |
| Распознавание фото (OCR задачи) | `ai.js`, `recognizeImage()` → `vision.yandexgpt` | своя цепочка (раздел 4) | `qwen3.6-35b-a3b`; запасной Yandex Vision OCR | раздел 4 |
| Проверка ИИ на сервере (`ai-check`) | `aicheck/run.js`, использует `askRaw`, `askJSON`, `recognizeImage` | `complex` | настроенная `modelComplex` через `yaModel()` | как у функций выше |

Роли четырёх моделей цепочки `YA_MAIN` (`ai.js`): `deepseek-v4.1-flash`, `aliceai-llm`, `yandexgpt-5.1`, `qwen3.6-35b-a3b`. Четвёртая модель в `YA_MAIN` — `qwen3.6-35b-a3b`. Она же основная лёгкая и модель для фото.

## 3. Цепочки отката текстовых моделей Яндекса

Код: `providers.yandexgpt` и `yaCall` (`ai.js`).

1. Выбранная модель: `yaModel(opt.model || modelComplex | modelLight | modelDefault)`.
2. Цепочка: `[YA_OK.get(want) || want, ...(tier === "light" ? YA_LIGHT : YA_MAIN)]` без повторов.
3. Каждая модель вызывается по очереди. Переход к следующей происходит только при ошибке `yaGone(e)`: код ответа 400 или 404 и в тексте ошибки есть слова про модель («model», «модел», «not found», «decommission», «deprecat», «unknown», «не найден», «uri»).
4. Модель, которая ответила вместо запрошенной, запоминается в `YA_OK` (на время работы процесса) и пишется в лог: «модель X недоступна — работаем на Y».

| Цепочка | Порядок моделей (`ai.js`) |
|---|---|
| `YA_MAIN` (уровни `complex` и `default`) | `deepseek-v4.1-flash` → `aliceai-llm` → `yandexgpt-5.1` → `qwen3.6-35b-a3b` |
| `YA_LIGHT` (уровень `light`) | `qwen3.6-35b-a3b` → `aliceai-llm-flash` → `deepseek-v4.1-flash` → `yandexgpt-5.1` |

Названия для пользователя: `aliceai-llm` — Alice AI LLM; `yandexgpt-5.1` — YandexGPT Pro 5.1 (как названо в постановке; точное фирменное имя в коде не приводится).

Что запускает запасную модель, а что нет:

| Ситуация | Запасная модель | Источник |
|---|---|---|
| 400/404 с упоминанием модели («снята», «не найдена») | да, следующая в цепочке | `yaGone` |
| 401, 402, 403 (ключ, оплата) | нет, ошибка «Нейросеть сейчас недоступна…» (`unavailable`) | `post()` |
| 429 | нет, `rate_limited`, пауза | `post()` |
| другие 4xx/5xx | нет, `upstream_error` | `post()` |
| сеть недоступна | нет, `upstream_error` | `post()` |
| таймаут `aiTimeoutMs` | нет, «ИИ не ответил вовремя» | `askJSON`, `askModelJSON` |

Вывод: запасная модель срабатывает при снятой или переименованной модели, но не при общем сбое сервиса, исчерпанной оплате или таймауте. Полного отката на другого провайдера (например, Anthropic) в коде нет: не найдено.

Отдельная ветка вызова: если имя модели начинается с `yandexgpt/` или равно `yandexgpt`, используется старый API `foundationModels/v1/completion` (`maxTokens: "8000"`). Модель `yandexgpt-5.1` под это правило не подпадает и идёт через OpenAI-совместимый `/v1/chat/completions`.

## 4. Цепочка распознавания фото (модель → Vision OCR → восстановление формул)

Код: `recognizeImage()`, `vision.yandexgpt`, `timed()`, `visionYandexModel()` (`ai.js`). Включается через `visionProvider` (по умолчанию как `AI_PROVIDER`; env `VISION_PROVIDER`).

Шаги для `yandexgpt`:

1. Модель, которая сама видит фото: `config.yandex.visionModel` (env `YANDEX_VISION_MODEL`); если пусто — `qwen3.6-35b-a3b`; значение `ocr` пропускает этот шаг. Срок: `visionModelMs`.
2. Если модель не ответила в срок, вернула ошибку или пустой текст: Yandex Vision OCR (`https://ocr.api.cloud.yandex.net/ocr/v1/recognizeText`, `model: "page"`, языки `ru`, `en`). Срок: `visionOcrMs`.
3. Если OCR вернул текст: модель восстанавливает формулы (`restorePrompt`, `providers.yandexgpt(..., "complex", ..., { reasoning: "medium" })`). Срок: `visionRestoreMs`. К ответу добавляется пометка `via: "ocr"` (рисунка в таком ответе нет).
4. Если OCR текста не нашёл: возвращается `{ text: "" }` и пользователь видит «Не удалось найти задачу на фото…» (`no_text`).

Что не запускает OCR: отмена клиентом, 429 (`rate_limited`) и срабатывание общего потолка, пробрасываются наружу.

Повтор в `recognizeImage`: если ответ не JSON или в условии говорится о рисунке, а `fig`/`data` пусты (`visionRetryWhy`), модель переспрашивается один раз с уточнением; лучший из двух ответов остаётся. Для ответа через OCR повтора нет.

Проверка рисунка: `figConsistency()` сравнивает точки условия и данных с рисунка; при расхождении или поле `unsure` в текст добавляется «[Проверьте рисунок: …]» (до 300 знаков).

Остальные провайдеры фото (одна попытка, без запасного пути):

| Провайдер | Модель для фото | Источник |
|---|---|---|
| `anthropic` | `config.anthropic.modelDefault` | `vision.anthropic` |
| `openai` | `OPENAI_VISION_MODEL`, иначе `modelDefault` | `vision.openai` |
| `gigachat` | `config.gigachat.modelComplex` | `vision.gigachat` |
| `mock` | фиксированный текст | `vision.mock` |

Готовность (`visionReady()`): для `yandexgpt` нужны `YANDEX_API_KEY` и `YANDEX_FOLDER_ID`; для `openai` — `OPENAI_BASE_URL` и `OPENAI_API_KEY`; для `anthropic` — `ANTHROPIC_API_KEY`; для `gigachat` — `GIGACHAT_AUTH_KEY`; `mock` — только если адрес не `https://`.

Размер фото: `server.js` отклоняет изображение, если строка base64 длиннее 8·10^6 знаков («Фото слишком большое», строка ~616). Клиентское сжатие в этом срезе кода не проверялось; не найдено.

## 5. Таймауты и ретраи (значения из `config.js`)

| Параметр | Env | Значение по умолчанию | Где применяется |
|---|---|---|---|
| `aiTimeoutMs` | `AI_TIMEOUT_MS` | 180000 мс | общий срок текстового запроса (`askJSON`, `askModelJSON`, `askModelText`, `askRaw`) |
| `visionModelMs` | `VISION_MODEL_MS` | 50000 мс | модель, видящая фото |
| `visionOcrMs` | `VISION_OCR_MS` | 30000 мс | Yandex Vision OCR |
| `visionRestoreMs` | `VISION_RESTORE_MS` | 60000 мс | восстановление формул по тексту OCR |
| `visionTotalMs` | `VISION_TOTAL_MS` | 150000 мс | потолок на всё распознавание (сумма попыток 50+30+60 = 140 с, потолок больше) |
| `lessonSplit` | `LESSON_SPLIT` (значение `0` выключает) | включено | урок делится на 2 части и запрашивается параллельно |
| `lessonPartMaxTokens` | `LESSON_PART_MAX_TOKENS` | 10000 | лимит ответа одной части урока |

Токены ответа (`yaCall`, `ai.js`): для моделей с рассуждением (имя содержит `gpt-oss`, `deepseek` или `qwen`) `max_tokens` по умолчанию 16000, иначе 8000; `opt.maxTokens` (части урока) перекрывает. Температура 0,4 (текст) и 0 (фото). Для фото `max_tokens` = 8000.

Ретраи в коде:

| Где | Что повторяется | Сколько | Источник |
|---|---|---|---|
| `askJSON` | ответ не разобран как JSON: тот же запрос с напоминанием «верни только JSON» | 1 повтор | `ai.js` |
| `askJSON`, урок в 2 частях | каждая часть отдельно: до 1 повтора | 1 повтор на часть | `ai.js` (`one()`) |
| `askModelJSON` | то же | 1 повтор | `ai.js` |
| `askModelText` | повторов нет | 0 | `ai.js` |
| `recognizeImage` | при `visionRetryWhy` | 1 повтор | `ai.js` |
| сетевые ошибки и 5xx | автоматических повторов нет, ошибка показывается пользователю | 0 | `post()` |
| 429 | повторов нет | 0 | `post()` |

Рассуждение: параметр `reasoning_effort` отправляется только моделям `gpt-oss` (снята с поддержки, на практике не используется) и DeepSeek, если задан `YANDEX_DEEPSEEK_EFFORT` (`low`, `medium`, `high`; по умолчанию пусто, поддержка в документации Яндекса помечена в `config.js` как не подтверждённая). Значения `reasoning: "low"` и т. п. из `solve.js`, `essay.js`, `help.js` для текущего DeepSeek и Qwen фактически не отправляются.

## 6. Лимиты

### 6.1. Частота запросов (на пользователя, в память процесса)

| Лимит | Значение | Env | Источник |
|---|---|---|---|
| запросов к ИИ в минуту | 20 | `AI_PER_MINUTE` | `config.aiPerMinute`, `aiAdmit()` в `server.js` |
| одновременных запросов | 2 | `AI_CONCURRENT` | `config.aiConcurrent`, `aiAdmit()` |

Ответ, пришедший из банка без ИИ, возвращает запрос в окне «в минуту» (`release.refund`, `server.js`).

### 6.2. Генерации сильной нейросети (решение, аналоги, уроки)

Решение или аналоги = 1 генерация; урок = 3 (`server.js`: `genCheck(u, 3)` для `lessons`). День считается по московскому времени (`mskDay`, `plans.js`).

| Тариф | В день (`config.genPerDay`) | В месяц (`config.genPerMonth`) | Env |
|---|---|---|---|
| free | 0 | 0 | нет |
| pro | 0 | 0 | нет |
| max (Максимум) | 5 | 100 | `GEN_MAX_DAY`, `GEN_MAX_MONTH` |
| ultima | 10 | 150 | `GEN_ULTIMA_DAY`, `GEN_ULTIMA_MONTH` |

### 6.3. Месячные потолки по видам (`config.limits`, `config.js`)

| Тариф | lessons | photos | search | solve | aux |
|---|---|---|---|---|---|
| free | 0 | 0 | 0 | 0 | 60 |
| pro | 0 | 0 | 0 | 0 | 1500 |
| max | 50 | 150 | 300 | 100 | 8000 |
| ultima | 75 | 250 | 450 | 150 | 8000 |

Нейросеть для фото, поиска, решения и уроков доступна только на «Максимум» и «Ультима» (`aiAllowed`, `server.js`).

### 6.4. Помощник (лёгкая модель)

| Тариф | В день (`config.helpPerDay`) | В месяц (`config.helpPerMonth`) | Env |
|---|---|---|---|
| free | 3 | 30 | `HELP_FREE`, `HELP_FREE_MONTH` |
| pro | 20 | 300 | `HELP_PRO`, `HELP_PRO_MONTH` |
| max | 30 | 450 | `HELP_MAX`, `HELP_MAX_MONTH` |
| ultima | 40 | 500 | `HELP_ULTIMA`, `HELP_ULTIMA_MONTH` |

Расхождение: в `server/.env.example` строка-пример `# HELP_MAX=40` не совпадает с умолчанием в `config.js` (30).

### 6.5. Сочинение (`essay.js`, `essay-criteria.js`)

| Лимит | Значение | Источник |
|---|---|---|
| отправок сочинений в сутки у одного ученика | 10 (`PER_DAY`) | `essay.js` |
| предварительных проверок ИИ на одно сочинение | 3 (`AI_PER_ESSAY`) | `essay.js` |
| длина текста сочинения | до 12000 знаков (`ESSAY_MAX_BODY`) | `essay-criteria.js` |
| длина исходного текста | до 15000 знаков (`ESSAY_MAX_SOURCE`) | `essay-criteria.js` |
| тарифный лимит | как у помощника: `helpCharge(u, true)` проверяет дневной и месячный лимит (раздел 6.4), списание `helpCharge(u)` после успешного ответа | `essay.js`, `help.js` |

Проверка сочинения: `askModelJSON` с `tier: "default"` (в mock — `light`); время, токены и модель каждого вызова пишутся в таблицу `essay_ai_log` без текста работы (`meter()` в `ai.js`, `essay.js`, блок `essay_ai_check` в `cli.js metrics`). Раздел «Метрики» отчёта `A3-A4-V3-V4.md` (В3).

## 7. Как задаются ключи (только имена переменных)

Все переменные читаются в `config.js` из окружения; на сервере их кладёт файл `server/.env` (образец — `server/.env.example`). Значения в репозиторий не входят.

| Назначение | Переменные |
|---|---|
| выбор провайдера | `AI_PROVIDER`, `VISION_PROVIDER` |
| Yandex AI Studio | `YANDEX_API_KEY`, `YANDEX_FOLDER_ID` |
| модели Яндекса | `YANDEX_MODEL_COMPLEX`, `YANDEX_MODEL_DEFAULT`, `YANDEX_MODEL_LIGHT`, `YANDEX_VISION_MODEL` |
| рассуждение | `YANDEX_REASONING_EFFORT`, `YANDEX_DEEPSEEK_EFFORT` |
| Anthropic | `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL_COMPLEX`, `ANTHROPIC_MODEL_DEFAULT`, `ANTHROPIC_BASE_URL` |
| GigaChat | `GIGACHAT_AUTH_KEY`, `GIGACHAT_SCOPE`, `GIGACHAT_MODEL_COMPLEX`, `GIGACHAT_MODEL_DEFAULT` |
| OpenAI-совместимый | `OPENAI_BASE_URL`, `OPENAI_API_KEY`, `OPENAI_PROJECT`, `OPENAI_MODEL_COMPLEX`, `OPENAI_MODEL_DEFAULT`, `OPENAI_VISION_MODEL` |
| тайм-ауты | `AI_TIMEOUT_MS`, `VISION_MODEL_MS`, `VISION_OCR_MS`, `VISION_RESTORE_MS`, `VISION_TOTAL_MS` |
| урок | `LESSON_SPLIT`, `LESSON_PART_MAX_TOKENS` |
| источник заданий | `TASKS_SOURCE` (по умолчанию `bank`) |
| лимиты | `AI_PER_MINUTE`, `AI_CONCURRENT`, `GEN_*`, `HELP_*` (раздел 6) |
| стоимость | `AI_RUB_PER_1K`, `USD_RUB` |

Запасной вариант ключа Яндекса в старом режиме `OPENAI_*` (ID каталога в `OPENAI_PROJECT`) описан в `server/.env.example`. Роли сервисного аккаунта для Vision OCR и моделей: `ai.vision.user`, `ai.languageModels.user` (комментарий в `server/.env.example`).

## 8. Как считается стоимость

Код: `estimateCost()`, `USAGE`, `modelsUsed()`, `modelLabel()`, `meter()` (`ai.js`), тарифы `config.aiPrice` (`config.js`).

1. В `post()` из ответа провайдера берутся токены: `prompt_tokens` / `inputTextTokens` / `input_tokens` и `completion_tokens` / `completionTokens` / `output_tokens`. Они копятся в `USAGE.in`, `USAGE.out`, по моделям в `USAGE.byModel[модель] = { calls, in, out, cost }`. Модель берётся уже после подмены снятых (`modelOfBody`).
2. Если API вернул фактическую стоимость (`cost`, `total_cost`, `price`), она суммируется в `USAGE.cost` и выводится в отчёте как «фактическая стоимость по данным API»; иначе «API не вернул».
3. Оценка по тарифу (`estimateCost`):
   - если для модели есть строка в `config.aiPrice.usdPer1k` и задан `USD_RUB > 0`: `((in/1000)·usd_in + (out/1000)·usd_out) · USD_RUB`, пометка «по тарифу модели»;
   - иначе общая ставка: `((in + out)/1000) · rubPer1kFlat`, пометка «общая ставка»; `rubPer1kFlat` = 0,3 ₽ за 1000 токенов по умолчанию (`AI_RUB_PER_1K`).
4. `USD_RUB` по умолчанию 0, то есть без явного задания курса всегда действует общая ставка 0,3 ₽ за 1000 токенов.

Тарифы `usdPer1k` в долларах за 1000 токенов, без НДС (`config.js`, источник по комментарию: страница цен AI Studio на 25.11.2026):

| Модель | вход (in) | выход (out) |
|---|---|---|
| `deepseek-v4.1-flash` | 0,002459016 | 0,00409836 |
| `qwen3.6-35b-a3b` | 0,001639344 | 0,002459016 |
| `aliceai-llm-flash` | 0,000819672 | 0,001639344 |
| `aliceai-llm` | 0,00409836 | 0,009836064 |
| `yandexgpt-5.1` | 0,006557376 | 0,006557376 |

Рублёвые цены Яндекса в коде отсутствуют: не найдено (в `config.js` помечено `TODO(verify-source)`). Модели Vision OCR в таблице тарифов нет: не найдено. В отчёте `ai-photos` фото считаются отдельно, «≈ 0,3–0,5 ₽ за штуку» (текст отчёта `inputs/ai-photos.txt`, не константа в коде).

Устаревший текст: в `server/src/cli.js` (команда статистики помощника, строка ~319) в сообщении всё ещё стоит «генерация ≈2,25 ₽ (gpt-oss-120b)». Это цена снятой модели. Расчёт в этой команде использует жёсткие 2,25 ₽ и 0,3 ₽.

## 9. Что снято с эксплуатации и как заменяется

Таблица `YA_DEAD` (`ai.js`), применяется в `yaModel()` даже если старое имя указано в `.env`:

| Снятое имя | Заменяется на |
|---|---|
| `gpt-oss-120b` | `deepseek-v4.1-flash` |
| `gpt-oss-20b` | `qwen3.6-35b-a3b` |
| `yandexgpt-5-lite` | `qwen3.6-35b-a3b` |
| `yandexgpt-lite` | `qwen3.6-35b-a3b` |
| `deepseek-v4-flash` | `deepseek-v4.1-flash` |
| `qwen3-235b-a22b-fp8` | `deepseek-v4.1-flash` |

Дата: `gpt-oss` снята Яндексом 30.10.2026 (комментарии в `config.js` и `ai.js`). Суффиксы `/latest` и `/rc` и префикс `gpt://<каталог>/` обрезаются перед сравнением. Модели с префиксами `deepseek`, `qwen`, `aliceai` пропускаются как есть (`yaModel`).

Проверка на «мёртвые» идентификаторы (по коду на момент составления):

- В `config.js` и `ai.js` действующие модели: `deepseek-v4.1-flash`, `aliceai-llm`, `aliceai-llm-flash`, `yandexgpt-5.1`, `qwen3.6-35b-a3b`. Снятых имён в значениях по умолчанию нет.
- Комментарий в `server/.env.example` (строки ~35–36) всё ещё перечисляет как примеры `yandexgpt-lite/latest`, `gpt-oss-120b/latest`, `deepseek-v4-flash/latest`. Это только текст-подсказка, но имена снятые; замена в `YA_DEAD` сработает, если их укажут. Рекомендуется обновить комментарий.
- `server/src/cli.js` (~319): упоминание `gpt-oss-120b` в сообщении (раздел 8).
- `YANDEX_REASONING_EFFORT` описан как параметр gpt-oss, моделью по умолчанию не используется.
- Файл `inputs/ai-check.txt` (прогон 25.11.2026 19:20 UTC) шёл ещё на `gpt-oss-120b/latest` в заголовке и ценился «по цене gpt-oss-120b». Он относится к состоянию до перехода на DeepSeek V4.1 Flash. Повторный прогон на новой модели требует сети (раздел 11).
- Тест, фиксирующий поведение подмены и цепочек: `server/test/ai-yandex-151.test.js`.

## 10. Как переключить провайдера

1. Отредактировать `server/.env` (не печатать и не коммитить значения).
2. Для Яндекса оставить `AI_PROVIDER=yandexgpt`, задать `YANDEX_API_KEY`, `YANDEX_FOLDER_ID`. Модели можно не задавать: возьмутся значения по умолчанию.
3. Для другого провайдера: `AI_PROVIDER=anthropic` (ключ `ANTHROPIC_API_KEY`), `gigachat` (`GIGACHAT_AUTH_KEY`), `openai` (`OPENAI_BASE_URL`, `OPENAI_API_KEY`, `OPENAI_MODEL_COMPLEX`, `OPENAI_MODEL_DEFAULT`).
4. Распознавание фото переключается отдельно: `VISION_PROVIDER` (по умолчанию совпадает с `AI_PROVIDER`). Пример: текст на одном провайдере, фото на другом.
5. Перезапустить сервис: конфигурация читается при старте процесса.
6. Проверить подключение: `node src/cli.js ai-test [модель]` (`cli.js`) покажет провайдера, модель после `yaModel()` и признак «фото: подключено/не подключено», затем задаст задачу `log_2(x+3)=5`; успех — ответ 29.

Оговорка: цепочки отката (`YA_MAIN`, `YA_LIGHT`) работают только для `yandexgpt`. У других провайдеров запасных моделей нет.

## 11. Повторная проверка на сервере (`aicheck/rerun.sh`)

Скрипт: `server/src/aicheck/rerun.sh` (запускает `node --env-file-if-exists=.env src/cli.js …` из каталога `server`). Нужны сеть и ключи в `server/.env`; вызовы платные (в комментарии скрипта оценка 100–150 ₽).

| Команда | Что делает |
|---|---|
| `bash server/src/aicheck/rerun.sh` | `ai-check` (40 проверок по комментарию в скрипте) и `ai-photos` (39 снимков по комментарию) |
| `bash server/src/aicheck/rerun.sh check` | только `ai-check` (`cli.js ai-check` → `aicheck/run.js`) |
| `bash server/src/aicheck/rerun.sh photos` | только `ai-photos` (`cli.js ai-photos` → `aicheck/photos.js`) |

Результаты: отчёты в `DATA_DIR` (по умолчанию `server/data`) — `ai-check.txt` и `ai-photos.txt`; копии с датой кладутся в `docs/audit-154/ai-rerun/` (`ai-check-ГГГГ-ММ-ДД.txt/.log`, `ai-photos-ГГГГ-ММ-ДД.txt/.log`). В конце скрипт печатает число строк «OK» в своде `ai-check` и строку «ИТОГО» из отчёта фото. Отдельная команда `cli.js ai-photos [ege|oge] [№]` позволяет проверить один экзамен или номер. Дополнительно есть `cli.js ai-final` (`aicheck/final.js`), в `rerun.sh` не входит.

В отчёте фактическая модель берётся из `USAGE.byModel` (то, что реально ответило), а не из настроек; в конце — «оценка по тарифу» и «фактическая стоимость по данным API» (`aicheck/run.js`, `aicheck/photos.js`; формулы в разделе 8).

Состояние последнего прогона из `inputs/`: фото — «номер верный в 37 из 39; текст ≥ 90% в 38; рисунок понят в 37» (`ai-photos.txt`, строка ИТОГО). Этот прогон выполнен до исправлений v154 (отдельные тайм-ауты, повтор при не-JSON, разбиение урока), поэтому после выкладки результат нужно повторить.

## 12. Известные ограничения

1. Откат моделей только для `yandexgpt` и только при «модель недоступна» (400/404 с подходящим текстом). Сбой оплаты, ключа, 429, 5xx, сеть и таймаут запасную модель не запускают (раздел 3).
2. `YA_OK` хранится в памяти процесса: после первой подмены новая проверка исходной модели не выполняется до перезапуска.
3. Автоматических повторов при сетевых ошибках и 5xx нет; единственный повтор — при ответе не в JSON (раздел 5).
4. Общий срок текстового запроса 180 с; на уроке 9 класса ответ упирался в этот срок и в 16000 токенов. Исправление (деление на 2 части, 10000 токенов на часть) внесено в версии 154; ожидаемый выигрыш примерно вдвое в блоке назван оценкой, проверить на сети. Риск: части урока не видят друг друга, задания могут повторять примеры.
5. Тайм-аут модели для фото 50 с может быть мал для сложных снимков; тогда включается Vision OCR, у которого рисунка нет по построению (`via: "ocr"`).
6. Чтение координат на графиках ненадёжно (пример: `(0; 1)` вместо `(0; 2)`, снимок f1). `figConsistency` и поле `unsure` лишь добавляют пометку; это не доказательство, что рисунок прочитан верно (`A3-A4-V3-V4.md`).
7. Номер ЕГЭ на фото в старом формате (20 заданий) пересчитывается по теме эвристикой на регулярных выражениях; часть номеров уходит в «проверьте номер» (`A2.md`).
8. Оценка стоимости приблизительная: курс `USD_RUB` по умолчанию 0, рублёвые тарифы Яндекса и цена Vision OCR в коде отсутствуют (раздел 8).
9. `reasoning`-параметры из `solve.js`, `essay.js`, `help.js` DeepSeek и Qwen не передаются (раздел 5).
10. Лимиты «в минуту» и «одновременно» хранятся в памяти процесса и сбрасываются при перезапуске (`aiWindow`, `aiActive`, `server.js`).
11. Среди провайдеров `anthropic`, `gigachat`, `openai` нет запасных моделей, режима `light` и отдельного учёта цен в `config.aiPrice`.

## 13. Что требует ручной проверки

| Что проверить | Почему | Где |
|---|---|---|
| Повторный прогон `rerun.sh` на сервере с реальным ключом | прогон из `inputs/` шёл на `gpt-oss-120b`, до исправлений v154; метрики и стоимость на DeepSeek V4.1 Flash не получены | раздел 11 |
| Рублёвые цены Yandex AI Studio и курс `USD_RUB` | в коде только доллары; `TODO(verify-source)` в `config.js` | раздел 8 |
| Название и ID модели `yandexgpt-5.1` и `aliceai-llm` в консоли AI Studio | идентификаторы заданы в коде; подтверждение, что адрес `gpt://<каталог>/<имя>` без `/latest` принимается, делается только живым вызовом | `YA_MAIN` |
| Поддержка `reasoning_effort` у DeepSeek | не подтверждена документацией (по комментарию в `config.js`), поэтому выключена | `YANDEX_DEEPSEEK_EFFORT` |
| Клиентское уменьшение фото перед отправкой (до ~1600 px) | на сервере не проверялось; в `A3-A4-V3-V4.md` это TODO для человека | раздел 4 |
| Показ строки «[Проверьте рисунок: …]» и «Проверьте номер: …» в интерфейсе | клиентская часть вне этого документа | `A3-A4-V3-V4.md`, `A2.md` |
| Комментарии в `server/.env.example` и сообщение в `cli.js` (~319) со снятыми моделями | рекомендуется обновить; код не менялся | раздел 9 |
| Расхождение `HELP_MAX` (30 в `config.js`, 40 в `.env.example`) | определить, какое значение верное | раздел 6.4 |
| Работа ключа сервисного аккаунта (роли `ai.vision.user`, `ai.languageModels.user`) | подтверждается только живым вызовом `ai-test` | раздел 10 |

## 14. Быстрый указатель по коду

| Что искать | Файл и функция |
|---|---|
| таблица провайдеров | `ai.js`: `providers` |
| подмена снятых моделей | `ai.js`: `YA_DEAD`, `yaModel()` |
| цепочки отката | `ai.js`: `YA_MAIN`, `YA_LIGHT`, `YA_OK`, `yaGone()`, `providers.yandexgpt` |
| вызов Yandex-модели | `ai.js`: `yaCall()` |
| фото | `ai.js`: `recognizeImage()`, `vision`, `timed()`, `visionYandexModel()`, `visionRetryWhy()`, `figConsistency()`, `restorePrompt()`, `ocrLayout()` |
| урок в 2 части | `ai.js`: `askJSON()`, `LESSON_PART_A`, `LESSON_PART_B` |
| учёт токенов и стоимости | `ai.js`: `post()`, `USAGE`, `meter()`, `modelsUsed()`, `estimateCost()`, `modelLabel()` |
| тайм-ауты, тарифы моделей, лимиты | `config.js` |
| дневной лимит генераций | `plans.js`: `genQuota()`, `genCheck()`, `genAdd()` |
| лимит запросов в минуту | `server.js`: `aiAdmit()` |
| сочинение | `essay.js`: `aiCheck()`, `PER_DAY`, `AI_PER_ESSAY` |
| помощник | `help.js`: `helpLimit()`, `helpMonthLimit()` |
| проверка на сервере | `aicheck/run.js`, `aicheck/photos.js`, `aicheck/rerun.sh`, `cli.js` (`ai-test`, `ai-check`, `ai-photos`) |
