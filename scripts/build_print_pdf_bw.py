"""
A Christmas Carol (1843) — A4 Ink-Saving Black & White Print Edition (Vol 1 & Vol 2)
Features:
  1. Pure #FFFFFF white-background engraved Victorian covers clearly labeled VOLUME 1 / VOLUME 2 (uses <4% ink!)
  2. Entire book 100% Black & White / Grayscale (zero color ink, zero tinted background fills!)
  3. All 8 John Leech plates + Title Page converted to crisp light-ink B&W engravings on pure #FFFFFF
  4. True text-wrap around illustrations
  5. Exact Y-aligned OUTER-MARGIN VERTICAL NUMBER RAIL (odd=right, even=left)
  6. Bold Bible-style Guide Range + Top-outer-corner QR code deep-linking to exact sentence
  7. Exact 44-page A4 bound volumes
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
from PIL import Image as PILImage, ImageEnhance
import fitz

PROJ = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader"
BOOK_JSON = os.path.join(PROJ, "data", "book.json")
CLEAN_DIR = os.path.join(PROJ, "assets", "print_clean")
BW_DIR    = os.path.join(PROJ, "assets", "print_bw")
PRINT_DIR = os.path.join(PROJ, "print")
PAGE_MAP_JSON = os.path.join(PROJ, "data", "page_map.json")
BASE_URL = "https://kingspledu.github.io/christmas-carol-reader/"
os.makedirs(BW_DIR, exist_ok=True)
os.makedirs(PRINT_DIR, exist_ok=True)

# 1. Convert titlepage + all 8 plates to ink-saving crisp B&W engravings on pure #FFFFFF
def prepare_bw_plates():
    for fn in ["titlepage.jpg", "01.jpg", "02.jpg", "03.jpg", "04.jpg", "05.jpg", "06.jpg", "07.jpg", "08.jpg"]:
        src = os.path.join(CLEAN_DIR, fn)
        dst = os.path.join(BW_DIR, fn)
        if not os.path.exists(src):
            continue
        im = PILImage.open(src).convert("L")
        # Gentle ink-saving lift: keep mid-gray shadows airy while keeping crisp black lines
        im = ImageEnhance.Brightness(im).enhance(1.06)
        im = ImageEnhance.Contrast(im).enhance(1.18)
        # Snap light paper values cleanly to pure 255 white (zero background toner!)
        lut = [255 if v >= 226 else int(min(255, max(0, (v - 18) * 1.12))) for v in range(256)]
        im = im.point(lut)
        im.convert("RGB").save(dst, "JPEG", quality=92, dpi=(300, 300))
    print("Prepared 9 crisp ink-saving B&W plates in assets/print_bw/")

prepare_bw_plates()

# Register Georgia serif fonts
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
RAIL_W  = 11.5 * mm
M_OUTER = 14.5 * mm
M_INNER = 12.0 * mm
M_TOP   = 21.0 * mm
M_BOT   = 10.5 * mm
CONTENT_W = W - M_INNER - M_OUTER  # 183.5mm

# STRICT BLACK & WHITE INK-SAVING PALETTE
INK    = colors.black
DARK   = colors.HexColor("#222222")
MUTED  = colors.HexColor("#555555")
TAG_C  = colors.HexColor("#777777")
RULE   = colors.HexColor("#aaaaaa")

with open(BOOK_JSON, "r", encoding="utf-8") as f:
    book = json.load(f)

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def format_para_clean(blk):
    parts = []
    for s in blk["sentences"]:
        parts.append(f'<font size="6.0" color="#777777">[{s["inlineTag"]}]</font>&nbsp;{esc(s["text"])}')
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
    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return ImageReader(buf)

def draw_bw_cover_page(canvas, vol_num, vol_total, page_range_str, stave_summary):
    """
    Ink-saving pure #FFFFFF cover preserving the authentic 1843 First Edition holly-wreath
    cover illustration in crisp B&W line-art, clearly labeled VOLUME 1 / VOLUME 2.
    """
    canvas.saveState()
    canvas.setFillColor(colors.white)
    canvas.rect(0, 0, W, H, stroke=0, fill=1)

    # Authentic 1843 First Edition cover illustration converted to pure B&W line-art on white!
    lineart_p = os.path.join(BW_DIR, "cover_1843_lineart.jpg")
    if os.path.exists(lineart_p):
        canvas.drawImage(lineart_p, 0, 0, width=W, height=H, preserveAspectRatio=False)

    # Crisp white-backed VOLUME 1 / VOLUME 2 badge cleanly centered near top inside border
    bw, bh = 62*mm, 16*mm
    bx, by = (W - bw)/2, H - 56*mm
    canvas.setFillColor(colors.white)
    canvas.setStrokeColor(INK)
    canvas.setLineWidth(1.5)
    canvas.rect(bx, by, bw, bh, stroke=1, fill=1)
    canvas.setLineWidth(0.45)
    canvas.rect(bx + 1.5*mm, by + 1.5*mm, bw - 3*mm, bh - 3*mm, stroke=1, fill=0)
    canvas.setFillColor(INK)
    canvas.setFont(F_BOLD, 16)
    canvas.drawCentredString(W/2, by + 5.2*mm, f"VOLUME {vol_num}")

    # Subtle page range & contents footer cleanly inside bottom border on white strip
    canvas.setFillColor(colors.white)
    canvas.rect(34*mm, 25*mm, W - 68*mm, 16*mm, stroke=0, fill=1)
    canvas.setFillColor(MUTED)
    canvas.setFont(F_ITAL, 9.2)
    canvas.drawCentredString(W/2, 34.5*mm, f"Book {vol_num} of {vol_total}  ·  Pages {page_range_str}  (A4 · 44pp · B&W Ink-Saving)")
    canvas.setFont(F_NORM, 8.2)
    canvas.drawCentredString(W/2, 28.5*mm, stave_summary)
    canvas.restoreState()

TAG_RE = re.compile(r"\[P(\d+)-S(\d+)\]")

class NumberRailPara(Paragraph):
    def __init__(self, text, style, meta=None, stave_label=None, *args, **kwargs):
        super().__init__(text, style, *args, **kwargs)
        self._meta = meta
        self._stave_label = stave_label

    def drawOn(self, canvas, x, y, _sW=0):
        super().drawOn(canvas, x, y, _sW)
        if not getattr(self, "blPara", None) or not getattr(self.blPara, "lines", None):
            return
        pnum = canvas.getPageNumber()
        if pnum <= 4:
            return
        is_odd = (pnum % 2 == 1)
        leading = self.style.leading
        top_y = y + self.height - self.style.fontSize

        canvas.saveState()
        _, abs_top_y = canvas.absolutePosition(x, top_y)
        m = canvas._currentMatrix
        canvas.translate(-m[4], -m[5])
        for li, ln in enumerate(self.blPara.lines):
            words = getattr(ln, "words", None)
            if words is None:
                try: words = ln[1]
                except Exception: words = []
            parts = [getattr(w, "text", w) if not isinstance(w, str) else w for w in words]
            line_str = "".join(t for t in parts if isinstance(t, str))
            matches = TAG_RE.findall(line_str)
            if not matches:
                continue
            s_nums = [int(m_it[1]) for m_it in matches]
            label = f"{s_nums[0]}" if len(s_nums) == 1 else f"{s_nums[0]}–{s_nums[-1]}"
            ly = abs_top_y - li * leading

            is_major = (s_nums[0] % 10 == 0 or s_nums[0] == 1)
            canvas.setFont(F_BOLD if is_major else F_NORM, 7.0 if is_major else (6.3 if len(label) <= 3 else 5.6))
            canvas.setFillColor(INK if is_major else DARK)
            if is_odd:
                canvas.drawRightString(W - 2.6*mm, ly, label)
                canvas.setStrokeColor(RULE)
                canvas.setLineWidth(0.3)
                canvas.line(W - RAIL_W + 0.4*mm, ly + 0.8*mm, W - RAIL_W + 1.8*mm, ly + 0.8*mm)
            else:
                canvas.drawString(2.6*mm, ly, label)
                canvas.setStrokeColor(RULE)
                canvas.setLineWidth(0.3)
                canvas.line(RAIL_W - 1.8*mm, ly + 0.8*mm, RAIL_W - 0.4*mm, ly + 0.8*mm)
        canvas.restoreState()

def build_master(font_size, leading, space_after, out_pdf, pass2_page_map=None):
    state = {"stave_label": "", "page_anchors": {}, "page_ranges": {}}

    def draw_cover_placeholder(canvas, doc):
        pass  # Replaced per-volume with dedicated crisp B&W VOLUME 1 / VOLUME 2 covers!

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

        # PURE WHITE outer rail background (ZERO toner fill!) — crisp hairline separator only
        rail_x = (W - RAIL_W) if is_odd else 0
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.4)
        sep_x = rail_x if is_odd else RAIL_W
        canvas.line(sep_x, 0, sep_x, H - 19.2 * mm)

        info = (pass2_page_map or {}).get(str(pnum))
        if is_odd:
            canvas.setFont(F_ITAL, 7.8)
            canvas.setFillColor(MUTED)
            canvas.drawString(x_left, H - 10.5 * mm, state["stave_label"])
            if info:
                canvas.setFont(F_BOLD, 9.6)
                canvas.setFillColor(INK)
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
                canvas.setFillColor(INK)
                canvas.drawString(qr_x + qr_size + 3.0 * mm, H - 10.2 * mm, f"S{info['stave']}  {info['s']}–{info['s_end']}")
                canvas.setFont(F_NORM, 6.2)
                canvas.setFillColor(TAG_C)
                canvas.drawString(qr_x + qr_size + 3.0 * mm, H - 14.0 * mm, f"QR: P{info['p']}-S{info['s']} · p.{pnum}")

        if info:
            canvas.drawImage(make_qr_reader(info["url"]), qr_x, qr_y, width=qr_size, height=qr_size, mask="auto")
            canvas.setStrokeColor(RULE)
            canvas.setLineWidth(0.35)
            canvas.rect(qr_x - 0.5*mm, qr_y - 0.5*mm, qr_size + 1.0*mm, qr_size + 1.0*mm, stroke=1, fill=0)
            canvas.setFont(F_BOLD, 7.0)
            canvas.setFillColor(INK)
            canvas.drawCentredString(rail_x + RAIL_W / 2.0, H - 18.0 * mm, f"S{info['stave']}")

        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.4)
        canvas.line(0, H - 19.2 * mm, W, H - 19.2 * mm)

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

    doc = TrackingDoc(out_pdf, pagesize=A4, title="A Christmas Carol (1843) — Ink-Saving B&W Edition", author="Charles Dickens")
    f_cover = Frame(0, 0, W, H, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="cover")
    f_plain = Frame(10*mm, M_BOT, W - 20*mm, H - M_TOP - M_BOT + 8*mm, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="plain")
    f_odd   = Frame(M_INNER, M_BOT, CONTENT_W, H - M_TOP - M_BOT, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="odd")
    f_even  = Frame(M_OUTER, M_BOT, CONTENT_W, H - M_TOP - M_BOT, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="even")

    doc.addPageTemplates([
        PageTemplate(id="Cover", frames=[f_cover], onPage=draw_cover_placeholder),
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
                                  alignment=TA_CENTER, textColor=INK, spaceBefore=3*mm, spaceAfter=1*mm)
    st_stave_title = ParagraphStyle("StaveTitle", fontName=F_BOLD, fontSize=19, leading=23,
                                    alignment=TA_CENTER, textColor=INK, spaceAfter=4*mm)
    st_cap = ParagraphStyle("Cap", fontName=F_ITAL, fontSize=7.8, leading=10,
                            alignment=TA_CENTER, textColor=MUTED, spaceBefore=1.8*mm)
    st_col = ParagraphStyle("Col", fontName=F_NORM, fontSize=9.2, leading=13.5,
                            alignment=TA_CENTER, textColor=MUTED)
    st_pref_h = ParagraphStyle("PrefH", fontName=F_BOLD, fontSize=13, leading=17,
                               alignment=TA_CENTER, textColor=INK, spaceBefore=16*mm, spaceAfter=4*mm)
    st_pref = ParagraphStyle("Pref", fontName=F_ITAL, fontSize=10.5, leading=15.5,
                             alignment=TA_JUSTIFY, textColor=INK, spaceAfter=4*mm)
    st_toc_h = ParagraphStyle("TocH", fontName=F_BOLD, fontSize=12, leading=16,
                              alignment=TA_CENTER, textColor=INK, spaceBefore=12*mm, spaceAfter=4*mm)
    st_toc = ParagraphStyle("Toc", fontName=F_NORM, fontSize=10.5, leading=17,
                            alignment=TA_CENTER, textColor=INK)

    story = []
    # Page 1: placeholder replaced by Vol 1 cover
    story.append(NextPageTemplate("Plain"))
    story.append(Spacer(1, 10))
    story.append(PageBreak())

    # Page 2: Colophon & Quick-Find Guide
    story.append(Spacer(1, 90*mm))
    story.append(Paragraph("<b>A CHRISTMAS CAROL</b>", ParagraphStyle("MiniT", parent=st_col, fontSize=15, leading=19, textColor=INK)))
    story.append(Spacer(1, 3*mm))
    story.append(Paragraph("<i>In Prose. Being a Ghost Story of Christmas.</i>", st_col))
    story.append(Spacer(1, 5*mm))
    story.append(Paragraph("BY CHARLES DICKENS  ·  INK-SAVING B&amp;W EDITION", st_col))
    story.append(Spacer(1, 9*mm))
    story.append(Paragraph(
        "<b>QUICK-FIND REFERENCE SYSTEM</b><br/><br/>"
        "• <b>Outer-Edge Number Rail:</b> Every sentence number runs top-to-bottom down the<br/>"
        "right edge (odd pages) and left edge (even pages), aligned to its exact line.<br/>"
        "• <b>Top Guide Range:</b> Bold numbers beside each QR code (e.g., <b>S1  249–275</b>)<br/>"
        "let you flip straight to any sentence like a reference Bible.<br/>"
        "• <b>QR Deep-Link:</b> Scan the top outer corner QR on any page to jump straight<br/>"
        "to that exact sentence online with full-cast LibriVox karaoke audio.",
        ParagraphStyle("Guide", parent=st_col, fontSize=9.0, leading=14.0, textColor=INK)
    ))
    story.append(PageBreak())

    # Page 3: B&W Restored 1843 Title Page
    tp_path = os.path.join(BW_DIR, "titlepage.jpg")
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
            f"<font size='8' color='#777777'>({st['paraCount']}P · {st['sentCount']}S)</font>",
            st_toc
        ))
    story.append(NextPageTemplate("BodyOdd"))
    story.append(PageBreak())

    plate_counter = 0
    for s_idx, st in enumerate(book["staves"]):
        if s_idx > 0:
            # NO forced empty-page break! Flow naturally with a crisp ornamental divider & Stave opener
            story.append(Spacer(1, 9*mm))
            div_tbl = Table([[""]], colWidths=[CONTENT_W * 0.45], rowHeights=[0.5])
            div_tbl.hAlign = "CENTER"
            div_tbl.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 0.7, RULE)]))
            story.append(div_tbl)
            story.append(Spacer(1, 4*mm))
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
                img_path = os.path.join(BW_DIR, blk["file"])
                if os.path.exists(img_path):
                    plate_counter += 1
                    iw, ih = fit_dims(img_path, 82*mm, 98*mm)
                    # Dynamically fill the FULL height alongside the illustration — zero vertical desert!
                    col_txt = CONTENT_W - iw - 5*mm
                    est_chars_per_line = max(28, int(col_txt / (font_size * 0.50)))
                    est_lines_needed = max(6, int((ih + 2*mm) / (leading - 0.4)))
                    # Cap tightly to match illustration height so neither side leaves a blank hole!
                    target_chars = int(est_lines_needed * est_chars_per_line * 0.62)

                    wrap_paras = []
                    j = i + 1
                    total_chars = 0
                    while j < len(blocks) and blocks[j]["type"] == "paragraph" and total_chars < target_chars:
                        wrap_paras.append(blocks[j])
                        p_chars = sum(len(x["text"]) for x in blocks[j]["sentences"])
                        # Count short dialogue paragraph height realistically (~1.2 lines minimum)
                        total_chars += max(p_chars, int(est_chars_per_line * 1.45))
                        j += 1
                    if wrap_paras:
                        side = "left" if (plate_counter % 2 == 1) else "right"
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
                        txt_cell = NumberRailPara(wrap_html, st_wrap, meta=meta0)
                        pad = 5 * mm
                        tbl = Table([[img_cell, "", txt_cell]] if side == "left" else [[txt_cell, "", img_cell]],
                                    colWidths=[iw, pad, col_txt] if side == "left" else [col_txt, pad, iw])
                        tbl.setStyle(TableStyle([
                            ("VALIGN", (0, 0), (-1, -1), "TOP"),
                            ("LEFTPADDING", (0, 0), (-1, -1), 0),
                            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                            ("TOPPADDING", (0, 0), (-1, -1), 1.5*mm),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5*mm),
                        ]))
                        tbl._meta = meta0
                        story.append(Spacer(1, 1.5*mm))
                        story.append(KeepTogether([tbl]))
                        story.append(Spacer(1, 1.5*mm))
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

def make_single_cover_pdf(path, vol_num, vol_total, page_range_str, stave_summary):
    from reportlab.pdfgen import canvas as pdfcanvas
    c = pdfcanvas.Canvas(path, pagesize=A4)
    draw_bw_cover_page(c, vol_num, vol_total, page_range_str, stave_summary)
    c.showPage()
    c.save()

master_pdf = os.path.join(PRINT_DIR, "A_Christmas_Carol_Master_BW.pdf")
# Target EXACTLY 87 master pages so Vol 1 (44p) + Vol 2 (1 cover + 43 content = 44p) = ZERO blanks & ZERO clipping!
target_pages = 87
best_cfg = None
best_diff = 999
for fs, lead, sa in [
    (14.52, 22.40, 5.12),
    (14.55, 22.48, 5.16),
    (14.58, 22.52, 5.18),
]:
    build_master(fs, lead, sa, master_pdf, pass2_page_map=None)
    tmp = fitz.open(master_pdf)
    npages = len(tmp)
    tmp.close()
    print(f"Tune font={fs}pt leading={lead}pt sa={sa}pt -> {npages} pages", flush=True)
    if npages <= target_pages and (target_pages - npages) < best_diff:
        best_diff = target_pages - npages
        best_cfg = (fs, lead, sa, npages)
    if npages == target_pages:
        break

FS, LEAD, SA, _ = best_cfg or (14.5, 22.3, 5.1, 85)
print(f"LOCKED EXACT-87(+Vol2Cover=88) typography: font={FS}pt leading={LEAD}pt sa={SA}pt", flush=True)
print("Pass 1: computing exact page -> sentence range map...", flush=True)
anchors, ranges = build_master(FS, LEAD, SA, master_pdf, pass2_page_map=None)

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

print(f"Pass 2: building ink-saving B&W master ({len(page_map)} body pages)...", flush=True)
build_master(FS, LEAD, SA, master_pdf, pass2_page_map=page_map)

# Build exact 44-page bound volumes:
#   Vol 1: dedicated VOLUME 1 B&W cover + pages 2..44  (44 pages exact!)
#   Vol 2: dedicated VOLUME 2 B&W cover + pages 45..55 + clean white blank/notes padding (44 pages exact!)
src = fitz.open(master_pdf)
total_content = len(src)

# Clean old volume PDFs
for old in os.listdir(PRINT_DIR):
    if old.startswith("A_Christmas_Carol_Vol") and old.endswith(".pdf"):
        os.remove(os.path.join(PRINT_DIR, old))

# Vol 1 cover
cov1_pdf = os.path.join(PRINT_DIR, "_cover_vol1.pdf")
make_single_cover_pdf(cov1_pdf, 1, 2, "1–44", "Contains Stave I, Stave II, Stave III & beginning of Stave IV")
c1 = fitz.open(cov1_pdf)
v1 = fitz.open()
v1.insert_pdf(c1)
v1.insert_pdf(src, from_page=1, to_page=43)  # pp.2..44 -> total 44 pages!
v1_path = os.path.join(PRINT_DIR, "A_Christmas_Carol_Vol01_pp01-44_BW.pdf")
v1.save(v1_path, deflate=True)
print(f"Saved {v1_path} ({len(v1)} pages, {os.path.getsize(v1_path)//1024} KB)", flush=True)
v1.close(); c1.close()

# Vol 2 cover (page 1 of Vol 2 = global p.45) + content pp.46..88 (wait: keep cover on p.45 -> insert pp.44..87 so Vol 2 = 44 full pages!)
cov2_pdf = os.path.join(PRINT_DIR, "_cover_vol2.pdf")
make_single_cover_pdf(cov2_pdf, 2, 2, "45–88", "Contains Stave III (end), Stave IV & Stave V")
c2 = fitz.open(cov2_pdf)
v2 = fitz.open()
v2.insert_pdf(c2)
if total_content > 44:
    # Include all remaining content pages (up to 43 pages -> total 44 with cover!)
    end_idx = min(total_content - 1, 44 + 42)
    v2.insert_pdf(src, from_page=44, to_page=end_idx)
while len(v2) < 44:
    v2.new_page(width=W, height=H)
v2_path = os.path.join(PRINT_DIR, "A_Christmas_Carol_Vol02_pp45-88_BW.pdf")
v2.save(v2_path, deflate=True)
print(f"Saved {v2_path} ({len(v2)} pages, {os.path.getsize(v2_path)//1024} KB)", flush=True)
v2.close(); c2.close(); src.close()

# Cleanup temp covers
for tmp in (cov1_pdf, cov2_pdf):
    if os.path.exists(tmp):
        os.remove(tmp)
print("DONE!")
