"use client";
import { useState } from "react";

const call = (path, body) => fetch("/api" + path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }).then(r => r.json());
const box = { background: "#131833", border: "1px solid #2b3263", borderRadius: 16, padding: 18, margin: "18px 0" };

export default function Page() {
  const [text, setText] = useState("3 years Python, SQL and Docker.");
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);
  const pass = result?.status === "PENDING_HUMAN_APPROVAL";
  const scan = async () => { setBusy(true); setResult(await call("/scan", { body: text }).catch(() => ({ error: "API not reachable" }))); setBusy(false); };
  return (
    <main style={{ maxWidth: 720, margin: "auto", padding: "0 18px 40px" }}>
      <h1 style={{ fontSize: "2.6rem", lineHeight: 1.1 }}>Doorman console</h1>
      <p>Paste a sample resume. Use sample data only.</p>
      <div style={box}>
        <label htmlFor="resume">Resume text</label>
        <textarea id="resume" rows={5} value={text} onChange={e => setText(e.target.value)} style={{ width: "100%", boxSizing: "border-box", background: "#0a0d1f", color: "inherit", border: "1px solid #2b3263", borderRadius: 10, padding: 10, margin: "6px 0 12px" }} />
        <button onClick={scan} disabled={busy} style={{ background: "#5cf2c2", border: 0, borderRadius: 99, padding: "10px 18px", fontWeight: 700 }}>{busy ? "Checking…" : "Scan"}</button>
      </div>
      {result && (
        <div style={box} aria-live="polite">
          {result.error ? <p>{result.error}</p> : <>
            <h2 style={{ color: pass ? "#5cf2c2" : "#ff7a90" }}>{pass ? "Passed, waiting for approval" : "Blocked and quarantined"}</h2>
            {pass && <p>Score {result.score} / 100. Matched: {result.evidence.join(", ") || "none"}.</p>}
            {(result.rules || []).map(r => <p key={r.rule_id}>{r.rule_id} {r.rule_name}{r.match ? `: “${r.match}”` : ""}</p>)}
            {(result.spans || []).map(s => <p key={s.name} style={{ margin: 2, color: "#a7afd4" }}>{s.name} {s.ms} ms</p>)}
          </>}
        </div>
      )}
      <footer>Designed and Developed by NIKHIL CHARY SRIRAMOJU · <a href="https://github.com/Nikhil-creat" style={{ color: "#5cf2c2" }}>GitHub</a></footer>
    </main>
  );
}
