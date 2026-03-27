"""
UIDAI Aadhaar Authentication History Scraper.

Scrapes the official UIDAI portal to get authentication history.
Note: This is for educational purposes. Always comply with UIDAI terms of service.
"""

import asyncio
from typing import Callable, List, Dict, Optional
from playwright.async_api import TimeoutError as PlaywrightTimeoutError

from .base_scraper import BaseScraper


UIDAI_URL = "https://myaadhaar.uidai.gov.in/check-aadhaar-authentication-history"


class UIDAIScraper(BaseScraper):
    """Scraper for UIDAI authentication history."""

    def __init__(self, aadhaar_number: str, otp_callback: Callable[[], str]):
        """
        Initialize UIDAI scraper.

        Args:
            aadhaar_number: 12-digit Aadhaar number
            otp_callback: Function that returns OTP (blocks until available)
        """
        super().__init__(otp_callback)
        self.aadhaar_number = aadhaar_number

    async def fetch_auth_history(self) -> List[Dict]:
        """
        Fetch authentication history from UIDAI portal.

        Returns:
            List of authentication records with keys:
            - timestamp: When authentication occurred
            - auth_type: Type of authentication (OTP/Biometric)
            - aua_name: Name of the agency that used Aadhaar
            - status: Success/Failure status
            - source: Always "UIDAI"
        """
        await self._launch_browser()

        try:
            await self._navigate_to_auth_page()
            await self._enter_aadhaar()
            await self._handle_otp()
            await self._wait_for_results()
            records = await self._parse_history()

            return records

        except PlaywrightTimeoutError as e:
            self._log(f"Timeout error: {e}")
            await self._save_screenshot("debug_uidai_timeout.png")
            raise
        except Exception as e:
            self._log(f"Error fetching history: {e}")
            await self._save_screenshot("debug_uidai_error.png")
            raise
        finally:
            await self._close_browser()

    async def _navigate_to_auth_page(self):
        """Navigate to UIDAI authentication history page."""
        if not self.page:
            raise RuntimeError("Browser not initialized")

        self._log("Navigating to UIDAI auth history page...")
        await self.page.goto(UIDAI_URL, wait_until="domcontentloaded")

    async def _enter_aadhaar(self):
        """Enter Aadhaar number in the form."""
        if not self.page:
            raise RuntimeError("Browser not initialized")

        self._log("Entering Aadhaar number...")

        # Wait for Aadhaar input field
        await self._wait_and_type(
            "input[placeholder*='Aadhaar']",
            self.aadhaar_number,
            timeout=30000,
        )

        # Click Send OTP button
        await self._wait_and_click("button:has-text('Send OTP'), button:has-text('Send Otp')", timeout=10000)
        self._log("OTP sent successfully")

    async def _handle_otp(self):
        """Handle OTP input."""
        if not self.page:
            raise RuntimeError("Browser not initialized")

        self._log("Waiting for OTP input field...")

        # Wait for OTP field to appear
        try:
            await self._wait_and_type(
                "input[placeholder*='OTP']",
                "",  # Just check existence
                timeout=30000,
            )
        except Exception:
            # Try alternative selector
            await self.page.wait_for_selector(
                "input[type='text'][maxlength='6']",
                timeout=30000,
            )

        self._log("OTP field found, requesting OTP from callback...")

        # Get OTP from callback (blocks until user provides)
        otp = self.otp_callback() if self.otp_callback else ""

        if not otp or len(str(otp)) != 6:
            raise ValueError("Invalid OTP provided")

        self._log("Entering OTP...")
        await self._wait_and_type("input[placeholder*='OTP']", str(otp))

        # Click Login/Submit button
        await self._wait_and_click(
            "button:has-text('Login'), button:has-text('Submit'), button:has-text('Proceed')",
            timeout=10000,
        )
        self._log("OTP submitted")

    async def _wait_for_results(self):
        """Wait for authentication history table to load."""
        if not self.page:
            raise RuntimeError("Browser not initialized")

        self._log("Waiting for history table...")

        # Wait for table or error message
        try:
            await self.page.wait_for_selector(
                "table.auth-history-table, table",
                timeout=15000,
            )
        except PlaywrightTimeoutError:
            # Check if there's an error message
            error = await self.page.query_selector(".error, .alert-danger")
            if error:
                error_text = await error.inner_text()
                raise RuntimeError(f"UIDAI error: {error_text}")
            raise

    async def _parse_history(self) -> List[Dict]:
        """
        Parse authentication history from table.

        Returns:
            List of authentication records
        """
        if not self.page:
            raise RuntimeError("Browser not initialized")

        self._log("Parsing authentication history...")

        records = []

        # Try to find table rows
        try:
            rows = await self.page.query_selector_all("table tbody tr")

            if not rows:
                # Try alternative selector
                rows = await self.page.query_selector_all("table tr")

            self._log(f"Found {len(rows)} rows in history table")

            for row in rows:
                cols = await row.query_selector_all("td")

                if len(cols) >= 4:
                    record = {
                        "timestamp": await self._get_element_text(cols[0]),
                        "auth_type": await self._get_element_text(cols[1]),
                        "aua_name": await self._get_element_text(cols[2]),
                        "status": await self._get_element_text(cols[3]),
                        "source": "UIDAI",
                    }
                    records.append(record)

        except Exception as e:
            self._log(f"Error parsing table: {e}")
            # Save screenshot for debugging
            await self._save_screenshot("debug_uidai_parse.png")

        return records

    async def _get_element_text(self, element) -> str:
        """Safely get text from element."""
        try:
            return await element.inner_text()
        except Exception:
            return ""

    def fetch_auth_history_sync(self) -> List[Dict]:
        """
        Synchronous wrapper for fetch_auth_history.

        Returns:
            List of authentication records
        """
        return asyncio.run(self.fetch_auth_history())
