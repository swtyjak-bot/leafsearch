from flask import Flask, request, render_template_string
import requests

app = Flask(__name__)
SEARX = "https://agents-las-recognised-halifax.trycloudflare.com/search"

THEME_JS = """
<script>
  (function(){
    var t = localStorage.getItem("theme") || "system";
    var dark = t === "dark" || (t === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches);
    document.documentElement.setAttribute("data-theme", dark ? "dark" : "light");
  })();
</script>
"""

BASE_CSS = """
  :root {
    --bg:#ffffff; --fg:#202124; --muted:#70757a; --line:#e8eaed;
    --input-bg:#ffffff; --input-line:#dadce0; --chip-bg:#ffffff;
    --chip-hover:#f1f3f4; --title:#1a0dab; --visited:#681da8;
    --url:#1a7f4b; --snippet:#4d5156; --accent:#1a7f4b;
    --err-bg:#fce8e6; --err-line:#f5c6c2; --err-fg:#a50e0e;
    --shadow:rgba(26,127,75,.25); --card:#f8f9fa;
  }
  [data-theme="dark"] {
    --bg:#1b1d1f; --fg:#e6e8ea; --muted:#9aa0a6; --line:#2f3235;
    --input-bg:#26292c; --input-line:#3c4043; --chip-bg:#26292c;
    --chip-hover:#303438; --title:#8ab4f8; --visited:#c58af9;
    --url:#5fd39a; --snippet:#bdc1c6; --accent:#4ade80;
    --err-bg:#3b1d1b; --err-line:#5c2b28; --err-fg:#f28b82;
    --shadow:rgba(74,222,128,.2); --card:#232629;
  }
  * { box-sizing:border-box; }
  body { margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
         background:var(--bg); color:var(--fg); transition:background .2s,color .2s; }
  header { position:sticky; top:0; background:var(--bg); border-bottom:1px solid var(--line);
           padding:14px 28px; display:flex; align-items:center; gap:18px; z-index:10;
           transition:background .2s,border-color .2s; }
  .logo { font-size:22px; font-weight:700; color:var(--accent); text-decoration:none;
          letter-spacing:-.5px; }
  header form { flex:1; display:flex; }
  input[type=text] { flex:1; font-size:15px; padding:11px 18px; border:1px solid var(--input-line);
          border-radius:24px; outline:none; transition:.15s; background:var(--input-bg);
          color:var(--fg); }
  input[type=text]::placeholder { color:var(--muted); }
  input[type=text]:focus { border-color:var(--accent); box-shadow:0 1px 6px var(--shadow); }
  .icon-btn { background:none; border:1px solid var(--input-line); border-radius:50%;
          width:38px; height:38px; cursor:pointer; font-size:16px; line-height:1;
          color:var(--fg); display:flex; align-items:center; justify-content:center;
          transition:.15s; flex-shrink:0; text-decoration:none; }
  .icon-btn:hover { background:var(--chip-hover); border-color:var(--accent); }
  main { max-width:680px; margin:0 auto; padding:24px 28px 80px; }
  .count { color:var(--muted); font-size:13px; margin-bottom:22px; }
  .result { margin-bottom:30px; }
  .result a.title { font-size:19px; color:var(--title); text-decoration:none; line-height:1.3; }
  .result a.title:hover { text-decoration:underline; }
  .result a.title:visited { color:var(--visited); }
  .url { color:var(--url); font-size:13px; margin:3px 0 6px; word-break:break-all; }
  .snippet { color:var(--snippet); font-size:14px; line-height:1.58; }
  .empty { text-align:center; padding:90px 20px; }
  .empty h1 { font-size:30px; font-weight:600; color:var(--accent); margin-bottom:10px;
              letter-spacing:-.5px; }
  .empty p { color:var(--muted); font-size:15px; margin-bottom:34px; }
  .empty form { max-width:520px; margin:0 auto; }
  .chips { display:flex; gap:10px; justify-content:center; flex-wrap:wrap; margin-top:22px; }
  .chip { font-size:13px; padding:8px 16px; border:1px solid var(--input-line); border-radius:20px;
          color:var(--fg); text-decoration:none; transition:.15s; background:var(--chip-bg); }
  .chip:hover { background:var(--chip-hover); border-color:var(--accent); color:var(--accent); }
  .error { background:var(--err-bg); border:1px solid var(--err-line); color:var(--err-fg);
           padding:16px 20px; border-radius:8px; font-size:14px; }
  /* settings */
  .settings { max-width:560px; }
  .settings h1 { font-size:24px; font-weight:600; margin:8px 0 26px; letter-spacing:-.3px; }
  .card { background:var(--card); border:1px solid var(--line); border-radius:12px;
          padding:20px 22px; margin-bottom:18px; }
  .card h2 { font-size:14px; font-weight:600; margin:0 0 4px; }
  .card p { color:var(--muted); font-size:13px; margin:0 0 16px; }
  .opts { display:flex; gap:10px; flex-wrap:wrap; }
  .opt { flex:1; min-width:120px; padding:14px 12px; border:1px solid var(--input-line);
         border-radius:10px; background:var(--input-bg); color:var(--fg); cursor:pointer;
         font-size:13px; font-family:inherit; display:flex; flex-direction:column;
         align-items:center; gap:7px; transition:.15s; }
  .opt .ico { font-size:20px; }
  .opt:hover { border-color:var(--accent); }
  .opt.active { border-color:var(--accent); border-width:2px; padding:13px 11px;
                color:var(--accent); font-weight:600; }
  .back { display:inline-block; margin-bottom:18px; color:var(--accent); text-decoration:none;
          font-size:14px; }
  .back:hover { text-decoration:underline; }
"""

HEADER = """
<header>
  <a class="logo" href="/">leafsearch</a>
  <form action="/" method="get">
    <input type="text" name="q" value="{{ q }}" placeholder="Search a little greener" autofocus>
  </form>
  <a class="icon-btn" href="/settings" title="Settings">&#9881;</a>
</header>
"""

PAGE = """<!doctype html>
<html><head><meta charset="utf-8"><title>{{ q or "leafsearch" }}</title>
""" + THEME_JS + "<style>" + BASE_CSS + """</style></head><body>
""" + HEADER + """
<main>
{% if error %}
  <div class="error">{{ error }}</div>
{% elif q %}
  <div class="count">{{ results|length }} results for &ldquo;{{ q }}&rdquo;</div>
  {% for r in results %}
    <div class="result">
      <a class="title" href="{{ r.url }}" target="_blank">{{ r.title }}</a>
      <div class="url">{{ r.url }}</div>
      <div class="snippet">{{ r.content }}</div>
    </div>
  {% endfor %}
{% else %}
  <div class="empty">
    <h1>Search a little greener</h1>
    <p>Private search, powered by your own SearXNG.</p>
    <form action="/" method="get">
      <input type="text" name="q" placeholder="Ask, search, browse...">
    </form>
    <div class="chips">
      <a class="chip" href="/?q=climate+news">Climate news</a>
      <a class="chip" href="/?q=reforestation">Reforestation</a>
      <a class="chip" href="/?q=solar+energy">Solar energy</a>
      <a class="chip" href="/?q=python+flask">Python Flask</a>
    </div>
  </div>
{% endif %}
</main>
</body></html>"""

SETTINGS = """<!doctype html>
<html><head><meta charset="utf-8"><title>Settings &middot; leafsearch</title>
""" + THEME_JS + "<style>" + BASE_CSS + """</style></head><body>
""" + HEADER + """
<main class="settings">
  <a class="back" href="/">&larr; Back to search</a>
  <h1>Settings</h1>

  <div class="card">
    <h2>Appearance</h2>
    <p>Choose how leafsearch looks. System follows your Mac.</p>
    <div class="opts">
      <button class="opt" data-theme-opt="light"><span class="ico">&#9788;</span>Light</button>
      <button class="opt" data-theme-opt="dark"><span class="ico">&#9789;</span>Dark</button>
      <button class="opt" data-theme-opt="system"><span class="ico">&#9881;</span>System</button>
    </div>
  </div>

  <div class="card">
    <h2>About</h2>
    <p>leafsearch is a local browser front end talking to your own SearXNG instance on port 8888. No accounts, no tracking, nothing leaves your Mac.</p>
  </div>
</main>
<script>
  function current(){ return localStorage.getItem("theme") || "system"; }
  function apply(t){
    localStorage.setItem("theme", t);
    var dark = t === "dark" || (t === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches);
    document.documentElement.setAttribute("data-theme", dark ? "dark" : "light");
    document.querySelectorAll("[data-theme-opt]").forEach(function(b){
      b.classList.toggle("active", b.dataset.themeOpt === t);
    });
  }
  document.querySelectorAll("[data-theme-opt]").forEach(function(b){
    b.addEventListener("click", function(){ apply(b.dataset.themeOpt); });
  });
  apply(current());
  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", function(){
    if (current() === "system") apply("system");
  });
</script>
</body></html>"""

@app.route("/")
def home():
    q = request.args.get("q", "").strip()
    results, error = [], None
    if q:
        try:
            r = requests.get(SEARX, params={"q": q, "format": "json"}, timeout=12)
            r.raise_for_status()
            results = r.json().get("results", [])[:20]
        except Exception:
            error = "Couldn't reach the search engine. Is SearXNG running?"
    return render_template_string(PAGE, q=q, results=results, error=error)

@app.route("/settings")
def settings():
    return render_template_string(SETTINGS, q="")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001)
