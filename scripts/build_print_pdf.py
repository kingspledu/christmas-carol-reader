import os
import json
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image as RLImage,
    PageBreak, NextPageTemplate
)
from PIL import Image as PILImage
import fitz  # PyMuPDF for exact 44-page volume splitting & QA render

PROJ = r"C:\Users\고보민\.gemini\antigravity\scratch\christmas-carol-reader"
BOOK_JSON = os.path.join(PROJ, "data", "book.json")
ENH_DIR = os.path.join(PROJ, "assets", "enhanced")
PRINT_DIR = os.path.join(PROJ, "print")
os.makedirs(PRINT_DIR, exist_ok=True)

# Register Georgia serif fonts if available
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
M_OUTER = 9.5 * mm
M_INNER = 12.5 * mm
M_TOP = 11.5 * mm
M_BOT = 10.5 * mm

INK = colors.HexColor("#1c1814")
MUTED = colors.HexColor("#6b5e50")
ACCENT = colors.HexColor("#7a1f1f")  # Victorian crimson
RULE = colors.HexColor("#cfc3b4")

with open(BOOK_JSON, "r", encoding="utf-8") as f:
    book = json.load(f)

def escape_xml(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def fit_image_dims(path, max_w, max_h):
    with PILImage.open(path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    return iw * ratio, ih * ratio

def build_master(font_size, leading, space_after, out_pdf):
    # Track current stave title for running header
    state = {"stave_label": ""}

    def draw_cover(canvas, doc):
        canvas.saveState()
        cover_path = os.path.join(ENH_DIR, "bookcover.jpg")
        # Full bleed cover
        canvas.drawImage(cover_path, 0, 0, width=W, height=H, preserveAspectRatio=True, anchor="c")
        canvas.restoreState()

    def draw_plain(canvas, doc):
        pass

    def draw_body(canvas, doc):
        canvas.saveState()
        pnum = doc.page
        is_odd = (pnum % 2 == 1)
        x_left = M_INNER if is_odd else M_OUTER
        x_right = W - (M_OUTER if is_odd else M_INNER)
        # Running header
        canvas.setFont(F_ITAL, 7.5)
        canvas.setFillColor(MUTED)
        if is_odd:
            canvas.drawRightString(x_right, H - 7.8 * mm, state["stave_label"])
        else:
            canvas.drawString(x_left, H - 7.8 * mm, "A Christmas Carol — Charles Dickens (1843)")
        # Hairline rule
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.35)
        canvas.line(x_left, H - 9.2 * mm, x_right, H - 9.2 * mm)
        # Page number bottom outer
        canvas.setFont(F_NORM, 8)
        canvas.setFillColor(MUTED)
        canvas.drawCentredString((x_left + x_right) / 2, 5.5 * mm, str(pnum))
        canvas.restoreState()

    class StaveDoc(BaseDocTemplate):
        def afterFlowable(self, flowable):
            if hasattr(flowable, "_stave_label"):
                state["stave_label"] = flowable._stave_label

    doc = StaveDoc(out_pdf, pagesize=A4, title="A Christmas Carol (1843) — Print Edition", author="Charles Dickens")

    f_cover = Frame(0, 0, W, H, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="cover")
    f_plain = Frame(M_OUTER, M_TOP, W - 2 * M_OUTER, H - M_TOP - M_BOT, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="plain")
    f_odd = Frame(M_INNER, M_BOT, W - M_INNER - M_OUTER, H - M_TOP - M_BOT, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="odd")
    f_even = Frame(M_OUTER, M_BOT, W - M_INNER - M_OUTER, H - M_TOP - M_BOT, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="even")

    doc.addPageTemplates([
        PageTemplate(id="Cover", frames=[f_cover], onPage=draw_cover),
        PageTemplate(id="Plain", frames=[f_plain], onPage=draw_plain),
        PageTemplate(id="BodyOdd", frames=[f_odd], onPage=draw_body),
        PageTemplate(id="BodyEven", frames=[f_even], onPage=draw_body),
    ])

    st_body = ParagraphStyle("Body", fontName=F_NORM, fontSize=font_size, leading=leading,
                             alignment=TA_JUSTIFY, textColor=INK, firstLineIndent=4.5 * mm,
                             spaceAfter=space_after)
    st_body_first = ParagraphStyle("BodyFirst", parent=st_body, firstLineIndent=0)
    st_stave_num = ParagraphStyle("StaveNum", fontName=F_BOLD, fontSize=11, leading=14,
                                  alignment=TA_CENTER, textColor=ACCENT, spaceBefore=6 * mm, spaceAfter=1.5 * mm)
    st_stave_title = ParagraphStyle("StaveTitle", fontName=F_BOLD, fontSize=19, leading=23,
                                    alignment=TA_CENTER, textColor=INK, spaceAfter=5 * mm)
    st_cap = ParagraphStyle("Cap", fontName=F_ITAL, fontSize=8.5, leading=11,
                            alignment=TA_CENTER, textColor=MUTED, spaceBefore=2.5 * mm)
    st_col = ParagraphStyle("Col", fontName=F_NORM, fontSize=9, leading=13,
                            alignment=TA_CENTER, textColor=MUTED)
    st_pref_h = ParagraphStyle("PrefH", fontName=F_BOLD, fontSize=13, leading=17,
                               alignment=TA_CENTER, textColor=ACCENT, spaceBefore=18 * mm, spaceAfter=4 * mm)
    st_pref = ParagraphStyle("Pref", fontName=F_ITAL, fontSize=10.5, leading=15.5,
                             alignment=TA_JUSTIFY, textColor=INK, spaceAfter=4 * mm)
    st_toc_h = ParagraphStyle("TocH", fontName=F_BOLD, fontSize=12, leading=16,
                              alignment=TA_CENTER, textColor=ACCENT, spaceBefore=14 * mm, spaceAfter=4 * mm)
    st_toc = ParagraphStyle("Toc", fontName=F_NORM, fontSize=10.5, leading=17,
                            alignment=TA_CENTER, textColor=INK)

    story = []
    # Page 1: Full-bleed 1843 cover
    story.append(NextPageTemplate("Plain"))
    story.append(Spacer(1, 10))
    story.append(PageBreak())

    # Page 2: Minimal colophon
    story.append(Spacer(1, 115 * mm))
    story.append(Paragraph("<b>A CHRISTMAS CAROL</b>", ParagraphStyle("MiniT", parent=st_col, fontSize=14, leading=18, textColor=INK)))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("<i>In Prose. Being a Ghost Story of Christmas.</i>", st_col))
    story.append(Spacer(1, 5 * mm))
    story.append(Paragraph("BY CHARLES DICKENS", st_col))
    story.append(Paragraph("WITH ILLUSTRATIONS BY JOHN LEECH", st_col))
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph("Originally published in London by Chapman &amp; Hall, December 1843.", st_col))
    story.append(Paragraph("This A4 bound edition reproduces the complete original English text<br/>with print-enhanced 300 DPI restorations of the 1843 cover, title page, and all eight original plates.", st_col))
    story.append(PageBreak())

    # Page 3: 1843 Title Page
    tp_path = os.path.join(ENH_DIR, "titlepage.jpg")
    tw, th = fit_image_dims(tp_path, W - 24 * mm, H - 36 * mm)
    story.append(Spacer(1, (H - M_TOP - M_BOT - th - 14 * mm) / 2))
    img_tp = RLImage(tp_path, width=tw, height=th)
    img_tp.hAlign = "CENTER"
    story.append(img_tp)
    story.append(Paragraph("Title Page of the 1843 First Edition", st_cap))
    story.append(PageBreak())

    # Page 4: Preface + Contents
    story.append(Paragraph("PREFACE", st_pref_h))
    for pp in book["preface"].split("\n\n"):
        if pp.strip():
            story.append(Paragraph(escape_xml(pp.strip()), st_pref))
    story.append(Paragraph("CONTENTS", st_toc_h))
    for st in book["staves"]:
        story.append(Paragraph(f"<b>{st['heading']}</b> &nbsp;&mdash;&nbsp; {escape_xml(st['title'])}", st_toc))
    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph("<i>Original Plates by John Leech (1843)</i>", st_col))
    plates_list = [
        ("01.jpg", "Stave I — Marley’s Ghost"),
        ("02.jpg", "Stave I — Ghosts of Departed Usurers"),
        ("03.jpg", "Stave II — Mr. Fezziwig’s Ball"),
        ("04.jpg", "Stave II — Scrooge Extinguishes the First of the Three Spirits"),
        ("05.jpg", "Stave III — Scrooge’s Third Visitor"),
        ("06.jpg", "Stave III — Ignorance and Want"),
        ("07.jpg", "Stave IV — The Last of the Spirits"),
        ("08.jpg", "Stave V — Scrooge and Bob Cratchit"),
    ]
    for _, lbl in plates_list:
        story.append(Paragraph(lbl, ParagraphStyle("PL", parent=st_col, fontSize=8.5, leading=12.5)))

    story.append(NextPageTemplate("BodyOdd"))
    story.append(PageBreak())

    # Staves I - V
    for idx, st in enumerate(book["staves"]):
        if idx > 0:
            story.append(PageBreak())
        p_num = Paragraph(st["heading"], st_stave_num)
        p_num._stave_label = f"{st['heading']} — {st['title']}"
        story.append(p_num)
        story.append(Paragraph(escape_xml(st["title"]), st_stave_title))
        first_para = True
        for blk in st["blocks"]:
            if blk["type"] == "image":
                img_path = os.path.join(ENH_DIR, blk["file"])
                if os.path.exists(img_path):
                    # Full-width plate centered nicely with minimal margin
                    max_w = W - M_INNER - M_OUTER - 8 * mm
                    max_h = 155 * mm
                    iw, ih = fit_image_dims(img_path, max_w, max_h)
                    story.append(Spacer(1, 3.5 * mm))
                    im_obj = RLImage(img_path, width=iw, height=ih)
                    im_obj.hAlign = "CENTER"
                    story.append(im_obj)
                    story.append(Paragraph(escape_xml(blk["caption"]), st_cap))
                    story.append(Spacer(1, 3.5 * mm))
                    first_para = True
            else:
                text = " ".join(s["text"] for s in blk["sentences"])
                style = st_body_first if first_para else st_body
                story.append(Paragraph(escape_xml(text), style))
                first_para = False

    # End mark
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph("<b>THE END</b>", ParagraphStyle("End", parent=st_stave_num, fontSize=12, spaceBefore=6 * mm)))

    doc.build(story)
    pdf = fitz.open(out_pdf)
    n = len(pdf)
    pdf.close()
    return n

# Initialize best variable
best = None
# Tune typography with at most 2 fast passes (exact 44p x N volumes)
master_pdf = os.path.join(PRINT_DIR, "A_Christmas_Carol_Master.pdf")
# Fast print-safe check: try 12.2pt first, then adjust once
candidates = [(12.2, 16.5, 3.0), (13.2, 18.0, 3.5)]
for fs, lead, sa in candidates:
    print(f"Building font={fs}pt leading={lead}pt...", flush=True)
    pages = build_master(fs, lead, sa, master_pdf)
    print(f"  -> {pages} pages", flush=True)
    if pages <= 88:
        best = (fs, lead, sa, pages)
    if 84 <= pages <= 88:
        break

if best is None:
    best = (10.8, 14.4, 2.5, build_master(10.8, 14.4, 2.5, master_pdf))
print(f"\nLOCKED typography: font={best[0]}pt leading={best[1]}pt -> {best[3]} pages", flush=True)

# Pad to exact multiple of 44 pages and split into Volume_01, Volume_02, ...
src = fitz.open(master_pdf)
total = len(src)
vol_count = max(1, (total + 43) // 44)
target_total = vol_count * 44
while len(src) < target_total:
    src.new_page(width=W, height=H)
src.save(os.path.join(PRINT_DIR, "A_Christmas_Carol_Full_88p.pdf"), deflate=True)

for v in range(vol_count):
    start = v * 44
    end = start + 43
    vdoc = fitz.open()
    vdoc.insert_pdf(src, from_page=start, to_page=end)
    vpath = os.path.join(PRINT_DIR, f"A_Christmas_Carol_Vol{v+1:02d}_pp{start+1:02d}-{end+1:02d}.pdf")
    vdoc.save(vpath, deflate=True)
    vdoc.close()
    print(f"Saved {vpath} (44 pages, {os.path.getsize(vpath)//1024} KB)")

src.close()
print("DONE!")
