"""
SQL query generation service using VertexAI
Converts natural language queries to SQL
"""

import requests
from typing import Optional, Dict, List
from backend.config import settings

try:
    from google.auth import default
    from google.auth.transport.requests import Request
    GOOGLE_AUTH_AVAILABLE = True
except ImportError:
    GOOGLE_AUTH_AVAILABLE = False


class SQLGenerator:
    """Generates SQL queries from natural language using VertexAI"""
    
    def __init__(self):
        self.project_id = settings.gcp_project_id
        self.location = settings.gcp_location
        self._credentials = None
        
        # Initialize OAuth2 authentication
        if GOOGLE_AUTH_AVAILABLE:
            try:
                credentials, _ = default(scopes=['https://www.googleapis.com/auth/cloud-platform'])
                self._credentials = credentials
                print(f"✅ SQLGenerator: Using OAuth2 authentication")
            except Exception as e:
                print(f"⚠️  SQLGenerator: Could not load credentials: {e}")
        
        # VertexAI REST endpoint
        self.model_name = "gemini-2.0-flash-001"
        self.endpoint = (
            f"https://{self.location}-aiplatform.googleapis.com/v1/"
            f"projects/{self.project_id}/locations/{self.location}/"
            f"publishers/google/models/{self.model_name}:generateContent"
        )
    
    def _get_access_token(self) -> Optional[str]:
        """Get OAuth2 access token"""
        if self._credentials:
            if not self._credentials.valid:
                self._credentials.refresh(Request())
            return self._credentials.token
        return None
    
    def generate_sql(
        self, 
        natural_language_query: str, 
        available_tables: List[str],
        table_schemas: Dict[str, List[str]] = None
    ) -> str:
        """
        Generate SQL query from natural language
        
        Args:
            natural_language_query: Query in natural language (e.g., "show me restaurants with rating above 4")
            available_tables: List of available table names
            table_schemas: Optional dict mapping table names to their column lists
            
        Returns:
            SQL query string
        """
        # Build schema context
        schema_context = ""
        if table_schemas:
            for table_name, columns in table_schemas.items():
                schema_context += f"\nTable: {table_name}\nColumns: {', '.join(columns)}\n"
        else:
            schema_context = f"\nAvailable tables: {', '.join(available_tables)}\n"
        
        prompt = f"""You are a SQL expert. Convert the following natural language query into a valid SQLite SELECT query.

Database Schema:
{schema_context}

Natural Language Query: {natural_language_query}

IMPORTANT REQUIREMENTS:
1. Generate ONLY a SELECT query starting with "SELECT"
2. Use SQLite syntax
3. Do NOT include INSERT, UPDATE, DELETE, DROP, CREATE, ALTER, TRUNCATE
4. Use proper table and column names from the schema above
5. If rating/score columns exist, they might be stored as strings or numbers - handle both cases by using CAST or comparing as numbers
6. Return ONLY the SQL query starting with SELECT, no explanations, no markdown, no code blocks
7. The query MUST start with the word SELECT

Example format:
SELECT * FROM table_name WHERE condition;

SQL Query:"""

        try:
            headers = {
                "Content-Type": "application/json"
            }
            
            access_token = self._get_access_token()
            if access_token:
                headers["Authorization"] = f"Bearer {access_token}"
            else:
                raise ValueError("No authentication available")
            
            payload = {
                "contents": [{
                    "role": "user",
                    "parts": [{
                        "text": prompt
                    }]
                }],
                "generationConfig": {
                    "temperature": 0.3,  # Lower temperature for more deterministic SQL
                    "maxOutputTokens": 500,
                }
            }
            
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
                        sql_query = parts[0]["text"].strip()
                        # Clean up the SQL query - remove markdown code blocks if present
                        sql_query = sql_query.replace("```sql", "").replace("```", "").strip()
                        # Remove leading/trailing quotes if present
                        if sql_query.startswith('"') and sql_query.endswith('"'):
                            sql_query = sql_query[1:-1]
                        if sql_query.startswith("'") and sql_query.endswith("'"):
                            sql_query = sql_query[1:-1]
                        # Ensure it starts with SELECT
                        sql_query = sql_query.strip()
                        if not sql_query.upper().startswith("SELECT"):
                            # Try to extract SELECT query from the text
                            import re
                            select_match = re.search(r'(SELECT.*?)(?:;|$)', sql_query, re.IGNORECASE | re.DOTALL)
                            if select_match:
                                sql_query = select_match.group(1).strip()
                            else:
                                # If no SELECT found, prepend it (fallback)
                                sql_query = "SELECT * FROM " + sql_query.split()[0] if sql_query.split() else "SELECT *"
                        return sql_query
            
            raise Exception(f"API error {response.status_code}: {response.text[:200]}")
            
        except Exception as e:
            raise Exception(f"Failed to generate SQL: {str(e)}")
