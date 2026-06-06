"""
web_app_interact.py
-------------------
Primitives for driving web apps (Lovable, controlled-input UIs, file upload).
Distilled from reference/mockup_uploader.py.

Patterns:
  - upload_file: send a file via a hidden <input type="file">
  - set_controlled_value: set a React/Vue-controlled input and fire onChange
  - wait_for_completion: wait on URL change OR selector OR network-idle, not a fixed sleep
"""
from __future__ import annotations

import os
import time
from typing import Callable, Optional

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def upload_file(driver, file_path: str, input_selector: str = 'input[type="file"]', timeout: int = 20) -> None:
    """Send a file via a hidden file input.

    Do NOT click the visible upload button -- that opens the native dialog,
    which Selenium can't drive. The hidden <input> is the right target.
    """
    abs_path = os.path.abspath(file_path)
    if not os.path.isfile(abs_path):
        raise FileNotFoundError(abs_path)
    WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, input_selector))
    )
    file_input = driver.find_element(By.CSS_SELECTOR, input_selector)
    file_input.send_keys(abs_path)


def set_controlled_value(driver, selector: str, value: str) -> None:
    """Set an input value AND fire 'input' + 'change' events.

    React/Vue/Svelte controlled inputs ignore native .value writes because
    their state mirror is unchanged. Firing the events via dispatchEvent
    triggers the framework's reconciliation.
    """
    js = """
    const el = document.querySelector(arguments[0]);
    if (!el) throw new Error('Element not found: ' + arguments[0]);
    const setter = Object.getOwnPropertyDescriptor(
        window.HTMLInputElement.prototype, 'value'
    ).set;
    setter.call(el, arguments[1]);
    el.dispatchEvent(new Event('input', { bubbles: true }));
    el.dispatchEvent(new Event('change', { bubbles: true }));
    """
    driver.execute_script(js, selector, value)


def wait_for_completion(
    driver,
    start_url: str,
    success_selector: Optional[str] = None,
    timeout: int = 60,
    poll: float = 0.5,
) -> str:
    """Wait until the page navigates OR a success selector appears.

    Returns 'navigated' or 'selector'. Raises TimeoutError on timeout.

    A fixed sleep is the wrong tool here. Pick the actual completion signal
    of the app you're driving: URL change, an element appearing, or both.
    """
    deadline = time.time() + timeout
    while time.time() < deadline:
        if driver.current_url != start_url:
            return "navigated"
        if success_selector:
            els = driver.find_elements(By.CSS_SELECTOR, success_selector)
            if els:
                return "selector"
        time.sleep(poll)
    raise TimeoutError(
        f"Web app did not signal completion within {timeout}s. "
        f"URL still {driver.current_url}; selector {success_selector!r} not found."
    )


def wait_until(driver, predicate: Callable, timeout: int = 30, poll: float = 0.5):
    """Generic wait. predicate receives driver and returns truthy on success."""
    return WebDriverWait(driver, timeout, poll_frequency=poll).until(lambda d: predicate(d))
