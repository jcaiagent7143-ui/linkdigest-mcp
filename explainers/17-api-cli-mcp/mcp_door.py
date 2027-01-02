"""THE MCP SERVER. The same two questions, but it introduces itself: which tools there are, what they are for, which words they want."""
import urllib.error, urllib.parse, urllib.request
API = "http://127.0.0.1:8123"
TOOLS = [{"name": "shelf_pick", "description": "The most wanted AI models for one kind of job, best first, with downloads of the last 30 days (taken), likes (hearts) and licence.", "annotations": {"readOnlyHint": True},
          "inputSchema": {"type": "object", "properties": {"kind": {"type": "string", "description": "The kind of job, for example translation. shelf_kinds lists them."}, "by": {"type": "string", "enum": ["taken", "hearts"], "description": "Sort by downloads or by likes."}, "top": {"type": "integer", "description": "How many. 10 if left out."}}, "required": ["kind"]}},
         {"name": "shelf_kinds", "description": "Which kinds of jobs there are on the shelf.", "annotations": {"readOnlyHint": True}, "inputSchema": {"type": "object", "properties": {}}}]


def answer(ask):
    """three things an MCP server has to be able to say: who I am, what I can do, and the answer"""
    m, p, ok = ask.get("method"), ask.get("params") or {}, lambda r: {"jsonrpc": "2.0", "id": ask["id"], "result": r}
    if "id" not in ask: return None
    if m == "initialize": return ok({"protocolVersion": p.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "shelf", "version": "1"}})
    if m == "tools/list": return ok({"tools": TOOLS})
    if m == "tools/call":
        a = p.get("arguments") or {}; path = "/v3/kinds" if p["name"] == "shelf_kinds" else "/v3/pick?" + urllib.parse.urlencode(a)
        try: text, bad = urllib.request.urlopen(urllib.request.Request(API + path, headers={"User-Agent": "mcp server"})).read().decode(), False                # it asks the API, like everybody else
        except urllib.error.HTTPError: text, bad = "No such kind. Ask shelf_kinds.", True
        return ok({"content": [{"type": "text", "text": text}], "isError": bad})
    return {"jsonrpc": "2.0", "id": ask["id"], "error": {"code": -32601, "message": "unknown method"}}
