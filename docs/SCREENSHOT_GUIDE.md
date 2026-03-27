# Screenshot Guide for AadhaarGuard

Capture these screenshots to include in your README and documentation.

---

## 📸 Required Screenshots

### 1. Setup Wizard - Welcome Screen
**File:** `docs/screenshots/01-welcome.png`

**What to capture:**
- Welcome step of setup wizard
- Show the 5 feature bullets
- Window title: "AadhaarGuard Setup"

**Annotation:** Add arrow pointing to "Next" button

---

### 2. Setup Wizard - Aadhaar Entry
**File:** `docs/screenshots/02-aadhaar-input.png`

**What to capture:**
- Aadhaar number input field
- Mobile number input field
- **Use fake data:** 1234-5678-9012 (NEVER real Aadhaar)

**Annotation:** Blur the Aadhaar number with red box saying "Your Aadhaar (encrypted)"

---

### 3. Setup Wizard - Notifications
**File:** `docs/screenshots/03-notifications.png`

**What to capture:**
- All notification checkboxes
- Telegram/WhatsApp/Email sections
- Show form fields

**Annotation:** Green checkmarks on recommended options

---

### 4. Setup Wizard - Security PIN
**File:** `docs/screenshots/04-security-pin.png`

**What to capture:**
- PIN input fields
- Warning text in red
- Check interval spinner

**Annotation:** Red box around "Don't forget this PIN!"

---

### 5. System Tray Icon
**File:** `docs/screenshots/05-tray-icon.png`

**What to capture:**
- Windows system tray (bottom-right corner)
- AadhaarGuard shield icon
- Right-click menu expanded

**Annotation:** Arrow pointing to tray icon

---

### 6. Desktop Notification
**File:** `docs/screenshots/06-desktop-alert.png`

**What to capture:**
- Windows toast notification
- Show alert title and message
- Time stamp visible

**Annotation:** "Instant alert - even when app is minimized"

---

### 7. Telegram Alert (Optional)
**File:** `docs/screenshots/07-telegram-alert.png`

**What to capture:**
- Telegram desktop/mobile app
- Show alert message with formatting
- UIDAI helpline number visible

**Annotation:** "Works on Telegram, WhatsApp, Email"

---

### 8. Encrypted Files
**File:** `docs/screenshots/08-encrypted-storage.png`

**What to capture:**
```bash
dir C:\Users\%USERNAME%\.aadhaarguard
```
- Show config.enc, aadhaarguard.db
- File sizes visible

**Annotation:** "All data encrypted. Unreadable without PIN."

---

### 9. Terminal Output
**File:** `docs/screenshots/09-terminal-check.png`

**What to capture:**
```bash
python main.py --check
```
- Show "Checking UIDAI..." message
- Show "Alert sent successfully"

**Annotation:** "Manual check on-demand"

---

### 10. Dashboard (If Implemented)
**File:** `docs/screenshots/10-dashboard.png`

**What to capture:**
- History table with timestamps
- Search/filter controls
- Export button

**Annotation:** "View full authentication history"

---

## 🎨 Screenshot Tools

### Windows (Built-in)
- **Snipping Tool:** `Win + Shift + S`
- **Snip & Sketch:** `Win + Shift + S` → Full screen

### Advanced (Free)
- **ShareX:** https://getsharex.com/
  - Auto-crop
  - Annotations
  - Effects
- **Greenshot:** https://getgreenshot.org/
  - Quick capture
  - Built-in editor

---

## ✨ Editing Guidelines

### Consistent Style
- **Border:** Add 2px white border around all screenshots
- **Shadow:** Subtle drop shadow for depth
- **Size:** Resize to max 1200px width for web

### Annotations
- **Arrows:** Red arrows for call-to-action
- **Boxes:** Red rectangles around important UI elements
- **Text:** White text on red background for labels
- **Blur:** Pixelate sensitive data (Aadhaar numbers, emails)

### Tools
- **Canva** (free): https://canva.com/
- **Photopea** (free Photoshop alternative): https://photopea.com/
- **ShareX editor** (built-in)

---

## 📐 Screenshot Template

Create a consistent look with this template:

```
┌─────────────────────────────────────┐
│  [Screenshot Image]                 │
│                                     │
│  ┌───────────────────────────────┐  │
│  │  Application Window           │  │
│  │                               │  │
│  │  [UI Elements]                │  │
│  └───────────────────────────────┘  │
│                                     │
│  → Annotation: Call-to-action       │
└─────────────────────────────────────┘
```

---

## 🖼️ Where to Use Screenshots

### README.md
```markdown
## Screenshots

### Setup is Easy
![Setup Wizard](docs/screenshots/01-welcome.png)

### Choose Your Alerts
![Notifications](docs/screenshots/03-notifications.png)

### Instant Alerts
![Desktop Alert](docs/screenshots/06-desktop-alert.png)
```

### Product Hunt
- Use screenshot #1 (Welcome) as cover image
- Include screenshots #3, #5, #6 in gallery

### Twitter Thread
- Crop screenshots to vertical (1080x1920)
- Add text overlays
- Post as thread

---

## 📱 Social Media Variants

### Instagram/Twitter
- **Size:** 1080x1080px (square) or 1080x1920px (vertical)
- **Add:** Large text overlay
- **Tool:** Canva templates

### LinkedIn
- **Size:** 1200x627px (landscape)
- **Add:** Professional caption
- **Focus:** Security/privacy angle

### Reddit
- **Size:** 1200px max width
- **Format:** PNG or JPG
- **Post to:** r/india, r/IndianTechies, r/privacy

---

## 🎯 Pro Tips

1. **Use Windows 11** - Modern UI looks better
2. **Dark mode** - More visually appealing
3. **High DPI** - Capture at 2x, downscale for crispness
4. **Consistent spacing** - Leave 50px padding around windows
5. **Hide taskbar** - Cleaner look for app screenshots

---

## 📁 File Organization

```
aadhaarguard/
└── docs/
    └── screenshots/
        ├── 01-welcome.png
        ├── 02-aadhaar-input.png
        ├── 03-notifications.png
        ├── 04-security-pin.png
        ├── 05-tray-icon.png
        ├── 06-desktop-alert.png
        ├── 07-telegram-alert.png
        ├── 08-encrypted-storage.png
        ├── 09-terminal-check.png
        └── 10-dashboard.png
```

---

## ⚠️ Security Reminder

**NEVER capture or share:**
- Real Aadhaar numbers
- Real OTPs
- Real passwords
- Real phone numbers
- Real email addresses

**Always use fake data for demos:**
- Aadhaar: 1234-5678-9012
- Phone: 9876543210
- Email: demo@example.com
- PAN: ABCDE1234F

---

Ready to capture? Follow this guide and you'll have professional screenshots in 30 minutes!
