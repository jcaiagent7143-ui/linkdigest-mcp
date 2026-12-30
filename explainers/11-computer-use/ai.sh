#!/bin/sh
# Text (and one picture) in, text out: a cheap model through the Codex program, with its own tools switched off.
#   echo "What is in this picture?" | IMAGE=shot.png sh ai.sh
T="${TMPDIR:-/tmp}/computer-use-lesson"; mkdir -p "$T/empty"
echo "You are a careful assistant. You answer with text only. You have no tools." > "$T/base.md"
codex exec ${IMAGE:+-i "$IMAGE"} --ephemeral --skip-git-repo-check -s read-only -m "${MODEL:-gpt-6-luna}" -c model_reasoning_effort="\"${EFFORT:-low}\"" \
  --disable shell_tool --disable unified_exec --disable apps --disable browser_use --disable browser_use_external --disable computer_use \
  --disable in_app_browser --disable plugins --disable code_mode_host --disable multi_agent -c web_search='"disabled"' \
  -c project_doc_max_bytes=0 -c model_instructions_file="\"$T/base.md\"" -C "$T/empty" -o "$T/$$.txt" - >/dev/null 2>&1
cat "$T/$$.txt" 2>/dev/null; rm "$T/$$.txt" 2>/dev/null
