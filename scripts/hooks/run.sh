#!/bin/sh
# Portable launcher for Claude Code hooks: macOS/Linux ship `python3` only, Windows (Git Bash) often `python`
# (and a Microsoft Store `python3` stub that exists but cannot run). Pick the first interpreter that works.
# Usage (settings.json): sh "$CLAUDE_PROJECT_DIR/scripts/hooks/run.sh" <hook>.py [args]
HOOK="$1"; shift
DIR=$(cd "$(dirname "$0")" && pwd)
for PY in python3 python py; do
  if command -v "$PY" >/dev/null 2>&1 && "$PY" -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >/dev/null 2>&1; then
    exec "$PY" "$DIR/$HOOK" "$@"
  fi
done
echo "hook $HOOK: không tìm thấy Python 3.9+ (python3 / python / py)" >&2
exit 0  # never block the session because the interpreter is missing
