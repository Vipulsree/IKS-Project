"""Build the presentation in the RVCE review format:
report/IKS_Project_Presentation_RVCE.pptx.

The format (background, logo, header, heading, dotted progress line, Morph
transition, fonts and font sizes) is that of the IDP Phase 1 review deck; its
empty title, content and thank-you slides are in report/template/rvce_base.pptx.
Every result shown is read from outputs/data, as in make_slides.py.

    python report/make_slides_rvce.py              build the deck
    python report/make_slides_rvce.py --png DIR    also save slide images
"""

from __future__ import annotations

import copy
import io
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_slides as ms  # noqa: E402

ROOT = ms.ROOT
FIG = ms.FIG
BASE = ROOT / "report" / "template" / "rvce_base.pptx"
OUT = ROOT / "report" / "IKS_Project_Presentation_RVCE.pptx"

# fonts of the review template
COND = "Bahnschrift Condensed"           # body 14 or 12; mapping tables 10 to 11.5
HEAD = "Bahnschrift SemiBold SemiConden"  # headings 16, letter-spaced, grey
TIMES = "Times New Roman"                 # literature table 14/12; references 10

BLACK, DARK, GREY = "000000", "262626", "595959"
RED = "B71C1C"                            # mapping tables and cards
HEADER_TEXT = "IKS – Indian Knowledge Systems"
NB = chr(0xA0)
MINUS = "–"                               # Bahnschrift has no true minus sign


def plain_sup(t: str) -> str:
    """'10⁻¹⁵' -> '10^{–15}': Bahnschrift lacks some superscript characters."""
    back = str.maketrans("⁻⁰¹²³⁴⁵⁶⁷⁸⁹", MINUS + "0123456789")
    return re.sub("([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)", lambda m: "^{" + m.group(1).translate(back) + "}", t)


def mn(x: float, nd: int = 2) -> str:
    return f"{x:.{nd}f}".replace("-", MINUS)


# ---------------------------------------------------------------- helpers
def fmt(run, size, bold=False, color=BLACK, font=COND, italic=False):
    f = run.font
    f.name, f.size, f.bold, f.italic = font, Pt(size), bold, italic
    f.color.rgb = RGBColor.from_string(color)


def put(par, text, size, **kw):
    """Add text to a paragraph; **double asterisks** mark bold and ^{...} a
    superscript."""
    bold = kw.pop("bold", False)
    for k, part in enumerate(text.split("**")):
        for j, piece in enumerate(re.split(r"\^\{(.*?)\}", part)):
            if piece:
                r = par.add_run()
                r.text = piece
                fmt(r, size, bold=bold or k % 2 == 1, **kw)
                if j % 2 == 1:
                    r._r.get_or_add_rPr().set("baseline", "30000")


def bullet(par, indent=0.19):
    ppr = par._p.get_or_add_pPr()
    ppr.set("marL", str(Inches(indent)))
    ppr.set("indent", str(-Inches(indent)))
    etree.SubElement(ppr, qn("a:buFont")).set("typeface", "Arial")
    etree.SubElement(ppr, qn("a:buChar")).set("char", "•")


def text(slide, x, y, w, h, items, size=14, bullets=False, line=1.0, after=0, name="Text",
         anchor="t", align="l", margin=None, **kw):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    box.name = name
    tf = box.text_frame
    tf.word_wrap, tf.auto_size = True, MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE}[anchor]
    if margin is not None:
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(margin)
    for i, it in enumerate([items] if isinstance(items, str) else items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing, p.space_after, p.space_before = line, Pt(after), Pt(0)
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER}[align]
        put(p, it, size, **kw)
        if bullets:
            bullet(p)
    return box


def picture(slide, src, x, y, w, h, alt, crop=None, name="Figure"):
    """Fit a figure (optionally cropped, as fractions) into a box."""
    im = Image.open(src).convert("RGB")
    if crop:
        W, H = im.size
        im = im.crop((int(crop[0] * W), int(crop[1] * H), int(crop[2] * W), int(crop[3] * H)))
    buf = io.BytesIO()
    im.save(buf, "PNG")
    buf.seek(0)
    a = im.size[0] / im.size[1]
    iw, ih = (h * a, h) if w / h > a else (w, w / a)
    pic = slide.shapes.add_picture(buf, Inches(x + (w - iw) / 2), Inches(y + (h - ih) / 2),
                                   Inches(iw), Inches(ih))
    pic.name = name
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    return pic


def new_table(slide, x, y, widths, heights, name):
    gf = slide.shapes.add_table(len(heights), len(widths), Inches(x), Inches(y),
                                Inches(sum(widths)), Inches(sum(heights)))
    gf.name = name
    t = gf.table
    t._tbl.tblPr.set("bandRow", "0")
    for c, w in zip(t.columns, widths):
        c.width = Inches(w)
    for r, h in zip(t.rows, heights):
        r.height = Inches(h)
    return t


def fill_cell(cell, value, size, fill=None, bold=False, color=DARK, align="l", font=COND):
    cell.text_frame.word_wrap = True
    p = cell.text_frame.paragraphs[0]
    p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "j": PP_ALIGN.JUSTIFY}[align]
    put(p, value, size, bold=bold, color=color, font=font)
    if fill:
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor.from_string(fill)
    else:
        cell.fill.background()


def red_table(slide, y, widths, rows, heights, centre=(), name="Table", x=0.45, size=10,
              fills=None, body_bold_first=True):
    """The template's mapping table: red header 10.5, body 10, banded rows."""
    t = new_table(slide, x, y, widths, heights, name)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.cell(i, j)
            al = "c" if j in centre else "l"
            if i == 0:
                fill_cell(c, v, 10.5, RED, True, "FFFFFF", al)
            else:
                band = "FFFFFF" if i % 2 else "F7F7F7"
                f = (fills or {}).get((i, j), band)
                first = j == 0 and body_bold_first
                fill_cell(c, v, size, f, first, RED if first else DARK, al)
            c.margin_left = c.margin_right = Inches(0.05)
            c.margin_top = c.margin_bottom = Inches(0.02)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
    return t


def lit_table(slide, rows):
    """The template's literature table: Times New Roman, black rules."""
    t = new_table(slide, 0.49, 1.22, [2.96, 0.93, 4.99], [0.36] + [1.02] * len(rows),
                  "Literature table")
    for i, row in enumerate([("TITLE", "YEAR", "TECHNICAL SUMMARY"), *rows]):
        for j, v in enumerate(row):
            c = t.cell(i, j)
            if i == 0:
                fill_cell(c, v, 14, None, True, BLACK, "c", TIMES)
            else:
                fill_cell(c, v, 12, None, j < 2, BLACK, "j" if j == 2 else "l", TIMES)
            tcpr = c._tc.get_or_add_tcPr()
            for k, side in enumerate(("lnL", "lnR", "lnT", "lnB")):
                ln = etree.Element(qn(f"a:{side}"), w="12700")
                etree.SubElement(etree.SubElement(ln, qn("a:solidFill")),
                                 qn("a:schemeClr")).set("val", "tx1")
                tcpr.insert(k, ln)


def cards(slide, entries, y=1.25, h=3.3, size=12.5):
    """The template's cards: red rounded header (13 bold), text 12.5."""
    n = len(entries)
    gap = 0.25
    w = (9.1 - gap * (n - 1)) / n
    for i, (title, items) in enumerate(entries):
        x = 0.45 + i * (w + gap)
        for yy, hh, fill, line, adj in ((y, h, "FAFAFA", "D9D9D9", 0.05),
                                        (y, 0.55, RED, None, 0.2)):
            r = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(yy),
                                       Inches(w), Inches(hh))
            r.name = f"Card {i + 1}" + ("" if line else " header")
            r.adjustments[0] = adj
            r.fill.solid()
            r.fill.fore_color.rgb = RGBColor.from_string(fill)
            if line:
                r.line.color.rgb = RGBColor.from_string(line)
                r.line.width = Pt(0.75)
            else:
                r.line.fill.background()
            etree.SubElement(r._element.spPr, qn("a:effectLst"))
        text(slide, x + 0.12, y, w - 0.24, 0.55, title, 13, bold=True, color="FFFFFF",
             anchor="m", margin=0, name=f"Card {i + 1} title")
        text(slide, x + 0.15, y + 0.7, w - 0.3, h - 0.8, items, size, after=10, color=DARK,
             margin=0, name=f"Card {i + 1} text")


def sound(deck, slide, wav, x, y, label):
    path = ms.AUDIO / wav
    assert path.exists(), path
    ms.AUDIO_EMBEDS.append((deck.number(slide), path, x, y, 0.36))
    text(slide, x + 0.42, y - 0.02, 2.2, 0.4, f"**{label}** (click to play)", 12, anchor="m",
         margin=0, name=f"Sound label {wav}")


# ---------------------------------------------------------------- line drawings
def drawing(kind: str, size=(2.4, 1.5)) -> io.BytesIO:
    """Small line drawings in the grey outline style of the template's icons."""
    fig, ax = plt.subplots(figsize=size, dpi=300)
    g, acc = "#5f5f5f", "#B71C1C"
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    u = np.linspace(0, 1, 100)
    X = 0.06 + 0.88 * u
    if kind == "string":            # Helmholtz motion: two straight parts and a corner
        for s in (1, -1):
            ax.plot(X, 0.5 + s * 1.3 * u * (1 - u), "--", color="#a8a8a8", lw=1)
        c = 0.4
        ax.plot([X[0], 0.06 + 0.88 * c, X[-1]], [0.5, 0.5 + 1.3 * c * (1 - c), 0.5], color=g, lw=2.2)
        ax.plot([0.85, 0.85], [0.3, 0.86], color=acc, lw=4, solid_capstyle="round")
        ax.plot([X[0], X[-1]], [0.5, 0.5], "o", color=g, ms=5)
    elif kind == "skin":            # a stretched membrane fixed at its rim
        th = np.linspace(0, 2 * np.pi, 200)
        for r, lw in ((1, 2.2), (0.72, 1), (0.44, 1), (0.18, 1)):
            ax.plot(0.5 + 0.42 * r * np.cos(th), 0.40 + 0.30 * r * np.sin(th),
                    color=g if r == 1 else "#8a8a8a", lw=lw)
        ax.plot([0.5, 0.5], [0.42, 0.92], color=acc, lw=4, solid_capstyle="round")
    elif kind == "tarab":           # many thin strings, one of them ringing
        for k, y in enumerate(np.linspace(0.14, 0.86, 8)):
            if k == 4:
                for s in (1, -1):
                    ax.plot(X, y + s * 0.17 * u * (1 - u), color=acc, lw=1.6)
            else:
                ax.plot([X[0], X[-1]], [y, y], color="#8a8a8a", lw=1.1)
        for x in (X[0], X[-1]):
            ax.plot([x, x], [0.08, 0.92], color=g, lw=3)
    elif kind == "bow":
        ax.plot([0.1, 0.9], [0.2, 0.8], color=g, lw=3)
        ax.plot([0.16, 0.95], [0.1, 0.7], color="#8a8a8a", lw=1.5)
        ax.plot([0.25, 0.75], [0.85, 0.12], color=acc, lw=3)
    elif kind == "grid":
        for y in (0.25, 0.5, 0.75):
            ax.plot([0.1, 0.9], [y, y], color="#b0b0b0", lw=1)
        xs = np.linspace(0.12, 0.88, 6)
        ax.plot(xs, 0.5 + 0.28 * np.sin(np.pi * (xs - 0.12) / 0.76), "-o", color=g, lw=2, ms=7,
                mfc="white", mew=2)
    elif kind == "check":
        th = np.linspace(0, 2 * np.pi, 100)
        ax.plot(0.5 + 0.4 * np.cos(th), 0.5 + 0.4 * np.sin(th), color=g, lw=2.5)
        ax.plot([0.3, 0.45, 0.72], [0.5, 0.33, 0.68], color=acc, lw=4)
    elif kind == "sound":
        ax.plot(X, 0.5 + 0.38 * np.sin(6 * np.pi * u) * np.exp(-2 * u), color=g, lw=3)
    buf = io.BytesIO()
    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(buf, transparent=True)
    plt.close(fig)
    buf.seek(0)
    return buf


def add_drawing(slide, kind, x, y, w, h, alt):
    pic = slide.shapes.add_picture(drawing(kind, (w if w > 1 else 1, h if w > 1 else 1)),
                                   Inches(x), Inches(y), Inches(w), Inches(h))
    pic.name = f"Drawing {kind}"
    pic._element.nvPicPr.cNvPr.set("descr", alt)


# ---------------------------------------------------------------- the deck
class Deck:
    def __init__(self):
        self.prs = Presentation(BASE)
        self.title, self.proto, self.thanks = list(self.prs.slides)
        self.layout = self.proto.slide_layout
        self.keep = [copy.deepcopy(sh._element) for sh in self.proto.shapes
                     if sh.name.startswith(("Straight Connector", "Flowchart"))]
        self.header = copy.deepcopy(next(sh for sh in self.proto.shapes
                                         if sh.name == "TextBox 27")._element)
        self.transition = copy.deepcopy(self.proto._element[-1])
        assert self.transition.tag.endswith("AlternateContent")

    def number(self, slide):
        """Slide number in the finished deck (the spare slide is removed)."""
        ids = [s.slide_id for s in self.prs.slides
               if s.slide_id not in (self.proto.slide_id, self.thanks.slide_id)]
        return ids.index(slide.slide_id) + 1

    def slide(self, heading, dot, notes=""):
        """dot: position (1 to 11) of the yellow marker on the progress line."""
        s = self.prs.slides.add_slide(self.layout)
        for ph in list(s.placeholders):
            if ph.placeholder_format.idx != 0:
                ph._element.getparent().remove(ph._element)
        t = s.shapes.title
        t.left, t.top, t.width, t.height = Inches(0.92), Inches(0.77), Inches(8.3), Inches(0.37)
        tf = t.text_frame
        tf.word_wrap, tf.auto_size = True, MSO_AUTO_SIZE.NONE
        tf.vertical_anchor = MSO_ANCHOR.TOP
        tf.margin_left = tf.margin_right = Inches(0.1)
        tf.margin_top = tf.margin_bottom = Inches(0.05)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = heading
        fmt(r, 16, color="777777", font=HEAD)
        r._r.get_or_add_rPr().set("spc", "300")

        tree = s.shapes._spTree
        hdr = copy.deepcopy(self.header)
        tree.append(hdr)
        ts = list(hdr.iter(qn("a:t")))
        ts[0].text = HEADER_TEXT
        for extra in ts[1:]:
            extra.text = ""
        # the progress line: the yellow marker changes place with a black one
        els = [copy.deepcopy(e) for e in self.keep]
        dots = [e for e in els if e.tag == qn("p:sp")]
        off = lambda e: e.find(".//" + qn("a:off"))  # noqa: E731
        dots.sort(key=lambda e: int(off(e).get("x")))
        assert len(dots) == 11
        yellow, other = dots[0], dots[dot - 1]
        if other is not yellow:
            a, b = off(yellow).get("x"), off(other).get("x")
            off(yellow).set("x", b)
            off(other).set("x", a)
        for e in els:
            tree.append(e)
        for k, e in enumerate(tree.iter(qn("p:cNvPr"))):
            e.set("id", str(k + 1))
        s._element.append(copy.deepcopy(self.transition))
        if notes:
            s.notes_slide.notes_text_frame.text = " ".join(notes.split())
        return s

    def finish(self):
        lst = self.prs.slides._sldIdLst
        by_id = {int(e.get("id")): e for e in lst}
        spare, last = by_id[self.proto.slide_id], by_id[self.thanks.slide_id]
        self.prs.part.drop_rel(spare.rId)
        lst.remove(spare)
        lst.remove(last)
        lst.append(last)


def set_text(par, value):
    par.runs[0].text = value
    for r in par.runs[1:]:
        r._r.getparent().remove(r._r)


def title_slide(d):
    f = ms.title_fields()
    by = {sh.name: sh for sh in d.title.shapes}
    set_text(by["TextBox 1"].text_frame.paragraphs[0], "Indian Knowledge Systems")
    by["TextBox 1"].text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    set_text(by["TextBox 5"].text_frame.paragraphs[0], "Seventh Semester Project")
    by["TextBox 5"].left = Inches(5.0) - by["TextBox 5"].width // 2
    by["TextBox 1"].left = Inches(5.0) - by["TextBox 1"].width // 2
    by["TextBox 3"].left = Inches(5.0) - by["TextBox 3"].width // 2
    set_text(by["TextBox 3"].text_frame.paragraphs[0],
             "Mathematical Modelling and Investigation of Vibration and Sound Characteristics "
             "of Indian Bowed Stringed Musical Instruments")
    pars = by["TextBox 4"].text_frame.paragraphs
    people = f["Submitted by"]
    for p, who in zip(pars[1:], people):
        name, _, usn = who.partition(" (USN ")
        set_text(p, f"{name}\t{usn.rstrip(')')}")
        p.alignment = PP_ALIGN.LEFT
        ppr = p._p.get_or_add_pPr()
        tabs = etree.SubElement(ppr, qn("a:tabLst"))
        etree.SubElement(tabs, qn("a:tab"), pos=str(Inches(2.9)), algn="l")
    for p in pars[1 + len(people):]:
        p._p.getparent().remove(p._p)
    set_text(by["TextBox 6"].text_frame.paragraphs[1],
             ", ".join(f.get("Guided by") or ["[Guide's name]"]))
    d.title.notes_slide.notes_text_frame.text = (
        "Introduce the team and the project: Indian bowed instruments such as the sārangī sound "
        "different from a violin, and we ask why, using a mathematical model solved on a "
        "computer. Every result shown comes from the program's own output files.")


def build(n, old_notes):
    d = Deck()
    beta = n["beta"]
    N = old_notes                      # speaker notes of the earlier deck, by title
    title_slide(d)

    # ------------------------------------------------ introduction (markers 1, 2)
    s = d.slide("INTRODUCTION", 1, N["Bowed like"])
    box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.48), Inches(1.28),
                             Inches(9.05), Inches(0.95))
    box.name = "Introduction box"
    box.adjustments[0] = 0.035
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor.from_string("FAF9F5")
    box.line.color.rgb = RGBColor.from_string("BFD3D8")
    box.line.width = Pt(2.4)
    etree.SubElement(box._element.spPr, qn("a:effectLst"))
    text(s, 0.6, 1.28, 8.8, 0.95,
         "The sārangī is bowed like a violin, yet it sounds very different. This project builds "
         "a mathematical model of Indian bowed instruments, solves it on a computer, and uses it "
         "to find out how their strings, skin belly and sympathetic strings shape the sound.",
         14, color="434343", anchor="m", name="Introduction text")
    for i, (kind, cap, alt) in enumerate((
            ("string", f"**Thick gut strings:** {n['dia']['sur']:.2f} to {n['dia']['kharaj']:.2f}"
                       f"{NB}mm, set moving by a bow", "A bowed string: two straight parts "
                                                      "meeting at a corner"),
            ("skin", "**Goat-skin belly:** a stretched membrane, not a wooden top",
             "A stretched circular membrane under the bridge"),
            ("tarab", f"**{n['n_tarab']} sympathetic strings:** never bowed; they ring "
                      "in sympathy", "Parallel thin strings, one of them vibrating"))):
        x = 0.48 + i * 3.1
        add_drawing(s, kind, x + 0.35, 2.4, 2.15, 1.45, alt)
        text(s, x, 3.95, 2.85, 0.75, cap, 14, align="c", name=f"Caption {i + 1}")

    s = d.slide("INTRODUCTION", 2, """
        Walk through the idea in plain words. The string sticks to the bow hair and slips back
        hundreds of times a second. The body turns that into sound. We wrote the physics of each
        part as equations and solved them on a computer, tested the program first, and then used
        it as a virtual instrument on which to run experiments.""")
    points = [
        ("bow", "The string sticks to the bow hair and slips back, once per vibration"),
        ("string", "The sārangī's gut strings are far stiffer than violin strings"),
        ("skin", "The bridge stands on goat skin, like a drumhead under the strings"),
        ("tarab", f"{n['n_tarab']} thin metal strings ring when a played note matches their tuning"),
        ("grid", "Approach: write the physics as equations and solve them step by step"),
        ("check", "The program is tested against exact answers before it is used"),
        ("sound", "Result: explanations from the simulations, and sound files to listen to"),
    ]
    for i, (kind, line) in enumerate(points):
        y = 1.22 + i * 0.49
        add_drawing(s, kind, 1.12, y + 0.02, 0.42, 0.42, "")
        text(s, 1.65, y, 7.6, 0.46, line, 14, bullets=True, anchor="m", name=f"Point {i + 1}")

    s = d.slide("INTRODUCTION – INDIAN KNOWLEDGE BACKGROUND", 2, N["Two Indian"])
    text(s, 0.75, 1.17, 8.6, 1.0, [
        "**Nāṭyaśāstra:** instruments classed by what vibrates. The sārangī is a *tata* (string) "
        "instrument that speaks through an *avanaddha* (skin).".replace("*tata*", "tata")
        .replace("*avanaddha*", "avanaddha"),
        "**22 śrutis:** small whole-number ratios with only three step sizes; used here to tune "
        "the sympathetic strings to rāga Yaman.",
        "**C. V. Raman, Calcutta (1916–1921):** founded the modern mechanics of bowed strings.",
    ], 14, bullets=True, name="Background points")
    picture(s, FIG / "fig12_sruti.png", 0.9, 2.3, 8.2, 2.35, crop=(0, 0.085, 1, 1),
            alt="The 22 sruti positions in one octave, and the three sizes of step between them",
            name="Sruti figure")

    # ------------------------------------------------ literature (marker 3)
    lit = [
        [("Mechanical Theory of the Vibrations of Bowed Strings (C. V. Raman)", "1918",
          "Treats the bowed string through velocity waves and classifies its periodic motions by "
          "their number of velocity discontinuities. This is the origin of the regimes used here "
          "to label every simulated tone."),
         ("Experiments with Mechanically-Played Violins (C. V. Raman)", "1920",
          "Bows a violin by machine at measured speed, pressure and position. Over the ordinary "
          "musical range, the pressure needed varies as the **inverse square** of the bow's "
          "distance from the bridge. This project tests that law."),
         ("On Some Indian Stringed Instruments (C. V. Raman)", "1921",
          "Shows that the broad curved bridges of the tānpūrā and vīṇā produce overtones that the "
          "simple theory forbids. Eleven of the sārangī's resonance strings pass over such "
          "bridges, which this model does not yet include.")],
        [("The Bowed String and the Player (J. C. Schelleng)", "1973",
          "Derives the least and greatest bow force for a clean tone and how they depend on the "
          "bowing point, shown on the diagram that bears his name. Both limits are compared with "
          "the model."),
         ("On the Fundamentals of Bowed-String Dynamics (McIntyre and Woodhouse)", "1979",
          "Gives the rule used here when the friction equation has more than one solution, and "
          "discusses why a heavily bowed string sounds flat, an effect the model also shows."),
         ("The Voice of the Sarangi (J. Bor)", "1986–87",
          "Documents the construction, strings and tuning of the sārangī family, and stresses "
          "that no two instruments are alike. It is the main source for the sārangī in this "
          "model.")],
        [("Bowed String Simulation Using a Thermal Friction Model (J. Woodhouse)", "2003",
          "Shows that friction depends on the temperature of the rosin at the contact as well as "
          "on sliding speed. This marks the limit of the simpler, speed-only friction law used "
          "here."),
         ("Bowed Strings and Sympathy, from Violins to Indian Sarangis (Demoucron and Weisser)",
          "2012",
          "Records several sārangīs with and without their sympathetic strings and describes a "
          "highly reverberant sound. The model reproduces this effect qualitatively."),
         ("Comparison of Mechanical Properties of Natural Gut and Synthetic Polymer Harp Strings "
          "(Lynch-Aird and Woodhouse)", "2018",
          "Measures gut strings. It supplies the density of gut used here (1320 to 1325 kg/m³) "
          "and supports the chosen bending stiffness and string thickness.")],
    ]
    for k, rows in enumerate(lit):
        s = d.slide("LITERATURE REVIEW", 3, (
            "These are Raman's founding studies. Stress the 1920 paper: its inverse-square law is "
            "tested later in this talk.",
            "Schelleng gives the theory of the bow-force limits, McIntyre and Woodhouse the "
            "method for the friction equation, and Bor the data on the sārangī itself.",
            "These later studies show where our friction law is simplified, what recordings say "
            "about the sympathetic strings, and where the gut data come from.")[k])
        lit_table(s, rows)

    # ------------------------------------------------ problem (marker 4)
    s = d.slide("PROBLEM STATEMENT AND OBJECTIVES", 4, """
        State the problem as given, then the five objectives. The fourth is where the results
        come from; the third and fifth are about being honest with the numbers.""")
    t = new_table(s, 1.0, 1.28, [7.8], [0.67], "Problem statement")
    fill_cell(t.cell(0, 0), "Mathematical modelling and investigation of vibration and sound "
              "characteristics of Indian bowed stringed musical instruments", 16, "E9EDFD",
              color=BLACK, align="c")
    t.cell(0, 0).vertical_anchor = MSO_ANCHOR.MIDDLE
    text(s, 1.45, 2.2, 7.6, 2.5, [
        "Model the bowed string, skin belly, air cavity and sympathetic strings",
        "Solve the model numerically and verify the program against exact results",
        "Use published data where available and mark every estimated value",
        "Investigate string vibration, playing limits, body response, sympathetic strings and "
        "meend (glides)",
        "Produce sound files and report clearly what the results do and do not support",
    ], 14, bullets=True, line=1.5, name="Objectives")

    # ------------------------------------------------ methodology (marker 5)
    s = d.slide("METHODOLOGY – THE MODEL", 5, N["The model"])
    picture(s, FIG / "fig00_model.png", 0.9, 1.2, 8.2, 2.75,
            alt="Structure of the model: bow, bowed string, body, sympathetic strings and sound",
            name="Model figure")
    text(s, 0.45, 3.98, 9.1, 0.8, [
        "**ρA ∂²u/∂t²  =  T ∂²u/∂x²  " + MINUS + "  EI ∂⁴u/∂x⁴  " + MINUS
        + "  losses  +  bow friction**",
        "mass × acceleration  =  pull of tension  " + MINUS + "  resistance to bending  " + MINUS
        + "  losses  +  bow friction"], 14, align="c", name="Equation")

    s = d.slide("METHODOLOGY – NUMERICAL SOLUTION", 5, N["Solving it"])
    cards(s, [
        ("1. Divide", ["The string becomes about 70 points.",
                       "They are as finely spaced as the stability of the method allows."]),
        ("2. Step", ["**88" + NB + "200 time steps** per second.",
                     "Each new position follows from the last two (explicit finite "
                     "differences)."]),
        ("3. Bow", ["The bow friction equation is solved again at every step.",
                    "Newton's method is used."]),
        ("4. Listen", ["The force on the bridge drives the skin, air and sympathetic strings.",
                       "The result is a sound file."])], h=2.65)
    text(s, 0.45, 4.1, 9.1, 0.6,
         f"**{n['n_strings']} strings** on **seven instruments**, studied through **eleven "
         "computer experiments** in Python. Repeated runs give the same results.", 14, align="c",
         anchor="m", name="Scope")

    s = d.slide("METHODOLOGY – INSTRUMENTS MODELLED", 5, N["Seven instruments"])
    bodies = {r["instrument"]: r for r in ms.read_csv("instrument_bodies.csv")}
    strs = ms.read_csv("instrument_strings.csv")
    meta = [
        ("sarangi", "Sārangī", "gut, " + ", ".join(
            f"{n['dia'][k]:.2f}" for k in ("sur", "pancham", "kharaj")) + f"{NB}mm",
         "Goat skin over a carved wooden body"),
        ("dilruba", "Dilrubā", "steel: melody and drone", "Parchment"),
        ("esraj", "Esrāj", "steel", "Animal skin"),
        ("sarinda", "Sārindā", "steel, gut, steel", "Skin over the lower chamber only"),
        ("ravanahatha", "Rāvaṇahatthā", "steel melody, gut drone",
         "Goat hide on half a coconut shell"),
        ("chikara", "Chikārā", "steel", "Hide"),
        ("carnatic_violin", "Violin (Carnatic)", "three wound, one steel",
         "Wooden body (for comparison)")]
    rows = [("Instrument", "Strings", "Type of bowed strings", "Belly",
             "Sympathetic strings", "Sa (Hz)")]
    for key, label, kinds, belly in meta:
        b = bodies[key]
        nt = int(b["n_tarab"])
        rows.append((label, str(sum(r["instrument"] == key for r in strs)), kinds, belly,
                     f"{nt} ({b['tarab_raga']})" if nt else "None", f"{float(b['sa_Hz']):.0f}"))
    assert sum(int(r[1]) for r in rows[1:]) == n["n_strings"]
    red_table(s, 1.25, [1.45, 0.65, 2.25, 2.75, 1.3, 0.7], rows, [0.32] + [0.385] * 7,
              centre=(1, 4, 5), name="Instruments")
    text(s, 0.45, 4.38, 9.1, 0.35,
         "The sārangī data come mainly from J. Bor, The Voice of the Sarangi (1986–87). No two "
         "instruments are alike, so the values describe a typical one.", 10, color=GREY,
         name="Instruments note")

    s = d.slide("METHODOLOGY – WHERE THE NUMBERS COME FROM", 5, N["Every value"])
    cards(s, [
        ("Sourced: from publications", [
            "**Sārangī** size, skin, strings and tuning: mainly Bor (1986–87)",
            "**Gut** density: Lynch-Aird and Woodhouse (2018)",
            "**Goat skin** thickness, density and tension: Li et al. (2022)"]),
        ("Derived: calculated", [
            f"**String tension:** {n['sar_tension']:.0f}{NB}N in total on the sārangī",
            "**Stiffness coefficient B** of every string",
            f"**{n['skin_modes']} skin resonances** below {n['skin_fmax'] / 1000:.0f}{NB}kHz on "
            "the sārangī"]),
        ("Estimated: no source found", [
            "**Air volume** inside each body",
            "**Damping** and strength of each body resonance",
            "**Coupling** of the sympathetic strings, and **bow speed**"])], h=2.9)

    # ------------------------------------------------ verification (marker 6)
    s = d.slide("VERIFICATION OF THE PROGRAM", 6, f"""
        Before using the program we tested it on problems whose answers are known exactly. With
        no bow and no losses, the string's energy must stay constant. It changed by only
        {n['energy']} of itself over 6000 steps, the limit of computer arithmetic. The left graph
        is drawn from the starting value, so its largest excursion is smaller than this total
        range. As the grid is refined, the error falls at order {n['order']}; theory predicts 2.
        The first twelve partials agree with stiff-string theory to within {n['mode_err']}.""")
    picture(s, FIG / "fig01_validation.png", 0.9, 1.2, 8.2, 2.6, crop=(0, 0.08, 1, 0.545),
            alt="Left: energy drift at the limit of computer arithmetic. Right: error falling at "
                "second order as the grid is refined", name="Verification figure")
    text(s, 0.75, 3.83, 8.6, 0.95, [
        f"Total energy varied by only **{plain_sup(n['energy'])}** (relative) over 6000 steps: the limit of "
        "computer arithmetic",
        f"The error falls at order **{n['order']}** as the grid is refined (theory: 2)",
        f"First twelve partials match stiff-string theory to within **{n['mode_err']}**",
    ], 14, bullets=True, name="Verification points")

    # ------------------------------------------------ outputs (markers 7 to 10)
    s = d.slide("OUTPUTS – HELMHOLTZ MOTION", 7, N["The bowed string"])
    text(s, 0.75, 1.3, 3.8, 3.4, [
        "The string forms two nearly straight parts joined by a corner that travels round it "
        "once per vibration",
        f"**{n['slips']:.2f} slips** per period (ideal: 1)",
        f"While sticking, the string moves at **{n['v_stick']:.3f}{NB}m/s**; the bow moves at "
        f"{n['v_bow']:.3f}{NB}m/s",
        "This is the motion Helmholtz described and Raman analysed in 1918",
        "The stiff gut string rounds the corner, so the slip lasts longer than in the ideal case",
    ], 14, bullets=True, after=8, name="Helmholtz points")
    picture(s, FIG / "fig03_helmholtz.png", 4.75, 1.22, 4.75, 1.85, crop=(0, 0.105, 0.5, 0.385),
            alt="Velocity of the string at the bow: long sticking phases and short slips",
            name="Velocity graph")
    picture(s, FIG / "fig03_helmholtz.png", 4.75, 3.15, 4.75, 1.5, crop=(0, 0.69, 1, 1),
            alt="Shapes of the string at successive moments in one period",
            name="String shape graph")

    s = d.slide("OUTPUTS – THE BOW TUNES THE STRING", 7, N["The bow pulls"])
    within = "half a cent" if n["bowed_max"] < 0.5 else f"{n['bowed_max']:.1f} cents"
    # what is plotted as "partial 20" is 20 times the fundamental: the 20th harmonic number
    text(s, 0.75, 1.3, 3.7, 3.4, [
        f"**Plucked:** partial {n['partial']} of the sārangī's first string is "
        f"**{n['plucked']} cents sharp**, nearly four semitones (theory: {n['theory']})",
        f"**Bowed:** it is in tune; every partial is within **{within}** of an exact harmonic",
        "**Why:** bowing makes the motion repeat regularly, and a regularly repeating motion "
        "contains only exact harmonics (Fourier)",
        "This helps explain how such thick gut strings can be used: they are bowed, not plucked",
    ], 14, bullets=True, after=8, name="Tuning points")
    picture(s, FIG / "fig01_validation.png", 4.5, 1.2, 5.05, 3.5, crop=(0.505, 0.55, 1, 1),
            alt="Plucked partials rise hundreds of cents sharp; bowed partials stay at zero",
            name="Plucked and bowed graph")

    s = d.slide("OUTPUTS – STIFFNESS AND BOWING POINT", 8, N["Heavier strings"])
    text(s, 0.75, 1.3, 3.5, 3.4, [
        "**Bowing point β** (distance from the bridge ÷ string length) for the sārangī: "
        f"first string **{beta['sur']:.2f}**, middle **{beta['pancham']:.2f}**, lowest "
        f"**{beta['kharaj']:.2f}**",
        f"The **{ms.words(n['n_moved'])} stiffest** of the {n['n_strings']} strings needed the "
        "bow moved away from the bridge; the others did not",
        "**Likely reason:** a stiff string rounds the travelling corner, leaving too little room "
        "near the bridge",
        "This is a prediction, not yet checked on a real sārangī",
    ], 14, bullets=True, after=8, name="Stiffness points")
    picture(s, FIG / "fig13_stiffness.png", 4.3, 1.25, 5.25, 3.4, crop=(0, 0.075, 0.537, 1),
            alt="Width of the usable bow-force range against stiffness, at four bowing points",
            name="Stiffness graph")

    s = d.slide("OUTPUTS – RAMAN'S LAW OF BOW FORCE", 8, N["Raman's"])
    text(s, 0.75, 1.3, 4.1, 3.4, [
        "**Raman (1920):** the bow pressure needed varies as 1/β². At half the distance from "
        "the bridge, the bow needs four times the pressure",
        f"**Model:** exponent **{mn(n['p_sar'])}** (sārangī, first string) and "
        f"**{mn(n['p_vln'])}** (violin, lowest string) for the least force giving a clean tone",
        "Both exponents are close to Raman's value of " + MINUS + "2",
        "**Blue squares:** clean tone; **orange triangles:** several slips per period; **red "
        "crosses:** rough, irregular motion",
    ], 14, bullets=True, after=8, name="Raman points")
    picture(s, FIG / "fig04_schelleng.png", 5.0, 1.22, 4.5, 3.45, crop=(0, 0.08, 0.5, 1),
            alt="Clean and faulty tones against bowing point and bow force for the sarangi's "
                "first string", name="Schelleng graph")

    s = d.slide("OUTPUTS – SKIN BELLY AND WOODEN BODY", 9, N["A skin belly"])
    text(s, 0.75, 1.3, 3.9, 3.4, [
        f"The sārangī skin has **{n['skin_modes']} resonances** below "
        f"{n['skin_fmax'] / 1000:.0f}{NB}kHz (Weyl's law: {n['weyl']}); the graph's {n['skin_modes'] + 1} modes "
        "include the air resonance",
        f"They fade in about **{n['skin_t60']:.0f}{NB}ms** on average, against "
        f"**{n['vln_t60']:.0f}{NB}ms** for the violin body",
        f"The response varies by **{n['skin_std'][0]:.0f} to {n['skin_std'][1]:.0f}{NB}dB** for "
        f"skin bellies, against **{n['vln_std']:.0f}{NB}dB** for the violin",
        "So the skin responds more evenly",
        "The decay times are assumed; the violin model has only 15 resonances",
    ], 14, bullets=True, after=8, name="Body points")
    for yy, hh, crop, lab in ((1.22, 1.5, (0, 0.04, 0.515, 0.25), "Sarangi"),
                              (2.78, 1.88, (0, 0.742, 0.515, 1), "Violin")):
        picture(s, FIG / "fig05_body_resonances.png", 4.75, yy, 4.75, hh, crop=crop,
                alt=f"Response of the {lab.lower()} body against frequency",
                name=f"{lab} response graph")

    s = d.slide("OUTPUTS – SYMPATHETIC STRINGS", 9, N["35 sympathetic"
                if "35 sympathetic" in N else "sympathetic"])
    text(s, 0.75, 1.3, 3.2, 3.4, [
        f"One second after the bow lifts, the sound is **{n['halo_db']:.0f}{NB}dB stronger** "
        "with these strings free",
        f"The 60{NB}dB decay time is **{n['t60_free']:.1f}{NB}s**, against "
        f"**{n['t60_damped']:.1f}{NB}s** when they are damped",
        "The strings ring at the pitches they are tuned to",
        "How loud and how long they ring depends on estimated values",
    ], 14, bullets=True, after=8, name="Sympathetic points")
    picture(s, FIG / "fig09_tarab.png", 4.0, 1.2, 5.6, 2.75, crop=(0.34, 0.09, 1, 1),
            alt="Left: the sound fades more slowly with the sympathetic strings free. Right: the "
                "gain in each octave band", name="Sympathetic strings graph")
    sound(d, s, "sarangi_tarab_on.wav", 4.2, 4.2, "Strings free")
    sound(d, s, "sarangi_tarab_off.wav", 6.95, 4.2, "Strings damped")

    s = d.slide("OUTPUTS – MEEND IN RĀGA YAMAN", 10, N["Gliding"])
    text(s, 0.75, 1.3, 3.2, 2.8, [
        "A phrase in rāga Yaman, played in **one bow stroke** with continuous glides",
        f"Median pitch error: **{n['gam_median']:.1f} cents** over {n['gam_n']} measurements",
        f"Nine in ten are within **{n['gam_p90']:.0f} cents**",
        "The overtones glide together, while the sympathetic strings keep their own pitches",
    ], 14, bullets=True, after=8, name="Glide points")
    picture(s, FIG / "fig10_gamaka.png", 4.05, 1.22, 5.5, 3.45, crop=(0, 0.045, 1, 1),
            alt="Spectrogram of the gliding phrase, and the pitch requested against the pitch "
                "produced", name="Glide graph")
    sound(d, s, "sarangi_gamaka_yaman.wav", 0.95, 4.3, "Yaman phrase")

    s = d.slide("OUTPUTS – ALL SEVEN INSTRUMENTS", 10, N["Every string"])
    tones = ms.read_csv("tone_descriptors.csv")
    errs = {r["file"]: abs(float(r["pitch_error_cents"])) for r in ms.read_csv("audio_check.csv")
            if "__" in r["file"]}
    assert len(errs) == n["n_tones"]
    rows = [("Instrument", "Strings tested", "Clean bowed tone (Helmholtz)",
             "Largest pitch error (cents)")]
    for key, label, *_ in meta:
        tt = [r for r in tones if r["instrument"] == key]
        ee = [v for f, v in errs.items() if f.startswith(key + "__")]
        assert len(tt) == len(ee) > 0, key
        rows.append((label, str(len(tt)),
                     f"{sum(r['regime'] == 'helmholtz' for r in tt)} of {len(tt)}",
                     f"{max(ee):.1f}"))
    red_table(s, 1.25, [2.6, 1.7, 2.6, 2.2], rows, [0.3] + [0.3] * 7, centre=(1, 2, 3),
              name="Results for all instruments")
    text(s, 0.55, 3.72, 6.1, 1.05, [
        f"All **{n['n_helm']} of {n['n_tones']}** strings gave Helmholtz motion",
        f"**{n['n_single'] - 1} of {n['n_single']}** notes are within {n['pitch_rest']} cents; "
        f"the sārangī's first string is {n['pitch_worst']:.0f} cents flat under heavy bowing",
        "Brightness depends on estimated values, so no ranking is claimed",
    ], 14, bullets=True, name="Comparison points")
    sound(d, s, "demo_all_instruments.wav", 6.8, 4.05, "All seven, in turn")

    s = d.slide("OUTPUTS – WHAT THE MODEL DID NOT SHOW", 10, N["What the model"])
    cards(s, [
        ("Upper force limit", [f"Theory: exponent {MINUS}1",
                               f"Model: **{mn(n['q_sar'])}** and **{mn(n['q_vln'])}**",
                               "Probable cause: simplified friction law"]),
        ("Heavier strings", ["Theory: more relative force needed (slope 1)",
                             f"Model: **{mn(n['z_slope'])}**, no trend",
                             "Probable cause: the bridge is fixed"]),
        ("Brightness", ["The model gives a ranking",
                        "It rests on estimated body values",
                        "**No ranking is claimed**"]),
        ("Realism", ["**Not yet tested** by ear or against recordings",
                     "Needs listening tests and recordings of real instruments"])], h=2.6)

    # ------------------------------------------------ closing (marker 11)
    s = d.slide("LIMITATIONS AND NEXT STEP", 11, """
        The main limitation is that we made no measurements on a real instrument, and several
        values are estimates. The three tests on the right use a real sārangī and a player. The
        single most useful measurement would be how a real sārangī's bridge responds to a known
        force.""")
    cards(s, [
        ("Limitations of the model", [
            "**No measurements** on a real instrument",
            "**Fixed bridge:** the body cannot act back on the string (no wolf note)",
            "**Friction** depends only on sliding speed, not on rosin temperature",
            "**Simplified parts:** circular skin, solid lowest string, and glides made by "
            "changing tension"]),
        ("Next step: three tests on a real sārangī", [
            "**1. Pluck and bow** the same string, and compare the overtones",
            "**2. Observe** whether players bow the heavier strings further from the bridge",
            "**3. Repeat** Raman's measurement of bowing pressure on a sārangī"])], h=2.8)

    s = d.slide("CONCLUSION", 11, N["What gives"])
    text(s, 0.95, 1.22, 8.3, 3.5, [
        "A model of Indian bowed instruments was built, solved and **verified**",
        f"**The bow tunes the string:** partial {n['partial']} is {n['plucked']} cents sharp when "
        "plucked, but in tune when bowed",
        "**Stiffer strings** must be bowed further from the bridge (a prediction to test)",
        f"**Raman's 1920 law** appears in the model ({mn(n['p_sar'])} and {mn(n['p_vln'])}, "
        f"against {MINUS}2)",
        f"**The skin belly** responds more evenly, through {n['skin_modes']} closely spaced "
        "resonances",
        f"**{n['n_tarab']} sympathetic strings** prolong the sound at their tuned pitches",
        "The predictions can now be tested on a real sārangī",
    ], 14, bullets=True, line=1.5, name="Conclusions")

    s = d.slide("REFERENCES", 11, "Full details of all 29 sources are in the project report.")
    text(s, 0.45, 1.18, 9.1, 3.6, [
        "[1] Bharata, Nāṭyaśāstra, ch. 28 (classification of instruments, svaras and śrutis).",
        "[2] C. V. Raman, “On the mechanical theory of the vibrations of bowed strings and of "
        "musical instruments of the violin family, Part I,” Bull. Indian Assoc. Cultiv. Sci., "
        "vol. 15, pp. 1–158, 1918.",
        "[3] C. V. Raman, “Experiments with mechanically-played violins,” Proc. Indian Assoc. "
        "Cultiv. Sci., vol. 6, pp. 19–36, 1920.",
        "[4] C. V. Raman, “On some Indian stringed instruments,” Proc. Indian Assoc. Cultiv. "
        "Sci., vol. 7, pp. 29–33, 1921.",
        "[5] J. C. Schelleng, “The bowed string and the player,” J. Acoust. Soc. Am., vol. 53, "
        "no. 1, pp. 26–41, 1973.",
        "[6] M. E. McIntyre and J. Woodhouse, “On the fundamentals of bowed-string dynamics,” "
        "Acustica, vol. 43, no. 2, pp. 93–108, 1979.",
        "[7] J. Bor, “The Voice of the Sarangi,” Quart. J. Natl. Centre Perform. Arts, vols. 15 "
        "(3–4) and 16 (1), 1986–87.",
        "[8] J. Woodhouse, “Bowed string simulation using a thermal friction model,” Acta Acust. "
        "united with Acust., vol. 89, pp. 355–368, 2003.",
        "[9] S. Bilbao, Numerical Sound Synthesis: Finite Difference Schemes and Simulation in "
        "Musical Acoustics. Wiley, 2009.",
        "[10] M. Demoucron and S. Weisser, “Bowed strings and sympathy, from violins to Indian "
        "sarangis,” Proc. Acoustics 2012, Nantes, 2012.",
        "[11] N. Lynch-Aird and J. Woodhouse, “Comparison of mechanical properties of natural gut "
        "and synthetic polymer harp strings,” Materials, vol. 11, no. 11, art. 2160, 2018.",
        "[12] G.-Y. Li, A. L. Gower, M. Destrade and S.-H. Yun, “Non-destructive mapping of "
        "stress, strain and stiffness of thin elastically deformed materials,” "
        "arXiv:2201.01847, 2022.",
    ], 10, font=TIMES, name="References")

    mapping_slides(d, n)
    d.thanks.notes_slide.notes_text_frame.text = (
        "Thank the audience and invite questions. If there is time, go back and play the sound "
        "of all seven instruments.")
    for sh in (x for x in d.thanks.shapes if x._element.tag == qn("p:pic")):
        sh._element.nvPicPr.cNvPr.set("descr", "Thank you")
    d.finish()
    return d


def mapping_slides(d, n):
    """Outcome mapping in the template's format. The CO statements and levels
    are the project's own proposal, for the guide to confirm."""
    note = ("The outcome statements and levels on this slide are our own proposed assessment of "
            "the project. Confirm them with the guide before the review.")
    s = d.slide("COURSE OUTCOMES (COs)", 11, note)
    text(s, 0.45, 1.16, 9.1, 0.3, "Proposed for the Indian Knowledge Systems project: at the end "
         "of the project, students will be able to:", 11, color=GREY, name="CO introduction")
    red_table(s, 1.5, [0.55, 6.15, 1.2, 1.2], [
        ("CO", "Course outcome statement", "Bloom's level", "Domain"),
        ("CO1", "Analyze Indian knowledge of bowed instruments (Nāṭyaśāstra, 22 śrutis, Raman's "
                "work) and formulate the problem and objectives.", "L4 Analyze", "Cognitive"),
        ("CO2", "Design a mathematical model of a bowed string with a skin belly, air cavity and "
                "sympathetic strings.", "L6 Create", "Cognitive"),
        ("CO3", "Implement and verify the model in Python, and evaluate seven instruments through "
                "eleven computer experiments.", "L5 Evaluate", "Cognitive + Psychomotor"),
        ("CO4", "Work responsibly in a team and follow ethical practice, citing sources and "
                "separating sourced, derived and estimated values.", "Valuing / Organizing",
         "Affective"),
        ("CO5", "Communicate the work through a report, presentation and sound files, and plan "
                "further learning and tests.", "L3 Apply / Responding", "Affective + Cognitive"),
    ], [0.3] + [0.5] * 5, centre=(0, 2, 3), name="Course outcomes")

    cols = [f"PO{k}" for k in range(1, 12)] + ["PSO1", "PSO2"]
    level = {
        "CO1": dict(PO1=2, PO2=3, PO4=1, PO6=2, PO11=2),
        "CO2": dict(PO1=3, PO2=3, PO3=3, PO5=1),
        "CO3": dict(PO3=2, PO4=3, PO5=3, PSO2=1),
        "CO4": dict(PO7=3, PO8=2, PO10=1),
        "CO5": dict(PO9=3, PO11=2),
    }
    avg = {}
    for c in cols:
        v = [level[co][c] for co in level if c in level[co]]
        avg[c] = f"{sum(v) / len(v):.2f}".rstrip("0").rstrip(".") if v else "–"
    used = {c: ", ".join(co for co in level if c in level[co]) or "–" for c in cols}

    s = d.slide("CO – PO – PSO MAPPING", 11, note)
    shade = {3: "E8A0A0", 2: "F4CCCC", 1: "FBEAEA"}
    t = new_table(s, 0.45, 1.3, [0.7] + [8.4 / 13] * 13, [0.38] * 7, "CO PO PSO mapping")
    for j, h in enumerate(["CO", *cols]):
        fill_cell(t.cell(0, j), h, 10.5, RED, True, "FFFFFF", "c")
    for i, co in enumerate([*level, "Avg"], 1):
        fill_cell(t.cell(i, 0), co, 11.5, "F2F2F2", True, RED, "c")
        for j, c in enumerate(cols, 1):
            if co == "Avg":
                fill_cell(t.cell(i, j), avg[c], 11.5, "FFF3CD", align="c")
            else:
                v = level[co].get(c)
                fill_cell(t.cell(i, j), str(v or "–"), 11.5, shade.get(v, "FFFFFF"), align="c")
    for r in t.rows:
        for c in r.cells:
            c.margin_left = c.margin_right = Inches(0.05)
            c.margin_top = c.margin_bottom = Inches(0.02)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
    for k, (v, lab) in enumerate(((3, "3 – High"), (2, "2 – Medium"), (1, "1 – Low"))):
        x = 0.45 + 1.25 * k
        r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(4.14), Inches(0.2),
                               Inches(0.16))
        r.name = f"Key {v}"
        r.fill.solid()
        r.fill.fore_color.rgb = RGBColor.from_string(shade[v])
        r.line.color.rgb = RGBColor.from_string("D9D9D9")
        etree.SubElement(r._element.spPr, qn("a:effectLst"))
        text(s, x + 0.27, 4.11, 0.95, 0.22, lab, 10, color=DARK, margin=0, anchor="m",
             name=f"Key label {v}")
    text(s, 4.25, 4.11, 5.3, 0.22, "–  not mapped.   Avg = mean of the non-zero mappings in the "
         "column.", 10, color=GREY, margin=0, anchor="m", name="Key note")
    text(s, 0.45, 4.42, 9.1, 0.25, "Proposed mapping. PSO1 (circuits, devices, embedded systems "
         "with EDA tools) is not addressed by this simulation project.", 9, italic=True,
         color=GREY, margin=0, name="Mapping note")

    head = ("PO", "Outcome", "Avg", "How this project addresses it", "COs", "WK")
    just = {
        "PO1": ("Engineering knowledge", "Applies mechanics, vibration theory and differential "
                "equations to musical instruments", "WK1–WK4"),
        "PO2": ("Problem analysis", "Reviews Indian and modern sources; identifies stiffness, the "
                "skin belly and sympathetic strings as the main features", "WK1–WK4"),
        "PO3": ("Design / development of solutions", "Designs a combined model of the string, bow, "
                "skin, air cavity and sympathetic strings", "WK3, WK4"),
        "PO4": ("Investigations of complex problems", "Eleven computer experiments, checked "
                "against exact results and published laws", "WK8"),
        "PO5": ("Engineering tool usage", "Python, NumPy, SciPy and Matplotlib; states the limits "
                "of the simulation", "WK2, WK6"),
        "PO6": ("The engineer and the world", "Supports the study of Indian musical heritage "
                "(SDG 4.7, 11.4)", "WK7"),
        "PO7": ("Ethics", "Cites sources, marks estimates and reports results that did not match "
                "theory", "WK9"),
        "PO8": ("Individual and team work", "Two-member team project", "–"),
        "PO9": ("Communication", "Project report, plain-language guide, presentation and sound "
                "files", "–"),
        "PO10": ("Project mgmt. and finance", "Uses open-source Python libraries; the experiments "
                 "can be run with one command", "–"),
        "PO11": ("Life-long learning", "Studies bowed-string acoustics and finite-difference "
                 "methods; proposes further tests", "WK8"),
        "PSO1": ("Circuits and embedded systems", "Not addressed by this simulation project", "–"),
        "PSO2": ("Communication and networking systems", "Limited link through digital signal "
                 "processing: sampling, filtering and spectral analysis; no networking", "–"),
    }
    for heading, keys, rh in (("PO JUSTIFICATION (PO1 – PO6)", cols[:6], 0.44),
                              ("PO / PSO JUSTIFICATION (PO7 – PSO2)", cols[6:], 0.44)):
        s = d.slide(heading, 11, note)
        rows = [head] + [(k, just[k][0], avg[k], just[k][1], used[k], just[k][2]) for k in keys]
        red_table(s, 1.25, [0.6, 1.75, 0.5, 4.2, 1.1, 0.95], rows, [0.3] + [rh] * len(keys),
                  centre=(0, 2, 4, 5), name="Justification")

    s = d.slide("KNOWLEDGE PROFILE (WK) MAPPING", 11, note)
    wk = {"CO1": ((4, 7, 8), "Indian music theory, instrument studies and bowed-string research"),
          "CO2": ((1, 2, 3, 4), "Mechanics, differential equations and vibration theory"),
          "CO3": ((2, 6), "Numerical methods, Python programming and data analysis"),
          "CO4": ((9,), "Ethical reporting, source citation and responsible teamwork"),
          "CO5": ((8,), "Research literature, scientific communication and further study")}
    rows = [("CO", *[f"WK{k}" for k in range(1, 10)], "Knowledge used")]
    fills = {}
    for i, (co, (ks, why)) in enumerate(wk.items(), 1):
        rows.append((co, *["●" if k in ks else "" for k in range(1, 10)], why))
        fills.update({(i, k): "F4CCCC" for k in ks})
    red_table(s, 1.25, [0.55] + [0.47] * 9 + [4.32], rows, [0.4] * 6, centre=tuple(range(10)),
              fills=fills, name="Knowledge profile")
    text(s, 0.45, 3.85, 9.1, 0.6, [
        "**WK1** Natural sciences   **WK2** Maths, computing, data   **WK3** Engineering "
        "fundamentals   **WK4** Specialist knowledge   **WK5** Sustainable design",
        "**WK6** Engineering practice   **WK7** Engineering in society   **WK8** Research "
        "literature   **WK9** Ethics, inclusive behaviour"], 9.5, after=3, color=GREY, margin=0,
         name="Knowledge profile key")

    s = d.slide("COMPLEX ENGINEERING PROBLEM (WP)", 11, note)
    rows = [("WP", "Attribute", "Status", "Justification from this project", "PO / PSO"),
            ("WP1", "Depth of knowledge", "✓", "Combines bowed-string mechanics, friction, "
             "membrane vibration, acoustics and numerical methods", "PO1–PO5"),
            ("WP2", "Range of conflicting requirements", "✓", "Balances accuracy, stability and "
             "run time, and realism against limited published data", "PO2, PO3"),
            ("WP3", "Depth of analysis", "✓", "Nonlinear friction is solved at every time step; "
             "stiffness, bowing point and coupling are varied", "PO2, PO4"),
            ("WP4", "Familiarity of issues", "✓", "Brings bowed-string physics and the study of "
             "Indian instruments together", "PO4, PO11"),
            ("WP5", "Extent of applicable codes", "–", "These instruments are not standardised; "
             "no design code was applied", "–"),
            ("WP6", "Stakeholder involvement", "–", "No players or makers consulted; tests with a "
             "player are proposed", "–"),
            ("WP7", "Interdependence", "✓", "The bow, string, body and sympathetic-string models "
             "work together to produce the sound", "PO3")]
    fills = {(i, 2): "E2F0D9" for i in (1, 2, 3, 4, 7)}
    red_table(s, 1.2, [0.55, 1.9, 0.65, 4.75, 1.25], rows, [0.39] * 8, centre=(0, 2, 4),
              fills=fills, name="Complex problem")
    text(s, 0.45, 4.45, 9.1, 0.25, "A complex engineering problem must have WP1 and some or all "
         "of WP2–WP7 (IEA Graduate Attributes and Professional Competencies, 2021).", 9,
         italic=True, color=GREY, margin=0, name="Complex problem note")

    s = d.slide("SDG, PEO AND LEARNING DOMAINS", 11, note)
    cards(s, [
        ("Sustainable Development Goals", [
            "**SDG 4.7** Education that values cultural diversity: Indian music and science",
            "**SDG 11.4** Protecting cultural heritage: study of traditional instruments",
            "**SDG 9.5** Research and innovation: reproducible simulation"]),
        ("Programme Educational Objectives", [
            "**PEO1 – Moderate:** builds modelling, programming and signal-processing skills",
            "**PEO2 – Strong:** builds research skills through literature study and simulation",
            "**PEO3 – Low:** a digital sārangī sound tool is a possible product idea"]),
        ("Learning Domains", [
            "**Cognitive:** CO1 Analyze, CO2 Create, CO3 Evaluate, CO5 Apply",
            "**Psychomotor:** CO3 setting up and running the Python experiments",
            "**Affective:** CO4 Valuing / Organizing; CO5 Responding"])])


def old_notes(n):
    """Speaker notes of the first deck, found by the start of each title."""
    deck = ms.build(n)
    ms.AUDIO_EMBEDS.clear()
    notes = {}
    for s in deck.prs.slides:
        t = s.notes_slide.notes_text_frame.text
        # fit the notes to these slides: "partial" is the exact word for what the
        # graph numbers, and only panels (b) and (c) of the tarab figure are shown
        t = t.replace("20th overtone", "20th partial")
        t = t.replace("Panel a shows the extra peaks at the tuned pitches.",
                      "The left graph shows the slower decay; the right one shows how much "
                      "louder each pitch range is.")
        notes[s.shapes.title.text_frame.text] = t

    class Lookup:
        def __contains__(self, key):
            return any(t.startswith(key) for t in notes)

        def __getitem__(self, key):
            hits = [v for t, v in notes.items() if t.startswith(key)]
            hits = hits or [v for t, v in notes.items() if key in t]
            assert len(hits) == 1, (key, len(hits))
            return hits[0]
    return Lookup()


def main(argv):
    png = Path(argv[argv.index("--png") + 1]).resolve() if "--png" in argv else None
    n = ms.load_numbers()
    deck = build(n, old_notes(n))
    deck.prs.core_properties.title = "Indian bowed stringed musical instruments: IKS project"
    deck.prs.core_properties.subject = "IKS project presentation"
    deck.prs.save(OUT)
    embedded = ms.finish_with_powerpoint(OUT, png)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(deck.prs.slides)} slides; sound files "
          + ("embedded" if embedded else "not embedded (PowerPoint not available)"))


if __name__ == "__main__":
    main(sys.argv[1:])
