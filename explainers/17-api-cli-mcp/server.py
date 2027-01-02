"""THE API. A small shelf of AI models that no assistant has ever heard of: same list as a public one, but the addresses are mine.

    python3 server.py            http://127.0.0.1:8123
    python3 server.py api        the API alone, nobody at /mcp

One door for programs (/v3/...) and, on the same shelf, one for assistants (/mcp). No packages."""
import json, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl
HERE = Path(__file__).resolve().parent; SHELF = json.load(open(HERE / "shelf.json")); PORT = 8123; NOTES = open(HERE / "notebook.txt", "a")


def pick(kind, by="taken", top=10):
    """what /v3/pick answers"""
    return sorted((m for m in SHELF if m["job"] == kind), key=lambda m: -m[by])[:int(top)]


def kinds(): return sorted({m["job"] for m in SHELF})


class Door(BaseHTTPRequestHandler):
    def note(self, what, how): NOTES.write(f"{self.headers.get('User-Agent', '?').split('/')[0][:12]:13}{self.command:5}{what:58} {how}\n"); NOTES.flush()

    def say(self, code, thing):
        if self.command == "GET": self.note(self.path, "ok" if code == 200 else "not found")
        b = json.dumps(thing).encode(); self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        u = urlsplit(self.path); q = dict(parse_qsl(u.query))
        if u.path == "/v3/pick" and q.get("kind") in kinds() and q.get("by", "taken") in ("taken", "hearts"): return self.say(200, pick(q["kind"], q.get("by", "taken"), q.get("top", 10)))
        if u.path == "/v3/kinds": return self.say(200, kinds())
        self.say(404, {"error": "not found"})

    def do_POST(self):
        import mcp_door
        ask = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or "{}"); there = self.path == "/mcp" and "api" not in sys.argv
        self.note(f"{self.path}  {ask.get('method', '')}", "ok" if there else "not found"); a = mcp_door.answer(ask) if there else {"error": "not found"}
        if a is None: self.send_response(202); self.send_header("Content-Length", "0"); self.end_headers(); return
        self.say(200 if there else 404, a)

    def log_message(self, *a): pass


if __name__ == "__main__": print(f"http://127.0.0.1:{PORT}"); ThreadingHTTPServer(("127.0.0.1", PORT), Door).serve_forever()
