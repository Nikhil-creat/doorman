FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt && python redteam_gate.py
USER nobody
ENV HOST=0.0.0.0 DB=/tmp/audit.db
HEALTHCHECK CMD python -c "import urllib.request as u;u.urlopen('http://127.0.0.1:8000/health')"
CMD ["python","server.py"]
