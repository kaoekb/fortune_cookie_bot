import os
import sqlite3
from dataclasses import dataclass
from typing import Optional

DB_PATH = os.getenv("DB_PATH", "/app/data/bot.db")


def get_conn():
    return sqlite3.connect(DB_PATH)


def _ensure_schema(con: sqlite3.Connection):
    # 1) базовая таблица (минимум)
    con.execute("""
    CREATE TABLE IF NOT EXISTS users (
        chat_id INTEGER PRIMARY KEY,
        daily_enabled INTEGER NOT NULL DEFAULT 0,
        daily_time TEXT
    )
    """)

    # 2) миграции: добавляем недостающие колонки
    cols = {row[1] for row in con.execute("PRAGMA table_info(users)").fetchall()}

    if "daily_enabled" not in cols:
        con.execute("ALTER TABLE users ADD COLUMN daily_enabled INTEGER NOT NULL DEFAULT 0")
    if "daily_time" not in cols:
        con.execute("ALTER TABLE users ADD COLUMN daily_time TEXT")
    if "tz" not in cols:
        con.execute("ALTER TABLE users ADD COLUMN tz TEXT")

    con.commit()


def init_db():
    with get_conn() as con:
        _ensure_schema(con)


@dataclass
class User:
    chat_id: int
    daily_enabled: bool
    daily_time: Optional[str]
    tz: Optional[str]


def upsert_user(chat_id: int, tz: Optional[str] = None):
    with get_conn() as con:
        _ensure_schema(con)
        # Безопасный UPSERT, когда tz может быть NULL
        con.execute("""
        INSERT INTO users(chat_id, tz)
        VALUES(?, ?)
        ON CONFLICT(chat_id) DO UPDATE SET tz=COALESCE(excluded.tz, users.tz)
        """, (chat_id, tz))
        con.commit()


def set_daily(chat_id: int, enabled: bool, time_hhmm: Optional[str] = None, tz: Optional[str] = None):
    with get_conn() as con:
        _ensure_schema(con)
        con.execute("""
        UPDATE users
        SET daily_enabled=?,
            daily_time=COALESCE(?, daily_time),
            tz=COALESCE(?, tz)
        WHERE chat_id=?
        """, (1 if enabled else 0, time_hhmm, tz, chat_id))
        con.commit()


def get_user(chat_id: int) -> Optional[User]:
    with get_conn() as con:
        _ensure_schema(con)
        row = con.execute(
            "SELECT chat_id, daily_enabled, daily_time, tz FROM users WHERE chat_id=?",
            (chat_id,)
        ).fetchone()
    if not row:
        return None
    return User(chat_id=row[0], daily_enabled=bool(row[1]), daily_time=row[2], tz=row[3])


def list_daily_users():
    with get_conn() as con:
        _ensure_schema(con)
        rows = con.execute("""
            SELECT chat_id, daily_time, tz
            FROM users
            WHERE daily_enabled=1 AND daily_time IS NOT NULL
        """).fetchall()
    return rows
