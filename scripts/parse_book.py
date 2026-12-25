import os
import re
import json
from bs4 import BeautifulSoup

DATA_DIR = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader\data"
HTML_PATH = os.path.join(DATA_DIR, "pg46-images.html")
OUT_JSON = os.path.join(DATA_DIR, "book.json")

with open(HTML_PATH, "r", encoding="utf-8") as f:
    soup = BeautifulSoup(f.read(), "html.parser")

# Keep only content between STAVE I and Project Gutenberg end
ABBREVS = r"(?:Mr|Mrs|Ms|Dr|St|Jr|Sr|Prof|No|Vol|vs|etc|e\.g|i\.e|Messrs|Capt|Col|Gen|Rev|Hon|Co|Ltd|Fig|p|pp)"

def split_sentences(text):
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    # Protect common abbreviations and initials
    protected = re.sub(rf"\b({ABBREVS})\.", r"\1<DOT>", text)
    protected = re.sub(r"\b([A-Z])\.", r"\1<DOT>", protected)
    # Split on sentence-ending punctuation followed by whitespace and opening quote/cap
    parts = re.split(r'(?<=[.!?])(?:["\'\u201d\u2019\)]*)\s+(?=["\'\u201c\u2018\(\[]*[A-Z0-9—-])', protected)
    out = []
    for p in parts:
        s = p.replace("<DOT>", ".").strip()
        if s:
            out.append(s)
    return out

staves = []
current_stave = None
para_id = 0
sent_id = 0
preface_text = ""

STAVE_HEAD_RE = re.compile(r"^STAVE\s+(I|II|III|IV|V|ONE|TWO|THREE|FOUR|FIVE)\b", re.IGNORECASE)
ROMAN_MAP = {"I": 1, "ONE": 1, "II": 2, "TWO": 2, "III": 3, "THREE": 3, "IV": 4, "FOUR": 4, "V": 5, "FIVE": 5}

# Walk body elements in document order
body = soup.body
seen_preface = False
for el in body.find_all(["h1", "h2", "h3", "p", "div", "hr"]):
    # Skip nested elements inside pg-header / pg-footer
    if el.find_parent(id="pg-header") or el.find_parent(id="pg-footer"):
        continue
    if el.name == "div":
        cls = " ".join(el.get("class", []))
        if "fig" in cls or "image" in cls or el.find("img", recursive=False):
            img = el.find("img")
            if img and current_stave is not None:
                src = os.path.basename(img.get("src", ""))
                if re.match(r"0[1-8]\.jpg$", src):
                    cap_el = el.find("p") or el.find("span", class_="caption")
                    cap = cap_el.get_text(" ", strip=True) if cap_el else img.get("alt", "")
                    current_stave["blocks"].append({
                        "type": "image",
                        "file": src,
                        "caption": cap,
                    })
        continue

    # Skip <p> inside figure divs (already handled above)
    if el.name == "p" and el.find_parent("div", class_=re.compile("fig|image")):
        continue

    txt = re.sub(r"\s+", " ", el.get_text(" ", strip=True)).strip()
    if not txt:
        continue

    if el.name in ("h2", "h3", "h1"):
        if txt.upper() == "PREFACE":
            seen_preface = True
            continue
        m = STAVE_HEAD_RE.match(txt)
        if m:
            num = ROMAN_MAP[m.group(1).upper()]
            title = re.sub(r"^STAVE\s+[IVX]+[:.\s—-]*", "", txt, flags=re.IGNORECASE).strip()
            current_stave = {
                "stave": num,
                "heading": f"STAVE {m.group(1).upper()}",
                "title": title,
                "blocks": [],
            }
            staves.append(current_stave)
            seen_preface = False
            continue
        if "THE END" in txt.upper() and current_stave is not None:
            continue
        if current_stave is not None and txt and len(txt) < 120 and not current_stave["title"]:
            current_stave["title"] = txt
            continue

    if seen_preface and el.name == "p":
        if "C. D." in txt or len(txt) > 30:
            preface_text += (txt + "\n\n")
        continue

    if el.name == "p" and current_stave is not None:
        # Stop at Gutenberg end boilerplate
        if "*** END OF" in txt:
            break
        # Check inline image inside <p>
        img = el.find("img")
        if img:
            src = os.path.basename(img.get("src", ""))
            if re.match(r"0[1-8]\.jpg$", src):
                current_stave["blocks"].append({
                    "type": "image",
                    "file": src,
                    "caption": img.get("alt", ""),
                })
        # Check if this paragraph is actually a stave subtitle right after STAVE heading
        if not current_stave["title"] and len(txt) < 80:
            current_stave["title"] = txt
            continue
        sents = split_sentences(txt)
        if not sents:
            continue
        para_id += 1
        sent_objs = []
        for s in sents:
            sent_id += 1
            sent_objs.append({
                "id": f"s{sent_id:04d}",
                "index": sent_id,
                "stave": current_stave["stave"],
                "paragraph": para_id,
                "text": s,
            })
        current_stave["blocks"].append({
            "type": "paragraph",
            "paragraph": para_id,
            "sentences": sent_objs,
        })

# Summarize & validate
# Deduplicate staves if Gutenberg HTML has TOC headings matching STAVE I
clean_staves = [st for st in staves if any(b["type"] == "paragraph" for b in st["blocks"])]

# Also ensure clean canonical titles
CANON_TITLES = {
    1: "Marley's Ghost",
    2: "The First of the Three Spirits",
    3: "The Second of the Three Spirits",
    4: "The Last of the Spirits",
    5: "The End of It",
}
for st in clean_staves:
    st["title"] = CANON_TITLES.get(st["stave"], st["title"])

total_sents = 0
total_words = 0
total_imgs = 0
for st in clean_staves:
    sc = sum(len(b["sentences"]) for b in st["blocks"] if b["type"] == "paragraph")
    wc = sum(len(s["text"].split()) for b in st["blocks"] if b["type"] == "paragraph" for s in b["sentences"])
    ic = sum(1 for b in st["blocks"] if b["type"] == "image")
    total_sents += sc
    total_words += wc
    total_imgs += ic
    print(f"Stave {st['stave']} ({st['title']}): {sc} sentences, {wc} words, {ic} original plates")

print(f"\nTOTAL: {len(clean_staves)} staves, {total_sents} sentences, {total_words} words, {total_imgs} original plates")

data = {
    "title": "A Christmas Carol",
    "subtitle": "In Prose. Being a Ghost Story of Christmas.",
    "author": "Charles Dickens",
    "illustrator": "John Leech",
    "year": 1843,
    "source": "Project Gutenberg #46 (1843 First Edition)",
    "preface": preface_text.strip(),
    "stats": {
        "staves": len(clean_staves),
        "sentences": total_sents,
        "words": total_words,
        "original_plates": total_imgs,
    },
    "staves": clean_staves,
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"Saved {OUT_JSON} ({os.path.getsize(OUT_JSON)//1024} KB)")
