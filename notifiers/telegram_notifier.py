"""
Telegram notification sender.

Uses python-telegram-bot library to send alerts via Telegram.
Easiest to set up - just need a bot token from @BotFather.
"""

import requests
from typing import Dict
from core.config import Config


def format_telegram_message(record: Dict) -> str:
    """
    Format authentication record as Telegram MarkdownV2 message.

    Args:
        record: Authentication record dict

    Returns:
        Formatted message string
    """
    source = record.get("source", "UIDAI")
    source_icon = "🆔" if source == "UIDAI" else "💰"

    # Escape special characters for MarkdownV2
    def escape(text: str) -> str:
        if not text:
            return ""
        special_chars = "_*[]()~`>#+-=|{}.!"
        for char in special_chars:
            text = text.replace(char, f"\\{char}")
        return text

    message = (
        f"{source_icon} *AadhaarGuard Alert*\n\n"
        f"Your {escape(source)} was authenticated\\!\n\n"
        f"📅 *Time:* {escape(record.get('timestamp', 'N/A'))}\n"
        f"🏢 *Used by:* {escape(record.get('aua_name', 'Unknown'))}\n"
        f"🔐 *Auth type:* {escape(record.get('auth_type', 'N/A'))}\n"
        f"✅ *Status:* {escape(record.get('status', 'N/A'))}\n\n"
        f"_If this was NOT you — file a complaint at uidai\\.gov\\.in immediately\\._\n\n"
        f"📞 UIDAI Helpline: 1947"
    )

    return message


def send_telegram_alert(record: Dict, config: Config) -> bool:
    """
    Send alert via Telegram.

    Args:
        record: Authentication record
        config: Configuration with Telegram credentials

    Returns:
        True if sent successfully, False otherwise
    """
    if not config.telegram_enabled:
        return False

    if not config.telegram_bot_token or not config.telegram_chat_id:
        print("[Telegram] Not configured - skipping")
        return False

    try:
        message = format_telegram_message(record)

        url = f"https://api.telegram.org/bot{config.telegram_bot_token}/sendMessage"
        data = {
            "chat_id": config.telegram_chat_id,
            "text": message,
            "parse_mode": "MarkdownV2",
        }

        response = requests.post(url, json=data, timeout=10)
        response.raise_for_status()

        print("[Telegram] Alert sent successfully")
        return True

    except Exception as e:
        print(f"[Telegram] Failed to send alert: {e}")
        return False
