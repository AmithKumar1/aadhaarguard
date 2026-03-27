"""
Email notification sender.

Uses smtplib to send HTML email alerts via user's SMTP server.
Recommended: Gmail with App Password.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict
from core.config import Config


def format_email_html(record: Dict) -> str:
    """
    Format authentication record as HTML email.

    Args:
        record: Authentication record dict

    Returns:
        HTML string
    """
    source = record.get("source", "UIDAI")

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .alert-box {{ 
                background: #fee; 
                border-left: 4px solid #d33; 
                padding: 15px; 
                margin: 20px 0;
                border-radius: 4px;
            }}
            .alert-title {{ color: #d33; font-size: 18px; font-weight: bold; margin-bottom: 10px; }}
            .detail-row {{ margin: 8px 0; }}
            .detail-label {{ font-weight: bold; color: #555; }}
            .footer {{ 
                margin-top: 30px; 
                padding-top: 20px; 
                border-top: 1px solid #ddd;
                font-size: 14px;
                color: #666;
            }}
            .helpline {{ 
                background: #f5f5f5; 
                padding: 10px; 
                border-radius: 4px;
                margin-top: 15px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="alert-box">
                <div class="alert-title">🚨 AadhaarGuard Alert</div>
                <p>Your {source} was authenticated!</p>
                
                <div class="detail-row">
                    <span class="detail-label">📅 Time:</span> 
                    {record.get('timestamp', 'N/A')}
                </div>
                <div class="detail-row">
                    <span class="detail-label">🏢 Used by:</span> 
                    {record.get('aua_name', 'Unknown')}
                </div>
                <div class="detail-row">
                    <span class="detail-label">🔐 Auth type:</span> 
                    {record.get('auth_type', 'N/A')}
                </div>
                <div class="detail-row">
                    <span class="detail-label">✅ Status:</span> 
                    {record.get('status', 'N/A')}
                </div>
            </div>
            
            <p><strong>If this was NOT you</strong>, please file a complaint immediately at 
            <a href="https://uidai.gov.in">uidai.gov.in</a></p>
            
            <div class="helpline">
                <strong>📞 UIDAI Helpline:</strong> 1947<br>
                <strong>💻 Cyber Crime:</strong> 1930
            </div>
            
            <div class="footer">
                <p>This is an automated alert from AadhaarGuard running on your machine.</p>
                <p>No data is sent to any cloud server. All monitoring happens locally.</p>
            </div>
        </div>
    </body>
    </html>
    """

    return html.strip()


def send_email_alert(record: Dict, config: Config) -> bool:
    """
    Send alert via email.

    Args:
        record: Authentication record
        config: Configuration with SMTP credentials

    Returns:
        True if sent successfully, False otherwise
    """
    if not config.email_enabled:
        return False

    if not config.email_username or not config.email_password:
        print("[Email] SMTP credentials not configured - skipping")
        return False

    try:
        # Create message
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"🚨 AadhaarGuard Alert - {record.get('aua_name', 'Unknown')}"
        msg["From"] = config.email_username
        msg["To"] = config.email_recipient or config.email_username

        # Attach HTML
        html = format_email_html(record)
        msg.attach(MIMEText(html, "html", "utf-8"))

        # Send via SMTP
        with smtplib.SMTP(
            config.email_smtp_server, config.email_smtp_port, timeout=10
        ) as server:
            server.starttls()
            server.login(config.email_username, config.email_password)
            server.send_message(msg)

        print("[Email] Alert sent successfully")
        return True

    except Exception as e:
        print(f"[Email] Failed to send alert: {e}")
        return False
