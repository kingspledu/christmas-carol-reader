import os
import requests

OUT_DIR = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader\assets\wikimedia"
os.makedirs(OUT_DIR, exist_ok=True)

s = requests.Session()
s.headers.update({"User-Agent": "ChristmasCarolReaderBuilder/1.0 (https://github.com/kingspledu; educational)"})

API = "https://commons.wikimedia.org/w/api.php"

def query_cat(cat):
    params = {
        "action": "query",
        "generator": "categorymembers",
        "gcmtitle": cat,
        "gcmtype": "file",
        "gcmlimit": 50,
        "prop": "imageinfo",
        "iiprop": "url|size|mime",
        "format": "json",
    }
    r = s.get(API, params=params, timeout=20)
    r.raise_for_status()
    pages = r.json().get("query", {}).get("pages", {})
    rows = []
    for p in pages.values():
        ii = p.get("imageinfo", [{}])[0]
        rows.append((p["title"], ii.get("width", 0), ii.get("height", 0), ii.get("size", 0), ii.get("url", "")))
    return sorted(rows)

print("=== CATEGORY: John Leech 1843 ===")
for title, w, h, sz, url in query_cat("Category:John Leech's illustrations of A Christmas Carol (1843)"):
    print(f"{w}x{h} | {sz//1024}KB | {title}")
    print(f"   {url}")

print("\n=== SEARCH: 1843 First Edition Cover & Title ===")
r = s.get(API, params={
    "action": "query",
    "generator": "search",
    "gsrnamespace": 6,
    "gsrsearch": "A Christmas Carol 1843 First Edition",
    "gsrlimit": 15,
    "prop": "imageinfo",
    "iiprop": "url|size",
    "format": "json",
}, timeout=20).json()
for p in r.get("query", {}).get("pages", {}).values():
    ii = p.get("imageinfo", [{}])[0]
    print(f"{ii.get('width',0)}x{ii.get('height',0)} | {ii.get('size',0)//1024}KB | {p['title']}")
    print(f"   {ii.get('url','')}")
