"""
Desktop notification sender.

Uses plyer library for cross-platform native toast notifications.
Works on Windows, macOS, and Linux without additional setup.
"""

from typing import Dict
from core.config import Config


def format_desktop_message(record: Dict) -> str:
    """
    Format authentication record as desktop notification.

    Args:
        record: Authentication record dict

    Returns:
        Formatted message string (plain text, under 200 chars)
    """
    source = record.get("source", "UIDAI")
    aua = record.get("aua_name", "Unknown")[:30]  # Truncate long names

    message = (
        f"{source} authenticated by {aua}\n"
        f"Type: {record.get('auth_type', 'N/A')} | "
        f"Status: {record.get('status', 'N/A')}"
    )

    return message


def send_desktop_alert(record: Dict, config: Config) -> bool:
    """
    Send desktop toast notification.

    Args:
        record: Authentication record
        config: Configuration with desktop notification preference

    Returns:
        True if sent successfully, False otherwise
    """
    if not config.desktop_enabled:
        return False

    try:
        from plyer import notification

        title = "🚨 AadhaarGuard Alert"
        message = format_desktop_message(record)

        notification.notify(
            title=title,
            message=message,
            app_name="AadhaarGuard",
            app_icon=None,  # Use default
            timeout=10,  # Show for 10 seconds
            toast=True,  # Use Windows toast on Windows
        )

        print("[Desktop] Alert sent successfully")
        return True

    except ImportError:
        print("[Desktop] plyer not installed - run: pip install plyer")
        return False
    except Exception as e:
        print(f"[Desktop] Failed to send alert: {e}")
        return False
