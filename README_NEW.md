# Data Assistant - Synthetic Data Generation with VertexAI

REST API приложение для генерации синтетических данных из DDL схем с использованием Google VertexAI.

## Архитектура

- **Backend**: FastAPI REST API (порт 8000)
- **Frontend**: Gradio UI (порт 7860)
- **Database**: SQLite для хранения сгенерированных данных
- **AI**: Google VertexAI Gemini 2.0 Flash для генерации данных

## Структура проекта

```
data_assistant/
├── backend/
│   ├── main.py              # FastAPI приложение с REST endpoints
│   ├── config.py            # Конфигурация и настройки
│   ├── models.py            # Pydantic модели для API
│   └── services/
│       ├── data_generator.py   # Генерация данных через VertexAI
│       └── database.py         # Работа с SQLite
├── frontend/
│   └── app_gradio.py        # Gradio веб-интерфейс
├── uploads/                 # Загруженные DDL файлы
├── csv_output/              # Сгенерированные CSV файлы
├── requirements_new.txt     # Python зависимости
├── .env.example             # Пример конфигурации
├── start_backend.sh         # Скрипт запуска backend
└── start_frontend.sh        # Скрипт запуска frontend
```

## Установка

### 1. Клонируйте проект и перейдите в директорию

```bash
cd data_assistant
```

### 2. Создайте виртуальное окружение

```bash
python -m venv venv
source venv/bin/activate  # На Windows: venv\Scripts\activate
```

### 3. Установите зависимости

```bash
pip install -r requirements_new.txt
```

### 4. Настройте переменные окружения

Создайте файл `.env` на основе `.env.example`:

```bash
cp .env.example .env
```

Отредактируйте `.env` и добавьте ваш Google API ключ:

```env
GCP_PROJECT_ID=gd-gcp-gridu-genai
GCP_LOCATION=us-central1
GOOGLE_API_KEY=your_api_key_here
```

## Запуск приложения

### Вариант 1: Использование скриптов (рекомендуется)

В одном терминале запустите backend:

```bash
chmod +x start_backend.sh
./start_backend.sh
```

В другом терминале запустите frontend:

```bash
chmod +x start_frontend.sh
./start_frontend.sh
```

### Вариант 2: Ручной запуск

**Терминал 1 - Backend:**

```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

**Терминал 2 - Frontend:**

```bash
python frontend/app_gradio.py
```

## Использование

### Через Gradio UI (http://localhost:7860)

1. Откройте браузер и перейдите на http://localhost:7860
2. Загрузите DDL файл со схемой базы данных
3. Настройте параметры:
   - **Rows per Table**: количество строк для генерации (1-100)
   - **Temperature**: творческость модели (0.0-1.0)
   - **Max Tokens**: максимальное количество токенов (100-8192)
4. Нажмите "🚀 Generate Data"
5. Просмотрите сгенерированные таблицы
6. Скачайте CSV файлы при необходимости

### Через REST API

API документация доступна по адресу: http://localhost:8000/docs

#### Генерация данных

```bash
curl -X POST "http://localhost:8000/api/generate" \
  -F "ddl_file=@schema.sql" \
  -F "rows_per_table=10" \
  -F "temperature=0.7" \
  -F "max_tokens=500"
```

#### Получить список таблиц

```bash
curl "http://localhost:8000/api/tables"
```

#### Получить данные таблицы

```bash
curl "http://localhost:8000/api/table/employees"
```

#### Скачать CSV

```bash
curl "http://localhost:8000/api/download/employees" -o employees.csv
```

#### Очистить все таблицы

```bash
curl -X DELETE "http://localhost:8000/api/tables"
```

## API Endpoints

| Метод | Endpoint | Описание |
|-------|----------|----------|
| GET | `/` | Health check |
| POST | `/api/generate` | Генерация данных из DDL |
| GET | `/api/tables` | Список всех таблиц |
| GET | `/api/table/{table_name}` | Данные таблицы в JSON |
| GET | `/api/download/{table_name}` | Скачать CSV файл |
| DELETE | `/api/tables` | Очистить все таблицы |

## Пример DDL файла

```sql
CREATE TABLE employees (
    employee_id INT,
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    email VARCHAR(100),
    hire_date DATE
);

CREATE TABLE departments (
    department_id INT,
    department_name VARCHAR(100),
    location VARCHAR(100)
);
```

## Конфигурация

Все настройки находятся в файле `.env`:

- **GCP_PROJECT_ID**: ID вашего GCP проекта
- **GCP_LOCATION**: Регион GCP (us-central1)
- **GOOGLE_API_KEY**: API ключ для VertexAI
- **MODEL_NAME**: Название модели (gemini-2.0-flash-001)
- **DEFAULT_TEMPERATURE**: Температура по умолчанию
- **DEFAULT_MAX_TOKENS**: Максимум токенов по умолчанию

## Технологии

- **FastAPI**: Современный веб-фреймворк для создания REST API
- **Gradio**: UI фреймворк для ML приложений
- **VertexAI**: Google Cloud платформа для AI/ML
- **SQLite**: Легковесная база данных
- **SQLAlchemy**: ORM для работы с БД
- **Pandas**: Обработка данных
- **Faker**: Генерация fake данных

## Troubleshooting

### Ошибка "Module not found"

Убедитесь, что вы находитесь в корневой директории проекта и виртуальное окружение активировано:

```bash
source venv/bin/activate
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Ошибка аутентификации GCP

Проверьте, что API ключ правильно указан в `.env` файле.

### Порт уже занят

Если порты 8000 или 7860 заняты, измените их в `.env` или в командах запуска:

```bash
python -m uvicorn backend.main:app --port 8001
```

## Разработка

### Запуск с hot reload

Backend автоматически перезагружается при изменениях:

```bash
uvicorn backend.main:app --reload
```

### Просмотр логов

Логи выводятся в консоль. Для более детального логирования добавьте в код:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Лицензия

MIT

