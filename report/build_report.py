"""
build_report.py -- turn a Markdown source into a print-ready PDF and an
editable Word document.

    python report/build_report.py                 # builds the main report
    python report/build_report.py SOURCE.md NAME   # builds any other document

Nothing beyond the project's own requirements is needed: equations are
typeset with matplotlib's mathtext, the Word file is written with
python-docx, and the PDF is printed from a self-contained HTML page by a
headless Chrome or Edge, both of which are present on a normal Windows
machine.  If python-docx or a browser is missing the corresponding output
is skipped with a message and the other is still produced.

The Markdown dialect understood here is deliberately small -- headings,
paragraphs, bold / italic / code, links, pipe tables, bullet and numbered
lists, block quotes, fenced code, images with captions, display maths in
$$...$$ and inline maths in $...$ -- because the report uses nothing else.
"""

from __future__ import annotations

import base64
import html
import os
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from typing import Dict, List, Optional, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BUILD = os.path.join(HERE, "build")
BS = chr(92)                      # a backslash, spelt so no tool can eat it


# ==========================================================================
# inline TeX  ->  light markup (<i>, <sub>, <sup>)
# ==========================================================================
GREEK = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "kappa": "κ",
    "mu": "μ", "pi": "π", "rho": "ρ", "sigma": "σ", "phi": "φ",
    "omega": "ω", "theta": "θ", "lambda": "λ", "epsilon": "ε",
    "Delta": "Δ", "Omega": "Ω", "Sigma": "Σ",
}
SYMBOLS = {
    "times": "×", "cdot": "·", "approx": "≈", "propto": "∝", "sim": "~",
    "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥", "pm": "±", "to": "→",
    "Rightarrow": "⇒", "infty": "∞", "partial": "∂", "lfloor": "⌊",
    "rfloor": "⌋", "ldots": "…", "dots": "…", "neq": "≠", "ll": "≪",
    "gg": "≫", "quad": "  ", "qquad": "    ", "sum": "Σ", "equiv": "≡",
}
FUNCS = {"sin", "cos", "tan", "arcsin", "ln", "log", "max", "min", "exp"}
SPACES = {",": " ", ";": " ", ":": " ", "!": "", " ": " "}


class _Tex:
    """Tiny recursive-descent converter for the inline maths in the report."""

    def __init__(self, s: str) -> None:
        self.s = s
        self.i = 0

    def peek(self) -> str:
        return self.s[self.i] if self.i < len(self.s) else ""

    def group(self) -> str:
        """Parse one argument: a braced group or a single token."""
        if self.peek() == "{":
            self.i += 1
            out = self.sequence(stop="}")
            if self.peek() == "}":
                self.i += 1
            return out
        return self.token()

    def raw_group(self) -> str:
        """Return the raw text of a braced group without converting it."""
        if self.peek() != "{":
            return ""
        depth, j = 0, self.i
        while j < len(self.s):
            if self.s[j] == "{":
                depth += 1
            elif self.s[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        raw = self.s[self.i + 1:j]
        self.i = j + 1
        return raw

    def sequence(self, stop: str = "") -> str:
        out = []
        while self.i < len(self.s) and self.peek() != stop:
            out.append(self.token())
        return "".join(out)

    def token(self) -> str:
        c = self.peek()
        if not c:
            return ""
        if c == BS:
            self.i += 1
            if self.peek() in SPACES:
                ch = self.peek()
                self.i += 1
                return SPACES[ch]
            if self.peek() in "%_{}|&#$":
                ch = self.peek()
                self.i += 1
                return html.escape(ch)
            m = re.match(r"[A-Za-z]+", self.s[self.i:])
            name = m.group(0) if m else ""
            self.i += len(name)
            if name in ("text", "mathrm", "mathit", "operatorname"):
                return html.escape(self.raw_group())
            if name in ("tfrac", "dfrac", "frac"):
                a, b = self.group(), self.group()
                simple = lambda x: re.fullmatch(r"(<[^>]+>|[^\s+\-=<>])+", x)
                a2 = a if simple(a) else f"({a})"
                b2 = b if simple(b) else f"({b})"
                return f"{a2}/{b2}"
            if name == "sqrt":
                a = self.group()
                plain = re.sub(r"<[^>]+>", "", a)
                return f"√{a}" if len(plain) <= 1 else f"√({a})"
            if name in ("left", "right"):
                return ""
            if name in GREEK:
                return f"<i>{GREEK[name]}</i>"
            if name in SYMBOLS:
                return SYMBOLS[name]
            if name in FUNCS:
                return name
            return name
        if c in "^_":
            self.i += 1
            tag = "sup" if c == "^" else "sub"
            return f"<{tag}>{self.group()}</{tag}>"
        if c == "{":
            return self.group()
        self.i += 1
        if c.isalpha():
            return f"<i>{c}</i>"
        if c == "-":
            return "−"
        if c == "'":
            return "′"
        if c == "~":
            return " "
        return html.escape(c)


def tex_inline(tex: str) -> str:
    out = _Tex(tex.strip()).sequence()
    out = re.sub(r"</i><i>", "", out)          # merge adjacent italics
    out = re.sub(r"\s*([=≈∝≤≥~⇒→])\s*", r" \1 ", out)
    return out


# ==========================================================================
# display maths  ->  images
# ==========================================================================
def tex_to_mathtext(tex: str) -> str:
    """
    Rewrite the handful of LaTeX commands that mathtext handles differently.

    * display fractions: mathtext sets a plain frac in the small text style,
      so every frac becomes dfrac (and tfrac, which asks for the small style
      on purpose, becomes a plain frac);
    * text{...}: mathtext ignores ordinary spaces inside maths, so the spaces
      in a text group are made explicit;
    * le / ge are spelt leq / geq.
    """
    t = tex.strip()
    t = t.replace(BS + "tfrac", chr(1))
    t = t.replace(BS + "dfrac", BS + "frac").replace(BS + "frac", BS + "dfrac")
    t = t.replace(chr(1), BS + "frac")
    t = re.sub(re.escape(BS) + r"text\{([^{}]*)\}",
               lambda m: BS + "mathrm{" + m.group(1).replace(" ", BS + " ") + "}",
               t)
    t = re.sub(re.escape(BS) + r"le(?![a-z])", lambda m: BS + "leq", t)
    t = re.sub(re.escape(BS) + r"ge(?![a-z])", lambda m: BS + "geq", t)
    t = t.replace(BS + "!", "")
    return " ".join(t.split())


_math_cache: Dict[str, Tuple[str, str, float, float]] = {}


def render_math(tex: str, fontsize: float = 13.0) -> Tuple[str, str, float, float]:
    """Render display maths; returns (svg_path, png_path, width_in, height_in)."""
    if tex in _math_cache:
        return _math_cache[tex]
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    os.makedirs(os.path.join(BUILD, "math"), exist_ok=True)
    idx = len(_math_cache) + 1
    base = os.path.join(BUILD, "math", f"eq{idx:03d}")
    with plt.rc_context({"mathtext.fontset": "stix", "font.family": "STIXGeneral"}):
        fig = plt.figure(figsize=(0.1, 0.1))
        txt = fig.text(0, 0, "$" + tex_to_mathtext(tex) + "$", fontsize=fontsize)
        fig.canvas.draw()
        bb = txt.get_window_extent(fig.canvas.get_renderer())
        w_in, h_in = bb.width / fig.dpi + 0.08, bb.height / fig.dpi + 0.08
        fig.savefig(base + ".svg", bbox_inches="tight", pad_inches=0.04,
                    transparent=True)
        fig.savefig(base + ".png", dpi=300, bbox_inches="tight",
                    pad_inches=0.04, facecolor="white")
        plt.close(fig)
    _math_cache[tex] = (base + ".svg", base + ".png", w_in, h_in)
    return _math_cache[tex]


# ==========================================================================
# Markdown  ->  blocks
# ==========================================================================
def inline_md(text: str) -> str:
    """Inline Markdown -> markup using b, i, code, a, sub, sup."""
    stash: List[str] = []

    def keep(s: str) -> str:
        stash.append(s)
        return f"\x00{len(stash) - 1}\x00"

    text = re.sub(r"`([^`]+)`",
                  lambda m: keep("<code>" + html.escape(m.group(1)) + "</code>"),
                  text)
    text = re.sub(r"(?<![\\$])\$([^$\n]+?)\$",
                  lambda m: keep(tex_inline(m.group(1))), text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)",
                  lambda m: keep(f'<a href="{m.group(2)}">') + m.group(1) + keep("</a>"),
                  text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", text)
    text = re.sub(r"\x00(\d+)\x00", lambda m: stash[int(m.group(1))], text)
    return text


def parse_markdown(src: str) -> List[tuple]:
    lines = src.replace("\r\n", "\n").split("\n")
    blocks: List[tuple] = []
    i, n = 0, len(lines)

    def is_table_row(s: str) -> bool:
        return s.strip().startswith("|") and s.strip().endswith("|")

    while i < n:
        ln = lines[i]
        s = ln.strip()
        if not s:
            i += 1
            continue
        if s == "<!-- pagebreak -->":
            blocks.append(("pagebreak",))
            i += 1
            continue
        if s.startswith("<!--"):
            while i < n and "-->" not in lines[i]:
                i += 1
            i += 1
            continue
        if s.startswith("```"):
            j = i + 1
            buf = []
            while j < n and not lines[j].strip().startswith("```"):
                buf.append(lines[j])
                j += 1
            blocks.append(("code", "\n".join(buf)))
            i = j + 1
            continue
        if s.startswith("$$"):
            buf = [s[2:]]
            if s.endswith("$$") and len(s) > 4:
                buf = [s[2:-2]]
                i += 1
            else:
                i += 1
                while i < n and "$$" not in lines[i]:
                    buf.append(lines[i])
                    i += 1
                if i < n:
                    buf.append(lines[i].split("$$")[0])
                i += 1
            blocks.append(("math", " ".join(b.strip() for b in buf).strip()))
            continue
        m = re.match(r"^(#{1,5})\s+(.*)$", s)
        if m:
            blocks.append(("h", len(m.group(1)), m.group(2).strip()))
            i += 1
            continue
        if re.fullmatch(r"-{3,}|\*{3,}", s):
            blocks.append(("hr",))
            i += 1
            continue
        m = re.match(r"^!\[(.*?)\]\((.+?)\)\s*$", s)
        if m:
            blocks.append(("img", m.group(1), m.group(2)))
            i += 1
            continue
        if is_table_row(s) and i + 1 < n and re.match(
                r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            head = [c.strip() for c in s.strip("|").split("|")]
            j = i + 2
            rows = []
            while j < n and is_table_row(lines[j]):
                rows.append([c.strip() for c in
                             lines[j].strip().strip("|").split("|")])
                j += 1
            blocks.append(("table", head, rows))
            i = j
            continue
        if s.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            blocks.append(("quote", " ".join(buf)))
            continue
        m = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", ln)
        if m:
            ordered = m.group(2)[0].isdigit()
            items: List[str] = []
            while i < n:
                mm = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", lines[i])
                if mm:
                    items.append(mm.group(3))
                    i += 1
                elif lines[i].strip() and lines[i].startswith(("  ", "\t")):
                    items[-1] += " " + lines[i].strip()
                    i += 1
                else:
                    break
            blocks.append(("ol" if ordered else "ul", items))
            continue
        buf = [s]
        i += 1
        while i < n and lines[i].strip() and not re.match(
                r"^(#{1,5}\s|```|\$\$|>|!\[|\s*([-*]|\d+\.)\s|<!--)", lines[i]) \
                and not is_table_row(lines[i]):
            buf.append(lines[i].strip())
            i += 1
        blocks.append(("p", " ".join(buf)))
    return blocks


def slug(text: str) -> str:
    t = re.sub(r"<[^>]+>", "", text).lower()
    t = re.sub(r"[^\w\s-]", "", t, flags=re.UNICODE)
    return re.sub(r"\s+", "-", t.strip())


# ==========================================================================
# HTML / PDF
# ==========================================================================
CSS = """
@page { size: A4; margin: 24mm 22mm 24mm 26mm;
        @bottom-center { content: counter(page); font-family: 'Times New Roman', serif;
                         font-size: 10pt; color: #444; } }
@page :first { @bottom-center { content: ''; } }
* { box-sizing: border-box; }
body { font-family: 'Times New Roman', Times, serif; font-size: 12pt;
       line-height: 1.5; color: #111; margin: 0; }
h1, h2, h3, h4 { font-family: 'Times New Roman', Times, serif; color: #000;
                 line-height: 1.25; break-after: avoid; }
h1 { font-size: 20pt; margin: 0 0 10pt; }
h2 { font-size: 15.5pt; margin: 22pt 0 8pt; break-before: page; }
h2.nobreak { break-before: auto; }
h3 { font-size: 13pt; margin: 16pt 0 6pt; }
h4 { font-size: 12pt; margin: 12pt 0 4pt; font-style: italic; }
p { margin: 0 0 8pt; text-align: justify; hyphens: auto; }
ul, ol { margin: 0 0 8pt 0; padding-left: 22pt; }
li { margin-bottom: 3pt; text-align: justify; }
code { font-family: Consolas, 'Courier New', monospace; font-size: 10pt; }
pre { font-family: Consolas, 'Courier New', monospace; font-size: 8.6pt;
      line-height: 1.25; background: #f5f5f3; border: 0.5pt solid #ccc;
      padding: 6pt 8pt; white-space: pre; overflow: hidden; break-inside: avoid; }
table { border-collapse: collapse; margin: 6pt auto 12pt; font-size: 10.5pt;
        line-height: 1.3; break-inside: avoid; max-width: 100%; }
th, td { border: 0.6pt solid #666; padding: 3.5pt 6pt; vertical-align: top;
         text-align: left; }
th { background: #ececea; }
table.long { break-inside: auto; }
table.long tr { break-inside: avoid; }
table.long thead { display: table-header-group; }
blockquote { margin: 6pt 0 10pt 0; padding: 4pt 0 4pt 12pt;
             border-left: 2.5pt solid #888; }
blockquote p { margin: 0; }
figure { margin: 10pt 0 14pt; text-align: center; break-inside: avoid; }
figure img { max-width: 100%; max-height: 215mm; }
figcaption { font-size: 10.5pt; line-height: 1.3; margin-top: 4pt;
             text-align: center; }
div.eq { text-align: center; margin: 8pt 0 10pt; break-inside: avoid; }
div.eq img { max-width: 100%; }
hr { border: 0; border-top: 0.6pt solid #999; margin: 12pt 0; }
a { color: #1a4f9c; text-decoration: none; }
sub, sup { font-size: 0.72em; line-height: 0; }
.title-page { height: 245mm; display: flex; flex-direction: column;
              justify-content: space-between; text-align: center;
              break-after: page; }
.title-page h1 { font-size: 21pt; margin-top: 28mm; }
.title-page .sub { font-size: 14pt; margin-top: 8mm; }
.title-page table { margin: 0 auto; font-size: 12pt; border: 0; }
.title-page td { border: 0; padding: 5pt 8pt; text-align: left; }
.title-page td.blank { border-bottom: 0.6pt solid #000; min-width: 82mm; }
.title-page td.val { min-width: 82mm; }
.title-page td:first-child { vertical-align: top; }
.toc { break-after: page; }
.toc h2 { break-before: auto; }
.toc table { width: 100%; border: 0; font-size: 12pt; margin: 0; }
.toc td { border: 0; padding: 2.5pt 0; }
.toc td.pg { text-align: right; width: 14mm; }
.toc tr.l3 td:first-child { padding-left: 16pt; font-size: 11pt; }
.pagebreak { break-after: page; }
.mk { position: absolute; font-size: 1pt; color: transparent; }
"""


def img_data_uri(path: str) -> str:
    ext = os.path.splitext(path)[1].lower().lstrip(".")
    mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg",
            "svg": "image/svg+xml"}.get(ext, "application/octet-stream")
    with open(path, "rb") as fh:
        return f"data:{mime};base64," + base64.b64encode(fh.read()).decode()


def resolve(path: str, base_dir: str) -> str:
    return os.path.normpath(os.path.join(base_dir, path))


def title_fields(meta: Dict[str, str]) -> List[Tuple[str, List[str]]]:
    """Title-page fields from the front matter. Each entry of 'fields' is
    either a label, printed with a blank line to fill in by hand, or
    'label=value', with '; ' separating lines of the value."""
    out = []
    for entry in meta.get("fields", "").split("|"):
        if not entry.strip():
            continue
        k, _, v = entry.partition("=")
        out.append((k.strip(), [x.strip() for x in v.split(";") if x.strip()]))
    return out


def blocks_to_html(blocks: List[tuple], base_dir: str, meta: Dict[str, str],
                   toc_pages: Optional[Dict[str, int]] = None,
                   markers: bool = False) -> str:
    out: List[str] = []
    h_index = 0
    title = meta.get("title", "Report")
    headings = [(b[1], b[2]) for b in blocks if b[0] == "h" and b[1] in (2, 3)]

    if meta.get("title_page", "yes") == "yes":
        rows = "".join(
            f"<tr><td>{html.escape(k)}</td><td class='blank'>&nbsp;</td></tr>" if not v else
            f"<tr><td>{html.escape(k)}</td><td class='val'>"
            + "<br>".join(inline_md(x) for x in v) + "</td></tr>"
            for k, v in title_fields(meta)
        )
        out.append(
            "<section class='title-page'><div>"
            f"<h1>{inline_md(title)}</h1>"
            f"<div class='sub'>{inline_md(meta.get('subtitle', ''))}</div>"
            "</div>"
            f"<table>{rows}</table>"
            f"<div>{inline_md(meta.get('footer', ''))}</div></section>"
        )
    if meta.get("toc", "yes") == "yes":
        out.append("<section class='toc'><h2 class='nobreak'>Contents</h2><table>")
        for lvl, text in headings:
            pg = (toc_pages or {}).get(text, "")
            out.append(f"<tr class='l{lvl}'><td><a href='#{slug(text)}'>"
                       f"{inline_md(text)}</a></td><td class='pg'>{pg}</td></tr>")
        out.append("</table></section>")

    first_h2 = True
    for b in blocks:
        kind = b[0]
        if kind == "h":
            lvl, text = b[1], b[2]
            if lvl == 1:
                continue                    # the title page carries it
            cls = ""
            if lvl == 2 and first_h2:
                cls, first_h2 = " class='nobreak'", False
            mark = ""
            if lvl in (2, 3):
                h_index += 1
                if markers:
                    mark = f"<span class='mk'>QZH{h_index:03d}QZ</span>"
            out.append(f"<h{lvl} id='{slug(text)}'{cls}>{mark}"
                       f"{inline_md(text)}</h{lvl}>")
        elif kind == "p":
            out.append(f"<p>{inline_md(b[1])}</p>")
        elif kind in ("ul", "ol"):
            out.append(f"<{kind}>" + "".join(
                f"<li>{inline_md(x)}</li>" for x in b[1]) + f"</{kind}>")
        elif kind == "table":
            # a long table may run over a page boundary; a short one is
            # kept whole so that it is not split from its heading row
            long_cls = " class='long'" if len(b[2]) > 8 else ""
            out.append(f"<table{long_cls}><thead><tr>" + "".join(
                f"<th>{inline_md(c)}</th>" for c in b[1]) + "</tr></thead><tbody>")
            for row in b[2]:
                out.append("<tr>" + "".join(
                    f"<td>{inline_md(c)}</td>" for c in row) + "</tr>")
            out.append("</tbody></table>")
        elif kind == "code":
            out.append(f"<pre>{html.escape(b[1])}</pre>")
        elif kind == "quote":
            out.append(f"<blockquote><p>{inline_md(b[1])}</p></blockquote>")
        elif kind == "img":
            p = resolve(b[2], base_dir)
            out.append(f"<figure><img src='{img_data_uri(p)}' alt=''>"
                       f"<figcaption>{inline_md(b[1])}</figcaption></figure>")
        elif kind == "math":
            svg, _, w_in, _ = render_math(b[1])
            out.append(f"<div class='eq'><img src='{img_data_uri(svg)}' "
                       f"style='width:{w_in:.3f}in' alt=''></div>")
        elif kind == "hr":
            out.append("<hr>")
        elif kind == "pagebreak":
            out.append("<div class='pagebreak'></div>")
    return ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            f"<title>{html.escape(re.sub(r'<[^>]+>', '', title))}</title>"
            f"<style>{CSS}</style></head><body>" + "\n".join(out)
            + "</body></html>")


def find_browser() -> Optional[str]:
    cands = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    for c in cands:
        if os.path.exists(c):
            return c
    for name in ("google-chrome", "chromium", "chromium-browser", "msedge"):
        p = shutil.which(name)
        if p:
            return p
    return None


def html_to_pdf(html_path: str, pdf_path: str) -> bool:
    exe = find_browser()
    if not exe:
        print("  no Chrome or Edge found -- PDF skipped")
        return False
    url = "file:///" + html_path.replace(os.sep, "/").replace(" ", "%20")
    profile = os.path.join(BUILD, "_browser_profile")
    cmd = [exe, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
           f"--user-data-dir={profile}", "--no-first-run",
           f"--print-to-pdf={pdf_path}", url]
    try:
        subprocess.run(cmd, check=False, timeout=180,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as exc:                      # pragma: no cover
        print(f"  browser failed: {exc}")
        return False
    return os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 1000


def heading_pages(pdf_path: str, blocks: List[tuple]) -> Dict[str, int]:
    """
    Page number of every level-2/3 heading, read back from a first-pass PDF
    in which each heading carries an invisible unique marker.  Searching for
    the heading text itself is not reliable, because the same words also
    appear in the contents table and in cross-references.
    """
    try:
        import fitz                                 # PyMuPDF
    except Exception:
        return {}
    doc = fitz.open(pdf_path)
    where: Dict[str, int] = {}
    for pno in range(doc.page_count):
        for m in re.finditer(r"QZH(\d{3})QZ", doc[pno].get_text()):
            where.setdefault(m.group(1), pno + 1)
    doc.close()
    pages: Dict[str, int] = {}
    k = 0
    for b in blocks:
        if b[0] == "h" and b[1] in (2, 3):
            k += 1
            if f"{k:03d}" in where:
                pages[b[2]] = where[f"{k:03d}"]
    return pages


# ==========================================================================
# Word
# ==========================================================================
class _Runs(HTMLParser):
    """Turn the light inline markup into python-docx runs."""

    def __init__(self, paragraph, base_size=None):
        super().__init__(convert_charrefs=True)
        self.p = paragraph
        self.state = {"b": 0, "i": 0, "code": 0, "sub": 0, "sup": 0, "a": 0}
        self.base_size = base_size

    def handle_starttag(self, tag, attrs):
        if tag in self.state:
            self.state[tag] += 1

    def handle_endtag(self, tag):
        if tag in self.state and self.state[tag]:
            self.state[tag] -= 1

    def handle_data(self, data):
        if not data:
            return
        from docx.shared import Pt, RGBColor
        r = self.p.add_run(data)
        r.bold = bool(self.state["b"]) or None
        r.italic = bool(self.state["i"]) or None
        if self.state["sub"]:
            r.font.subscript = True
        if self.state["sup"]:
            r.font.superscript = True
        if self.state["code"]:
            r.font.name = "Consolas"
            r.font.size = Pt(10)
        elif self.base_size:
            r.font.size = self.base_size
        if self.state["a"]:
            r.font.color.rgb = RGBColor(0x1A, 0x4F, 0x9C)


def add_inline(paragraph, text: str, base_size=None) -> None:
    parser = _Runs(paragraph, base_size)
    parser.feed(inline_md(text))
    parser.close()


def blocks_to_docx(blocks: List[tuple], base_dir: str, meta: Dict[str, str],
                   out_path: str) -> bool:
    try:
        import docx
        from docx.enum.table import WD_TABLE_ALIGNMENT
        from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
        from docx.shared import Cm, Inches, Pt
    except Exception:
        print("  python-docx not installed -- Word file skipped")
        return False

    d = docx.Document()
    sec = d.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin, sec.right_margin = Cm(3.0), Cm(2.5)
    sec.top_margin, sec.bottom_margin = Cm(2.5), Cm(2.5)
    usable = sec.page_width - sec.left_margin - sec.right_margin

    st = d.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    st.paragraph_format.line_spacing = 1.5
    st.paragraph_format.space_after = Pt(6)
    for lvl, size in ((1, 16), (2, 13.5), (3, 12)):
        hs = d.styles[f"Heading {lvl}"]
        hs.font.name = "Times New Roman"
        hs.font.size = Pt(size)
        hs.font.bold = True
        hs.font.italic = (lvl == 3)
        hs.font.color.rgb = None
        hs.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        hs.paragraph_format.space_before = Pt(14 if lvl == 1 else 10)
        hs.paragraph_format.space_after = Pt(6)
        hs.paragraph_format.keep_with_next = True

    def field(paragraph, instr: str) -> None:
        r = paragraph.add_run()
        for typ, text in (("begin", None), (None, instr), ("separate", None),
                          (None, "Update this field in Word (right-click, "
                                 "Update Field)"), ("end", None)):
            if typ:
                el = OxmlElement("w:fldChar")
                el.set(qn("w:fldCharType"), typ)
                r._r.append(el)
            elif text == instr:
                el = OxmlElement("w:instrText")
                el.set(qn("xml:space"), "preserve")
                el.text = instr
                r._r.append(el)
            else:
                el = OxmlElement("w:t")
                el.text = text
                r._r.append(el)

    # page number in the footer
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run()
    for typ in ("begin", None, "end"):
        if typ:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), typ)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = "PAGE"
        r._r.append(el)

    # ask Word to refresh the contents table when the file is opened
    upd = OxmlElement("w:updateFields")
    upd.set(qn("w:val"), "true")
    d.settings.element.append(upd)

    if meta.get("title_page", "yes") == "yes":
        for _ in range(4):
            d.add_paragraph()
        p = d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_inline(p, "**" + meta.get("title", "") + "**", Pt(20))
        p = d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_inline(p, meta.get("subtitle", ""), Pt(14))
        for _ in range(5):
            d.add_paragraph()
        for k, v in title_fields(meta):
            p = d.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if not v:
                p.add_run(f"{k}:  ____________________________________")
                continue
            p.add_run(f"{k}:  ")
            for i, line in enumerate(v):
                if i:
                    p.add_run().add_break()
                add_inline(p, line)
        for _ in range(3):
            d.add_paragraph()
        p = d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_inline(p, meta.get("footer", ""))
        p.add_run().add_break(WD_BREAK.PAGE)

    if meta.get("toc", "yes") == "yes":
        d.add_heading("Contents", level=1)
        field(d.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u')
        d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    first_h2 = True
    for b in blocks:
        kind = b[0]
        if kind == "h":
            lvl, text = b[1], b[2]
            if lvl == 1:
                continue
            if lvl == 2 and not first_h2:
                d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            if lvl == 2:
                first_h2 = False
            h = d.add_heading(level=min(lvl - 1, 3))
            add_inline(h, text)
        elif kind == "p":
            p = d.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_inline(p, b[1])
        elif kind in ("ul", "ol"):
            for item in b[1]:
                p = d.add_paragraph(
                    style="List Number" if kind == "ol" else "List Bullet")
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.line_spacing = 1.3
                add_inline(p, item)
        elif kind == "table":
            head, rows = b[1], b[2]
            t = d.add_table(rows=1, cols=len(head))
            t.style = "Table Grid"
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for c, text in zip(t.rows[0].cells, head):
                c.paragraphs[0].paragraph_format.line_spacing = 1.0
                add_inline(c.paragraphs[0], "**" + text + "**" if text else "",
                           Pt(10))
            for row in rows:
                cells = t.add_row().cells
                for c, text in zip(cells, row + [""] * (len(head) - len(row))):
                    c.paragraphs[0].paragraph_format.line_spacing = 1.0
                    c.paragraphs[0].paragraph_format.space_after = Pt(2)
                    add_inline(c.paragraphs[0], text, Pt(10))
            d.add_paragraph()
        elif kind == "code":
            p = d.add_paragraph()
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(b[1])
            r.font.name = "Consolas"
            r.font.size = Pt(8)
        elif kind == "quote":
            p = d.add_paragraph()
            p.paragraph_format.left_indent = Cm(1.0)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_inline(p, b[1])
        elif kind == "img":
            path = resolve(b[2], base_dir)
            p = d.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            p.add_run().add_picture(path, width=usable)
            c = d.add_paragraph()
            c.alignment = WD_ALIGN_PARAGRAPH.CENTER
            c.paragraph_format.line_spacing = 1.15
            add_inline(c, b[1], Pt(10.5))
        elif kind == "math":
            _, png, w_in, _ = render_math(b[1])
            p = d.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            width = min(Inches(w_in), usable)
            p.add_run().add_picture(png, width=width)
        elif kind == "pagebreak":
            d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    d.save(out_path)
    return True


# ==========================================================================
# front matter and driver
# ==========================================================================
def split_front_matter(src: str) -> Tuple[Dict[str, str], str]:
    meta: Dict[str, str] = {}
    if src.startswith("---\n"):
        end = src.index("\n---\n", 4)
        for line in src[4:end].split("\n"):
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        src = src[end + 5:]
    return meta, src


def build(md_path: str, out_name: str) -> None:
    os.makedirs(BUILD, exist_ok=True)
    with open(md_path, "r", encoding="utf-8") as fh:
        meta, body = split_front_matter(fh.read())
    base_dir = os.path.dirname(os.path.abspath(md_path))
    blocks = parse_markdown(body)
    if "title" not in meta:
        for b in blocks:
            if b[0] == "h" and b[1] == 1:
                meta["title"] = b[2]
                break
    n_fig = sum(1 for b in blocks if b[0] == "img")
    n_eq = sum(1 for b in blocks if b[0] == "math")
    n_tab = sum(1 for b in blocks if b[0] == "table")
    print(f"{os.path.basename(md_path)}: {len(blocks)} blocks, {n_fig} figures, "
          f"{n_eq} display equations, {n_tab} tables")

    out_dir = os.path.dirname(os.path.abspath(md_path))
    html_path = os.path.join(BUILD, out_name + ".html")
    pdf_path = os.path.join(out_dir, out_name + ".pdf")
    docx_path = os.path.join(out_dir, out_name + ".docx")

    want_toc = meta.get("toc", "yes") == "yes"
    with open(html_path, "w", encoding="utf-8") as fh:
        fh.write(blocks_to_html(blocks, base_dir, meta, markers=want_toc))
    if html_to_pdf(html_path, pdf_path):
        if meta.get("toc", "yes") == "yes":
            pages = heading_pages(pdf_path, blocks)
            if pages:                    # second pass, now with page numbers
                with open(html_path, "w", encoding="utf-8") as fh:
                    fh.write(blocks_to_html(blocks, base_dir, meta, pages))
                html_to_pdf(html_path, pdf_path)
        try:
            import fitz
            n_pages = fitz.open(pdf_path).page_count
        except Exception:
            n_pages = "?"
        print(f"  wrote {pdf_path}  ({n_pages} pages)")
    if blocks_to_docx(blocks, base_dir, meta, docx_path):
        print(f"  wrote {docx_path}")


def assemble() -> str:
    """
    Join report/sections/*.md, in file-name order, into report/REPORT.md.

    The report is kept as one file per chapter so that a chapter can be
    revised without touching the others; REPORT.md is the assembled result
    and should not be edited by hand.
    """
    sec_dir = os.path.join(HERE, "sections")
    target = os.path.join(HERE, "REPORT.md")
    if not os.path.isdir(sec_dir):
        return target
    names = sorted(n for n in os.listdir(sec_dir) if n.endswith(".md"))
    chunks = []
    for n in names:
        with open(os.path.join(sec_dir, n), "r", encoding="utf-8") as fh:
            chunks.append(fh.read().strip())
    joined = chr(10) + chr(10)
    with open(target, "w", encoding="utf-8") as fh:
        fh.write(joined.join(chunks) + chr(10))
    print(f"assembled {len(names)} sections into {target}")
    return target


if __name__ == "__main__":
    if len(sys.argv) >= 3:
        build(sys.argv[1], sys.argv[2])
    else:
        build(assemble(), "IKS_Project_Report")
