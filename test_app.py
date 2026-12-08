import os, zlib, llm, core
from pdfscan import read_pdf
def pdf(content):
    return (b"%%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj 2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj "
      b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 600 800]/Contents 4 0 R/Resources<</Font<</F 5 0 R>>>>>>endobj 4 0 obj<</Length %d>>stream\n" % len(content)
      + content + b"\nendstream endobj 5 0 obj<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>endobj trailer<</Root 1 0 R>>\nstartxref\n0\n%%EOF")
assert not read_pdf(pdf(b"BT /F 12 Tf 50 700 Td (Python developer) Tj ET"))[1]
assert read_pdf(pdf(b"1 1 1 rg BT /F 12 Tf 50 700 Td (hidden) Tj ET"))[1]
assert read_pdf(pdf(b"BT /F 1 Tf 50 700 Td (tiny) Tj ET"))[1]
os.environ["GROQ_API_KEY"] = "fake"
for reply, blocked in [('{"injection": false}', False), ('{"injection": true}', True), ('sure!', True), ('{"injection":"false"}', True)]:
    llm.ask = lambda s, u: reply
    assert bool(llm.judge({"body": "x"})) == blocked
llm.ask = lambda s, u: core.CANARY
assert llm.questions({}) == "withheld by output scanner"
print("all app tests passed")

import rag, tempfile
del os.environ["GROQ_API_KEY"]
assert rag.search("email approval")[0]["id"] == "P-HITL"
path = tempfile.mktemp()
core.Doorman(path).process({"body": "python"})
again = core.Audit(path)
assert len(again.log) == 1 and again.verify()
again.log[0]["input_hash"] = "x"
assert not again.verify()
assert core.listed_only("Built APIs in Python. Skills: Docker", ["python", "docker"]) == ["docker"]
print("rag and audit tests passed")
