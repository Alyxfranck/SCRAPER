#!/bin/sh
# Passive: DNS record lookup and WHOIS.
set -eu
TARGET="${1:?usage: entrypoint.sh <domain>}"
DOMAIN=$(echo "$TARGET" | sed -E 's#^[a-zA-Z]+://##' | cut -d/ -f1 | cut -d: -f1)

OUT=/data/dns_whois.json

A=$(dig +short A "$DOMAIN" | tr '\n' ',' | sed 's/,$//')
AAAA=$(dig +short AAAA "$DOMAIN" | tr '\n' ',' | sed 's/,$//')
MX=$(dig +short MX "$DOMAIN" | tr '\n' ';' | sed 's/;$//')
NS=$(dig +short NS "$DOMAIN" | tr '\n' ';' | sed 's/;$//')
TXT=$(dig +short TXT "$DOMAIN" | tr '\n' ';' | sed 's/;$//')
WHOIS=$(whois "$DOMAIN" 2>/dev/null | head -c 4000 || true)

jq -n \
  --arg domain "$DOMAIN" \
  --arg a "$A" --arg aaaa "$AAAA" --arg mx "$MX" --arg ns "$NS" --arg txt "$TXT" \
  --arg whois "$WHOIS" \
  '{domain: $domain, a: ($a | split(",")), aaaa: ($aaaa | split(",")), mx: ($mx | split(";")), ns: ($ns | split(";")), txt: ($txt | split(";")), whois: $whois}' \
  | tee "$OUT"
