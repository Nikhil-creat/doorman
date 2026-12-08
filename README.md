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

Rule and PDF checks, optional AI judge with Groq/Gemini/Anthropic failover, BM25 rubric retrieval with cited answers, human approval, hash-chained SQLite audit log, CI gate.

## Limits

Prototype with no login; run locally. Rules miss reworded attacks. The audit chain detects edits, not removal of the newest entries. Not built: CNN forensics, LangGraph, MCP proxy, Next.js, Postgres, Redis, chaos tests.
