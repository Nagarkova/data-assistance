"""
Database service for storing and retrieving generated data
Handles dynamic table creation and CSV export
"""

import csv
import io
import sqlite3
from typing import Dict, List, Tuple
import pandas as pd
from sqlalchemy import create_engine, text, MetaData, Table, Column, Integer, String, Date, inspect
from sqlalchemy.orm import sessionmaker


class DatabaseService:
    """Manages SQLite database operations for generated data"""
    
    def __init__(self, database_url: str = "sqlite:///./data_assistant.db"):
        self.database_url = database_url
        self.engine = create_engine(database_url, echo=False)
        self.Session = sessionmaker(bind=self.engine)
        self.metadata = MetaData()
    
    def _map_sql_type_to_sqlalchemy(self, sql_type: str):
        """Map SQL type string to SQLAlchemy column type"""
        sql_type = sql_type.upper()
        
        if sql_type.startswith("INT"):
            return Integer
        elif sql_type.startswith("VARCHAR") or sql_type.startswith("TEXT"):
            return String
        elif sql_type.startswith("DATE"):
            return Date
        else:
            return String  # Default to String for unknown types
    
    def create_tables_from_schema(self, schema: Dict[str, List[Dict]]) -> None:
        """
        Create tables in database from parsed DDL schema
        
        Args:
            schema: Dictionary mapping table names to column definitions
        """
        # Drop existing tables if they exist
        self.metadata.clear()
        
        for table_name, columns in schema.items():
            # Build columns for SQLAlchemy
            cols = [Column('id', Integer, primary_key=True, autoincrement=True)]
            
            for col in columns:
                col_type = self._map_sql_type_to_sqlalchemy(col['type'])
                cols.append(Column(col['name'], col_type))
            
            # Create table definition
            table = Table(table_name, self.metadata, *cols, extend_existing=True)
        
        # Create all tables
        self.metadata.create_all(self.engine)
    
    def insert_csv_data(self, table_name: str, csv_content: str) -> int:
        """
        Insert data from CSV content into table
        
        Args:
            table_name: Name of the table to insert into
            csv_content: CSV content as string
            
        Returns:
            Number of rows inserted
        """
        # Parse CSV
        csv_reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(csv_reader)
        
        if not rows:
            return 0
        
        # Get actual table columns from database
        inspector = inspect(self.engine)
        try:
            table_columns = [col['name'] for col in inspector.get_columns(table_name)]
            # Remove auto-generated 'id' column
            if 'id' in table_columns:
                table_columns.remove('id')
        except Exception as e:
            raise ValueError(f"Table '{table_name}' does not exist or cannot be inspected: {str(e)}")
        
        # Filter CSV columns to only include columns that exist in the table
        csv_columns = list(rows[0].keys())
        valid_columns = [col for col in csv_columns if col in table_columns]
        invalid_columns = [col for col in csv_columns if col not in table_columns]
        
        if invalid_columns:
            print(f"⚠️  Warning: CSV contains columns not in table '{table_name}': {invalid_columns}")
            print(f"   Will only insert columns: {valid_columns}")
        
        if not valid_columns:
            raise ValueError(f"No valid columns to insert. CSV columns: {csv_columns}, Table columns: {table_columns}")
        
        # Filter rows to only include valid columns
        filtered_rows = []
        for row in rows:
            filtered_row = {col: row[col] for col in valid_columns if col in row}
            filtered_rows.append(filtered_row)
        
        # Insert rows using SQLAlchemy
        with self.engine.connect() as conn:
            # Build insert statement with only valid columns
            placeholders = ', '.join([f':{col}' for col in valid_columns])
            column_names = ', '.join(valid_columns)
            
            insert_query = text(f"INSERT INTO {table_name} ({column_names}) VALUES ({placeholders})")
            
            for row in filtered_rows:
                conn.execute(insert_query, row)
            
            conn.commit()
        
        return len(filtered_rows)
    
    def get_table_as_csv(self, table_name: str) -> str:
        """
        Export table data as CSV string
        
        Args:
            table_name: Name of the table to export
            
        Returns:
            CSV content as string
        """
        df = pd.read_sql_table(table_name, self.engine)
        
        # Remove the auto-generated 'id' column if it exists
        if 'id' in df.columns:
            df = df.drop('id', axis=1)
        
        return df.to_csv(index=False)
    
    def get_table_as_json(self, table_name: str) -> List[Dict]:
        """
        Export table data as JSON (list of dictionaries)
        
        Args:
            table_name: Name of the table to export
            
        Returns:
            List of dictionaries representing rows
        """
        df = pd.read_sql_table(table_name, self.engine)
        
        # Remove the auto-generated 'id' column if it exists
        if 'id' in df.columns:
            df = df.drop('id', axis=1)
        
        return df.to_dict('records')
    
    def get_all_tables(self) -> List[str]:
        """
        Get list of all table names in database
        
        Returns:
            List of table names
        """
        inspector = inspect(self.engine)
        return inspector.get_table_names()
    
    def get_table_info(self, table_name: str) -> Dict:
        """
        Get information about a table
        
        Args:
            table_name: Name of the table
            
        Returns:
            Dictionary with table info (row count, columns)
        """
        with self.engine.connect() as conn:
            # Get row count
            result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
            row_count = result.scalar()
            
            # Get columns
            inspector = inspect(self.engine)
            columns = [col['name'] for col in inspector.get_columns(table_name)]
        
        return {
            "table_name": table_name,
            "row_count": row_count,
            "columns": columns
        }
    
    def clear_all_tables(self) -> None:
        """Drop all tables from database"""
        self.metadata.drop_all(self.engine)
        self.metadata.clear()
    
    def execute_query(self, sql_query: str) -> List[Dict]:
        """
        Execute a SQL query and return results
        
        Args:
            sql_query: SQL query string (SELECT only for safety)
            
        Returns:
            List of dictionaries representing rows
        """
        # Security check - only allow SELECT queries
        sql_upper = sql_query.strip().upper()
        if not sql_upper.startswith("SELECT"):
            raise ValueError("Only SELECT queries are allowed")
        
        # Check for dangerous keywords
        dangerous_keywords = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "CREATE", "TRUNCATE"]
        for keyword in dangerous_keywords:
            if keyword in sql_upper:
                raise ValueError(f"Query contains forbidden keyword: {keyword}")
        
        with self.engine.connect() as conn:
            result = conn.execute(text(sql_query))
            columns = result.keys()
            rows = result.fetchall()
            
            # Convert to list of dictionaries
            return [dict(zip(columns, row)) for row in rows]
    
    def get_table_schemas(self) -> Dict[str, List[str]]:
        """
        Get schema information for all tables
        
        Returns:
            Dictionary mapping table names to their column lists
        """
        schemas = {}
        inspector = inspect(self.engine)
        
        for table_name in inspector.get_table_names():
            columns = [col['name'] for col in inspector.get_columns(table_name)]
            # Remove auto-generated 'id' column from schema info
            if 'id' in columns:
                columns.remove('id')
            schemas[table_name] = columns
        
        return schemas

