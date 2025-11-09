"""Configuration management for AI-CoS."""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # LLM Configuration
    # Option 1: Fully Local (Ollama - recommended for privacy)
    ollama_base_url: str = Field(default="http://localhost:11434", alias="OLLAMA_BASE_URL")
    ollama_model: str = Field(default="llama3.1", alias="OLLAMA_MODEL")  # llama3.1, mistral, etc.
    
    # Option 2: Claude API (requires internet)
    anthropic_api_key: Optional[str] = Field(default=None, alias="ANTHROPIC_API_KEY")
    
    # LLM Provider Selection
    llm_provider: str = Field(default="ollama", alias="LLM_PROVIDER")  # "ollama" or "claude"
    
    # Jira Integration
    jira_server: Optional[str] = Field(default=None, alias="JIRA_SERVER")
    jira_email: Optional[str] = Field(default=None, alias="JIRA_EMAIL")
    jira_api_token: Optional[str] = Field(default=None, alias="JIRA_API_TOKEN")
    
    # Google Calendar
    google_calendar_credentials_path: str = Field(
        default="./credentials/google-calendar-credentials.json",
        alias="GOOGLE_CALENDAR_CREDENTIALS_PATH"
    )
    google_calendar_token_path: str = Field(
        default="./credentials/google-calendar-token.json",
        alias="GOOGLE_CALENDAR_TOKEN_PATH"
    )
    
    # Slack Integration
    slack_bot_token: Optional[str] = Field(default=None, alias="SLACK_BOT_TOKEN")
    slack_channel_id: Optional[str] = Field(default=None, alias="SLACK_CHANNEL_ID")
    
    # Notion Integration
    notion_api_key: Optional[str] = Field(default=None, alias="NOTION_API_KEY")
    notion_database_id: Optional[str] = Field(default=None, alias="NOTION_DATABASE_ID")
    
    # Storage
    memory_db_path: str = Field(default="./data/memory.db", alias="MEMORY_DB_PATH")
    chroma_db_path: str = Field(default="./data/chroma_db", alias="CHROMA_DB_PATH")
    
    # Scheduling
    morning_routine_time: str = Field(default="07:30", alias="MORNING_ROUTINE_TIME")
    evening_routine_time: str = Field(default="20:00", alias="EVENING_ROUTINE_TIME")
    timezone: str = Field(default="America/Los_Angeles", alias="TIMEZONE")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()

# Ensure data directories exist
Path(settings.memory_db_path).parent.mkdir(parents=True, exist_ok=True)
Path(settings.chroma_db_path).parent.mkdir(parents=True, exist_ok=True)

