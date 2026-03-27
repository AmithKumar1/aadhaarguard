"""
Tests for history_store module.

Tests SQLite database operations for authentication history.
"""

import pytest
import tempfile
from pathlib import Path
from core.history_store import HistoryStore


@pytest.fixture
def temp_db():
    """Create temporary database for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test.db"
        store = HistoryStore(db_path=db_path)
        yield store
        store.clear_all()


class TestHistoryStore:
    """Test HistoryStore class."""

    def test_save_and_retrieve_record(self, temp_db):
        """Should save record and retrieve it."""
        record = {
            "source": "UIDAI",
            "timestamp": "2024-01-01 10:00:00",
            "auth_type": "OTP",
            "aua_name": "Test Bank",
            "status": "Success",
            "_hash": "abc123",
        }

        record_id = temp_db.save_record(record)

        assert record_id > 0

        records = temp_db.get_all_records(limit=10)
        assert len(records) == 1
        assert records[0]["aua_name"] == "Test Bank"

    def test_get_known_hashes(self, temp_db):
        """Should return set of known hashes."""
        record1 = {
            "source": "UIDAI",
            "timestamp": "2024-01-01",
            "auth_type": "OTP",
            "aua_name": "Bank",
            "status": "Success",
            "_hash": "hash1",
        }

        record2 = {
            "source": "UIDAI",
            "timestamp": "2024-01-02",
            "auth_type": "OTP",
            "aua_name": "Telco",
            "status": "Success",
            "_hash": "hash2",
        }

        temp_db.save_record(record1)
        temp_db.save_record(record2)

        hashes = temp_db.get_known_hashes()

        assert "hash1" in hashes
        assert "hash2" in hashes

    def test_duplicate_record_not_saved(self, temp_db):
        """Duplicate hash should not create new record."""
        record = {
            "source": "UIDAI",
            "timestamp": "2024-01-01",
            "auth_type": "OTP",
            "aua_name": "Bank",
            "status": "Success",
            "_hash": "unique_hash_123",
        }

        id1 = temp_db.save_record(record)
        id2 = temp_db.save_record(record)  # Same hash

        assert id1 > 0
        assert id2 == -1  # Indicates duplicate

        records = temp_db.get_all_records(limit=10)
        assert len(records) == 1

    def test_log_alert(self, temp_db):
        """Should log alert attempts."""
        record = {
            "source": "UIDAI",
            "timestamp": "2024-01-01",
            "auth_type": "OTP",
            "aua_name": "Bank",
            "status": "Success",
            "_hash": "test_hash",
        }

        record_id = temp_db.save_record(record)
        temp_db.log_alert(record_id, "telegram", "sent")
        temp_db.log_alert(record_id, "email", "failed", "SMTP error")

        alert_count = temp_db.get_alert_count()
        assert alert_count == 2

    def test_get_records_by_source(self, temp_db):
        """Should filter records by source."""
        record1 = {
            "source": "UIDAI",
            "timestamp": "2024-01-01",
            "auth_type": "OTP",
            "aua_name": "Bank",
            "status": "Success",
            "_hash": "uidai_hash",
        }

        record2 = {
            "source": "IT_PORTAL",
            "timestamp": "2024-01-02",
            "auth_type": "Interest",
            "aua_name": "HDFC Bank",
            "status": "Reported",
            "_hash": "it_hash",
        }

        temp_db.save_record(record1)
        temp_db.save_record(record2)

        uidai_records = temp_db.get_records_by_source("UIDAI")
        it_records = temp_db.get_records_by_source("IT_PORTAL")

        assert len(uidai_records) == 1
        assert len(it_records) == 1
        assert uidai_records[0]["aua_name"] == "Bank"
        assert it_records[0]["aua_name"] == "HDFC Bank"

    def test_limit_records(self, temp_db):
        """Should respect limit parameter."""
        for i in range(100):
            record = {
                "source": "UIDAI",
                "timestamp": f"2024-01-{i+1:02d}",
                "auth_type": "OTP",
                "aua_name": f"Bank {i}",
                "status": "Success",
                "_hash": f"hash_{i}",
            }
            temp_db.save_record(record)

        records = temp_db.get_all_records(limit=50)

        assert len(records) == 50
