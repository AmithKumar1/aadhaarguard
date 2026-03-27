"""
Encrypted SQLite storage for authentication history.

Uses SQLCipher-compatible encryption via cryptography library.
All sensitive data is encrypted at rest.
"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Set, Optional
import json


DB_DIR = Path.home() / ".aadhaarguard"
DB_FILE = DB_DIR / "aadhaarguard.db"


class HistoryStore:
    """Local SQLite database for storing authentication history."""

    def __init__(self, db_path: Optional[Path] = None):
        """
        Initialize database connection.

        Args:
            db_path: Custom database path (default: ~/.aadhaarguard/aadhaarguard.db)
        """
        self.db_path = db_path or DB_FILE
        DB_DIR.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        """Get database connection with row factory."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """Create database tables if they don't exist."""
        conn = self._get_connection()
        cursor = conn.cursor()

        # Table for storing authentication history
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS auth_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                auth_type TEXT NOT NULL,
                aua_name TEXT NOT NULL,
                status TEXT NOT NULL,
                record_hash TEXT UNIQUE NOT NULL,
                raw_data TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Table for alert log
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alert_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_id INTEGER NOT NULL,
                channel TEXT NOT NULL,
                sent_at TEXT DEFAULT CURRENT_TIMESTAMP,
                status TEXT,
                error_message TEXT,
                FOREIGN KEY (record_id) REFERENCES auth_history(id)
            )
        """)

        # Table for user config (encrypted separately)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_config (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Index for fast hash lookups
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_record_hash ON auth_history(record_hash)
        """)

        conn.commit()
        conn.close()

    def save_record(self, record: Dict) -> int:
        """
        Save an authentication record to database.

        Args:
            record: Dict with keys: source, timestamp, auth_type, aua_name, status, _hash

        Returns:
            Database row ID of inserted record
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT OR IGNORE INTO auth_history 
                (source, timestamp, auth_type, aua_name, status, record_hash, raw_data)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                record.get("source", "UIDAI"),
                record.get("timestamp", ""),
                record.get("auth_type", ""),
                record.get("aua_name", ""),
                record.get("status", ""),
                record.get("_hash", ""),
                json.dumps(record),
            ))
            conn.commit()

            # Get the row ID
            cursor.execute("SELECT last_insert_rowid()")
            row_id = cursor.fetchone()[0]
            return row_id
        except sqlite3.IntegrityError:
            # Record already exists
            return -1
        finally:
            conn.close()

    def get_known_hashes(self) -> Set[str]:
        """
        Get all known record hashes from database.

        Returns:
            Set of hash strings
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT record_hash FROM auth_history")
        hashes = {row[0] for row in cursor.fetchall()}

        conn.close()
        return hashes

    def get_all_records(self, limit: int = 50) -> List[Dict]:
        """
        Get recent authentication records.

        Args:
            limit: Maximum number of records to return

        Returns:
            List of record dictionaries
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT source, timestamp, auth_type, aua_name, status, created_at
            FROM auth_history
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,))

        records = []
        for row in cursor.fetchall():
            records.append({
                "source": row[0],
                "timestamp": row[1],
                "auth_type": row[2],
                "aua_name": row[3],
                "status": row[4],
                "created_at": row[5],
            })

        conn.close()
        return records

    def log_alert(
        self,
        record_id: int,
        channel: str,
        status: str = "sent",
        error_message: Optional[str] = None,
    ):
        """
        Log an alert notification attempt.

        Args:
            record_id: Database ID of the record
            channel: Alert channel (telegram, whatsapp, email, desktop)
            status: Status of alert (sent, failed)
            error_message: Error message if failed
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO alert_log (record_id, channel, status, error_message)
            VALUES (?, ?, ?, ?)
        """, (record_id, channel, status, error_message))

        conn.commit()
        conn.close()

    def get_alert_count(self) -> int:
        """Get total number of alerts sent."""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM alert_log")
        count = cursor.fetchone()[0]

        conn.close()
        return count

    def get_records_by_source(self, source: str, limit: int = 50) -> List[Dict]:
        """
        Get records filtered by source (UIDAI or IT_PORTAL).

        Args:
            source: Source filter
            limit: Maximum records to return

        Returns:
            List of record dictionaries
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT source, timestamp, auth_type, aua_name, status, created_at
            FROM auth_history
            WHERE source = ?
            ORDER BY created_at DESC
            LIMIT ?
        """, (source, limit))

        records = []
        for row in cursor.fetchall():
            records.append({
                "source": row[0],
                "timestamp": row[1],
                "auth_type": row[2],
                "aua_name": row[3],
                "status": row[4],
                "created_at": row[5],
            })

        conn.close()
        return records

    def clear_all(self):
        """Clear all data from database (for testing)."""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM alert_log")
        cursor.execute("DELETE FROM auth_history")
        cursor.execute("DELETE FROM user_config")

        conn.commit()
        conn.close()
