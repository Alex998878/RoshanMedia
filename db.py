import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "posted.db")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS posted (url TEXT PRIMARY KEY, title TEXT, posted_at TEXT)")
    conn.commit()
    conn.close()


def is_posted(url: str) -> bool:
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT 1 FROM posted WHERE url = ?", (url,)).fetchone()
    conn.close()
    return row is not None


def mark_posted(url: str, title: str):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("INSERT OR IGNORE INTO posted VALUES (?, ?, ?)", (url, title, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()
