"""
Pillow 2x2 Watermark-Isolation Cropper & 1:1 Square Splitter
Follows Aside 'FLOW' Group 10-tab + Nano Banana 3 + 16:9 2x2 + 14% right white margin protocol.
"""
import os
import sys
import numpy as np
from PIL import Image

def find_right_content_edge(arr, start_frac=0.89, white_thresh=242, col_ratio=0.96):
    """Reverse-scan from 89% width leftward to strip right watermark margin cleanly."""
    h, w, _ = arr.shape
    start_x = int(w * start_frac)
    is_white = np.all(arr >= white_thresh, axis=2)
    # Scan right->left from start_x looking for the end of the pure white divider column before right margin
    col_white = is_white.mean(axis=0)
    # First move left while inside white margin area
    x = start_x
    while x > int(w * 0.72) and col_white[x] > col_ratio:
        x -= 1
    # Ensure we trim a tiny 2px safety bleed so no white edge remains
    return max(int(w * 0.70), x - 1)

def find_center_divider(is_white, axis, lo_frac=0.44, hi_frac=0.56):
    """Find the crisp white center divider line (vertical or horizontal)."""
    # axis=0 -> vertical split (mean over rows), axis=1 -> horizontal split (mean over cols)
    profile = is_white.mean(axis=axis)
    n = len(profile)
    lo, hi = int(n * lo_frac), int(n * hi_frac)
    window = profile[lo:hi]
    best_val = window.max()
    if best_val < 0.75:
        # Fallback to exact midpoint
        return n // 2, n // 2
    idxs = np.where(window >= max(0.70, best_val - 0.08))[0] + lo
    if len(idxs) == 0:
        return n // 2, n // 2
    return int(idxs[0]), int(idxs[-1])

def trim_white_border(im, white_thresh=240, max_trim=220):
    arr = np.array(im)
    is_white = np.all(arr >= white_thresh, axis=2)
    h, w = is_white.shape
    top = 0
    while top < max_trim and is_white[top, :].mean() > 0.94:
        top += 1
    bot = h - 1
    while bot > h - 1 - max_trim and is_white[bot, :].mean() > 0.94:
        bot -= 1
    left = 0
    while left < max_trim and is_white[:, left].mean() > 0.94:
        left += 1
    right = w - 1
    while right > w - 1 - max_trim and is_white[:, right].mean() > 0.94:
        right -= 1
    if bot > top + 20 and right > left + 20:
        return im.crop((left, top, right + 1, bot + 1))
    return im

def center_crop_square(im, out_size=1024):
    """Crop cleanly to exact 1:1 square centered on composition, resize with Lanczos."""
    w, h = im.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    sq = im.crop((left, top, left + side, top + side))
    if out_size and sq.size[0] != out_size:
        sq = sq.resize((out_size, out_size), Image.Resampling.LANCZOS)
    return sq

def split_sheet(sheet_path, out_paths, out_size=1024):
    im = Image.open(sheet_path).convert("RGB")
    arr = np.array(im)
    cut_x = find_right_content_edge(arr)
    main = im.crop((0, 0, cut_x, im.height))
    m_arr = np.array(main)
    is_white = np.all(m_arr >= 240, axis=2)

    vx1, vx2 = find_center_divider(is_white, axis=0)
    hy1, hy2 = find_center_divider(is_white, axis=1)

    boxes = [
        (0, 0, vx1, hy1),                     # Top-Left
        (vx2 + 1, 0, main.width, hy1),        # Top-Right
        (0, hy2 + 1, vx1, main.height),       # Bottom-Left
        (vx2 + 1, hy2 + 1, main.width, main.height),  # Bottom-Right
    ]
    saved = []
    for box, out_p in zip(boxes, out_paths):
        if out_p is None:
            continue
        panel = main.crop(box)
        panel = trim_white_border(panel)
        sq = center_crop_square(panel, out_size=out_size)
        os.makedirs(os.path.dirname(out_p), exist_ok=True)
        sq.save(out_p, "JPEG", quality=92, optimize=True)
        saved.append(out_p)
    return saved

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python split_flow_sheet.py <sheet.png> <out1.jpg> <out2.jpg> <out3.jpg> <out4.jpg>")
        sys.exit(1)
    sheet = sys.argv[1]
    outs = sys.argv[2:6]
    res = split_sheet(sheet, outs)
    print(f"Split {len(res)} clean 1:1 panels:", res)
