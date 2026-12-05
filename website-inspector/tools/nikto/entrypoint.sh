#!/bin/sh
# Aggressive: web server scanner for dangerous files/outdated software. Noisy.
set -eu
TARGET="${1:?usage: entrypoint.sh <url>}"
nikto -h "$TARGET" -Format json -output /data/nikto.json || true
cat /data/nikto.json 2>/dev/null || true
