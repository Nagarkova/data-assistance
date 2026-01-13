"""
Configuration management for the application
Loads GCP and VertexAI settings from environment variables
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # GCP / VertexAI Configuration
    gcp_project_id: str = "gd-gcp-gridu-genai"
    gcp_location: str = "us-central1"
    google_api_key: Optional[str] = None
    google_application_credentials: Optional[str] = None
    
    # Model Configuration
    model_name: str = "gemini-2.0-flash-001"
    default_temperature: float = 0.7
    default_max_tokens: int = 500
    
    # Database Configuration
    database_url: str = "sqlite:///./data_assistant.db"
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # File storage
    upload_dir: str = "./uploads"
    csv_output_dir: str = "./csv_output"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()

# Set up Google Cloud credentials if provided and file exists
if settings.google_application_credentials:
    if os.path.exists(settings.google_application_credentials):
        os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = settings.google_application_credentials
        print(f"✅ Set GOOGLE_APPLICATION_CREDENTIALS: {settings.google_application_credentials}")
    else:
        # Don't set if file doesn't exist - let google.auth.default() use ADC
        print(f"⚠️  GOOGLE_APPLICATION_CREDENTIALS file not found: {settings.google_application_credentials}")
        print(f"   Using Application Default Credentials instead")
        # Clear the env var if it was set incorrectly
        if 'GOOGLE_APPLICATION_CREDENTIALS' in os.environ:
            del os.environ['GOOGLE_APPLICATION_CREDENTIALS']

# Ensure directories exist
os.makedirs(settings.upload_dir, exist_ok=True)
os.makedirs(settings.csv_output_dir, exist_ok=True)

