"""
Pydantic models for API request/response validation
"""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    """Request model for data generation"""
    ddl_text: Optional[str] = Field(None, description="DDL schema text")
    rows_per_table: int = Field(5, ge=1, le=100, description="Number of rows to generate per table")
    temperature: float = Field(0.7, ge=0.0, le=1.0, description="Model temperature for generation")
    max_tokens: int = Field(500, ge=100, le=8192, description="Maximum tokens for generation")


class TableData(BaseModel):
    """Model for table data"""
    table_name: str
    csv_content: str
    row_count: int


class GenerateResponse(BaseModel):
    """Response model for data generation"""
    success: bool
    message: str
    tables: List[TableData]
    generation_time: float


class TableListResponse(BaseModel):
    """Response model for listing tables"""
    tables: List[str]


class ErrorResponse(BaseModel):
    """Error response model"""
    success: bool = False
    error: str
    detail: Optional[str] = None


class QueryRequest(BaseModel):
    """Request model for natural language query"""
    query: str = Field(..., description="Natural language query (e.g., 'show me restaurants with rating above 4')")


class QueryResponse(BaseModel):
    """Response model for query execution"""
    success: bool
    message: str
    sql_query: str
    results: List[Dict]
    row_count: int

