"""
WhatsApp notification sender.

Calls the local Node.js sidecar running whatsapp-web.js.
The sidecar handles QR authentication and message sending.
"""

import requests
from typing import Dict
from core.config import Config


WA_SIDECAR_URL = "http://localhost:3099/send"


def format_whatsapp_message(record: Dict) -> str:
    """
    Format authentication record as WhatsApp message.

    Args:
        record: Authentication record dict

    Returns:
        Formatted message string
    """
    source = record.get("source", "UIDAI")
    source_icon = "🆔" if source == "UIDAI" else "💰"

    message = (
        f"{source_icon} *AadhaarGuard Alert*\n\n"
        f"Your {source} was authenticated!\n\n"
        f"📅 Time: {record.get('timestamp', 'N/A')}\n"
        f"🏢 Used by: {record.get('aua_name', 'Unknown')}\n"
        f"🔐 Auth type: {record.get('auth_type', 'N/A')}\n"
        f"✅ Status: {record.get('status', 'N/A')}\n\n"
        f"_If this was NOT you — file a complaint at uidai.gov.in immediately._\n\n"
        f"📞 UIDAI Helpline: 1947"
    )

    return message


def send_whatsapp_alert(record: Dict, config: Config) -> bool:
    """
    Send alert via WhatsApp using local sidecar.

    Args:
        record: Authentication record
        config: Configuration with WhatsApp phone number

    Returns:
        True if sent successfully, False otherwise
    """
    if not config.whatsapp_enabled:
        return False

    if not config.whatsapp_phone:
        print("[WhatsApp] Phone number not configured - skipping")
        return False

    try:
        message = format_whatsapp_message(record)

        # Format phone number with country code (default: 91 for India)
        phone = config.whatsapp_phone
        if not phone.startswith("+"):
            if not phone.startswith("91"):
                phone = f"91{phone}"
            phone = f"+{phone}"

        payload = {
            "phone": phone,
            "message": message,
        }

        response = requests.post(WA_SIDECAR_URL, json=payload, timeout=15)
        response.raise_for_status()

        print("[WhatsApp] Alert sent successfully")
        return True

    except requests.exceptions.ConnectionError:
        print(
            "[WhatsApp] Sidecar not running - start with: cd sidecar/whatsapp && node index.js"
        )
        return False
    except Exception as e:
        print(f"[WhatsApp] Failed to send alert: {e}")
        return False
