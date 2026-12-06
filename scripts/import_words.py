"""Import the word list into the database in DATABASE_URL. Usage: python scripts/import_words.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy.orm import Session  # noqa: E402

from app.db import get_engine  # noqa: E402
from app.learning import import_words  # noqa: E402

with Session(get_engine()) as s:
    print(f"added {import_words(s)} words")
