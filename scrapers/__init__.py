"""Scraper modules for UIDAI and IT Portal."""

from .base_scraper import BaseScraper
from .uidai_scraper import UIDAIScraper
from .it_portal_scraper import ITPortalScraper

__all__ = ["BaseScraper", "UIDAIScraper", "ITPortalScraper"]
