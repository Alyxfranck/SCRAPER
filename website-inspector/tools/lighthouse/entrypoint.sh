#!/bin/sh
# Passive: Lighthouse performance, accessibility, SEO and best-practices audit.
set -eu
TARGET="${1:?usage: entrypoint.sh <url>}"
lighthouse "$TARGET" \
  --chrome-flags="--headless --no-sandbox --disable-gpu" \
  --output json --output-path /data/lighthouse.json \
  --quiet || true
cat /data/lighthouse.json 2>/dev/null || echo '{"error":"lighthouse produced no output"}'
