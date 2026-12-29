
import os
import sqlite3
from datetime import datetime, timezone

import psycopg
from psycopg.rows import dict_row


PROJECT_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DATABASE_PATH = os.path.join(
    PROJECT_DIR,
    "sentimentai.db"
)

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    """
    PostgreSQL sur Render.
    SQLite en environnement local.
    """

    if DATABASE_URL:
        url = DATABASE_URL.replace(
            "postgres://",
            "postgresql://",
            1
        )

        return psycopg.connect(
            url,
            row_factory=dict_row
        )

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():

    connection = get_connection()

    try:
        if DATABASE_URL:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS analyses (
                    id BIGSERIAL PRIMARY KEY,
                    text TEXT NOT NULL,
                    language TEXT NOT NULL,
                    sentiment TEXT NOT NULL,
                    confidence DOUBLE PRECISION NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
        else:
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

    finally:
        connection.close()


def save_analysis(text, language, sentiment, confidence):

    connection = get_connection()

    created_at = datetime.now(
        timezone.utc
    ).isoformat()

    try:
        if DATABASE_URL:
            cursor = connection.execute("""
                INSERT INTO analyses (
                    text,
                    language,
                    sentiment,
                    confidence,
                    created_at
                )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
            """, (
                text,
                language,
                sentiment,
                confidence,
                created_at
            ))

            analysis_id = cursor.fetchone()["id"]

        else:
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

        return analysis_id

    finally:
        connection.close()


def get_analyses(limit=100):

    connection = get_connection()

    try:
        if DATABASE_URL:
            rows = connection.execute("""
                SELECT *
                FROM analyses
                ORDER BY id DESC
                LIMIT %s
            """, (limit,)).fetchall()

        else:
            rows = connection.execute("""
                SELECT *
                FROM analyses
                ORDER BY id DESC
                LIMIT ?
            """, (limit,)).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def delete_analysis(analysis_id):

    connection = get_connection()

    try:
        if DATABASE_URL:
            cursor = connection.execute("""
                DELETE FROM analyses
                WHERE id = %s
            """, (analysis_id,))

        else:
            cursor = connection.execute("""
                DELETE FROM analyses
                WHERE id = ?
            """, (analysis_id,))

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
