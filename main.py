#!/usr/bin/env python
"""
AadhaarGuard - Your silent identity watchdog.

Runs locally. Tells you instantly when Aadhaar or PAN is used.
No cloud. No server. No third party ever sees your Aadhaar.

Usage:
    python main.py          # Launch tray app
    python main.py --setup  # Run setup wizard
    python main.py --check  # Run one check and exit
"""

import sys
import argparse
import time
from pathlib import Path

from core.config import Config
from core.scheduler import start_scheduler, stop_scheduler, run_once
from ui.tray_app import run_tray_app
from ui.setup_wizard import run_setup_wizard


def simple_otp_callback() -> str:
    """
    Simple OTP callback that prompts user in terminal.
    
    In production, this would:
    - Read from Android companion app
    - Integrate with SMS reader
    - Use a local notification with input field
    """
    print("\n" + "=" * 50)
    print("📱 OTP REQUIRED")
    print("=" * 50)
    print("An OTP has been sent to your registered mobile.")
    print("Enter the 6-digit OTP below:")
    print("=" * 50)
    
    try:
        otp = input("\nEnter OTP: ").strip()
        return otp
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled.")
        return ""


def simple_password_callback() -> str:
    """
    Simple password callback for IT Portal.
    """
    print("\n" + "=" * 50)
    print("🔐 PASSWORD REQUIRED")
    print("=" * 50)
    print("Enter your Income Tax portal password:")
    print("=" * 50)
    
    try:
        import getpass
        password = getpass.getpass("\nPassword: ").strip()
        return password
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled.")
        return ""


def cmd_setup():
    """Run setup wizard."""
    print("🚀 Starting AadhaarGuard Setup Wizard...\n")
    
    config = Config()
    
    if config.exists():
        print("⚠️  Configuration already exists!")
        print("To reset, delete ~/.aadhaarguard directory and run again.\n")
        
        response = input("Continue with existing config? (y/N): ").strip().lower()
        if response != 'y':
            print("Setup cancelled.")
            return
    
    run_setup_wizard(config)
    print("\n✅ Setup complete! Run 'python main.py' to start monitoring.\n")


def cmd_check():
    """Run one check cycle and exit."""
    print("🔍 Running one-time identity check...\n")
    
    config = Config()
    
    if not config.exists():
        print("❌ No configuration found. Run 'python main.py --setup' first.\n")
        return
    
    # Prompt for PIN
    pin = input("Enter your PIN: ").strip()
    
    if not config.load(pin):
        print("❌ Invalid PIN.\n")
        return
    
    print(f"✅ Configuration loaded. Checking every {config.check_interval_minutes} minutes...\n")
    
    if not config.aadhaar_number:
        print("❌ Aadhaar number not configured.\n")
        return
    
    # Run check
    try:
        run_once(config, simple_otp_callback, simple_password_callback)
        print("\n✅ Check complete.\n")
    except Exception as e:
        print(f"\n❌ Check failed: {e}\n")


def cmd_run():
    """Launch the tray application with scheduler."""
    print("🚀 Starting AadhaarGuard...\n")
    
    config = Config()
    
    if not config.exists():
        print("❌ No configuration found. Run 'python main.py --setup' first.\n")
        sys.exit(1)
    
    # Prompt for PIN
    pin = input("Enter your PIN: ").strip()
    
    if not config.load(pin):
        print("❌ Invalid PIN.\n")
        sys.exit(1)
    
    print(f"✅ Configuration loaded")
    print(f"📅 Checking every {config.check_interval_minutes} minutes")
    print(f"🔔 Desktop alerts: {'ON' if config.desktop_enabled else 'OFF'}")
    print(f"📱 Telegram alerts: {'ON' if config.telegram_enabled else 'OFF'}")
    print(f"💬 WhatsApp alerts: {'ON' if config.whatsapp_enabled else 'OFF'}")
    print(f"📧 Email alerts: {'ON' if config.email_enabled else 'OFF'}")
    print("\n" + "=" * 50)
    print("AadhaarGuard is now monitoring in the system tray.")
    print("Right-click the tray icon to check now or view dashboard.")
    print("Press Ctrl+C to exit.")
    print("=" * 50 + "\n")
    
    # Start scheduler
    start_scheduler(config, simple_otp_callback, simple_password_callback)
    
    try:
        # Run tray app (blocks until quit)
        run_tray_app(config, simple_otp_callback, simple_password_callback)
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down...")
    finally:
        stop_scheduler()
        print("✅ AadhaarGuard stopped.\n")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="AadhaarGuard - Your silent identity watchdog",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python main.py          # Launch tray app
    python main.py --setup  # Run setup wizard
    python main.py --check  # Run one check and exit
        """,
    )
    
    parser.add_argument(
        "--setup",
        action="store_true",
        help="Run setup wizard",
    )
    
    parser.add_argument(
        "--check",
        action="store_true",
        help="Run one check cycle and exit",
    )
    
    args = parser.parse_args()
    
    if args.setup:
        cmd_setup()
    elif args.check:
        cmd_check()
    else:
        cmd_run()


if __name__ == "__main__":
    main()
