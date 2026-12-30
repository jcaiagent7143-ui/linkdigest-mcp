"""Text in, text out: a small model through the Codex program. Codex has tools of its own; they are all switched off here, so that only ours are left.
Any other AI works too, as long as it reads text and writes an answer. With Ollama, for example:   export AI="ollama run <a model you have>" """
import json, os, signal, subprocess, sys, tempfile, threading
from pathlib import Path

MODEL, EFFORT = os.environ.get("MODEL", "gpt-6-luna"), sys.argv[1] if len(sys.argv) > 1 else os.environ.get("EFFORT", "low")
SYSTEM = os.environ.get("SYSTEM", "You are a careful assistant. You answer with text only. You have no tools.")
OFF = "shell_tool unified_exec apps browser_use browser_use_external computer_use in_app_browser plugins code_mode_host multi_agent goals image_generation view_image sleep_tool".split()
box = Path(tempfile.gettempdir()) / "mini-lesson"; (box / "empty").mkdir(parents=True, exist_ok=True)


def catalog():
    """What Codex tells the model about its tools: nothing."""
    file = box / f"{MODEL}.json"
    if not file.exists():
        all_ = json.loads(subprocess.run(["codex", "debug", "models"], capture_output=True, text=True).stdout)["models"]
        mine = [{**m, "tool_mode": "direct", "shell_type": "disabled", "apply_patch_tool_type": None, "experimental_supported_tools": [], "multi_agent_version": "disabled", "supports_search_tool": False} for m in all_ if m["slug"] == MODEL]
        new = box / f"{os.getpid()}.json"; new.write_text(json.dumps({"models": mine})); new.replace(file)
    return file


def stop(p):
    try: os.killpg(p.pid, signal.SIGKILL)                  # the whole group: codex starts a second program
    except (ProcessLookupError, PermissionError): p.kill()


def once(text, wait=float(os.environ.get("WAIT", 240))):
    rules = box / f"{os.getpid()}.md"; rules.write_text(SYSTEM)
    set_ = {"model_catalog_json": str(catalog()), "model_reasoning_effort": EFFORT, "web_search": "disabled", "model_instructions_file": str(rules), "project_doc_max_bytes": 0, "skills.include_instructions": False,
            "include_permissions_instructions": False, "include_environment_context": False, "tools.experimental_request_user_input.enabled": False, "mcp_servers.node_repl.enabled": False, "mcp_servers.computer-use.enabled": False}
    p = subprocess.Popen(["codex", "exec", "--json", "--ephemeral", "--skip-git-repo-check", "-s", "read-only", "-m", MODEL, "-C", str(box / "empty"), *sum((["--disable", x] for x in OFF), []),
                          *sum((["-c", f"{k}={json.dumps(v)}"] for k, v in set_.items()), []), "-"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, start_new_session=True)
    clock = threading.Timer(wait, stop, [p]); clock.start(); said = []
    try:
        p.stdin.write(text); p.stdin.close()
        for line in p.stdout:
            if os.environ.get("RAW"): said.append(line.rstrip()); continue          # everything Codex reports, for counting tokens
            item = json.loads(line).get("item", {}) if line.startswith("{") else {}
            if item.get("type") == "agent_message" and item.get("text", "").strip():
                said.append(item["text"])
                if "{" in item["text"]: break          # it may write several requests in a row without waiting for a result: only the first one counts
    finally:
        clock.cancel(); stop(p); p.wait(); rules.unlink(missing_ok=True)
    return "\n".join(said)


if __name__ == "__main__":
    text = sys.stdin.read()
    print(next((a for a in (once(text) for _ in range(4)) if a), ""))         # now and then no answer comes back: ask again
