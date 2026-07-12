from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

MODEL_NAME = "gpt-4.1-mini"

DATABASE_PATH = BASE_DIR / "database" / "enterprise.db"

DOCUMENTS_PATH = BASE_DIR / "documents"

VECTOR_DB_PATH = BASE_DIR / "vectordb" / "chroma_db"
USE_VECTOR_DB = os.getenv("USE_VECTOR_DB", "false").lower() in {"1", "true", "yes"}

LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4.1-mini")
TEMPERATURE = float(os.getenv("TEMPERATURE", "0"))
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "2048"))