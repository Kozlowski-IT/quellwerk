"""Runtime configuration from environment variables."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
CORPUS_DIR = Path(os.environ.get("QUELLWERK_CORPUS", BASE_DIR / "data" / "corpus"))
DB_PATH = Path(os.environ.get("QUELLWERK_DB", BASE_DIR / "data" / "quellwerk.db"))
MODEL_NAME = os.environ.get("QUELLWERK_MODEL", "intfloat/multilingual-e5-small")
ANTHROPIC_KEY = os.environ.get("QUELLWERK_ANTHROPIC_KEY", "")
DAILY_ANSWER_BUDGET = int(os.environ.get("QUELLWERK_DAILY_ANSWER_BUDGET", "200"))
RATE_LIMIT_PER_MINUTE = int(os.environ.get("QUELLWERK_RATE_LIMIT", "30"))
