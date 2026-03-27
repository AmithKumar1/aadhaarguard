"""
Background scheduler for periodic authentication checks.

Uses APScheduler to run checks at configurable intervals.
"""

from typing import Optional, Callable
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from core.config import Config
from core.history_store import HistoryStore
from core.fingerprint import find_new_records
from scrapers.uidai_scraper import UIDAIScraper
from scrapers.it_portal_scraper import ITPortalScraper
from notifiers import dispatch_alert


# Global scheduler instance
_scheduler: Optional[BackgroundScheduler] = None
_store = HistoryStore()


def check_aadhaar(
    aadhaar_number: str,
    otp_callback: Callable[[], str],
    config: Config,
):
    """
    Check Aadhaar authentication history and alert on new events.

    Args:
        aadhaar_number: Aadhaar number to check
        otp_callback: Function that returns OTP (blocks until available)
        config: Configuration object
    """
    try:
        scraper = UIDAIScraper(aadhaar_number, otp_callback)
        fresh = scraper.fetch_auth_history()

        if not fresh:
            return

        known = _store.get_known_hashes()
        new_records = find_new_records(fresh, known)

        if new_records:
            for record in new_records:
                record_id = _store.save_record(record)
                if record_id > 0:
                    dispatch_alert(record, config)
    except Exception as e:
        print(f"[Scheduler] UIDAI check failed: {e}")


def check_pan(pan_number: str, password_callback: Callable[[], str], config: Config):
    """
    Check PAN/AIS history and alert on new events.

    Args:
        pan_number: PAN number to check
        password_callback: Function that returns password (blocks until available)
        config: Configuration object
    """
    try:
        scraper = ITPortalScraper(pan_number, password_callback)
        fresh = scraper.fetch_ais_history()

        if not fresh:
            return

        known = _store.get_known_hashes()
        new_records = find_new_records(fresh, known)

        if new_records:
            for record in new_records:
                record_id = _store.save_record(record)
                if record_id > 0:
                    dispatch_alert(record, config)
    except Exception as e:
        print(f"[Scheduler] IT Portal check failed: {e}")


def run_checks(config: Config, otp_callback: Callable[[], str], password_callback: Optional[Callable[[], str]] = None):
    """
    Run all enabled checks.

    Args:
        config: Configuration object
        otp_callback: OTP callback for UIDAI
        password_callback: Password callback for IT Portal (optional)
    """
    if config.uidai_enabled and config.aadhaar_number:
        check_aadhaar(config.aadhaar_number, otp_callback, config)

    if config.it_portal_enabled and config.pan_number and password_callback:
        check_pan(config.pan_number, password_callback, config)


def start_scheduler(
    config: Config,
    otp_callback: Callable[[], str],
    password_callback: Optional[Callable[[], str]] = None,
):
    """
    Start the background scheduler.

    Args:
        config: Configuration object
        otp_callback: OTP callback for UIDAI
        password_callback: Password callback for IT Portal (optional)

    Returns:
        Scheduler instance
    """
    global _scheduler

    if _scheduler is not None:
        return _scheduler

    _scheduler = BackgroundScheduler()

    # Add job for periodic checks
    _scheduler.add_job(
        run_checks,
        trigger=IntervalTrigger(minutes=config.check_interval_minutes),
        args=[config, otp_callback, password_callback],
        id="identity_check",
        replace_existing=True,
    )

    _scheduler.start()
    print(f"[Scheduler] Started - checking every {config.check_interval_minutes} minutes")

    return _scheduler


def stop_scheduler():
    """Stop the background scheduler."""
    global _scheduler

    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None
        print("[Scheduler] Stopped")


def run_once(config: Config, otp_callback: Callable[[], str], password_callback: Optional[Callable[[], str]] = None):
    """
    Run checks once without starting scheduler.

    Args:
        config: Configuration object
        otp_callback: OTP callback for UIDAI
        password_callback: Password callback for IT Portal (optional)
    """
    run_checks(config, otp_callback, password_callback)
