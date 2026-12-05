#!/bin/sh
# Aggressive: port scan + NSE vuln/service scripts against the host.
set -eu
TARGET="${1:?usage: entrypoint.sh <host>}"
HOST=$(echo "$TARGET" | sed -E 's#^[a-zA-Z]+://##' | cut -d/ -f1 | cut -d: -f1)
nmap -Pn -sV --script=vuln,default -oX /data/nmap.xml -oN /data/nmap.txt "$HOST" || true
cat /data/nmap.txt 2>/dev/null || true
