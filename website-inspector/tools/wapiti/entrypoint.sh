#!/bin/sh
# Aggressive: black-box fuzzing for injection/XSS/misconfig vulnerabilities.
set -eu
TARGET="${1:?usage: entrypoint.sh <url>}"
wapiti -u "$TARGET" --scope folder -f json -o /data/wapiti.json --flush-session || true
cat /data/wapiti.json 2>/dev/null || true
