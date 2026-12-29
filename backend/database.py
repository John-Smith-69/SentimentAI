
import sqlite3
import os
from datetime import datetime, timezone

PROJECT_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DATABASE_PATH = os.path.join(
    PROJECT_DIR,
    "sentimentai.db"
)


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            language TEXT NOT NULL,
            sentiment TEXT NOT NULL,
            confidence REAL NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def save_analysis(text, language, sentiment, confidence):

    connection = get_connection()

    created_at = datetime.now(
        timezone.utc
    ).isoformat()

    cursor = connection.execute("""
        INSERT INTO analyses (
            text,
            language,
            sentiment,
            confidence,
            created_at
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        text,
        language,
        sentiment,
        confidence,
        created_at
    ))

    analysis_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return analysis_id


def get_analyses(limit=100):

    connection = get_connection()

    rows = connection.execute("""
        SELECT *
        FROM analyses
        ORDER BY id DESC
        LIMIT ?
    """, (limit,)).fetchall()

    connection.close()

    return [dict(row) for row in rows]


def delete_analysis(analysis_id):

    connection = get_connection()

    cursor = connection.execute("""
        DELETE FROM analyses
        WHERE id = ?
    """, (analysis_id,))

    connection.commit()

    deleted = cursor.rowcount > 0

    connection.close()

    return deleted
