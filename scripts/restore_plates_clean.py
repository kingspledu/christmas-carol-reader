"""
Zero-Scan-Artifact Print Restoration Pipeline for A Christmas Carol (1843)
Transforms raw scanned pages into seamless pure-#FFFFFF background illustrations
that look freshly drawn and printed directly onto the A4 book page.
"""
import os
import numpy as np
import cv2
from PIL import Image, ImageEnhance, ImageFilter

ORIG_DIR = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader\assets\original"
WIKI_DIR = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader\assets\wikimedia"
OUT_DIR  = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader\assets\print_clean"
os.makedirs(OUT_DIR, exist_ok=True)

def read_bgr(path):
    return cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)

def save_jpg(pil_img, name):
    out = os.path.join(OUT_DIR, name)
    pil_img.save(out, "JPEG", quality=95, dpi=(300, 300), subsampling=0)
    print(f"Saved {name}: {pil_img.size[0]}x{pil_img.size[1]} ({os.path.getsize(out)//1024} KB)")

def background_flatten_color(img_bgr, paper_percentile=92, alpha_soft=22):
    """
    Estimate local yellowed paper color from bright outer pixels and divide it out
    so the paper background becomes crisp, uniform pure #FFFFFF while keeping
    hand-colored Victorian pigments vibrant and intact!
    """
    # Crop outer dark edge/scan artifacts by finding ink bounding box after paper divide
    f = img_bgr.astype(np.float32)
    # Estimate smooth paper illumination field using large median/blur on dilated bright mask
    small = cv2.resize(f, (max(1, f.shape[1] // 8), max(1, f.shape[0] // 8)), interpolation=cv2.INTER_AREA)
    # Morphological closing on bright pixels fills dark ink lines with surrounding paper color
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))
    bg_small = cv2.morphologyEx(small, cv2.MORPH_CLOSE, kernel)
    bg_small = cv2.GaussianBlur(bg_small, (0, 0), sigmaX=12, sigmaY=12)
    bg = cv2.resize(bg_small, (f.shape[1], f.shape[0]), interpolation=cv2.INTER_CUBIC)
    bg = np.clip(bg, 110.0, 255.0)

    # Divide out yellowing & uneven lighting
    norm = np.clip((f / bg) * 255.0, 0, 255).astype(np.uint8)

    # Clean near-white paper speckles smoothly to pure #FFFFFF
    gray = cv2.cvtColor(norm, cv2.COLOR_BGR2GRAY)
    # Soft feather mask: pixels >= 234 become pure white; 208..234 transition smoothly
    mask = np.clip((236.0 - gray.astype(np.float32)) / float(alpha_soft), 0.0, 1.0)[..., None]
    white = np.full_like(norm, 255, dtype=np.float32)
    # Slightly deepen ink/color richness for printed clarity
    out = np.clip(norm.astype(np.float32) * mask + white * (1.0 - mask), 0, 255).astype(np.uint8)

    # Boost gentle contrast & saturation so watercolors pop like fresh print
    rgb = cv2.cvtColor(out, cv2.COLOR_BGR2RGB)
    pil = Image.fromarray(rgb)
    pil = ImageEnhance.Color(pil).enhance(1.22)
    pil = ImageEnhance.Contrast(pil).enhance(1.12)
    pil = pil.filter(ImageFilter.UnsharpMask(radius=1.1, percent=110, threshold=3))
    return pil

def background_clean_engraving(img_bgr):
    """Turn monochrome woodcut/etching into razor-sharp ink on pure #FFFFFF."""
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    # Estimate smooth paper illumination
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
    bg = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, k)
    bg = cv2.GaussianBlur(bg, (0, 0), sigmaX=18, sigmaY=18)
    bg = np.clip(bg, 120.0, 255.0)
    norm = np.clip((gray / bg) * 255.0, 0, 255).astype(np.uint8)
    den = cv2.fastNlMeansDenoising(norm, None, h=6, templateWindowSize=7, searchWindowSize=21)
    # Strong clean paper whiteout while preserving delicate cross-hatching
    arr = den.astype(np.float32)
    p_lo = np.percentile(arr, 1.5)
    p_hi = 228.0
    arr = np.clip((arr - p_lo) * (255.0 / max(1.0, p_hi - p_lo)), 0, 255).astype(np.uint8)
    pil = Image.fromarray(arr, mode="L").convert("RGB")
    pil = pil.filter(ImageFilter.UnsharpMask(radius=1.2, percent=135, threshold=3))
    return pil

def tight_crop_white(pil_img, pad=24, white_cut=246):
    arr = np.array(pil_img)
    non_white = np.any(arr < white_cut, axis=2)
    ys, xs = np.where(non_white)
    if len(xs) == 0:
        return pil_img
    h, w = arr.shape[:2]
    x1, x2 = max(0, xs.min() - pad), min(w, xs.max() + pad)
    y1, y2 = max(0, ys.min() - pad), min(h, ys.max() + pad)
    return pil_img.crop((x1, y1, x2, y2))

def upscale_to_min_long(pil_img, target_long=2100):
    w, h = pil_img.size
    m = max(w, h)
    if m < target_long:
        s = target_long / m
        pil_img = pil_img.resize((int(w * s), int(h * s)), Image.Resampling.LANCZOS)
    return pil_img

def crop_frac(img_bgr, x1, y1, x2, y2):
    h, w = img_bgr.shape[:2]
    return img_bgr[int(h*y1):int(h*y2), int(w*x1):int(w*x2)]

# 1. TITLE PAGE (Wikimedia 2552x2114 two-page spread -> crop RIGHT title page cleanly, no edges!)
tp_raw = read_bgr(os.path.join(WIKI_DIR, "titlepage.jpg"))
tp_right = crop_frac(tp_raw, 0.562, 0.145, 0.925, 0.785)
tp_clean = background_flatten_color(tp_right, alpha_soft=26)
tp_clean = tight_crop_white(tp_clean, pad=40, white_cut=242)
tp_clean = upscale_to_min_long(tp_clean, 2000)
save_jpg(tp_clean, "titlepage.jpg")

# 2. COLOR HAND-TINTED PLATES (crop away old page borders, spine shadows & scanned cursive captions!)
COLOR_CROPS = {
    "01.jpg": (WIKI_DIR, (0.06, 0.03, 0.93, 0.78)),   # Marley's Ghost (drop bottom cursive caption)
    "03.jpg": (WIKI_DIR, (0.08, 0.14, 0.90, 0.76)),   # Mr Fezziwig's Ball (drop rough right edge + spine + caption)
    "05.jpg": (WIKI_DIR, (0.04, 0.02, 0.97, 0.93)),   # Scrooge's Third Visitor (drop bottom signature margin edge)
    "07.jpg": (WIKI_DIR, (0.06, 0.08, 0.93, 0.78)),   # Last of the Spirits (drop yellowed top/bottom + cursive caption)
}
for fn, (folder, (x1, y1, x2, y2)) in COLOR_CROPS.items():
    raw = read_bgr(os.path.join(folder, fn))
    sub = crop_frac(raw, x1, y1, x2, y2)
    # Pre-denoise before flattening
    sub = cv2.fastNlMeansDenoisingColored(sub, None, h=4, hColor=5, templateWindowSize=7, searchWindowSize=21)
    clean = background_flatten_color(sub, alpha_soft=28)
    clean = tight_crop_white(clean, pad=20, white_cut=244)
    clean = upscale_to_min_long(clean, 2100)
    save_jpg(clean, fn)

# 3. MONOCHROME ENGRAVINGS (crop outer frame tightly & pure-white background!)
ENGRAVING_CROPS = {
    "02.jpg": (ORIG_DIR, (0.02, 0.02, 0.98, 0.98)),
    "04.jpg": (ORIG_DIR, (0.01, 0.01, 0.99, 0.99)),
    "06.jpg": (WIKI_DIR, (0.02, 0.02, 0.98, 0.90)),  # Drop printed "IGNORANCE AND WANT" label (we typeset it!)
    "08.jpg": (ORIG_DIR, (0.01, 0.01, 0.99, 0.99)),
}
for fn, (folder, (x1, y1, x2, y2)) in ENGRAVING_CROPS.items():
    raw = read_bgr(os.path.join(folder, fn))
    sub = crop_frac(raw, x1, y1, x2, y2)
    sub = upscale_to_min_long_bgr = cv2.resize(sub, (0, 0), fx=2.0, fy=2.0, interpolation=cv2.INTER_LANCZOS4) if max(sub.shape[:2]) < 1200 else sub
    clean = background_clean_engraving(sub)
    clean = tight_crop_white(clean, pad=18, white_cut=245)
    clean = upscale_to_min_long(clean, 2000)
    save_jpg(clean, fn)

print("All 9 interior plates & titlepage restored cleanly!")
