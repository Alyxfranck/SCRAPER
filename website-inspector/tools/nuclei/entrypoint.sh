#!/bin/sh
# Aggressive: CVE/misconfiguration template scan, rate-limited.
set -eu
TARGET="${1:?usage: entrypoint.sh <url>}"
nuclei -u "$TARGET" -rate-limit 20 -timeout 10 -jsonl -o /data/nuclei.jsonl || true
cat /data/nuclei.jsonl 2>/dev/null || true
