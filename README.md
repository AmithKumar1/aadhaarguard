# AadhaarGuard

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-green.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)
![Data](https://img.shields.io/badge/data-100%25%20local-red.svg)
[![Sponsor](https://img.shields.io/static/v1?label=Sponsor&message=%E2%9D%A4&logo=GitHub&color=%23fe8e86)](https://github.com/sponsors/AmithKumar1)

> **Every time someone uses your Aadhaar or PAN — your phone gets a WhatsApp message.**

AadhaarGuard is a **fully local, privacy-first identity monitoring agent** for Indian users. It runs silently in your system tray, periodically checks your Aadhaar authentication history and PAN transactions, and alerts you instantly via WhatsApp, Telegram, Email, or Desktop notification when new activity is detected.

**No cloud. No server. No third party ever sees your Aadhaar.** Everything lives on your machine, encrypted with AES-256.

![Demo](demo.gif)

---

## The Problem

Millions of Indians have no idea their Aadhaar was used for a SIM card, their PAN was used to open a loan, or their identity was used for fraudulent transactions. UIDAI already lets you **manually check** Aadhaar authentication history, and the Income Tax portal shows Form 26AS/AIS for PAN — but both require you to remember to check, and neither sends proactive alerts.

**AadhaarGuard solves this by:**
- 🔄 **Automating** the checking process (every 30 minutes by default)
- 🚨 **Alerting** you immediately when new activity is found
- 🔐 **Keeping everything local** — no cloud, no server, no data leakage

---

## Architecture

```mermaid
flowchart TD
    A[AadhaarGuard Tray App] --> B[Scheduler]
    B --> C{Check Interval}
    C -->|Every 30 min| D[UIDAI Scraper]
    C -->|Every 30 min| E[IT Portal Scraper]
    
    D --> F[Playwright Headless Browser]
    E --> F
    
    F --> G[OTP/Password Handler]
    G --> H[Parse Results]
    
    H --> I{New Activity?}
    I -->|Yes| J[Fingerprint Dedup]
    I -->|No| C
    
    J --> K[Encrypted SQLite DB]
    K --> L[Dispatch Alerts]
    
    L --> M[Desktop Toast]
    L --> N[Telegram Bot]
    L --> O[WhatsApp via Sidecar]
    L --> P[Email via SMTP]
    
    M --> Q[User Notified!]
    N --> Q
    O --> Q
    P --> Q
```

---

## Features

### 🔐 Privacy-First Design
- **Zero cloud storage** — All data encrypted locally with SQLCipher (AES-256)
- **Hardware-bound encryption** — Key derived from your system UUID + PIN
- **Aadhaar never stored in plaintext** — Only SHA-256 hash persisted
- **No network calls except for alerts** — Scraping happens on your machine

### 📱 Multi-Channel Alerts
| Channel | Library | Setup Difficulty | Reliability |
|---------|---------|------------------|-------------|
| Desktop Toast | `plyer` | ✅ Zero config | High |
| Telegram | `python-telegram-bot` | ✅ Bot token only | Highest |
| WhatsApp | `whatsapp-web.js` sidecar | 🟡 QR scan once | High |
| Email | `smtplib` | ✅ App password | High |

### 🛡️ Security Model

| What | Storage | Encryption | Network |
|------|---------|------------|---------|
| Aadhaar Number | In-memory only | N/A | Never transmitted |
| Aadhaar Hash | SQLite | SHA-256 (one-way) | Never transmitted |
| Config (phone, tokens) | `config.enc` | AES-256 (Fernet + PBKDF2) | Never transmitted |
| Auth History | SQLite | At-rest via SQLCipher | Never transmitted |
| Alert Tokens | `config.enc` | AES-256 | Used only for alerts |

---

## Quickstart (5 minutes)

### Prerequisites
- Python 3.10+
- Node.js 18+ (for WhatsApp alerts)
- Playwright browsers

### Step 1: Install Python Dependencies

```bash
cd aadhaarguard
pip install -r requirements.txt
playwright install chromium
```

### Step 2: (Optional) Install WhatsApp Sidecar

Only needed if you want WhatsApp alerts. Telegram is easier to set up.

```bash
cd sidecar/whatsapp
npm install
node index.js
```

On first run, **scan the QR code** with your WhatsApp mobile app. The sidecar will remember your session.

### Step 3: Run Setup Wizard

```bash
python main.py --setup
```

The wizard will guide you through:
1. Entering your Aadhaar number (stored encrypted)
2. Entering your mobile number
3. Choosing notification channels
4. Setting a security PIN

### Step 4: Launch AadhaarGuard

```bash
python main.py
```

Enter your PIN, and AadhaarGuard will start monitoring in the system tray.

### Step 5: Test It

Right-click the tray icon → **Check Now**. If you have recent authentication history, you'll see alerts immediately.

---

## Alert Preview

When AadhaarGuard detects new activity, you'll receive a message like this:

```
🚨 AadhaarGuard Alert

Your Aadhaar was authenticated!

📅 Time: 27-Mar-2026, 09:14 PM
🏢 Used by: Jio Platforms Ltd
🔐 Auth type: OTP
✅ Status: Y (Successful)

If this was NOT you — file a complaint at uidai.gov.in immediately.

📞 UIDAI Helpline: 1947
```

---

## Configuration

All settings are stored encrypted in `~/.aadhaarguard/config.enc`. Here's what you can configure:

```yaml
# Check interval (default: 30 minutes)
check_interval_minutes: 30

# Aadhaar monitoring (default: enabled)
uidai_enabled: true

# PAN/AIS monitoring (default: disabled)
it_portal_enabled: false

# Desktop notifications (default: enabled)
desktop_enabled: true

# Telegram alerts
telegram_enabled: false
telegram_bot_token: ""  # From @BotFather
telegram_chat_id: ""

# WhatsApp alerts
whatsapp_enabled: false
whatsapp_phone: ""  # Phone to receive alerts

# Email alerts
email_enabled: false
email_smtp_server: "smtp.gmail.com"
email_smtp_port: 587
email_username: ""  # Your Gmail
email_password: ""  # App password
email_recipient: ""  # Where to send alerts
```

---

## How It Works

### 1. Scheduler
Every N minutes (configurable), the scheduler triggers a check cycle.

### 2. Scrapers
Two scrapers run in parallel:
- **UIDAIScraper**: Logs into UIDAI portal, handles OTP, fetches auth history
- **ITPortalScraper**: Logs into Income Tax portal, fetches AIS transactions

### 3. Fingerprint Deduplication
Each record is hashed (SHA-256). New hashes are compared against the local database. Only truly new events trigger alerts.

### 4. Alert Dispatch
If new activity is found, all enabled notification channels are triggered simultaneously.

### 5. Encrypted Storage
All records are saved to SQLCipher-encrypted SQLite for historical tracking.

---

## FAQ

### Is this legal?
Yes, for personal use. You are accessing **your own** Aadhaar authentication history — which UIDAI already allows manually. This tool just automates it. However:
- ⚠️ **Do not deploy as a cloud SaaS** without UIDAI AUA authorization
- ⚠️ **Do not store other people's Aadhaar numbers**
- ⚠️ **Comply with UIDAI terms of service**

### Is my Aadhaar safe?
Yes. Your Aadhaar number:
- Is **never stored in plaintext** (only SHA-256 hash)
- Is **never sent over the network** (only used for local login)
- Is **encrypted at rest** with AES-256
- **Never leaves your machine**

### What if UIDAI changes their website?
The scraper may break. When that happens:
1. Check `debug_uidai_*.png` screenshots in `~/.aadhaarguard/`
2. File an issue on GitHub with the screenshot
3. Temporarily use manual checking until fixed

### Can I run this on a Raspberry Pi?
Yes! It's lightweight and works on ARM. Install Playwright with:
```bash
playwright install chromium --with-deps
```

### How do I stop it?
Right-click tray icon → **Quit**, or press `Ctrl+C` in the terminal.

---

## Roadmap

| Version | Feature | Status |
|---------|---------|--------|
| **v1.0** | Local monitoring with WhatsApp/Telegram alerts | ✅ Complete |
| **v1.1** | Android companion app for OTP auto-read | 🟡 Planned |
| **v1.2** | Dashboard window with history timeline | 🟡 Planned |
| **v2.0** | Official UIDAI AUA API integration | 🔴 Long-term |
| **v2.1** | Real-time alerts via official API | 🔴 Long-term |

### Path to UIDAI AUA Authorization

Once this open-source version has traction, the roadmap to become a **government-authorized AUA** (Authentication User Agency) is:

1. **Register a company** (Pvt Ltd or LLP) — UIDAI only accepts organizations
2. **Submit enquiry** at `authportal.uidai.gov.in` with business scope
3. **Get login credentials**, submit full application
4. **Integrate with CDSL ASA** for CIDR connectivity
5. **Pass security audit** (ISO 27001-aligned)
6. **Go-Live** with real-time API access

Timeline: **12–18 months**. Until then, the local polling version helps thousands of Indians.

---

## Development

### Run Tests

```bash
pytest tests/ -v
```

### Add a New Notification Channel

1. Create `notifiers/my_notifier.py`:
```python
from core.config import Config
from typing import Dict

def send_my_alert(record: Dict, config: Config) -> bool:
    # Your implementation
    return True
```

2. Add to `notifiers/__init__.py`:
```python
from .my_notifier import send_my_alert
```

3. Add to `dispatch_alert()` in `notifiers/__init__.py`

### Debug Scrapers

Enable debug logging:

```bash
export LOG_LEVEL=DEBUG
python main.py --check
```

Screenshots are saved to `~/.aadhaarguard/debug_*.png` on errors.

---

## Contributing

Contributions are welcome! Priority areas:

- [ ] **Dashboard GUI** — PyQt6 window showing history timeline with search/export
- [ ] **Android OTP reader** — Flutter app that reads SMS and passes OTP to desktop
- [ ] **Selector resilience** — Fallback selectors when UIDAI changes HTML
- [ ] **SMS integration** — Read OTP directly from Android SMS (requires companion app)

### How to Contribute

1. Fork the repo
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit changes: `git commit -am 'Add my feature'`
4. Push to branch: `git push origin feature/my-feature`
5. Submit a Pull Request

---

## Disclaimer

This tool is for **educational and personal use only**. It automates access to **your own** Aadhaar authentication history — which UIDAI already provides manually. However:

- ⚠️ **Do not use this to access other people's Aadhaar data**
- ⚠️ **Do not deploy as a commercial service without UIDAI AUA authorization**
- ⚠️ **Comply with UIDAI terms of service and the Aadhaar Act 2016**

The authors are not responsible for any misuse or legal consequences.

---

## 💖 Support This Project

If you find AadhaarGuard useful, please consider sponsoring! Your support helps me:

- ✅ Maintain and improve AadhaarGuard
- ✅ Build new features (Android app, browser extension)
- ✅ Provide free support to the community
- ✅ Keep this project 100% free and open-source

[![Sponsor AmithKumar1](https://img.shields.io/static/v1?label=Sponsor&message=%E2%9D%A4&logo=GitHub&color=%23fe8e86)](https://github.com/sponsors/AmithKumar1)

### Sponsorship Tiers

| Tier | Price | Benefits |
|------|-------|----------|
| 🥉 **Supporter** | $5/month (₹415) | Name in README, Thank you tweet |
| 🥈 **Backer** | $10/month (₹830) | Priority support, Early feature access |
| 🥇 **Champion** | $25/month (₹2,075) | Feature priority, Monthly update call |
| 💎 **Enterprise** | $100/month (₹8,300) | White-label consultation, 1:1 sessions |

**👉 Become a Sponsor:** https://github.com/sponsors/AmithKumar1

---

## License

MIT License — See [LICENSE](LICENSE) for details.

---

## Support

- **UIDAI Helpline:** 1947
- **Cyber Crime Helpline:** 1930
- **GitHub Issues:** [Report bugs or request features](https://github.com/yourusername/aadhaarguard/issues)

---

## Acknowledgments

- UIDAI for providing authentication history access
- Playwright team for excellent browser automation
- whatsapp-web.js for WhatsApp integration
- All contributors building privacy-first tools for India

---

**Built with ❤️ for India's digital identity security**
