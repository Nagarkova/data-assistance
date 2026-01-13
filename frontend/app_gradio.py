"""
Gradio UI for Data Assistant
Provides user interface for DDL upload and data generation
"""

import gradio as gr
import requests
import pandas as pd
from typing import List, Tuple
import io

# Backend API URL
API_URL = "http://localhost:8000"


def generate_data(
    ddl_file,
    rows_per_table: int,
    temperature: float,
    max_tokens: int
) -> Tuple[str, List[pd.DataFrame], List[str]]:
    """
    Generate synthetic data by calling the FastAPI backend
    
    Args:
        ddl_file: Uploaded DDL file
        rows_per_table: Number of rows to generate per table
        temperature: Model temperature
        max_tokens: Maximum tokens for generation
        
    Returns:
        Tuple of (status message, list of dataframes, list of table names)
    """
    if ddl_file is None:
        return "❌ Please upload a DDL file", [], []
    
    try:
        # Prepare the file for upload
        files = {
            'ddl_file': (ddl_file.name, open(ddl_file.name, 'rb'), 'text/plain')
        }
        
        data = {
            'rows_per_table': rows_per_table,
            'temperature': temperature,
            'max_tokens': max_tokens
        }
        
        # Call the API
        response = requests.post(f"{API_URL}/api/generate", files=files, data=data)
        
        if response.status_code == 200:
            result = response.json()
            
            # Parse the response
            tables = result['tables']
            generation_time = result['generation_time']
            
            # Convert CSV content to DataFrames
            dataframes = []
            table_names = []
            
            for table in tables:
                table_name = table['table_name']
                csv_content = table['csv_content']
                
                # Parse CSV
                df = pd.read_csv(io.StringIO(csv_content))
                dataframes.append(df)
                table_names.append(table_name)
            
            message = f"✅ Successfully generated {len(tables)} tables in {generation_time:.2f}s"
            
            return message, dataframes, table_names
        else:
            return f"❌ Error: {response.text}", [], []
    
    except Exception as e:
        return f"❌ Error: {str(e)}", [], []


def download_csv(table_name: str) -> str:
    """
    Download CSV file for a specific table
    
    Args:
        table_name: Name of the table to download
        
    Returns:
        Path to the downloaded CSV file
    """
    try:
        response = requests.get(f"{API_URL}/api/download/{table_name}")
        
        if response.status_code == 200:
            # Save the file locally
            filename = f"{table_name}.csv"
            with open(filename, 'wb') as f:
                f.write(response.content)
            return filename
        else:
            return None
    except Exception as e:
        print(f"Error downloading {table_name}: {e}")
        return None


def get_table_list() -> List[str]:
    """
    Get list of all tables from the backend
    
    Returns:
        List of table names
    """
    try:
        response = requests.get(f"{API_URL}/api/tables")
        if response.status_code == 200:
            data = response.json()
            return data['tables']
        else:
            return []
    except Exception as e:
        print(f"Error fetching tables: {e}")
        return []


def clear_database() -> str:
    """
    Clear all tables from the database
    
    Returns:
        Status message
    """
    try:
        response = requests.delete(f"{API_URL}/api/tables")
        if response.status_code == 200:
            return "✅ All tables cleared successfully"
        else:
            return f"❌ Error: {response.text}"
    except Exception as e:
        return f"❌ Error: {str(e)}"


# Create Gradio interface
with gr.Blocks(title="Data Assistant", theme=gr.themes.Soft()) as app:
    gr.Markdown("# 🤖 Data Assistant - Synthetic Data Generation")
    gr.Markdown("Generate synthetic data from your DDL schemas using VertexAI")
    
    with gr.Tab("Generate Data"):
        gr.Markdown("### Upload DDL Schema and Configure Generation")
        
        with gr.Row():
            with gr.Column(scale=1):
                ddl_file_input = gr.File(
                    label="Upload DDL Schema File",
                    file_types=[".sql", ".ddl", ".txt"]
                )
                
                rows_per_table_input = gr.Slider(
                    minimum=1,
                    maximum=100,
                    value=5,
                    step=1,
                    label="Rows per Table"
                )
                
                temperature_input = gr.Slider(
                    minimum=0.0,
                    maximum=1.0,
                    value=0.7,
                    step=0.1,
                    label="Temperature"
                )
                
                max_tokens_input = gr.Slider(
                    minimum=100,
                    maximum=8192,
                    value=500,
                    step=100,
                    label="Max Tokens"
                )
                
                generate_btn = gr.Button("🚀 Generate Data", variant="primary")
        
        status_output = gr.Textbox(label="Status", interactive=False)
        
        gr.Markdown("### Generated Tables")
        
        # Dynamic outputs for tables
        table_outputs = []
        table_names_state = gr.State([])
        
        # Create placeholders for up to 10 tables
        for i in range(10):
            with gr.Row(visible=False) as row:
                with gr.Column():
                    table_name_md = gr.Markdown("")
                    table_df = gr.Dataframe()
                    download_btn = gr.Button(f"⬇️ Download CSV", size="sm")
            
            table_outputs.append({
                'row': row,
                'name_md': table_name_md,
                'df': table_df,
                'download_btn': download_btn
            })
        
        def update_ui(status, dataframes, table_names):
            """Update the UI with generated data"""
            outputs = [status]
            
            # Update each table display
            for i, table_output in enumerate(table_outputs):
                if i < len(dataframes):
                    # Show this table
                    outputs.extend([
                        gr.Row(visible=True),  # row
                        gr.Markdown(f"### 📊 Table: {table_names[i]}"),  # name_md
                        dataframes[i],  # df
                        gr.Button(f"⬇️ Download {table_names[i]}.csv", size="sm")  # download_btn
                    ])
                else:
                    # Hide this table
                    outputs.extend([
                        gr.Row(visible=False),  # row
                        gr.Markdown(""),  # name_md
                        pd.DataFrame(),  # df
                        gr.Button("⬇️ Download CSV", size="sm")  # download_btn
                    ])
            
            outputs.append(table_names)  # table_names_state
            
            return outputs
        
        # Wire up the generate button
        generate_btn.click(
            fn=generate_data,
            inputs=[ddl_file_input, rows_per_table_input, temperature_input, max_tokens_input],
            outputs=[status_output] + [item for output in table_outputs for item in [output['row'], output['name_md'], output['df'], output['download_btn']]] + [table_names_state]
        ).then(
            fn=update_ui,
            inputs=[status_output, gr.State([]), table_names_state],
            outputs=[status_output] + [item for output in table_outputs for item in [output['row'], output['name_md'], output['df'], output['download_btn']]] + [table_names_state]
        )
    
    with gr.Tab("Database Management"):
        gr.Markdown("### Database Operations")
        
        refresh_btn = gr.Button("🔄 Refresh Table List")
        table_list_output = gr.Textbox(label="Tables in Database", interactive=False)
        
        clear_btn = gr.Button("🗑️ Clear All Tables", variant="stop")
        clear_status = gr.Textbox(label="Status", interactive=False)
        
        refresh_btn.click(
            fn=lambda: "\n".join(get_table_list()) if get_table_list() else "No tables found",
            outputs=table_list_output
        )
        
        clear_btn.click(
            fn=clear_database,
            outputs=clear_status
        )
    
    with gr.Tab("API Documentation"):
        gr.Markdown("""
        ### API Endpoints
        
        The backend API provides the following endpoints:
        
        - **POST /api/generate** - Generate synthetic data from DDL schema
          - Parameters: `ddl_file` (file), `rows_per_table` (int), `temperature` (float), `max_tokens` (int)
        
        - **GET /api/tables** - Get list of all tables
        
        - **GET /api/table/{table_name}** - Get data from a specific table as JSON
        
        - **GET /api/download/{table_name}** - Download CSV file for a table
        
        - **DELETE /api/tables** - Clear all tables from database
        
        ### Example Usage
        
        ```bash
        # Generate data
        curl -X POST "http://localhost:8000/api/generate" \\
          -F "ddl_file=@schema.sql" \\
          -F "rows_per_table=10" \\
          -F "temperature=0.7" \\
          -F "max_tokens=500"
        
        # Get all tables
        curl "http://localhost:8000/api/tables"
        
        # Download CSV
        curl "http://localhost:8000/api/download/employees" -o employees.csv
        ```
        """)

# Launch the app
if __name__ == "__main__":
    app.launch(server_name="0.0.0.0", server_port=7860, share=False)

