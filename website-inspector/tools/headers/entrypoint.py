#!/usr/bin/env python
"""Passive: fetch HTTP response headers and basic security header analysis."""
import json
import sys
from pathlib import Path

import requests

TARGET = sys.argv[1] if len(sys.argv) > 1 else sys.exit("usage: headers.py <url>")
OUT = Path("/data/headers.json")

SECURITY_HEADERS = [
    "Strict-Transport-Security",
    "Content-Security-Policy",
    "X-Frame-Options",
    "X-Content-Type-Options",
    "Referrer-Policy",
    "Permissions-Policy",
]

result = {"target": TARGET}
try:
    resp = requests.get(TARGET, timeout=15, allow_redirects=True)
    result["status_code"] = resp.status_code
    result["final_url"] = resp.url
    result["headers"] = dict(resp.headers)
    result["missing_security_headers"] = [h for h in SECURITY_HEADERS if h not in resp.headers]
except requests.RequestException as exc:
    result["error"] = str(exc)

OUT.write_text(json.dumps(result, indent=2))
print(json.dumps(result, indent=2))
