# Demo GIF Recording Script

Follow these exact steps to record a professional demo GIF for your README.

---

## 🎬 What to Record (2-minute sequence)

### Scene 1: Installation (15 seconds)
**Show:** Terminal running setup commands

```bash
# Open PowerShell/CMD and run:
cd C:\Users\amith\cursor-amith\aadhaarguard
pip install -r requirements.txt
python main.py --setup
```

**What viewer sees:** Dependencies installing, setup wizard launching

---

### Scene 2: Setup Wizard (30 seconds)
**Show:** Going through the 5-step wizard

1. **Welcome screen** → Click "Next"
2. **Aadhaar entry** → Type fake number (1234-5678-9012 for demo)
3. **Notifications** → Check Telegram + Desktop
4. **Security PIN** → Enter "1234" twice
5. **Complete** → Show success message

**Tip:** Use fake data for the demo — never show real Aadhaar!

---

### Scene 3: System Tray (15 seconds)
**Show:** App running in system tray

1. Click tray icon → Show menu (Check Now, Dashboard, Settings, Quit)
2. Click "Check Now"
3. Show terminal output: "Checking UIDAI authentication history..."

---

### Scene 4: Alert Notification (20 seconds)
**Show:** Desktop toast notification appearing

**What to capture:**
- Windows toast notification popping up
- Title: "🚨 AadhaarGuard Alert"
- Message: "UIDAI authenticated by Test Bank"

**Optional:** Show Telegram message on phone (if configured)

---

### Scene 5: Dashboard (20 seconds)
**Show:** History view

1. Right-click tray → Dashboard
2. Show table with recent auth events
3. Highlight: Timestamp, Bank name, Auth type, Status

---

### Scene 6: Code/Security (20 seconds)
**Show:** Encrypted files in `~/.aadhaarguard/`

```bash
# Show that data is encrypted:
dir C:\Users\%USERNAME%\.aadhaarguard

# Show config.enc (unreadable without PIN)
type config.enc  # Shows garbage text
```

**Text overlay:** "All data encrypted with AES-256. Zero cloud storage."

---

## 🎥 Recording Tools

### Windows (Free)
- **ShareX** (recommended) - Download: https://getsharex.com/
- **ScreenToGif** - Download: https://www.screentogif.com/
- **OBS Studio** (for video) - Download: https://obsproject.com/

### Settings for ShareX
```
Output: GIF
FPS: 15 (smooth enough, smaller file)
Quality: 80
Max width: 1280px (keeps file small)
Cursor: Show clicks
```

---

## ✂️ Editing the GIF

### Option 1: Ezgif (Online, Free)
1. Go to https://ezgif.com/
2. Upload your recording
3. Crop to focus area
4. Add text captions
5. Optimize for GitHub (max 5MB)

### Option 2: ScreenToGif (Desktop)
1. Open recording in editor
2. Delete unnecessary frames
3. Add title cards
4. Export as GIF

---

## 📝 Caption Template

Add these text overlays during the GIF:

```
[0:00-0:15] "Install in 30 seconds"
[0:15-0:45] "One-time setup - 2 minutes"
[0:45-1:00] "Runs silently in system tray"
[1:00-1:20] "Detects new Aadhaar usage"
[1:20-1:40] "Instant WhatsApp/Telegram alerts"
[1:40-2:00] "100% local. Zero cloud. Ever."
```

---

## 🎨 Final GIF Specs for GitHub

| Spec | Value |
|------|-------|
| Max file size | 5MB (GitHub limit) |
| Width | 1280px max |
| FPS | 12-15 |
| Duration | Under 2 minutes |
| Format | GIF (optimized) |

---

## 🚀 After Recording

1. Name the file: `demo.gif`
2. Place in repo root: `aadhaarguard/demo.gif`
3. GitHub will auto-render it in README

**Pro tip:** Also create a 30-second vertical version for Twitter/Instagram Reels!

---

## 📱 Social Media Clips

Record these bonus clips:

### Clip 1: "Problem" (15 sec)
Text overlay:
- "Someone used your Aadhaar without permission"
- "You found out 6 months later"
- "Too late."

### Clip 2: "Solution" (15 sec)
Text overlay:
- "AadhaarGuard alerts you in REAL-TIME"
- "WhatsApp message the moment it happens"
- "Free. Open source. 100% local."

### Clip 3: "Demo" (30 sec)
Fast-forward of the full demo with upbeat music

**Post to:** Instagram Reels, YouTube Shorts, Twitter Video, LinkedIn

---

## Example GIF Structure

```
┌──────────────────────────────────────┐
│  [Terminal]                          │
│  > pip install -r requirements.txt   │
│  Installing... ✓                     │
└──────────────────────────────────────┘
              ↓
┌──────────────────────────────────────┐
│  [Setup Wizard]                      │
│  Enter Aadhaar: **** **** 9012       │
│  Next →                              │
└──────────────────────────────────────┘
              ↓
┌──────────────────────────────────────┐
│  [System Tray]                       │
│  🛡️ Check Now                        │
│     Dashboard                        │
│     Settings                         │
│     Quit                             │
└──────────────────────────────────────┘
              ↓
┌──────────────────────────────────────┐
│  [Desktop Alert]                     │
│  🚨 AadhaarGuard Alert               │
│  UIDAI authenticated by Jio Platforms│
└──────────────────────────────────────┘
```

---

## Music Suggestions (For Video Version)

- **YouTube Audio Library** (free, no copyright)
- **Bensound** (free with attribution)
- **NCS** (NoCopyrightSounds on YouTube)

**Mood:** Upbeat, tech, trustworthy

---

Ready to record? Follow this script and you'll have a professional demo in under 1 hour!
