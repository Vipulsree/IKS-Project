"""Build the presentation deck  report/IKS_Project_Presentation.pptx.

Every number shown on the slides is read from outputs/data, so the deck
always agrees with the latest run of the experiments.

    python report/make_slides.py              build the deck
    python report/make_slides.py --png DIR    also save an image of each slide

Needs python-pptx. On Windows with Microsoft PowerPoint installed (and the
pywin32 package), the sound files are also embedded in the slides that
discuss them, and slide images can be exported; without PowerPoint the deck
is still complete, and the slides name the sound files instead.
"""

from __future__ import annotations

import csv
import io
import json
import math
import re
import statistics
import subprocess
import sys
import uuid
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.enum.dml import MSO_LINE_DASH_STYLE, MSO_THEME_COLOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "outputs" / "data"
FIG = ROOT / "outputs" / "figures"
AUDIO = ROOT / "outputs" / "audio"
OUT = ROOT / "report" / "IKS_Project_Presentation.pptx"
sys.path.insert(0, str(ROOT / "src"))

# ---------------------------------------------------------------- theme
# Teak wood, goat-skin parchment, sindoor red and turmeric: the materials and
# colours of the instruments themselves.
THEME = {
    "name": "Teak and Parchment",
    "head": "Cambria",
    "body": "Calibri",
    "colors": {
        "dk1": "2A1E17",   # text: near-black brown
        "lt1": "FFFFFF",
        "dk2": "3B2A20",   # teak: dark slides, bands
        "lt2": "F5EEE2",   # parchment: content background
        "accent1": "B5502B",  # sindoor red: numbers, kickers
        "accent2": "D9A13B",  # turmeric: accents on dark
        "accent3": "2F6B6E",  # deep teal: contrast
        "accent4": "8C6A52",  # wood
        "accent5": "6E7F45",  # olive
        "accent6": "9A3B3B",  # madder
        "hlink": "2F6B6E",
        "folHlink": "8C6A52",
    },
}
SHADOW_HEX = THEME["colors"]["dk2"]

COLOR = {
    "text": MSO_THEME_COLOR.TEXT_1,
    "white": MSO_THEME_COLOR.BACKGROUND_1,
    "teak": MSO_THEME_COLOR.TEXT_2,
    "parch": MSO_THEME_COLOR.BACKGROUND_2,
    "red": MSO_THEME_COLOR.ACCENT_1,
    "gold": MSO_THEME_COLOR.ACCENT_2,
    "teal": MSO_THEME_COLOR.ACCENT_3,
    "wood": MSO_THEME_COLOR.ACCENT_4,
    "olive": MSO_THEME_COLOR.ACCENT_5,
}
MUTED = ("text", 0.38)          # text colour, lightened

W, H = 13.333, 7.5              # slide size in inches (16:9)
LM = 0.6                        # left and right margin
CW = W - 2 * LM                 # content width
TOP = 1.6                       # top of the content area
BOTTOM = 6.85                   # bottom of the content area

AUDIO_EMBEDS: list[tuple[int, Path, float, float, float]] = []


# ---------------------------------------------------------------- numbers
def read_csv(name):
    with open(DATA / name, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def sci(x: float) -> str:
    """8.25e-15 -> '8.3 × 10⁻¹⁵'."""
    e = math.floor(math.log10(abs(x)))
    return f"{x / 10 ** e:.1f} × 10{str(e).translate(SUP)}"


def title_fields() -> dict:
    """The title-page fields of the report (report/sections/00_front.md), so
    that the names on the first slide are those on the report:
    'fields: Label=line; line|Label|...'."""
    text = (ROOT / "report" / "sections" / "00_front.md").read_text(encoding="utf-8")
    front = text.split("---")[1] if text.startswith("---") else ""
    line = next((ln for ln in front.splitlines() if ln.startswith("fields:")), "fields:")
    out = {}
    for entry in line[len("fields:"):].split("|"):
        k, _, v = entry.partition("=")
        if k.strip():
            out[k.strip()] = [x.strip() for x in v.split(";") if x.strip()]
    return out


def words(k: int) -> str:
    return ("zero one two three four five six seven eight nine ten eleven twelve".split()[k]
            if 0 <= k <= 12 else str(k))


def load_numbers() -> dict:
    n: dict = {}
    v = json.loads((DATA / "validation.json").read_text())
    n["energy"] = sci(v["energy_drift_relative"])
    n["order"] = f"{abs(v['convergence_order_asymptotic']):.2f}"
    n["mode_err"] = f"{100 * v['mode_max_relative_error']:.2f} %"

    parts = read_csv("validation_partials.csv")
    last = parts[-1]
    n["partial"] = int(last["partial_n"])
    n["plucked"] = round(float(last["plucked_cents"]))
    n["theory"] = round(float(last["theory_cents"]))
    n["bowed_max"] = max(abs(float(r["bowed_cents"])) for r in parts)

    helm = {r["quantity"]: r for r in read_csv("helmholtz_kinematics.csv")}
    n["slips"] = float(helm["slips per period"]["simulated"])
    vs = helm["bow-point velocity during stick (m/s)"]
    n["v_stick"], n["v_bow"] = float(vs["simulated"]), float(vs["ideal_helmholtz"])

    strings = {(r["instrument"], r["string"]): r for r in read_csv("instrument_strings.csv")}
    cal = read_csv("bow_calibration.csv")
    n["n_strings"] = len(cal)
    n["beta"] = {r["string"]: float(r["beta"]) for r in cal if r["instrument"] == "sarangi"}
    n["dia"] = {s: float(strings[("sarangi", s)]["diameter_mm"]) for s in n["beta"]}
    n["sar_B"] = {s: float(strings[("sarangi", s)]["inharmonicity_B"]) for s in n["beta"]}
    n["sar_tension"] = sum(float(strings[("sarangi", s)]["tension_N"]) for s in n["beta"])
    vln_B = [float(r["inharmonicity_B"]) for k, r in strings.items() if k[0] == "carnatic_violin"]
    n["vln_B"] = (min(vln_B), max(vln_B))
    moved = [r for r in cal if float(r["beta"]) > float(r["beta_nominal"]) + 1e-9]
    kept = [r for r in cal if r not in moved]
    B = lambda r: float(strings[(r["instrument"], r["string"])]["inharmonicity_B"])  # noqa: E731
    n["n_moved"] = len(moved)
    n["B_moved_min"] = min(B(r) for r in moved)
    n["B_kept_max"] = max(B(r) for r in kept)
    assert n["B_moved_min"] > n["B_kept_max"], "stiffness no longer separates the moved strings"

    # slope of (lower force limit / reference force) against Z/beta
    import numpy as np
    x = np.log([float(r["impedance_kg_per_s"]) / float(r["beta"]) for r in cal])
    y = np.log([float(r["band_lo_N"]) / float(r["F_schelleng_max_N"]) for r in cal])
    n["z_slope"] = float(np.polyfit(x, y, 1)[0])

    sch = json.loads((DATA / "schelleng_fits.json").read_text())
    n["p_sar"] = sch["sarangi"]["lower_edge_exponent"]
    n["p_vln"] = sch["carnatic_violin"]["lower_edge_exponent"]
    n["q_sar"] = sch["sarangi"]["upper_edge_exponent"]
    n["q_vln"] = sch["carnatic_violin"]["upper_edge_exponent"]

    body = read_csv("body_response.csv")
    mem = [r for r in body if r["body_family"] == "membrane"]
    vln = [r for r in body if r["instrument"] == "carnatic_violin"][0]
    n["skin_std"] = (min(float(r["response_std_dB"]) for r in mem),
                     max(float(r["response_std_dB"]) for r in mem))
    n["vln_std"] = float(vln["response_std_dB"])
    n["skin_t60"] = statistics.mean(float(r["mean_mode_T60_ms"]) for r in mem)
    n["vln_t60"] = float(vln["mean_mode_T60_ms"])

    from iks_bowed.instruments import build_instrument
    from iks_bowed.resonators import membrane_modes
    ms = build_instrument("sarangi").body.membrane
    f_all, _ = membrane_modes(ms.radius, ms.tension, ms.areal_density, ms.f_max)
    n["skin_modes"] = len(f_all)
    n["skin_fmax"] = ms.f_max
    n["weyl"] = round((math.pi * ms.radius * ms.f_max / ms.wave_speed) ** 2)

    with open(DATA / "tarab_effect.csv", encoding="utf-8") as fh:
        rows = {r[0]: r[1:] for r in csv.reader(fh) if r}
    lvl = rows["level_1s_after_lift_dB"]
    n["halo_db"] = float(lvl[0]) - float(lvl[1])
    t60 = rows["T60_after_bow_lift_s"]
    n["t60_free"], n["t60_damped"] = float(t60[0]), float(t60[1])
    n["symp_db"] = float(rows["sympathetic_over_direct_while_bowing_dB"][0])
    n["n_tarab"] = int([r for r in read_csv("instrument_bodies.csv")
                        if r["instrument"] == "sarangi"][0]["n_tarab"])

    # the same window as scripts/08_gamaka.py: skip the attack and the release
    dur = float(re.search(r"^DURATION\s*=\s*([0-9.]+)",
                          (ROOT / "scripts" / "08_gamaka.py").read_text(encoding="utf-8"),
                          re.M).group(1))
    gam = [abs(float(r["error_cents"])) for r in read_csv("gamaka_pitch_track.csv")
           if 0.25 < float(r["time_s"]) < dur - 0.45]
    n["gam_n"] = len(gam)
    n["gam_median"] = statistics.median(gam)
    n["gam_p90"] = float(np.percentile(gam, 90))

    tones = read_csv("tone_descriptors.csv")
    n["n_helm"] = sum(r["regime"] == "helmholtz" for r in tones)
    n["n_tones"] = len(tones)
    single = [r for r in read_csv("audio_check.csv") if "__" in r["file"]]
    single.sort(key=lambda r: abs(float(r["pitch_error_cents"])))
    assert single[-1]["file"] == "sarangi__sur.wav", "the slide text names the sarangi's first string"
    n["n_single"] = len(single)
    n["pitch_worst"] = abs(float(single[-1]["pitch_error_cents"]))
    n["pitch_rest"] = math.ceil(abs(float(single[-2]["pitch_error_cents"])))
    n["n_flagged"] = sum(bool(r["flags"].strip()) for r in read_csv("audio_check.csv"))
    return n


# ---------------------------------------------------------------- low-level helpers
def emu(v: float) -> Emu:
    return Emu(int(round(v * 914400)))


def set_color(cf, key, bright=0.0):
    if isinstance(key, tuple):
        key, bright = key
    cf.theme_color = COLOR[key]
    if bright:
        cf.brightness = bright


def style_run(run, size=14, bold=False, italic=False, color="text", head=False, spc=None,
              sup=False):
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    if head:
        f.name = "+mj-lt"
    set_color(f.color, color)
    rpr = run._r.get_or_add_rPr()
    if spc:
        rpr.set("spc", str(spc))
    if sup:
        rpr.set("baseline", "30000")


def add_bullet(p, color="red", indent=0.24):
    ppr = p._p.get_or_add_pPr()
    ppr.set("marL", str(emu(indent)))
    ppr.set("indent", str(-emu(indent)))
    clr = etree.SubElement(ppr, qn("a:buClr"))
    etree.SubElement(clr, qn("a:schemeClr")).set(
        "val", {"red": "accent1", "gold": "accent2", "teal": "accent3"}[color])
    etree.SubElement(ppr, qn("a:buFont")).set("typeface", "Arial")
    etree.SubElement(ppr, qn("a:buChar")).set("char", "•")


def fill_text(tf, paras, margin=(0.0, 0.0, 0.0, 0.0), anchor="t", wrap=True):
    """paras: list of dicts {runs | text, size, bold, italic, color, head,
    align, after, before, line, bullet, spc}."""
    tf.word_wrap = wrap
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = (emu(m) for m in margin)
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    for i, spec in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[spec.get("align", "l")]
        p.space_after = Pt(spec.get("after", 0))
        p.space_before = Pt(spec.get("before", 0))
        p.line_spacing = spec.get("line", 1.0)
        runs = spec.get("runs") or [{"text": spec["text"]}]
        base = {k: spec[k] for k in ("size", "bold", "italic", "color", "head", "spc") if k in spec}
        for r in runs:
            r = {"text": r} if isinstance(r, str) else r
            st = {**base, **r}
            run = p.add_run()
            run.text = st.pop("text")
            style_run(run, **st)
        if spec.get("bullet"):
            add_bullet(p, spec["bullet"] if isinstance(spec["bullet"], str) else "red")


def textbox(slide, x, y, w, h, paras, name, anchor="t", margin=(0, 0, 0, 0)):
    shp = slide.shapes.add_textbox(emu(x), emu(y), emu(w), emu(h))
    shp.name = name
    fill_text(shp.text_frame, paras, margin=margin, anchor=anchor)
    return shp


def add_shadow(shape):
    sppr = shape._element.spPr
    eff = etree.SubElement(sppr, qn("a:effectLst"))
    sh = etree.SubElement(eff, qn("a:outerShdw"), blurRad="88900", dist="25400",
                          dir="5400000", algn="t", rotWithShape="0")
    clr = etree.SubElement(sh, qn("a:srgbClr"), val=SHADOW_HEX)
    etree.SubElement(clr, qn("a:alpha"), val="16000")


def card(slide, x, y, w, h, name, fill="white", radius=0.12, shadow=True, paras=None,
         margin=(0.22, 0.18, 0.22, 0.18), anchor="t"):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, emu(x), emu(y), emu(w), emu(h))
    shp.name = name
    shp.adjustments[0] = min(0.5, radius / min(w, h))
    shp.fill.solid()
    set_color(shp.fill.fore_color, fill)
    shp.line.fill.background()
    if shadow:
        add_shadow(shp)
    if paras:
        fill_text(shp.text_frame, paras, margin=margin, anchor=anchor)
    else:
        shp.text_frame.text = ""
    return shp


def circle(slide, cx, cy, d, label, name, fill="red", color="white", size=14):
    shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, emu(cx - d / 2), emu(cy - d / 2), emu(d), emu(d))
    shp.name = name
    shp.fill.solid()
    set_color(shp.fill.fore_color, fill)
    shp.line.fill.background()
    fill_text(shp.text_frame, [{"text": label, "size": size, "bold": True, "color": color,
                                "head": True, "align": "c"}], anchor="m")
    return shp


def figure(slide, src, x, y, w, h, alt, name, pad=0.12, crop=None):
    """A figure on a white card, scaled to fit and centred."""
    card(slide, x, y, w, h, name=f"{name} card", radius=0.1)
    im = Image.open(src)
    if crop:
        W0, H0 = im.size
        im = im.crop((int(crop[0] * W0), int(crop[1] * H0), int(crop[2] * W0), int(crop[3] * H0)))
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    buf.seek(0)
    aspect = im.size[0] / im.size[1]
    iw, ih = w - 2 * pad, h - 2 * pad
    if iw / ih > aspect:
        iw = ih * aspect
    else:
        ih = iw / aspect
    pic = slide.shapes.add_picture(buf, emu(x + (w - iw) / 2), emu(y + (h - ih) / 2), emu(iw), emu(ih))
    pic.name = name
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    return pic


def fig_size(src, crop=None):
    """Aspect ratio (width / height) of a figure, after an optional crop."""
    w, h = Image.open(src).size
    if crop:
        w, h = w * (crop[2] - crop[0]), h * (crop[3] - crop[1])
    return w / h


def stat(slide, x, y, w, h, number, label, name, color="red", num_size=34, label_size=13):
    return card(slide, x, y, w, h, name=name, paras=[
        {"text": number, "size": num_size, "bold": True, "color": color, "head": True, "after": 2},
        {"text": label, "size": label_size, "color": "text", "line": 1.05},
    ], margin=(0.22, 0.14, 0.2, 0.12), anchor="m")


def string_motif(slide, x0, x1, y, amp, corner=0.62, color="gold", ghost="wood", name="String"):
    """A bowed string in Helmholtz motion: two straight segments meeting at a
    corner that lies on the parabolic envelope, the envelope dashed."""
    L = x1 - x0

    def poly(pts, colour, width, dash=False, label=""):
        ff = slide.shapes.build_freeform(emu(pts[0][0]), emu(pts[0][1]))
        ff.add_line_segments([(emu(a), emu(b)) for a, b in pts[1:]], close=False)
        shp = ff.convert_to_shape()
        shp.name = f"{name} {label}"
        shp.fill.background()
        set_color(shp.line.color, colour)
        shp.line.width = Pt(width)
        if dash:
            shp.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        return shp

    n = 48
    for sign, lab in ((1, "envelope below"), (-1, "envelope above")):
        pts = [(x0 + L * i / n, y + sign * amp * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
        poly(pts, ghost, 1.0, dash=True, label=lab)
    for s, sign, colour, wid, lab in ((0.30, -1, ghost, 1.5, "earlier shape"),
                                      (corner, 1, color, 2.75, "shape")):
        c = (x0 + L * s, y + sign * amp * 4 * s * (1 - s))
        poly([(x0, y), c, (x1, y)], colour, wid, label=lab)
    for xe, lab in ((x0, "nut"), (x1, "bridge")):
        d = 0.13
        dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, emu(xe - d / 2), emu(y - d / 2), emu(d), emu(d))
        dot.name = f"{name} {lab}"
        dot.fill.solid()
        set_color(dot.fill.fore_color, color)
        dot.line.fill.background()
    # the bow, a short bar across the string near the bridge
    xb = x1 - 0.11 * L
    bow = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, emu(xb - 0.05), emu(y - amp * 0.55),
                                 emu(0.10), emu(amp * 1.1))
    bow.name = f"{name} bow"
    bow.fill.solid()
    set_color(bow.fill.fore_color, "red")
    bow.line.fill.background()


# ---------------------------------------------------------------- deck scaffolding
def apply_theme(prs):
    part = prs.slide_master.part.part_related_by(RT.THEME)
    root = etree.fromstring(part.blob)
    a = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    root.set("name", THEME["name"])
    cs = root.find(f".//{a}clrScheme")
    cs.set("name", THEME["name"])
    for key, val in THEME["colors"].items():
        el = cs.find(a + key)
        for child in list(el):
            el.remove(child)
        etree.SubElement(el, a + "srgbClr").set("val", val)
    fs = root.find(f".//{a}fontScheme")
    fs.set("name", THEME["name"])
    fs.find(f"{a}majorFont/{a}latin").set("typeface", THEME["head"])
    fs.find(f"{a}minorFont/{a}latin").set("typeface", THEME["body"])
    part._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def footer_shape(sp_id, name, x, y, w, h, align, field=None, text=""):
    p = "http://schemas.openxmlformats.org/presentationml/2006/main"
    a = "http://schemas.openxmlformats.org/drawingml/2006/main"
    run = (f'<a:fld id="{{{str(uuid.uuid4()).upper()}}}" type="{field}">'
           f'<a:rPr lang="en-GB" sz="1000" dirty="0"><a:solidFill><a:schemeClr val="tx1">'
           f'<a:lumMod val="60000"/><a:lumOff val="40000"/></a:schemeClr></a:solidFill></a:rPr>'
           f'<a:t>‹#›</a:t></a:fld>') if field else (
           f'<a:r><a:rPr lang="en-GB" sz="1000" dirty="0"><a:solidFill><a:schemeClr val="tx1">'
           f'<a:lumMod val="60000"/><a:lumOff val="40000"/></a:schemeClr></a:solidFill></a:rPr>'
           f'<a:t>{text}</a:t></a:r>')
    xml = (f'<p:sp xmlns:p="{p}" xmlns:a="{a}"><p:nvSpPr><p:cNvPr id="{sp_id}" name="{name}"/>'
           f'<p:cNvSpPr txBox="1"/><p:nvPr userDrawn="1"/></p:nvSpPr><p:spPr><a:xfrm>'
           f'<a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>'
           f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
           f'<p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr"/>'
           f'<a:lstStyle/><a:p><a:pPr algn="{align}"/>{run}</a:p></p:txBody></p:sp>')
    return etree.fromstring(xml)


def prepare(prs):
    prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
    apply_theme(prs)
    # the default template is 4:3; widen every master and layout shape to 16:9
    k = 12192000 / 9144000
    for part in [prs.slide_master, *prs.slide_layouts]:
        for xfrm in part._element.iter(qn("a:xfrm")):
            off, ext = xfrm.find(qn("a:off")), xfrm.find(qn("a:ext"))
            if off is not None:
                off.set("x", str(int(int(off.get("x")) * k)))
            if ext is not None:
                ext.set("cx", str(int(int(ext.get("cx")) * k)))
    master = prs.slide_master
    master.background.fill.solid()
    master.background.fill.fore_color.theme_color = MSO_THEME_COLOR.BACKGROUND_2
    lvl1 = master._element.find(".//" + qn("p:titleStyle")).find(qn("a:lvl1pPr"))
    lvl1.set("algn", "l")
    rpr = lvl1.find(qn("a:defRPr"))
    rpr.set("sz", "2800")
    rpr.set("b", "1")
    layout = prs.slide_layouts.get_by_name("Title Only")
    ttl = layout.placeholders[0]
    ttl.left, ttl.top, ttl.width, ttl.height = emu(LM), emu(0.62), emu(CW), emu(0.8)
    ttl.text_frame.vertical_anchor = MSO_ANCHOR.TOP
    ttl.text_frame.margin_left = ttl.text_frame.margin_right = 0
    tree = layout.shapes._spTree
    tree.append(footer_shape(90, "Footer", LM, 7.02, 8.0, 0.28, "l",
                             text="Indian bowed stringed instruments · IKS project"))
    tree.append(footer_shape(91, "Slide number", W - LM - 1.0, 7.02, 1.0, 0.28, "r", field="slidenum"))
    prs.core_properties.title = "Indian bowed stringed instruments: vibration and sound"
    prs.core_properties.subject = "IKS project presentation"
    prs.core_properties.author = ""
    prs.core_properties.keywords = "sarangi; bowed string; Raman; Helmholtz motion; IKS"
    return layout


class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.layout = prepare(self.prs)
        self.sections: list[tuple[str, list[int]]] = []

    def section(self, name):
        self.sections.append((name, []))

    def slide(self, title, kicker=None, dark=False, notes=""):
        s = self.prs.slides.add_slide(self.layout)
        self.sections[-1][1].append(s.slide_id)
        t = s.shapes.title
        t.text_frame.text = title
        if dark:
            s._element.set("showMasterSp", "0")
            s.background.fill.solid()
            s.background.fill.fore_color.theme_color = MSO_THEME_COLOR.TEXT_2
            for r in t.text_frame.paragraphs[0].runs:
                set_color(r.font.color, "white")
        if kicker:
            textbox(s, LM, 0.3, CW, 0.3, [{"text": kicker.upper(), "size": 12, "bold": True,
                                           "color": "gold" if dark else "red", "spc": 160}],
                    name="Kicker")
        if notes:
            text = " ".join(notes.split())
            text = re.sub(r"(?<![\w-])-(?=\d)", "−", text)   # true minus signs
            s.notes_slide.notes_text_frame.text = text
        return s

    @property
    def index(self):
        return len(self.prs.slides)

    def write_sections(self):
        p14 = "http://schemas.microsoft.com/office/powerpoint/2010/main"
        pres = self.prs.part._element
        ext_lst = pres.find(qn("p:extLst"))
        if ext_lst is None:
            ext_lst = etree.SubElement(pres, qn("p:extLst"))
        ext = etree.SubElement(ext_lst, qn("p:ext"), uri="{521415D9-36F7-43E2-AB2F-B90AF26B5E84}")
        lst = etree.SubElement(ext, f"{{{p14}}}sectionLst", nsmap={"p14": p14})
        for name, ids in self.sections:
            sec = etree.SubElement(lst, f"{{{p14}}}section", name=name,
                                   id="{" + str(uuid.uuid4()).upper() + "}")
            sl = etree.SubElement(sec, f"{{{p14}}}sldIdLst")
            for i in ids:
                etree.SubElement(sl, f"{{{p14}}}sldId", id=str(i))


def audio_slot(deck, slide, wav, x, y, label, size=0.42, label_w=3.0):
    """Reserve a place for a sound file: the icon is embedded later through
    PowerPoint; the label names the file in case it cannot be."""
    path = AUDIO / wav
    assert path.exists(), path
    AUDIO_EMBEDS.append((deck.index, path, x, y, size))
    textbox(slide, x + size + 0.12, y - 0.04, label_w, size + 0.08, [
        {"text": label, "size": 13, "bold": True, "color": "text"},
        {"text": wav, "size": 10, "color": MUTED},
    ], name=f"Sound label {wav}", anchor="m")


# ---------------------------------------------------------------- the slides
def build(n: dict) -> Deck:
    d = Deck()
    beta = n["beta"]

    # 1 ---------------------------------------------------------------- title
    d.section("Introduction")
    s = d.slide("Mathematical Modelling and Investigation of the Vibration and Sound "
                "Characteristics of Indian Bowed Stringed Musical Instruments",
                kicker="Indian Knowledge Systems  ·  7th semester project", dark=True, notes="""
        Introduce the project in one breath: Indian bowed instruments such as the sārangī
        sound different from a violin, and this project asks why, using a mathematical model
        solved on a computer instead of a laboratory. Say that every number in the talk comes
        from the program's own output files and that the full report and a plain-language
        guide accompany the slides. The drawing at the bottom is a bowed string as the model
        sees it: two straight pieces joined at a corner that runs round the string.""")
    t = s.shapes.title
    t.left, t.top, t.width, t.height = emu(LM), emu(1.0), emu(11.2), emu(2.6)
    t.text_frame.vertical_anchor = MSO_ANCHOR.TOP
    for r in t.text_frame.paragraphs[0].runs:
        r.font.size = Pt(34)
    s.shapes[-1].top = emu(0.62)  # kicker sits above the title
    textbox(s, LM, 3.05, 11.0, 0.9, [{
        "text": "Why the sārangī sounds the way it does: a bowed gut string, a goat-skin belly "
                "and thirty-five sympathetic strings, modelled and tested on a computer",
        "size": 18, "italic": True, "color": "gold", "line": 1.1}], name="Subtitle")
    string_motif(s, LM + 0.1, W - LM - 0.1, 5.0, 0.42)
    fields = title_fields()
    label = ("parch", -0.25)
    people = fields.get("Submitted by") or ["[Your name]"]
    runs = [{"text": "Submitted by  ", "color": label}]
    for i, who in enumerate(people):
        if i:
            runs.append({"text": "   ·   ", "color": label})
        runs.append({"text": who, "bold": True, "color": "white"})
    place = ", ".join(fields.get("Department", []) + fields.get("Institution", []))
    guide = fields.get("Guided by") or ["[Guide's name]"]
    textbox(s, LM, 6.05, CW, 0.85, [
        {"runs": runs, "size": 14, "after": 4},
        {"runs": ([{"text": place + "      ", "color": label}] if place else [])
         + [{"text": "Guide  ", "color": label},
            {"text": ", ".join(guide), "bold": True, "color": "white"}], "size": 14}],
        name="Presenter details")

    # 2 ---------------------------------------------------------------- question
    sB = f"{min(n['sar_B'].values()):.2g} to {max(n['sar_B'].values()):.2g}"
    vB = f"{n['vln_B'][0]:.1g} to {n['vln_B'][1]:.1g}"
    s = d.slide("Bowed like a violin, built like nothing else", kicker="The question", notes=f"""
        A sārangī is bowed exactly as a violin is, but what is bowed is very different.
        First, its three playing strings are thick gut, {n['dia']['sur']:.2f} to
        {n['dia']['kharaj']:.2f} millimetres, on a short 35-centimetre length; that makes them
        far stiffer than violin strings. The stiffness number B is {sB} for the sārangī against
        {vB} for a violin: ten to a hundred times larger. Second, the bridge stands on a goat
        skin, like a drumhead, not on a wooden top. Third, it has {n['n_tarab']} thin metal
        strings that are never bowed but ring in sympathy. The project asks how each of these
        shapes the vibration and the sound.""")
    cw3 = (CW - 0.6) / 3
    items = [
        (f"{n['dia']['sur']:.1f}–{n['dia']['kharaj']:.1f} mm", "Thick gut strings",
         f"Three playing strings of gut on a 35 cm length. Their stiffness coefficient B is "
         f"{sB}; a violin string's is {vB}."),
        ("Goat skin", "A skin belly, not a wooden top",
         "The bridge stands on a thin goat skin stretched over a hollowed block of wood: "
         "a drumhead under the strings."),
        (f"{n['n_tarab']}", "Sympathetic strings",
         "Thin metal tarab strings, never bowed, that ring whenever a played note matches "
         "their tuning."),
    ]
    for i, (big, head, body) in enumerate(items):
        card(s, LM + i * (cw3 + 0.3), 1.75, cw3, 3.25, name=f"Feature {i + 1}", paras=[
            {"text": big, "size": 38, "bold": True, "color": "red", "head": True, "after": 10},
            {"text": head, "size": 19, "bold": True, "after": 6},
            {"text": body, "size": 15, "color": MUTED, "line": 1.1},
        ], margin=(0.3, 0.3, 0.3, 0.25))
    card(s, LM, 5.35, CW, 1.35, name="Question band", fill="teak", shadow=False, paras=[
        {"runs": [{"text": "The question  ", "bold": True, "color": "gold"},
                  {"text": "How do these three features shape the vibration and the sound?",
                   "color": "white"}], "size": 18, "after": 6},
        {"runs": [{"text": "The method  ", "bold": True, "color": "gold"},
                  {"text": "A mathematical model, solved on a computer and used as a virtual "
                           "instrument.", "color": "white"}],
         "size": 18},
    ], margin=(0.35, 0.15, 0.35, 0.15), anchor="m")

    # 3 ---------------------------------------------------------------- IKS context
    s = d.slide("Two Indian strands: the instruments and the science",
                kicker="The Indian knowledge context", notes="""
        The project joins two Indian strands. The Nāṭyaśāstra classifies instruments by what
        vibrates: string, air column, membrane or solid. The sārangī is a string instrument
        that speaks through a membrane, which is exactly what makes it interesting. The tuning
        comes from the twenty-two śrutis; we used the standard reconstruction with simple
        ratios, and the figure shows that only three step sizes occur. The science of the bowed
        string was founded largely by C. V. Raman in Calcutta between 1916 and 1921, and one of
        his laws is tested later in the talk.""")
    blocks = [
        ("1", "Nāṭyaśāstra: instruments classed by what vibrates",
         "Tata (string), suṣira (air), avanaddha (membrane), ghana (solid). The sārangī is a "
         "tata instrument that speaks through an avanaddha skin."),
        ("2", "Twenty-two śrutis: the tuning",
         "Ratios of small whole numbers; only three step sizes occur (81/80, 25/24, 256/243). "
         "Used to tune the sympathetic strings for rāga Yaman."),
        ("3", "C. V. Raman, Calcutta, 1916–1921: the science",
         "The wolf note (1916), the mechanical theory of bowed strings (1918), a mechanical "
         "violin player and the law of bowing pressure (1920), curved bridges (1921)."),
    ]
    for i, (num, head, body) in enumerate(blocks):
        y = 1.72 + i * 1.72
        circle(s, LM + 0.26, y + 0.24, 0.52, num, name=f"Strand {num} marker", size=16)
        textbox(s, LM + 0.72, y, 5.0, 1.6, [
            {"text": head, "size": 17, "bold": True, "head": True, "after": 4},
            {"text": body, "size": 14, "color": MUTED, "line": 1.08},
        ], name=f"Strand {num}")
    asp = fig_size(FIG / "fig12_sruti.png")
    fw = CW - 6.05
    figure(s, FIG / "fig12_sruti.png", LM + 6.05, 1.72, fw, (fw - 0.24) / asp + 0.24,
           alt="The twenty-two sruti positions in one octave and the sizes of the steps "
               "between them: only three sizes occur.", name="Sruti figure")
    card(s, LM + 6.05, 4.45, fw, 2.0, name="Tuning note", paras=[
        {"text": "Why the tuning matters to the physics", "size": 16, "bold": True,
         "head": True, "after": 6},
        {"text": "Pa (3/2) lies 2 cents above the keyboard's fifth, but Ga (5/4) lies "
                 "14 cents below its major third. A sympathetic string rings only when the "
                 "played note falls inside its very narrow resonance, so the scale decides "
                 "which strings ring.", "size": 14, "color": MUTED, "line": 1.08},
    ], margin=(0.3, 0.22, 0.3, 0.2))

    # 4 ---------------------------------------------------------------- instruments
    s = d.slide(f"Seven instruments, {n['n_strings']} bowed strings",
                kicker="The instruments", notes="""
        These are the seven instruments in the model. The sārangī is the main one and is
        specified from Joep Bor's monograph, The Voice of the Sarangi. The others are folk and
        classical relatives: the dilrubā and esrāj, the sārindā, the rāvaṇahatha of Rajasthan,
        and the chikārā. All six have skin bellies. The violin, as played in Carnatic music, is
        the wooden-bodied comparison. Point out that these instruments are not standardised:
        no two sārangīs are the same, so the numbers describe a typical instrument.""")
    bodies = {r["instrument"]: r for r in read_csv("instrument_bodies.csv")}
    strs = read_csv("instrument_strings.csv")
    rows = [("Instrument", "Bowed strings in the model", "Belly", "Sympathetic strings", "Sa (Hz)")]
    meta = [  # (key, name, strings as described, materials expected in the data, belly)
        ("sarangi", "Sārangī", "3 gut", ["gut"] * 3, "goat skin over a carved wooden box"),
        ("dilruba", "Dilrubā", "2 steel: melody and drone", ["steel"] * 2, "parchment"),
        ("esraj", "Esrāj", "1 steel", ["steel"], "animal-skin belly"),
        ("sarinda", "Sārindā", "3: steel, gut, steel", ["steel", "gut", "steel"],
         "skin over the lower chamber only"),
        ("ravanahatha", "Rāvaṇahatha", "2: steel melody, gut drone", ["steel", "gut"],
         "goat hide on half a coconut shell"),
        ("chikara", "Chikārā", "3 steel", ["steel"] * 3, "hide"),
        ("carnatic_violin", "Violin (Carnatic)", "4: three wound, one steel",
         ["wound synthetic"] * 3 + ["steel"], "wooden body"),
    ]
    for key, label, desc, mats, belly in meta:
        ss = [r for r in strs if r["instrument"] == key]
        assert [r["material"] for r in ss] == mats, f"string table changed for {key}"
        if key == "sarangi":
            desc += " (" + ", ".join(f"{float(r['diameter_mm']):.2f}" for r in ss) + " mm)"
        b = bodies[key]
        nt = int(b["n_tarab"])
        tarab = f"{nt} ({b['tarab_raga']})" if nt else "none"
        rows.append((label, desc, belly, tarab, f"{float(b['sa_Hz']):.0f}"))
    widths = [2.25, 3.55, 3.55, 1.85, 0.93]
    gt = s.shapes.add_table(len(rows), 5, emu(LM), emu(1.68), emu(sum(widths)), emu(0.5 * len(rows)))
    gt.name = "Instrument table"
    tbl = gt.table
    tbl_el = gt._element.graphic.graphicData.tbl
    tbl_el.tblPr.set("bandRow", "0")
    tbl_el.tblPr.find(qn("a:tableStyleId")).text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
    for j, wd in enumerate(widths):
        tbl.columns[j].width = emu(wd)
    for i, row in enumerate(rows):
        tbl.rows[i].height = emu(0.5)
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            head = i == 0
            sar = i == 1
            cell.fill.solid()
            set_color(cell.fill.fore_color, "teak" if head else ("parch" if sar else "white"))
            if sar:
                cell.fill.fore_color.brightness = -0.06
            fill_text(cell.text_frame, [{
                "text": val, "size": 13 if head else 14, "bold": head or (j == 0),
                "color": "white" if head else "text",
                "head": head or j == 0, "align": "r" if j == 4 else "l"}])
            cell.margin_left = cell.margin_right = emu(0.14)
            cell.margin_top = cell.margin_bottom = emu(0.05)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tcpr = cell._tc.get_or_add_tcPr()
            ln = etree.Element(qn("a:lnB"), w="9525")
            sf = etree.SubElement(ln, qn("a:solidFill"))
            etree.SubElement(sf, qn("a:schemeClr"), val="accent4")
            tcpr.insert(0, ln)
    textbox(s, LM, 1.68 + 0.5 * len(rows) + 0.2, CW, 0.7, [
        {"runs": [{"text": "Source for construction: ", "bold": True},
                  {"text": "J. Bor, The Voice of the Sarangi (1986–87). "},
                  {"text": "Bor stresses that no two of these instruments are alike, so the "
                           "values describe a typical instrument, not a specification.",
                   "color": MUTED}], "size": 13, "line": 1.1}], name="Table note")

    # 5 ---------------------------------------------------------------- sources
    s = d.slide("Every value is marked: sourced, derived or estimated",
                kicker="Where the numbers come from", notes=f"""
        This is the question an examiner is most likely to ask. Every value in the model
        carries a tag. Sourced values come from publications: the construction of the sārangī
        from Bor, the density of gut from Lynch-Aird and Woodhouse, and the properties of
        goat skin from Li and colleagues. Derived values are calculated from those, such as the
        string tensions, {n['sar_tension']:.0f} newtons in total on the sārangī, and the
        {n['skin_modes']} resonances of the skin. Estimated values had no source, and every
        result that depends on them is flagged in the report and not claimed as a finding.""")
    cols = [
        ("S", "teal", "Sourced", "taken from publications", [
            "Sārangī size, wall, sound hole, skin, strings, gauges and tuning: Bor's "
            "monograph",
            "Density of gut: Lynch-Aird and Woodhouse (2018)",
            "Thickness, density and tension of goat skin: Li et al. (2022)"]),
        ("D", "gold", "Derived", "calculated from those", [
            f"String tensions: {n['sar_tension']:.0f} N in total on the sārangī",
            "Stiffness coefficient B of every string",
            f"The {n['skin_modes']} resonances of the skin below {n['skin_fmax'] / 1000:.0f} kHz "
            "and the air resonance"]),
        ("E", "red", "Estimated", "no source found", [
            "Volume of air inside each body",
            "Damping, and the strengths of the body's resonances",
            "Coupling of the sympathetic strings; speed of the bow"]),
    ]
    for i, (tag, colr, head, sub, bullets) in enumerate(cols):
        x = LM + i * (cw3 + 0.3)
        card(s, x, 1.7, cw3, 4.2, name=f"{head} card")
        circle(s, x + 0.62, 2.32, 0.7, tag, name=f"{head} tag", fill=colr, size=22,
               color="white" if colr != "gold" else "text")
        textbox(s, x + 1.12, 2.02, cw3 - 1.3, 0.62, [
            {"text": head, "size": 21, "bold": True, "head": True},
            {"text": sub, "size": 13, "color": MUTED}], name=f"{head} heading", anchor="m")
        textbox(s, x + 0.3, 2.95, cw3 - 0.55, 2.85, [
            {"text": b, "size": 16, "line": 1.08, "after": 12, "bullet": colr} for b in bullets],
            name=f"{head} list")
    textbox(s, LM, 6.15, CW, 0.5, [{"text": "Results that depend on estimated values are "
                                            "labelled as such in the report and are not claimed "
                                            "as findings.", "size": 15, "italic": True,
                                    "color": MUTED}], name="Sources note", anchor="m")

    # 6 ---------------------------------------------------------------- model
    d.section("Method")
    s = d.slide("The model: bow → string → body → sound", kicker="The mathematical model", notes=f"""
        The model has three parts. The bow drives the string through friction; rosin grips
        strongly when the string barely slides and weakly when it slides fast, and that is what
        makes stick-slip possible. The string obeys the equation at the bottom: mass times
        acceleration equals the pull of tension, minus the resistance to bending, minus losses,
        plus the friction of the bow. The string drives the body through the bridge: for the
        sārangī a goat skin with {n['skin_modes']} resonances and an air cavity. The body also
        drives the {n['n_tarab']} sympathetic strings, which ring on.""")
    asp = fig_size(FIG / "fig00_model.png")
    fw = 9.6
    fh = (fw - 0.24) / asp + 0.24
    figure(s, FIG / "fig00_model.png", (W - fw) / 2, 1.62, fw, fh,
           alt="Structure of the model: the bow drives the string, the string drives the body "
               "through the bridge, the body radiates sound and sets the sympathetic strings "
               "ringing.", name="Model figure")
    card(s, LM, 5.82, CW, 1.03, name="Equation band", fill="teak", shadow=False, paras=[
        {"runs": [{"text": "ρA ∂²u/∂t²  =  T ∂²u/∂x²  −  EI ∂⁴u/∂x⁴  −  losses  +  bow friction",
                   "head": True, "color": "white"}], "size": 20, "align": "c", "after": 3},
        {"text": "mass × acceleration  =  pull of tension  −  resistance to bending  −  "
                 "damping  +  friction of the bow", "size": 14, "color": "gold", "align": "c"},
    ], anchor="m", margin=(0.2, 0.08, 0.2, 0.08))

    # 7 ---------------------------------------------------------------- numerics
    s = d.slide("Solving it: a string of points, stepped 88 200 times a second",
                kicker="The numerical method", notes="""
        The equation cannot be solved with pencil and paper once the bow is included, so it is
        solved numerically. Picture the string as about seventy beads in a row, and time as a
        film with 88 200 frames per second. For each frame the program works out where every
        bead goes next from where it was in the last two frames: this is the finite-difference
        method. At the bow, the friction equation is solved afresh at every step. The force on
        the bridge then drives the body and the sympathetic strings, and the result is written
        out as a sound file. The whole set of experiments runs in about fifteen minutes and gives
        identical numbers every time.""")
    steps = [
        ("1", "Divide", "The string becomes about 70 points, as finely spaced as the "
                        "stability of the method allows."),
        ("2", "Step", "88 200 steps per second. Each point's next position follows from its "
                      "last two (explicit finite differences)."),
        ("3", "Bow", "At the bow the friction equation is solved afresh at every step, "
                     "by Newton's method."),
        ("4", "Listen", "The force on the bridge drives the skin, the air cavity and the "
                        "sympathetic strings. Out comes a sound file."),
    ]
    bw, gap = 2.72, (CW - 4 * 2.72) / 3
    for i, (num, head, body) in enumerate(steps):
        x = LM + i * (bw + gap)
        card(s, x, 1.75, bw, 3.25, name=f"Step {num}", paras=[
            {"text": head, "size": 21, "bold": True, "head": True, "after": 8},
            {"text": body, "size": 15, "color": MUTED, "line": 1.1},
        ], margin=(0.26, 0.95, 0.26, 0.2))
        circle(s, x + 0.55, 2.2, 0.62, num, name=f"Step {num} marker", size=18)
        if i < 3:
            ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, emu(x + bw + gap / 2 - 0.16),
                                    emu(3.22), emu(0.32), emu(0.32))
            ar.name = f"Arrow {num}"
            ar.fill.solid()
            set_color(ar.fill.fore_color, "gold")
            ar.line.fill.background()
    facts = [(f"{n['n_strings']}", "strings on seven instruments"),
             ("11", "computer experiments"),
             ("≈15 min", "for the full run; identical numbers every time")]
    for i, (big, lab) in enumerate(facts):
        stat(s, LM + i * (cw3 + 0.3), 5.3, cw3, 1.45, big, lab, name=f"Fact {i + 1}",
             color="teal", num_size=30)

    # 8 ---------------------------------------------------------------- verification
    s = d.slide("Before trusting the program, we tested it", kicker="Method · verification", notes=f"""
        A program can run without errors and still be wrong, so before using it we tested it on
        problems whose answers are known exactly. With the bow and the losses switched off, the
        string's energy must stay constant: it changed by {n['energy']} of itself over 6000
        steps, which is the limit of computer arithmetic (panel a). As the grid is made finer
        the error falls at the rate theory predicts, order {n['order']} against 2 (panel b).
        The overtone frequencies of the stiff string agree with theory to within
        {n['mode_err']} (panel c). Panel d belongs to the next slides.""")
    asp = fig_size(FIG / "fig01_validation.png")
    fh = 5.24
    fw = (fh - 0.24) * asp + 0.24
    figure(s, FIG / "fig01_validation.png", LM, TOP, fw, fh,
           alt="Verification of the solver: energy drift at machine precision, second-order "
               "convergence, overtone frequencies against theory, and plucked against bowed "
               "overtones.", name="Verification figure")
    rx, rw = LM + fw + 0.3, CW - fw - 0.3
    vstats = [(n["energy"], "change in the total energy of an undamped string over 6000 steps: "
                            "the limit of computer arithmetic"),
              (n["order"], "measured rate of convergence as the grid is refined; theory "
                           "predicts 2"),
              (n["mode_err"], "largest error in the first twelve overtone frequencies of the "
                              "stiff string")]
    for i, (big, lab) in enumerate(vstats):
        stat(s, rx, TOP + i * 1.78, rw, 1.6, big, lab, name=f"Check {i + 1}", color="teal",
             num_size=30)

    # 9 ---------------------------------------------------------------- Helmholtz
    d.section("Results")
    s = d.slide("The bowed string sticks and slips once per vibration",
                kicker="Result · Helmholtz motion", notes=f"""
        Does the model, bowed, behave like a bowed string? A properly bowed string is not a
        smooth curve: it is two straight lines joined by a corner that races round the string
        once per vibration. When the corner passes the bow the string slips back; the rest of
        the time it sticks to the hair and moves with the bow. This is Helmholtz motion, which
        Raman analysed in 1918. The model shows exactly this: {n['slips']:.2f} slips per period,
        and while sticking the string moves at {n['v_stick']:.3f} metres per second against
        the bow's {n['v_bow']:.3f}. The thick gut string rounds the corner a little, which is
        why the slip is slightly longer than in the ideal picture.""")
    asp = fig_size(FIG / "fig03_helmholtz.png")
    fh = 5.24
    fw = (fh - 0.24) * asp + 0.24
    figure(s, FIG / "fig03_helmholtz.png", LM, TOP, fw, fh,
           alt="Motion of the sarangi's first string under the bow: velocity at the bow, "
               "sliding speed, friction force, friction law and string shapes within a "
               "period.", name="Helmholtz figure")
    rx, rw = LM + fw + 0.35, CW - fw - 0.35
    textbox(s, rx, TOP, rw, 1.9, [
        {"text": "A bowed string is two straight lines joined by a corner that runs round the "
                 "string once per vibration. While the corner is away, the string sticks to "
                 "the bow hair; when it passes the bow, the string slips back.",
         "size": 16, "line": 1.12}], name="Helmholtz explanation")
    hw = (rw - 0.25) / 2
    stat(s, rx, 3.4, hw, 1.7, f"{n['slips']:.2f}", "slips per period (ideal: 1)",
         name="Slips per period")
    stat(s, rx + hw + 0.25, 3.4, hw, 1.7, f"{n['v_stick']:.3f} m/s",
         f"string speed while sticking; the bow moves at {n['v_bow']:.3f} m/s",
         name="Stick speed", num_size=28)
    textbox(s, rx, 5.35, rw, 1.2, [
        {"text": "This is the motion Helmholtz observed and C. V. Raman analysed in 1918. The "
                 "stiff gut string rounds the corner slightly, so each slip lasts a little "
                 "longer than in the ideal picture.", "size": 14, "color": MUTED, "line": 1.1}],
        name="Helmholtz note")

    # 10 --------------------------------------------------------------- mode locking
    s = d.slide("The bow pulls a stiff string into tune", kicker="Result · the key finding",
                notes=f"""
        This is the most important result. We took the sārangī's first string and did two
        things to it. Plucked and left to ring, its {n['partial']}th overtone was
        {n['plucked']} cents sharp, nearly four semitones; theory says {n['theory']}. So the
        thick string really is badly out of tune with itself. Bowed, every overtone was within
        half a cent of a perfect harmonic. The reason: a bowed string is forced to repeat its
        motion exactly, once per period, and anything that repeats exactly is made only of exact
        harmonics, which is Fourier's theorem. That is why gut strings this thick can be used at
        all: they work because the instrument is bowed.""")
    crop = (0.50, 0.545, 1.0, 1.0)
    card(s, LM, TOP, 5.2, 2.05, name="Plucked result", paras=[
        {"text": f"+{n['plucked']} cents", "size": 44, "bold": True, "color": "red",
         "head": True, "after": 2},
        {"text": f"the {n['partial']}th overtone of the first string, plucked: nearly four "
                 f"semitones sharp (theory: +{n['theory']})", "size": 14, "line": 1.08},
    ], margin=(0.3, 0.15, 0.3, 0.15), anchor="m")
    within = "half a cent" if n["bowed_max"] < 0.5 else f"{n['bowed_max']:.1f} cents"
    card(s, LM, TOP + 2.25, 5.2, 2.05, name="Bowed result", paras=[
        {"text": "0 cents", "size": 44, "bold": True, "color": "teal", "head": True, "after": 2},
        {"text": f"the same overtone, bowed: every overtone within {within} of a perfect "
                 "harmonic", "size": 14, "line": 1.08},
    ], margin=(0.3, 0.15, 0.3, 0.15), anchor="m")
    asp = fig_size(FIG / "fig01_validation.png", crop)
    fx = LM + 5.5
    fw = CW - 5.5
    fh = min(4.3, (fw - 0.24) / asp + 0.24)
    figure(s, FIG / "fig01_validation.png", fx, TOP, fw, fh, crop=crop,
           alt="Departure of each overtone from an exact harmonic: the plucked string rises "
               "to several hundred cents sharp, the bowed string stays at zero.",
           name="Mode-locking figure")
    card(s, LM, 6.08, CW, 0.77, name="Why band", fill="teak", shadow=False, paras=[
        {"runs": [{"text": "Why  ", "bold": True, "color": "gold"},
                  {"text": "Bowing makes the motion repeat exactly every period, and an exactly "
                           "repeating motion contains only exact harmonics (Fourier). Thick gut "
                           "strings are usable because they are bowed.", "color": "white"}],
         "size": 15, "line": 1.05}], anchor="m", margin=(0.3, 0.06, 0.3, 0.06))

    # 11 --------------------------------------------------------------- stiffness
    s = d.slide("Heavier strings must be bowed further from the bridge",
                kicker="Result · stiffness and the bowing point", notes=f"""
        With their real thicknesses, the two heavier sārangī strings would not give a clean
        note at the usual bowing point. Moving the bow further from the bridge fixed it. The
        bowing points came out as {beta['sur']:.2f}, {beta['pancham']:.2f} and
        {beta['kharaj']:.2f} of the string length. Across all {n['n_strings']} strings the
        pattern is exact: the {words(n['n_moved'])} stiffest needed the bow moved, and none of the
        others did. Why? Clean bowing depends on that sharp travelling corner. A stiff string
        cannot form a sharp corner, and near the bridge there is no room for a rounded corner
        to do its job. Say clearly that this is a prediction of the model, not yet checked on
        a real sārangī. The figure varies the stiffness of the heaviest string on its own.""")
    asp = fig_size(FIG / "fig13_stiffness.png")
    fw = 8.45
    fh = (fw - 0.24) / asp + 0.24
    figure(s, FIG / "fig13_stiffness.png", LM, TOP, fw, fh,
           alt="Width of the bow-force range giving Helmholtz motion against string stiffness, "
               "for four bowing points, and the force scans behind it.", name="Stiffness figure")
    rx, rw = LM + fw + 0.3, CW - fw - 0.3
    names = {"sur": "first string (Sa)", "pancham": "middle string (Pa)",
             "kharaj": "lowest string (Sa)"}
    sh = (fh - 0.24) / 3
    for i, key in enumerate(("sur", "pancham", "kharaj")):
        stat(s, rx, TOP + i * (sh + 0.12), rw, sh, f"β = {beta[key]:.2f}",
             f"{names[key]}, {n['dia'][key]:.2f} mm gut", name=f"Bowing point {key}",
             num_size=24, label_size=12)
    y2 = TOP + fh + 0.25
    hw = (CW - 0.3) / 2
    card(s, LM, y2, hw, BOTTOM - y2, name="Rule card", paras=[
        {"text": "The rule", "size": 17, "bold": True, "head": True, "after": 4},
        {"text": f"Of all {n['n_strings']} strings, the {words(n['n_moved'])} stiffest "
                 f"(B ≥ {sci(n['B_moved_min'])}) needed the bow moved away "
                 f"from the bridge; none of the others (B ≤ {sci(n['B_kept_max'])})"
                 " did.",
         "size": 14, "line": 1.08}], margin=(0.28, 0.16, 0.28, 0.14))
    card(s, LM + hw + 0.3, y2, hw, BOTTOM - y2, name="Reason card", paras=[
        {"text": "Why", "size": 17, "bold": True, "head": True, "after": 4},
        {"text": "A stiff string cannot form a sharp corner. Near the bridge there is no room "
                 "for a rounded corner to trigger one clean slip. A prediction, not yet "
                 "checked on a real sārangī.", "size": 14, "line": 1.08}],
         margin=(0.28, 0.16, 0.28, 0.14))

    # 12 --------------------------------------------------------------- Raman
    s = d.slide("Raman's inverse-square law of 1920 emerges from the model",
                kicker="Result · Raman's law", notes=f"""
        In 1920 C. V. Raman built a machine that bowed a violin and measured the pressure
        needed. He found that the least pressure rises as the inverse square of the bow's
        distance from the bridge: bow at half the distance and you must press four times as
        hard. We mapped clean and faulty tones over many bowing points and forces (squares are
        clean Helmholtz motion). Fitting a power law to the lower edge gives exponents of
        {n['p_sar']:.2f} for the sārangī string and {n['p_vln']:.2f} for the violin string,
        against Raman's −2. The diagram is now called a Schelleng diagram after the American who
        derived the law in 1973; Raman had found it by experiment fifty-three years earlier.""")
    asp = fig_size(FIG / "fig04_schelleng.png")
    fw = 8.45
    fh = (fw - 0.24) / asp + 0.24
    figure(s, FIG / "fig04_schelleng.png", LM, TOP, fw, fh,
           alt="Regimes of vibration against bowing point and bow force for the sarangi's "
               "first string and the violin's lowest string, with power-law fits to the edges "
               "of the Helmholtz region.", name="Schelleng figure")
    rx, rw = LM + fw + 0.3, CW - fw - 0.3
    sh = (fh - 0.24) / 3
    rstats = [(f"{n['p_sar']:.2f}".replace("-", "−"), "exponent from the model: sārangī first string",
               "red"),
              (f"{n['p_vln']:.2f}".replace("-", "−"), "exponent from the model: violin lowest string",
               "red"),
              ("−2", "Raman's experiment (1920); Schelleng's theory (1973)", "teal")]
    for i, (big, lab, colr) in enumerate(rstats):
        stat(s, rx, TOP + i * (sh + 0.12), rw, sh, big, lab, name=f"Exponent {i + 1}",
             color=colr, num_size=30, label_size=12)
    card(s, LM, TOP + fh + 0.25, CW, BOTTOM - TOP - fh - 0.25, name="Law band", fill="teak",
         shadow=False, paras=[
             {"runs": [{"text": "The law  ", "bold": True, "color": "gold"},
                       {"text": "least bow force for a clean tone ∝ β", "color": "white"},
                       {"text": "p", "color": "white", "italic": True, "sup": True},
                       {"text": ", where β is the distance of the bow from the bridge as a "
                                "fraction of the string. With p = −2, bowing at half the "
                                "distance needs four times the force.", "color": "white"}],
              "size": 15, "line": 1.05}], anchor="m", margin=(0.3, 0.08, 0.3, 0.08))

    # 13 --------------------------------------------------------------- body
    s = d.slide("A skin belly is not a wooden box", kicker="Result · the body", notes=f"""
        The sārangī's goat-skin belly has {n['skin_modes']} resonances below
        {n['skin_fmax'] / 1000:.0f} kilohertz, close to the {n['weyl']} that Weyl's law
        predicts. They are packed close together and die away in about
        {n['skin_t60']:.0f} thousandths of a second, so they overlap and the skin responds to
        all notes fairly evenly. A violin body has a few strong, separate resonances that ring
        longer and favour some notes over others. So a skin belly passes on what the string gives
        it without adding much character of its own. Be honest: the direction of the difference
        is physics, but the exact numbers rest on estimated damping, and the violin model is
        deliberately simple, with only fifteen resonances.""")
    asp = fig_size(FIG / "fig05_body_resonances.png")
    fh = 5.24
    fw = (fh - 0.24) * asp + 0.24
    figure(s, FIG / "fig05_body_resonances.png", LM, TOP, fw, fh,
           alt="Response of each instrument's body to a force at the bridge: six skin bellies "
               "and the violin's wooden body.", name="Body figure")
    rx, rw = LM + fw + 0.3, CW - fw - 0.3
    bstats = [(f"{n['skin_modes']}", f"resonances of the sārangī skin below "
                                     f"{n['skin_fmax'] / 1000:.0f} kHz (Weyl's law: {n['weyl']})"),
              (f"≈{n['skin_t60']:.0f} ms vs {n['vln_t60']:.0f} ms",
               "average decay time of a resonance: skin against wood"),
              (f"{n['skin_std'][0]:.0f}–{n['skin_std'][1]:.0f} vs {n['vln_std']:.0f} dB",
               "unevenness of the response: skin bellies against the violin body")]
    for i, (big, lab) in enumerate(bstats):
        stat(s, rx, TOP + i * 1.5, rw, 1.36, big, lab, name=f"Body fact {i + 1}",
             num_size=26, label_size=12)
    textbox(s, rx, TOP + 4.5, rw, 0.74, [
        {"text": "The direction is physics; the exact values rest on estimated damping, and "
                 "the violin body has only fifteen resonances.", "size": 12, "italic": True,
         "color": MUTED, "line": 1.05}], name="Body caveat", anchor="m")

    # 14 --------------------------------------------------------------- tarab
    s = d.slide(f"{n['n_tarab']} sympathetic strings leave a halo",
                kicker="Result · the sympathetic strings", notes=f"""
        We played the same note with the {n['n_tarab']} sympathetic strings free and with them
        damped. One second after the bow leaves the string, the sound is
        {n['halo_db']:.0f} decibels stronger with them free, and the note takes
        {n['t60_free']:.1f} seconds instead of {n['t60_damped']:.1f} to die away. Panel a shows
        the extra peaks at the tuned pitches. How loud and how long the halo is depends on two
        estimated values; the strength of the coupling was set so that the sympathetic sound is
        about {abs(n['symp_db']):.0f} decibels below the bowed string. What does not depend on any estimate is which
        pitches ring: only the notes the strings are tuned to. Play the two sound files.""")
    asp = fig_size(FIG / "fig09_tarab.png")
    fw = 11.2
    fh = (fw - 0.24) / asp + 0.24
    figure(s, FIG / "fig09_tarab.png", (W - fw) / 2, TOP - 0.05, fw, fh,
           alt="Effect of the sarangi's sympathetic strings: spectrum while bowing, level "
               "against time after the bow lifts, and gain in each octave band.",
           name="Tarab figure")
    yb = TOP - 0.05 + fh + 0.18
    sw = 3.55
    stat(s, LM, yb, sw, BOTTOM - yb, f"+{n['halo_db']:.0f} dB",
         "one second after the bow leaves the string, strings free against damped",
         name="Halo level", num_size=30, label_size=12)
    stat(s, LM + sw + 0.25, yb, sw, BOTTOM - yb,
         f"{n['t60_free']:.1f} s vs {n['t60_damped']:.1f} s",
         "time for the note to die away, free against damped", name="Halo decay",
         num_size=30, label_size=12)
    ax = LM + 2 * (sw + 0.25)
    card(s, ax, yb, CW - 2 * (sw + 0.25), BOTTOM - yb, name="Listen card")
    hh = BOTTOM - yb
    audio_slot(d, s, "sarangi_tarab_on.wav", ax + 0.25, yb + hh * 0.27 - 0.21, "Strings free")
    audio_slot(d, s, "sarangi_tarab_off.wav", ax + 0.25, yb + hh * 0.73 - 0.21, "Strings damped")

    # 15 --------------------------------------------------------------- glide
    s = d.slide("Gliding between notes in rāga Yaman", kicker="Result · mīṇḍ", notes=f"""
        Indian bowed playing is full of continuous glides between notes, called mīṇḍ. We played
        a short phrase in rāga Yaman as a single bow stroke, gliding between the notes. The
        spectrogram shows every overtone of the bowed string moving together, while the
        horizontal lines underneath are the sympathetic strings ringing at their own fixed
        pitches. The pitch produced follows the pitch asked for with a median error of
        {n['gam_median']:.1f} cents over {n['gam_n']} measurements; nine in ten are within
        {n['gam_p90']:.0f} cents. One simplification: the glide is made by changing the tension,
        whereas a player shortens the string with a finger.""")
    asp = fig_size(FIG / "fig10_gamaka.png")
    fh = 5.24
    fw = (fh - 0.24) * asp + 0.24
    figure(s, FIG / "fig10_gamaka.png", LM, TOP, fw, fh,
           alt="A phrase with glides on the sarangi: spectrogram with the sympathetic strings "
               "as horizontal lines, and the pitch asked for against the pitch produced.",
           name="Glide figure")
    rx, rw = LM + fw + 0.3, CW - fw - 0.3
    stat(s, rx, TOP, rw, 1.5, f"{n['gam_median']:.1f} cents",
         f"median pitch error over {n['gam_n']} measurements", name="Glide median", num_size=30)
    stat(s, rx, TOP + 1.65, rw, 1.5, "9 in 10", f"measurements within {n['gam_p90']:.0f} cents",
         name="Glide spread", num_size=30)
    card(s, rx, TOP + 3.3, rw, 1.94, name="Glide listen card", paras=[
        {"text": "Every overtone glides together; the sympathetic strings stay put as "
                 "horizontal lines.", "size": 13, "line": 1.05}], margin=(0.22, 0.14, 0.2, 0.1))
    audio_slot(d, s, "sarangi_gamaka_yaman.wav", rx + 0.22, TOP + 4.45, "Phrase in Yaman",
               label_w=rw - 0.85)

    # 16 --------------------------------------------------------------- all instruments
    s = d.slide("Every string of every instrument gave a proper bowed note",
                kicker="Result · seven instruments compared", notes=f"""
        One note was played on every string of every instrument. {n['n_helm']} of the
        {n['n_tones']} strings gave Helmholtz motion, and {n['n_single'] - 1} of the {n['n_single']}
        notes sound within {n['pitch_rest']:.0f} cents of their target pitch; the sārangī's
        first string is {n['pitch_worst']:.0f} cents flat because heavy bowing lowers the pitch
        slightly, a known effect. The spectra differ between instruments, but those differences
        depend on body values we had to estimate, so we do not claim a ranking of brightness.
        Play the demonstration file: the first string of each instrument in turn.""")
    asp = fig_size(FIG / "fig07_spectra.png")
    fh = 5.24
    fw = (fh - 0.24) * asp + 0.24
    figure(s, FIG / "fig07_spectra.png", LM, TOP, fw, fh,
           alt="Spectrum of the first string of each of the seven instruments while bowed.",
           name="Spectra figure")
    rx, rw = LM + fw + 0.3, CW - fw - 0.3
    stat(s, rx, TOP, rw, 1.45, f"{n['n_helm']} / {n['n_tones']}",
         "strings gave Helmholtz motion", name="Helmholtz count", color="teal", num_size=30)
    stat(s, rx, TOP + 1.6, rw, 1.45, f"{n['n_single'] - 1} / {n['n_single']}",
         f"notes within {n['pitch_rest']:.0f} cents of the target pitch; the sārangī's first "
         f"string is {n['pitch_worst']:.0f} cents flat under heavy bowing",
         name="Pitch count", color="teal", num_size=30, label_size=12)
    card(s, rx, TOP + 3.2, rw, 2.04, name="Comparison note", paras=[
        {"text": "Differences in brightness depend on estimated body values, so no ranking "
                 "is claimed.", "size": 13, "line": 1.05}], margin=(0.22, 0.14, 0.2, 0.1))
    audio_slot(d, s, "demo_all_instruments.wav", rx + 0.22, TOP + 4.4, "All seven, in turn")

    # 17 --------------------------------------------------------------- what did not work
    d.section("Conclusion")
    s = d.slide("What the model did not reproduce", kicker="Honest reporting", notes=f"""
        A report that claims everything worked is not believable, so here is what did not. The
        upper limit of bow force should fall as one over the bowing point, slope minus one; we
        got {n['q_sar']:.2f} and {n['q_vln']:.2f}, probably because our friction law is
        simplified. Theory says heavier strings need proportionally more force; the model shows
        no such trend, slope {n['z_slope']:.2f}, because in the model the bridge cannot move,
        and that part of the theory depends on it moving. We do not claim which instrument is
        brightest, and we have not tested whether the sounds resemble a real sārangī by ear.""")
    fails = [
        ("Upper limit of bow force",
         f"Theory: slope −1.   Model: {n['q_sar']:.2f} and {n['q_vln']:.2f}.",
         "Probable cause: the simplified friction law."),
        ("More force for heavier strings",
         f"Theory: slope 1.   Model: {n['z_slope']:.2f}, no trend.",
         "Cause: the bridge cannot move in the model."),
        ("Which instrument is brightest",
         "The model gives a ranking, but it rests on estimated body values.",
         "So no ranking is claimed."),
        ("Does it sound like a real sārangī?",
         "Not tested: needs listening and comparison with recordings.",
         "The natural next step."),
    ]
    hw = (CW - 0.3) / 2
    for i, (head, l1, l2) in enumerate(fails):
        x = LM + (i % 2) * (hw + 0.3)
        y = TOP + 0.05 + (i // 2) * 2.3
        card(s, x, y, hw, 2.05, name=f"Gap {i + 1}", paras=[
            {"text": head, "size": 19, "bold": True, "head": True, "after": 8},
            {"text": l1.replace("-", "−"), "size": 15, "after": 4, "line": 1.05},
            {"text": l2, "size": 14, "color": MUTED, "line": 1.05},
        ], margin=(1.0, 0.18, 0.3, 0.18), anchor="m")
        circle(s, x + 0.5, y + 1.025, 0.52, str(i + 1), name=f"Gap {i + 1} marker", fill="wood",
               size=16)
    textbox(s, LM, 6.32, CW, 0.5, [{"text": "We separated what the model shows from what we "
                                            "assumed, and report both.", "size": 16,
                                    "italic": True, "color": "red", "align": "c"}],
            name="Honesty line", anchor="m")

    # 18 --------------------------------------------------------------- limits and next steps
    s = d.slide("What would make the model stronger", kicker="Limitations and next steps", notes="""
        The main limitation is that no measurements were made on a real instrument: the strings
        and the skin come from publications, but several values are estimates. The bridge is
        fixed, so the body cannot act back on the string; that rules out the wolf note. The
        friction law depends only on sliding speed, the skin is treated as a uniform circle,
        and the lowest gut string is treated as a solid rod. The model makes three predictions
        that can be tested on a real sārangī with a microphone and a player, listed on the
        right. The single most useful measurement would be the response of a real sārangī's
        bridge to a known force.""")
    lw = 5.75
    card(s, LM, TOP, lw, BOTTOM - TOP, name="Limitations card", paras=[
        {"text": "Limitations", "size": 20, "bold": True, "head": True, "after": 10},
        *[{"text": b, "size": 15, "line": 1.06, "after": 10, "bullet": "red"} for b in (
            "No measurements on a real instrument; several values are estimates",
            "The bridge does not move, so the body cannot act back on the string (no wolf note)",
            "Friction depends only on sliding speed, not on the temperature of the rosin",
            "The skin is a uniform circle; a real belly is irregular and loaded by the bridge",
            "The lowest gut string is treated as a solid rod, so its stiffness is overestimated",
            "Glides are made by changing tension, not the length of the string")]],
         margin=(0.32, 0.25, 0.32, 0.2))
    rx = LM + lw + 0.4
    rw = CW - lw - 0.4
    textbox(s, rx, TOP, rw, 0.5, [{"text": "Three tests on a real sārangī", "size": 20,
                                   "bold": True, "head": True}], name="Tests heading", anchor="m")
    tests = [
        "Record a string plucked and then bowed: plucked, the high overtones should be several "
        "semitones sharp; bowed, exactly in tune.",
        "Watch where players bow each string: the heavier strings should be bowed further "
        "from the bridge.",
        "Repeat Raman's measurement of bowing pressure against bow position on a sārangī; it "
        "seems to have been made only on the violin family.",
    ]
    for i, txt in enumerate(tests):
        y = TOP + 0.75 + i * 1.5
        card(s, rx, y, rw, 1.32, name=f"Test {i + 1}", paras=[
            {"text": txt, "size": 14, "line": 1.06}], margin=(0.95, 0.12, 0.25, 0.12), anchor="m")
        circle(s, rx + 0.48, y + 0.66, 0.56, str(i + 1), name=f"Test {i + 1} marker", fill="teal",
               size=17)

    # 19 --------------------------------------------------------------- conclusion
    s = d.slide("What gives the sārangī its voice", kicker="Conclusion", dark=True, notes=f"""
        To conclude: the sound of the sārangī comes from three things. Very stiff gut strings
        that the bow forces into tune; a skin belly with hundreds of overlapping, quickly damped
        resonances that responds evenly; and {n['n_tarab']} sympathetic strings that leave a
        halo at the pitches of the rāga. Along the way the model reproduces the law of bowing
        pressure that Raman found in Calcutta in 1920. The instrument data come from published
        sources, we made no measurements, and every estimate is marked. The next step is to test
        these predictions on a real sārangī. Thank the audience and invite questions; if there
        is time, play the demonstration file.""")
    tk = [
        ("1", "The bow tunes the string",
         f"Plucked, the {n['partial']}th overtone is {n['plucked']} cents sharp; bowed, it is "
         "in tune. Thick gut works because it is bowed."),
        ("2", "The skin responds evenly",
         f"{n['skin_modes']} overlapping, quickly damped resonances, against the few strong "
         "ones of a wooden box."),
        ("3", "The tarab leave a halo",
         f"{n['n_tarab']} sympathetic strings prolong each note, only at the pitches they are "
         "tuned to."),
    ]
    for i, (num, head, body) in enumerate(tk):
        x = LM + i * (cw3 + 0.3)
        textbox(s, x, 1.75, cw3, 2.75, [
            {"text": num, "size": 44, "bold": True, "head": True, "color": "gold", "after": 2},
            {"text": head, "size": 20, "bold": True, "head": True, "color": "white", "after": 6},
            {"text": body, "size": 15, "color": ("parch", -0.1), "line": 1.1},
        ], name=f"Takeaway {num}")
    string_motif(s, LM + 0.1, W - LM - 0.1, 5.15, 0.36)
    textbox(s, LM, 5.85, 9.2, 1.0, [
        {"text": f"Raman's law of 1920 reappears in the model ({n['p_sar']:.2f} against −2). "
                 "The old instruments and the newer science meet, with predictions ready to "
                 "test on a real sārangī.".replace("(-", "(−"),
         "size": 15, "italic": True, "color": "gold", "line": 1.1}], name="Closing line",
        anchor="m")
    textbox(s, W - LM - 2.8, 6.0, 2.8, 0.7, [
        {"text": "Thank you", "size": 24, "bold": True, "head": True, "color": "white",
         "align": "r"},
        {"text": "Questions welcome", "size": 14, "color": ("parch", -0.1), "align": "r"}],
        name="Thanks", anchor="m")

    d.write_sections()
    return d


# ---------------------------------------------------------------- PowerPoint step
def powerpoint_running() -> bool:
    try:
        out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq POWERPNT.EXE"],
                             capture_output=True, text=True).stdout
    except OSError:
        return False
    return "POWERPNT.EXE" in out.upper()


def finish_with_powerpoint(path: Path, png_dir: Path | None) -> bool:
    """Embed the sound files (played by clicking their icon) and optionally
    export slide images. Returns False if PowerPoint is not available."""
    try:
        import pythoncom  # noqa: F401
        import win32com.client
    except ImportError:
        return False
    was_running = powerpoint_running()
    try:
        app = win32com.client.Dispatch("PowerPoint.Application")
    except Exception:  # noqa: BLE001
        return False
    pres = app.Presentations.Open(str(path), 0, 0, 0)   # read-write, titled, no window
    try:
        for idx, wav, x, y, size in AUDIO_EMBEDS:
            slide = pres.Slides(idx)
            shp = slide.Shapes.AddMediaObject2(str(wav), 0, -1, x * 72, y * 72, size * 72, size * 72)
            shp.Name = f"Sound {wav.stem}"
            shp.AlternativeText = f"Sound file {wav.name}: click to play"
            # play on clicking the icon, not on the next click of the slide show
            seq = slide.TimeLine.MainSequence
            for k in range(seq.Count, 0, -1):
                if seq.Item(k).Shape.Name == shp.Name:
                    seq.Item(k).Delete()
            trig = slide.TimeLine.InteractiveSequences.Add()
            trig.AddTriggerEffect(shp, 83, 4, shp)   # media play, on click of the shape
        pres.Save()
        if png_dir is not None:
            png_dir.mkdir(parents=True, exist_ok=True)
            for i in range(1, pres.Slides.Count + 1):
                pres.Slides(i).Export(str(png_dir / f"slide{i:02d}.png"), "PNG", 1600, 900)
    finally:
        pres.Close()
        if not was_running:
            app.Quit()
    return True


def main(argv):
    png_dir = None
    if "--png" in argv:
        png_dir = Path(argv[argv.index("--png") + 1]).resolve()
    numbers = load_numbers()
    deck = build(numbers)
    deck.prs.save(OUT)
    embedded = finish_with_powerpoint(OUT, png_dir)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(deck.prs.slides)} slides; "
          + ("sound files embedded" if embedded else "PowerPoint not available, sound files "
             "named on the slides but not embedded"))


if __name__ == "__main__":
    main(sys.argv[1:])
