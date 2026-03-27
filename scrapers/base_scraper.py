"""
Base scraper with common Playwright browser management.

Provides headless Chromium session management with proper
user-agent and error handling.
"""

import asyncio
from typing import Optional, Callable
from playwright.async_api import async_playwright, Browser, BrowserContext, Page


class BaseScraper:
    """Base class for all scrapers with browser management."""

    HEADLESS = True
    USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )

    def __init__(self, otp_callback: Optional[Callable[[], str]] = None):
        """
        Initialize base scraper.

        Args:
            otp_callback: Optional callback to get OTP
        """
        self.otp_callback = otp_callback
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None

    async def _launch_browser(self):
        """Launch headless Chromium browser."""
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(
            headless=self.HEADLESS,
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--disable-accelerated-2d-canvas",
                "--disable-gpu",
            ],
        )

        self.context = await self.browser.new_context(
            user_agent=self.USER_AGENT,
            viewport={"width": 1920, "height": 1080},
        )

        self.page = await self.context.new_page()

    async def _close_browser(self):
        """Close browser and cleanup."""
        if self.page:
            await self.page.close()
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()

    async def _save_screenshot(self, path: str):
        """Save screenshot for debugging."""
        if self.page:
            await self.page.screenshot(path=path)

    async def _wait_and_type(self, selector: str, text: str, timeout: int = 30000):
        """
        Wait for element and type text.

        Args:
            selector: CSS selector
            text: Text to type
            timeout: Timeout in milliseconds
        """
        if not self.page:
            raise RuntimeError("Browser not initialized")

        await self.page.wait_for_selector(selector, timeout=timeout)
        await self.page.fill(selector, text)

    async def _wait_and_click(self, selector: str, timeout: int = 30000):
        """
        Wait for element and click.

        Args:
            selector: CSS selector
            timeout: Timeout in milliseconds
        """
        if not self.page:
            raise RuntimeError("Browser not initialized")

        await self.page.wait_for_selector(selector, timeout=timeout)
        await self.page.click(selector)

    async def _get_text(self, selector: str) -> str:
        """
        Get text content of element.

        Args:
            selector: CSS selector

        Returns:
            Text content
        """
        if not self.page:
            raise RuntimeError("Browser not initialized")

        element = await self.page.query_selector(selector)
        if not element:
            return ""
        return await element.inner_text()

    def _log(self, message: str):
        """Log message for debugging."""
        print(f"[Scraper] {message}")
