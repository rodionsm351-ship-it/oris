import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "app.db"

def get_db_connection():
    db = sqlite3.connect(DB_PATH)

    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")

    return db