"""
Builds Staves 2, 3, 4, and 5 (1,355 sentences -> 341 2x2 sheets) Flow Nano Banana 3 prompt manifests.
Strictly enforces:
  1. 1 sentence = 1 scene (100% coverage of every sentence in book.json)
  2. Monotonic narrative location continuity across LOC-01..LOC-20 (zero random background jumps)
  3. Strict physically-PRESENT vs MENTIONED-ONLY character exclusion across CHAR-01..CHAR-26
  4. 24 diverse, ultra-dynamic cinematic camera angles
  5. 16:9 2x2 grid in LEFT 86% + RIGHT 14% solid #FFFFFF watermark isolation + centered 1:1 safe framing
"""
import os
import json
import math

PROJ = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader"
book = json.load(open(os.path.join(PROJ, "data", "book.json"), encoding="utf-8"))
chars = {c["id"]: c for c in json.load(open(os.path.join(PROJ, "data", "characters.json"), encoding="utf-8"))["characters"]}
locs = {l["id"]: l for l in json.load(open(os.path.join(PROJ, "data", "locations.json"), encoding="utf-8"))["locations"]}

ANGLES = [
    "extreme worm's-eye low-angle shot looking sharply upward with towering vertical lines",
    "dramatic 22-degree Dutch-tilt suspense angle with deep chiaroscuro shadows",
    "tight cinematic macro close-up with razor-shallow 35mm anamorphic depth of field",
    "over-the-shoulder foreground framing pulling deep into the atmospheric room",
    "vertiginous high bird's-eye top-down angle emphasizing stark Victorian scale",
    "dynamic diagonal side-profile tracking shot cutting past blurred foreground objects",
    "high-contrast silhouette backlight shot glowing through dense winter mist",
    "wide sweeping 24mm anamorphic establishing shot with dramatic perspective lines",
    "intimate candle-flame foreground bokeh shot with warm flickering rim light on face",
    "voyeuristic frosted window-pane framing looking in from the icy snowy exterior",
    "steep downward high-angle three-quarter shot compressing character against floorboards",
    "urgent handheld push-in medium close-up capturing raw micro-expression",
    "deep-focus split-diopter style composition linking foreground prop and rear figure",
    "low-slung floor-level angle skimming across worn oak boards and creeping shadows",
    "tight profile silhouette framed by dark Georgian doorway arch",
    "dramatic upward crane-tilt vantage rising toward towering shadows and light",
    "off-center rule-of-thirds negative-space composition steeped in mood and atmosphere",
    "crisp three-quarter reverse-angle reaction shot lit by warm hearth or spectral glow",
    "dynamic whip-angle diagonal composition from below desk/table level",
    "atmospheric threshold doorway perspective peering into the luminous chamber",
    "imposing heroic low three-quarter angle with stark rim lighting",
    "cinematic telephoto compression shot stacking misty Victorian rooflines and streetlamps",
    "tight hand-and-prop insert angle (candle snuffer, crutch, ledger, coin, gravestone, turkey)",
    "sweeping dramatic crane-down angle settling over snow-frosted Victorian cobblestones",
]

STYLE_LOCK = (
    "Photorealistic 1843 Victorian London live-action cinema film still, "
    "shot on 35mm film grain, anamorphic depth of field, natural candle/gaslight/hearth/snow lighting, "
    "zero CGI sheen, zero modern objects, zero text, zero watermark inside panels"
)

MENTIONED_ALLUSIONS = [
    ("ali baba", "Ali Baba (storybook allusion only, do NOT depict)"),
    ("valentine", "Valentine & Orson (storybook allusion only, do NOT depict)"),
    ("orson", "Valentine & Orson (storybook allusion only, do NOT depict)"),
    ("robinson crusoe", "Robinson Crusoe (storybook allusion only, do NOT depict)"),
    ("friday", "Robinson Crusoe's Friday (storybook allusion only, do NOT depict)"),
    ("hamlet", "Hamlet (literary allusion only, do NOT depict)"),
    ("dunstan", "Saint Dunstan (folklore allusion only, do NOT depict)"),
    ("cain", "Cain (biblical allusion only, do NOT depict)"),
    ("pharaoh", "Pharaoh (biblical allusion only, do NOT depict)"),
    ("solomon", "King Solomon (biblical allusion only, do NOT depict)"),
    ("workhouse", "workhouse inmates (mentioned only, do NOT depict)"),
    ("prison", "prisoners (mentioned only, do NOT depict)"),
]

def infer_stave2(idx, text, prev_loc):
    t = text.lower()
    # Monotonic arc: LOC-05 (Bedchamber) -> LOC-06 (Country Road & Boarding School) -> LOC-07 (Fezziwig Warehouse) -> LOC-08 (Belle's Parlor / Breakup) -> LOC-05 (Back in Bedchamber)
    if idx <= 85:
        if any(k in t for k in ("country road", "open country", "market-town", "bridge", "winding river", "school")):
            return "LOC-06"
        return "LOC-05"
    if prev_loc == "LOC-05" and idx < 340:
        if any(k in t for k in ("country", "road", "school", "boys", "ponies", "chaise", "schoolmaster", "fan")):
            return "LOC-06"
    if prev_loc == "LOC-06":
        if any(k in t for k in ("warehouse", "fezziwig", "fiddler", "shutters", "ball", "apprentice", "dick wilkins", "clear away")):
            return "LOC-07"
    if prev_loc == "LOC-07":
        if any(k in t for k in ("fair young girl", "mourning-dress", "golden", "idol", "dowerless", "contract", "belle", "husband", "children", "parlour", "parlor")):
            return "LOC-08"
    if idx >= 335 and any(k in t for k in ("extinguisher", "cap", "bed", "bedroom", "pillow", "heavy sleep", "exhausted", "sank")):
        return "LOC-05"
    return prev_loc

def present_stave2(idx, text, loc_id):
    t = text.lower()
    present = ["CHAR-01"]
    excluded = []
    if idx >= 35 and idx <= 360:
        present.append("CHAR-06")  # Ghost of Christmas Past
    if loc_id == "LOC-06":
        if any(k in t for k in ("boy", "lonely", "reading", "desk", "ebenezer", "young", "himself", "child", "school")):
            present.append("CHAR-09")
        if any(k in t for k in ("fan", "sister", "little girl", "darted", "father is so much kinder")):
            present.append("CHAR-10")
        if "nephew" in t or "fred" in t:
            excluded.append("Fred (mentioned only as Fan's future son — NOT physically present)")
    elif loc_id == "LOC-07":
        present.append("CHAR-09")
        if any(k in t for k in ("fezziwig", "old gentleman", "wig", "organ", "clear away", "yo ho")):
            present.append("CHAR-11")
        if any(k in t for k in ("mrs. fezziwig", "vast substantial smile", "daughters", "dance", "ball")):
            present.append("CHAR-12")
        if any(k in t for k in ("dick", "wilkins", "apprentice")):
            present.append("CHAR-19")
        if any(k in t for k in ("fiddler", "violin", "music", "tune", "sir roger")):
            present.append("CHAR-20")
    elif loc_id == "LOC-08":
        if idx < 285:
            present.append("CHAR-09")
            present.append("CHAR-13")
        else:
            present.append("CHAR-13")  # Belle with her later happy family
            if "scrooge" in t and "partner" in t:
                excluded.append("Old Scrooge at counting-house (only spoken about by Belle's husband — NOT physically in the parlor)")
    if "marley" in t:
        excluded.append("Jacob Marley (mentioned only — NOT physically present)")
    for term, lbl in MENTIONED_ALLUSIONS:
        if term in t:
            excluded.append(lbl)
    return list(dict.fromkeys(present)), excluded

def infer_stave3(idx, text, prev_loc):
    t = text.lower()
    # Monotonic arc: LOC-05 (Bedchamber -> Transformed Sitting-Room) -> LOC-09 (London Market Streets) -> LOC-10 (Cratchit Home)
    # -> LOC-11 (Moor Miners' Cottage) -> LOC-12 (Lighthouse & Ship) -> LOC-13 (Fred's Party) -> LOC-20 (Almshouse/Hospital/Jail & Ignorance/Want)
    if idx <= 65:
        return "LOC-05"
    if prev_loc == "LOC-05":
        if any(k in t for k in ("streets", "snow", "poulterers", "grocers", "bakers", "shop", "church", "bell", "market", "people")):
            return "LOC-09"
    if prev_loc == "LOC-09":
        if any(k in t for k in ("cratchit", "mrs. cratchit", "belinda", "peter", "martha", "tiny tim", "goose", "four-roomed", "hearth", "pudding")):
            return "LOC-10"
    if prev_loc == "LOC-10":
        if any(k in t for k in ("moor", "bleak", "desert", "granite", "miners", "hut", "cottage", "old man and woman")):
            return "LOC-11"
    if prev_loc == "LOC-11":
        if any(k in t for k in ("sea", "lighthouse", "reef", "ocean", "ship", "helmsman", "waves", "storm")):
            return "LOC-12"
    if prev_loc == "LOC-12":
        if any(k in t for k in ("nephew", "fred", "niece", "topper", "plump sister", "harp", "blind-man", "yes and no", "laugh", "parlour", "drawing-room")):
            return "LOC-13"
    if prev_loc == "LOC-13" and idx >= 335:
        if any(k in t for k in ("almshouse", "hospital", "jail", "gaol", "ignorance", "want", "wretched", "wolfish", "claw", "robe", "bell struck twelve", "midnight")):
            return "LOC-20"
    return prev_loc

def present_stave3(idx, text, loc_id):
    t = text.lower()
    present = ["CHAR-01"]
    excluded = []
    if idx >= 22:
        present.append("CHAR-07")  # Ghost of Christmas Present
    if loc_id == "LOC-10":
        if any(k in t for k in ("bob", "cratchit", "father", "clerk", "toast")):
            present.append("CHAR-02")
        if any(k in t for k in ("mrs. cratchit", "wife", "mother", "ribbons", "pudding", "gravy")):
            present.append("CHAR-14")
        if any(k in t for k in ("tiny tim", "tim", "crutch", "iron frame", "god bless")):
            present.append("CHAR-15")
        if any(k in t for k in ("peter", "martha", "belinda", "young cratchits", "two smaller", "children")):
            present.append("CHAR-16")
    elif loc_id == "LOC-13":
        if any(k in t for k in ("fred", "nephew", "he said", "laugh")):
            present.append("CHAR-03")
        if any(k in t for k in ("niece", "wife", "harp", "music")):
            present.append("CHAR-21")
        if any(k in t for k in ("topper", "blind-man", "bachelor")):
            present.append("CHAR-22")
        if any(k in t for k in ("plump sister", "lace tucker", "sister")):
            present.append("CHAR-23")
        if "scrooge" in t and any(k in t for k in ("uncle", "said fred", "said his niece", "animal", "savage")):
            pass  # Scrooge is invisibly watching with the Spirit; keep CHAR-01 as ghostly observer
    elif loc_id == "LOC-20":
        if any(k in t for k in ("ignorance", "want", "two children", "boy", "girl", "wretched", "yellow", "meagre", "wolfish", "claw", "robe")):
            present.append("CHAR-17")
    if "marley" in t:
        excluded.append("Jacob Marley (mentioned only — NOT physically present)")
    for term, lbl in MENTIONED_ALLUSIONS:
        if term in t:
            excluded.append(lbl)
    return list(dict.fromkeys(present)), excluded

def infer_stave4(idx, text, prev_loc):
    t = text.lower()
    # Monotonic arc: LOC-14 (Royal Exchange / Merchants) -> LOC-15 (Old Joe's Rag-and-Bone Shop) -> LOC-05 (Dark Unwatched Deathbed)
    # -> LOC-18 (Caroline's Debtor Room) -> LOC-10 (Grieving Cratchit Home) -> LOC-16 (Overgrown Churchyard) -> LOC-05 (Bedpost Awakening)
    if idx <= 15:
        return "LOC-14"
    if prev_loc == "LOC-14":
        if any(k in t for k in ("obscure part of the town", "beetling shop", "old joe", "rag", "iron", "bones", "charwoman", "laundress", "undertaker", "bundle", "curtains")):
            return "LOC-15"
    if prev_loc == "LOC-15":
        if any(k in t for k in ("dark", "bare", "unwatched", "plundered", "bereft", "bed", "sheet", "corpse", "dead man")):
            return "LOC-05"
    if prev_loc == "LOC-05" and idx >= 180 and idx < 340:
        if any(k in t for k in ("caroline", "husband", "creditor", "debt", "merciless", "soften", "mother and her children")):
            return "LOC-18"
    if prev_loc == "LOC-18":
        if any(k in t for k in ("cratchit", "mrs. cratchit", "bob", "peter", "tiny tim", "quiet", "very quiet", "sewing", "green", "burial-place")):
            return "LOC-10"
    if prev_loc == "LOC-10":
        if any(k in t for k in ("churchyard", "walled in", "weeds", "graves", "headstone", "tombstone", "neglected grave", "ebenezer scrooge", "stone")):
            return "LOC-16"
    if idx >= 365 and any(k in t for k in ("bedpost", "dwindled", "collapsed", "shrunk")):
        return "LOC-05"
    return prev_loc

def present_stave4(idx, text, loc_id):
    t = text.lower()
    present = ["CHAR-01", "CHAR-08"]  # Scrooge & Ghost of Christmas Yet to Come
    excluded = []
    if loc_id == "LOC-15":
        if any(k in t for k in ("old joe", "joe", "grey-haired rascal", "dilber", "charwoman", "laundress", "bundle", "curtains", "blankets", "brooch")):
            present.append("CHAR-18")
        if any(k in t for k in ("undertaker", "faded black", "buttons", "pencil-case")):
            present.append("CHAR-24")
    elif loc_id == "LOC-18":
        present.append("CHAR-25")
    elif loc_id == "LOC-10":
        if any(k in t for k in ("bob", "cratchit", "father")):
            present.append("CHAR-02")
        if any(k in t for k in ("mrs. cratchit", "mother", "wife", "sewing")):
            present.append("CHAR-14")
        if any(k in t for k in ("peter", "children", "little cratchits")):
            present.append("CHAR-16")
        if "tiny tim" in t or "tim" in t:
            excluded.append("Tiny Tim (deceased in this future vision — ONLY spoken about in grief, do NOT show him alive)")
    elif loc_id == "LOC-16":
        if "tiny tim" in t:
            excluded.append("Tiny Tim (mentioned only, not physically in churchyard)")
    if "marley" in t:
        excluded.append("Jacob Marley (mentioned only — NOT physically present)")
    for term, lbl in MENTIONED_ALLUSIONS:
        if term in t:
            excluded.append(lbl)
    return list(dict.fromkeys(present)), excluded

def infer_stave5(idx, text, prev_loc):
    t = text.lower()
    # Monotonic arc: LOC-05 (Bedchamber Joyous Awakening) -> LOC-09 (Christmas Morning Streets / Turkey Boy / Charity Gentleman)
    # -> LOC-19 (Church) -> LOC-13 (Fred's Dining Room) -> LOC-01 (Counting-House Next Morning with Bob)
    if idx <= 95:
        if any(k in t for k in ("dressed himself", "all in his best", "into the streets", "walking", "portly gentleman", "church")):
            return "LOC-09"
        return "LOC-05"
    if prev_loc == "LOC-05":
        if any(k in t for k in ("streets", "dressed", "portly gentleman", "walked", "patted", "children")):
            return "LOC-09"
    if prev_loc == "LOC-09":
        if any(k in t for k in ("went to church", "church")):
            return "LOC-19"
        if any(k in t for k in ("nephew's house", "fred", "knocked at the door", "dining-room", "niece")):
            return "LOC-13"
    if prev_loc == "LOC-19":
        if any(k in t for k in ("nephew", "fred", "door", "dining-room", "niece", "wonderful party")):
            return "LOC-13"
    if prev_loc in ("LOC-13", "LOC-09") and idx >= 150:
        if any(k in t for k in ("office", "counting-house", "bob", "clerk", "tank", "stool", "late", "salary", "coal-scuttle", "waistcoat")):
            return "LOC-01"
    return prev_loc

def present_stave5(idx, text, loc_id):
    t = text.lower()
    present = ["CHAR-01"]
    excluded = []
    if loc_id == "LOC-05":
        if any(k in t for k in ("boy", "sunday clothes", "poulterer", "turkey", "shilling", "half-a-crown", "cab")):
            present.append("CHAR-26")
        if "bob" in t or "cratchit" in t or "tiny tim" in t:
            excluded.append("Bob Cratchit / Tiny Tim (only spoken about for the surprise turkey — NOT physically in Scrooge's bedroom)")
    elif loc_id == "LOC-09":
        if any(k in t for k in ("portly gentleman", "gentleman", "back-payments", "munificence")):
            present.append("CHAR-05")
    elif loc_id == "LOC-13":
        if any(k in t for k in ("fred", "nephew", "uncle")):
            present.append("CHAR-03")
        if any(k in t for k in ("niece", "wife", "topper", "party", "guests")):
            present.append("CHAR-21")
    elif loc_id == "LOC-01":
        if any(k in t for k in ("bob", "cratchit", "clerk", "tank", "stool", "salary", "coal")):
            present.append("CHAR-02")
        if "tiny tim" in t and idx >= 195:
            present.append("CHAR-15")  # Final epilogue warmth with Tiny Tim
    if "marley" in t or "ghost" in t or "spirits" in t:
        excluded.append("Ghosts / Marley (only remembered in joy — NOT physically present in Stave 5)")
    for term, lbl in MENTIONED_ALLUSIONS:
        if term in t:
            excluded.append(lbl)
    return list(dict.fromkeys(present)), excluded

STAVE_HANDLERS = {
    2: ("LOC-05", infer_stave2, present_stave2),
    3: ("LOC-05", infer_stave3, present_stave3),
    4: ("LOC-14", infer_stave4, present_stave4),
    5: ("LOC-05", infer_stave5, present_stave5),
}

def pick_costume_state(cid, stave_num, loc_id, idx):
    c = chars[cid]
    keys = list(c["costumeStates"].keys())
    if cid == "CHAR-01":
        if stave_num in (2, 3, 4) and "nightclothes" in c["costumeStates"]:
            return "nightclothes"
        if stave_num == 5 and idx <= 95 and "nightclothes" in c["costumeStates"]:
            return "nightclothes"
        if stave_num == 5 and idx > 95 and "redeemed" in c["costumeStates"]:
            return "redeemed"
    return keys[0]

for stave_num in (2, 3, 4, 5):
    st_data = [s for s in book["staves"] if s["stave"] == stave_num][0]
    sents = []
    for blk in st_data["blocks"]:
        if blk["type"] == "paragraph":
            sents.extend(blk["sentences"])

    init_loc, loc_fn, pres_fn = STAVE_HANDLERS[stave_num]
    prev_loc = init_loc
    scenes = []

    for idx, s in enumerate(sents, start=1):
        loc_id = loc_fn(idx, s["text"], prev_loc)
        prev_loc = loc_id
        present, excluded = pres_fn(idx, s["text"], loc_id)
        angle = ANGLES[(idx + stave_num * 5) % len(ANGLES)]
        loc = locs[loc_id]

        char_desc = []
        for cid in present:
            c = chars[cid]
            state = pick_costume_state(cid, stave_num, loc_id, idx)
            char_desc.append(
                f"{c['name']} ({c['age']}, {c['heightCm']}cm, {c['faceLock'][:105]}; wearing {c['costumeStates'][state][:75]})"
            )

        scenes.append({
            "sentenceIndex": idx,
            "id": s["id"],
            "stave": stave_num,
            "paragraph": s["paragraph"],
            "text": s["text"],
            "locationId": loc_id,
            "locationName": loc["name"],
            "cameraAngle": angle,
            "presentCharacters": present,
            "excludedMentions": excluded,
            "imageFile": f"flow/stave{stave_num}/panels/{s['id']}.jpg",
            "panelPrompt": (
                f"[{angle}, centered 1:1 safe composition] "
                f"SET: {loc['name']} ({loc['timeWeather']}; {loc['lighting']}). "
                f"ACTION FROM SENTENCE: \"{s['text'][:210]}\". "
                f"CHARACTERS PRESENT: {'; '.join(char_desc) if char_desc else 'EMPTY atmospheric shot (no characters visible)'}. "
                + (f"STRICTLY DO NOT SHOW: {', '.join(excluded)}." if excluded else "")
            ).strip(),
        })

    sheets = []
    num_sheets = math.ceil(len(scenes) / 4)
    labels = ["TOP-LEFT", "TOP-RIGHT", "BOTTOM-LEFT", "BOTTOM-RIGHT"]
    for si in range(num_sheets):
        batch = scenes[si * 4:(si + 1) * 4]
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
            "sheetId": f"stave{stave_num}_sheet_{si+1:03d}",
            "tabSlot": (si % 10) + 1,
            "panelIds": [b["id"] for b in batch],
            "locations": list(dict.fromkeys(b["locationId"] for b in batch)),
            "prompt": sheet_prompt,
        })

    out_dir = os.path.join(PROJ, "flow", f"stave{stave_num}")
    os.makedirs(os.path.join(out_dir, "panels"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "raw_sheets"), exist_ok=True)
    with open(os.path.join(out_dir, "scenes.json"), "w", encoding="utf-8") as f:
        json.dump({"stave": stave_num, "totalSentences": len(scenes), "scenes": scenes}, f, ensure_ascii=False, indent=2)
    with open(os.path.join(out_dir, "sheets_2x2.json"), "w", encoding="utf-8") as f:
        json.dump({
            "stave": stave_num, "model": "Nano Banana 3", "aspectRatio": "16:9", "tabCount": 10,
            "watermarkMargin": "right 14% #FFFFFF", "totalSheets": len(sheets), "sheets": sheets
        }, f, ensure_ascii=False, indent=2)

    loc_counts = {}
    for sc in scenes:
        loc_counts[sc["locationId"]] = loc_counts.get(sc["locationId"], 0) + 1
    excl_cnt = sum(1 for sc in scenes if sc["excludedMentions"])
    print(f"Stave {stave_num}: {len(scenes)} scenes -> {len(sheets)} 2x2 sheets | excl guards: {excl_cnt} | locs: {loc_counts}")
