#!/bin/sh
# Text in, text out: a small model through the Codex program, with nothing of Codex's own around it (ai.py).
# Claude Code instead: replace the line below by   exec claude -p
exec python3 "$(dirname "$0")/ai.py"
