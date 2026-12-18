# backend/config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuration for FastAPI backend"""
    
    # Server
    HOST = os.getenv("BACKEND_HOST", "0.0.0.0")
    PORT = int(os.getenv("BACKEND_PORT", 8000))
    DEBUG = os.getenv("DEBUG", "False") == "True"
    
    # CORS
    _default_cors = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://localhost",
        "http://127.0.0.1",
    ]
    _extra_cors = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
    CORS_ORIGINS = _default_cors + _extra_cors
    
    # LSM Engine
    DATA_DIR = os.getenv("DATA_DIR", "storage_data")
    MEMTABLE_MAX_SIZE = int(os.getenv("MEMTABLE_MAX_SIZE", 1024 * 1024))
    COMPACTION_TRIGGER = int(os.getenv("COMPACTION_TRIGGER", 4))
    
    # API
    MAX_HISTORY_SIZE = 100

config = Config()