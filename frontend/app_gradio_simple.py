"""
Упрощенная версия Gradio UI для тестирования
"""

import gradio as gr
import requests
import pandas as pd
import io

# Backend API URL
API_URL = "http://localhost:8000"


def test_connection():
    """Проверка подключения к API"""
    try:
        response = requests.get(f"{API_URL}/")
        if response.status_code == 200:
            return f"✅ Подключение успешно: {response.json()}"
        else:
            return f"❌ Ошибка: {response.status_code}"
    except Exception as e:
        return f"❌ Ошибка подключения: {str(e)}"


def generate_data_simple(ddl_file, rows_per_table, temperature, max_tokens):
    """Генерация данных через API"""
    if ddl_file is None:
        return "❌ Загрузите DDL файл", None
    
    try:
        files = {'ddl_file': (ddl_file.name, open(ddl_file.name, 'rb'), 'text/plain')}
        data = {
            'rows_per_table': rows_per_table,
            'temperature': temperature,
            'max_tokens': max_tokens
        }
        
        response = requests.post(f"{API_URL}/api/generate", files=files, data=data)
        
        if response.status_code == 200:
            result = response.json()
            tables = result['tables']
            
            # Показываем первую таблицу
            if tables:
                first_table = tables[0]
                df = pd.read_csv(io.StringIO(first_table['csv_content']))
                message = f"✅ Сгенерировано {len(tables)} таблиц\nПервая таблица: {first_table['table_name']}"
                return message, df
            
            return "✅ Данные сгенерированы", None
        else:
            return f"❌ Ошибка API: {response.text}", None
    
    except Exception as e:
        return f"❌ Ошибка: {str(e)}", None


# Создаем интерфейс
with gr.Blocks(title="Data Assistant - Simple") as app:
    gr.Markdown("# 🤖 Data Assistant (Упрощенная версия)")
    
    with gr.Tab("Тест подключения"):
        test_btn = gr.Button("Проверить подключение к API")
        test_output = gr.Textbox(label="Результат")
        test_btn.click(fn=test_connection, outputs=test_output)
    
    with gr.Tab("Генерация данных"):
        gr.Markdown("### Загрузите DDL файл и настройте параметры")
        
        ddl_input = gr.File(label="DDL Schema File")
        rows_input = gr.Slider(1, 20, value=5, step=1, label="Rows per Table")
        temp_input = gr.Slider(0.0, 1.0, value=0.7, step=0.1, label="Temperature")
        tokens_input = gr.Slider(100, 2000, value=500, step=100, label="Max Tokens")
        
        generate_btn = gr.Button("🚀 Generate Data")
        
        status_output = gr.Textbox(label="Статус")
        table_output = gr.Dataframe(label="Первая таблица")
        
        generate_btn.click(
            fn=generate_data_simple,
            inputs=[ddl_input, rows_input, temp_input, tokens_input],
            outputs=[status_output, table_output]
        )


if __name__ == "__main__":
    print("🚀 Запуск Gradio UI...")
    print("📍 Backend API:", API_URL)
    print("📍 Frontend будет доступен на: http://localhost:7860")
    
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )

