#!/bin/sh
# Aggressive: active subdomain enumeration (brute force + resolution).
set -eu
TARGET="${1:?usage: entrypoint.sh <domain>}"
DOMAIN=$(echo "$TARGET" | sed -E 's#^[a-zA-Z]+://##' | cut -d/ -f1 | cut -d: -f1)
amass enum -active -d "$DOMAIN" -json /data/amass.json -timeout 5 || true
cat /data/amass.json 2>/dev/null || true
