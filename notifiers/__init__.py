"""Notification modules for alerts."""

from typing import Dict
from core.config import Config

from .telegram_notifier import send_telegram_alert
from .whatsapp_notifier import send_whatsapp_alert
from .email_notifier import send_email_alert
from .desktop_notifier import send_desktop_alert

__all__ = [
    "send_telegram_alert",
    "send_whatsapp_alert",
    "send_email_alert",
    "send_desktop_alert",
    "dispatch_alert",
]


def dispatch_alert(record: Dict, config: Config):
    """
    Send alert through all enabled notification channels.

    Args:
        record: Authentication record
        config: Configuration object
    """
    from core.history_store import HistoryStore

    store = HistoryStore()

    # Get record ID (may need to save first if not already saved)
    record_id = -1

    results = {
        "telegram": send_telegram_alert(record, config),
        "whatsapp": send_whatsapp_alert(record, config),
        "email": send_email_alert(record, config),
        "desktop": send_desktop_alert(record, config),
    }

    # Log results
    for channel, success in results.items():
        status = "sent" if success else "failed"
        if record_id > 0:
            store.log_alert(record_id, channel, status)

    total_sent = sum(1 for v in results.values() if v)
    print(f"[Notifier] Alerts sent: {total_sent}/4 channels")
