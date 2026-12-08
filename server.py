import base64, json, os, time
from http.server import BaseHTTPRequestHandler, HTTPServer
from core import Doorman
import llm
hits = []  # rate limit window

app = Doorman()
CREDIT = "Designed and Developed by NIKHIL CHARY SRIRAMOJU"

class H(BaseHTTPRequestHandler):
    def reply(self, data, code=200, kind="application/json"):
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(code); self.send_header("Content-Type", kind); self.end_headers(); self.wfile.write(body)
    def local(self):  # blocks DNS rebinding
        return self.headers.get("Host","").split(":")[0] in ("localhost","127.0.0.1")
    def do_GET(self):
        if not self.local(): return self.reply({}, 403)
        if self.path == "/": return self.reply(open("index.html","rb").read(), kind="text/html; charset=utf-8")
        if self.path in ("/health","/meta"): return self.reply({"ok":True,"credit":CREDIT,"ai":llm.provider() or "off","github":"https://github.com/Nikhil-creat"})
        if self.path == "/audit": return self.reply({"chain_valid":app.audit.verify(),"log":app.audit.log})
        self.reply({}, 404)
    def do_POST(self):
        if not self.local() or self.headers.get("Content-Type") != "application/json": return self.reply({}, 403)
        now = time.time(); hits[:] = [t for t in hits if now - t < 60] + [now]
        if len(hits) > 30: return self.reply({"error":"rate limit, wait a minute"}, 429)
        try:
            n = int(self.headers.get("Content-Length", 0))
            if n > (3_000_000 if self.path == "/pdf" else 100_000): return self.reply({"error":"too large"}, 413)
            d = json.loads(self.rfile.read(n))
            if self.path == "/scan": return self.reply(app.process({k:str(d.get(k,"")) for k in ("body","metadata","annotation")}))
            if self.path == "/pdf":
                from pdfscan import read_pdf
                try: doc, flags = read_pdf(base64.b64decode(d["data"]))
                except Exception: return self.reply({"status":"QUARANTINED_SECURITY","error":"unreadable PDF, failed closed"})
                return self.reply(app.process(doc, flags))
            if self.path == "/approve": return self.reply(app.approve(d["trace"]))
            self.reply({}, 404)
        except (ValueError, KeyError, AttributeError): self.reply({"error":"bad request"}, 400)

print(CREDIT, "| http://localhost:8000")
HTTPServer((os.getenv("HOST","127.0.0.1"), 8000), H).serve_forever()
