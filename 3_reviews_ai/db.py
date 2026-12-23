"""Общие вещи: база, списки допустимых значений."""
import sqlite3

SENTIMENTS = ["negative", "neutral", "positive"]
TOPICS = ["размер", "качество", "доставка", "не как на фото", "продавец", "другое"]


def connect():
    con = sqlite3.connect("reviews.db")
    con.execute("""
        CREATE TABLE IF NOT EXISTS labels (
            review_id INTEGER,
            method    TEXT,      -- rules или llm
            sentiment TEXT,
            topic     TEXT,
            PRIMARY KEY (review_id, method)
        )
    """)
    return con


def save(con, method, rows):
    """rows - список кортежей (review_id, sentiment, topic)."""
    con.executemany(
        "INSERT OR REPLACE INTO labels VALUES (?, ?, ?, ?)",
        [(review_id, method, sentiment, topic) for review_id, sentiment, topic in rows],
    )
    con.commit()
