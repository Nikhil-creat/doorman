# Doorman v3

Prompt-injection screening for AI recruiting.

**Designed and Developed by NIKHIL CHARY SRIRAMOJU**
[GitHub](https://github.com/Nikhil-creat) · [LinkedIn](https://www.linkedin.com/in/nikhil-chary-sriramoju-95041b38a) · sriramojunikhil66@gmail.com

## Run

    pip install -r requirements.txt
    python server.py

## Test

    python redteam_gate.py        # add --ai to test the AI judge with your key
    python test_app.py

## Features

Rule and PDF checks, optional AI judge with Groq/Gemini/Anthropic failover, BM25 rubric retrieval with cited answers, human approval, hash-chained SQLite audit log, CI gate, chaos tests (`python chaos.py`), before/after score-hijack test (`python asr.py`, needs a key), read-only MCP server (`python mcp_server.py`).

Also: plain-language verdict cards with the matched text, and a counterfactual fairness test (`python fairness.py`).

v8: narrower rules after false positives on realistic resume lines, and a work-evidence hint for listed skills.

v9: trace spans per scan (OpenTelemetry-style timings, not OTel itself), live latency metrics, stricter response headers.

## Lab (optional, not deployed)

`pip install -r requirements-lab.txt`, then `python -m lab.graph` prints the LangGraph pipeline and runs two examples. `docker-compose.lab.yml` adds Redis so single-use tokens work across servers (untested here, no Docker).

## Lab extras (not on the live site)

- `lab/pgaudit.py`: audit log in PostgreSQL (`DATABASE_URL`), checked against a real Postgres 16.
- `lab/imagescan.py`: `POST /image` flags faint, low-contrast text in screenshots. Plain filters, not a trained CNN.
- `web/`: Next.js console. `cd web && npm install && API_URL=http://127.0.0.1:8000 npm run build && npm start`.
- `docker-compose.lab.yml`: Redis and Postgres with the app (compose file untested).

## Limits

Prototype with no login; run locally. Rules miss reworded attacks. The audit chain detects edits, not removal of the newest entries. Not built: a trained CNN and an MCP policy proxy. Keyword stuffing can still inflate scores.
