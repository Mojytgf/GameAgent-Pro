import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple, List, Dict


def _db_path() -> str:
    return os.getenv("GAMEAGENT_DB_PATH", "data/gameagent.db")


def _connect() -> sqlite3.Connection:
    path = Path(_db_path())
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def init_db() -> None:
    with _connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                channel TEXT NOT NULL,
                started_at TEXT NOT NULL,
                ended_at TEXT
            );

            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                route TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_messages_conversation_id ON messages(conversation_id);
            CREATE INDEX IF NOT EXISTS idx_messages_created_at ON messages(created_at);
            """
        )


def create_conversation(channel: str) -> int:
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO conversations(channel, started_at) VALUES (?, ?)",
            (channel, datetime.utcnow().isoformat()),
        )
        return int(cur.lastrowid)


def close_conversation(conversation_id: int) -> None:
    with _connect() as conn:
        conn.execute(
            "UPDATE conversations SET ended_at = ? WHERE id = ?",
            (datetime.utcnow().isoformat(), conversation_id),
        )


def add_message(conversation_id: int, role: str, content: str, route: Optional[str] = None) -> None:
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO messages(conversation_id, role, content, route, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (conversation_id, role, content, route, datetime.utcnow().isoformat()),
        )


def get_stats() -> Tuple[int, int]:
    with _connect() as conn:
        conv_count = conn.execute("SELECT COUNT(*) FROM conversations").fetchone()[0]
        msg_count = conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
    return int(conv_count), int(msg_count)


def list_conversations(limit: int = 50) -> List[Dict[str, object]]:
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT c.id, c.channel, c.started_at, c.ended_at, COUNT(m.id) AS message_count
            FROM conversations c
            LEFT JOIN messages m ON m.conversation_id = c.id
            GROUP BY c.id
            ORDER BY c.started_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    results: List[Dict[str, object]] = []
    for row in rows:
        results.append(
            {
                "id": int(row[0]),
                "channel": row[1],
                "started_at": row[2],
                "ended_at": row[3],
                "message_count": int(row[4] or 0),
            }
        )
    return results


def get_conversation_messages(conversation_id: int) -> List[Dict[str, str]]:
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT role, content, route, created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
            """,
            (conversation_id,),
        ).fetchall()

    messages: List[Dict[str, str]] = []
    for row in rows:
        messages.append(
            {
                "role": row[0],
                "content": row[1],
                "route": row[2] or "",
                "created_at": row[3],
            }
        )
    return messages
