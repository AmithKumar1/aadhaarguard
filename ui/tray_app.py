"""
System tray application.

Uses pystray to create a system tray icon with menu:
- Check Now
- Dashboard
- Settings
- Quit
"""

import sys
import threading
from typing import Optional, Callable
from pathlib import Path

import pystray
from pystray import Icon, MenuItem, Menu

from PIL import Image, ImageDraw

from core.config import Config
from core.scheduler import run_once


def create_icon_image() -> Image.Image:
    """Create tray icon image programmatically."""
    # Create 48x48 icon
    size = (48, 48)
    image = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    # Draw shield shape
    draw.ellipse([4, 4, 44, 44], fill=(41, 98, 255, 255))  # Blue circle
    draw.polygon(
        [(24, 8), (36, 20), (24, 40), (12, 20)],
        fill=(255, 255, 255, 255),
    )  # White shield

    return image


class TrayApp:
    """System tray application for AadhaarGuard."""

    def __init__(
        self,
        config: Config,
        otp_callback: Callable[[], str],
        password_callback: Optional[Callable[[], str]] = None,
    ):
        """
        Initialize tray app.

        Args:
            config: Configuration object
            otp_callback: OTP callback for UIDAI
            password_callback: Password callback for IT Portal (optional)
        """
        self.config = config
        self.otp_callback = otp_callback
        self.password_callback = password_callback
        self.icon: Optional[Icon] = None
        self._running = True

    def _on_check_now(self, icon: Icon, item: MenuItem):
        """Handle 'Check Now' menu click."""
        icon.remove_menu()
        icon.title = "AadhaarGuard - Checking..."

        def check():
            try:
                run_once(self.config, self.otp_callback, self.password_callback)
                icon.title = "AadhaarGuard - Check complete"
            except Exception as e:
                icon.title = f"AadhaarGuard - Error: {e}"
            finally:
                icon.setup_menu(self._create_menu())

        thread = threading.Thread(target=check, daemon=True)
        thread.start()

    def _on_dashboard(self, icon: Icon, item: MenuItem):
        """Handle 'Dashboard' menu click."""
        from core.history_store import HistoryStore

        store = HistoryStore()
        records = store.get_all_records(limit=10)

        if not records:
            message = "No authentication events recorded yet."
        else:
            message = "Recent Activity:\n\n"
            for i, record in enumerate(records, 1):
                message += (
                    f"{i}. {record['timestamp']}\n"
                    f"   {record['aua_name']}\n"
                    f"   {record['auth_type']} - {record['status']}\n\n"
                )

        # Show notification
        icon.notify(message, "AadhaarGuard Dashboard")

    def _on_settings(self, icon: Icon, item: MenuItem):
        """Handle 'Settings' menu click."""
        message = (
            f"Current Settings:\n\n"
            f"Check Interval: {self.config.check_interval_minutes} minutes\n"
            f"UIDAI Monitoring: {'Enabled' if self.config.uidai_enabled else 'Disabled'}\n"
            f"IT Portal Monitoring: {'Enabled' if self.config.it_portal_enabled else 'Disabled'}\n"
            f"Desktop Alerts: {'Enabled' if self.config.desktop_enabled else 'Disabled'}\n"
            f"Telegram Alerts: {'Enabled' if self.config.telegram_enabled else 'Disabled'}\n"
            f"WhatsApp Alerts: {'Enabled' if self.config.whatsapp_enabled else 'Disabled'}\n"
            f"Email Alerts: {'Enabled' if self.config.email_enabled else 'Disabled'}"
        )

        icon.notify(message, "AadhaarGuard Settings")

    def _on_quit(self, icon: Icon, item: MenuItem):
        """Handle 'Quit' menu click."""
        self._running = False
        icon.stop()

    def _create_menu(self) -> Menu:
        """Create tray menu."""
        return Menu(
            MenuItem("Check Now", self._on_check_now, default=True),
            MenuItem("Dashboard", self._on_dashboard),
            MenuItem("Settings", self._on_settings),
            MenuItem("Quit", self._on_quit),
        )

    def _on_setup(self, icon: Icon, item: MenuItem):
        """Handle setup callback."""
        pass

    def run(self):
        """Run the tray application."""
        icon = Icon(
            "AadhaarGuard",
            create_icon_image(),
            "AadhaarGuard - Identity Monitor",
            self._create_menu(),
        )

        self.icon = icon
        icon.run()

    def stop(self):
        """Stop the tray application."""
        if self.icon:
            self.icon.stop()


def run_tray_app(
    config: Config,
    otp_callback: Callable[[], str],
    password_callback: Optional[Callable[[], str]] = None,
):
    """
    Run the system tray application.

    Args:
        config: Configuration object
        otp_callback: OTP callback for UIDAI
        password_callback: Password callback for IT Portal (optional)
    """
    app = TrayApp(config, otp_callback, password_callback)
    app.run()
