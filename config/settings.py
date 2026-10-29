from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
DOCUMENTS_DIR = DATA_DIR / "documents"
FAISS_DIR = DATA_DIR / "faiss"
DEMO_DATA_DIR = DATA_DIR / "demo"

LOG_DIR = BASE_DIR / "logs"
ENV_FILE = BASE_DIR / ".env"

APP_NAME = "IndustrialRAG"
APP_VERSION = "0.1.0"

DEFAULT_TOP_K = 5
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

DATABASE_URL = f"sqlite:///{BASE_DIR / 'industrialrag.db'}"

OLLAMA_BASE_URL = "http://localhost:11434"

MQTT_DEFAULT_HOST = "localhost"
MQTT_DEFAULT_PORT = 1883
