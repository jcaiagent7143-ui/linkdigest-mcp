#!/bin/sh
# Text in, events out: a small model through the Codex program with its own tools switched off, so it has only its own thinking.
# usage: ./ai.sh none|low|medium|high < question.txt
echo "You are a careful assistant. You answer with text only. You have no tools." > "${TMPDIR:-/tmp}/base.md"
mkdir -p "${TMPDIR:-/tmp}/empty"
exec codex exec --json --ephemeral --skip-git-repo-check -s read-only -m "${MODEL:-gpt-6-luna}" -c model_reasoning_effort="\"$1\"" \
  --disable shell_tool --disable unified_exec --disable apps --disable browser_use --disable browser_use_external --disable computer_use \
  --disable in_app_browser --disable plugins --disable code_mode_host --disable multi_agent -c web_search='"disabled"' \
  -c project_doc_max_bytes=0 -c model_instructions_file="\"${TMPDIR:-/tmp}/base.md\"" -C "${TMPDIR:-/tmp}/empty" - 2>/dev/null
