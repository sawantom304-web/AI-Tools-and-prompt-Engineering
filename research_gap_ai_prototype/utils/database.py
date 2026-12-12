import sqlite3
import json
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "research_gap.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT NOT NULL,
                created_at TEXT NOT NULL,
                paper_names TEXT NOT NULL,
                results_json TEXT NOT NULL
            )
        """)
        conn.commit()


def save_report(topic, paper_names, results):
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO reports (topic, created_at, paper_names, results_json) VALUES (?, ?, ?, ?)",
            (
                topic,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                json.dumps(paper_names),
                json.dumps(results),
            ),
        )
        conn.commit()
        return cursor.lastrowid


def list_reports():
    with get_connection() as conn:
        return conn.execute(
            "SELECT id, topic, created_at, paper_names FROM reports ORDER BY id DESC"
        ).fetchall()


def get_report(report_id):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM reports WHERE id = ?", (report_id,)
        ).fetchone()
    if row is None:
        return None
    data = dict(row)
    data["paper_names"] = json.loads(data["paper_names"])
    data["results"] = json.loads(data["results_json"])
    return data
