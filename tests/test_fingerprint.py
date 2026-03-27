"""
Tests for fingerprint module.

Tests hash generation and deduplication logic.
"""

import pytest
from core.fingerprint import hash_record, find_new_records, batch_hash


class TestHashRecord:
    """Test hash_record function."""

    def test_hash_is_deterministic(self):
        """Same record should produce same hash."""
        record = {
            "timestamp": "2024-01-01 10:00:00",
            "auth_type": "OTP",
            "aua_name": "Test Bank",
            "status": "Success",
        }

        hash1 = hash_record(record)
        hash2 = hash_record(record)

        assert hash1 == hash2

    def test_hash_changes_with_different_data(self):
        """Different records should produce different hashes."""
        record1 = {
            "timestamp": "2024-01-01 10:00:00",
            "auth_type": "OTP",
            "aua_name": "Test Bank",
            "status": "Success",
        }

        record2 = {
            "timestamp": "2024-01-01 11:00:00",  # Different time
            "auth_type": "OTP",
            "aua_name": "Test Bank",
            "status": "Success",
        }

        assert hash_record(record1) != hash_record(record2)

    def test_hash_is_64_chars(self):
        """Hash should be 64 character hex string (SHA-256)."""
        record = {
            "timestamp": "2024-01-01 10:00:00",
            "auth_type": "OTP",
            "aua_name": "Test Bank",
            "status": "Success",
        }

        h = hash_record(record)

        assert len(h) == 64
        assert all(c in "0123456789abcdef" for c in h)

    def test_hash_with_missing_fields(self):
        """Should handle records with missing fields."""
        record = {
            "timestamp": "2024-01-01 10:00:00",
            # Missing other fields
        }

        h = hash_record(record)
        assert len(h) == 64

    def test_hash_source_ignored(self):
        """Source field should not affect hash (for dedup across sources)."""
        record1 = {
            "timestamp": "2024-01-01 10:00:00",
            "auth_type": "OTP",
            "aua_name": "Test Bank",
            "status": "Success",
            "source": "UIDAI",
        }

        record2 = {
            "timestamp": "2024-01-01 10:00:00",
            "auth_type": "OTP",
            "aua_name": "Test Bank",
            "status": "Success",
            "source": "IT_PORTAL",
        }

        # Hashes should be same (source ignored in normalized payload)
        assert hash_record(record1) == hash_record(record2)


class TestFindNewRecords:
    """Test find_new_records function."""

    def test_all_new_when_known_empty(self):
        """All records should be new when known_hashes is empty."""
        fresh = [
            {"timestamp": "2024-01-01", "auth_type": "OTP", "aua_name": "Bank", "status": "Success"},
            {"timestamp": "2024-01-02", "auth_type": "OTP", "aua_name": "Telco", "status": "Success"},
        ]

        new = find_new_records(fresh, set())

        assert len(new) == 2

    def test_filters_known_records(self):
        """Known records should be filtered out."""
        fresh = [
            {"timestamp": "2024-01-01", "auth_type": "OTP", "aua_name": "Bank", "status": "Success"},
            {"timestamp": "2024-01-02", "auth_type": "OTP", "aua_name": "Telco", "status": "Success"},
        ]

        # First record is known
        known = {hash_record(fresh[0])}

        new = find_new_records(fresh, known)

        assert len(new) == 1
        assert new[0]["aua_name"] == "Telco"

    def test_attaches_hash_to_new_records(self):
        """New records should have _hash field attached."""
        fresh = [
            {"timestamp": "2024-01-01", "auth_type": "OTP", "aua_name": "Bank", "status": "Success"},
        ]

        new = find_new_records(fresh, set())

        assert "_hash" in new[0]
        assert len(new[0]["_hash"]) == 64

    def test_all_known_returns_empty(self):
        """All records known should return empty list."""
        fresh = [
            {"timestamp": "2024-01-01", "auth_type": "OTP", "aua_name": "Bank", "status": "Success"},
        ]

        known = {hash_record(fresh[0])}

        new = find_new_records(fresh, known)

        assert len(new) == 0


class TestBatchHash:
    """Test batch_hash function."""

    def test_batch_hash_creates_set(self):
        """Should return set of hashes."""
        records = [
            {"timestamp": "2024-01-01", "auth_type": "OTP", "aua_name": "Bank", "status": "Success"},
            {"timestamp": "2024-01-02", "auth_type": "OTP", "aua_name": "Telco", "status": "Success"},
        ]

        hashes = batch_hash(records)

        assert isinstance(hashes, set)
        assert len(hashes) == 2

    def test_batch_hash_empty_list(self):
        """Empty list should return empty set."""
        hashes = batch_hash([])
        assert len(hashes) == 0
