import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "tvet_connect.db"
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"

def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    conn = get_conn()
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(schema)
    conn.commit()
    conn.close()