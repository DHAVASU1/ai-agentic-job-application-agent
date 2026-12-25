import os
import sqlite3
from pathlib import Path
from datetime import datetime, date, timedelta

DB_PATH = os.getenv("DATABASE_PATH", "data/job_agent.db")

def connect():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL, role TEXT NOT NULL, location TEXT DEFAULT '',
            job_url TEXT DEFAULT '', status TEXT DEFAULT 'Saved',
            match_score INTEGER DEFAULT 0, notes TEXT DEFAULT '',
            created_at TEXT NOT NULL, follow_up_date TEXT DEFAULT ''
        )""")

def add_application(job: dict, score: int = 0):
    init_db()
    with connect() as conn:
        conn.execute("""
        INSERT INTO applications(company, role, location, job_url, status,
          match_score, created_at, follow_up_date)
        VALUES(?,?,?,?,?,?,?,?)
        """, (job.get("company",""), job.get("role",""), job.get("location",""),
              job.get("job_url",""), "Saved", int(score),
              datetime.now().isoformat(timespec="seconds"),
              (date.today() + timedelta(days=7)).isoformat()))

def get_applications():
    init_db()
    with connect() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM applications ORDER BY id DESC").fetchall()]

def update_status(app_id: int, status: str):
    allowed = {"Saved", "Preparing", "Applied", "Interview", "Rejected", "Offer"}
    if status not in allowed:
        raise ValueError("Unsupported status")
    with connect() as conn:
        conn.execute("UPDATE applications SET status=? WHERE id=?", (status, app_id))

def delete_application(app_id: int):
    with connect() as conn:
        conn.execute("DELETE FROM applications WHERE id=?", (app_id,))
