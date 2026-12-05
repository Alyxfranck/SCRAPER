#!/bin/sh
# Passive: technology fingerprinting (CMS, JS frameworks, server software).
set -eu
TARGET="${1:?usage: entrypoint.sh <url>}"
webanalyze -update || true
webanalyze -host "$TARGET" -output json > /data/techfingerprint.json
cat /data/techfingerprint.json
