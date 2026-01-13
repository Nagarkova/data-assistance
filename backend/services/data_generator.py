"""
Data generation service using VertexAI REST API
Uses OAuth2 authentication with service account or application default credentials
"""

import os
import re
import csv
import io
import time
import requests
from typing import Dict, List, Optional
from faker import Faker

try:
    from google.auth import default
    from google.auth.transport.requests import Request
    GOOGLE_AUTH_AVAILABLE = True
except ImportError:
    GOOGLE_AUTH_AVAILABLE = False
    print("⚠️  google-auth not available. Install with: pip install google-auth")

faker = Faker()


class DataGenerator:
    """Generates synthetic data from DDL schemas using VertexAI REST API"""
    
    def __init__(self, project_id: str, location: str, api_key: str = None, temperature: float = 0.7, max_tokens: int = 500):
        self.project_id = project_id
        self.location = location
        self.api_key = api_key
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._credentials = None
        self._access_token = None
        
        print(f"🔧 Initializing VertexAI REST API...")
        print(f"   Project: {project_id}")
        print(f"   Location: {location}")
        
        # Try to use OAuth2 authentication (preferred)
        if GOOGLE_AUTH_AVAILABLE:
            try:
                credentials, project = default(scopes=['https://www.googleapis.com/auth/cloud-platform'])
                self._credentials = credentials
                print(f"✅ Using OAuth2 authentication (Application Default Credentials)")
                print(f"   Project: {project}")
                # Try to get token to verify it works
                if not credentials.valid:
                    credentials.refresh(Request())
                print(f"   Token available: {credentials.token[:30] + '...' if credentials.token else 'None'}")
            except Exception as e:
                print(f"⚠️  Could not load Application Default Credentials: {e}")
                import traceback
                print(f"   Traceback: {traceback.format_exc()}")
                if not api_key:
                    raise ValueError(
                        "No authentication available. Please either:\n"
                        "1. Run 'gcloud auth application-default login', or\n"
                        "2. Set GOOGLE_APPLICATION_CREDENTIALS to service account key path, or\n"
                        "3. Provide GOOGLE_API_KEY in .env file"
                    )
        else:
            if not api_key:
                raise ValueError("API key is required when google-auth is not available")
        
        # VertexAI REST endpoint
        self.model_name = "gemini-2.0-flash-001"
        self.endpoint = (
            f"https://{location}-aiplatform.googleapis.com/v1/"
            f"projects/{project_id}/locations/{location}/"
            f"publishers/google/models/{self.model_name}:generateContent"
        )
        
        print(f"✅ VertexAI REST API endpoint configured")
        print(f"   Model: {self.model_name}")
    
    def _get_access_token(self) -> Optional[str]:
        """Get OAuth2 access token"""
        if self._credentials:
            # Refresh token if needed
            if not self._credentials.valid:
                self._credentials.refresh(Request())
            return self._credentials.token
        return None
    
    def parse_ddl(self, ddl_text: str) -> Dict[str, List[Dict]]:
        """
        Parse DDL text and extract table schemas
        
        Args:
            ddl_text: SQL DDL schema text
            
        Returns:
            Dictionary mapping table names to column definitions
        """
        table_blocks = re.findall(
            r"CREATE TABLE\s+(\w+)\s*\((.*?)\);",
            ddl_text,
            flags=re.DOTALL | re.IGNORECASE
        )
        
        schema = {}
        
        for table_name, body in table_blocks:
            columns = []
            lines = body.splitlines()
            
            for line in lines:
                line = line.strip().rstrip(",")
                
                # Skip foreign key constraints
                if line.upper().startswith("FOREIGN"):
                    continue
                
                # Extract column name and type
                m = re.match(r"(\w+)\s+([A-Z]+(?:\(\d+\))?)", line, re.IGNORECASE)
                if not m:
                    continue
                
                col_name, col_type = m.groups()
                columns.append({
                    "name": col_name,
                    "type": col_type.upper()
                })
            
            schema[table_name] = columns
        
        return schema
    
    def genai_value(self, table: str, col_name: str) -> str:
        """
        Generate a value using VertexAI REST API based on context
        
        Args:
            table: Table name for context
            col_name: Column name to generate value for
            
        Returns:
            Generated value as string
        """
        prompt = (
            f"Generate a realistic, concise value for SQL column '{col_name}' "
            f"in table '{table}'. Return only the value, no quotes or explanations."
        )
        
        try:
            # Prepare request headers with OAuth2 token or API key
            headers = {
                "Content-Type": "application/json"
            }
            
            # Use OAuth2 token if available, otherwise fall back to API key
            access_token = self._get_access_token()
            if access_token:
                headers["Authorization"] = f"Bearer {access_token}"
                print(f"🔑 Using OAuth2 token for {col_name} (token: {access_token[:20]}...)")
            elif self.api_key:
                headers["x-goog-api-key"] = self.api_key
                print(f"⚠️  Using API key for {col_name} (OAuth2 not available)")
            else:
                raise ValueError("No authentication method available")
            
            payload = {
                "contents": [{
                    "role": "user",
                    "parts": [{
                        "text": prompt
                    }]
                }],
                "generationConfig": {
                    "temperature": self.temperature,
                    "maxOutputTokens": self.max_tokens,
                }
            }
            
            # Make request
            response = requests.post(
                self.endpoint,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if "candidates" in result and len(result["candidates"]) > 0:
                    content = result["candidates"][0].get("content", {})
                    parts = content.get("parts", [])
                    if parts and "text" in parts[0]:
                        text = parts[0]["text"].strip().replace('"', '').replace("'", '')
                        return text
            else:
                print(f"⚠️  API error {response.status_code} for {col_name}: {response.text[:200]}")
            
            return faker.word()
            
        except Exception as e:
            print(f"⚠️  VertexAI error for {col_name}: {e}, using Faker")
            return faker.word()
    
    def generate_value(self, table: str, col_name: str, sql_type: str) -> str:
        """
        Generate a value based on SQL type
        
        Args:
            table: Table name for context
            col_name: Column name
            sql_type: SQL data type
            
        Returns:
            Generated value as string
        """
        t = sql_type.upper()
        
        if t.startswith("INT"):
            return str(faker.random_int(min=1, max=9999))
        
        if t.startswith("VARCHAR"):
            return self.genai_value(table, col_name)
        
        if t.startswith("DATE"):
            return faker.date()
        
        return self.genai_value(table, col_name)
    
    def generate_csv(self, schema: Dict[str, List[Dict]], rows: int = 5) -> Dict[str, str]:
        """
        Generate CSV data for all tables in schema
        
        Args:
            schema: Parsed DDL schema
            rows: Number of rows to generate per table
            
        Returns:
            Dictionary mapping table names to CSV content
        """
        output = {}
        
        for table, columns in schema.items():
            output_buffer = io.StringIO()
            
            # Create CSV writer with headers
            fieldnames = [col["name"] for col in columns]
            writer = csv.DictWriter(output_buffer, fieldnames=fieldnames)
            
            writer.writeheader()
            
            for _ in range(rows):
                row = {}
                for col in columns:
                    row[col["name"]] = self.generate_value(table, col["name"], col["type"])
                writer.writerow(row)
                
                # Small delay to avoid rate limiting
                time.sleep(0.1)
            
            output[table] = output_buffer.getvalue()
        
        return output
    
    def generate_from_ddl_file(self, ddl_path: str, rows_per_table: int = 5) -> Dict[str, str]:
        """
        Generate CSV data from DDL file
        
        Args:
            ddl_path: Path to DDL file
            rows_per_table: Number of rows to generate per table
            
        Returns:
            Dictionary mapping table names to CSV content
        """
        with open(ddl_path, "r") as f:
            ddl_text = f.read()
        
        schema = self.parse_ddl(ddl_text)
        csv_data = self.generate_csv(schema, rows_per_table)
        
        return csv_data
    
    def generate_from_ddl_text(self, ddl_text: str, rows_per_table: int = 5) -> Dict[str, str]:
        """
        Generate CSV data from DDL text
        
        Args:
            ddl_text: DDL schema text
            rows_per_table: Number of rows to generate per table
            
        Returns:
            Dictionary mapping table names to CSV content
        """
        schema = self.parse_ddl(ddl_text)
        csv_data = self.generate_csv(schema, rows_per_table)
        
        return csv_data

