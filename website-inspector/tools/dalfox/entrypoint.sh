#!/bin/sh
# Aggressive: reflected/DOM XSS fuzzing.
set -eu
TARGET="${1:?usage: entrypoint.sh <url>}"
dalfox url "$TARGET" --format json -o /data/dalfox.json --silence || true
cat /data/dalfox.json 2>/dev/null || true
