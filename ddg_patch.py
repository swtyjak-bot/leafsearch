import re, requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                         "AppleWebKit/537.36 (KHTML, like Gecko) "
                         "Chrome/120.0 Safari/537.36"}

def ddg_search(q, limit=20):
    r = requests.post("https://html.duckduckgo.com/html/",
                      data={"q": q}, headers=HEADERS, timeout=12)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    out = []
    for res in soup.select(".result"):
        a = res.select_one(".result__a")
        if not a:
            continue
        link = a.get("href", "")
        m = re.search(r"uddg=([^&]+)", link)
        if m:
            from urllib.parse import unquote
            link = unquote(m.group(1))
        snippet = res.select_one(".result__snippet")
        out.append({
            "title": a.get_text(strip=True),
            "url": link,
            "content": snippet.get_text(strip=True) if snippet else "",
        })
        if len(out) >= limit:
            break
    return out
