"""Read-only MCP server over stdio. Deliberately exposes no email or ATS tools."""
import json, sys, core, rag

app = core.Doorman()
TOOLS = [{"name": n, "description": d, "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}}
    for n, d in (("scan_resume", "Check resume text for prompt injection"), ("search_rubrics", "Search hiring rubrics"))]

def handle(m):
    method, p = m.get("method"), m.get("params", {})
    if method == "initialize":
        return {"protocolVersion": p.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "doorman", "version": "4"}}
    if method == "tools/list": return {"tools": TOOLS}
    if method == "tools/call":
        text = str(p["arguments"]["text"])[:20000]
        if p["name"] == "scan_resume":
            r = app.process({"body": text}); out = {"status": r["status"], "rules": r.get("rules", [])}
        elif p["name"] == "search_rubrics": out = rag.search(text)
        else: raise ValueError("unknown tool")
        return {"content": [{"type": "text", "text": json.dumps(out)}]}
    if method == "ping": return {}
    raise ValueError("unknown method")

if __name__ == "__main__":
    for line in sys.stdin:
        mid = None
        try:
            m = json.loads(line); mid = m.get("id")
            if mid is None: continue
            reply = {"result": handle(m)}
        except Exception as e:
            reply = {"error": {"code": -32603, "message": type(e).__name__}}
        print(json.dumps({"jsonrpc": "2.0", "id": mid, **reply}), flush=True)
