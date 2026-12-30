#!/bin/sh
# Text in, events out: a small model through the Codex program, with nothing of Codex's own around it (ai.py).
# usage: ./ai.sh none|low|medium|high < question.txt
export RAW=1
exec python3 "$(dirname "$0")/ai.py" "$@"
