"""
Data Assistant - Main Gradio UI
Beautiful interface for synthetic data generation
"""

import gradio as gr
import requests
import pandas as pd
import io
from typing import Dict, List, Tuple

# Backend API URL
API_URL = "http://localhost:8000"


def upload_and_generate(
    ddl_file,
    temperature: float,
    max_tokens: int
) -> Tuple[str, List[str], pd.DataFrame]:
    """
    Upload DDL and generate data
    
    Args:
        ddl_file: Uploaded DDL file
        temperature: Model temperature
        max_tokens: Maximum tokens
        
    Returns:
        status_message, list of table names, first table dataframe
    """
    rows_per_table = 5  # Fixed number of rows
    # Validation
    if ddl_file is None:
        return "❌ Please upload a DDL schema file", [], pd.DataFrame()
    
    print(f"📤 Uploading file: {ddl_file.name}")
    print(f"⚙️  Parameters: rows={rows_per_table}, temp={temperature}, tokens={max_tokens}")
    
    # Check if backend is running
    try:
        health_check = requests.get(f"{API_URL}/", timeout=5)
        print(f"✅ Backend is running: {health_check.json()}")
    except Exception as e:
        return f"❌ Backend not responding at {API_URL}\nError: {str(e)}", [], pd.DataFrame()
    
    try:
        # Read and validate file
        import os
        if not os.path.exists(ddl_file.name):
            return f"❌ File not found: {ddl_file.name}", [], pd.DataFrame()
        
        file_size = os.path.getsize(ddl_file.name)
        print(f"📄 File size: {file_size} bytes")
        
        # Prepare file upload
        with open(ddl_file.name, 'rb') as f:
            file_content = f.read()
            # Determine content type based on file extension
            filename = os.path.basename(ddl_file.name)
            if filename.endswith('.ddl') or filename.endswith('.sql'):
                content_type = 'application/sql'
            else:
                content_type = 'text/plain'
            files = {'ddl_file': (filename, file_content, content_type)}
            data = {
                'rows_per_table': rows_per_table,
                'temperature': temperature,
                'max_tokens': int(max_tokens)
            }
            
            print(f"🚀 Sending request to {API_URL}/api/generate")
            
            # Call API
            response = requests.post(f"{API_URL}/api/generate", files=files, data=data, timeout=300)
        
        print(f"📥 Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Response received: {len(result.get('tables', []))} tables")
            
            tables = result['tables']
            generation_time = result['generation_time']
            
            if not tables:
                return "⚠️ No tables generated", [], pd.DataFrame()
            
            # Get table names
            table_names = [t['table_name'] for t in tables]
            print(f"📊 Tables: {', '.join(table_names)}")
            
            # Parse first table
            first_table = tables[0]
            df = pd.read_csv(io.StringIO(first_table['csv_content']))
            print(f"📋 First table '{first_table['table_name']}': {len(df)} rows, {len(df.columns)} columns")
            
            # Store all tables globally for later access
            global GENERATED_TABLES
            GENERATED_TABLES = {t['table_name']: t['csv_content'] for t in tables}
            
            status = f"✅ Successfully generated {len(tables)} tables in {generation_time:.2f}s\n"
            status += f"Tables: {', '.join(table_names)}\n"
            status += f"First table has {len(df)} rows"
            
            return status, table_names, df
        else:
            error_msg = f"❌ API Error: {response.status_code}\n"
            try:
                error_detail = response.json()
                error_msg += f"Detail: {error_detail}\n"
            except:
                error_msg += f"Response: {response.text[:500]}\n"
            
            print(f"❌ Error: {error_msg}")
            return error_msg, [], pd.DataFrame()
    
    except requests.exceptions.Timeout:
        error = "❌ Request timeout. Generation took too long (>5 minutes)."
        print(error)
        return error, [], pd.DataFrame()
    except requests.exceptions.ConnectionError as e:
        error = f"❌ Connection error. Is backend running at {API_URL}?\nError: {str(e)}"
        print(error)
        return error, [], pd.DataFrame()
    except Exception as e:
        error = f"❌ Unexpected error: {type(e).__name__}\n{str(e)}"
        print(error)
        import traceback
        traceback.print_exc()
        return error, [], pd.DataFrame()


def switch_table(table_name: str) -> pd.DataFrame:
    """Switch to different table view"""
    global GENERATED_TABLES
    
    if not table_name:
        print("⚠️  No table selected")
        return pd.DataFrame()
    
    if table_name not in GENERATED_TABLES:
        print(f"⚠️  Table '{table_name}' not found in generated data")
        return pd.DataFrame()
    
    print(f"🔄 Switching to table: {table_name}")
    csv_content = GENERATED_TABLES[table_name]
    df = pd.read_csv(io.StringIO(csv_content))
    print(f"📊 Loaded {len(df)} rows from '{table_name}'")
    return df


def download_csv(table_name: str) -> str:
    """Download CSV file for selected table"""
    if not table_name:
        print("⚠️  No table selected for download")
        return None
    
    try:
        print(f"⬇️  Downloading CSV for table: {table_name}")
        response = requests.get(f"{API_URL}/api/download/{table_name}", timeout=30)
        
        if response.status_code == 200:
            filename = f"{table_name}.csv"
            with open(filename, 'wb') as f:
                f.write(response.content)
            print(f"✅ Downloaded: {filename}")
            return filename
        else:
            print(f"❌ Download failed: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Download error: {str(e)}")
        return None


def execute_natural_language_query(query: str) -> Tuple[str, str, pd.DataFrame]:
    """
    Execute a natural language query
    
    Args:
        query: Natural language query (e.g., "show me restaurants with rating above 4")
        
    Returns:
        status_message, sql_query, results_dataframe
    """
    if not query or not query.strip():
        return "❌ Please enter a query", "", pd.DataFrame()
    
    print(f"🔍 Processing query: {query}")
    
    try:
        # Check if backend is running
        health_check = requests.get(f"{API_URL}/", timeout=5)
        print(f"✅ Backend is running")
    except Exception as e:
        return f"❌ Backend not responding at {API_URL}\nError: {str(e)}", "", pd.DataFrame()
    
    try:
        # Send query to backend
        print(f"🚀 Sending query to {API_URL}/api/query")
        response = requests.post(
            f"{API_URL}/api/query",
            json={"query": query},
            timeout=60
        )
        
        print(f"📥 Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            sql_query = result.get('sql_query', '')
            results = result.get('results', [])
            row_count = result.get('row_count', 0)
            
            print(f"✅ Query executed successfully: {row_count} rows")
            print(f"📝 Generated SQL: {sql_query}")
            
            # Convert results to DataFrame
            if results:
                df = pd.DataFrame(results)
                status = f"✅ Found {row_count} rows\n\n📝 SQL Query:\n{sql_query}"
            else:
                df = pd.DataFrame()
                status = f"✅ Query executed successfully (no results)\n\n📝 SQL Query:\n{sql_query}"
            
            return status, sql_query, df
        else:
            error_msg = f"❌ API Error: {response.status_code}\n"
            try:
                error_detail = response.json()
                error_msg += f"Detail: {error_detail.get('detail', error_detail)}\n"
            except:
                error_msg += f"Response: {response.text[:500]}\n"
            
            print(f"❌ Error: {error_msg}")
            return error_msg, "", pd.DataFrame()
    
    except requests.exceptions.Timeout:
        error = "❌ Request timeout. Query took too long (>60 seconds)."
        print(error)
        return error, "", pd.DataFrame()
    except requests.exceptions.ConnectionError as e:
        error = f"❌ Connection error. Is backend running at {API_URL}?\nError: {str(e)}"
        print(error)
        return error, "", pd.DataFrame()
    except Exception as e:
        error = f"❌ Unexpected error: {type(e).__name__}\n{str(e)}"
        print(error)
        import traceback
        traceback.print_exc()
        return error, "", pd.DataFrame()


# Global storage for generated tables
GENERATED_TABLES = {}

# Custom CSS for better styling
custom_css = """
#component-0 {
    max-width: 1400px;
    margin: 0 auto;
}

.gradio-container {
    font-family: 'Inter', sans-serif;
}

.tab-nav button {
    font-size: 16px;
    font-weight: 500;
}

#generate-btn {
    background-color: #2563eb !important;
    color: white !important;
    font-weight: 600;
}

#status-box {
    font-size: 14px;
    padding: 12px;
}

.table-dropdown {
    min-width: 200px;
}
"""

# Create the Gradio interface
with gr.Blocks(title="Data Assistant", theme=gr.themes.Soft(), css=custom_css) as app:
    
    # Header
    gr.Markdown("# 🤖 Data Assistant")
    gr.Markdown("Generate synthetic data from DDL schemas using AI")
    
    with gr.Tabs():
        with gr.Tab("🔍 Natural Language Query"):
            gr.Markdown("### Ask questions about your data in natural language")
            gr.Markdown("*Example: 'Show me restaurants with rating above 4' or 'Find all customers from New York'*")
            
            query_input = gr.Textbox(
                label="Enter your query",
                placeholder="e.g., Show me restaurants with rating above 4",
                lines=2,
                max_lines=5
            )
            
            query_btn = gr.Button(
                "🔍 Execute Query",
                variant="primary",
                size="lg"
            )
            
            query_status_output = gr.Textbox(
                label="Status & SQL Query",
                interactive=False,
                lines=5,
                max_lines=10
            )
            
            query_results_output = gr.Dataframe(
                label="Query Results",
                interactive=False,
                wrap=True
            )
        
        with gr.Tab("📊 Data Generation"):
            # Input section
            ddl_file_input = gr.File(
                label="📤 Upload DDL Schema",
                file_types=[".sql", ".ddl", ".txt"],
                type="filepath"
            )
            
            gr.Markdown("*Supported formats: SQL, DDL, TXT*")
            
            gr.Markdown("### Advanced Parameters")
            
            with gr.Row():
                temperature_input = gr.Slider(
                    minimum=0.0,
                    maximum=1.0,
                    value=0.7,
                    step=0.1,
                    label="Temperature",
                    info="Controls randomness (0=deterministic, 1=creative)"
                )
                
                max_tokens_input = gr.Number(
                    value=500,
                    label="Max Tokens",
                    minimum=100,
                    maximum=8192,
                    step=100,
                    info="Maximum tokens for generation"
                )
            
            generate_btn = gr.Button(
                "🚀 Generate",
                variant="primary",
                size="lg",
                elem_id="generate-btn"
            )
            
            status_output = gr.Textbox(
                label="Status",
                interactive=False,
                elem_id="status-box",
                lines=3
            )
            
            # Data Preview section
            gr.Markdown("---")
            gr.Markdown("### 📋 Data Preview")
            
            with gr.Row():
                table_dropdown = gr.Dropdown(
                    label="Select Table",
                    choices=[],
                    interactive=True,
                    elem_classes="table-dropdown"
                )
                
                download_btn = gr.Button("⬇️ Download CSV", size="sm")
            
            table_output = gr.Dataframe(
                label="Generated Data",
                interactive=False,
                wrap=True
            )
        
        with gr.Tab("ℹ️ About"):
            gr.Markdown("""
            ## About Data Assistant
            
            This application generates synthetic data from DDL (Data Definition Language) schemas using AI.
            
            ### Features:
            - 📤 Upload DDL schema files (.sql, .ddl, .txt)
            - 🎛️ Adjust generation parameters (temperature, max tokens)
            - 📊 Preview generated data in tables
            - ⬇️ Download data as CSV files
            - 🗄️ Data is stored in SQLite database
            - 🔍 **NEW:** Natural language queries - ask questions about your data!
            
            ### How to use:
            
            **Data Generation:**
            1. Upload your DDL schema file
            2. Adjust temperature and max tokens if needed
            3. Click "Generate" and wait for results
            4. Switch between tables using the dropdown
            5. Download CSV files as needed
            
            **Natural Language Queries:**
            1. Go to "Natural Language Query" tab
            2. Enter your question (e.g., "Show me restaurants with rating above 4")
            3. Click "Execute Query" or press Enter
            4. View results and the generated SQL query
            
            ### API Endpoints:
            - Backend API: http://localhost:8000
            - API Documentation: http://localhost:8000/docs
            
            ### Technologies:
            - FastAPI (Backend)
            - Gradio (Frontend)
            - VertexAI Gemini 2.0 Flash (AI Model)
            - SQLite (Database)
            """)
    
    # Wire up the events
    def on_generate(ddl_file, temp, tokens):
        status, table_names, df = upload_and_generate(ddl_file, temp, tokens)
        
        # Update dropdown choices
        dropdown_update = gr.Dropdown(choices=table_names, value=table_names[0] if table_names else None)
        
        return status, dropdown_update, df
    
    generate_btn.click(
        fn=on_generate,
        inputs=[ddl_file_input, temperature_input, max_tokens_input],
        outputs=[status_output, table_dropdown, table_output]
    )
    
    # Switch table on dropdown change
    table_dropdown.change(
        fn=switch_table,
        inputs=[table_dropdown],
        outputs=[table_output]
    )
    
    # Natural language query handler
    def on_query(query):
        status, sql, df = execute_natural_language_query(query)
        return status, df
    
    query_btn.click(
        fn=on_query,
        inputs=[query_input],
        outputs=[query_status_output, query_results_output]
    )
    
    # Allow Enter key to submit query
    query_input.submit(
        fn=on_query,
        inputs=[query_input],
        outputs=[query_status_output, query_results_output]
    )


if __name__ == "__main__":
    print("=" * 60)
    print("🚀 Starting Data Assistant - Gradio UI")
    print("=" * 60)
    print(f"📍 Backend API: {API_URL}")
    print(f"📍 Frontend UI: http://localhost:7860")
    print("=" * 60)
    
    # Check backend availability
    try:
        response = requests.get(f"{API_URL}/", timeout=5)
        if response.status_code == 200:
            print("✅ Backend is READY")
            print(f"   Response: {response.json()}")
        else:
            print(f"⚠️  Backend returned status: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ WARNING: Backend is NOT running!")
        print(f"   Please start backend first:")
        print(f"   python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000")
    except Exception as e:
        print(f"⚠️  Could not check backend: {e}")
    
    print("=" * 60)
    print("🌐 Launching Gradio interface...")
    print("=" * 60)
    
    app.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        show_error=True
    )

