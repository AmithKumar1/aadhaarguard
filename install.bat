@echo off
REM AadhaarGuard Quick Install Script
REM This script installs all dependencies and sets up the application

echo ========================================
echo  AadhaarGuard Quick Install
echo ========================================
echo.

REM Check if Python is installed
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed!
    echo Install Python 3.10+ from: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo [1/5] Checking Python version...
python --version
echo.

REM Check if Node.js is installed (optional, for WhatsApp)
echo [2/5] Checking for Node.js (optional for WhatsApp alerts)...
where node >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [INFO] Node.js not found - WhatsApp alerts will not work
    echo Install from: https://nodejs.org/
    echo.
) else (
    echo [OK] Node.js found
    echo.
)

echo [3/5] Installing Python dependencies...
pip install -r requirements.txt
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Failed to install Python dependencies
    pause
    exit /b 1
)

echo.
echo [4/5] Installing Playwright browsers...
playwright install chromium
if %ERRORLEVEL% NEQ 0 (
    echo [WARNING] Playwright installation failed - you can run this manually later
    echo Command: playwright install chromium
    echo.
)

echo.
echo [5/5] Installing WhatsApp sidecar dependencies (if Node.js available)...
where node >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    cd sidecar\whatsapp
    npm install
    cd ..\..
    echo [OK] WhatsApp sidecar ready
) else (
    echo [SKIP] Node.js not installed - skipping WhatsApp sidecar
)

echo.
echo ========================================
echo  Installation Complete!
echo ========================================
echo.
echo Quick Start:
echo.
echo 1. Run setup wizard:
echo    python main.py --setup
echo.
echo 2. Launch AadhaarGuard:
echo    python main.py
echo.
echo 3. (Optional) Start WhatsApp sidecar:
echo    cd sidecar\whatsapp
echo    node index.js
echo.
echo Documentation:
echo - README.md - Full documentation
echo - docs/ - Architecture, monetization, launch guides
echo.
echo GitHub: https://github.com/YOUR_USERNAME/aadhaarguard
echo.
echo ========================================
echo.
pause
