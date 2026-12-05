#!/bin/sh
# EXTREMELY aggressive: credential brute force. Can lock out accounts / trigger
# alerting. Requires explicit USERLIST and PASSLIST volumes; refuses to run
# with built-in defaults to avoid accidental large-scale brute forcing.
set -eu
TARGET="${1:?usage: entrypoint.sh <host> <service> <userlist> <passlist>}"
SERVICE="${2:?service required, e.g. http-post-form, ssh, ftp}"
USERLIST="${3:?path to userlist required, mount via volume}"
PASSLIST="${4:?path to passlist required, mount via volume}"

if [ ! -f "$USERLIST" ] || [ ! -f "$PASSLIST" ]; then
  echo "userlist/passlist not found - mount them explicitly, refusing to run" >&2
  exit 1
fi

hydra -L "$USERLIST" -P "$PASSLIST" -t 4 -W 5 -o /data/hydra.txt "$TARGET" "$SERVICE" || true
cat /data/hydra.txt 2>/dev/null || true
