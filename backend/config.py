import os
from dotenv import load_dotenv

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_REQUEST_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-chat"

TEMPERATURE = 0.1
MAX_CONTEXT_TOKENS = 2048
TOP_P = 0.9

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BACKEND_DIR, "llm_wiki", "raw")
WIKI_DIR = os.path.join(BACKEND_DIR, "llm_wiki", "wiki")
SCHEMA_DIR = os.path.join(BACKEND_DIR, "llm_wiki", "schema")
DATABASE_PATH = os.path.join(BACKEND_DIR, "database", "data.db")
CHROMA_PATH = os.path.join(BACKEND_DIR, "rag", "chroma_db")

UPLOAD_DIR = os.path.join(BACKEND_DIR, "uploads")

CHUNK_SIZE = 800
CHUNK_OVERLAP = 100

MAX_RETRY = 3
RETRY_DELAY = 1.0

CORS_ORIGINS = ["*"]

# 安全配置
API_KEY = os.getenv("API_KEY", "")
RATE_LIMIT_MAX_REQUESTS = int(os.getenv("RATE_LIMIT_MAX_REQUESTS", "60"))
RATE_LIMIT_WINDOW_SECONDS = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60"))

# 日志配置
LOG_DIR = os.path.join(BACKEND_DIR, "logs")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_MAX_SIZE = 10 * 1024 * 1024  # 10MB
LOG_BACKUP_COUNT = 5

# 性能配置
UVICORN_WORKERS = int(os.getenv("UVICORN_WORKERS", "4"))
UVICORN_TIMEOUT = int(os.getenv("UVICORN_TIMEOUT", "120"))

for d in [RAW_DIR, WIKI_DIR, SCHEMA_DIR, UPLOAD_DIR, CHROMA_PATH, LOG_DIR]:
    os.makedirs(d, exist_ok=True)