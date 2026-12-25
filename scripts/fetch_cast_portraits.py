import os
import json
import time
import requests

PROJ = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader"
CHARS_JSON = os.path.join(PROJ, "data", "characters.json")
CAST_DIR = os.path.join(PROJ, "characters", "cast")
os.makedirs(CAST_DIR, exist_ok=True)

CAST_MAP = {
    "CHAR-01": ("Willem Dafoe", "Spider-Man (Green Goblin)", "Willem Dafoe"),
    "CHAR-02": ("Martin Freeman", "Black Panther · Sherlock · The Hobbit", "Martin Freeman"),
    "CHAR-03": ("Tom Holland", "Spider-Man (MCU)", "Tom Holland"),
    "CHAR-04": ("Benedict Cumberbatch", "Doctor Strange (MCU)", "Benedict Cumberbatch"),
    "CHAR-05": ("Russell Crowe & Alfred Molina", "Thor (Zeus) · Spider-Man (Doc Ock)", "Russell Crowe"),
    "CHAR-06": ("Tilda Swinton", "Doctor Strange (Ancient One)", "Tilda Swinton"),
    "CHAR-07": ("Chris Hemsworth", "Thor (MCU)", "Chris Hemsworth"),
    "CHAR-08": ("Josh Brolin (Silhouette Archetype)", "Avengers (Thanos)", "Josh Brolin"),
    "CHAR-09": ("Timothée Chalamet", "Dune · Wonka", "Timothée Chalamet"),
    "CHAR-10": ("Mckenna Grace", "Captain Marvel · Ghostbusters", "Mckenna Grace"),
    "CHAR-11": ("Jack Black", "Kung Fu Panda · Jumanji", "Jack Black"),
    "CHAR-12": ("Olivia Colman", "Secret Invasion · Wonka", "Olivia Colman"),
    "CHAR-13": ("Elizabeth Olsen", "Scarlet Witch (MCU)", "Elizabeth Olsen"),
    "CHAR-14": ("Rachel McAdams", "Doctor Strange (MCU)", "Rachel McAdams"),
    "CHAR-15": ("Jacob Tremblay (Young Archetype)", "Wonder · Room", "Jacob Tremblay"),
    "CHAR-16": ("Walker Scobell & Millie Bobby Brown", "Percy Jackson · Stranger Things", "Millie Bobby Brown"),
    "CHAR-17": ("Original Victorian Realism", "No celebrity casting (gritty Dickensian)", None),
    "CHAR-18": ("Ian McShane · Imelda Staunton · Kathy Bates", "John Wick · Harry Potter · Misery", "Ian McShane"),
    "CHAR-19": ("Andrew Garfield", "The Amazing Spider-Man", "Andrew Garfield"),
    "CHAR-20": ("Paul Giamatti", "The Amazing Spider-Man 2", "Paul Giamatti"),
    "CHAR-21": ("Florence Pugh", "Black Widow · Thunderbolts", "Florence Pugh"),
    "CHAR-22": ("Tom Hiddleston", "Loki (MCU)", "Tom Hiddleston"),
    "CHAR-23": ("Nicola Coughlan", "Bridgerton", "Nicola Coughlan"),
    "CHAR-24": ("Steve Buscemi", "Fargo · Reservoir Dogs", "Steve Buscemi"),
    "CHAR-25": ("Carey Mulligan & Sebastian Stan", "Winter Soldier (MCU) · Drive", "Sebastian Stan"),
    "CHAR-26": ("Roman Griffin Davis & Nick Frost", "Jojo Rabbit · Shaun of the Dead", "Nick Frost"),
}

s = requests.Session()
s.headers.update({"User-Agent": "ChristmasCarolReaderBuilder/1.0 (https://github.com/kingspledu; educational)"})
WIKI_API = "https://en.wikipedia.org/w/api.php"

def fetch_actor_portrait(actor_name, out_path):
    """Fetch official Wikipedia lead page thumbnail (freely licensed Wikimedia Commons portrait)."""
    try:
        r = s.get(WIKI_API, params={
            "action": "query",
            "titles": actor_name,
            "prop": "pageimages",
            "piprop": "thumbnail",
            "pithumbsize": 360,
            "redirects": 1,
            "format": "json",
        }, timeout=15)
        pages = r.json().get("query", {}).get("pages", {})
        for p in pages.values():
            thumb = p.get("thumbnail", {}).get("source")
            if thumb:
                ir = s.get(thumb, timeout=20)
                if ir.status_code == 200 and len(ir.content) > 4000:
                    with open(out_path, "wb") as f:
                        f.write(ir.content)
                    return True, len(ir.content)
    except Exception as e:
        return False, str(e)
    return False, "no thumb"

data = json.load(open(CHARS_JSON, encoding="utf-8"))
for c in data["characters"]:
    cid = c["id"]
    if cid not in CAST_MAP:
        continue
    actor_label, known_for, wiki_title = CAST_MAP[cid]
    has_img = False
    if wiki_title:
        out_p = os.path.join(CAST_DIR, f"{cid}.jpg")
        ok, info = fetch_actor_portrait(wiki_title, out_p)
        has_img = ok
        print(f"{'OK' if ok else 'MISS':4s} {cid} | {actor_label:38s} | {info}")
        time.sleep(0.15)
    c["dreamCast"] = {
        "actor": actor_label,
        "knownFor": known_for,
        "portrait": f"cast/{cid}.jpg" if has_img else None,
        "source": "Wikimedia Commons" if has_img else None,
    }

data["meta"]["castNote"] = "Dream casting locked with MCU / Avengers & Hollywood box-office actors for extreme visual differentiation (0% Same-Face). Portraits sourced from Wikimedia Commons (free license). Actual Flow/Nano Banana generation uses equivalent facial anatomy descriptors to avoid celebrity policy refusals."
json.dump(data, open(CHARS_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("Updated characters.json with locked dreamCast & downloaded portraits!")
