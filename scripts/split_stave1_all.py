import os, json, sys
sys.path.insert(0, r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader\scripts")
from split_flow_sheet import split_sheet

PWD = r"C:\Users\고보민\.aside\u\0\sessions\2026-12-25_60jbdbI24nYklLKf"
PROJ = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader"
PANELS_DIR = os.path.join(PROJ, "flow", "stave1", "panels")
os.makedirs(PANELS_DIR, exist_ok=True)

data = json.load(open(os.path.join(PROJ, "flow", "stave1", "sheets_2x2.json"), encoding="utf-8"))
newly_split = 0
for sh in data["sheets"]:
    raw = os.path.join(PWD, sh["sheetId"] + ".webp")
    if not os.path.exists(raw):
        continue
    outs = [os.path.join(PANELS_DIR, pid + ".jpg") for pid in sh["panelIds"]]
    if all(os.path.exists(o) for o in outs):
        continue
    # Pad to 4 slots if last sheet has <4 panels
    while len(outs) < 4:
        outs.append(None)
    saved = split_sheet(raw, outs, out_size=1024)
    newly_split += len(saved)

total_done = len([f for f in os.listdir(PANELS_DIR) if f.endswith(".jpg")])
print(f"Newly split: {newly_split} | TOTAL Stave 1 1:1 panels ready: {total_done} / 398")
