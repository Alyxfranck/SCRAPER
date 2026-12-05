#!/bin/bash
# Passive/read-only: TLS configuration, cert chain, cipher and protocol checks.
set -euo pipefail
TARGET="${1:?usage: entrypoint.sh <host>}"
HOST=$(echo "$TARGET" | sed -E 's#^[a-zA-Z]+://##' | cut -d/ -f1)
timeout 180 ./testssl.sh --jsonfile /data/tls.json --quiet --connect-timeout 10 --openssl-timeout 10 "$HOST" || true
cat /data/tls.json 2>/dev/null || echo '{"error":"testssl produced no output or timed out (target may not serve TLS)"}'
