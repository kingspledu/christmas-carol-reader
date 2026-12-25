import json, os, math
p = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader"
locs = json.load(open(os.path.join(p, "data", "locations.json"), encoding="utf-8"))["locations"]
ANGLES = [
    "dramatic low-angle wide 24mm anamorphic establishing shot",
    "sweeping high three-quarter architectural angle with chiaroscuro lighting",
    "atmospheric deep-focus doorway/threshold perspective pulling into the room",
    "cinematic diagonal perspective shot with rich volumetric fog and light rays",
]
STYLE = (
    "Photorealistic 1843 Victorian London live-action cinema film still, shot on 35mm film grain, "
    "ARRI anamorphic lens, natural candle/gaslight/winter lighting, EMPTY SET (no people), "
    "zero CGI, zero text, zero watermark inside panels"
)
sheets = []
for si in range(math.ceil(len(locs) / 4)):
    batch = locs[si * 4:(si + 1) * 4]
    labels = ["TOP-LEFT", "TOP-RIGHT", "BOTTOM-LEFT", "BOTTOM-RIGHT"]
    lines = []
    for j, l in enumerate(batch):
        ang = ANGLES[(si * 4 + j) % len(ANGLES)]
        props = ", ".join(l["fixedProps"])
        lines.append(
            f"{labels[j]} PANEL ({l['id']}): [{ang}, centered 1:1 safe composition] "
            f"SET: {l['name']} ({l['type']}). TIME/WEATHER: {l['timeWeather']}. "
            f"LIGHTING: {l['lighting']}. LAYOUT: {l['layout']} PROPS: {props}. AVOID: {l['banned']}."
        )
    prompt = (
        "2x2 grid cinematic location storyboard sheet positioned strictly inside the LEFT 86% of a 16:9 canvas, "
        "with a clean solid pure white (#FFFFFF) vertical empty margin occupying the RIGHT 14% of the canvas "
        "(for watermark isolation), separated by crisp thin white center divider lines. "
        "Keep each panel main architecture centered inside a 1:1 square safe zone. "
        f"GLOBAL STYLE: {STYLE}.\n" + "\n".join(lines)
    )
    sheets.append({"sheetIndex": si + 1, "sheetId": f"loc_sheet_{si+1:02d}", "locIds": [l["id"] for l in batch], "prompt": prompt})

out = os.path.join(p, "flow", "locations_2x2.json")
json.dump({"totalLocations": len(locs), "totalSheets": len(sheets), "sheets": sheets},
          open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("Generated", out, "| sheets:", len(sheets))
