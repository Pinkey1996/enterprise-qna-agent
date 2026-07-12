"""Persistent, bounded conversation memory for the prototype."""

import sqlite3
from pathlib import Path
from threading import Lock


MEMORY_DB = Path(__file__).resolve().parent / "session_memory.db"


class SessionStore:
    """SQLite-backed history with lightweight summarization for long-running sessions."""

    def __init__(self, db_path: Path | None = None, max_messages: int = 12):
        self.db_path = db_path or MEMORY_DB
        self.max_messages = max_messages
        self._lock = Lock()
        self._initialize()

    def _connection(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _initialize(self) -> None:
        connection = self._connection()
        try:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS conversation_messages ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT NOT NULL, "
                "role TEXT NOT NULL, content TEXT NOT NULL)"
            )
            connection.commit()
        finally:
            connection.close()

    def get(self, session_id: str) -> list[dict[str, str]]:
        with self._lock:
            connection = self._connection()
            try:
                rows = connection.execute(
                    "SELECT role, content FROM conversation_messages WHERE session_id = ? "
                    "ORDER BY id ASC", (session_id,)
                ).fetchall()
            finally:
                connection.close()

        messages = [{"role": role, "content": content} for role, content in rows]
        if not messages:
            return []

        summary = self._extract_summary(messages)
        if summary is None:
            return messages[-self.max_messages:]
        return [summary] + messages[-self.max_messages:]

    def append(self, session_id: str, role: str, content: str) -> None:
        with self._lock:
            connection = self._connection()
            try:
                connection.execute(
                    "INSERT INTO conversation_messages(session_id, role, content) VALUES (?, ?, ?)",
                    (session_id, role, content),
                )
                self._compact_if_needed(connection, session_id)
                connection.commit()
            finally:
                connection.close()

    def _compact_if_needed(self, connection: sqlite3.Connection, session_id: str) -> None:
        count = connection.execute(
            "SELECT COUNT(*) FROM conversation_messages WHERE session_id = ?", (session_id,)
        ).fetchone()[0]
        if count <= self.max_messages * 2:
            return

        rows = connection.execute(
            "SELECT role, content FROM conversation_messages WHERE session_id = ? ORDER BY id ASC",
            (session_id,),
        ).fetchall()
        keep = rows[-self.max_messages:]
        earlier = rows[:-self.max_messages]
        summary_text = " | ".join(
            f"{role}: {content}" for role, content in earlier if content.strip()
        )
        if len(summary_text) > 240:
            summary_text = summary_text[:237] + "..."

        connection.execute("DELETE FROM conversation_messages WHERE session_id = ?", (session_id,))
        connection.execute(
            "INSERT INTO conversation_messages(session_id, role, content) VALUES (?, ?, ?)",
            (session_id, "system", f"Earlier conversation summary: {summary_text}"),
        )
        for role, content in keep:
            connection.execute(
                "INSERT INTO conversation_messages(session_id, role, content) VALUES (?, ?, ?)",
                (session_id, role, content),
            )

    def _extract_summary(self, messages: list[dict[str, str]]) -> dict[str, str] | None:
        if not messages:
            return None
        first_message = messages[0]
        if first_message.get("role") == "system" and first_message.get("content", "").startswith("Earlier conversation summary:"):
            return first_message
        return None


session_store = SessionStore()
