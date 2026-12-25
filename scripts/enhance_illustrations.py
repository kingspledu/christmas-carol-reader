import os
import requests
import numpy as np
import cv2
from PIL import Image, ImageEnhance, ImageFilter

ORIG_DIR = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader\assets\original"
WIKI_DIR = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader\assets\wikimedia"
ENH_DIR  = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader\assets\enhanced"
os.makedirs(WIKI_DIR, exist_ok=True)
os.makedirs(ENH_DIR, exist_ok=True)

s = requests.Session()
s.headers.update({"User-Agent": "ChristmasCarolReaderBuilder/1.0 (https://github.com/kingspledu; educational)"})

# Exact high-res Wikimedia URLs fetched via API
WIKI_FILES = {
    "titlepage.jpg": "https://upload.wikimedia.org/wikipedia/commons/9/99/Charles_Dickens-A_Christmas_Carol-Title_page-First_edition_1843.jpg",
    "01.jpg": "https://upload.wikimedia.org/wikipedia/commons/f/ff/Marley%27s_Ghost_-_A_Christmas_Carol_%281843%29%2C_opposite_25_-_BL.jpg",
    "03.jpg": "https://upload.wikimedia.org/wikipedia/commons/a/ae/Mr_Fezziwig%27s_Ball_-_A_Christmas_Carol_%281843%29%2C_frontispiece_-_BL.jpg",
    "05.jpg": "https://upload.wikimedia.org/wikipedia/commons/f/fe/Scrooges_third_visitor-John_Leech%2C1843_edit.jpg",
    "06.jpg": "https://upload.wikimedia.org/wikipedia/commons/b/b5/%22Ignorance_and_Want%22_by_John_Leech.jpg",
    "07.jpg": "https://upload.wikimedia.org/wikipedia/commons/c/c3/The_Last_of_the_Spirits-John_Leech%2C_1843.jpg",
}

for fname, url in WIKI_FILES.items():
    out = os.path.join(WIKI_DIR, fname)
    if os.path.exists(out) and os.path.getsize(out) > 50000:
        continue
    try:
        r = s.get(url, timeout=30)
        if r.status_code == 200 and len(r.content) > 50000:
            with open(out, "wb") as f:
                f.write(r.content)
            print(f"Downloaded Wiki {fname}: {len(r.content)//1024} KB")
        else:
            print(f"Wiki skip {fname}: status={r.status_code} size={len(r.content)}")
    except Exception as e:
        print(f"Wiki error {fname}: {e}")

# Enhance & upscale all 10 plates to print-ready 300 DPI (min long edge 2100 px)
TARGETS = [
    ("bookcover.jpg", "color", 2400),
    ("titlepage.jpg", "color", 2200),
    ("01.jpg", "color", 2200),
    ("02.jpg", "engraving", 2000),
    ("03.jpg", "color", 2200),
    ("04.jpg", "engraving", 2000),
    ("05.jpg", "color", 2200),
    ("06.jpg", "engraving", 2000),
    ("07.jpg", "color", 2200),
    ("08.jpg", "engraving", 2000),
]

def enhance_image(src_path, dst_path, mode, target_long):
    raw = np.fromfile(src_path, dtype=np.uint8)
    img_bgr = cv2.imdecode(raw, cv2.IMREAD_COLOR)
    if img_bgr is None:
        print(f"FAIL read {src_path}")
        return
    h, w = img_bgr.shape[:2]
    scale = target_long / max(h, w)
    if scale > 1.0:
        new_w, new_h = int(round(w * scale)), int(round(h * scale))
        # High quality cubic upscale
        img_bgr = cv2.resize(img_bgr, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
    else:
        new_w, new_h = w, h

    if mode == "engraving":
        # Clean monochrome woodcut/etching optimization: denoise paper grain + crisp ink lines
        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        den = cv2.fastNlMeansDenoising(gray, None, h=7, templateWindowSize=7, searchWindowSize=21)
        # Gentle percentile levels stretch to make paper bright ivory/white & ink deep charcoal
        p2, p98 = np.percentile(den, (1.5, 98.5))
        if p98 > p2:
            den = np.clip((den.astype(np.float32) - p2) * (255.0 / (p98 - p2)), 0, 255).astype(np.uint8)
        pil = Image.fromarray(den, mode="L").convert("RGB")
        pil = pil.filter(ImageFilter.UnsharpMask(radius=1.4, percent=135, threshold=3))
    else:
        # Color hand-tinted etching / cloth cover: preserve authentic Victorian pigments
        den = cv2.fastNlMeansDenoisingColored(img_bgr, None, h=4, hColor=5, templateWindowSize=7, searchWindowSize=21)
        # Subtle CLAHE on L channel only for crisp print clarity
        lab = cv2.cvtColor(den, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=1.35, tileGridSize=(8, 8))
        l2 = clahe.apply(l)
        merged = cv2.merge((l2, a, b))
        rgb = cv2.cvtColor(merged, cv2.COLOR_LAB2RGB)
        pil = Image.fromarray(rgb)
        pil = ImageEnhance.Contrast(pil).enhance(1.06)
        pil = ImageEnhance.Color(pil).enhance(1.08)
        pil = pil.filter(ImageFilter.UnsharpMask(radius=1.2, percent=115, threshold=3))

    out_png = os.path.splitext(dst_path)[0] + ".jpg"
    pil.save(out_png, "JPEG", quality=94, dpi=(300, 300), subsampling=0)
    print(f"Enhanced {os.path.basename(out_png)}: {w}x{h} -> {pil.size[0]}x{pil.size[1]} ({os.path.getsize(out_png)//1024} KB) [{os.path.basename(os.path.dirname(src_path))}]")

for fname, mode, target in TARGETS:
    wiki_p = os.path.join(WIKI_DIR, fname)
    orig_p = os.path.join(ORIG_DIR, fname)
    src = wiki_p if os.path.exists(wiki_p) else orig_p
    enhance_image(src, os.path.join(ENH_DIR, fname), mode, target)
