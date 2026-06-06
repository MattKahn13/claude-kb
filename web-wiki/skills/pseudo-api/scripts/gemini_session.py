#!/usr/bin/env python3
"""
GeminiSession - Context-managed Gemini browser automation.

Usage:
    python gemini_session.py --interactive
    python gemini_session.py "Your prompt here"
    python gemini_session.py --batch prompts.txt --output results.json
"""

import argparse
import json
import os
import random
import sys
import tempfile
import time
import traceback
from pathlib import Path
from typing import Optional

try:
    import undetected_chromedriver as uc
except ImportError:
    print("Install: pip install undetected-chromedriver selenium pyperclip")
    sys.exit(1)

try:
    import pyperclip
except ImportError:
    pyperclip = None

GEMINI_URL = "https://gemini.google.com/app"
DEFAULT_COOKIE_FILE = os.path.join(os.path.expanduser("~"), ".gemini_cookies.json")
RESPONSE_TIMEOUT = 300
BETWEEN_PROMPTS_MIN = 3.0
BETWEEN_PROMPTS_MAX = 6.0

JS_FIND_INPUT = """
var ariaHints = ['prompt', 'message', 'ask', 'enter a prompt', 'talk to gemini'];
var allEditable = document.querySelectorAll('[contenteditable="true"], textarea, input[type="text"]');
for (var i = 0; i < allEditable.length; i++) {
    var el = allEditable[i];
    if (el.offsetWidth < 50 || el.offsetHeight < 15) continue;
    var label = ((el.getAttribute('aria-label') || '') + (el.getAttribute('placeholder') || '')).toLowerCase();
    for (var j = 0; j < ariaHints.length; j++) {
        if (label.indexOf(ariaHints[j]) !== -1) return el;
    }
}
var ceAll = document.querySelectorAll('[contenteditable="true"]');
var best = null, bestArea = 0;
for (var i = 0; i < ceAll.length; i++) {
    var el = ceAll[i];
    var rect = el.getBoundingClientRect();
    if (rect.width < 50 || rect.height < 15) continue;
    var score = rect.width * rect.height + rect.top * 2;
    if (score > bestArea) { bestArea = score; best = el; }
}
return best || document.querySelector('textarea');
"""

JS_FIND_SEND_BUTTON = """
var buttons = document.querySelectorAll('button');
var inputEl = arguments[0];
var best = null, bestScore = -1;
for (var i = 0; i < buttons.length; i++) {
    var btn = buttons[i];
    if (btn.offsetWidth < 10 || btn.disabled) continue;
    var text = ((btn.textContent || '') + (btn.getAttribute('aria-label') || '')).toLowerCase();
    var score = 0;
    if (text.indexOf('send') !== -1) score += 100;
    if (btn.querySelector('svg')) score += 30;
    if (inputEl) {
        var dist = Math.hypot(btn.getBoundingClientRect().left - inputEl.getBoundingClientRect().right,
                              btn.getBoundingClientRect().top - inputEl.getBoundingClientRect().top);
        if (dist < 200) score += 40;
    }
    if (score > bestScore) { bestScore = score; best = btn; }
}
return best;
"""

JS_COUNT_RESPONSES = """
var strategies = [
    function() { return document.querySelectorAll('model-response').length; },
    function() { return document.querySelectorAll('[class*="response"]').length; },
    function() { return document.querySelectorAll('.markdown, [class*="markdown"]').length; }
];
var maxCount = 0;
for (var i = 0; i < strategies.length; i++) {
    try { var c = strategies[i](); if (c > maxCount) maxCount = c; } catch(e) {}
}
return maxCount;
"""

JS_EXTRACT_RESPONSE = """
var candidates = document.querySelectorAll('model-response, message-content, [class*="response"], .markdown');
var best = '', bestLen = 0;
for (var i = 0; i < candidates.length; i++) {
    var el = candidates[i];
    var t = (el.innerText || el.textContent || '').trim();
    if (t.length > bestLen && t.length < 100000) { bestLen = t.length; best = t; }
}
return best;
"""

JS_IS_COMPLETE = """
var mdBlocks = document.querySelectorAll('.markdown, [class*="markdown"]');
if (mdBlocks.length) {
    var last = mdBlocks[mdBlocks.length - 1];
    if (last.getAttribute('aria-busy') === 'false') return true;
}
var actionBtns = last.querySelectorAll('button[aria-label*="copy" i], button[aria-label*="share" i]');
if (actionBtns.length > 0) return true;
return false;
"""


def init_driver(headless=False, profile_dir=None):
    ephemeral = profile_dir is None
    profile = profile_dir or tempfile.mkdtemp(prefix="gemini_")
    os.makedirs(profile, exist_ok=True)
    
    options = uc.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    options.add_argument(f"--user-data-dir={profile}")
    # Selenium 4.x rejects empty-string args with ValueError: "argument
    # can not be null". The old `options.add_argument("--headless=new" if
    # headless else "")` blew up in non-headless mode, which silently
    # prevented Gemini from initializing for every caller using the
    # default interactive path. Branch explicitly so the non-headless
    # branch adds no argument at all.
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--disable-sync")
    options.add_argument("--no-first-run")
    
    driver = uc.Chrome(options=options)
    driver.set_page_load_timeout(30)
    driver._ephemeral_profile = profile if ephemeral else None
    return driver


def save_cookies(driver, path):
    cookies = driver.get_cookies()
    relevant = [c for c in cookies if ".google.com" in c.get("domain", "")]
    Path(path).write_text(json.dumps(relevant, indent=2, default=str), encoding="utf-8")


def load_cookies(driver, path):
    if not Path(path).exists():
        return False
    try:
        cookies = json.loads(Path(path).read_text(encoding="utf-8"))
        driver.get("https://gemini.google.com/")
        time.sleep(1)
        loaded = 0
        for c in cookies:
            c.pop("sameSite", None)
            try:
                driver.add_cookie(c)
                loaded += 1
            except:
                pass
        return loaded > 0
    except:
        return False


def find_input(driver):
    try:
        return driver.execute_script(JS_FIND_INPUT)
    except:
        return None


def find_send_button(driver, input_el):
    try:
        return driver.execute_script(JS_FIND_SEND_BUTTON, input_el)
    except:
        return None


def send_prompt(driver, prompt):
    baseline = driver.execute_script(JS_COUNT_RESPONSES) or 0
    input_el = find_input(driver)
    if not input_el:
        return ""
    
    input_el.click()
    time.sleep(0.3)
    input_el.send_keys("")
    
    if pyperclip:
        try:
            saved = pyperclip.paste()
            pyperclip.copy(prompt)
            input_el.send_keys("\x16")
            time.sleep(0.5)
        finally:
            if saved:
                try:
                    pyperclip.copy(saved)
                except:
                    pass
    else:
        input_el.send_keys(prompt)
    
    time.sleep(0.3)
    send_btn = find_send_button(driver, input_el)
    if send_btn:
        send_btn.click()
    else:
        input_el.send_keys("\n")
    
    return wait_for_response(driver, baseline)


def wait_for_response(driver, baseline, timeout=RESPONSE_TIMEOUT):
    deadline = time.time() + timeout
    
    while time.time() < deadline:
        try:
            count = driver.execute_script(JS_COUNT_RESPONSES) or 0
            if count > baseline:
                time.sleep(6)
                text = driver.execute_script(JS_EXTRACT_RESPONSE)
                if text and len(text) > 20:
                    return text
        except:
            pass
        time.sleep(0.5)
    return ""


class GeminiSession:
    def __init__(self, cookie_file=DEFAULT_COOKIE_FILE, headless=False):
        self.cookie_file = cookie_file
        self.headless = headless
        self._driver = None
    
    def __enter__(self):
        self._driver = init_driver(headless=self.headless)
        if not load_cookies(self._driver, self.cookie_file):
            print("Please log in in the browser...")
            input("Press Enter after login...")
        save_cookies(self._driver, self.cookie_file)
        return self
    
    def __exit__(self, *args):
        if self._driver:
            self._driver.quit()
    
    def prompt(self, text):
        self._driver.get(GEMINI_URL)
        time.sleep(2)
        return send_prompt(self._driver, text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("prompt", nargs="?", help="Prompt to send")
    parser.add_argument("--interactive", action="store_true")
    parser.add_argument("--batch", help="File with prompts (one per line)")
    parser.add_argument("--output", default="results.json")
    parser.add_argument("--headless", action="store_true")
    args = parser.parse_args()
    
    if args.interactive:
        with GeminiSession(headless=args.headless) as g:
            print("Gemini ready. Type prompts. /quit to exit.")
            while True:
                try:
                    prompt = input("gemini> ").strip()
                    if prompt.lower() in ("/quit", "/exit"):
                        break
                    if prompt:
                        print(g.prompt(prompt))
                except (EOFError, KeyboardInterrupt):
                    break
    
    elif args.batch:
        prompts = [l.strip() for l in open(args.batch) if l.strip()]
        results = []
        with GeminiSession(headless=args.headless) as g:
            for i, p in enumerate(prompts):
                print(f"[{i+1}/{len(prompts)}] {p[:50]}...")
                results.append({"prompt": p, "response": g.prompt(p)})
                time.sleep(random.uniform(BETWEEN_PROMPTS_MIN, BETWEEN_PROMPTS_MAX))
        json.dump(results, open(args.output, "w"), indent=2)
        print(f"Results saved to {args.output}")
    
    elif args.prompt:
        with GeminiSession(headless=args.headless) as g:
            print(g.prompt(args.prompt))
    
    else:
        parser.print_help()
