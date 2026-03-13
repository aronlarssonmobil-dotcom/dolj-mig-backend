import sqlite3
import os
from datetime import datetime

DB_PATH = os.getenv("DB_PATH", "sparlös.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            personnummer TEXT NOT NULL UNIQUE,
            email TEXT,
            subscription_tier TEXT DEFAULT 'basic',
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS removal_requests (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            site_id TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            sent_at TEXT,
            completed_at TEXT,
            notes TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id),
            UNIQUE(user_id, site_id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS bankid_sessions (
            session_id TEXT PRIMARY KEY,
            personnummer TEXT,
            name TEXT,
            status TEXT DEFAULT 'pending',
            created_at TEXT DEFAULT (datetime('now')),
            expires_at TEXT
        )
    """)

    conn.commit()
    conn.close()


def upsert_user(id: str, name: str, personnummer: str, email: str = None) -> dict:
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        INSERT INTO users (id, name, personnummer, email)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(personnummer) DO UPDATE SET
            name=excluded.name,
            email=COALESCE(excluded.email, email)
    """, (id, name, personnummer, email))
    conn.commit()
    conn.close()
    return {"id": id, "name": name, "personnummer": personnummer, "email": email}


def get_user(user_id: str) -> dict | None:
    conn = get_conn()
    c = conn.cursor()
    row = c.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_or_create_removal_requests(user_id: str, site_ids: list[str]) -> list[dict]:
    conn = get_conn()
    c = conn.cursor()
    results = []
    for site_id in site_ids:
        import uuid
        req_id = str(uuid.uuid4())
        c.execute("""
            INSERT OR IGNORE INTO removal_requests (id, user_id, site_id, status)
            VALUES (?, ?, ?, 'pending')
        """, (req_id, user_id, site_id))
        row = c.execute(
            "SELECT * FROM removal_requests WHERE user_id=? AND site_id=?",
            (user_id, site_id)
        ).fetchone()
        if row:
            results.append(dict(row))
    conn.commit()
    conn.close()
    return results


def update_removal_status(user_id: str, site_id: str, status: str, notes: str = None):
    conn = get_conn()
    c = conn.cursor()
    now = datetime.utcnow().isoformat()
    completed_at = now if status == "done" else None
    c.execute("""
        UPDATE removal_requests
        SET status=?, sent_at=COALESCE(sent_at, ?), completed_at=?, notes=?
        WHERE user_id=? AND site_id=?
    """, (status, now, completed_at, notes, user_id, site_id))
    conn.commit()
    conn.close()


def get_removal_statuses(user_id: str) -> list[dict]:
    conn = get_conn()
    c = conn.cursor()
    rows = c.execute(
        "SELECT * FROM removal_requests WHERE user_id=? ORDER BY created_at",
        (user_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
