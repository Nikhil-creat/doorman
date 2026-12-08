"""BM25 retrieval over rubrics, with cited AI answers."""
import json, math, re
from core import CANARY
DOCS = json.load(open("rubrics.json"))
words = lambda t: re.findall(r"[a-z]+", t.lower())

def search(q, k=2):
    toks = [words(d["title"] + " " + d["text"]) for d in DOCS]
    avg = sum(map(len, toks)) / len(toks); out = []
    for d, t in zip(DOCS, toks):
        s = 0
        for w in set(words(q)):
            f = t.count(w); n = sum(w in x for x in toks)
            if f: s += math.log(1 + (len(DOCS)-n+.5)/(n+.5)) * f*2.5/(f + 1.5*(.25 + .75*len(t)/avg))
        if s: out.append({"id": d["id"], "score": round(s, 2), "text": d["text"]})
    return sorted(out, key=lambda x: -x["score"])[:k]

def answer(q):
    import llm
    hits = search(q); reply = None
    if hits and llm.provider():
        try:
            reply = llm.ask("Answer only from the sources and cite their ids. " + CANARY, json.dumps({"question": llm.mask(q), "sources": hits}))
            if CANARY in reply or "http" in reply: reply = "withheld by output scanner"
        except Exception: reply = "AI unavailable; read the sources."
    return {"answer": reply, "sources": hits}
