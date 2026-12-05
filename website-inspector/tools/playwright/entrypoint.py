#!/usr/bin/env python3
"""Passive: load page in a headless browser, capture screenshot, console and network logs."""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

TARGET = sys.argv[1] if len(sys.argv) > 1 else sys.exit("usage: entrypoint.py <url>")
OUT_DIR = Path("/data")

console_logs = []
requests_log = []

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.on("console", lambda msg: console_logs.append({"type": msg.type, "text": msg.text}))
    page.on("request", lambda req: requests_log.append({"method": req.method, "url": req.url}))

    response = page.goto(TARGET, wait_until="networkidle", timeout=30000)
    page.screenshot(path=str(OUT_DIR / "screenshot.png"), full_page=True)
    title = page.title()
    status = response.status if response else None
    browser.close()

result = {
    "target": TARGET,
    "title": title,
    "status": status,
    "console_messages": console_logs,
    "requests": requests_log,
}
(OUT_DIR / "playwright.json").write_text(json.dumps(result, indent=2))
print(json.dumps(result, indent=2))
