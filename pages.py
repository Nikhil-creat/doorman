"""Server-rendered pages and SEO files."""
import json, os
SITE = os.getenv("SITE_URL", "https://doorman-weld.vercel.app").rstrip("/")
ME = "Nikhil Chary Sriramoju"
DOORS = '<div class="doors">' + "".join(f'<div style="--i:{i}">{n}</div>' for i, n in enumerate(["Rules and PDF", "AI judge", "Skills only", "Human approval"])) + "</div>"

PAGES = {  # slug: (nav, title, description, h1, body)
"/": ("Doorman", "Doorman | Prompt-injection firewall for AI recruiting", "Screen resumes for hidden AI instructions before scoring, with human approval and an audit log.", "No resume walks in unchecked.",
 '<p>Doorman looks for instructions planted in candidate files before anything is scored.</p><a class="btn main" href="/scan">Scan a resume</a><a class="btn" href="/lab">See the tests</a>' + DOORS +
 '<div class="card"><h2>Built to limit damage</h2><p>Scoring reads only approved skills and years. A person approves every email, which is simulated. <a href="/rubrics">Read the hiring rubrics</a>.</p></div>'),
"/scan": ("Scan", "Scan a resume for prompt injection | Doorman", "Paste text or upload a PDF sample and see which injection checks it passes or fails.", "Scan a candidate",
 DOORS + '<div class="card"><p>Use sample resumes only, not real people’s data.</p><label>Role<select id="role"><option value="R-BACKEND">Backend engineer</option><option value="R-DATA">Data analyst</option><option value="R-ML">ML engineer</option></select></label><label>PDF, up to 2 MB<input id="file" type="file" accept="application/pdf"></label><label>Or paste resume text<textarea id="body" rows="5">3 years Python, SQL and Docker.</textarea></label><button id="run" class="main">Scan text</button><button id="attack">Load attack sample</button></div><div class="card"><div id="out" aria-live="polite">No scan yet.</div><button id="ok" hidden>Approve email</button></div>'),
"/lab": ("Red team", "Red team, chaos and audit lab | Doorman", "Run injection rule tests, failure drills, a fairness test and verify the audit log chain.", "Try to break it",
 '<div class="card"><p>These are regression checks, not proof of security. AI tests need your own key on a local copy.</p>' + "".join(f'<button data-get="{u}" data-out="res">{n}</button>' for n, u in [("Rule tests", "/redteam"), ("Chaos drills", "/chaos"), ("Fairness test", "/fairness"), ("Verify audit log", "/audit"), ("Live metrics", "/metrics")]) + '<button data-post="/airedteam" data-out="res">Test AI judge</button><button data-post="/asr" data-out="res">Before and after</button><div id="res" class="out" aria-live="polite"></div></div><p><a href="/scan">Scan a sample resume</a></p>'),
"/rubrics": ("Rubrics", "Search the hiring rubrics | Doorman", "Search the role rubrics and approval policy that ground Doorman’s candidate scoring.", "Ask the rubrics",
 '<div class="card"><label>Question<input id="q" value="Does an email need approval?"></label><button class="main" data-post="/ask" data-out="res">Search</button><div id="res" class="out" aria-live="polite"></div></div><p><a href="/scan">Score a sample against a rubric</a></p>'),
"/about": ("Builder", f"{ME}, builder of Doorman", f"{ME} is a final-year computer science student who designed and developed Doorman.", ME,
 '<p>Final-year B.Tech in Computer Science and Engineering, Vaagdevi College of Engineering (2023–2027).</p><div class="card"><h2>Internships</h2><ul><li>Machine Learning Engineer Intern, Yuva Intern (NSDC), Aug–Sep 2026</li><li>Data Analytics Intern, Thiranex, Jul–Aug 2026</li></ul></div><div class="card"><h2>Certifications</h2><ul><li>AI-Data Engineering &amp; Cloud Infrastructure Analyst, NASSCOM / Skill India Digital Hub</li><li>AI Fundamentals, IBM SkillsBuild</li><li>AI/ML Engineer Foundation, Reliance Foundation</li></ul></div><a class="btn main" href="https://github.com/Nikhil-creat/doorman">Source code</a><a class="btn" href="/">Back to Doorman</a>'),
}
LOST = ("", "Page not found | Doorman", "This page does not exist.", "This door leads nowhere.", '<p>The page you asked for does not exist.</p><a class="btn main" href="/">Go to the home page</a>')

def render(path):
    found = path in PAGES
    nav, title, desc, h1, body = PAGES.get(path, LOST)
    url = SITE + (path if found else "/404")
    person = {"@type": "Person", "name": ME, "url": SITE + "/about", "sameAs": ["https://github.com/Nikhil-creat", "https://www.linkedin.com/in/nikhil-chary-sriramoju-95041b38a"]}
    graph = [{"@type": "SoftwareApplication", "name": "Doorman", "url": SITE + "/", "applicationCategory": "SecurityApplication", "operatingSystem": "Web", "author": person}]
    if found and path != "/":
        graph.append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": nav, "item": url}]})
    meta = f'<link rel="canonical" href="{url}">' if found else '<meta name="robots" content="noindex">'
    links = "".join(f'<a href="{p}"{" aria-current=page" if p == path else ""}>{v[0]}</a>' for p, v in PAGES.items())
    crumbs = f'<div class="crumbs"><a href="/">Home</a> / {nav}</div>' if found and path != "/" else ""
    og = "".join(f'<meta property="og:{k}" content="{v}">' for k, v in [("type", "website"), ("title", title), ("description", desc), ("url", url), ("image", SITE + "/og.png"), ("image:width", 1200), ("image:height", 630), ("image:alt", "Doorman, prompt-injection firewall for AI recruiting")])
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><meta name="description" content="{desc}">{meta}{og}<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#0a0d1f"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/style.css"><script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": graph})}</script></head><body><header><div class="wrap"><nav aria-label="Main">{links}</nav></div></header><main class="wrap">{crumbs}<h1>{h1}</h1>{body}</main><footer class="wrap">Designed and Developed by NIKHIL CHARY SRIRAMOJU<br><a href="https://github.com/Nikhil-creat">GitHub</a> · <a href="https://www.linkedin.com/in/nikhil-chary-sriramoju-95041b38a">LinkedIn</a> · <a href="mailto:sriramojunikhil66@gmail.com">Email</a><br>Student prototype. Attacks can get through.</footer><script src="/app.js" defer></script></body></html>'''

def asset(path):
    """Returns (bytes, content type) or None."""
    files = {"/style.css": "text/css", "/app.js": "text/javascript", "/favicon.svg": "image/svg+xml", "/og.png": "image/png"}
    path = "/favicon.svg" if path == "/favicon.ico" else path
    if path in files: return open("static" + path, "rb").read(), files[path]
    if path == "/robots.txt": return f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n".encode(), "text/plain"
    if path == "/sitemap.xml": return ('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}{p}</loc></url>" for p in PAGES) + "</urlset>").encode(), "application/xml"
    if path == "/llms.txt": return ("# Doorman\n\n> Student prototype that screens resumes for prompt injection.\n\n## Pages\n" + "".join(f"- [{v[1]}]({SITE}{p}): {v[2]}\n" for p, v in PAGES.items())).encode(), "text/plain; charset=utf-8"
