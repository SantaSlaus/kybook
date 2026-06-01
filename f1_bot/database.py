import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "news.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sent_news (
            id TEXT PRIMARY KEY
        )
    """)
    conn.commit()
    conn.close()

def is_news_sent(news_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM sent_news WHERE id = ?", (news_id,))
    result = cursor.fetchone()
    conn.close()
    return result is not None

def mark_as_sent(news_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO sent_news (id) VALUES (?)", (news_id,))
    conn.commit()
    conn.close()
