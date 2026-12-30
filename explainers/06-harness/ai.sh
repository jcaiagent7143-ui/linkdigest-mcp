#!/bin/sh
# Text in, text out: a small model through the Codex program, with nothing of Codex's own around it (ai.py).
# Any other AI works too, as long as it reads text and writes an answer.
exec python3 "$(dirname "$0")/ai.py" "$@"
