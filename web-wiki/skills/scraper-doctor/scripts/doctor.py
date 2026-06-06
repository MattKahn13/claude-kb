#!/usr/bin/env python3
"""
Scraper Doctor - Diagnose and fix webscraper issues

Usage:
    python doctor.py diagnose <url> [selector]
    python doctor.py fix-headers <url>
    python doctor.py test-selector <url> <selector>
    python doctor.py check-js <url>
    python doctor.py verify <url> <selector> [expected_count]
"""

import sys
import json
import argparse
import time
from typing import Optional

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("Installing dependencies...")
    import subprocess
    subprocess.run([sys.executable, "-m", "pip", "install", "requests", "beautifulsoup4", "lxml"], check=True)
    import requests
    from bs4 import BeautifulSoup

# Browser headers for anti-block
BROWSER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Sec-Ch-Ua": '"Chromium";v="131", "Not(A:Brand";v="24", "Google Chrome";v="131"',
    "Sec-Ch-Ua-Mobile": "?0",
    "Sec-Ch-Ua-Platform": '"Windows"',
    "Upgrade-Insecure-Requests": "1"
}


def fetch_html(url: str) -> tuple:
    """Fetch HTML from URL. Returns (html, status_code, error)."""
    try:
        response = requests.get(url, headers=BROWSER_HEADERS, timeout=30)
        if response.status_code == 200:
            return response.text, 200, None
        return "", response.status_code, f"HTTP {response.status_code}"
    except Exception as e:
        return "", 0, str(e)


def diagnose(url: str, selector: Optional[str] = None) -> dict:
    """Run diagnostic on a URL."""
    results = {"url": url, "status": "unknown", "http_code": None, "issues": []}
    
    print(f"[*] Checking HTTP status for {url}...")
    html, status, error = fetch_html(url)
    results["http_code"] = status
    
    if status == 200:
        results["status"] = "ok"
        results["html_length"] = len(html)
    elif status == 403:
        results["status"] = "blocked"
        results["issues"].append("403 Forbidden - likely bot detection")
        return results
    elif status == 429:
        results["status"] = "rate_limited"
        results["issues"].append("429 Too Many Requests")
        return results
    elif status == 404:
        results["status"] = "not_found"
        results["issues"].append("404 Not Found")
        return results
    elif status >= 500:
        results["status"] = "server_error"
        results["issues"].append(f"Server error {status}")
        return results
    else:
        results["status"] = "error"
        results["issues"].append(f"{status}: {error}")
        return results
    
    # Check JS rendering
    if status == 200:
        try:
            from playwright.sync_api import sync_playwright
            print(f"[*] Checking JavaScript rendering...")
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(url, timeout=30000)
                js_html = page.content()
                browser.close()
                results["needs_js"] = len(js_html) > len(html) * 1.5
                if results["needs_js"]:
                    results["issues"].append("Page requires JavaScript rendering")
        except ImportError:
            results["needs_js"] = "unknown (playwright not installed)"
        except Exception as e:
            pass
    
    # Test selector
    if selector and status == 200:
        print(f"[*] Testing selector: {selector}")
        soup = BeautifulSoup(html, 'lxml')
        elements = soup.select(selector)
        if elements:
            results["selector_works"] = True
            results["match_count"] = len(elements)
            results["examples"] = [el.text.strip()[:80] for el in elements[:3]]
        else:
            results["selector_works"] = False
            results["issues"].append(f"Selector '{selector}' returns no elements")
            results["suggestions"] = suggest_fixes(soup)
    
    return results


def suggest_fixes(soup: BeautifulSoup) -> list:
    """Suggest alternative selectors based on common patterns."""
    suggestions = []
    
    patterns = [
        ('[data-testid]', 'data-testid attributes'),
        ('[data-location-id]', 'PlugShare location IDs'),
        ('[data-id]', 'data-id attributes'),
        ('[class*="location"]', 'location-related elements'),
        ('[class*="station"]', 'station-related elements'),
        ('[ng-click]', 'AngularJS click handlers'),
        ('.gm-style', 'Google Maps container'),
        ('[class*="marker"]', 'map markers'),
        ('[class*="plug"]', 'plug/charger elements'),
    ]
    
    for sel, desc in patterns:
        try:
            elements = soup.select(sel)
            if elements:
                preview = elements[0].text.strip()[:50] if elements else ""
                if not preview:
                    preview = f"<{elements[0].name} {list(elements[0].attrs.keys())[:3]}>"
                suggestions.append({"selector": sel, "count": len(elements), "preview": preview, "note": desc})
        except Exception:
            pass
    
    return suggestions[:5]


def test_selector(url: str, selector: str) -> dict:
    """Test if a selector works."""
    results = {"url": url, "selector": selector, "works": False}
    
    html, status, error = fetch_html(url)
    if status != 200:
        results["error"] = error
        return results
    
    soup = BeautifulSoup(html, 'lxml')
    elements = soup.select(selector)
    
    if elements:
        results["works"] = True
        results["matches"] = len(elements)
        results["examples"] = [el.text.strip()[:80] for el in elements[:5]]
    else:
        # Try partial match fallback
        base = selector.lstrip(".").lstrip("#")
        alt = f'[class*="{base}"]'
        alt_elements = soup.select(alt)
        if alt_elements:
            results["works"] = True
            results["matches"] = len(alt_elements)
            results["fallback"] = alt
            results["examples"] = [e.text.strip()[:80] for e in alt_elements[:5]]
    
    return results


def check_js(url: str) -> dict:
    """Check if page requires JavaScript."""
    results = {"url": url, "requires_js": None, "recommendation": []}
    
    html, status, _ = fetch_html(url)
    if status != 200:
        results["error"] = f"HTTP {status}"
        return results
    
    results["http_length"] = len(html)
    
    if len(html) < 50000:
        results["recommendation"].append("Small HTML suggests JS rendering needed")
    
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, timeout=30000)
            time.sleep(2)
            js_html = page.content()
            browser.close()
            results["js_length"] = len(js_html)
            ratio = len(js_html) / max(len(html), 1)
            results["requires_js"] = ratio > 1.5
            results["expansion_ratio"] = round(ratio, 2)
            if results["requires_js"]:
                results["recommendation"].append("Use Selenium/Playwright for this site")
    except ImportError:
        results["requires_js"] = "unknown (playwright not installed)"
        results["recommendation"].append("pip install playwright && playwright install chromium")
    except Exception as e:
        err = str(e)
        if "Executable doesn't exist" in err:
            results["requires_js"] = "unknown (playwright browsers not installed)"
            results["recommendation"].append("Run: playwright install chromium")
        else:
            results["error"] = err
            results["recommendation"].append("Check browser installation")
    
    return results


def verify(url: str, selector: str, expected: Optional[int] = None) -> dict:
    """Verify data quality."""
    results = {"url": url, "selector": selector, "extracted": 0, "nulls": 0, "quality": "unknown"}
    
    html, status, error = fetch_html(url)
    if status != 200:
        results["error"] = error
        return results
    
    soup = BeautifulSoup(html, 'lxml')
    elements = soup.select(selector)
    
    if elements:
        results["extracted"] = len(elements)
        results["nulls"] = sum(1 for el in elements if not el.text.strip())
        
        null_pct = results["nulls"] / len(elements)
        if null_pct == 1.0:
            results["quality"] = "empty"
        elif null_pct > 0.5:
            results["quality"] = "poor"
        elif expected and len(elements) < expected * 0.5:
            results["quality"] = "incomplete"
        else:
            results["quality"] = "good"
    
    return results


def fix_headers(url: str) -> dict:
    """Test header fixes for 403."""
    results = {"url": url, "fixes_tested": []}
    
    configs = [
        {"name": "full", "headers": BROWSER_HEADERS},
        {"name": "minimal", "headers": {"User-Agent": BROWSER_HEADERS["User-Agent"]}},
    ]
    
    for cfg in configs:
        try:
            r = requests.get(url, headers=cfg["headers"], timeout=15)
            results["fixes_tested"].append({
                "name": cfg["name"],
                "status": r.status_code,
                "success": r.status_code == 200
            })
            if r.status_code == 200:
                results["recommended"] = cfg["name"]
                return results
        except Exception as e:
            results["fixes_tested"].append({"name": cfg["name"], "error": str(e)})
    
    results["recommended"] = None
    return results


def analyze_data_quality(data_file: str) -> dict:
    """Analyze scraped data for quality issues."""
    results = {"file": data_file, "quality": {}}
    
    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        return {"error": f"Could not load file: {e}"}
    
    records = data.get('records', {})
    if isinstance(records, list):
        records = {str(i): r for i, r in enumerate(records)}
    
    results["total_records"] = len(records)
    results["quality"] = {}
    
    fields_to_check = [
        'station_name', 'network', 'address', 'city', 'state', 'zip',
        'latitude', 'longitude', 'connector_types', 'power_level',
        'availability', 'access', 'cost', 'hours', 'amenities', 'checkins',
        'phone', 'website', 'source_url'
    ]
    
    for field in fields_to_check:
        count = sum(1 for r in records.values() if r.get(field))
        pct = 100 * count / len(records) if records else 0
        results["quality"][field] = {"complete": count, "total": len(records), "percent": round(pct, 1)}
    
    results["issues"] = []
    
    for field, q in results["quality"].items():
        if q["percent"] < 50:
            results["issues"].append(f"Field '{field}' only {q['percent']}% complete - likely selector issue")
    
    results["missing_networks"] = sum(1 for r in records.values() if not r.get('network'))
    if results["missing_networks"] > len(records) * 0.5:
        results["issues"].append("Most records missing network - detail page scraping may be needed")
    
    results["quality_score"] = round(sum(q["percent"] for q in results["quality"].values()) / len(results["quality"]), 1)
    
    return results


def diagnose_log(log_file: str) -> dict:
    """Diagnose a scraper log file for known failure patterns.

    Detects:
      - visited_links NameError (variable used before init)
      - Analysis JSON parse failures
      - Station count stagnation (pagination not working)
      - Browser session crashes (InvalidSessionId)
      - Gemini session not started errors
      - Strategy parse returning wrong default fields
    """
    results = {
        "log_file": log_file,
        "issues": [],
        "warnings": [],
        "stats": {},
        "recommendations": [],
    }

    if not os.path.exists(log_file):
        results["issues"].append(f"Log file not found: {log_file}")
        return results

    with open(log_file, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    total_lines = len(lines)
    results["stats"]["total_log_lines"] = total_lines

    # Pattern matching
    counts = {
        "visited_links_error": 0,
        "analysis_failed": 0,
        "strategy_failed": 0,
        "browser_crash": 0,
        "session_not_started": 0,
        "loop_iterations": 0,
        "saved_events": [],       # list of station counts at each save
        "extracted_counts": [],   # list of extracted-per-loop counts
    }

    save_re       = re.compile(r"Saved:\s*(\d+)\s*stations")
    extracted_re  = re.compile(r"Loop\s+\d+:\s+Extracted\s+(\d+),\s+Total:\s+(\d+)/")
    loop_re       = re.compile(r"Loop\s+(\d+):")

    for line in lines:
        if "name 'visited_links' is not defined" in line:
            counts["visited_links_error"] += 1
        if "Analysis failed, retrying" in line or "Analysis parse failed" in line:
            counts["analysis_failed"] += 1
        if "Strategy analysis failed" in line or "Session not started" in line:
            counts["strategy_failed"] += 1
        if "invalid session id" in line.lower() or "session deleted" in line:
            counts["browser_crash"] += 1
        if "Session not started" in line or "call .start()" in line:
            counts["session_not_started"] += 1

        m = loop_re.search(line)
        if m:
            counts["loop_iterations"] = max(counts["loop_iterations"], int(m.group(1)))

        m = save_re.search(line)
        if m:
            counts["saved_events"].append(int(m.group(1)))

        m = extracted_re.search(line)
        if m:
            counts["extracted_counts"].append((int(m.group(1)), int(m.group(2))))

    results["stats"]["counts"] = {k: v for k, v in counts.items()
                                   if not isinstance(v, list)}
    results["stats"]["save_history"] = counts["saved_events"]
    results["stats"]["extraction_history"] = counts["extracted_counts"]

    # ── Issue detection ───────────────────────────────────────────────────────

    if counts["visited_links_error"] > 0:
        results["issues"].append(
            f"visited_links NameError ({counts['visited_links_error']}x): "
            "variable used before initialization -- add `visited_links: set = set()` before the loop"
        )
        results["recommendations"].append(
            "FIX: Initialize `visited_links = set()` at the top of the scrape function, "
            "not inside the loop."
        )

    if counts["analysis_failed"] > 2:
        results["issues"].append(
            f"Repeated analysis failures ({counts['analysis_failed']}x): "
            "Gemini JSON response not being parsed correctly"
        )
        results["recommendations"].append(
            "FIX: Use robust JSON parsing -- strip markdown fences, search for {...} block, "
            "fall back gracefully instead of retrying indefinitely."
        )

    if counts["strategy_failed"] > 0:
        results["issues"].append(
            f"Strategy/session failures ({counts['strategy_failed']}x): "
            "GeminiSession.start() not called before use, or strategy returns wrong default fields"
        )
        results["recommendations"].append(
            "FIX: Call gemini.start() before gemini.prompt(). "
            "Validate that strategy returns EV-specific fields, not ['name','url','description']."
        )

    if counts["browser_crash"] > 0:
        results["issues"].append(
            f"Browser session crashes ({counts['browser_crash']}x): "
            "InvalidSessionId errors -- browser disconnected mid-scrape"
        )
        results["recommendations"].append(
            "FIX: Add browser.is_alive() check before each get(). "
            "Call browser.restart() on InvalidSessionIdException."
        )

    # Stagnation detection: same count for 3+ consecutive saves
    saves = counts["saved_events"]
    if len(saves) >= 3:
        stagnant = all(s == saves[0] for s in saves[-3:])
        if stagnant:
            results["issues"].append(
                f"Station count stagnation: stuck at {saves[-1]} stations for "
                f"{len([s for s in saves if s == saves[-1]])} consecutive saves -- "
                "pagination not working"
            )
            results["recommendations"].append(
                "FIX: PlugShare directory listing only shows ~6 'Top Rated' stations. "
                "Use XHR interception on the map grid view to collect all station IDs, "
                "then visit each /location/{id} detail page. "
                "Or follow region sub-pages (find all /directory/* links on the listing page)."
            )

    # Extraction stagnation: same 'total' for multiple loops
    extractions = counts["extracted_counts"]
    if len(extractions) >= 3:
        totals = [t for _, t in extractions]
        if len(set(totals[-3:])) == 1:
            results["issues"].append(
                f"Extraction stagnation: same total ({totals[-1]}) across {len(totals)} loops -- "
                "same links extracted every iteration, deduplication not advancing"
            )
            results["recommendations"].append(
                "FIX: The listing page only shows 'Top Rated' stations. "
                "After collecting initial links, scroll or navigate to sub-pages before looping."
            )

    if not results["issues"]:
        results["warnings"].append("No major issues detected in log.")

    results["summary"] = {
        "issue_count": len(results["issues"]),
        "loop_iterations_seen": counts["loop_iterations"],
        "max_stations_reached": max(saves) if saves else 0,
        "browser_crashes": counts["browser_crash"],
    }

    return results


def session_health(log_file: str) -> dict:
    """Quick health snapshot: is the scraper making progress?"""
    results = {"log_file": log_file, "healthy": False, "status": "unknown"}

    if not os.path.exists(log_file):
        results["status"] = "log not found"
        return results

    with open(log_file, "r", encoding="utf-8", errors="replace") as f:
        content = f.read()

    last_save = re.findall(r"Saved:\s*(\d+)\s*stations", content)
    last_loop = re.findall(r"Loop\s+(\d+):", content)
    crashes   = content.count("invalid session id")
    errors    = content.count("[ERROR]")
    warnings  = content.count("[WARNING]")

    results["last_station_count"] = int(last_save[-1]) if last_save else 0
    results["last_loop"]          = int(last_loop[-1]) if last_loop else 0
    results["crashes"]            = crashes
    results["errors"]             = errors
    results["warnings"]           = warnings

    if last_save and int(last_save[-1]) > 10 and crashes == 0:
        results["healthy"] = True
        results["status"]  = "running"
    elif crashes > 0:
        results["status"]  = "crashed"
    elif last_save and int(last_save[-1]) == 0:
        results["status"]  = "no_data"
    else:
        results["status"]  = "stalled"

    return results


def main():
    parser = argparse.ArgumentParser(description="Scraper Doctor")
    parser.add_argument("command", choices=[
        "diagnose", "fix-headers", "test-selector", "check-js",
        "verify", "data-quality", "diagnose-log", "session-health",
    ])
    parser.add_argument("url", help="URL, file path, or log file depending on command")
    parser.add_argument("arg2", nargs="?")
    parser.add_argument("arg3", nargs="?", type=int)

    args = parser.parse_args()

    if args.command == "data-quality":
        result = analyze_data_quality(args.url)
    elif args.command == "diagnose-log":
        result = diagnose_log(args.url)
    elif args.command == "session-health":
        result = session_health(args.url)
    else:
        commands = {
            "diagnose":      lambda: diagnose(args.url, args.arg2),
            "fix-headers":   lambda: fix_headers(args.url),
            "test-selector": lambda: test_selector(args.url, args.arg2),
            "check-js":      lambda: check_js(args.url),
            "verify":        lambda: verify(args.url, args.arg2, args.arg3),
        }
        result = commands[args.command]()

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()