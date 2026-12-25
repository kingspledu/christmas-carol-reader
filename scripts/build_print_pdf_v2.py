"""
A Christmas Carol (1843) — A4 Fine-Press Print Edition v3
Features:
  1. Zero-scan-artifact spotless cover, title page, and all 8 John Leech plates on pure #FFFFFF
  2. True text-wrap around illustrations (sentences gracefully surround each plate!)
  3. Exact Y-aligned OUTER-MARGIN VERTICAL NUMBER RAIL (Bible / Shakespeare style!):
       - Odd pages  (right): pure sentence numbers running top->bottom along FAR RIGHT edge
       - Even pages (left) : pure sentence numbers running top->bottom along FAR LEFT edge
     Each number sits on the EXACT horizontal baseline where that sentence starts!
  4. Top-outer-corner bold Guide Range (e.g. S1 · 249-279) + QR code deep-linking to that exact page & line
  5. Exact 44-page A4 bound volumes with minimal margins & alternating binding gutters
"""
import os
import io
import re
import json
import qrcode
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
    Image as RLImage, PageBreak, NextPageTemplate, Table, TableStyle,
    KeepTogether
)
from PIL import Image as PILImage
import fitz

PROJ = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader"
BOOK_JSON = os.path.join(PROJ, "data", "book.json")
CLEAN_DIR = os.path.join(PROJ, "assets", "print_clean")
PRINT_DIR = os.path.join(PROJ, "print")
PAGE_MAP_JSON = os.path.join(PROJ, "data", "page_map.json")
BASE_URL = "https://kingspledu.github.io/christmas-carol-reader/"
os.makedirs(PRINT_DIR, exist_ok=True)

FONTS = {
    "Book": r"C:\Windows\Fonts\georgia.ttf",
    "Book-Bold": r"C:\Windows\Fonts\georgiab.ttf",
    "Book-Italic": r"C:\Windows\Fonts\georgiai.ttf",
    "Book-BoldItalic": r"C:\Windows\Fonts\georgiaz.ttf",
}
if all(os.path.exists(p) for p in FONTS.values()):
    for name, path in FONTS.items():
        pdfmetrics.registerFont(TTFont(name, path))
    pdfmetrics.registerFontFamily(
        "Book", normal="Book", bold="Book-Bold", italic="Book-Italic", boldItalic="Book-BoldItalic"
    )
    F_NORM, F_BOLD, F_ITAL = "Book", "Book-Bold", "Book-Italic"
else:
    F_NORM, F_BOLD, F_ITAL = "Times-Roman", "Times-Bold", "Times-Italic"

W, H = A4  # 210mm x 297mm
RAIL_W  = 11.5 * mm    # Dedicated crisp vertical number column on the OUTER edge
M_OUTER = 14.5 * mm    # Space for rail (11.5mm) + tiny gutter (3mm) so numbers never touch text
M_INNER = 12.0 * mm    # Binding gutter
M_TOP   = 21.0 * mm
M_BOT   = 10.5 * mm
CONTENT_W = W - M_INNER - M_OUTER  # 183.5mm

INK    = colors.HexColor("#1c1814")
MUTED  = colors.HexColor("#6b5e50")
TAG_C  = colors.HexColor("#8c8378")
ACCENT = colors.HexColor("#7a1f1f")
RULE   = colors.HexColor("#d6cbc0")
RAIL_BG = colors.HexColor("#f7f4f0")

with open(BOOK_JSON, "r", encoding="utf-8") as f:
    book = json.load(f)

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def format_para_clean(blk):
    """Subtle inline [P#-S#] tag inside prose; exact S# numbers also appear aligned on the outer rail!"""
    parts = []
    for s in blk["sentences"]:
        parts.append(f'<font size="6.0" color="#9a9186">[{s["inlineTag"]}]</font>&nbsp;{esc(s["text"])}')
    return " ".join(parts)

def fit_dims(path, max_w, max_h):
    with PILImage.open(path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    return iw * ratio, ih * ratio

def make_qr_reader(url):
    qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=1)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#1c1814", back_color="white").convert("RGB")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return ImageReader(buf)

TAG_RE = re.compile(r"\[P(\d+)-S(\d+)\]")

class NumberRailPara(Paragraph):
    """
    Draws pure sentence numbers (e.g., 249, 250, 251...) on the EXACT horizontal
    baseline in the outer-margin vertical number rail:
      - Odd pages  (right): far right edge
      - Even pages (left) : far left edge
    """
    def __init__(self, text, style, meta=None, stave_label=None, *args, **kwargs):
        super().__init__(text, style, *args, **kwargs)
        self._meta = meta
        self._stave_label = stave_label

    def drawOn(self, canvas, x, y, _sW=0):
        super().drawOn(canvas, x, y, _sW)
        # Extract rendered line text and map exact sentence numbers onto the outer rail!
        if not getattr(self, "blPara", None) or not getattr(self.blPara, "lines", None):
            return
        # Determine page parity from current PDF page number
        pnum = canvas.getPageNumber()
        if pnum <= 4:
            return
        is_odd = (pnum % 2 == 1)
        leading = self.style.leading
        num_lines = len(self.blPara.lines)
        # Top baseline inside this paragraph's local frame (relative to canvas coords)
        top_y = y + self.height - self.style.fontSize

        # Track rail slot collisions within the same line row (e.g., if 2 short sentences start on 1 line)
        canvas.saveState()
        # Reset translation so X is ALWAYS true page-edge coordinates (even inside wrap-around Tables!)
        _, abs_top_y = canvas.absolutePosition(x, top_y)
        # Invert any current CTM translation/scale so drawing uses absolute A4 page coordinates
        m = canvas._currentMatrix
        inv_tx, inv_ty = -m[4], -m[5]
        canvas.translate(inv_tx, inv_ty)
        for li, ln in enumerate(self.blPara.lines):
            # Reconstruct text string of this line safely from ReportLab FragLine or tuple
            words = getattr(ln, "words", None)
            if words is None:
                try:
                    words = ln[1]
                except Exception:
                    words = []
            parts = []
            for w in words:
                txt = getattr(w, "text", w) if not isinstance(w, str) else w
                if isinstance(txt, str):
                    parts.append(txt)
            line_str = "".join(parts)
            matches = TAG_RE.findall(line_str)
            if not matches:
                continue
            # Use the first (and if multiple, compact range e.g. 249-250) on the rail!
            s_nums = [int(m_it[1]) for m_it in matches]
            label = f"{s_nums[0]}" if len(s_nums) == 1 else f"{s_nums[0]}–{s_nums[-1]}"
            ly = abs_top_y - li * leading

            canvas.setFont(F_BOLD if len(s_nums) == 1 else F_NORM, 6.7 if len(label) <= 3 else 5.8)
            canvas.setFillColor(ACCENT if (s_nums[0] % 10 == 0 or s_nums[0] == 1) else INK)
            if is_odd:
                # Far right outer rail
                canvas.drawRightString(W - 2.6 * mm, ly, label)
                # Tiny hairline tick pointing cleanly into text
                canvas.setStrokeColor(RULE)
                canvas.setLineWidth(0.3)
                canvas.line(W - RAIL_W + 0.4 * mm, ly + 0.8 * mm, W - RAIL_W + 1.8 * mm, ly + 0.8 * mm)
            else:
                # Far left outer rail
                canvas.drawString(2.6 * mm, ly, label)
                canvas.setStrokeColor(RULE)
                canvas.setLineWidth(0.3)
                canvas.line(RAIL_W - 1.8 * mm, ly + 0.8 * mm, RAIL_W - 0.4 * mm, ly + 0.8 * mm)
        canvas.restoreState()

def build_pdf(font_size, leading, space_after, out_pdf, pass2_page_map=None):
    state = {"stave_label": "", "page_anchors": {}, "page_ranges": {}}

    def draw_cover(canvas, doc):
        canvas.saveState()
        cover_path = os.path.join(CLEAN_DIR, "bookcover.jpg")
        canvas.drawImage(cover_path, 0, 0, width=W, height=H, preserveAspectRatio=False)
        canvas.restoreState()

    def draw_plain(canvas, doc):
        pass

    def draw_body(canvas, doc):
        canvas.saveState()
        pnum = doc.page
        is_odd = (pnum % 2 == 1)
        x_left  = M_INNER if is_odd else M_OUTER
        x_right = W - (M_OUTER if is_odd else M_INNER)
        qr_size = 14.5 * mm
        qr_y    = H - 17.5 * mm
        qr_x    = (x_right - qr_size) if is_odd else x_left

        # Subtle vertical tinted outer rail strip (top->bottom along the outer edge!)
        rail_x = (W - RAIL_W) if is_odd else 0
        canvas.setFillColor(RAIL_BG)
        canvas.rect(rail_x, 0, RAIL_W, H - 19.2 * mm, stroke=0, fill=1)
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.4)
        sep_x = rail_x if is_odd else RAIL_W
        canvas.line(sep_x, 0, sep_x, H - 19.2 * mm)

        # Bold Bible-style Guide Range + Header
        info = (pass2_page_map or {}).get(str(pnum))
        if is_odd:
            canvas.setFont(F_ITAL, 7.8)
            canvas.setFillColor(MUTED)
            canvas.drawString(x_left, H - 10.5 * mm, state["stave_label"])
            if info:
                canvas.setFont(F_BOLD, 9.6)
                canvas.setFillColor(ACCENT)
                canvas.drawRightString(qr_x - 3.0 * mm, H - 10.2 * mm, f"S{info['stave']}  {info['s']}–{info['s_end']}")
                canvas.setFont(F_NORM, 6.2)
                canvas.setFillColor(TAG_C)
                canvas.drawRightString(qr_x - 3.0 * mm, H - 14.0 * mm, f"QR: P{info['p']}-S{info['s']} · p.{pnum}")
        else:
            canvas.setFont(F_ITAL, 7.8)
            canvas.setFillColor(MUTED)
            canvas.drawRightString(x_right, H - 10.5 * mm, "A Christmas Carol — Charles Dickens (1843)")
            if info:
                canvas.setFont(F_BOLD, 9.6)
                canvas.setFillColor(ACCENT)
                canvas.drawString(qr_x + qr_size + 3.0 * mm, H - 10.2 * mm, f"S{info['stave']}  {info['s']}–{info['s_end']}")
                canvas.setFont(F_NORM, 6.2)
                canvas.setFillColor(TAG_C)
                canvas.drawString(qr_x + qr_size + 3.0 * mm, H - 14.0 * mm, f"QR: P{info['p']}-S{info['s']} · p.{pnum}")

        # Crisp QR code in top outer corner
        if info:
            canvas.drawImage(make_qr_reader(info["url"]), qr_x, qr_y, width=qr_size, height=qr_size, mask="auto")
            canvas.setStrokeColor(RULE)
            canvas.setLineWidth(0.35)
            canvas.rect(qr_x - 0.5*mm, qr_y - 0.5*mm, qr_size + 1.0*mm, qr_size + 1.0*mm, stroke=1, fill=0)

        # Label at top of the vertical number rail ("S#")
        if info:
            canvas.setFont(F_BOLD, 7.0)
            canvas.setFillColor(ACCENT)
            canvas.drawCentredString(rail_x + RAIL_W / 2.0, H - 18.0 * mm, f"S{info['stave']}")

        # Hairline divider under header + QR
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.4)
        canvas.line(0, H - 19.2 * mm, W, H - 19.2 * mm)

        # Bottom centered page number
        canvas.setFont(F_NORM, 8.2)
        canvas.setFillColor(MUTED)
        canvas.drawCentredString((x_left + x_right) / 2, 5.2 * mm, str(pnum))
        canvas.restoreState()

    class TrackingDoc(BaseDocTemplate):
        def afterFlowable(self, flowable):
            pnum = self.page
            if getattr(flowable, "_stave_label", None):
                state["stave_label"] = flowable._stave_label
            meta = getattr(flowable, "_meta", None)
            if meta:
                if pnum not in state["page_anchors"]:
                    state["page_anchors"][pnum] = meta
                s_end_val = meta.get("s_end", meta["s"])
                if pnum not in state["page_ranges"]:
                    state["page_ranges"][pnum] = {"s_min": meta["s"], "s_max": s_end_val}
                else:
                    state["page_ranges"][pnum]["s_min"] = min(state["page_ranges"][pnum]["s_min"], meta["s"])
                    state["page_ranges"][pnum]["s_max"] = max(state["page_ranges"][pnum]["s_max"], s_end_val)

    doc = TrackingDoc(out_pdf, pagesize=A4, title="A Christmas Carol (1843) — Number-Rail QR Edition", author="Charles Dickens")
    f_cover = Frame(0, 0, W, H, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="cover")
    f_plain = Frame(10*mm, M_BOT, W - 20*mm, H - M_TOP - M_BOT + 8*mm, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="plain")
    f_odd   = Frame(M_INNER, M_BOT, CONTENT_W, H - M_TOP - M_BOT, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="odd")
    f_even  = Frame(M_OUTER, M_BOT, CONTENT_W, H - M_TOP - M_BOT, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="even")

    doc.addPageTemplates([
        PageTemplate(id="Cover", frames=[f_cover], onPage=draw_cover),
        PageTemplate(id="Plain", frames=[f_plain], onPage=draw_plain),
        PageTemplate(id="BodyOdd", frames=[f_odd], onPage=draw_body),
        PageTemplate(id="BodyEven", frames=[f_even], onPage=draw_body),
    ])

    st_body = ParagraphStyle("Body", fontName=F_NORM, fontSize=font_size, leading=leading,
                             alignment=TA_JUSTIFY, textColor=INK, firstLineIndent=3.0*mm,
                             spaceAfter=space_after)
    st_body_flat = ParagraphStyle("BodyFlat", parent=st_body, firstLineIndent=0)
    st_wrap = ParagraphStyle("Wrap", parent=st_body, fontSize=font_size - 0.3, leading=leading - 0.4,
                             firstLineIndent=0, spaceAfter=2.2)
    st_stave_num = ParagraphStyle("StaveNum", fontName=F_BOLD, fontSize=11, leading=14,
                                  alignment=TA_CENTER, textColor=ACCENT, spaceBefore=3*mm, spaceAfter=1*mm)
    st_stave_title = ParagraphStyle("StaveTitle", fontName=F_BOLD, fontSize=19, leading=23,
                                    alignment=TA_CENTER, textColor=INK, spaceAfter=4*mm)
    st_cap = ParagraphStyle("Cap", fontName=F_ITAL, fontSize=7.8, leading=10,
                            alignment=TA_CENTER, textColor=MUTED, spaceBefore=1.8*mm)
    st_col = ParagraphStyle("Col", fontName=F_NORM, fontSize=9.2, leading=13.5,
                            alignment=TA_CENTER, textColor=MUTED)
    st_pref_h = ParagraphStyle("PrefH", fontName=F_BOLD, fontSize=13, leading=17,
                               alignment=TA_CENTER, textColor=ACCENT, spaceBefore=16*mm, spaceAfter=4*mm)
    st_pref = ParagraphStyle("Pref", fontName=F_ITAL, fontSize=10.5, leading=15.5,
                             alignment=TA_JUSTIFY, textColor=INK, spaceAfter=4*mm)
    st_toc_h = ParagraphStyle("TocH", fontName=F_BOLD, fontSize=12, leading=16,
                              alignment=TA_CENTER, textColor=ACCENT, spaceBefore=12*mm, spaceAfter=4*mm)
    st_toc = ParagraphStyle("Toc", fontName=F_NORM, fontSize=10.5, leading=17,
                            alignment=TA_CENTER, textColor=INK)

    story = []
    # Page 1: Spotless cover
    story.append(NextPageTemplate("Plain"))
    story.append(Spacer(1, 10))
    story.append(PageBreak())

    # Page 2: Colophon & Quick-Find Guide
    story.append(Spacer(1, 90*mm))
    story.append(Paragraph("<b>A CHRISTMAS CAROL</b>", ParagraphStyle("MiniT", parent=st_col, fontSize=15, leading=19, textColor=INK)))
    story.append(Spacer(1, 3*mm))
    story.append(Paragraph("<i>In Prose. Being a Ghost Story of Christmas.</i>", st_col))
    story.append(Spacer(1, 5*mm))
    story.append(Paragraph("BY CHARLES DICKENS", st_col))
    story.append(Paragraph("WITH RESTORED ILLUSTRATIONS BY JOHN LEECH", st_col))
    story.append(Spacer(1, 9*mm))
    story.append(Paragraph(
        "<b>QUICK-FIND REFERENCE SYSTEM</b><br/><br/>"
        "• <b>Outer-Edge Number Rail:</b> Every sentence number runs top-to-bottom down the<br/>"
        "right edge (odd pages) and left edge (even pages), aligned to its exact line.<br/>"
        "• <b>Top Guide Range:</b> Bold numbers beside each QR code (e.g., <b>S1  249–279</b>)<br/>"
        "let you flip straight to any sentence like a reference Bible.<br/>"
        "• <b>QR Deep-Link:</b> Scan the top outer corner QR on any page to jump straight<br/>"
        "to that exact sentence online with full-cast LibriVox karaoke audio.",
        ParagraphStyle("Guide", parent=st_col, fontSize=9.0, leading=14.0, textColor=INK)
    ))
    story.append(PageBreak())

    # Page 3: Spotless 1843 Title Page
    tp_path = os.path.join(CLEAN_DIR, "titlepage.jpg")
    tw, th = fit_dims(tp_path, W - 36*mm, H - 54*mm)
    story.append(Spacer(1, (H - M_TOP - M_BOT - th) / 2))
    img_tp = RLImage(tp_path, width=tw, height=th)
    img_tp.hAlign = "CENTER"
    story.append(img_tp)
    story.append(Paragraph("Restored Title Page of the 1843 First Edition", st_cap))
    story.append(PageBreak())

    # Page 4: Preface + Contents
    story.append(Paragraph("PREFACE", st_pref_h))
    for pp in book["preface"].split("\n\n"):
        if pp.strip():
            story.append(Paragraph(esc(pp.strip()), st_pref))
    story.append(Paragraph("CONTENTS", st_toc_h))
    for st in book["staves"]:
        story.append(Paragraph(
            f"<b>{st['heading']}</b> &nbsp;&mdash;&nbsp; {esc(st['title'])} "
            f"<font size='8' color='#8c8378'>({st['paraCount']}P · {st['sentCount']}S)</font>",
            st_toc
        ))
    story.append(NextPageTemplate("BodyOdd"))
    story.append(PageBreak())

    # Body with text-wrap around restored John Leech vignettes + exact outer-margin sentence rail
    plate_counter = 0
    for s_idx, st in enumerate(book["staves"]):
        if s_idx > 0:
            story.append(PageBreak())
        hdr = NumberRailPara(
            st["heading"], st_stave_num,
            meta={"stave": st["stave"], "p": 1, "s": 1, "s_end": 1},
            stave_label=f"{st['heading']} — {st['title']}"
        )
        story.append(hdr)
        story.append(Paragraph(esc(st["title"]), st_stave_title))

        blocks = st["blocks"]
        i = 0
        first_p = True
        while i < len(blocks):
            blk = blocks[i]
            if blk["type"] == "image":
                img_path = os.path.join(CLEAN_DIR, blk["file"])
                if os.path.exists(img_path):
                    plate_counter += 1
                    wrap_paras = []
                    j = i + 1
                    total_chars = 0
                    while j < len(blocks) and blocks[j]["type"] == "paragraph" and total_chars < 950:
                        wrap_paras.append(blocks[j])
                        total_chars += sum(len(x["text"]) for x in blocks[j]["sentences"])
                        j += 1
                        if len(wrap_paras) >= 3:
                            break
                    if wrap_paras:
                        side = "left" if (plate_counter % 2 == 1) else "right"
                        iw, ih = fit_dims(img_path, 82*mm, 102*mm)
                        im_flow = RLImage(img_path, width=iw, height=ih)
                        im_flow.hAlign = "CENTER"
                        img_cell = [im_flow, Paragraph(esc(blk["caption"]), st_cap)]
                        wrap_html = "<br/><br/>".join(format_para_clean(wp) for wp in wrap_paras)
                        meta0 = {
                            "stave": st["stave"],
                            "p": wrap_paras[0]["stavePara"],
                            "s": wrap_paras[0]["sentences"][0]["staveSent"],
                            "s_end": wrap_paras[-1]["sentences"][-1]["staveSent"],
                        }
                        # Use regular Paragraph inside table cell (or NumberRailPara — it draws exact rail Y too!)
                        txt_cell = NumberRailPara(wrap_html, st_wrap, meta=meta0)
                        pad = 5 * mm
                        col_txt = CONTENT_W - iw - pad
                        tbl = Table([[img_cell, "", txt_cell]] if side == "left" else [[txt_cell, "", img_cell]],
                                    colWidths=[iw, pad, col_txt] if side == "left" else [col_txt, pad, iw])
                        tbl.setStyle(TableStyle([
                            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                            ("LEFTPADDING", (0, 0), (-1, -1), 0),
                            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                            ("TOPPADDING", (0, 0), (-1, -1), 3*mm),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 3*mm),
                        ]))
                        tbl._meta = meta0
                        story.append(Spacer(1, 2*mm))
                        story.append(KeepTogether([tbl]))
                        story.append(Spacer(1, 2*mm))
                        i = j
                        first_p = True
                        continue
                i += 1
                continue

            meta = {
                "stave": st["stave"],
                "p": blk["stavePara"],
                "s": blk["sentences"][0]["staveSent"],
                "s_end": blk["sentences"][-1]["staveSent"],
            }
            story.append(NumberRailPara(format_para_clean(blk), st_body_flat if first_p else st_body, meta=meta))
            first_p = False
            i += 1

    story.append(Spacer(1, 8*mm))
    story.append(Paragraph("<b>THE END</b>", ParagraphStyle("End", parent=st_stave_num, fontSize=12)))

    doc.build(story)
    return state["page_anchors"], state["page_ranges"]

master_pdf = os.path.join(PRINT_DIR, "A_Christmas_Carol_Master_v3.pdf")
FS, LEAD, SA = 11.4, 15.6, 2.8
print("Pass 1: computing exact page -> sentence range map...", flush=True)
anchors, ranges = build_pdf(FS, LEAD, SA, master_pdf, pass2_page_map=None)

page_map = {}
for pnum, meta in sorted(anchors.items()):
    url = f"{BASE_URL}?stave={meta['stave']}&p={meta['p']}&s={meta['s']}&pg={pnum}"
    rng = ranges.get(pnum, {"s_min": meta["s"], "s_max": meta["s"]})
    page_map[str(pnum)] = {
        "page": pnum,
        "stave": meta["stave"],
        "p": meta["p"],
        "s": meta["s"],
        "s_end": max(meta["s"], rng["s_max"]),
        "tag": f"S{meta['stave']}-P{meta['p']}-S{meta['s']}",
        "url": url,
    }
with open(PAGE_MAP_JSON, "w", encoding="utf-8") as f:
    json.dump(page_map, f, ensure_ascii=False, indent=2)

print(f"Pass 2: drawing {len(page_map)} pages with outer-edge vertical number rail + Guide Range + QR...", flush=True)
build_pdf(FS, LEAD, SA, master_pdf, pass2_page_map=page_map)

src = fitz.open(master_pdf)
total = len(src)
vol_count = max(1, (total + 43) // 44)
target_total = vol_count * 44
while len(src) < target_total:
    src.new_page(width=W, height=H)

for old in os.listdir(PRINT_DIR):
    if old.startswith("A_Christmas_Carol_Vol") and old.endswith(".pdf"):
        os.remove(os.path.join(PRINT_DIR, old))

for v in range(vol_count):
    start = v * 44
    end = start + 43
    vdoc = fitz.open()
    vdoc.insert_pdf(src, from_page=start, to_page=end)
    vpath = os.path.join(PRINT_DIR, f"A_Christmas_Carol_Vol{v+1:02d}_pp{start+1:02d}-{end+1:02d}.pdf")
    vdoc.save(vpath, deflate=True)
    vdoc.close()
    print(f"Saved {vpath} (44 pages, {os.path.getsize(vpath)//1024} KB)", flush=True)
src.close()
print("DONE!")
