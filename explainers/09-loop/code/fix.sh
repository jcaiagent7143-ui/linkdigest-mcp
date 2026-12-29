#!/bin/sh
# The same loop for code. Your tests decide, not the AI.
for turn in 1 2 3 4 5 6; do
  python3 test_hours.py && echo "Done after $((turn - 1)) repairs." && exit 0
  codex exec -s workspace-write --skip-git-repo-check "The tests in test_hours.py fail. Repair hours.py. Never change the tests."
done
echo "Stopped after 6 turns. A person looks."; exit 1
