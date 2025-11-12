"""
Xgus MCP Orchestrator - Configuration Settings
Mengelola semua konfigurasi sistem dari environment variables
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base Directory
BASE_DIR = Path(__file__).resolve().parent.parent

# API Keys
OPENROUTER_FREE_KEY = os.getenv("OPENROUTER_FREE_KEY", "")
Z_AI_PREMIUM_KEY = os.getenv("Z_AI_PREMIUM_KEY", "")

# Database Configuration
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR}/xgus_mcp.db")
DATABASE_ECHO = os.getenv("DATABASE_ECHO", "False").lower() == "true"

# Streamlit Configuration
STREAMLIT_SERVER_PORT = int(os.getenv("STREAMLIT_SERVER_PORT", 8501))
STREAMLIT_SERVER_ADDRESS = os.getenv("STREAMLIT_SERVER_ADDRESS", "0.0.0.0")
STREAMLIT_SERVER_HEADLESS = os.getenv("STREAMLIT_SERVER_HEADLESS", "true").lower() == "true"

# Project Settings
MAX_PROJECTS_PER_USER = int(os.getenv("MAX_PROJECTS_PER_USER", 50))
PROJECT_STORAGE_PATH = Path(os.getenv("PROJECT_STORAGE_PATH", BASE_DIR / "projects" / "user_projects"))
LOG_STORAGE_PATH = Path(os.getenv("LOG_STORAGE_PATH", BASE_DIR / "logs"))

# Ensure directories exist
PROJECT_STORAGE_PATH.mkdir(parents=True, exist_ok=True)
LOG_STORAGE_PATH.mkdir(parents=True, exist_ok=True)

# Agent Configuration
AGENT_DIALOG_MODEL = os.getenv("AGENT_DIALOG_MODEL", "openai/gpt-3.5-turbo")
AGENT_CORE_MODEL = os.getenv("AGENT_CORE_MODEL", "anthropic/claude-3-sonnet")
AGENT_TIMEOUT = int(os.getenv("AGENT_TIMEOUT", 300))
AGENT_MAX_RETRIES = int(os.getenv("AGENT_MAX_RETRIES", 3))

# Security
SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-key-in-production")
ALLOW_USER_REGISTRATION = os.getenv("ALLOW_USER_REGISTRATION", "True").lower() == "true"

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = os.getenv("LOG_FORMAT", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")

# Validation
def validate_config():
    """Validasi konfigurasi penting"""
    errors = []
    
    if not OPENROUTER_FREE_KEY:
        errors.append("OPENROUTER_FREE_KEY tidak diset")
    
    if not Z_AI_PREMIUM_KEY:
        errors.append("Z_AI_PREMIUM_KEY tidak diset")
    
    if SECRET_KEY == "change-this-secret-key-in-production":
        errors.append("SECRET_KEY masih menggunakan default value")
    
    return errors

# Export semua konfigurasi
__all__ = [
    'BASE_DIR',
    'OPENROUTER_FREE_KEY',
    'Z_AI_PREMIUM_KEY',
    'DATABASE_URL',
    'DATABASE_ECHO',
    'STREAMLIT_SERVER_PORT',
    'STREAMLIT_SERVER_ADDRESS',
    'STREAMLIT_SERVER_HEADLESS',
    'MAX_PROJECTS_PER_USER',
    'PROJECT_STORAGE_PATH',
    'LOG_STORAGE_PATH',
    'AGENT_DIALOG_MODEL',
    'AGENT_CORE_MODEL',
    'AGENT_TIMEOUT',
    'AGENT_MAX_RETRIES',
    'SECRET_KEY',
    'ALLOW_USER_REGISTRATION',
    'LOG_LEVEL',
    'LOG_FORMAT',
    'validate_config'
]
