#!/usr/bin/env python3
"""Build the standalone HTML manual and the consolidated PDF manual from the Markdown sources.

    python3 tools/build_manual.py [--html-only] [--mermaid-js PATH] [--keep-temp]

The Markdown files are the editable source of truth. This script only reads them, except for two
things it generates from them inside the manual folder: the rendered diagrams (one SVG file per
Mermaid block, in 02_System_Architecture/Architecture_Diagrams/) and the diagram-index block of
that folder's README.md.

Outputs, in output/:
  Agentic_IIoT_Robot_Cell_Manual.html  a single file: navigation, search, expandable details,
                                       diagrams as inline SVG, screenshots embedded
  Agentic_IIoT_Robot_Cell_Manual.pdf   cover, project information, contents and list of figures
                                       with page numbers, numbered chapters and sections, running
                                       headers and page numbers, figure captions, bookmarks

Needs the Python packages markdown-it-py, Pygments and PyMuPDF (pymupdf; not needed with
--html-only), and Node.js 18+ with Playwright (Chromium) and Mermaid 11, found as for
tools/mmd_check.js (--mermaid-js, $MERMAID_JS or node_modules).
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import html
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_manual import CFG, ROOT, md_files, slugify  # noqa: E402  same files and anchors as the checker

from markdown_it import MarkdownIt  # noqa: E402
from markdown_it.renderer import RendererHTML  # noqa: E402
from pygments import highlight  # noqa: E402
from pygments.formatters import HtmlFormatter  # noqa: E402
from pygments.lexers import get_lexer_by_name  # noqa: E402
from pygments.util import ClassNotFound  # noqa: E402

TITLE = "Agentic IIoT Robot Cell"
SUBTITLE = "System Manual, Agent Documentation, Source Code Reference and Operational Handbook"
RUNNING_TITLE = "Agentic IIoT Robot Cell \u2014 System Manual"
OUT_DIR = ROOT / "output"
OUT_STEM = "Agentic_IIoT_Robot_Cell_Manual"
DIAGRAM_DIR = ROOT / "02_System_Architecture" / "Architecture_Diagrams"
ANNEXES = [("A", ROOT / "output" / "command_verification.md")]
VERIFY_JSON = ROOT / "output" / "command_verification.json"
LANDSCAPE_DOCS = ("04_Source_Code_Reference/Function_Reference/",)    # whole page set landscape in the PDF
COLLAPSIBLE_DOCS = ("04_Source_Code_Reference/Function_Reference/",)  # one <details> per source file (HTML)
SVG_NAME = re.compile(r"^\d\d-.+-\d\d\.svg$")

# Space for a diagram, in CSS px (96 dpi): A4 with 16 mm side margins, 20 mm top and 18 mm bottom,
# less room for the caption.
PORTRAIT_BOX = (670, 850)
LANDSCAPE_BOX = (995, 590)
LONG_CODE_LINES = 60  # longer code blocks are collapsed in the HTML

BADGES = {
    "IMPLEMENTED": "ok", "VERIFIED": "ok", "VERIFIED FIX": "ok",
    "TESTED-SIM": "sim",
    "NEEDS-HW-VALIDATION": "hw", "NEEDS-HW": "hw", "PHYSICAL-HW": "hw",
    "PARTIAL": "partial", "SUGGESTION": "partial",
    "PROPOSED": "proposed",
    "BLOCKED": "blocked",
    "UNTESTED": "untested", "WINDOWS-UNTESTED": "untested",
    "FROM-DOCS": "docs", "FROM-CONFIG": "docs",
}
CAPTION = re.compile(r"^\*Figure:\s*(?P<text>.+?)\*\s*$", re.S)
MD_LINK = re.compile(r"\]\(([^)#\s]+\.md)(?:#[^)\s]*)?\)")

notes: list[str] = []


def note(msg: str) -> None:
    notes.append(msg)


def ident(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def esc(s: str) -> str:
    return html.escape(s, quote=True)


# ---------------------------------------------------------------------------
# document model
# ---------------------------------------------------------------------------


@dataclass(eq=False)
class Heading:
    level: int
    md: str          # inline Markdown of the heading
    text: str        # plain text
    anchor: str      # GitHub anchor within its file
    hid: str         # id in the combined document


@dataclass(eq=False)
class Figure:
    kind: str                      # "diagram" or "screenshot"
    doc: "Doc"
    heading: Heading | None        # nearest heading above it
    line: int                      # line of the ```mermaid fence or of the image
    source: str = ""               # Mermaid code
    src: str = ""                  # image path, relative to the page
    alt: str = ""
    caption_tokens: list | None = None
    caption_md: str = ""
    number: str = ""
    fid: str = ""
    svg: dict | None = None        # rendered diagram from mmd_check.js
    svg_file: str = ""             # exported file name
    landscape: bool = False


@dataclass(eq=False)
class Doc:
    path: Path
    rel: str
    chapter: str                   # "00" for the README, "01".."13", "A" for an annex
    did: str = ""
    tokens: list = field(default_factory=list)
    title: Heading | None = None
    number: str = ""
    group: "Group | None" = None
    headings: list[Heading] = field(default_factory=list)
    figures: list[Figure] = field(default_factory=list)
    anchors: set = field(default_factory=set)
    landscape: bool = False
    collapsible: bool = False
    pdf_title: str = ""

    @property
    def label(self) -> str:
        return self.title.text if self.title else self.path.stem


@dataclass(eq=False)
class Group:
    gid: str
    number: str
    title: str
    folder: Path
    docs: list[Doc] = field(default_factory=list)

    @property
    def label(self) -> str:
        return f"{self.number} {self.title}"


@dataclass(eq=False)
class Chapter:
    num: str                       # "01" … "13"
    title: str
    items: list = field(default_factory=list)   # Doc or Group, in order

    @property
    def cid(self) -> str:
        return f"ch-{self.num}"

    @property
    def display(self) -> str:
        return str(int(self.num))

    @property
    def label(self) -> str:
        return f"{self.display} {self.title}"


# ---------------------------------------------------------------------------
# Markdown parsing
# ---------------------------------------------------------------------------


def plain(children) -> str:
    out = []
    for t in children or []:
        if t.type in ("text", "code_inline"):
            out.append(t.content)
        elif t.type in ("softbreak", "hardbreak"):
            out.append(" ")
        elif t.type == "image":
            out.append(t.content)
        elif t.type == "html_inline" and re.match(r"<br\s*/?>", t.content, re.I):
            out.append(" ")
    return re.sub(r"\s+", " ", "".join(out)).strip()


class Renderer(RendererHTML):
    """HTML renderer: anchors that match GitHub's, figures with captions, badges, links resolved
    inside the combined document, embedded images, highlighted code."""

    # -- infrastructure ----------------------------------------------------
    def render(self, tokens, options, env):
        out = []
        for i, tok in enumerate(tokens):
            if tok.meta.get("skip"):
                continue
            if tok.type == "inline":
                if tok.children:
                    out.append(self.renderInline(tok.children, options, env))
            elif tok.type in self.rules:
                out.append(self.rules[tok.type](tokens, i, options, env))
            else:
                out.append(self.renderToken(tokens, i, options, env))
        return "".join(out)

    def renderInline(self, tokens, options, env):
        out = []
        drop = env.setdefault("drop", set())
        for i, tok in enumerate(tokens):
            if tok.meta.get("skip") or id(tok) in drop:
                continue
            rule = self.rules.get(tok.type)
            out.append(rule(tokens, i, options, env) if rule else self.renderToken(tokens, i, options, env))
        return "".join(out)

    # -- blocks --------------------------------------------------------------
    def heading_open(self, tokens, idx, options, env):
        h: Heading = tokens[idx].meta["heading"]
        doc: Doc = env["doc"]
        mode = env["mode"]
        inner = self.renderInline(tokens[idx + 1].children, options, env)
        level = min(6, h.level + (2 if doc.group else 1))
        link = f'<a class="hlink" href="#{h.hid}" aria-label="Link to this section">#</a>' if mode == "html" else ""
        if h is doc.title:
            if mode == "pdf" and doc.pdf_title:
                inner = esc(doc.pdf_title)
            m = re.match(r"^(\d+(?:\.\d+)+)\s+", inner)
            if m:
                inner = f'<span class="secno">{m.group(1)}</span>{inner[m.end():]}'
            return f'<h{level} id="{h.hid}" class="doc-title">{inner}{link}</h{level}>\n<!--after-title-->\n'
        prefix = ""
        if mode == "pdf" and idx + 3 < len(tokens):
            fig = tokens[idx + 3].meta.get("figure")
            if fig is not None and fig.landscape:  # keep the heading on the figure's landscape page
                env["lblock"] = True
                prefix = '<div class="lblock">'
        if env["collapsible"] and h.level == 2:
            if env.get("fr_open"):
                prefix = "</div></details>\n"
                env["fr_open"] = False
            if h.md.startswith("`"):
                env["fr_open"] = True
                return (prefix + f'<details class="fr"><summary><h{level} id="{h.hid}" class="l2">{inner}{link}'
                        f'</h{level}></summary><div class="fr-body">\n')
        return prefix + f'<h{level} id="{h.hid}" class="l{h.level}">{inner}{link}</h{level}>\n'

    def fence(self, tokens, idx, options, env):
        tok = tokens[idx]
        fig = tok.meta.get("figure")
        if fig is not None:
            return figure_html(fig, env["mode"]) + ("</div>\n" if env.pop("lblock", False) else "")
        info = tok.info.strip().split()
        return code_html(tok.content, info[0] if info else "", env["mode"])

    def code_block(self, tokens, idx, options, env):
        return code_html(tokens[idx].content, "", env["mode"])

    def paragraph_open(self, tokens, idx, options, env):
        fig = tokens[idx].meta.get("figure")
        if fig is not None:
            return figure_html(fig, env["mode"]) + ("</div>\n" if env.pop("lblock", False) else "")
        return self.renderToken(tokens, idx, options, env)

    def table_open(self, tokens, idx, options, env):
        cols = 0
        for tok in tokens[idx + 1:]:
            if tok.type == "th_open":
                cols += 1
            elif tok.type == "tr_close":
                break
        return f'<div class="table-wrap"><table class="cols-{cols}">\n'

    def table_close(self, tokens, idx, options, env):
        return "</table></div>\n"

    # -- inline --------------------------------------------------------------
    def code_inline(self, tokens, idx, options, env):
        content = tokens[idx].content
        kind = BADGES.get(content)
        if kind:
            return f'<span class="badge b-{kind}">{esc(content)}</span>'
        return f"<code>{esc(content)}</code>"

    def link_open(self, tokens, idx, options, env):
        tok = tokens[idx]
        href, external = resolve_href(tok.attrGet("href") or "", env)
        if href is None:  # not part of the manual: keep the text, drop the link
            depth = 0
            for later in tokens[idx + 1:]:
                if later.type == "link_open":
                    depth += 1
                elif later.type == "link_close":
                    if depth == 0:
                        env["drop"].add(id(later))
                        break
                    depth -= 1
            return ""
        attrs = f' href="{esc(href)}"'
        if external and env["mode"] == "html":
            attrs += ' target="_blank" rel="noopener"'
        return f"<a{attrs}>"

    def image(self, tokens, idx, options, env):
        tok = tokens[idx]
        return img_html(env["doc"], tok.attrGet("src") or "", tok.content, env["mode"])


MD = MarkdownIt("commonmark", {"html": True, "typographer": False}, renderer_cls=Renderer).enable(
    ["table", "strikethrough"])


def attach_caption(tokens, j: int, fig: Figure) -> None:
    if not (j + 2 < len(tokens) and tokens[j].type == "paragraph_open" and tokens[j + 1].type == "inline"):
        note(f"{fig.doc.rel}:{fig.line} figure without a '*Figure: …*' caption")
        return
    inline = tokens[j + 1]
    m = CAPTION.match(inline.content)
    kids = inline.children or []
    if not (m and kids and kids[0].type == "em_open" and kids[-1].type == "em_close"
            and sum(1 for k in kids if k.type == "em_open") == 1):
        note(f"{fig.doc.rel}:{fig.line} figure without a '*Figure: …*' caption")
        return
    inner = list(kids[1:-1])
    if inner and inner[0].type == "text":
        inner[0] = inner[0].copy(content=re.sub(r"^Figure:\s*", "", inner[0].content))
    fig.caption_tokens = inner
    fig.caption_md = m.group("text").strip()
    for k in (j, j + 1, j + 2):
        tokens[k].meta["skip"] = True


def parse_doc(doc: Doc) -> None:
    tokens = MD.parse(doc.path.read_text(encoding="utf-8"))
    doc.tokens, doc.headings, doc.figures, doc.title = tokens, [], [], None
    seen: dict[str, int] = defaultdict(int)
    current = None
    for i, tok in enumerate(tokens):
        if tok.type == "heading_open":
            inline = tokens[i + 1]
            base = slugify(inline.content)
            n = seen[base]
            seen[base] += 1
            anchor = base if n == 0 else f"{base}-{n}"
            h = Heading(int(tok.tag[1]), inline.content, plain(inline.children), anchor, f"{doc.did}--{anchor}")
            tok.meta["heading"] = h
            inline.meta["skip"] = True
            tokens[i + 2].meta["skip"] = True
            doc.headings.append(h)
            if h.level == 1 and doc.title is None:
                doc.title = h
            current = h
        elif tok.type == "fence" and tok.info.strip() == "mermaid":
            fig = Figure("diagram", doc, current, tok.map[0] + 1, source=tok.content)
            tok.meta["figure"] = fig
            attach_caption(tokens, i + 1, fig)
            doc.figures.append(fig)
        elif (tok.type == "paragraph_open" and i + 2 < len(tokens) and tokens[i + 1].type == "inline"
              and [c.type for c in tokens[i + 1].children or [] if not (c.type == "text" and not c.content.strip())]
              == ["image"]):
            img = next(c for c in tokens[i + 1].children if c.type == "image")
            fig = Figure("screenshot", doc, current, tok.map[0] + 1, src=img.attrGet("src") or "", alt=img.content)
            tok.meta["figure"] = fig
            tokens[i + 1].meta["skip"] = True
            tokens[i + 2].meta["skip"] = True
            attach_caption(tokens, i + 3, fig)
            doc.figures.append(fig)
        elif tok.type == "html_block" and re.fullmatch(r"\s*<!--.*?-->\s*", tok.content, re.S):
            tok.meta["skip"] = True
    doc.anchors = {h.anchor for h in doc.headings}
    if doc.title is None:
        note(f"{doc.rel}: no '# ' title")
    m = re.match(r"^(\d+(?:\.\d+)+)\s+", doc.title.text if doc.title else "")
    doc.number = m.group(1) if m else ""


# ---------------------------------------------------------------------------
# collecting and ordering the documents
# ---------------------------------------------------------------------------


@dataclass
class Manual:
    readme: Doc
    chapters: list[Chapter]
    annexes: list[Doc]
    docs: list[Doc]                       # every document, in reading order
    by_path: dict[Path, Doc]
    groups: dict[Path, Group]
    figures: list[Figure]


def read_contents() -> tuple[list[tuple[str, str]], list[Path]]:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    part = text.split("\n## Contents", 1)[1].split("\n## ", 1)[0]
    chapters, listed = [], []
    for line in part.splitlines():
        m = re.match(r"^\|\s*(\d\d)\s+([^|]+?)\s*\|(.*)\|\s*$", line)
        if not m:
            continue
        chapters.append((m.group(1), m.group(2)))
        for target in MD_LINK.findall(m.group(3)):
            p = (ROOT / target).resolve()
            if p not in listed:
                listed.append(p)
    return chapters, listed


def link_positions(files: list[Path]) -> dict[Path, int]:
    pos: dict[Path, int] = {}
    for f in files:
        for target in MD_LINK.findall(f.read_text(encoding="utf-8")):
            pos.setdefault((f.parent / target).resolve(), len(pos))
    return pos


def collect() -> Manual:
    chapter_rows, listed = read_contents()
    by_chapter: dict[str, list[Path]] = defaultdict(list)
    for p in md_files():
        top = p.relative_to(ROOT).parts[0]
        by_chapter[top[:2] if re.match(r"\d\d_", top) else "00"].append(p.resolve())

    def make(path: Path, chapter: str) -> Doc:
        rel = path.relative_to(ROOT).as_posix()
        d = Doc(path, rel, chapter)
        d.landscape = rel.startswith(LANDSCAPE_DOCS)
        d.collapsible = rel.startswith(COLLAPSIBLE_DOCS)
        return d

    readme = make((ROOT / "README.md").resolve(), "00")
    readme.pdf_title = "About this manual"
    docs = [readme]
    chapters = []
    for num, title in chapter_rows:
        files = [p for p in listed if p in by_chapter[num]]
        pos = link_positions(files)
        rest = sorted((p for p in by_chapter[num] if p not in files), key=lambda p: (pos.get(p, 10 ** 6), str(p)))
        ch = Chapter(num, title)
        chapters.append(ch)
        for p in files + rest:
            docs.append(make(p, num))
    annexes = []
    for letter, path in ANNEXES:
        if path.exists():
            d = make(path.resolve(), letter)
            annexes.append(d)
            docs.append(d)
        else:
            note(f"annex {letter} ({path.relative_to(ROOT)}) not found; run tools/verify_commands.py")
    placed = {d.path for d in docs}
    for p in md_files():
        if p.resolve() not in placed:
            note(f"{p.relative_to(ROOT)} is in no chapter of the README's Contents table and is not in the build")

    used: set[str] = set()
    for d in docs:
        did = f"d{d.chapter.lower()}-{ident(d.path.stem)}"
        if did in used:
            did = f"d{d.chapter.lower()}-{ident(d.path.parent.name)}-{ident(d.path.stem)}"
        used.add(did)
        d.did = did
        parse_doc(d)

    # chapters, and groups for sub-folders whose pages carry no section number of their own
    by_num = {c.num: c for c in chapters}
    groups: dict[Path, Group] = {}
    for d in docs:
        ch = by_num.get(d.chapter)
        if ch is None:
            continue
        parts = Path(d.rel).parts
        if len(parts) >= 3 and not d.number:
            folder = d.path.parent
            g = groups.get(folder)
            if g is None:
                minors = [int(x.number.split(".")[1]) for x in docs
                          if x.chapter == d.chapter and x.number.count(".") == 1]
                minors += [int(x.number.split(".")[1]) for x in groups.values() if x.number.startswith(ch.display + ".")]
                number = f"{ch.display}.{max(minors, default=0) + 1}"
                title = folder.name.replace("_", " ").capitalize()
                g = groups[folder] = Group(f"g{d.chapter}-{ident(folder.name)}", number, title, folder)
                ch.items.append(g)
            g.docs.append(d)
            d.group = g
        else:
            ch.items.append(d)

    # figure numbers, per chapter, in reading order
    figures: list[Figure] = []
    counters: dict[str, int] = defaultdict(int)
    for d in docs:
        prefix = str(int(d.chapter)) if d.chapter.isdigit() else d.chapter
        for f in d.figures:
            counters[prefix] += 1
            f.number = f"{prefix}.{counters[prefix]}"
            f.fid = f"fig-{prefix}-{counters[prefix]}"
            figures.append(f)
    return Manual(readme, chapters, annexes, docs, {d.path: d for d in docs}, groups, figures)


# ---------------------------------------------------------------------------
# links, images, code, figures
# ---------------------------------------------------------------------------

M: Manual  # set in main()


def resolve_href(href: str, env: dict) -> tuple[str | None, bool]:
    """Where a link of the Markdown points in the combined document: (href or None, is_external)."""
    doc: Doc = env["doc"]
    mode = env["mode"]
    if re.match(r"^[a-z][a-z0-9+.-]*:", href, re.I):
        return href, True
    path, _, frag = href.partition("#")
    if not path:
        target = doc
    else:
        dest = (doc.path.parent / unquote(path)).resolve()
        target = M.by_path.get(dest)
        if target is None and dest.is_dir():
            g = M.groups.get(dest)
            if g is not None:
                return f"#{g.gid}", False
            first = next((d for d in M.docs if d.path.parent == dest), None)
            if first is not None:
                return f"#{first.did}", False
        if target is None:
            if not dest.exists():
                note(f"{doc.rel}: broken link {href}")
                return None, False
            if mode == "pdf":
                return None, False
            return os.path.relpath(dest, OUT_DIR).replace(os.sep, "/") + (f"#{frag}" if frag else ""), False
    if not frag or (target.title and frag == target.title.anchor):
        return f"#{target.did}", False
    if frag in target.anchors:
        return f"#{target.did}--{frag}", False
    note(f"{doc.rel}: no heading #{frag} in {target.rel}")
    return f"#{target.did}", False


def png_size(data: bytes) -> tuple[int, int] | None:
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    return None


_IMG_CACHE: dict[Path, tuple[str, tuple[int, int] | None]] = {}


def img_html(doc: Doc, src: str, alt: str, mode: str) -> str:
    if re.match(r"^[a-z][a-z0-9+.-]*:", src, re.I):
        return f'<img src="{esc(src)}" alt="{esc(alt)}">'
    path = (doc.path.parent / unquote(src)).resolve()
    if path not in _IMG_CACHE:
        if not path.exists():
            note(f"{doc.rel}: image not found: {src}")
            return f'<span class="missing">[image not found: {esc(src)}]</span>'
        data = path.read_bytes()
        mime = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
                ".svg": "image/svg+xml", ".webp": "image/webp"}.get(path.suffix.lower(), "application/octet-stream")
        _IMG_CACHE[path] = (f"data:{mime};base64,{base64.b64encode(data).decode()}", png_size(data))
    uri, size = _IMG_CACHE[path]
    dims = ""
    if size:
        w, h = size
        if w > 1100:  # the screenshots were taken at device pixel ratio 2
            w, h = w // 2, h // 2
        dims = f' width="{w}" height="{h}"'
    lazy = ' loading="lazy"' if mode == "html" else ""
    return f'<img src="{uri}" alt="{esc(alt)}"{dims}{lazy}>'


_FORMATTER = HtmlFormatter(nowrap=True)
LEXER_ALIASES = {"sh": "bash", "shell": "bash", "console": "bash", "ps1": "powershell", "py": "python",
                 "yml": "yaml", "ino": "cpp"}


def code_html(code: str, lang: str, mode: str) -> str:
    lang = lang.lower()
    body = None
    if lang and lang != "text":
        try:
            body = highlight(code, get_lexer_by_name(LEXER_ALIASES.get(lang, lang)), _FORMATTER)
        except ClassNotFound:
            body = None
    if body is None:
        body = esc(code)
    pre = f'<pre class="code hl" data-lang="{esc(lang)}"><code>{body.rstrip()}</code></pre>\n'
    lines = code.count("\n")
    if mode == "html" and lines > LONG_CODE_LINES:
        return f'<details class="long"><summary>Show {lines} lines{" of " + esc(lang) if lang else ""}</summary>{pre}</details>\n'
    return pre


def scope_svg_ids(svg: str, prefix: str) -> str:
    """Prefix the ids Mermaid leaves unscoped, so that many diagrams can share one HTML page."""
    ids = set(re.findall(r'\bid="([^"]+)"', svg))
    loose = {i for i in ids if not i.startswith(prefix)}
    if not loose:
        return svg

    def fix_id(m):
        return f'id="{prefix}-{m.group(1)}"' if m.group(1) in loose else m.group(0)

    def fix_ref(m):
        return f"{m.group(1)}#{prefix}-{m.group(2)}" if m.group(2) in loose else m.group(0)

    def fix_aria(m):
        return f'{m.group(1)}="' + " ".join(f"{prefix}-{t}" if t in loose else t for t in m.group(2).split()) + '"'

    def fix_css(m):
        css = m.group(2)
        for i in loose:
            if not re.fullmatch(r"[0-9a-fA-F]{3,8}", i):
                css = re.sub(r"#" + re.escape(i) + r"(?![\w-])", f"#{prefix}-{i}", css)
        return m.group(1) + css + m.group(3)

    svg = re.sub(r'\bid="([^"]+)"', fix_id, svg)
    svg = re.sub(r"""(url\(\s*["']?|href=")#([^)"'\s]+)""", fix_ref, svg)
    svg = re.sub(r'(aria-labelledby|aria-describedby)="([^"]*)"', fix_aria, svg)
    svg = re.sub(r"(<style[^>]*>)(.*?)(</style>)", fix_css, svg, flags=re.S)
    return svg


def _svg_root(svg: str, attrs: str) -> str:
    m = re.match(r"\s*(<svg\b[^>]*>)", svg)
    tag = m.group(1)
    new = re.sub(r'\s(?:width|height|style)="[^"]*"', "", tag)
    return svg.replace(tag, new[:-1] + attrs + ">", 1)


def svg_fixed(svg: str, width: float, height: float) -> str:
    """The SVG at a fixed size in px (PDF, exported files)."""
    return _svg_root(svg, f' width="{width:.0f}" height="{height:.0f}"')


def svg_responsive(svg: str, max_width: float) -> str:
    """The SVG at the width of its container, at most its natural width (HTML)."""
    return _svg_root(svg, f' width="100%" style="max-width: {max_width:.0f}px;"')


def caption_html(fig: Figure, mode: str) -> str:
    env = {"mode": mode, "doc": fig.doc, "drop": set(), "collapsible": False}
    text = MD.renderer.renderInline(fig.caption_tokens, MD.options, env) if fig.caption_tokens else ""
    return f'<figcaption><span class="fig-no">Figure {fig.number}.</span> {text}</figcaption>'


def figure_html(fig: Figure, mode: str) -> str:
    cap = caption_html(fig, mode)
    if fig.kind == "screenshot":
        body = img_html(fig.doc, fig.src, fig.alt, mode)
        zoom = ' title="Click to enlarge"' if mode == "html" else ""
        return f'<figure class="fig shot" id="{fig.fid}"><div class="fig-body"{zoom}>{body}</div>{cap}</figure>\n'
    if fig.svg is None:
        return (f'<figure class="fig diagram" id="{fig.fid}"><pre class="code">{esc(fig.source)}</pre>'
                f'<p class="missing">Diagram not rendered.</p>{cap}</figure>\n')
    w, h = fig.svg["width"], fig.svg["height"]
    if mode == "html":
        svg = svg_responsive(fig.svg["svg_html"], w)
        src = (f'<details class="mmd-src"><summary>Mermaid source</summary>'
               f'<pre class="code"><code>{esc(fig.source.rstrip())}</code></pre></details>')
        return (f'<figure class="fig diagram" id="{fig.fid}"><div class="fig-body" title="Click to enlarge">{svg}</div>'
                f'{cap}{src}</figure>\n')
    box = LANDSCAPE_BOX if fig.landscape else PORTRAIT_BOX
    s = min(1.0, box[0] / w, box[1] / h)
    svg = svg_fixed(fig.svg["svg_html"], w * s, h * s)
    cls = "fig diagram landscape" if fig.landscape else "fig diagram"
    return f'<figure class="{cls}" id="{fig.fid}"><div class="fig-body">{svg}</div>{cap}</figure>\n'


# ---------------------------------------------------------------------------
# diagrams: render with Mermaid, export SVG files, fill the diagram index
# ---------------------------------------------------------------------------


def render_diagrams(manual: Manual, mermaid_js: str, tmp: Path) -> None:
    files = sorted({f.doc.rel for f in manual.figures if f.kind == "diagram"})
    if not files:
        return
    out = tmp / "diagrams.json"
    env = dict(os.environ)
    if mermaid_js:
        env["MERMAID_JS"] = mermaid_js
    r = subprocess.run(["node", str(HERE / "mmd_check.js"), "--svg-json", str(out), *files],
                       cwd=ROOT, capture_output=True, text=True, env=env)
    for line in r.stdout.splitlines():
        if line.startswith("FAIL"):
            note(f"diagram {line[5:]}")
    if r.returncode not in (0, 1) or not out.exists():
        sys.exit(f"Mermaid rendering failed:\n{r.stdout}\n{r.stderr}")
    rendered = {(x["file"], x["line"]): x for x in json.loads(out.read_text(encoding="utf-8"))}
    for f in manual.figures:
        if f.kind != "diagram":
            continue
        x = rendered.get((f.doc.rel, f.line))
        if x is None:
            note(f"{f.doc.rel}:{f.line} diagram was not rendered")
            continue
        x["svg_html"] = scope_svg_ids(x["svg"], x["id"])
        f.svg = x
        p = min(1.0, PORTRAIT_BOX[0] / x["width"], PORTRAIT_BOX[1] / x["height"])
        lnd = min(1.0, LANDSCAPE_BOX[0] / x["width"], LANDSCAPE_BOX[1] / x["height"])
        f.landscape = p < 0.45 and lnd / p >= 1.25


def export_diagrams(manual: Manual) -> list[str]:
    """Write one SVG per diagram into the diagram folder and return the index rows."""
    DIAGRAM_DIR.mkdir(parents=True, exist_ok=True)
    written, rows = set(), []
    per_doc: dict[Doc, int] = defaultdict(int)
    for f in manual.figures:
        if f.kind != "diagram" or f.svg is None:
            continue
        per_doc[f.doc] += 1
        name = f"{f.doc.chapter}-{f.doc.path.stem}-{per_doc[f.doc]:02d}.svg"
        f.svg_file = name
        svg = svg_fixed(f.svg["svg"], f.svg["width"], f.svg["height"])
        content = '<?xml version="1.0" encoding="UTF-8"?>\n' + svg + "\n"
        target = DIAGRAM_DIR / name
        if not target.exists() or target.read_text(encoding="utf-8") != content:
            target.write_text(content, encoding="utf-8")
        written.add(name)
        rel_page = os.path.relpath(f.doc.path, DIAGRAM_DIR).replace(os.sep, "/")
        where = f.doc.label
        anchor = ""
        if f.heading is not None and f.heading is not f.doc.title:
            where += " \u203a " + f.heading.text
            anchor = "#" + f.heading.anchor
        where = re.sub(r"([\[\]|])", r"\\\1", where)
        caption = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", f.caption_md)
        caption = re.sub(r"(?<!\\)\|", r"\\|", caption).replace("\n", " ")
        rows.append(f"| {f.number} | [{where}]({rel_page}{anchor}) | {caption} | [{name}]({name}) |")
    for old in DIAGRAM_DIR.glob("*.svg"):
        if SVG_NAME.match(old.name) and old.name not in written:
            old.unlink()
    return rows


def fill_diagram_index(rows: list[str]) -> bool:
    path = DIAGRAM_DIR / "README.md"
    text = path.read_text(encoding="utf-8")
    body = (f"{len(rows)} diagrams, written by `tools/build_manual.py`. **Figure** is the figure number in the "
            "HTML and PDF editions; **SVG** is the rendered file in this folder.\n\n"
            "| Figure | Where it is explained | Caption | SVG |\n|---|---|---|---|\n" + "\n".join(rows) + "\n")
    new = re.sub(r"(<!-- BEGIN GENERATED: diagram-index -->\n).*?(<!-- END GENERATED -->)",
                 lambda m: m.group(1) + body + m.group(2), text, flags=re.S)
    if new == text:
        return False
    path.write_text(new, encoding="utf-8")
    return True


# ---------------------------------------------------------------------------
# HTML edition
# ---------------------------------------------------------------------------


def render_doc(doc: Doc, mode: str) -> str:
    env = {"mode": mode, "doc": doc, "drop": set(), "collapsible": doc.collapsible and mode == "html"}
    body = MD.renderer.render(doc.tokens, MD.options, env)
    if env.get("fr_open"):
        body += "</div></details>\n"
    after = ""
    if mode == "html":
        if doc.collapsible:
            after = ('<p class="fr-tools"><button type="button" data-fr="1">Expand all</button> '
                     '<button type="button" data-fr="0">Collapse all</button></p>')
        else:
            h2 = [h for h in doc.headings if h.level == 2]
            if len(h2) >= 4:
                items = "".join(f'<li><a href="#{h.hid}">{esc(h.text)}</a></li>' for h in h2)
                after = f'<details class="otp"><summary>On this page ({len(h2)} sections)</summary><ol>{items}</ol></details>'
    body = body.replace("<!--after-title-->\n", after, 1)
    classes = "doc wide" if (mode == "pdf" and doc.landscape) else "doc"
    return (f'<section class="{classes}" id="{doc.did}">'
            f'<p class="doc-src">Source: <code>{esc(doc.rel)}</code></p>\n{body}</section>\n')


def entry_title(item) -> tuple[str, str]:
    """(number, title) as shown in navigation and contents."""
    if isinstance(item, Group):
        return item.number, item.title
    if isinstance(item, Chapter):
        return item.display, item.title
    t = item.label
    if item.number and t.startswith(item.number + " "):
        return item.number, t[len(item.number) + 1:]
    return "", t


def chapter_html(ch: Chapter, mode: str, pages: dict | None) -> str:
    rows = []
    for item in ch.items:
        num, title = entry_title(item)
        target = item.gid if isinstance(item, Group) else item.did
        rows.append(toc_row(1, num, title, target, pages) if mode == "pdf"
                    else f'<li><a href="#{target}"><span class="n">{esc(num)}</span> {esc(title)}</a></li>')
    lst = f'<div class="toc chapter-toc">{"".join(rows)}</div>' if mode == "pdf" else f'<ol class="chapter-list">{"".join(rows)}</ol>'
    return (f'<section class="chapter" id="{ch.cid}"><h1 class="chapter-title"><span class="chno">{ch.display}</span> '
            f'{esc(ch.title)}</h1>{lst}</section>\n')


def group_html(g: Group, mode: str, pages: dict | None) -> str:
    rows = []
    for d in g.docs:
        num, title = entry_title(d)
        rows.append(toc_row(1, num, title, d.did, pages) if mode == "pdf"
                    else f'<li><a href="#{d.did}">{esc(title)}</a></li>')
    rel = g.folder.relative_to(ROOT).as_posix()
    lst = f'<div class="toc chapter-toc">{"".join(rows)}</div>' if mode == "pdf" else f'<ol class="group-list">{"".join(rows)}</ol>'
    return (f'<section class="group" id="{g.gid}"><h2 class="group-title"><span class="secno">{g.number}</span>'
            f'{esc(g.title)}</h2><p class="group-intro">The {len(g.docs)} pages of <code>{esc(rel)}/</code>.</p>'
            f'{lst}</section>\n')


def body_html(manual: Manual, mode: str, pages: dict | None = None) -> str:
    out = [render_doc(manual.readme, mode)]
    for ch in manual.chapters:
        out.append(chapter_html(ch, mode, pages))
        for item in ch.items:
            if isinstance(item, Group):
                out.append(group_html(item, mode, pages))
                out += [render_doc(d, mode) for d in item.docs]
            else:
                out.append(render_doc(item, mode))
    for d in manual.annexes:
        out.append(render_doc(d, mode))
    return "".join(out)


def annex_label(d: Doc) -> str:
    return f"Annex {d.chapter} \u2014 {d.label}"


def nav_html(manual: Manual) -> str:
    def link(target: str, num: str, title: str) -> str:
        n = f'<span class="n">{esc(num)}</span>' if num else ""
        return f'<a href="#{target}">{n}{esc(title)}</a>'

    out = [link(manual.readme.did, "", "About this manual")]
    for ch in manual.chapters:
        inner = []
        for item in ch.items:
            if isinstance(item, Group):
                sub = "".join(link(d.did, *entry_title(d)) for d in item.docs)
                inner.append(f'<details class="nav-group"><summary>{esc(item.number)} {esc(item.title)}</summary>'
                             f'<div>{link(item.gid, "", "Overview")}{sub}</div></details>')
            else:
                inner.append(link(item.did, *entry_title(item)))
        out.append(f'<details class="nav-ch"><summary><span class="n">{ch.display}</span>{esc(ch.title)}</summary>'
                   f'<div>{link(ch.cid, "", "Chapter overview")}{"".join(inner)}</div></details>')
    for d in manual.annexes:
        out.append(link(d.did, f"Annex {d.chapter}", d.label))
    return "".join(out)


def search_index(manual: Manual) -> list[dict]:
    entries = []
    for doc in manual.docs:
        title = annex_label(doc) if doc in manual.annexes else doc.label
        cur, buf = None, []

        def flush():
            if cur is not None:
                entries.append({"h": cur.hid if cur is not doc.title else doc.did, "t": cur.text, "p": title,
                                "x": re.sub(r"\s+", " ", " ".join(buf)).strip()})

        for tok in doc.tokens:
            if tok.type == "heading_open":
                flush()
                cur, buf = tok.meta["heading"], []
            elif tok.meta.get("figure") is not None:
                f = tok.meta["figure"]
                buf.append(f"Figure {f.number}. {plain(f.caption_tokens)}")
            elif tok.meta.get("skip"):
                continue
            elif tok.type == "inline":
                buf.append(plain(tok.children))
            elif tok.type in ("fence", "code_block"):
                buf.append(tok.content)
        flush()
    return entries


HTML_CSS = r"""
:root{--fg:#1f2328;--muted:#59636e;--accent:#0b57d0;--border:#d1d9e0;--soft:#f6f8fa;--navy:#0f2742;--nav-w:300px;--top-h:52px}
*{box-sizing:border-box}
html{scroll-padding-top:calc(var(--top-h) + 14px)}
body{margin:0;font:15px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,"Liberation Sans",Arial,sans-serif;color:var(--fg);background:#fff}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
#top{position:fixed;inset:0 0 auto 0;height:var(--top-h);display:flex;align-items:center;gap:14px;padding:0 16px;background:var(--navy);color:#fff;z-index:20;box-shadow:0 1px 4px rgba(0,0,0,.25)}
#top .brand{color:#fff;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#top .brand small{font-weight:400;opacity:.75;margin-left:8px}
#navtoggle{display:none;background:none;border:1px solid rgba(255,255,255,.45);color:#fff;border-radius:6px;padding:3px 9px;font-size:17px;cursor:pointer}
.searchbox{position:relative;margin-left:auto;width:min(460px,46vw);flex:none}
#q{width:100%;padding:7px 12px;border-radius:8px;border:1px solid rgba(255,255,255,.35);background:rgba(255,255,255,.13);color:#fff;font-size:14px}
#q::placeholder{color:rgba(255,255,255,.72)}
#q:focus{outline:none;background:#fff;color:var(--fg)}
#results{position:absolute;top:calc(100% + 6px);right:0;width:min(660px,94vw);max-height:74vh;overflow:auto;background:#fff;color:var(--fg);border:1px solid var(--border);border-radius:10px;box-shadow:0 12px 32px rgba(0,0,0,.22);padding:4px 0}
#results .r{display:block;padding:8px 14px;border-bottom:1px solid #eef1f4;color:inherit}
#results .r:hover,#results .r.sel{background:#eef4ff;text-decoration:none}
#results .p{font-size:12px;color:var(--muted)}#results .t{font-weight:600}#results .s{font-size:13px;color:#3b434b;overflow-wrap:anywhere}
#results mark{background:#ffe98a;padding:0 1px;border-radius:2px}
#results .none,#results .more{padding:10px 14px;color:var(--muted);font-size:13px}
.pdf-link{color:#fff;border:1px solid rgba(255,255,255,.45);border-radius:6px;padding:4px 10px;font-size:13px;white-space:nowrap}
.pdf-link:hover{background:rgba(255,255,255,.12);text-decoration:none}
#sidebar{position:fixed;top:var(--top-h);bottom:0;left:0;width:var(--nav-w);overflow:auto;background:var(--soft);border-right:1px solid var(--border);padding:12px 8px 48px;font-size:13.5px;z-index:10}
#sidebar a{display:block;padding:3px 8px;border-radius:6px;color:#24292f;line-height:1.35}
#sidebar a:hover{background:#e6ebf1;text-decoration:none}
#sidebar a.active{background:#dbe7fb;color:#0b3d91;font-weight:600}
#sidebar summary{cursor:pointer;padding:5px 8px;font-weight:600;border-radius:6px;list-style:none;line-height:1.35}
#sidebar summary::-webkit-details-marker{display:none}
#sidebar summary::before{content:"\25B8";display:inline-block;width:1.05em;color:var(--muted);transition:transform .15s;transform-origin:30% 55%}
#sidebar details[open]>summary::before{transform:rotate(90deg)}
#sidebar summary:hover{background:#e6ebf1}
#sidebar details>div{margin-left:13px;border-left:1px solid var(--border);padding-left:3px}
#sidebar .nav-group>summary{font-weight:500}
#sidebar .n{color:var(--muted);margin-right:6px;font-variant-numeric:tabular-nums}
main{margin-left:var(--nav-w);padding:calc(var(--top-h) + 22px) 48px 80px;max-width:calc(var(--nav-w) + 1200px)}
section.doc,section.group{margin-bottom:56px}
.doc-src{font-size:12px;color:var(--muted);margin:0 0 2px}.doc-src code{background:none;padding:0;font-size:12px}
h1,h2,h3,h4,h5,h6{line-height:1.25;margin:1.6em 0 .6em;color:var(--navy)}
.chapter-title{font-size:31px;border-bottom:3px solid var(--navy);padding-bottom:8px;margin:36px 0 14px}
.chno{color:var(--accent);margin-right:.25em}
.doc-title{font-size:27px;margin-top:4px;border-bottom:1px solid var(--border);padding-bottom:7px}
.group-title{font-size:25px;margin-top:4px}
.l2{font-size:21px;padding-bottom:3px;border-bottom:1px solid #eaeef2}.l3{font-size:17.5px}.l4{font-size:15.5px}.l5,.l6{font-size:15px}
.secno{color:var(--accent);margin-right:.45em}
.hlink{visibility:hidden;margin-left:.4em;color:#8c959f;font-weight:400}
:is(h1,h2,h3,h4,h5,h6):hover .hlink{visibility:visible}
.flash{animation:flash 1.8s ease-out}@keyframes flash{from{background:#fff1a8}to{background:transparent}}
code{font:12.5px/1.45 ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace;background:#eff2f5;border-radius:4px;padding:1px 4px}
pre.code{position:relative;background:var(--soft);border:1px solid var(--border);border-radius:8px;padding:11px 14px;overflow:auto;font-size:12.5px;line-height:1.45}
pre.code code{background:none;padding:0;font-size:inherit;white-space:pre}
pre.code .copy{position:absolute;top:6px;right:6px;font:12px system-ui,sans-serif;padding:2px 8px;border:1px solid var(--border);background:#fff;border-radius:6px;cursor:pointer;opacity:0;transition:opacity .15s}
pre.code:hover .copy,pre.code .copy:focus{opacity:1}
details.long>summary{cursor:pointer;color:var(--accent);margin:8px 0}
.table-wrap{overflow-x:auto;margin:12px 0 18px}
table{border-collapse:collapse;font-size:13.5px}
th,td{border:1px solid var(--border);padding:5px 9px;vertical-align:top;text-align:left}
th{background:#eef2f6;font-weight:600}
tbody tr:nth-child(even){background:#fafbfc}
table.cols-6,table.cols-7,table.cols-8,table.cols-9{font-size:12.6px}
@media (min-width:981px){td code,th code{overflow-wrap:anywhere}}
blockquote{margin:12px 0;padding:6px 14px;border-left:4px solid #9ec5fe;background:#f3f8ff}
.badge{display:inline-block;font:700 10.5px/1.65 system-ui,sans-serif;letter-spacing:.02em;padding:0 6px;border-radius:9px;border:1px solid;white-space:nowrap;vertical-align:1px}
.b-ok{background:#e6f4ea;color:#1e7b34;border-color:#9fd3ad}.b-sim{background:#f1e8fb;color:#6b3fa0;border-color:#cdb5ea}
.b-hw{background:#e3eefc;color:#1c4fa0;border-color:#a9c3ee}.b-partial{background:#fff4e0;color:#a35f00;border-color:#f0c987}
.b-proposed{background:#f4f4f4;color:#666;border-color:#aaa;border-style:dashed}.b-blocked{background:#fde8e8;color:#b42318;border-color:#f3b2ad}
.b-untested{background:#fffbe6;color:#6f6200;border-color:#e3d27a}.b-docs{background:#eef2f6;color:#3d4f63;border-color:#c4ced9}
figure.fig{margin:20px 0 26px;border:1px solid var(--border);border-radius:10px;padding:14px;background:#fff}
.fig-body{overflow:auto;text-align:center;cursor:zoom-in}
.fig-body svg{height:auto;display:inline-block}
.fig-body img{max-width:100%;height:auto;border:1px solid #e1e4e8;border-radius:6px}
figcaption{margin-top:10px;font-size:13.5px;color:#3b434b;font-style:italic}
.fig-no{font-style:normal;font-weight:700;color:var(--navy);margin-right:.2em}
details.mmd-src{margin-top:8px;font-size:12.5px}details.mmd-src summary{cursor:pointer;color:var(--muted)}
details.otp{background:var(--soft);border:1px solid var(--border);border-radius:8px;padding:6px 12px;margin:10px 0 18px;font-size:14px}
details.otp summary{cursor:pointer;font-weight:600;color:var(--navy)}
details.otp ol{margin:6px 0 4px;padding-left:22px;columns:2;column-gap:28px}
details.fr{border:1px solid var(--border);border-radius:8px;margin:10px 0;background:#fff}
details.fr>summary{cursor:pointer;padding:6px 12px;background:var(--soft);border-radius:8px}
details.fr>summary>:is(h3,h4,h5){display:inline;margin:0;font-size:15.5px;border:0}
details.fr[open]>summary{border-bottom:1px solid var(--border);border-radius:8px 8px 0 0}
.fr-body{padding:4px 14px 10px}
.fr-tools button{font:13px system-ui,sans-serif;padding:3px 10px;border:1px solid var(--border);border-radius:6px;background:#fff;cursor:pointer}
.chapter-list,.group-list{columns:2;column-gap:32px;padding-left:22px;margin:8px 0 20px}
.chapter-list .n{color:var(--muted);margin-right:6px}
.group-intro{color:var(--muted)}
.missing{color:#b42318}
#lightbox{position:fixed;inset:0;background:rgba(12,20,30,.94);z-index:50;display:flex;flex-direction:column}
#lightbox[hidden]{display:none}
#lightbox .lb-bar{display:flex;gap:16px;justify-content:space-between;align-items:center;color:#fff;background:#0c141e;padding:9px 16px;font-size:14px}
#lightbox .lb-close{background:#fff;border:0;border-radius:6px;padding:4px 12px;cursor:pointer;font-size:14px}
#lightbox .lb-body{flex:1;overflow:auto;background:#fff;margin:0 16px 16px;border-radius:8px;padding:16px}
#lightbox .lb-body :is(svg,img){max-width:none}
footer.build{margin-left:var(--nav-w);padding:18px 48px 40px;color:var(--muted);font-size:12.5px;border-top:1px solid var(--border)}
@media (max-width:980px){#navtoggle{display:inline-block}#sidebar{transform:translateX(-102%);transition:transform .2s;box-shadow:2px 0 14px rgba(0,0,0,.2)}
body.nav-open #sidebar{transform:none}main,footer.build{margin-left:0;padding-left:18px;padding-right:18px}.pdf-link,#top .brand small{display:none}}
@media print{#top,#sidebar,.hlink,.copy,details.mmd-src,#lightbox{display:none!important}main,footer.build{margin:0;padding:0;max-width:none}}
"""

HTML_JS = r"""
(function () {
  'use strict';
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  function reveal(id, scroll) {
    const el = id && document.getElementById(id);
    if (!el) return;
    for (let p = el.parentElement; p; p = p.parentElement) if (p.tagName === 'DETAILS') p.open = true;
    if (scroll) {
      el.scrollIntoView();
      const h = el.matches('section') ? el.querySelector('h1,h2,h3') : el;
      if (h) { h.classList.remove('flash'); void h.offsetWidth; h.classList.add('flash'); }
    }
  }
  const hashId = () => decodeURIComponent(location.hash.slice(1));
  window.addEventListener('hashchange', () => reveal(hashId(), true));
  if (location.hash) setTimeout(() => reveal(hashId(), true), 0);

  // navigation
  const sidebar = $('#sidebar');
  $('#navtoggle').addEventListener('click', () => document.body.classList.toggle('nav-open'));
  sidebar.addEventListener('click', (e) => { if (e.target.closest('a')) document.body.classList.remove('nav-open'); });
  const navLinks = new Map($$('#sidebar a[href^="#"]').map((a) => [a.getAttribute('href').slice(1), a]));
  let active = null;
  const spy = new IntersectionObserver((entries) => {
    for (const en of entries) {
      if (!en.isIntersecting) continue;
      const a = navLinks.get(en.target.id);
      if (!a || a === active) continue;
      if (active) active.classList.remove('active');
      active = a;
      a.classList.add('active');
      for (let p = a.parentElement; p && p !== sidebar; p = p.parentElement) if (p.tagName === 'DETAILS') p.open = true;
      const r = a.getBoundingClientRect(), sr = sidebar.getBoundingClientRect();
      if (r.top < sr.top + 20 || r.bottom > sr.bottom - 20) sidebar.scrollTop += r.top - sr.top - sr.height / 3;
    }
  }, { rootMargin: '-60px 0px -72% 0px' });
  $$('main > section').forEach((s) => spy.observe(s));

  // code: copy buttons
  $$('pre.code').forEach((pre) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'copy'; b.textContent = 'Copy';
    b.addEventListener('click', () => {
      const text = pre.querySelector('code') ? pre.querySelector('code').innerText : pre.innerText;
      const done = () => { b.textContent = 'Copied'; setTimeout(() => { b.textContent = 'Copy'; }, 1200); };
      if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, () => { b.textContent = 'Select the text'; });
      else b.textContent = 'Select the text';
    });
    pre.appendChild(b);
  });

  // function reference: expand / collapse all
  document.addEventListener('click', (e) => {
    const b = e.target.closest('[data-fr]');
    if (!b) return;
    const open = b.dataset.fr === '1';
    $$('details.fr', b.closest('section')).forEach((d) => { d.open = open; });
  });

  // figures: full-size view
  const lb = $('#lightbox'), lbBody = $('.lb-body', lb), lbTitle = $('.lb-title', lb);
  function closeLightbox() { lb.hidden = true; lbBody.replaceChildren(); document.body.style.overflow = ''; }
  document.addEventListener('click', (e) => {
    const z = e.target.closest('.fig-body');
    if (!z || !z.firstElementChild) return;
    const c = z.firstElementChild.cloneNode(true);
    if (c.tagName.toLowerCase() === 'svg') {
      const vb = c.viewBox && c.viewBox.baseVal;
      c.removeAttribute('style');
      if (vb) { c.setAttribute('width', vb.width); c.setAttribute('height', vb.height); }
    }
    lbBody.replaceChildren(c);
    const cap = z.closest('figure').querySelector('figcaption');
    lbTitle.textContent = cap ? cap.textContent : '';
    lb.hidden = false;
    document.body.style.overflow = 'hidden';
  });
  $('.lb-close', lb).addEventListener('click', closeLightbox);
  lb.addEventListener('click', (e) => { if (e.target === lb) closeLightbox(); });
  window.addEventListener('beforeprint', () => $$('details').forEach((d) => { d.open = true; }));

  // search
  const data = JSON.parse($('#search-data').textContent);
  let lower = null;
  const q = $('#q'), res = $('#results');
  const escHtml = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const escRe = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  function snippet(text, terms) {
    const l = text.toLowerCase();
    let pos = -1;
    for (const t of terms) { const p = l.indexOf(t); if (p >= 0 && (pos < 0 || p < pos)) pos = p; }
    if (pos < 0) return escHtml(text.slice(0, 170)) + (text.length > 170 ? '\u2026' : '');
    const a = Math.max(0, pos - 70), b = Math.min(text.length, pos + 120);
    const re = new RegExp(terms.map((t) => escRe(escHtml(t))).join('|'), 'gi');
    return (a > 0 ? '\u2026' : '') + escHtml(text.slice(a, b)).replace(re, (m) => '<mark>' + m + '</mark>') + (b < text.length ? '\u2026' : '');
  }
  let sel = -1;
  function hide() { res.hidden = true; sel = -1; }
  function search() {
    const raw = q.value.trim();
    if (raw.length < 2) { hide(); return; }
    if (!lower) lower = data.map((e) => (e.t + '\n' + e.x).toLowerCase());
    const terms = raw.toLowerCase().split(/\s+/).filter(Boolean);
    const hits = [];
    for (let i = 0; i < data.length; i++) {
      const L = lower[i], T = data[i].t.toLowerCase();
      let score = 0, ok = true;
      for (const t of terms) {
        let p = L.indexOf(t);
        if (p < 0) { ok = false; break; }
        if (T.includes(t)) score += 50;
        let n = 0;
        while (p >= 0 && n < 25) { n++; p = L.indexOf(t, p + t.length); }
        score += n;
      }
      if (ok) hits.push([score, i]);
    }
    hits.sort((x, y) => y[0] - x[0]);
    const top = hits.slice(0, 60);
    res.innerHTML = top.length
      ? top.map(([, i]) => { const e = data[i]; return '<a class="r" href="#' + e.h + '"><div class="p">' + escHtml(e.p) + '</div><div class="t">' + escHtml(e.t) + '</div><div class="s">' + snippet(e.x, terms) + '</div></a>'; }).join('')
        + (hits.length > top.length ? '<div class="more">' + (hits.length - top.length) + ' more sections match: add a word to narrow the search.</div>' : '')
      : '<div class="none">No section contains all of these words.</div>';
    res.hidden = false;
    res.scrollTop = 0;
    sel = -1;
  }
  let timer = null;
  q.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(search, 120); });
  q.addEventListener('focus', () => { if (q.value.trim().length >= 2) search(); });
  q.addEventListener('keydown', (e) => {
    const items = $$('a.r', res);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      if (!items.length) return;
      e.preventDefault();
      sel = (sel + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length;
      items.forEach((x, j) => x.classList.toggle('sel', j === sel));
      items[sel].scrollIntoView({ block: 'nearest' });
    } else if (e.key === 'Enter' && items.length) {
      const id = items[Math.max(0, sel)].getAttribute('href').slice(1);
      hide(); q.blur(); location.hash = id; reveal(id, true);
    }
  });
  res.addEventListener('click', (e) => {
    const a = e.target.closest('a.r');
    if (!a) return;
    e.preventDefault();
    const id = a.getAttribute('href').slice(1);
    hide(); location.hash = id; reveal(id, true);
  });
  document.addEventListener('click', (e) => { if (!e.target.closest('.searchbox')) hide(); });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { if (!lb.hidden) closeLightbox(); hide(); }
    else if (e.key === '/' && document.activeElement !== q && !e.target.closest('input,textarea')) { e.preventDefault(); q.focus(); q.select(); }
  });
})();
"""


def build_html(manual: Manual, built: dt.datetime) -> str:
    index = json.dumps(search_index(manual), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    pyg = HtmlFormatter(style="default").get_style_defs(".hl")
    n_md = len(manual.docs)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="generator" content="tools/build_manual.py">
<title>{esc(TITLE)} \u2014 System Manual</title>
<style>{HTML_CSS}
{pyg}
.hl{{background:var(--soft)}}</style>
</head>
<body>
<header id="top">
<button id="navtoggle" type="button" aria-label="Show the contents">&#9776;</button>
<a class="brand" href="#{manual.readme.did}">{esc(TITLE)} <small>System manual \u00b7 edition {built:%Y-%m-%d}</small></a>
<div class="searchbox"><input id="q" type="search" placeholder="Search the manual (press /)" autocomplete="off" aria-label="Search the manual"><div id="results" hidden></div></div>
<a class="pdf-link" href="{OUT_STEM}.pdf" title="The PDF edition, if it is kept next to this file">PDF edition</a>
</header>
<nav id="sidebar" aria-label="Contents">{nav_html(manual)}</nav>
<main id="content">
{body_html(manual, "html")}
</main>
<footer class="build">Generated {built:%Y-%m-%d %H:%M} UTC by <code>tools/build_manual.py</code> from {n_md} Markdown files. The Markdown files are the source of truth: edit them, not this page, and build again.</footer>
<div id="lightbox" hidden><div class="lb-bar"><span class="lb-title"></span><button type="button" class="lb-close">Close (Esc)</button></div><div class="lb-body"></div></div>
<script type="application/json" id="search-data">{index}</script>
<script>{HTML_JS}</script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# PDF edition
# ---------------------------------------------------------------------------

PDF_CSS = r"""
@page{size:A4;margin:20mm 16mm 18mm 16mm}
@page wide{size:A4 landscape;margin:20mm 16mm 18mm 16mm}
@page cover{size:A4;margin:0}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font-family:"Liberation Sans",Arial,Helvetica,sans-serif;font-size:9.4pt;line-height:1.4;color:#1f2328}
a{color:#0b57d0;text-decoration:none}
p,li{orphans:3;widows:3}
h1,h2,h3,h4,h5,h6{color:#0f2742;line-height:1.25;break-after:avoid;page-break-after:avoid}
.cover{page:cover;height:297mm;position:relative;overflow:hidden;font-family:"Liberation Sans",Arial,sans-serif}
.cover .band{background:#0f2742;color:#fff;padding:34mm 18mm 16mm}
.cover .kicker{font-size:10pt;letter-spacing:.28em;text-transform:uppercase;color:#9ec5fe;margin:0 0 6mm}
.cover h1{font-size:34pt;color:#fff;margin:0 0 5mm;line-height:1.1}
.cover .sub{font-size:14pt;color:#dbe7fb;margin:0;max-width:150mm;line-height:1.35}
.cover .art{margin:52mm 18mm 0;text-align:center}
.cover .art svg{max-width:100%}
.cover .art p{font-size:8pt;color:#59636e;text-align:left;margin:2mm 0 0}
.cover .meta{position:absolute;left:18mm;right:18mm;bottom:18mm;font-size:9.5pt;border-collapse:collapse;width:auto}
.cover .meta th{text-align:left;color:#59636e;font-weight:400;padding:1.6mm 6mm 1.6mm 0;width:38mm;border:0;background:none;vertical-align:top}
.cover .meta td{padding:1.6mm 0;border:0;border-top:.4pt solid #d1d9e0}
.cover .meta tr:first-child td{border-top:0}
.front{break-before:page}
.front-title{font-size:20pt;margin:0 0 6mm;border-bottom:1.5pt solid #0f2742;padding-bottom:2mm}
.front h2{font-size:12.5pt;margin:7mm 0 2mm}
table.info th{width:38mm;background:#eef2f6}
.toc{font-size:9.6pt}
.toc a{display:flex;align-items:baseline;color:#1f2328;padding:1pt 0}
.toc .num{flex:0 0 auto;min-width:12mm;color:#0b57d0;font-variant-numeric:tabular-nums}
.toc .t{flex:0 1 auto}
.toc .dots{flex:1 1 4mm;border-bottom:.8pt dotted #9aa4ae;margin:0 2mm;transform:translateY(-2.5pt)}
.toc .pg{flex:0 0 auto;min-width:9mm;text-align:right;font-variant-numeric:tabular-nums}
.toc .lv0{font-weight:700;font-size:10.6pt;margin-top:4.5pt;color:#0f2742}
.toc .lv0 .num{color:#0f2742}
.toc .lv1{padding-left:6mm}
.toc .lv2{padding-left:18mm;font-size:9.2pt}
.toc .lv2 .num{min-width:0}
.lof a{font-size:9pt}
.lof .lv1{padding-left:0}
.lof .num{min-width:15mm}
section.chapter{break-before:page;padding-top:24mm}
.chapter-title{font-size:26pt;margin:0 0 10mm;padding-bottom:3mm;border-bottom:2.5pt solid #0f2742}
.chapter-title .chno{display:block;font-size:46pt;color:#0b57d0;line-height:1;margin-bottom:3mm}
.chapter-toc{margin-top:4mm;font-size:10.2pt}
.chapter-toc a{padding:2pt 0}
section.group{break-before:page;padding-top:14mm}
.group-title{font-size:20pt;margin:0 0 3mm}
.group-intro{color:#59636e}
section.doc{break-before:page}
section.doc.wide{page:wide}
.doc-src{font-size:7.4pt;color:#6a737d;margin:0 0 1.5pt}
.doc-src code{background:none;padding:0;font-size:7.4pt}
.doc-title{font-size:17pt;margin:0 0 7pt;padding-bottom:3pt;border-bottom:1pt solid #c8d1dc}
.secno{color:#0b57d0;margin-right:.4em}
.group-title .secno{color:#0b57d0}
.l2{font-size:12.8pt;margin:13pt 0 5pt}
.l3{font-size:11pt;margin:10pt 0 4pt}
.l4,.l5,.l6{font-size:10pt;margin:8pt 0 3pt}
code{font-family:"Liberation Mono","DejaVu Sans Mono",monospace;font-size:.88em;background:#eff2f5;border-radius:2pt;padding:0 2pt}
pre.code{font:7.5pt/1.35 "Liberation Mono","DejaVu Sans Mono",monospace;background:#f6f8fa;border:.6pt solid #d1d9e0;border-radius:3pt;padding:5pt 7pt;white-space:pre-wrap;overflow-wrap:anywhere;margin:5pt 0 8pt}
pre.code code{background:none;padding:0;font-size:inherit}
.table-wrap{margin:5pt 0 9pt}
table{border-collapse:collapse;width:100%;font-size:8pt;line-height:1.3}
table.cols-6,table.cols-7,table.cols-8,table.cols-9{font-size:7.3pt}
th,td{border:.5pt solid #c8d1dc;padding:2pt 3.5pt;vertical-align:top;text-align:left;overflow-wrap:break-word}
th{background:#eef2f6}
td>p:first-child,th>p:first-child{margin-top:0}td>p:last-child,th>p:last-child{margin-bottom:0}
td code,th code{overflow-wrap:anywhere}
thead{display:table-header-group}
tr{break-inside:avoid}
blockquote{border-left:2.5pt solid #9ec5fe;background:#f3f8ff;margin:6pt 0;padding:3pt 8pt}
.badge{display:inline-block;font-size:6.6pt;font-weight:700;padding:0 3pt;border-radius:5pt;border:.5pt solid;white-space:nowrap;line-height:1.5}
.b-ok{background:#e6f4ea;color:#1e7b34;border-color:#9fd3ad}.b-sim{background:#f1e8fb;color:#6b3fa0;border-color:#cdb5ea}
.b-hw{background:#e3eefc;color:#1c4fa0;border-color:#a9c3ee}.b-partial{background:#fff4e0;color:#a35f00;border-color:#f0c987}
.b-proposed{background:#f4f4f4;color:#666;border-color:#aaa;border-style:dashed}.b-blocked{background:#fde8e8;color:#b42318;border-color:#f3b2ad}
.b-untested{background:#fffbe6;color:#6f6200;border-color:#e3d27a}.b-docs{background:#eef2f6;color:#3d4f63;border-color:#c4ced9}
figure.fig{break-inside:avoid;margin:8pt 0 10pt;text-align:center}
figure.landscape,.lblock{page:wide}
figure.landscape{margin-top:0}
.lblock>:first-child{margin-top:0}
.fig-body img{max-width:100%;max-height:205mm;width:auto;height:auto;border:.5pt solid #d1d9e0}
figcaption{font-size:8.4pt;color:#3b434b;font-style:italic;margin-top:4pt;text-align:left}
.fig-no{font-style:normal;font-weight:700;color:#0f2742}
.anchors{height:0;overflow:hidden}
"""


def toc_row(level: int, num: str, title: str, target: str, pages: dict | None) -> str:
    pg = str(pages[target][0] + 1) if pages and target in pages else "0000"
    return (f'<a class="lv{level}" href="#{target}"><span class="num">{esc(num)}</span><span class="t">{esc(title)}</span>'
            f'<span class="dots"></span><span class="pg">{pg}</span></a>')


def toc_entries(manual: Manual) -> list[tuple[int, str, str, str]]:
    rows = [(0, "", "Project information", "pi"), (0, "", "List of figures", "lof"),
            (0, "", "About this manual", manual.readme.did)]
    for ch in manual.chapters:
        rows.append((0, ch.display, ch.title, ch.cid))
        for item in ch.items:
            if isinstance(item, Group):
                rows.append((1, item.number, item.title, item.gid))
                rows += [(2, *entry_title(d), d.did) for d in item.docs]
            else:
                rows.append((1, *entry_title(item), item.did))
    rows += [(0, f"Annex {d.chapter}", d.label, d.did) for d in manual.annexes]
    return rows


def info_html(manual: Manual, built: dt.datetime) -> str:
    readme = manual.readme.path.read_text(encoding="utf-8").split("\n")
    scope = next((l for l in readme[1:] if l.strip() and not l.startswith(("#", "|", "<!--"))), "")
    env = {"mode": "pdf", "doc": manual.readme, "drop": set(), "collapsible": False}
    scope_html = MD.renderer.render(MD.parse(scope), MD.options, env)
    marks = [l for l in readme if re.match(r"^\| `[A-Z-]+` \|", l)]
    mark_rows = "".join(MD.renderer.render(MD.parse(f"| Mark | Meaning |\n|---|---|\n" + "\n".join(marks)), MD.options, env))
    repos = []
    for r in CFG["repos"]:
        def git(*a):
            return subprocess.run(["git", "-C", r["path"], *a], capture_output=True, text=True).stdout.strip()
        repos.append(f"<tr><td>{esc(r['name'])}</td><td><code>{esc(git('rev-parse', '--abbrev-ref', 'HEAD'))}</code></td>"
                     f"<td><code>{esc(git('rev-parse', '--short', 'HEAD'))}</code></td><td>{esc(git('log', '-1', '--format=%cs'))}</td></tr>")
    run_at = ""
    if VERIFY_JSON.exists():
        run_at = json.loads(VERIFY_JSON.read_text(encoding="utf-8")).get("run_at", "")
    diagrams = sum(1 for f in manual.figures if f.kind == "diagram")
    shots = len(manual.figures) - diagrams
    return f"""<section class="front" id="pi"><h1 class="front-title">Project information</h1>
<div class="table-wrap"><table class="info">
<tr><th>Project</th><td>{esc(TITLE)}</td></tr>
<tr><th>Document</th><td>{esc(SUBTITLE)}</td></tr>
<tr><th>Scope</th><td>{scope_html}</td></tr>
<tr><th>Edition</th><td>{built:%Y-%m-%d}, generated by <code>tools/build_manual.py</code> from {len(manual.docs)} Markdown files ({diagrams} diagrams, {shots} screenshots)</td></tr>
<tr><th>Commands verified</th><td>{esc(run_at) or "see Annex A"} (Annex A, <i>Command verification log</i>)</td></tr>
<tr><th>Author / owner</th><td>To be filled in by the owner.</td></tr>
<tr><th>Credentials</th><td>None reproduced. Files and constants that hold credentials are named; their values are not.</td></tr>
<tr><th>Source of truth</th><td>The Markdown files of this manual. Edit them, not this PDF, and build again (11.3 Maintenance guide).</td></tr>
</table></div>
<h2>Code documented</h2>
<div class="table-wrap"><table><thead><tr><th>Repository</th><th>Branch</th><th>Commit</th><th>Commit date</th></tr></thead><tbody>{"".join(repos)}</tbody></table></div>
<h2>Status marks</h2>
{mark_rows}
</section>
"""


def cover_html(manual: Manual, built: dt.datetime) -> str:
    art = ""
    overview = next((f for f in manual.figures if f.kind == "diagram" and f.svg is not None), None)
    if overview is not None:
        w, h = overview.svg["width"], overview.svg["height"]
        s = min(1.0, 655 / w, 330 / h)
        art = (f'<div class="art">{svg_fixed(overview.svg["svg_html"].replace(overview.svg["id"], overview.svg["id"] + "c"), w * s, h * s)}'
               f'<p>Figure {overview.number} ({esc(overview.doc.label)}).</p></div>')
    return f"""<section class="cover"><div class="band"><p class="kicker">System manual</p><h1>{esc(TITLE)}</h1>
<p class="sub">{esc(SUBTITLE)}</p></div>{art}
<table class="meta">
<tr><th>Edition</th><td>{built:%Y-%m-%d} \u2014 generated from the Markdown sources</td></tr>
<tr><th>Code documented</th><td>{len(CFG["repos"])} GitHub repositories (revisions listed under Project information)</td></tr>
<tr><th>Author</th><td>To be filled in by the owner</td></tr>
</table></section>
"""


def build_pdf_html(manual: Manual, built: dt.datetime, pages: dict | None) -> str:
    toc = "".join(toc_row(lv, num, t, target, pages) for lv, num, t, target in toc_entries(manual))
    def short(s: str, n: int = 150) -> str:
        return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + " \u2026"

    lof = "".join(toc_row(1, f.number, short(plain(f.caption_tokens) or f.alt), f.fid, pages)
                  for f in manual.figures)
    anchors = (["pi", "toc", "lof"] + [c.cid for c in manual.chapters] + [g.gid for g in manual.groups.values()]
               + [d.did for d in manual.docs] + [h.hid for d in manual.docs for h in d.headings if h.level <= 2]
               + [f.fid for f in manual.figures])
    hidden = "".join(f'<a href="#{a}">.</a>' for a in anchors)
    pyg = HtmlFormatter(style="default").get_style_defs(".hl")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{esc(RUNNING_TITLE)}</title>
<style>{PDF_CSS}
{pyg}
.hl{{background:#f6f8fa}}</style></head>
<body>
{cover_html(manual, built)}
{info_html(manual, built)}
<section class="front" id="toc"><h1 class="front-title">Contents</h1><div class="toc">{toc}</div></section>
<section class="front" id="lof"><h1 class="front-title">List of figures</h1><div class="toc lof">{lof}</div></section>
{body_html(manual, "pdf", pages)}
<div class="anchors">{hidden}</div>
</body></html>
"""


def print_pdf(html_path: Path, pdf_path: Path) -> None:
    r = subprocess.run(["node", str(HERE / "print_pdf.js"), str(html_path), str(pdf_path)], cwd=ROOT,
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"printing the PDF failed:\n{r.stdout}\n{r.stderr}")


def page_map(pdf_path: Path) -> dict[str, tuple[int, float, float]]:
    import pymupdf
    with pymupdf.open(pdf_path) as pdf:
        out = {}
        for name, d in pdf.resolve_names().items():
            if d.get("page", -1) >= 0:
                x, y = d.get("to", (0, 0))
                out[name] = (d["page"], x, pdf[d["page"]].rect.height - y)
        return out


def font_file() -> str | None:
    try:
        r = subprocess.run(["fc-match", "-f", "%{file}", "Liberation Sans:style=Regular"], capture_output=True, text=True)
        p = r.stdout.strip()
        return p if p.lower().endswith((".ttf", ".otf")) and Path(p).exists() else None
    except OSError:
        return None


def finish_pdf(raw: Path, out: Path, manual: Manual, pages: dict, built: dt.datetime) -> dict:
    import pymupdf
    pdf = pymupdf.open(raw)
    n = pdf.page_count
    # drop the helper links at the end that only create the named destinations
    last = pdf[n - 1]
    hidden_ids = {d.did for d in manual.docs} | {h.hid for d in manual.docs for h in d.headings if h.level <= 2}
    for lk in last.get_links():
        if lk.get("nameddest") in hidden_ids and lk["from"].height < 8 and lk["from"].y0 > last.rect.height - 80:
            last.delete_link(lk)
    for lk in last.get_links():
        if lk.get("nameddest") in hidden_ids and lk["from"].height <= 1.5:
            last.delete_link(lk)

    # running header and footer
    ff = font_file()
    fontname, kw = ("LibSans", {"fontfile": ff}) if ff else ("helv", {})
    measure = pymupdf.Font(fontfile=ff) if ff else pymupdf.Font("helv")
    title = RUNNING_TITLE if ff else RUNNING_TITLE.replace("\u2014", "-")
    sections = [(pages[k][0], label) for k, label in
                [("pi", "Project information"), ("toc", "Contents"), ("lof", "List of figures"),
                 (manual.readme.did, "About this manual")] if k in pages]
    sections += [(pages[c.cid][0], c.label) for c in manual.chapters if c.cid in pages]
    sections += [(pages[d.did][0], f"Annex {d.chapter} \u2014 {d.label}") for d in manual.annexes if d.did in pages]
    sections.sort()
    grey, rule = (0.36, 0.39, 0.43), (0.78, 0.82, 0.86)
    mm = 72 / 25.4
    for i in range(1, n):
        page = pdf[i]
        w, h = page.rect.width, page.rect.height
        label = next((lab for p, lab in reversed(sections) if p <= i), "")
        if not ff:
            label = label.replace("\u2014", "-")
        left, right = 16 * mm, w - 16 * mm
        page.draw_line((left, 14 * mm), (right, 14 * mm), color=rule, width=0.5)
        page.draw_line((left, h - 13 * mm), (right, h - 13 * mm), color=rule, width=0.5)
        page.insert_text((left, 11.5 * mm), title, fontsize=7.5, fontname=fontname, color=grey, **kw)
        page.insert_text((right - measure.text_length(label, 7.5), 11.5 * mm), label, fontsize=7.5,
                         fontname=fontname, color=grey, **kw)
        foot_l = f"Edition {built:%Y-%m-%d} \u00b7 generated from the Markdown sources"
        foot_r = f"Page {i + 1} of {n}"
        page.insert_text((left, h - 8.5 * mm), foot_l, fontsize=7.5, fontname=fontname, color=grey, **kw)
        page.insert_text((right - measure.text_length(foot_r, 7.5), h - 8.5 * mm), foot_r, fontsize=7.5,
                         fontname=fontname, color=grey, **kw)

    # bookmarks
    toc = []

    def mark(level: int, title: str, key: str) -> None:
        if key in pages:
            p, x, y = pages[key]
            toc.append([level, title, p + 1, {"kind": pymupdf.LINK_GOTO, "page": p, "to": pymupdf.Point(x, y), "zoom": 0}])

    def doc_marks(d: Doc, level: int, title: str) -> None:
        mark(level, title, d.did)
        for hd in d.headings:
            if hd.level == 2:
                mark(level + 1, hd.text, hd.hid)

    toc.append([1, "Cover", 1])
    mark(1, "Project information", "pi")
    mark(1, "Contents", "toc")
    mark(1, "List of figures", "lof")
    doc_marks(manual.readme, 1, "About this manual")
    for ch in manual.chapters:
        mark(1, ch.label, ch.cid)
        for item in ch.items:
            if isinstance(item, Group):
                mark(2, item.label, item.gid)
                for d in item.docs:
                    doc_marks(d, 3, " ".join(x for x in entry_title(d) if x))
            else:
                doc_marks(item, 2, " ".join(x for x in entry_title(item) if x))
    for d in manual.annexes:
        doc_marks(d, 1, f"Annex {d.chapter} \u2014 {d.label}")
    prev = 0
    for item in toc:  # a level may only go one deeper than the one before it
        item[0] = min(item[0], prev + 1)
        prev = item[0]
    pdf.set_toc(toc)
    pdf.set_metadata({"title": RUNNING_TITLE, "subject": SUBTITLE, "author": "",
                      "keywords": "IIoT, multi-agent system, MQTT, digital twin, Dobot Nova 2, ONIX AMR, Arduino Opta",
                      "creator": "tools/build_manual.py (Chromium, PyMuPDF)", "producer": "PyMuPDF",
                      "creationDate": pymupdf.get_pdf_now(), "modDate": pymupdf.get_pdf_now()})
    pdf.set_page_labels([{"startpage": 0, "prefix": "", "style": "D", "firstpagenum": 1}])
    try:
        pdf.subset_fonts()
    except Exception as exc:  # pragma: no cover - depends on the PyMuPDF build
        note(f"font subsetting skipped: {exc}")
    pdf.save(out, garbage=4, deflate=True, use_objstms=1)
    stats = {"pages": n, "bookmarks": len(toc), "landscape pages": sum(1 for p in pdf if p.rect.width > p.rect.height)}
    pdf.close()
    return stats


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------


def main() -> int:
    global M
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--html-only", action="store_true", help="build the HTML edition only")
    ap.add_argument("--mermaid-js", default="", help="path to mermaid.min.js (default: $MERMAID_JS or node_modules)")
    ap.add_argument("--keep-temp", action="store_true", help="keep the intermediate files and print where they are")
    args = ap.parse_args()
    if not shutil.which("node"):
        sys.exit("Node.js is needed to render the diagrams and to print the PDF")

    built = dt.datetime.now(dt.timezone.utc)
    tmp = Path(tempfile.mkdtemp(prefix="build_manual_"))
    try:
        M = collect()
        render_diagrams(M, args.mermaid_js, tmp)
        rows = export_diagrams(M)
        if fill_diagram_index(rows):
            print("updated the diagram index in", (DIAGRAM_DIR / "README.md").relative_to(ROOT))
            parse_doc(M.by_path[(DIAGRAM_DIR / "README.md").resolve()])
        OUT_DIR.mkdir(exist_ok=True)

        page = build_html(M, built)
        html_out = OUT_DIR / f"{OUT_STEM}.html"
        html_out.write_text(page, encoding="utf-8")
        ids = re.findall(r'\sid="([^"]+)"', page)
        counted: dict[str, int] = defaultdict(int)
        for i in ids:
            counted[i] += 1
        dupes = sorted(i for i, c in counted.items() if c > 1)
        idset = set(counted)
        markup = re.sub(r"<script\b.*?</script>", "", page, flags=re.S)
        dangling = sorted({h for h in re.findall(r'href="#([^"]+)"', markup) if h not in idset})
        if dupes:
            note(f"HTML: {len(dupes)} duplicate id(s), e.g. {dupes[:5]}")
        if dangling:
            note(f"HTML: {len(dangling)} link(s) to a missing id, e.g. {dangling[:5]}")
        print(f"HTML  {html_out.relative_to(ROOT)}  {html_out.stat().st_size / 1e6:.1f} MB")

        pdf_stats = {}
        if not args.html_only:
            pages = None
            for attempt in range(1, 4):
                src = tmp / f"print{attempt}.html"
                src.write_text(build_pdf_html(M, built, pages), encoding="utf-8")
                raw = tmp / f"print{attempt}.pdf"
                print_pdf(src, raw)
                new = page_map(raw)
                targets = {t for _, _, _, t in toc_entries(M)} | {f.fid for f in M.figures}
                missing = sorted(t for t in targets if t not in new)
                if missing:
                    note(f"PDF: {len(missing)} contents target(s) not found, e.g. {missing[:5]}")
                stable = pages is not None and all(pages.get(t, (None,))[0] == new.get(t, (None,))[0] for t in targets)
                pages = new
                if stable:
                    break
            else:
                note("PDF: page numbers in the contents did not settle after 3 passes")
            pdf_out = OUT_DIR / f"{OUT_STEM}.pdf"
            pdf_stats = finish_pdf(raw, pdf_out, M, pages, built)
            pdf_stats["passes"] = attempt
            print(f"PDF   {pdf_out.relative_to(ROOT)}  {pdf_out.stat().st_size / 1e6:.1f} MB  "
                  + ", ".join(f"{k} {v}" for k, v in pdf_stats.items()))

        counts = {
            "Markdown files": len(M.docs),
            "chapters": len(M.chapters),
            "diagrams": sum(1 for f in M.figures if f.kind == "diagram"),
            "screenshots": sum(1 for f in M.figures if f.kind == "screenshot"),
            "landscape diagrams (PDF)": sum(1 for f in M.figures if f.landscape),
            "headings": sum(len(d.headings) for d in M.docs),
            "tables": sum(1 for d in M.docs for t in d.tokens if t.type == "table_open"),
            "code blocks": sum(1 for d in M.docs for t in d.tokens if t.type in ("fence", "code_block")
                               and not t.meta.get("figure")),
            "SVG files": len(rows),
        }
        print("; ".join(f"{k}: {v}" for k, v in counts.items()))
        for msg in notes:
            print("NOTE", msg)
        if args.keep_temp:
            print("intermediate files in", tmp)
    finally:
        if not args.keep_temp:
            shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
