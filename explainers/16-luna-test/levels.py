"""At which thinking level does a model start in Codex, if you touch nothing?      codex debug models | python3 levels.py"""
import json, sys

for m in json.load(sys.stdin)["models"]:
    if m.get("visibility") == "list": print(f"{m['display_name']:16} starts at {m['default_reasoning_level']}")
