# A Christmas Carol (1843) — Interactive Reader & Print Edition

Complete open-source reading kit for Charles Dickens' ***A Christmas Carol* (1843 First Edition)**.

## What's Inside

1. **Karaoke Word-Sync Web Reader (`index.html`)**
   - Streams the full-cast **LibriVox Dramatic Reading** (`christmascarol_1104_librivox`, narrated by Elizabeth Klett & full cast).
   - **Word-by-word real-time karaoke highlight** (click any word to jump audio immediately).
   - **Landscape Fullscreen Mode**: left `1:1` square illustration pane with `1×–4×` wheel/pinch zoom & pan + right independent-scroll serif text pane (scalable up to `70pt`).
   - Supports automatic upgrade from proportional timing to exact `faster-whisper` word-level JSON (`data/sync_stave{N}.json`).

2. **Ultra-Detailed Consistency Bibles**
   - **Character Consistency Bible (`characters/index.html`)**: 18 characters with anti-same-face cranial/facial locks, height lineup chart (`108 cm`–`212 cm`), 1843 costume states, color swatches, and copy-ready Flow `2×2` turnaround sheet prompts.
   - **Location Consistency Bible (`locations/index.html`)**: 16 locations with fixed architectural layout anchors, lighting/color temperatures, hero props, banned mismatches, and copy-ready establishing prompts.

3. **Print-Optimized A4 Bound Books (`print/`)**
   - English original text only, minimal margins (`9.5mm` outer / `12.5mm` alternating binding gutter).
   - 1843 first edition cloth cover, title page, and **all 8 John Leech original illustrations**, upgraded with high-resolution Wikimedia/British Library scans and 300 DPI print enhancement (`assets/enhanced/`).
   - Split cleanly into exact **44-page bound volumes**.

4. **Stave 1 Flow 10-Tab Generation Kit (`flow/stave1/`)**
   - `scenes.json`: **398 sentences = 398 scenes**, each tagged with `locationId`, dynamic `cameraAngle`, `presentCharacters`, and `excludedMentions` (53 explicit mentioned-only exclusion guards).
   - `sheets_2x2.json`: **100 `2×2` sheets** formatted for **Aside `FLOW` 10-tab rotation**, `Nano Banana 3`, `16:9` canvas (left `86%` grid + right `14%` solid `#FFFFFF` watermark isolation + centered `1:1` safe framing).
   - `scripts/split_flow_sheet.py`: Pillow reverse-scan cropper + divider detector + centered `1:1` square exporter.

## Deployment (GitHub Pages)

```bash
git init
git add .
git commit -m "Initial release: A Christmas Carol Reader, Meta Bibles, Print Edition & Stave 1 Prompts"
gh repo create kingspledu/christmas-carol-reader --public --source=. --push
```
Then enable **Settings → Pages → Deploy from branch (`main` / `/`)**.
