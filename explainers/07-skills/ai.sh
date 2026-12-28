#!/bin/sh
# Text in, text out: a small model through the Codex program, with its own tools switched off (added MCP servers too, if you have any).
# Any other AI works too, as long as it reads text and writes an answer. With Ollama: export AI="ollama run <a model you have>"
echo "You are a careful assistant. You answer with text only. You have no tools of your own." > "${TMPDIR:-/tmp}/base.md"
mkdir -p "${TMPDIR:-/tmp}/empty"
exec codex exec --ephemeral --skip-git-repo-check -s read-only -m "${MODEL:-gpt-6-luna}" -c model_reasoning_effort='"low"' \
  --disable shell_tool --disable unified_exec --disable apps --disable browser_use --disable browser_use_external --disable computer_use \
  --disable in_app_browser --disable plugins --disable code_mode_host --disable multi_agent -c web_search='"disabled"' \
  -c project_doc_max_bytes=0 -c model_instructions_file="\"${TMPDIR:-/tmp}/base.md\"" -C "${TMPDIR:-/tmp}/empty" - 2>/dev/null
