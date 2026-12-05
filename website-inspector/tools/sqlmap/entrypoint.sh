#!/bin/sh
# Aggressive/exploitative: SQL injection detection (and exploitation if confirmed).
# Detection-only by default (--batch, no --dump); add flags via EXTRA_ARGS if required.
set -eu
TARGET="${1:?usage: entrypoint.sh <url>}"
EXTRA_ARGS="${2:-}"
python3 sqlmap.py -u "$TARGET" --batch --random-agent --level=1 --risk=1 \
  --output-dir=/data/sqlmap $EXTRA_ARGS || true
find /data/sqlmap -name "log" -exec cat {} \; 2>/dev/null || true
