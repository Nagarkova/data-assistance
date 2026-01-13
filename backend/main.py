"""
FastAPI application for synthetic data generation
Main REST API endpoints
"""

import os
import time
from typing import Dict, List
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import shutil

from backend.config import settings
from backend.models import GenerateRequest, GenerateResponse, TableData, TableListResponse, ErrorResponse, QueryRequest, QueryResponse
from backend.services.data_generator import DataGenerator
from backend.services.database import DatabaseService
from backend.services.sql_generator import SQLGenerator

# Initialize FastAPI app
app = FastAPI(
    title="Data Assistant API",
    description="REST API for synthetic data generation using VertexAI",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
db_service = DatabaseService(settings.database_url)
data_generator = None  # Will be initialized on first request
sql_generator = SQLGenerator()


def get_data_generator(temperature: float = None, max_tokens: int = None) -> DataGenerator:
    """Get or create data generator instance"""
    temp = temperature if temperature is not None else settings.default_temperature
    tokens = max_tokens if max_tokens is not None else settings.default_max_tokens
    
    # API key is optional - OAuth2 will be used if available
    return DataGenerator(
        project_id=settings.gcp_project_id,
        location=settings.gcp_location,
        api_key=settings.google_api_key,  # Optional - OAuth2 preferred
        temperature=temp,
        max_tokens=tokens
    )


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "running",
        "message": "Data Assistant API",
        "version": "1.0.0"
    }


@app.post("/api/generate", response_model=GenerateResponse)
async def generate_data(
    ddl_file: UploadFile = File(...),
    rows_per_table: int = Form(5),
    temperature: float = Form(0.7),
    max_tokens: int = Form(500)
):
    """
    Generate synthetic data from DDL schema
    
    Args:
        ddl_file: DDL schema file (SQL)
        rows_per_table: Number of rows to generate per table
        temperature: Model temperature (0.0 - 1.0)
        max_tokens: Maximum tokens for generation
        
    Returns:
        Generated data with table information
    """
    try:
        start_time = time.time()
        
        # Save uploaded file
        file_path = os.path.join(settings.upload_dir, ddl_file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(ddl_file.file, buffer)
        
        # Initialize generator with custom parameters
        generator = get_data_generator(temperature, max_tokens)
        
        # Read DDL text
        with open(file_path, "r") as f:
            ddl_text = f.read()
        
        # Parse schema
        schema = generator.parse_ddl(ddl_text)
        
        # Generate CSV data
        csv_data = generator.generate_csv(schema, rows=rows_per_table)
        
        # Create tables in database
        db_service.create_tables_from_schema(schema)
        
        # Insert data and save CSV files
        tables_data = []
        for table_name, csv_content in csv_data.items():
            # Insert into database
            row_count = db_service.insert_csv_data(table_name, csv_content)
            
            # Save CSV file
            csv_file_path = os.path.join(settings.csv_output_dir, f"{table_name}.csv")
            with open(csv_file_path, "w") as f:
                f.write(csv_content)
            
            tables_data.append(TableData(
                table_name=table_name,
                csv_content=csv_content,
                row_count=row_count
            ))
        
        generation_time = time.time() - start_time
        
        return GenerateResponse(
            success=True,
            message=f"Generated {len(tables_data)} tables successfully",
            tables=tables_data,
            generation_time=generation_time
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tables", response_model=TableListResponse)
async def get_tables():
    """
    Get list of all tables in database
    
    Returns:
        List of table names
    """
    try:
        tables = db_service.get_all_tables()
        return TableListResponse(tables=tables)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/table/{table_name}")
async def get_table_data(table_name: str):
    """
    Get data from a specific table as JSON
    
    Args:
        table_name: Name of the table
        
    Returns:
        Table data as JSON
    """
    try:
        tables = db_service.get_all_tables()
        if table_name not in tables:
            raise HTTPException(status_code=404, detail=f"Table '{table_name}' not found")
        
        data = db_service.get_table_as_json(table_name)
        info = db_service.get_table_info(table_name)
        
        return {
            "table_name": table_name,
            "row_count": info["row_count"],
            "columns": info["columns"],
            "data": data
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/download/{table_name}")
async def download_csv(table_name: str):
    """
    Download CSV file for a specific table
    
    Args:
        table_name: Name of the table
        
    Returns:
        CSV file
    """
    try:
        csv_file_path = os.path.join(settings.csv_output_dir, f"{table_name}.csv")
        
        if not os.path.exists(csv_file_path):
            raise HTTPException(status_code=404, detail=f"CSV file for table '{table_name}' not found")
        
        return FileResponse(
            csv_file_path,
            media_type="text/csv",
            filename=f"{table_name}.csv"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tables/info")
async def get_all_tables_info():
    """
    Get information about all tables in database
    
    Returns:
        Dictionary with info about all tables
    """
    try:
        tables = db_service.get_all_tables()
        tables_info = []
        
        for table_name in tables:
            info = db_service.get_table_info(table_name)
            tables_info.append({
                "table_name": info["table_name"],
                "row_count": info["row_count"],
                "columns": info["columns"]
            })
        
        return {
            "success": True,
            "total_tables": len(tables_info),
            "tables": tables_info
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/query", response_model=QueryResponse)
async def execute_natural_language_query(request: QueryRequest):
    """
    Execute a natural language query by converting it to SQL
    
    Args:
        request: QueryRequest with natural language query
        
    Returns:
        Query results with generated SQL
    """
    try:
        if not request.query or not request.query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        # Get available tables and their schemas
        available_tables = db_service.get_all_tables()
        if not available_tables:
            raise HTTPException(status_code=404, detail="No tables found in database. Please generate data first.")
        
        table_schemas = db_service.get_table_schemas()
        
        print(f"🔍 Processing query: {request.query}")
        print(f"📊 Available tables: {', '.join(available_tables)}")
        
        # Generate SQL from natural language
        try:
            sql_query = sql_generator.generate_sql(
                natural_language_query=request.query,
                available_tables=available_tables,
                table_schemas=table_schemas
            )
            print(f"✅ Generated SQL: {sql_query}")
        except Exception as e:
            raise HTTPException(
                status_code=500, 
                detail=f"Failed to generate SQL query: {str(e)}"
            )
        
        # Execute SQL query
        try:
            results = db_service.execute_query(sql_query)
            print(f"✅ Query executed successfully: {len(results)} rows returned")
            
            return QueryResponse(
                success=True,
                message=f"Query executed successfully. Found {len(results)} rows.",
                sql_query=sql_query,
                results=results,
                row_count=len(results)
            )
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to execute SQL query: {str(e)}"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/tables")
async def clear_all_tables():
    """
    Clear all tables from database
    
    Returns:
        Success message
    """
    try:
        db_service.clear_all_tables()
        return {"success": True, "message": "All tables cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.api_host, port=settings.api_port)

