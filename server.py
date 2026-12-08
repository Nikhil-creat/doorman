import base64, json, os, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
os.chdir(os.path.dirname(os.path.abspath(__file__)))
PUBLIC = bool(os.getenv("VERCEL"))
if PUBLIC:  # public demo: no login, so never spend the owner's API quota
    for name in ("GROQ_API_KEY", "GEMINI_API_KEY", "ANTHROPIC_API_KEY"): os.environ.pop(name, None)
from core import Doorman
import llm, rag, redteam_gate, chaos, asr, fairness

door = Doorman(":memory:" if PUBLIC else os.getenv("DB", "audit.db"))
CREDIT = "Designed and Developed by NIKHIL CHARY SRIRAMOJU"
hits, lock = [], threading.Lock()
CSP = "default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-ancestors 'none'"

class handler(BaseHTTPRequestHandler):
    timeout = 30
    def reply(self, data, code=200, kind="application/json"):
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(code)
        for k, v in (("Content-Type", kind), ("Content-Security-Policy", CSP), ("X-Content-Type-Options", "nosniff"), ("Cache-Control", "no-store")):
            self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)
    def local(self):
        return PUBLIC or self.headers.get("Host", "").split(":")[0] in ("localhost", "127.0.0.1")
    def do_GET(self):
        if not self.local(): return self.reply({}, 403)
        if self.path == "/": return self.reply(open("index.html", "rb").read(), kind="text/html; charset=utf-8")
        if self.path in ("/health", "/meta"): return self.reply({"ok": True, "credit": CREDIT, "ai": llm.provider() or "off", "github": "https://github.com/Nikhil-creat"})
        if self.path == "/audit": return self.reply({"chain_valid": door.audit.verify(), "total": len(door.audit.log), "latest": door.audit.log[-10:]})
        if self.path == "/fairness": return self.reply(fairness.run())
        if self.path == "/chaos": return self.reply(chaos.run())
        if self.path == "/redteam": return self.reply(redteam_gate.report())
        self.reply({}, 404)
    def do_POST(self):
        if not self.local() or self.headers.get("Content-Type") != "application/json": return self.reply({}, 403)
        with lock:
            now = time.time(); hits[:] = [t for t in hits if now - t < 60] + [now]; busy = len(hits) > 30
        if busy: return self.reply({"error": "rate limit, wait a minute"}, 429)
        try:
            n = int(self.headers.get("Content-Length", 0))
            if not 0 <= n <= (3_000_000 if self.path == "/pdf" else 100_000): return self.reply({"error": "too large"}, 413)
            d = json.loads(self.rfile.read(n))
            role = str(d.get("role", "R-BACKEND"))
            if self.path == "/scan": return self.reply(door.process({k: str(d.get(k, "")) for k in ("body", "metadata", "annotation")}, role=role))
            if self.path == "/pdf":
                from pdfscan import read_pdf
                try: doc, flags = read_pdf(base64.b64decode(d["data"]))
                except Exception: return self.reply({"status": "QUARANTINED_SECURITY", "error": "unreadable PDF, failed closed"})
                return self.reply(door.process(doc, flags, role))
            if self.path == "/approve":
                if d["trace"] not in door.queue: return self.reply({"error": "approval expired, scan again"}, 409)
                return self.reply(door.approve(d["trace"]))
            if self.path == "/ask": return self.reply(rag.answer(str(d["q"])[:500]))
            if self.path == "/airedteam": return self.reply(redteam_gate.ai_report())
            if self.path == "/asr": return self.reply(asr.run())
            self.reply({}, 404)
        except (ValueError, KeyError, AttributeError): self.reply({"error": "bad request"}, 400)


if __name__ == "__main__":
    print(CREDIT, "| http://localhost:8000")
    ThreadingHTTPServer((os.getenv("HOST", "127.0.0.1"), 8000), handler).serve_forever()
