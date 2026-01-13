# 🚀 Data Assistant - Final Setup

Приложение для генерации синтетических данных с использованием VertexAI Gemini.

## 📋 Быстрый старт

### 0️⃣ Настройка аутентификации (ОБЯЗАТЕЛЬНО!)

**Важно:** API ключи больше не поддерживаются. Нужна OAuth2 аутентификация.

#### Вариант A: Через gcloud CLI (рекомендуется) ✅ УСТАНОВЛЕНО

```bash
cd /Users/nataliiaagarkova/Desktop/Grid/data_assistant

# gcloud уже установлен! Выполните скрипт для настройки:
./setup_auth.sh

# Или вручную:
export PATH="/Users/nataliiaagarkova/google-cloud-sdk/bin:$PATH"
gcloud config set project gd-gcp-gridu-genai
gcloud auth application-default login
# (откроется браузер для авторизации)
```

#### Вариант B: Через Service Account Key

Если у вас есть service account key файл:

```bash
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account-key.json"
```

### 1️⃣ Терминал 1 - Backend (FastAPI)

```bash
cd /Users/nataliiaagarkova/Desktop/Grid/data_assistant
source venv/bin/activate
export PYTHONPATH=$(pwd)
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

Дождитесь сообщения:
```
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 2️⃣ Терминал 2 - Frontend (Gradio)

```bash
cd /Users/nataliiaagarkova/Desktop/Grid/data_assistant
source venv/bin/activate
export PYTHONPATH=$(pwd)
python frontend/app_main.py
```

### 3️⃣ Откройте браузер

- **UI**: http://localhost:7860
- **API Docs**: http://localhost:8000/docs

## 🎯 Как использовать

1. **Prompt** - опишите какие данные нужны (опционально)
2. **Upload DDL Schema** - загрузите .sql или .ddl файл
3. **Temperature** - настройте креативность (0.0-1.0)
4. **Max Tokens** - максимум токенов (100-8192)
5. **Rows per Table** - количество строк (1-50)
6. **Generate** - нажмите для генерации
7. **Просмотр** - переключайтесь между таблицами
8. **Download** - скачивайте CSV файлы

## 📁 Тестовый файл

Используйте `test_sample.ddl` для тестирования:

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

## 🔧 Troubleshooting

### Ошибка 401 "API keys are not supported"

**Решение:** Настройте OAuth2 аутентификацию (см. раздел "0️⃣ Настройка аутентификации" выше)

```bash
# Установите google-auth
pip install google-auth

# Настройте через gcloud
gcloud auth application-default login
gcloud config set project gd-gcp-gridu-genai
```

### Backend не запускается

```bash
# Проверьте что аутентификация настроена
gcloud auth application-default print-access-token

# Или проверьте service account
echo $GOOGLE_APPLICATION_CREDENTIALS
```

### Connection refused

Backend не запущен. Запустите его в отдельном терминале.

### ModuleNotFoundError

```bash
export PYTHONPATH=/Users/nataliiaagarkova/Desktop/Grid/data_assistant
```

## 📊 Что происходит при генерации

1. ✅ Файл загружается на backend
2. ✅ DDL парсится → извлекаются таблицы и колонки
3. ✅ VertexAI генерирует данные для каждой колонки
4. ✅ Данные сохраняются в SQLite
5. ✅ CSV файлы создаются
6. ✅ JSON возвращается на frontend
7. ✅ Таблицы отображаются в UI

## 🎨 Особенности UI

- Современный дизайн как на скриншоте
- Drag & drop загрузка файлов
- Слайдеры для параметров
- Dropdown для переключения таблиц
- Скачивание CSV
- Детальное логирование

## 📝 Логи

Все действия логируются в консоль:
- 📤 Загрузка файла
- ⚙️ Параметры
- 🚀 Запрос к API
- 📥 Ответ
- 📊 Статистика по таблицам
- ✅/❌ Статус операций

## 🎉 Готово!

Теперь можете генерировать синтетические данные!



