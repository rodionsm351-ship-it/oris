from pathlib import Path
from db import get_db_connection

BASE_DIR = Path(__file__).resolve().parent

def init_db():
    conn = get_db_connection()

    try:
        schema = (BASE_DIR / "schema.sql").read_text(encoding="utf-8")
        seed = (BASE_DIR / "seed.sql").read_text(encoding="utf-8")

        conn.executescript(schema)
        conn.executescript(seed)

        conn.commit()

    finally:
        conn.close()

if __name__ == "__main__":
    init_db()
    print("Db init")

