"""
Fingerprint-based deduplication for authentication records.

Uses SHA-256 hashing to detect new authentication events
and avoid duplicate alerts.
"""

import hashlib
import json
from typing import List, Dict, Set


def hash_record(record: Dict) -> str:
    """
    Create stable SHA-256 hash of an authentication record.

    Args:
        record: Dict with keys like timestamp, auth_type, aua_name, status

    Returns:
        Hex-encoded SHA-256 hash
    """
    # Normalize the record for consistent hashing
    normalized = {
        "timestamp": record.get("timestamp", ""),
        "auth_type": record.get("auth_type", ""),
        "aua_name": record.get("aua_name", ""),
        "status": record.get("status", ""),
        "source": record.get("source", ""),  # UIDAI or IT_PORTAL
    }
    payload = json.dumps(normalized, sort_keys=True).encode()
    return hashlib.sha256(payload).hexdigest()


def find_new_records(fresh: List[Dict], known_hashes: Set[str]) -> List[Dict]:
    """
    Filter out records that have been seen before.

    Args:
        fresh: List of freshly scraped authentication records
        known_hashes: Set of hashes from previously seen records

    Returns:
        List of new records not in known_hashes
    """
    new_ones = []
    for record in fresh:
        h = hash_record(record)
        if h not in known_hashes:
            record["_hash"] = h  # Attach hash for easy storage
            new_ones.append(record)
    return new_ones


def batch_hash(records: List[Dict]) -> Set[str]:
    """
    Create hash set from a list of records.

    Args:
        records: List of authentication records

    Returns:
        Set of hash strings
    """
    return {hash_record(r) for r in records}
