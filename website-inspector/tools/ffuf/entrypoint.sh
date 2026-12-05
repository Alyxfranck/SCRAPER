#!/bin/sh
# Aggressive: directory/file brute-force fuzzing. Rate-limited and capped.
set -eu
TARGET="${1:?usage: entrypoint.sh <url>}"
WORDLIST="${2:-/wordlists/common.txt}"
ffuf -u "${TARGET%/}/FUZZ" -w "$WORDLIST" \
  -rate 20 -t 10 -timeout 10 -maxtime 300 \
  -of json -o /data/ffuf.json || true
cat /data/ffuf.json 2>/dev/null || true
