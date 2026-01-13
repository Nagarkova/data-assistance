# Quick Start Guide

## 🚀 Быстрый старт за 3 минуты

### 1. Установка (1 минута)

```bash
cd data_assistant
./setup.sh
```

### 2. Настройка API ключа (30 секунд)

Отредактируйте файл `.env` и добавьте ваш Google API ключ:

```bash
nano .env  # или любой другой редактор
```

Замените `your_api_key_here` на ваш настоящий ключ:

```env
GOOGLE_API_KEY=AIzaSyCrWuwIo1ZjKVZ4VP2RlFhhxAdf_KX5TrU
```

### 3. Запуск (1 минута)

**Терминал 1** - Запустите backend:

```bash
./start_backend.sh
```

**Терминал 2** - Запустите frontend:

```bash
./start_frontend.sh
```

### 4. Использование

Откройте браузер: **http://localhost:7860**

1. Загрузите DDL файл (можете использовать `test_sample.ddl`)
2. Настройте параметры
3. Нажмите "🚀 Generate Data"
4. Просмотрите результаты и скачайте CSV

## 📋 Что дальше?

- Читайте [README_NEW.md](README_NEW.md) для полной документации
- Смотрите [TESTING.md](TESTING.md) для инструкций по тестированию
- API документация: http://localhost:8000/docs

## 🔧 Команды для разработки

```bash
# Проверка импортов
python test_imports.py

# Запуск только backend
./start_backend.sh

# Запуск только frontend
./start_frontend.sh

# Очистка базы данных
curl -X DELETE "http://localhost:8000/api/tables"
```

## ❓ Проблемы?

1. **ModuleNotFoundError**: Запустите `pip install -r requirements_new.txt`
2. **Порт занят**: Измените порт в скриптах запуска
3. **API ошибка**: Проверьте GOOGLE_API_KEY в `.env`

## 📁 Важные файлы

- `backend/main.py` - FastAPI приложение
- `frontend/app_gradio.py` - Gradio UI
- `.env` - Конфигурация (API ключи)
- `requirements_new.txt` - Python зависимости

