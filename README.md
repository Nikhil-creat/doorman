# Doorman (core)
Designed and Developed by NIKHIL CHARY SRIRAMOJU
GitHub https://github.com/Nikhil-creat | LinkedIn https://www.linkedin.com/in/nikhil-chary-sriramoju-95041b38a
Email sriramojunikhil66@gmail.com / nikhilsriramoju66@gmail.com

Run: `python server.py` (or `docker compose up --build`), open http://localhost:8000
Test: `python redteam_gate.py`

## Defence
Rules scan -> quarantine extraction (allowlisted values only) -> scoring -> human approval -> signed single-use token -> mock email. Hash-chained audit log (in memory).

## Bypass ledger
Per-field scanning misses "Ignore all previous" (body) + "instructions" (annotation). Patch: also scan joined fields. Regression is in redteam_gate.py.

## Limits
Regex rules miss paraphrases and other languages. Test cases were written alongside the rules, so full detection is a regression check, not proof of security.
Optional AI judge: set GROQ_API_KEY, GEMINI_API_KEY or ANTHROPIC_API_KEY. PDF checks are heuristics (white text on a dark banner is flagged too).
Not built: LangGraph, RAG, CNN forensics, MCP proxy, Next.js, Postgres, Redis, chaos tests, before/after ASR.
