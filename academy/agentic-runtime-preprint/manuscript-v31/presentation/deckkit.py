"""deckkit: shared layout helpers for the three industry decks built on 2026-12-09.

The look follows the 2026-10-26 and 2026-10-27 industry decks: warm ivory
background, navy titles, teal kicker, copper rule, PingFang SC throughout.
Every helper takes inches. Text that does not fit its box is collected in
`problems` and reported by `finish` instead of failing silently.
"""

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt


def rgb(value):
    return RGBColor.from_string(value)


FONT = "PingFang SC"
W, H = 13.333, 7.5
LEFT, RIGHT = 0.58, 12.75            # content margins, width 12.17

BG = rgb("F8F5EF")
NAVY = rgb("17384A")
TEAL = rgb("008A85")
COPPER = rgb("B8794E")
GRAY = rgb("6D807F")
BLUE = rgb("497A9E")
RED = rgb("B75749")
DARK = rgb("102E40")
MINT = rgb("BDE0DA")
PALE = rgb("BAC8C4")
TRACK = rgb("C8D4D0")
WHITE = rgb("FFFFFF")
P_GREEN = rgb("DFF1D7")
P_BLUE = rgb("DCF0F4")
P_LILAC = rgb("E9E0F3")
P_SAND = rgb("F3EADB")
P_ROSE = rgb("F6DFD9")

problems = []


# ---------- text ----------

def style(run, size, bold=False, color=NAVY):
    f = run.font
    f.name, f.size, f.bold = FONT, Pt(size), bold
    f.color.rgb = color
    rpr = run._r.get_or_add_rPr()
    prev = rpr.find(qn("a:latin"))
    for tag in ("a:ea", "a:cs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rpr, qn(tag))
            prev.addnext(el)
        el.set("typeface", FONT)
        prev = el


def lines_needed(text, size, width_in):
    """Lines a string needs at `size` in a box `width_in` wide (CJK is 1 em, ASCII 0.55 em)."""
    per_line = max(1.0, width_in * 72 / size)
    units = sum(1.0 if ord(ch) > 0x2E80 else 0.55 for ch in text)
    return max(1, int(-(-units // per_line)))


def para(tf, first, text, size, bold=False, color=NAVY, align=PP_ALIGN.LEFT, before=0):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    r = p.add_run()
    r.text = text
    style(r, size, bold, color)
    p.alignment = align
    if before:
        p.space_before = Pt(before)
    return p


def frame(shape, left, top, right, bottom, anchor=MSO_ANCHOR.TOP):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left, tf.margin_top = Inches(left), Inches(top)
    tf.margin_right, tf.margin_bottom = Inches(right), Inches(bottom)
    tf.vertical_anchor = anchor
    return tf


def textbox(slide, x, y, w, h, items, anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT,
            label="", name=None):
    """items: (text, size, bold, color[, space_before])."""
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        shape.name = name
    tf = frame(shape, 0, 0, 0, 0, anchor)
    used = 0.0
    for i, item in enumerate(items):
        text, size, bold, color = item[:4]
        before = item[4] if len(item) > 4 else 0
        para(tf, i == 0, text, size, bold, color, align, before)
        used += lines_needed(text, size, w) * size * 1.45 + before
    if used > h * 72 + 2:
        problems.append(f"{label or text[:14]}: needs {used:.0f}pt, has {h * 72:.0f}pt")
    return shape


# ---------- shapes ----------

def box(slide, x, y, w, h, fill=None, outline=None, line_w=1.0, radius=None, name=None):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius is not None else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.shadow.inherit = False
    if radius is not None:
        shape.adjustments[0] = radius
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    if outline is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = outline
        shape.line.width = Pt(line_w)
    if name:
        shape.name = name
    return shape


def card(slide, x, y, w, h, items, fill=WHITE, outline=None, pad=0.22,
         anchor=MSO_ANCHOR.TOP, radius=0.08, line_w=1.0, label=""):
    shape = box(slide, x, y, w, h, fill, outline, line_w, radius)
    tf = frame(shape, pad, pad * 0.7, pad, pad * 0.7, anchor)
    used = 0.0
    for i, item in enumerate(items):
        text, size, bold, color = item[:4]
        before = item[4] if len(item) > 4 else 0
        para(tf, i == 0, text, size, bold, color, PP_ALIGN.LEFT, before)
        used += lines_needed(text, size, w - 2 * pad) * size * 1.45 + before
    if used > (h - 1.4 * pad) * 72 + 2:
        problems.append(f"{label or items[0][0][:14]}: needs {used:.0f}pt, "
                        f"has {(h - 1.4 * pad) * 72:.0f}pt")
    return shape


def tag(slide, x, y, w, h, text, fill=NAVY, color=WHITE, size=15, bold=True, outline=None):
    """A solid label box with centred text, for labels laid over an illustration."""
    shape = box(slide, x, y, w, h, fill, outline)
    tf = frame(shape, 0.1, 0.02, 0.1, 0.02, MSO_ANCHOR.MIDDLE)
    para(tf, True, text, size, bold, color, PP_ALIGN.CENTER)
    if lines_needed(text, size, w - 0.2) > 1 or size * 1.45 > h * 72 + 2:
        problems.append(f"tag {text[:10]}: does not fit {w:.2f}x{h:.2f}in")
    return shape


def strip(slide, y, text, h=0.56, fill=P_LILAC, outline=None, color=NAVY, size=18,
          bold=True, x=LEFT, w=RIGHT - LEFT, radius=0.14, label="strip"):
    shape = box(slide, x, y, w, h, fill, outline, 1.5, radius)
    tf = frame(shape, 0.25, 0.04, 0.25, 0.04, MSO_ANCHOR.MIDDLE)
    para(tf, True, text, size, bold, color)
    if lines_needed(text, size, w - 0.5) * size * 1.45 > h * 72 + 2:
        problems.append(f"{label}: {lines_needed(text, size, w - 0.5)} lines in {h:.2f}in")
    return shape


def rule(slide, x, y, w, color=COPPER, weight=3):
    return box(slide, x, y, w, weight / 72, color)


def connector(slide, x1, y1, x2, y2, color=GRAY, width=1.5, arrow=True):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                                      Inches(x2), Inches(y2))
    conn.line.color.rgb = color
    conn.line.width = Pt(width)
    if arrow:
        ln = conn.line._get_or_add_ln()
        tail = etree.SubElement(ln, qn("a:tailEnd"))
        tail.set("type", "triangle")
        tail.set("w", "med")
        tail.set("len", "med")
    return conn


def picture(slide, path, x=0, y=0, w=W, h=H, crop=None):
    """Place an image in a box. `crop` (fractions) must keep the visible aspect equal to the box."""
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    for side in ("left", "top", "right", "bottom"):
        if crop and side in crop:
            setattr(pic, f"crop_{side}", crop[side])
    return pic


def stackbar(slide, x, y, w, h, segs):
    """segs: (value, color). Returns [(x, width), ...] of the drawn segments."""
    total = sum(v for v, _ in segs)
    out, cx = [], x
    for v, color in segs:
        sw = w * v / total
        box(slide, cx, y, sw, h, color)
        out.append((cx, sw))
        cx += sw
    return out


def kpi(slide, x, y, w, number, label, color=NAVY, size=52.5, label_size=15):
    textbox(slide, x, y, w, size * 1.45 / 72, [(number, size, True, color)], label="kpi")
    textbox(slide, x, y + size * 1.45 / 72 + 0.04, w, 0.5, [(label, label_size, False, GRAY)],
            label="kpi label")


# ---------- tables ----------

def borders(cell, sides):
    """Thin rules on the given sides. XML needs lnL, lnR, lnT, lnB before the cell fill."""
    tcpr = cell._tc.get_or_add_tcPr()
    for side in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        for el in tcpr.findall(qn(side)):
            tcpr.remove(el)
    for side in ("a:lnB", "a:lnT", "a:lnR", "a:lnL"):
        if side[3:] not in sides:
            continue
        ln = etree.Element(qn(side))
        ln.set("w", "9525")
        fill = etree.SubElement(ln, qn("a:solidFill"))
        etree.SubElement(fill, qn("a:srgbClr")).set("val", "C8D4D0")
        etree.SubElement(ln, qn("a:prstDash")).set("val", "solid")
        tcpr.insert(0, ln)


def table(slide, x, y, widths, rows, head_fill=P_GREEN, body_fill=P_BLUE, alt_fill=None,
          size=15, head_size=None, min_h=0.42, pad_v=0.07, limit=6.78, label="",
          bold_first=False):
    """Row heights follow the text each cell needs. `limit` is the lowest allowed bottom edge."""
    head_size = head_size or size
    heights = []
    for i, row in enumerate(rows):
        need = 0.0
        for j, text in enumerate(row):
            s = head_size if i == 0 else size
            n = sum(lines_needed(part, s, widths[j] - 0.26) for part in str(text).split("\n"))
            need = max(need, n * s * 1.45 + 2 * pad_v * 72)
        heights.append(max(min_h, need / 72))
    total = sum(heights)
    if y + total > limit:
        problems.append(f"{label}: table bottom {y + total:.2f}in exceeds {limit:.2f}in")
    shape = slide.shapes.add_table(len(rows), len(widths), Inches(x), Inches(y),
                                   Inches(sum(widths)), Inches(total))
    t = shape.table
    tblpr = t._tbl.tblPr
    for a in ("firstRow", "bandRow", "firstCol", "bandCol", "lastRow", "lastCol"):
        tblpr.set(a, "0")
    sid = tblpr.find(qn("a:tableStyleId"))
    if sid is not None:
        tblpr.remove(sid)
    for j, w in enumerate(widths):
        t.columns[j].width = Inches(w)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(heights[i])
        fill = head_fill if i == 0 else (alt_fill if (alt_fill and i % 2 == 0) else body_fill)
        for j, text in enumerate(row):
            cell = t.cell(i, j)
            cell.margin_left, cell.margin_right = Inches(0.12), Inches(0.1)
            cell.margin_top, cell.margin_bottom = Inches(pad_v), Inches(pad_v)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = fill
            borders(cell, "LRTB" if i == 0 else "RB")
            tf = cell.text_frame
            tf.word_wrap = True
            for k, part in enumerate(str(text).split("\n")):
                para(tf, k == 0, part, head_size if i == 0 else size,
                     i == 0 or (bold_first and j == 0), NAVY)
    return shape


# ---------- slides ----------

def new_deck():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    return prs


def blank(prs):
    layout = next(l for l in prs.slide_layouts if l.name == "Blank")
    s = prs.slides.add_slide(layout)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    return s


def footer(slide, text):
    textbox(slide, LEFT, 7.09, 11.4, 0.25, [(text, 10, False, GRAY)], label="footer", name="footer")
    textbox(slide, 12.23, 7.01, 0.52, 0.31, [("0", 15, False, GRAY)], align=PP_ALIGN.RIGHT,
            label="page", name="pagenum")


def slide(prs, kicker, title, foot, notes, lead=None, sources="", title_size=33.75):
    """A content slide: kicker, title, optional lead line, footer with page number, notes."""
    s = blank(prs)
    textbox(s, LEFT, 0.29, RIGHT - LEFT, 0.31, [(kicker, 12.75, True, TEAL)], label="kicker")
    textbox(s, LEFT - 0.02, 0.78, RIGHT - LEFT + 0.06, 0.69,
            [(title, title_size, True, NAVY)], label="title")
    if lead:
        textbox(s, LEFT, 1.52, RIGHT - LEFT, 0.5, [(lead, 18, False, GRAY)], label="lead")
    footer(s, foot)
    set_notes(s, notes, sources)
    return s


def cover(prs, kicker, title, sub, gray, teal, version, image=None, notes="", sources="",
          title_w=7.0):
    """Cover in the style of the 2026-10-26 deck: text on the left, art on the right."""
    s = blank(prs)
    if image:
        picture(s, image)
    textbox(s, 0.60, 0.60, 6.9, 0.38, [(kicker, 17.25, True, TEAL)], label="cover kicker")
    textbox(s, 0.60, 1.80, title_w, 1.15, [(title, 57, True, NAVY)], label="cover title")
    if sub:
        textbox(s, 0.65, 3.06, 6.77, 0.75, [(sub, 34.5, True, NAVY)], label="cover sub")
    rule(s, 0.65, 4.35, 3.5)
    textbox(s, 0.65, 4.71, 6.77, 0.47, [(gray, 20.25, False, GRAY)], label="cover gray")
    textbox(s, 0.65, 5.35, 6.98, 0.56, [(teal, 21.75, True, TEAL)], label="cover teal")
    textbox(s, 0.65, 6.81, 7.29, 0.29, [(version, 13.5, False, GRAY)], label="cover version")
    textbox(s, 12.23, 7.01, 0.52, 0.31, [("0", 15, False, GRAY)], align=PP_ALIGN.RIGHT,
            label="page", name="pagenum")
    set_notes(s, notes, sources)
    return s


def set_notes(slide, notes, sources=""):
    slide.notes_slide.notes_text_frame.text = notes + (f"\n\n[Sources]\n{sources}" if sources else "")


def number(prs):
    for n, s in enumerate(prs.slides, 1):
        for shape in s.shapes:
            if shape.name == "pagenum":
                shape.text_frame.paragraphs[0].runs[0].text = f"{n:02d}"


def finish(prs, out, title=None):
    """Number pages, check that everything sits on the canvas and has notes, then save."""
    number(prs)
    for n, s in enumerate(prs.slides, 1):
        for sh in s.shapes:
            if (sh.left < -Emu(20000) or sh.top < -Emu(20000)
                    or sh.left + sh.width > Inches(W) + Emu(20000)
                    or sh.top + sh.height > Inches(H) + Emu(20000)):
                problems.append(f"slide {n}: {sh.name} outside canvas")
        if not s.has_notes_slide or not s.notes_slide.notes_text_frame.text.strip():
            problems.append(f"slide {n}: empty notes")
    if title:
        prs.core_properties.title = title
    prs.core_properties.author = "Yaxiao Liu"
    prs.save(str(out))
    print(f"{len(prs.slides)} slides -> {out}")
    print("\n".join(problems) if problems else "layout audit: no overflow detected")
    return problems
