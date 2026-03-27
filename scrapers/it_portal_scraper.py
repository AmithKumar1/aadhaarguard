"""
Income Tax Portal AIS (Annual Information Statement) Scraper.

Scrapes the Income Tax portal to get PAN-related financial transactions.
Note: This is for educational purposes. Always comply with IT Department terms of service.
"""

import asyncio
from typing import Callable, List, Dict, Optional
from playwright.async_api import TimeoutError as PlaywrightTimeoutError

from .base_scraper import BaseScraper


IT_PORTAL_URL = "https://www.incometax.gov.in/iec/foportal"


class ITPortalScraper(BaseScraper):
    """Scraper for Income Tax AIS (Annual Information Statement)."""

    def __init__(self, pan_number: str, password_callback: Callable[[], str]):
        """
        Initialize IT Portal scraper.

        Args:
            pan_number: 10-character PAN number
            password_callback: Function that returns password (blocks until available)
        """
        super().__init__(password_callback)
        self.pan_number = pan_number.upper().strip()
        self.password_callback = password_callback

    async def fetch_ais_history(self) -> List[Dict]:
        """
        Fetch AIS (Annual Information Statement) from IT portal.

        Returns:
            List of financial transaction records with keys:
            - timestamp: Transaction date
            - auth_type: Transaction type (Interest, Dividend, etc.)
            - aua_name: Source of transaction (Bank name, Company, etc.)
            - status: Always "Reported"
            - source: "IT_PORTAL"
        """
        await self._launch_browser()

        try:
            await self._navigate_to_portal()
            await self._login()
            await self._navigate_to_ais()
            records = await self._parse_ais_transactions()

            return records

        except PlaywrightTimeoutError as e:
            self._log(f"Timeout error: {e}")
            await self._save_screenshot("debug_itportal_timeout.png")
            raise
        except Exception as e:
            self._log(f"Error fetching AIS: {e}")
            await self._save_screenshot("debug_itportal_error.png")
            raise
        finally:
            await self._close_browser()

    async def _navigate_to_portal(self):
        """Navigate to Income Tax portal."""
        if not self.page:
            raise RuntimeError("Browser not initialized")

        self._log("Navigating to Income Tax portal...")
        await self.page.goto(IT_PORTAL_URL, wait_until="domcontentloaded", timeout=60000)

    async def _login(self):
        """Handle login with PAN and password."""
        if not self.page:
            raise RuntimeError("Browser not initialized")

        self._log("Logging in to IT portal...")

        try:
            # Wait for login form
            await self.page.wait_for_selector("input[placeholder*='PAN']", timeout=30000)

            # Enter PAN
            await self.page.fill("input[placeholder*='PAN']", self.pan_number)

            # Click Continue
            await self.page.click("button:has-text('Continue'), button:has-text('Login')")

            # Wait for password field
            await self.page.wait_for_selector("input[type='password']", timeout=10000)

            # Get password from callback
            password = self.password_callback() if self.password_callback else ""

            if not password:
                raise ValueError("Password required")

            # Enter password
            await self.page.fill("input[type='password']", password)

            # Click Login
            await self.page.click("button:has-text('Login'), button:has-text('Continue')")

            # Wait for dashboard
            await self.page.wait_for_selector("text=AIS, text=e-File", timeout=30000)

            self._log("Login successful")

        except Exception as e:
            self._log(f"Login failed: {e}")
            raise

    async def _navigate_to_ais(self):
        """Navigate to AIS section."""
        if not self.page:
            raise RuntimeError("Browser not initialized")

        self._log("Navigating to AIS section...")

        try:
            # Look for AIS link in dashboard
            await self.page.click("text=AIS, text=Annual Information Statement", timeout=10000)

            # Wait for AIS page to load
            await self.page.wait_for_selector("text=Transaction Information", timeout=15000)

        except PlaywrightTimeoutError:
            self._log("Could not find AIS section, trying alternative navigation...")
            # Alternative: try to find via menu
            try:
                await self.page.click("text=Services")
                await self.page.click("text=AIS")
                await self.page.wait_for_selector("text=Transaction Information", timeout=15000)
            except Exception:
                raise RuntimeError("Could not navigate to AIS section")

    async def _parse_ais_transactions(self) -> List[Dict]:
        """
        Parse AIS transactions from table.

        Returns:
            List of transaction records
        """
        if not self.page:
            raise RuntimeError("Browser not initialized")

        self._log("Parsing AIS transactions...")

        records = []

        try:
            # Find transaction table
            rows = await self.page.query_selector_all("table tbody tr")

            if not rows:
                # Try alternative selector
                rows = await self.page.query_selector_all("div.transaction-row, tr")

            self._log(f"Found {len(rows)} transactions")

            for row in rows:
                cols = await row.query_selector_all("td, div.transaction-cell")

                if len(cols) >= 4:
                    record = {
                        "timestamp": await self._get_element_text(cols[0]),
                        "auth_type": await self._get_element_text(cols[1]),
                        "aua_name": await self._get_element_text(cols[2]),
                        "status": "Reported",
                        "source": "IT_PORTAL",
                    }
                    records.append(record)

        except Exception as e:
            self._log(f"Error parsing AIS transactions: {e}")
            await self._save_screenshot("debug_ais_parse.png")

        return records

    async def _get_element_text(self, element) -> str:
        """Safely get text from element."""
        try:
            return await element.inner_text()
        except Exception:
            return ""

    def fetch_ais_history_sync(self) -> List[Dict]:
        """
        Synchronous wrapper for fetch_ais_history.

        Returns:
            List of transaction records
        """
        return asyncio.run(self.fetch_ais_history())
