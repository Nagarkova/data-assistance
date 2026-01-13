# 🔐 Настройка VertexAI Authentication

## Вариант 1: Использование gcloud CLI (Рекомендуется)

### Шаг 1: Установите gcloud CLI

```bash
# Если не установлен, скачайте с:
# https://cloud.google.com/sdk/docs/install
```

### Шаг 2: Авторизуйтесь

```bash
gcloud auth application-default login
```

Это откроет браузер для авторизации.

### Шаг 3: Установите проект

```bash
gcloud config set project gd-gcp-gridu-genai
```

### Шаг 4: Проверьте

```bash
gcloud auth application-default print-access-token
```

## Вариант 2: Service Account Key (Для автоматизации)

### Шаг 1: Создайте Service Account

1. Откройте: https://console.cloud.google.com/iam-admin/serviceaccounts
2. Выберите проект: `gd-gcp-gridu-genai`
3. Создайте Service Account
4. Дайте роли:
   - `Vertex AI User`
   - `AI Platform Developer`

### Шаг 2: Создайте ключ

1. Нажмите на созданный Service Account
2. Keys → Add Key → Create New Key
3. Выберите JSON
4. Сохраните файл как `service-account-key.json`

### Шаг 3: Настройте переменную окружения

```bash
export GOOGLE_APPLICATION_CREDENTIALS="/Users/nataliiaagarkova/Desktop/data_assistant/service-account-key.json"
```

Или добавьте в `.env`:

```env
GOOGLE_APPLICATION_CREDENTIALS=/Users/nataliiaagarkova/Desktop/data_assistant/service-account-key.json
```

## Вариант 3: Использовать API Key (текущий способ)

Если у вас уже есть работающий API key из Colab, можно использовать его:

В Colab вы использовали:
```python
from google.colab import auth
auth.authenticate_user()
```

Это работает только в Colab. Для локального запуска нужен один из способов выше.

## ✅ Проверка

После настройки проверьте:

```bash
cd /Users/nataliiaagarkova/Desktop/data_assistant
source venv/bin/activate
python -c "import vertexai; vertexai.init(project='gd-gcp-gridu-genai', location='us-central1'); print('✅ VertexAI OK')"
```

## 🚀 Запуск после настройки

```bash
# Терминал 1 - Backend
cd /Users/nataliiaagarkova/Desktop/data_assistant
source venv/bin/activate
export PYTHONPATH=$(pwd)
# Если используете service account:
export GOOGLE_APPLICATION_CREDENTIALS="$(pwd)/service-account-key.json"
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

# Терминал 2 - Frontend
cd /Users/nataliiaagarkova/Desktop/data_assistant
source venv/bin/activate
export PYTHONPATH=$(pwd)
python frontend/app_main.py
```

## 📝 Какой способ выбрать?

- **Разработка локально**: Вариант 1 (gcloud CLI) - самый простой
- **Автоматизация/CI/CD**: Вариант 2 (Service Account)
- **Colab**: Уже работает с `auth.authenticate_user()`

## ❓ Проблемы?

### Ошибка "credentials were not found"

Значит не настроена аутентификация. Используйте Вариант 1 или 2.

### Ошибка "Permission denied"

Service Account не имеет нужных прав. Добавьте роли в GCP Console.

### Ошибка "Project not found"

Проверьте что проект ID правильный: `gd-gcp-gridu-genai`

