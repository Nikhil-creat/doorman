import io
from pypdf import PdfReader

def read_pdf(data):
    reader = PdfReader(io.BytesIO(data))
    if len(reader.pages) > 10: raise ValueError("too many pages")
    text, notes, flags, white = [], [], set(), [False]
    def op(o, args, cm, tm):
        if o in (b"rg", b"g", b"sc", b"scn"): white[0] = all(float(a) > .95 for a in args if not isinstance(a, str))
        if o in (b"k", b"Q"): white[0] = False
        if o in (b"Tj", b"TJ") and white[0]: flags.add("white_text")
    def seen(t, cm, tm, font, size):
        if t.strip() and 0 < abs(size * (tm[0] or 1) * (cm[0] or 1)) < 3: flags.add("tiny_text")
    for page in reader.pages:
        text.append(page.extract_text(visitor_operand_before=op, visitor_text=seen) or "")
        for a in page.get("/Annots") or []:
            notes.append(str(a.get_object().get("/Contents", "")))
    doc = {"body": "\n".join(text), "metadata": " ".join(map(str, (reader.metadata or {}).values())), "annotation": " ".join(notes)}
    if not doc["body"].strip(): flags.add("no_text_layer")
    return doc, [{"rule_id": "DOORMAN-PDF-001", "rule_name": f} for f in sorted(flags)]
