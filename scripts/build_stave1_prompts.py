"""
Builds Stave 1 (398 sentences -> 100 2x2 sheets) Flow Nano Banana 3 prompt manifest.
Strictly enforces:
  1. 1 sentence = 1 scene
  2. Location continuity across consecutive sentences (explicit scene arcs)
  3. Mentioned-only character exclusion (do NOT depict characters only spoken about)
  4. Dynamic cinematic camera angles
  5. 16:9 2x2 grid in left 86% + right 14% solid #FFFFFF watermark isolation + centered 1:1 safe framing
"""
import os
import json
import math
import re

PROJ = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader"
book = json.load(open(os.path.join(PROJ, "data", "book.json"), encoding="utf-8"))
chars = {c["id"]: c for c in json.load(open(os.path.join(PROJ, "data", "characters.json"), encoding="utf-8"))["characters"]}
locs = {l["id"]: l for l in json.load(open(os.path.join(PROJ, "data", "locations.json"), encoding="utf-8"))["locations"]}

stave1 = [s for s in book["staves"] if s["stave"] == 1][0]
sents = []
for blk in stave1["blocks"]:
    if blk["type"] == "paragraph":
        sents.extend(blk["sentences"])

ANGLES = [
    "extreme worm's-eye low-angle shot looking sharply upward with towering vertical lines",
    "dramatic 22-degree Dutch-tilt suspense angle with deep chiaroscuro shadows",
    "tight cinematic macro close-up with razor-shallow 35mm anamorphic depth of field",
    "over-the-shoulder foreground framing pulling deep into the atmospheric room",
    "vertiginous high bird's-eye top-down angle emphasizing stark Victorian isolation",
    "dynamic diagonal side-profile tracking shot cutting past blurred foreground objects",
    "high-contrast silhouette backlight shot glowing through dense freezing London fog",
    "wide sweeping 24mm anamorphic establishing shot with dramatic perspective lines",
    "intimate candle-flame foreground bokeh shot with warm flickering rim light on face",
    "voyeuristic frosted window-pane framing looking in from the icy dark street",
    "steep downward high-angle three-quarter shot compressing character against floorboards",
    "urgent handheld push-in medium close-up capturing raw micro-expression",
    "deep-focus split-diopter style composition linking foreground prop and rear figure",
    "low-slung floor-level angle skimming across worn oak boards and creeping shadows",
    "tight profile silhouette framed by dark Georgian doorway arch",
    "dramatic upward stairwell vantage spiraling into pitch-black darkness",
    "off-center rule-of-thirds negative-space composition swallowed by fog and gloom",
    "crisp three-quarter reverse-angle reaction shot lit by single trembling tallow flame",
    "dynamic whip-angle diagonal composition from below desk/table level",
    "atmospheric keyhole/threshold perspective peering into dim candlelit chamber",
    "imposing heroic low three-quarter angle with stark rim lighting",
    "cinematic telephoto compression shot stacking misty Victorian rooflines and streetlamps",
    "tight hand-and-prop insert angle (quill, coin, iron knocker, chain link, brass key)",
    "sweeping dramatic crane-down angle settling over snow-frosted cobblestones",
]

# Track Stave 1 spatial arc cleanly by narrative cues so location NEVER jumps randomly
def infer_location(idx, text, prev_loc):
    t = text.lower()
    # Opening dead-Marley exposition -> Cornhill / Counting-house exterior
    if idx <= 25:
        if "counting-house" in t or "clerk" in t or "coal" in t:
            return "LOC-01"
        return "LOC-02" if idx <= 12 else "LOC-01"
    if "fog" in t and ("cornhill" in t or "court" in t or "beggars" in t or "horses" in t or "link-boys" in t):
        return "LOC-02"
    if "outer door" in t or "knocker" in t or "pulled the key" in t or "street-door" in t:
        return "LOC-03"
    if "staircase" in t or "locomotive hearse" in t or "baluster" in t or "darkness was cheap" in t or "cellar" in t:
        return "LOC-04"
    if "dutch tile" in t or "dressing-gown" in t or "nightcap" in t or "gruel" in t or "bell" in t or "fireplace" in t or "bed" in t:
        return "LOC-05"
    # Monotonic arc progression guards (once inside chambers at night, stay inside LOC-05 unless street/outside mentioned)
    if idx >= 235:
        if "window" in t and ("phantoms" in t or "air was filled" in t):
            return "LOC-05"
        return "LOC-05"
    if idx >= 195 and prev_loc in ("LOC-03", "LOC-04"):
        return prev_loc
    if idx >= 150 and prev_loc == "LOC-02" and ("scrooge" in t or "clerk" in t):
        return "LOC-02"
    return prev_loc

def classify_presence(idx, text, loc_id):
    """Distinguish physically PRESENT characters vs MENTIONED-ONLY characters."""
    t = text.lower()
    present = []
    excluded = []

    scrooge_active = ("scrooge" in t or idx >= 26) and loc_id != "LOC-02"
    if "scrooge" in t or loc_id in ("LOC-01", "LOC-03", "LOC-04", "LOC-05"):
        present.append("CHAR-01")

    # Bob Cratchit is ONLY physically present in Counting-House (LOC-01) before closing time (~idx 175)
    if loc_id == "LOC-01" and idx < 180 and any(k in t for k in ("clerk", "bob", "cratchit", "stool", "cell", "candle", "copying", "comforter")):
        present.append("CHAR-02")
    elif any(k in t for k in ("clerk", "bob", "cratchit")) and loc_id != "LOC-01":
        excluded.append("Bob Cratchit (mentioned only, not physically in this room)")

    # Fred (Nephew) visits Counting-House between roughly idx 42 and 115
    if loc_id == "LOC-01" and 40 <= idx <= 120 and any(k in t for k in ("nephew", "fred", "merry christmas", "humbug", "he said")):
        present.append("CHAR-03")
    elif "nephew" in t or "fred" in t:
        excluded.append("Fred (mentioned only, not present)")

    # Portly Gentlemen visit Counting-House between ~idx 115 and 160
    if loc_id == "LOC-01" and 112 <= idx <= 165 and any(k in t for k in ("gentlemen", "gentleman", "portly", "prisons", "workhouses", "poor")):
        present.append("CHAR-05")

    # Marley's Ghost ONLY physically enters starting inside LOC-05 (or face on knocker in LOC-03)
    marley_words = ("marley", "ghost", "apparition", "chain", "bandage", "jaw", "spirit", "partner", "spectre")
    if any(k in t for k in marley_words):
        if loc_id == "LOC-05" and idx >= 235:
            present.append("CHAR-04")
        elif loc_id == "LOC-03" and "knocker" in t:
            present.append("CHAR-04")  # ghostly face morph in knocker ONLY
        else:
            excluded.append("Jacob Marley (ONLY mentioned in narration/dialogue — do NOT show him physically standing in the scene)")

    # Never draw generic mentioned people (Hamlet, Cain, Pharaoh, prisoners, etc.)
    for term, label in [("hamlet", "Hamlet"), ("cain", "Cain"), ("pharaoh", "Pharaoh"), ("union workhouse", "workhouse inmates"), ("prisons", "prisoners")]:
        if term in t:
            excluded.append(f"{label} (literary/dialogue allusion only, do NOT depict)")

    # Deduplicate preserving order
    present = list(dict.fromkeys(present))
    return present, excluded

STYLE_LOCK = (
    "Photorealistic 1843 Victorian London live-action cinema film still, "
    "shot on 35mm film grain, anamorphic depth of field, natural candle/gaslight/fog lighting, "
    "zero CGI sheen, zero modern objects, zero text, zero watermark inside panels"
)

scenes = []
prev_loc = "LOC-02"
for idx, s in enumerate(sents, start=1):
    loc_id = infer_location(idx, s["text"], prev_loc)
    prev_loc = loc_id
    present, excluded = classify_presence(idx, s["text"], loc_id)
    angle = ANGLES[(idx - 1) % len(ANGLES)]
    loc = locs[loc_id]

    char_desc = []
    for cid in present:
        c = chars[cid]
        state = "nightclothes" if (cid == "CHAR-01" and loc_id == "LOC-05" and idx >= 210) else list(c["costumeStates"].keys())[0]
        char_desc.append(f"{c['name']} ({c['age']}, {c['heightCm']}cm, {c['faceLock'][:110]}; wearing {c['costumeStates'][state][:80]})")

    scenes.append({
        "sentenceIndex": idx,
        "id": s["id"],
        "stave": 1,
        "paragraph": s["paragraph"],
        "text": s["text"],
        "locationId": loc_id,
        "locationName": loc["name"],
        "cameraAngle": angle,
        "presentCharacters": present,
        "excludedMentions": excluded,
        "imageFile": f"flow/stave1/panels/{s['id']}.jpg",
        "panelPrompt": (
            f"[{angle}, centered 1:1 safe composition] "
            f"SET: {loc['name']} ({loc['timeWeather']}; {loc['lighting']}). "
            f"ACTION FROM SENTENCE: \"{s['text'][:220]}\". "
            f"CHARACTERS PRESENT: {'; '.join(char_desc) if char_desc else 'EMPTY atmospheric shot (no characters visible)'}. "
            + (f"STRICTLY DO NOT SHOW: {', '.join(excluded)}." if excluded else "")
        ).strip(),
    })

# Group into 2x2 sheets (4 panels per sheet -> 100 sheets for 398 sentences)
sheets = []
num_sheets = math.ceil(len(scenes) / 4)
for si in range(num_sheets):
    batch = scenes[si * 4:(si + 1) * 4]
    labels = ["TOP-LEFT", "TOP-RIGHT", "BOTTOM-LEFT", "BOTTOM-RIGHT"]
    panel_lines = []
    for j in range(4):
        if j < len(batch):
            panel_lines.append(f"{labels[j]} PANEL ({batch[j]['id']}): {batch[j]['panelPrompt']}")
        else:
            panel_lines.append(f"{labels[j]} PANEL: solid pure white #FFFFFF blank unused panel.")
    sheet_prompt = (
        f"2x2 grid cinematic storyboard sheet positioned strictly inside the LEFT 86% of a 16:9 canvas, "
        f"with a clean solid pure white (#FFFFFF) vertical empty margin occupying the RIGHT 14% of the canvas "
        f"(for watermark isolation), separated by crisp thin white center divider lines. "
        f"Keep each panel's main subject centered inside a 1:1 square safe zone. "
        f"GLOBAL STYLE: {STYLE_LOCK}.\n" + "\n".join(panel_lines)
    )
    sheets.append({
        "sheetIndex": si + 1,
        "sheetId": f"stave1_sheet_{si+1:03d}",
        "tabSlot": (si % 10) + 1,  # 10-tab Aside FLOW rotation
        "panelIds": [b["id"] for b in batch],
        "locations": list(dict.fromkeys(b["locationId"] for b in batch)),
        "prompt": sheet_prompt,
    })

out_scenes = os.path.join(PROJ, "flow", "stave1", "scenes.json")
out_sheets = os.path.join(PROJ, "flow", "stave1", "sheets_2x2.json")
with open(out_scenes, "w", encoding="utf-8") as f:
    json.dump({"stave": 1, "totalSentences": len(scenes), "scenes": scenes}, f, ensure_ascii=False, indent=2)
with open(out_sheets, "w", encoding="utf-8") as f:
    json.dump({"stave": 1, "model": "Nano Banana 3", "aspectRatio": "16:9", "tabCount": 10,
               "watermarkMargin": "right 14% #FFFFFF", "totalSheets": len(sheets), "sheets": sheets},
              f, ensure_ascii=False, indent=2)

# Stats
loc_counts = {}
excl_count = sum(1 for sc in scenes if sc["excludedMentions"])
for sc in scenes:
    loc_counts[sc["locationId"]] = loc_counts.get(sc["locationId"], 0) + 1

print(f"Stave 1 scenes: {len(scenes)} | 2x2 sheets: {len(sheets)} (10-tab rotation)")
print(f"Scenes with explicit 'mentioned-only' exclusion guards: {excl_count}")
print("Location distribution:", loc_counts)
