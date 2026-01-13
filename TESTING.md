# Testing Guide

## Тестирование интеграции FastAPI и Gradio

### Предварительные требования

1. Установите зависимости: `pip install -r requirements_new.txt`
2. Настройте `.env` файл с вашим GOOGLE_API_KEY
3. Убедитесь, что порты 8000 и 7860 свободны

### Шаг 1: Проверка импортов

Запустите скрипт проверки импортов:

```bash
python test_imports.py
```

Все импорты должны работать без ошибок.

### Шаг 2: Запуск Backend (FastAPI)

В первом терминале запустите backend:

```bash
./start_backend.sh
```

Или вручную:

```bash
source venv/bin/activate
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

Проверьте что backend запустился:
- Откройте http://localhost:8000 в браузере
- Вы должны увидеть JSON ответ: `{"status": "running", ...}`

Проверьте API документацию:
- Откройте http://localhost:8000/docs
- Вы должны увидеть Swagger UI с документацией API

### Шаг 3: Тест Backend API вручную

Проверьте health check:

```bash
curl http://localhost:8000/
```

Ожидаемый результат:
```json
{
  "status": "running",
  "message": "Data Assistant API",
  "version": "1.0.0"
}
```

Проверьте список таблиц (должен быть пустым):

```bash
curl http://localhost:8000/api/tables
```

Ожидаемый результат:
```json
{
  "tables": []
}
```

### Шаг 4: Запуск Frontend (Gradio)

Во втором терминале (оставив backend запущенным) запустите frontend:

```bash
./start_frontend.sh
```

Или вручную:

```bash
source venv/bin/activate
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
python frontend/app_gradio.py
```

Проверьте что frontend запустился:
- Откройте http://localhost:7860 в браузере
- Вы должны увидеть Gradio UI с заголовком "Data Assistant"

### Шаг 5: End-to-End тест через UI

1. В браузере откройте http://localhost:7860
2. Перейдите на вкладку "Generate Data"
3. Загрузите файл `test_sample.ddl` (или любой другой DDL файл)
4. Установите параметры:
   - Rows per Table: 5
   - Temperature: 0.7
   - Max Tokens: 500
5. Нажмите "🚀 Generate Data"
6. Дождитесь завершения генерации
7. Проверьте результаты:
   - Вы должны увидеть таблицы с данными
   - Попробуйте скачать CSV файлы

### Шаг 6: Проверка базы данных

После генерации данных, проверьте что данные сохранены в SQLite:

```bash
sqlite3 data_assistant.db ".tables"
```

Вы должны увидеть список созданных таблиц.

Проверьте содержимое таблицы:

```bash
sqlite3 data_assistant.db "SELECT * FROM employees LIMIT 5;"
```

### Шаг 7: Проверка CSV файлов

Проверьте что CSV файлы созданы:

```bash
ls -la csv_output/
```

Вы должны увидеть файлы вида `employees.csv`, `departments.csv` и т.д.

### Шаг 8: Тест через REST API

Протестируйте генерацию через API:

```bash
curl -X POST "http://localhost:8000/api/generate" \
  -F "ddl_file=@test_sample.ddl" \
  -F "rows_per_table=3" \
  -F "temperature=0.7" \
  -F "max_tokens=500"
```

Проверьте получение данных:

```bash
curl "http://localhost:8000/api/table/employees" | jq
```

Скачайте CSV:

```bash
curl "http://localhost:8000/api/download/employees" -o test_employees.csv
cat test_employees.csv
```

### Шаг 9: Очистка

Очистите все таблицы:

```bash
curl -X DELETE "http://localhost:8000/api/tables"
```

Проверьте через UI (вкладка "Database Management"):
1. Нажмите "🔄 Refresh Table List"
2. Список должен быть пустым
3. Нажмите "🗑️ Clear All Tables" для финальной очистки

## Ожидаемые результаты

✅ Backend запускается без ошибок на порту 8000
✅ Frontend запускается без ошибок на порту 7860
✅ API документация доступна на /docs
✅ Health check возвращает корректный JSON
✅ Загрузка DDL файла работает
✅ Генерация данных создает таблицы в SQLite
✅ CSV файлы создаются в csv_output/
✅ Gradio UI отображает сгенерированные таблицы
✅ Скачивание CSV файлов работает
✅ REST API endpoints отвечают корректно

## Возможные проблемы

### Ошибка "Module not found"

Решение:
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Ошибка аутентификации GCP

Проверьте `.env` файл и убедитесь что GOOGLE_API_KEY указан правильно.

### Порт уже занят

Измените порт в команде запуска:
```bash
uvicorn backend.main:app --port 8001
```

### Gradio не подключается к Backend

Убедитесь что:
1. Backend запущен и отвечает на http://localhost:8000
2. В `frontend/app_gradio.py` API_URL = "http://localhost:8000"

## Автоматическое тестирование

Для автоматического тестирования используйте pytest (после установки):

```bash
pip install pytest pytest-asyncio httpx
pytest tests/
```

