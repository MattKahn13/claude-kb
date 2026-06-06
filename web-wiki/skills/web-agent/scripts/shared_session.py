"""
shared_session.py
-----------------
Single undetected-chromedriver instance with per-service cookie persistence.
Designed to be shared across pipeline stages.

Cookies live at ~/.web_agent/cookies/<service>.json with mode 0o600.
Distilled from reference/gemini_tool.py + reference/main.py.

Usage:
    from shared_session import SharedSession

    with SharedSession(chrome_major=145) as s:
        s.load_cookies("google")
        s.driver.get("https://www.google.com")
        # ... do work ...
        s.save_cookies("google")

        s.load_cookies("lovable")
        s.driver.get("https://example.lovable.app")
        # ... do work ...
        s.save_cookies("lovable")
"""
from __future__ import annotations

import json
import os
import stat
from pathlib import Path
from typing import Optional

try:
    import undetected_chromedriver as uc
except ImportError:
    raise SystemExit("pip install undetected-chromedriver")


COOKIE_DIR = Path.home() / ".web_agent" / "cookies"


class SharedSession:
    def __init__(
        self,
        chrome_major: Optional[int] = None,
        headless: bool = False,
        user_data_dir: Optional[str] = None,
    ):
        self.chrome_major = chrome_major or 145
        self.headless = headless
        self.user_data_dir = user_data_dir
        self.driver: Optional[uc.Chrome] = None

    def __enter__(self) -> "SharedSession":
        opts = uc.ChromeOptions()
        opts.add_argument("--start-maximized")
        opts.add_argument("--disable-notifications")
        opts.add_argument("--disable-popup-blocking")
        opts.add_argument("--disable-blink-features=AutomationControlled")
        opts.add_argument("--lang=en-US")
        if self.headless:
            opts.add_argument("--headless=new")
        if self.user_data_dir:
            opts.add_argument(f"--user-data-dir={self.user_data_dir}")
        self.driver = uc.Chrome(options=opts, version_main=self.chrome_major)
        self.driver.set_page_load_timeout(60)
        return self

    def __exit__(self, *exc):
        if self.driver:
            try:
                self.driver.quit()
            except Exception:
                pass
            self.driver = None

    def cookie_path(self, service: str) -> Path:
        COOKIE_DIR.mkdir(parents=True, exist_ok=True)
        return COOKIE_DIR / f"{service}.json"

    def save_cookies(self, service: str) -> None:
        """Save cookies for `service`. Call after each successful stage."""
        assert self.driver is not None
        path = self.cookie_path(service)
        cookies = self.driver.get_cookies()
        path.write_text(json.dumps(cookies, indent=2))
        os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)  # 0o600

    def load_cookies(self, service: str) -> bool:
        """Load cookies for `service`. Returns True if loaded, False if absent.

        IMPORTANT: call AFTER navigating to the target domain at least once.
        Selenium rejects cookies for domains not currently loaded.
        """
        assert self.driver is not None
        path = self.cookie_path(service)
        if not path.exists():
            return False
        try:
            cookies = json.loads(path.read_text())
        except json.JSONDecodeError:
            path.unlink()
            return False
        for c in cookies:
            # Selenium objects to expiry being a float; uc emits it sometimes
            if "expiry" in c and isinstance(c["expiry"], float):
                c["expiry"] = int(c["expiry"])
            try:
                self.driver.add_cookie(c)
            except Exception:
                continue
        return True

    def reset_cookies(self, service: str) -> None:
        """Delete saved cookies for `service`. Use when login is rejected."""
        path = self.cookie_path(service)
        if path.exists():
            path.unlink()
