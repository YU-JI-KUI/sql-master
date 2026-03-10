import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    ANTHROPIC_BASE_URL = os.getenv("ANTHROPIC_BASE_URL")
    ANTHROPIC_AUTH_TOKEN = os.getenv("ANTHROPIC_AUTH_TOKEN")
    MODEL_NAME = os.getenv("MODEL_NAME", "claude-sonnet-4-5-20250929")

    DB_HOST = os.getenv("DB_HOST")
    DB_PORT = os.getenv("DB_PORT")
    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")

    SYSTEM_DBS = {"information_schema", "mysql", "performance_schema", "sys"}
    EXCLUDE_DBS = SYSTEM_DBS | set(os.getenv("EXCLUDE_DBS", "").split(","))
    
