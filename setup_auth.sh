#!/bin/bash

# Скрипт для настройки аутентификации Google Cloud

echo "🔧 Настройка Google Cloud аутентификации..."

# Добавляем gcloud в PATH
export PATH="/Users/nataliiaagarkova/google-cloud-sdk/bin:$PATH"

# Устанавливаем проект
echo "📌 Установка проекта..."
gcloud config set project gd-gcp-gridu-genai

# Настраиваем аутентификацию (откроется браузер)
echo "🔐 Настройка аутентификации..."
echo "   Откроется браузер для авторизации..."
gcloud auth application-default login

echo ""
echo "✅ Аутентификация настроена!"
echo ""
echo "Теперь можно запустить бэкенд:"
echo "  cd /Users/nataliiaagarkova/Desktop/Grid/data_assistant"
echo "  source venv/bin/activate"
echo "  export PYTHONPATH=\$(pwd)"
echo "  python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload"
