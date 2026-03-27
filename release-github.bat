@echo off
REM AadhaarGuard GitHub Release Script
REM This script initializes git, creates first commit, and prepares for push

echo ========================================
echo  AadhaarGuard GitHub Release Script
echo ========================================
echo.

REM Check if git is installed
where git >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Git is not installed!
    echo Install git from: https://git-scm.com/download/win
    echo.
    pause
    exit /b 1
)

echo [1/6] Initializing git repository...
git init
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Failed to initialize git
    pause
    exit /b 1
)

echo.
echo [2/6] Adding all files to git...
git add .
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Failed to add files
    pause
    exit /b 1
)

echo.
echo [3/6] Creating first commit...
git commit -m "Initial commit: AadhaarGuard v1.0 - Local identity monitoring agent"
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Failed to commit
    pause
    exit /b 1
)

echo.
echo [4/6] Renaming branch to main...
git branch -M main
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Failed to rename branch
    pause
    exit /b 1
)

echo.
echo ========================================
echo  Git repository initialized successfully!
echo ========================================
echo.
echo Next steps:
echo.
echo 1. Create a new repository on GitHub:
echo    https://github.com/new
echo.
echo 2. Copy your repository URL (e.g., https://github.com/USERNAME/aadhaarguard.git)
echo.
echo 3. Run this command:
echo    git remote add origin YOUR_GITHUB_URL
echo.
echo 4. Push to GitHub:
echo    git push -u origin main
echo.
echo ========================================
echo.
pause
