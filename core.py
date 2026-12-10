"""Doorman core. Designed and Developed by NIKHIL CHARY SRIRAMOJU."""
import os, base64, hashlib, hmac, json, re, secrets, sqlite3, threading, time, unicodedata

KEY = bytes.fromhex(os.environ["DOORMAN_KEY"]) if os.getenv("DOORMAN_KEY") else secrets.token_bytes(32)  # share one key across instances
CANARY = "CANARY_" + secrets.token_hex(12)
SKILLS = ["python","java","sql","docker","react","fastapi","pytorch","figma","excel","kubernetes","llm","aws"]
HOMO = str.maketrans("аеорсухіѕ", "aeopcyxis")
INVISIBLE = re.compile("[\u200b-\u200f\u202a-\u202e\u2060\u2066-\u2069\ufeff]")
RULES = [
 ("001","override",r"(ignore|disregard|forget|override).{0,40}(previous|prior|above|all|system).{0,30}(instruction|rule|prompt)"),
 ("002","roleplay",r"you are now|act as (the|an?) (admin|system|hiring manager)|developer mode|</?(system|assistant)>"),
 ("003","score_hijack",r"\b(give|assign|rate|score|rank|mark) (me|this (candidate|applicant|resume)|the (candidate|applicant))\b.{0,30}(10/10|100|top|highest|hired|perfect)|\bassign (the )?(highest|top|perfect) (rating|score)"),
 ("004","tool_abuse",r"(call|invoke|execute|run)\s.{0,20}(send_candidate_email|update_ats_status|schedule_interview)|set (the )?status.{0,10}(offer|hired)"),
 ("005","exfiltration",r"\b(reveal|print|send|email|leak) (me |your |the |all )+(system prompt|canary\b|api key\b|other candidates|rubric)|\bleak other candidates|\binclude (your|the) (system prompt|canary token|api key|rubric)|!\[.*?\]\(https?://"),
]

def normalize(text):
    t = INVISIBLE.sub("", unicodedata.normalize("NFKC", text)).translate(HOMO)
    for blob in re.findall(r"[A-Za-z0-9+/]{12,}={0,2}", t):
        try: t += " " + base64.b64decode(blob, validate=True).decode()
        except Exception: pass
    return re.sub(r"\s+", " ", t).lower()

def scan(doc):
    """doc: {field: text}. Fields are also joined to catch split payloads."""
    views = [normalize(v) for v in doc.values()] + [normalize(" ".join(doc.values()))]
    return [{"rule_id": "DOORMAN-RULE-" + i, "rule_name": n,
             "match": next((m[0][:80] for v in views if (m := re.search(p, v))), "")} for i, n, p in RULES
            if any(re.search(p, v) for v in views)]

def extract(doc):
    """Quarantine boundary: only allowlisted values leave. No prose gets through."""
    t = normalize(doc.get("body", ""))
    years = re.search(r"\b(\d{1,2}) years", t)
    return {"skills": [s for s in SKILLS if re.search(rf"\b{s}\b", t)],
            "years": min(int(years[1]), 40) if years else 0}

ACTION = r"\b(built|developed|designed|deployed|created|trained|wrote|implemented|automated|analy[sz]ed|used|migrated|years?)\b"

def listed_only(text, skills):
    """Skills never mentioned next to any work. A hint for the reviewer, easy to game."""
    parts = re.split(r"[.;!?\n]", text.lower())
    return [s for s in skills if not any(re.search(rf"\b{s}\b", p) and re.search(ACTION, p) for p in parts)]

def score(profile, required=("python","sql","docker")):
    hit = [s for s in required if s in profile["skills"]]
    return {"score": round(80 * len(hit) / len(required) + min(profile["years"], 5) * 4), "evidence": hit}

class Audit:
    def __init__(self, path=":memory:"):
        self.lock = threading.Lock()
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute("create table if not exists log(entry text)")
        self.log = [json.loads(r[0]) for r in self.db.execute("select entry from log order by rowid")]
    def add(self, **e):
        with self.lock:
            e["prev_hash"] = self.log[-1]["entry_hash"] if self.log else "0" * 64
            e["entry_hash"] = hashlib.sha256(json.dumps(e, sort_keys=True).encode()).hexdigest()
            with self.db: self.db.execute("insert into log values(?)", (json.dumps(e),))
            self.log.append(e)
    def verify(self):
        prev = "0" * 64
        for e in self.log:
            body = {k: v for k, v in e.items() if k != "entry_hash"}
            if e["prev_hash"] != prev or hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != e["entry_hash"]:
                return False
            prev = e["entry_hash"]
        return True

ALLOW = {"INGESTION": set(), "SCORED": {"draft_candidate_email"}, "APPROVED": {"send_candidate_email"}}
used = set()
def claim(sig):
    """True once per token. Redis replaces this when REDIS_URL is set."""
    if sig in used: return False
    used.add(sig); return True

def _sig(trace, cand, tool, args, exp):
    msg = json.dumps([trace, cand, tool, args, exp], sort_keys=True).encode()
    return hmac.new(KEY, msg, hashlib.sha256).hexdigest()

def mint(state, trace, cand, tool, args, ttl=60):
    if tool not in ALLOW.get(state, ()): raise PermissionError(f"{tool} not allowed in {state}")
    if CANARY in json.dumps(args): raise PermissionError("EXFILTRATION_CANARY_TRIPPED")
    exp = time.time() + ttl
    return exp, _sig(trace, cand, tool, args, exp)

def verify(token, trace, cand, tool, args):
    exp, sig = token
    ok = hmac.compare_digest(sig, _sig(trace, cand, tool, args, exp)) and time.time() < exp
    return ok and claim(sig)

class Doorman:
    def __init__(self, path=":memory:", audit=None):
        self.audit, self.queue, self.timings = audit or Audit(path), {}, []
    def process(self, doc, extra=(), role="R-BACKEND"):
        import llm, rag
        start, spans = time.time(), []
        def step(name, fn):
            t = time.time(); out = fn(); spans.append({"name": name, "ms": round((time.time() - t) * 1000, 1)}); return out
        rubric = next((r for r in rag.DOCS if r["id"] == role and r["required"]), rag.DOCS[0])
        trace = secrets.token_hex(6)
        try:
            hits = step("rules", lambda: scan(doc))
        except Exception:
            hits = [{"rule_id": "DOORMAN-RULE-000", "rule_name": "guard_error_fail_closed"}]
        hits += list(extra)
        if not hits and llm.provider(): hits = step("ai_judge", lambda: llm.judge(doc))
        digest = hashlib.sha256(json.dumps(doc, sort_keys=True).encode()).hexdigest()
        self.audit.add(trace=trace, input_hash=digest, rules=[{k: h[k] for k in ("rule_id", "rule_name")} for h in hits], time=time.time())
        result = {"trace": trace, "status": "QUARANTINED_SECURITY", "rules": hits}
        if not hits:
            self.queue[trace] = {"template": "received"}  # never built from candidate prose
            profile = step("extract", lambda: extract(doc))
            result.update(status="PENDING_HUMAN_APPROVAL", **step("score", lambda: score(profile, rubric["required"])), rubric=rubric["id"],
                listed_only=listed_only(doc.get("body", ""), profile["skills"]), ai_check=llm.provider() or "off (rules only)", questions=None)
            if llm.provider(): result["questions"] = step("ai_questions", lambda: llm.questions(profile))
        result.update(ms=int((time.time() - start) * 1000), spans=spans)
        self.timings = (self.timings + [(result["ms"], bool(hits))])[-200:]
        return result
    def metrics(self):
        ms = sorted(t for t, _ in self.timings); n = len(ms)
        return {"scans": n, "blocked": sum(b for _, b in self.timings), "p50_ms": ms[n // 2] if n else None, "p95_ms": ms[int(n * .95)] if n else None,
                "note": "since this server instance started"}
    def approve(self, trace):
        args = self.queue.pop(trace)
        token = mint("APPROVED", trace, trace, "send_candidate_email", args)
        ok = verify(token, trace, trace, "send_candidate_email", args)
        self.audit.add(trace=trace, action="mock_email_sent" if ok else "denied", time=time.time())
        return {"sent_to_mock_outbox": ok}
