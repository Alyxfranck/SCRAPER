#!/bin/sh
# Passive: broken-link crawl, limited depth to stay non-intrusive.
set -eu
TARGET="${1:?usage: entrypoint.sh <url>}"
linkchecker --no-warnings --output csv --recursion-level 2 --timeout 15 "$TARGET" \
  > /data/linkcheck.csv || true
cat /data/linkcheck.csv
