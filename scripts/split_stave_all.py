"""
Splits all 2x2 Flow raw sheets for Stave N from Aside pwd into watermark-free 1024x1024 (1:1) panels
at flow/stave{N}/panels/sXXXX.jpg using split_flow_sheet.py (89% reverse scan + center divider + max_trim=220).
"""
import os
import sys
import json

PROJ = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader"
ASIDE_PWD = r"C:\Users\고보민\.aside\u\0\sessions\2026-12-26_DLEXA0OEyHdXbZSI"
sys.path.insert(0, os.path.join(PROJ, "scripts"))
import split_flow_sheet

def process_stave(stave_num):
    sheets_json = os.path.join(PROJ, "flow", f"stave{stave_num}", "sheets_2x2.json")
    raw_dir = os.path.join(ASIDE_PWD, f"raw_stave{stave_num}")
    panels_dir = os.path.join(PROJ, "flow", f"stave{stave_num}", "panels")
    os.makedirs(panels_dir, exist_ok=True)

    data = json.load(open(sheets_json, encoding="utf-8"))
    missing_sheets = []
    saved_total = 0

    for sh in data["sheets"]:
        raw_path = os.path.join(raw_dir, f"{sh['sheetId']}.jpg")
        if not os.path.exists(raw_path):
            missing_sheets.append(sh["sheetId"])
            continue
        outs = [os.path.join(panels_dir, f"{pid}.jpg") for pid in sh["panelIds"]]
        while len(outs) < 4:
            outs.append(None)
        res = split_flow_sheet.split_sheet(raw_path, outs, out_size=1024)
        saved_total += len(res)

    all_panels = [os.path.join(panels_dir, f) for f in os.listdir(panels_dir) if f.endswith(".jpg")]
    min_kb = min((os.path.getsize(p) // 1024 for p in all_panels), default=0)
    print(f"[Stave {stave_num}] Split {saved_total} panels | Total in dir: {len(all_panels)} | Min size: {min_kb} KB | Missing sheets: {len(missing_sheets)}")
    if missing_sheets:
        print("  Missing:", missing_sheets)

if __name__ == "__main__":
    st = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    process_stave(st)
