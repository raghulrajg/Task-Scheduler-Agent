#!/usr/bin/env python3
"""Generate the source-code reference parts of the project manual.

The manual's Markdown files are the editable source of truth. This script only
rewrites the blocks it owns, which sit between marker comments:

    <!-- BEGIN GENERATED: <kind> <args> -->
    ...generated text...
    <!-- END GENERATED -->

Kinds:
    functions REPOKEY:path[,REPOKEY:path...]   function/class table of those files
    modules AGxx                               module table for one agent
    module-table                               the full module table (all repositories)
    function-index                             per-repository counts with links to Function_Reference/
    repo-structure                             directory overview of every repository
    baseline                                   repository / branch / commit table
    branches                                   remote branches with ahead/behind counts

It also writes one complete file per repository into
04_Source_Code_Reference/Function_Reference/<repo>.md (fully generated).

Usage (from the manual root or anywhere):
    python3 tools/gen_reference.py [--config tools/manual_config.json] [--check]

--check exits 1 if any generated block or file would change (use it before a
release of the manual to see whether the code moved since the last run).

Only the standard library is used. Nothing in the repositories is modified.
"""
from __future__ import annotations

import argparse
import ast
import fnmatch
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from redact import redact  # noqa: E402

# ----------------------------------------------------------------------------
# configuration
# ----------------------------------------------------------------------------


def load_config(path: Path) -> dict:
    cfg = json.loads(path.read_text(encoding="utf-8"))
    cfg["_dir"] = path.parent
    cfg["manual_root"] = (path.parent / cfg.get("manual_root", "..")).resolve()
    meta_path = path.parent / cfg.get("module_meta", "module_meta.json")
    cfg["meta"] = json.loads(meta_path.read_text(encoding="utf-8"))
    return cfg


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True, text=True).stdout


# ----------------------------------------------------------------------------
# data model
# ----------------------------------------------------------------------------


@dataclass
class Sym:
    name: str                 # qualified name inside the module, e.g. Class.method
    kind: str                 # function | method | class
    line: int
    end: int
    sig: str = ""
    returns: str = ""
    doc: str = ""
    calls: list[str] = field(default_factory=list)
    mqtt: list[str] = field(default_factory=list)
    bases: str = ""
    decorators: list[str] = field(default_factory=list)


@dataclass
class Module:
    repo: dict
    path: str                 # repository-relative path
    lines: int
    lang: str
    doc: str = ""
    syms: list[Sym] = field(default_factory=list)
    is_test: bool = False
    parse_error: str = ""
    agents: list[str] = field(default_factory=list)
    status: str = ""


# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------

def strip_title(text: str) -> str:
    """Drop a leading 'file.py' + '-----' title that many module docstrings start with."""
    lines = (text or "").strip().splitlines()
    if len(lines) >= 2 and lines[1].strip() and set(lines[1].strip()) <= set("-=~"):
        lines = lines[2:]
    return "\n".join(lines).strip()


def first_sentence(text: str, limit: int = 180) -> str:
    text = strip_title(text)
    if not text:
        return ""
    para = text.strip().split("\n\n")[0]
    para = " ".join(line.strip() for line in para.splitlines())
    m = re.match(r"(.{6,}?[.!?])(\s|$)", para)
    s = m.group(1) if m else para
    if len(s) > limit:
        s = s[: limit - 1].rstrip() + "…"
    return s


def first_paragraph(text: str, limit: int = 600) -> str:
    text = strip_title(text)
    if not text:
        return ""
    para = text.strip().split("\n\n")[0]
    para = " ".join(line.strip() for line in para.splitlines())
    if len(para) > limit:
        para = para[: limit - 1].rstrip() + "…"
    return para


def cell(text: str) -> str:
    """Make text safe for a Markdown table cell."""
    t = (text or "").replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ").strip()
    # <placeholder> would be read as an HTML tag and disappear
    return t.replace("<", "&lt;").replace(">", "&gt;")


def code(text: str) -> str:
    """Inline code span safe inside a table cell."""
    if not text:
        return ""
    t = text.replace("|", "\\|").replace("\n", " ")
    tick = "``" if "`" in t else "`"
    pad = " " if "`" in t else ""
    return f"{tick}{pad}{t}{pad}{tick}"


def anchor(text: str) -> str:
    """GitHub-style heading anchor (also used by build_manual.py)."""
    a = text.strip().lower()
    a = re.sub(r"[^\w\- ]", "", a)
    return a.replace(" ", "-")


def permalink(repo: dict, path: str, line: int | None = None, end: int | None = None) -> str:
    url = f"https://github.com/{repo['slug']}/blob/{repo['sha']}/{path.replace(' ', '%20')}"
    if line:
        url += f"#L{line}"
        if end and end != line:
            url += f"-L{end}"
    return url


# ----------------------------------------------------------------------------
# Python extraction
# ----------------------------------------------------------------------------

MQTT_CALLS = {"publish", "subscribe", "unsubscribe", "message_callback_add", "will_set"}


class _CallCollector(ast.NodeVisitor):
    def __init__(self):
        self.calls: list[tuple[str, str]] = []   # (receiver, attr) receiver '' for bare names
        self.mqtt: list[str] = []

    def visit_Call(self, node: ast.Call):
        f = node.func
        if isinstance(f, ast.Name):
            self.calls.append(("", f.id))
        elif isinstance(f, ast.Attribute):
            recv = ""
            if isinstance(f.value, ast.Name):
                recv = f.value.id
            elif isinstance(f.value, ast.Attribute) and isinstance(f.value.value, ast.Name) \
                    and f.value.value.id in ("self", "cls"):
                recv = "self." + f.value.attr
            self.calls.append((recv, f.attr))
            if f.attr in MQTT_CALLS:
                arg = node.args[0] if node.args else None
                if arg is None:
                    for kw in node.keywords:
                        if kw.arg in ("topic", "sub"):
                            arg = kw.value
                txt = ast.unparse(arg) if arg is not None else "?"
                if len(txt) > 60:
                    txt = txt[:57] + "..."
                self.mqtt.append(f"{f.attr} {txt}")
        self.generic_visit(node)


def _sig(fn: ast.FunctionDef | ast.AsyncFunctionDef, secret_re: re.Pattern) -> str:
    a = fn.args
    parts: list[str] = []

    def fmt(arg: ast.arg, default):
        s = arg.arg
        if arg.annotation is not None:
            s += ": " + ast.unparse(arg.annotation)
        if default is not None:
            d = ast.unparse(default)
            if secret_re.search(arg.arg.upper()):
                d = "…"
            if len(d) > 28:
                d = d[:25] + "..."
            s += "=" + d
        return s

    pos = list(a.posonlyargs) + list(a.args)
    defaults = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
    for arg, d in zip(pos, defaults):
        if arg.arg in ("self", "cls"):
            continue
        parts.append(fmt(arg, d))
    if a.vararg:
        parts.append("*" + a.vararg.arg)
    elif a.kwonlyargs:
        parts.append("*")
    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
        parts.append(fmt(arg, d))
    if a.kwarg:
        parts.append("**" + a.kwarg.arg)
    s = "(" + ", ".join(parts) + ")"
    if len(s) > 90:
        s = s[:87] + "...)"
    return s


def parse_python(mod: Module, src: str, secret_re: re.Pattern) -> None:
    try:
        tree = ast.parse(src)
    except SyntaxError as exc:  # pragma: no cover - reported in the output
        mod.parse_error = f"{exc.msg} (line {exc.lineno})"
        return
    mod.doc = ast.get_docstring(tree) or ""

    src_lines = src.splitlines()

    def comment_doc(node) -> str:
        first = min([node.lineno] + [d.lineno for d in node.decorator_list]) - 1
        out: list[str] = []
        j = first - 1
        while j >= 0 and src_lines[j].strip().startswith("#"):
            t = src_lines[j].strip().lstrip("#").strip()
            if t and not is_banner(t):
                out.insert(0, t)
            j -= 1
        return first_sentence(" ".join(out), 160)

    def handle_fn(node, prefix: str, kind: str):
        cc = _CallCollector()
        for stmt in node.body:
            cc.visit(stmt)
        mod.syms.append(Sym(
            name=prefix + node.name, kind=kind, line=node.lineno,
            end=getattr(node, "end_lineno", node.lineno) or node.lineno,
            sig=_sig(node, secret_re),
            returns=ast.unparse(node.returns) if node.returns is not None else "",
            doc=first_sentence(ast.get_docstring(node) or "") or comment_doc(node),
            decorators=[ast.unparse(d) for d in node.decorator_list],
            calls=[f"{r}|{a}" for r, a in cc.calls],
            mqtt=sorted(set(cc.mqtt)),
        ))

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            handle_fn(node, "", "function")
        elif isinstance(node, ast.ClassDef):
            mod.syms.append(Sym(
                name=node.name, kind="class", line=node.lineno,
                end=getattr(node, "end_lineno", node.lineno) or node.lineno,
                doc=first_sentence(ast.get_docstring(node) or ""),
                bases=", ".join(ast.unparse(b) for b in node.bases),
                decorators=[ast.unparse(d) for d in node.decorator_list],
            ))
            for sub in node.body:
                if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    handle_fn(sub, node.name + ".", "method")
    # remember import aliases for call resolution
    aliases: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for al in node.names:
                aliases[al.asname or al.name.split(".")[0]] = al.name
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            for al in node.names:
                aliases[al.asname or al.name] = node.module + "." + al.name
        elif isinstance(node, ast.ImportFrom) and node.level > 0:
            base = (node.module or "")
            for al in node.names:
                aliases[al.asname or al.name] = ("." * node.level) + base + "." + al.name
    mod._aliases = aliases  # type: ignore[attr-defined]


# ----------------------------------------------------------------------------
# other languages (light, regex based)
# ----------------------------------------------------------------------------

C_FUNC = re.compile(
    r"^(?:static\s+|inline\s+)*(?:const\s+)?"
    r"(void|bool|int|long|unsigned(?:\s+\w+)?|float|double|char\s*\*?|String|uint\d+_t|int\d+_t|size_t|[A-Z][A-Za-z0-9_]*)"
    r"\s+\**([A-Za-z_]\w*)\s*\(([^;{)]*)\)\s*\{?\s*$")
DART_CLASS = re.compile(r"^\s*(?:abstract\s+)?class\s+(\w+)(?:\s+extends\s+([\w<>, ]+))?")
DART_METHOD = re.compile(
    r"^\s{2,}(?:static\s+|@override\s+)?(?:Future<[^>]*>|Stream<[^>]*>|void|Widget|String|bool|int|double|"
    r"[A-Z]\w*(?:<[^>]*>)?\??)\s+(\w+)\s*\(([^)]*)\)?\s*(?:async\s*)?[{=]?")
JS_FUNC = re.compile(r"^\s*(?:async\s+)?function\s+(\w+)\s*\(([^)]*)\)")
JS_ARROW = re.compile(r"^\s*(?:const|let)\s+(\w+)\s*=\s*(?:async\s*)?\(([^)]*)\)\s*=>")


def leading_comment(lines: list[str]) -> str:
    out: list[str] = []
    in_block = False
    for raw in lines[:60]:
        s = raw.strip()
        if not out and not s:
            continue
        if s.startswith("/*") or in_block:
            in_block = not s.endswith("*/")
            s = s.lstrip("/*").rstrip("*/").strip(" *")
            if s and not set(s) <= set("=-*_ "):
                out.append(s)
            continue
        if s.startswith("//"):
            s = s.lstrip("/").strip()
            if s and not set(s) <= set("=-*_ "):
                out.append(s)
            continue
        break
    return " ".join(out)


def is_banner(t: str) -> bool:
    """True for decorative section comments such as '---- MQTT ----'."""
    return bool(re.match(r"^[-=*_#~]{3,}", t) or re.search(r"[-=*_#~]{4,}$", t) or set(t) <= set("=-*_#~ "))


def comment_above(lines: list[str], idx: int) -> str:
    out: list[str] = []
    j = idx - 1
    while j >= 0 and lines[j].strip().startswith("//"):
        t = lines[j].strip().lstrip("/").strip()
        if t and not is_banner(t):
            out.insert(0, t)
        j -= 1
    return first_sentence(" ".join(out), 140)


def parse_regex(mod: Module, src: str) -> None:
    lines = src.splitlines()
    mod.doc = leading_comment(lines)
    if mod.lang == "ino":
        for i, line in enumerate(lines):
            m = C_FUNC.match(line)
            if m and m.group(2) not in ("if", "while", "for", "switch", "return"):
                end = i + 1
                depth = 0
                started = False
                for k in range(i, min(len(lines), i + 400)):
                    depth += lines[k].count("{") - lines[k].count("}")
                    if "{" in lines[k]:
                        started = True
                    if started and depth <= 0:
                        end = k + 1
                        break
                sig = "(" + " ".join(m.group(3).split()) + ")"
                mod.syms.append(Sym(name=m.group(2), kind="function", line=i + 1, end=end,
                                    sig=sig, returns=m.group(1), doc=comment_above(lines, i)))
    elif mod.lang == "dart":
        cls = ""
        for i, line in enumerate(lines):
            m = DART_CLASS.match(line)
            if m:
                cls = m.group(1)
                mod.syms.append(Sym(name=cls, kind="class", line=i + 1, end=i + 1,
                                    bases=m.group(2) or "", doc=comment_above(lines, i)))
                continue
            m = DART_METHOD.match(line)
            if m and cls and m.group(1) not in ("if", "for", "while", "switch", "return"):
                mod.syms.append(Sym(name=f"{cls}.{m.group(1)}", kind="method", line=i + 1, end=i + 1,
                                    sig="(" + " ".join((m.group(2) or "").split())[:80] + ")",
                                    doc=comment_above(lines, i)))
    elif mod.lang == "js":
        for i, line in enumerate(lines):
            m = JS_FUNC.match(line) or JS_ARROW.match(line)
            if m:
                mod.syms.append(Sym(name=m.group(1), kind="function", line=i + 1, end=i + 1,
                                    sig="(" + " ".join(m.group(2).split()) + ")",
                                    doc=comment_above(lines, i)))


# ----------------------------------------------------------------------------
# repository scan
# ----------------------------------------------------------------------------

def classify(cfg: dict, repo_key: str, path: str) -> tuple[list[str], str]:
    target = f"{repo_key}:{path}"
    for pattern, agents, status in cfg["meta"]["rules"]:
        if fnmatch.fnmatchcase(target, pattern):
            return agents, status
    return [], ""


def own_prefix(root: Path) -> str:
    """This manual's folder relative to a repository checkout, with a trailing slash, or "" when the
    manual is not inside that checkout."""
    try:
        rel = HERE.parent.relative_to(root.resolve()).as_posix()
    except ValueError:
        return ""
    return "" if rel == "." else rel + "/"


def scan(cfg: dict) -> list[Module]:
    secret_re = re.compile(cfg["secret_name_pattern"])
    skip = set(cfg["skip_dirs"])
    modules: list[Module] = []
    for repo in cfg["repos"]:
        root = Path(repo["path"])
        repo["sha"] = git(root, "rev-parse", "HEAD").strip()
        repo["short"] = repo["sha"][:7]
        repo["date"] = git(root, "log", "-1", "--format=%cs").strip()
        repo["branch"] = git(root, "rev-parse", "--abbrev-ref", "HEAD").strip()
        tracked = [p for p in git(root, "ls-files", "-z").split("\0") if p]
        own = own_prefix(root)
        if own:  # the manual is committed inside this repository: its files are not project source
            tracked = [p for p in tracked if not p.startswith(own)]
        repo["tracked"] = tracked
        for rel in sorted(tracked):
            parts = rel.split("/")
            if any(p in skip for p in parts[:-1]):
                continue
            if not any(fnmatch.fnmatch(parts[-1], g) for g in cfg["source_globs"]):
                continue
            full = root / rel
            if not full.is_file():
                continue
            src = full.read_text(encoding="utf-8", errors="replace")
            lang = {"py": "python", "ino": "ino", "dart": "dart", "js": "js"}[rel.rsplit(".", 1)[-1]]
            name = parts[-1]
            mod = Module(repo=repo, path=rel, lines=src.count("\n") + (0 if src.endswith("\n") else 1),
                         lang=lang,
                         is_test=name.startswith("test_") or name == "conftest.py" or "/tests/" in "/" + rel)
            if lang == "python":
                parse_python(mod, src, secret_re)
            else:
                parse_regex(mod, src)
            mod.agents, mod.status = classify(cfg, repo["key"], rel)
            modules.append(mod)
    resolve_calls(modules)
    return modules


COMMON = {"get", "set", "items", "keys", "values", "append", "extend", "pop", "update", "join", "split",
          "strip", "format", "copy", "read", "write", "open", "close", "run", "start", "stop", "send",
          "recv", "connect", "loop_start", "loop_stop", "publish", "subscribe", "info", "warning", "error",
          "debug", "exception", "put", "put_nowait", "get_nowait", "wait", "is_set", "clear", "add", "remove",
          "sort", "encode", "decode", "lower", "upper", "replace", "startswith", "endswith", "__init__"}


def resolve_calls(modules: list[Module]) -> None:
    """Turn raw (receiver, name) call records into in-repository references."""
    by_repo: dict[str, dict[str, Module]] = {}
    for m in modules:
        if m.lang != "python":
            continue
        dotted = m.path[:-3].replace("/", ".")
        if dotted.endswith(".__init__"):
            dotted = dotted[: -len(".__init__")]
        by_repo.setdefault(m.repo["key"], {})[dotted] = m
    for m in modules:
        if m.lang != "python":
            continue
        repo_mods = by_repo[m.repo["key"]]
        top_funcs = {s.name for s in m.syms if s.kind == "function"}
        classes = {s.name for s in m.syms if s.kind == "class"}
        aliases = getattr(m, "_aliases", {})
        pkg = m.path[:-3].replace("/", ".").rsplit(".", 1)[0] if "/" in m.path else ""

        def module_of(target: str) -> tuple[Module | None, str]:
            # target like 'pkg.mod.name' or '.mod.name'
            if target.startswith("."):
                level = len(target) - len(target.lstrip("."))
                base = pkg.split(".") if pkg else []
                base = base[: len(base) - (level - 1)] if level > 1 else base
                target = ".".join([*base, target.lstrip(".")]).strip(".")
            mod_name, _, name = target.rpartition(".")
            if mod_name in repo_mods:
                return repo_mods[mod_name], name
            if target in repo_mods:
                return repo_mods[target], ""
            return None, ""

        for s in m.syms:
            if s.kind == "class":
                continue
            cls = s.name.split(".")[0] if s.kind == "method" else ""
            methods = {x.name.split(".", 1)[1] for x in m.syms if x.kind == "method" and x.name.startswith(cls + ".")} if cls else set()
            out: list[str] = []
            for raw in s.calls:
                recv, name = raw.split("|", 1)
                ref = ""
                if recv in ("self", "cls") and name in methods:
                    ref = f"{cls}.{name}"
                elif recv == "" and name in top_funcs:
                    ref = name
                elif recv == "" and name in classes:
                    ref = name
                elif recv == "" and name in aliases:
                    mm, nm = module_of(aliases[name])
                    if mm is not None and nm:
                        ref = f"{mm.path}:{nm}"
                elif recv and recv in aliases and not recv.startswith("self."):
                    mm, _ = module_of(aliases[recv] + ".x")
                    if mm is None:
                        mm, _ = module_of(aliases[recv])
                    if mm is not None and name not in COMMON:
                        if any(x.name == name for x in mm.syms):
                            ref = f"{mm.path}:{name}"
                if ref and ref not in out and ref != s.name:
                    out.append(ref)
            s.calls = out


# ----------------------------------------------------------------------------
# rendering
# ----------------------------------------------------------------------------

def agents_md(cfg: dict, agents: list[str], rel_to: str) -> str:
    out = []
    for a in agents:
        info = cfg["meta"]["agents"].get(a)
        if not info:
            continue
        target = os.path.relpath(
            cfg["manual_root"] / "03_Agent_Documentation/Individual_Agent_Manuals" / info["file"],
            (cfg["manual_root"] / rel_to).parent)
        out.append(f"[{a}]({target})")
    return ", ".join(out) if out else "—"


def status_md(cfg: dict, status: str) -> str:
    return cfg["meta"]["status_labels"].get(status, status or "—")


def symbol_table(cfg: dict, mod: Module, compact_tests: bool = True) -> str:
    repo = mod.repo
    if mod.parse_error:
        return f"*Could not parse: {mod.parse_error}*\n"
    if mod.is_test and compact_tests:
        tests = [s for s in mod.syms if s.kind in ("function", "method")]
        if not tests:
            return "*No functions.*\n"
        items = ", ".join(f"[{code(s.name)}]({permalink(repo, mod.path, s.line)})" for s in tests)
        return f"{len(tests)} test functions and helpers: {items}\n"
    if not mod.syms:
        return "*No functions or classes (module-level code only).*\n"
    rows = ["| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |",
            "|---|---|---|---|---|---|---|"]
    for s in mod.syms:
        lines = f"[{s.line}–{s.end}]({permalink(repo, mod.path, s.line, s.end)})" if s.end != s.line \
            else f"[{s.line}]({permalink(repo, mod.path, s.line)})"
        if s.kind == "class":
            name = f"**class {code(s.name)}**"
            inputs = cell(f"bases: {s.bases}") if s.bases else ""
            out = ""
        else:
            name = code(s.name)
            inputs = code(s.sig)
            out = code(s.returns) if s.returns else ""
        calls = ", ".join(code(c.split(":", 1)[-1] if c.startswith(mod.path + ":") else c) for c in s.calls[:8])
        if len(s.calls) > 8:
            calls += f" (+{len(s.calls) - 8})"
        mqtt = "<br>".join(code(x) for x in s.mqtt[:4])
        deco = (" " + " ".join(code("@" + d) for d in s.decorators[:2])) if s.decorators else ""
        rows.append(f"| {name}{deco} | {lines} | {inputs} | {out} | {cell(s.doc)} | {calls} | {mqtt} |")
    return "\n".join(rows) + "\n"


def module_header(cfg: dict, mod: Module, rel_to: str, level: str = "###") -> str:
    repo = mod.repo
    doc = first_paragraph(mod.doc)
    counts = (f"{sum(1 for s in mod.syms if s.kind == 'class')} classes, "
              f"{sum(1 for s in mod.syms if s.kind == 'method')} methods, "
              f"{sum(1 for s in mod.syms if s.kind == 'function')} functions")
    head = f"{level} `{mod.path}`\n\n"
    meta = (f"{mod.lines} lines · {counts} · [source at {repo['short']}]({permalink(repo, mod.path)}) · "
            f"agents: {agents_md(cfg, mod.agents, rel_to)} · status: {status_md(cfg, mod.status)}\n")
    body = f"\n> {cell(doc)}\n" if doc else ""
    return head + meta + body + "\n"


def render_function_reference(cfg: dict, modules: list[Module], repo: dict) -> str:
    rel_to = f"{cfg['function_reference_dir']}/{repo['name']}.md"
    mods = [m for m in modules if m.repo is repo]
    n_cls = sum(1 for m in mods for s in m.syms if s.kind == "class")
    n_meth = sum(1 for m in mods for s in m.syms if s.kind == "method")
    n_fn = sum(1 for m in mods for s in m.syms if s.kind == "function")
    n_lines = sum(m.lines for m in mods)
    out = [f"# Function reference: {repo['name']}\n",
           f"> **Generated** by `tools/gen_reference.py`. Do not edit by hand; run the generator again instead.  \n"
           f"> Source: [`{repo['slug']}`](https://github.com/{repo['slug']}) branch `{repo['branch']}` at commit "
           f"[`{repo['short']}`](https://github.com/{repo['slug']}/tree/{repo['sha']}) ({repo['date']}).  \n"
           f"> {len(mods)} source files · {n_lines:,} lines · {n_cls} classes · {n_meth} methods · {n_fn} functions. "
           f"Line links open the exact lines on GitHub at that commit.\n",
           "How to read the tables: **Inputs** is the call signature without `self` (default values that look like "
           "secrets are shown as `…`). **Output** is the return annotation, empty when the code has none. "
           "**Calls in this repository** lists functions of the same repository that the body calls (static analysis; "
           "dynamic calls are not seen). **MQTT** lists `publish`/`subscribe` calls in the body with their topic expression. "
           "Test files are listed compactly.\n",
           "## Files\n"]
    for m in mods:
        out.append(f"- [`{m.path}`](#{anchor(m.path)}) ({m.lines} lines)")
    out.append("")
    for m in mods:
        out.append(module_header(cfg, m, rel_to, level="##"))
        out.append(symbol_table(cfg, m))
    return "\n".join(out)


def render_functions_block(cfg: dict, modules: list[Module], args: str, rel_to: str) -> str:
    out = []
    for spec in args.split(","):
        spec = spec.strip()
        key, _, path = spec.partition(":")
        found = [m for m in modules if m.repo["key"] == key and fnmatch.fnmatchcase(m.path, path)]
        if not found:
            out.append(f"*No source file matches `{spec}`.*\n")
            continue
        for m in found:
            out.append(module_header(cfg, m, rel_to, level="####"))
            out.append(symbol_table(cfg, m, compact_tests=True))
    return "\n".join(out)


def render_modules_block(cfg: dict, modules: list[Module], agent: str, rel_to: str) -> str:
    rows = ["| File | Repository | Lines | Main responsibility | Status |", "|---|---|---|---|---|"]
    for m in modules:
        if agent in m.agents:
            rows.append(f"| [{code(m.path)}]({permalink(m.repo, m.path)}) | {m.repo['name']} | {m.lines} | "
                        f"{cell(first_sentence(m.doc, 150))} | {status_md(cfg, m.status)} |")
    return "\n".join(rows) + "\n"


def render_module_table(cfg: dict, modules: list[Module], rel_to: str) -> str:
    out = []
    for repo in cfg["repos"]:
        mods = [m for m in modules if m.repo is repo]
        if not mods:
            continue
        out.append(f"#### {repo['name']} (`{repo['branch']}` @ `{repo['short']}`)\n")
        out.append("| Module | File path | Main responsibility | Connected agents | Status |")
        out.append("|---|---|---|---|---|")
        for m in mods:
            stem = m.path.rsplit("/", 1)[-1]
            modname = stem.rsplit(".", 1)[0]
            out.append(f"| {code(modname)} | [{code(m.path)}]({permalink(repo, m.path)}) | "
                       f"{cell(first_sentence(m.doc, 160)) or '—'} | {agents_md(cfg, m.agents, rel_to)} | "
                       f"{status_md(cfg, m.status)} |")
        out.append("")
    return "\n".join(out)


def render_function_index(cfg: dict, modules: list[Module], rel_to: str) -> str:
    out = ["| Repository | Branch @ commit | Source files | Lines | Classes | Methods | Functions | Reference |",
           "|---|---|---|---|---|---|---|---|"]
    tot = [0, 0, 0, 0, 0]
    for repo in cfg["repos"]:
        mods = [m for m in modules if m.repo is repo]
        if not mods:
            continue
        row = [len(mods), sum(m.lines for m in mods),
               sum(1 for m in mods for s in m.syms if s.kind == "class"),
               sum(1 for m in mods for s in m.syms if s.kind == "method"),
               sum(1 for m in mods for s in m.syms if s.kind == "function")]
        tot = [a + b for a, b in zip(tot, row)]
        target = os.path.relpath(cfg["manual_root"] / cfg["function_reference_dir"] / f"{repo['name']}.md",
                                 (cfg["manual_root"] / rel_to).parent)
        out.append(f"| {repo['name']} | `{repo['branch']}` @ `{repo['short']}` | {row[0]} | {row[1]:,} | {row[2]} | "
                   f"{row[3]} | {row[4]} | [{repo['name']}.md]({target}) |")
    out.append(f"| **Total** | | **{tot[0]}** | **{tot[1]:,}** | **{tot[2]}** | **{tot[3]}** | **{tot[4]}** | |")
    return "\n".join(out) + "\n"


def tree_lines(repo: dict) -> list[str]:
    root = Path(repo["path"])
    counts: dict[str, list[int]] = {}
    top_files: list[tuple[str, int]] = []
    for rel in repo["tracked"]:
        full = root / rel
        try:
            n = sum(1 for _ in full.open("rb")) if full.is_file() and full.stat().st_size < 5_000_000 else 0
        except OSError:
            n = 0
        parts = rel.split("/")
        if len(parts) == 1:
            top_files.append((rel, n))
            continue
        key = parts[0] + "/" + (parts[1] + "/" if len(parts) > 2 else "")
        c = counts.setdefault(key, [0, 0])
        c[0] += 1
        c[1] += n
    lines = [f"{repo['name']}/"]
    dirs = sorted({k.split('/')[0] for k in counts})
    for d in dirs:
        sub = {k: v for k, v in counts.items() if k.split('/')[0] == d}
        total_f = sum(v[0] for v in sub.values())
        total_l = sum(v[1] for v in sub.values())
        lines.append(f"├── {d}/{'':<{max(1, 34 - len(d))}}{total_f:>4} files {total_l:>7} lines")
        subs = sorted(k for k in sub if k.count('/') == 2)
        if len(subs) <= 14:
            for k in subs:
                name = k.split('/')[1]
                lines.append(f"│   ├── {name}/{'':<{max(1, 30 - len(name))}}{sub[k][0]:>4} files {sub[k][1]:>7} lines")
    for f, n in sorted(top_files):
        lines.append(f"├── {f:<{max(36, len(f) + 1)}}{n:>7} lines")
    return lines


def render_repo_structure(cfg: dict) -> str:
    out = []
    for repo in cfg["repos"]:
        out.append(f"#### {repo['name']}\n")
        out.append(f"Branch `{repo['branch']}` at [`{repo['short']}`](https://github.com/{repo['slug']}/tree/{repo['sha']}) "
                   f"({repo['date']}), {len(repo['tracked'])} tracked files. Counts are tracked files only; "
                   f"build output, virtual environments and submodule contents are not counted.\n")
        out.append("```text")
        out.extend(tree_lines(repo))
        out.append("```\n")
    return "\n".join(out)


def render_baseline(cfg: dict) -> str:
    rows = ["| Repository | Local checkout | Branch documented | Commit | Commit date |", "|---|---|---|---|---|"]
    for repo in cfg["repos"]:
        rows.append(f"| [{repo['name']}](https://github.com/{repo['slug']}) | `{repo['path']}` | `{repo['branch']}` | "
                    f"[`{repo['short']}`](https://github.com/{repo['slug']}/commit/{repo['sha']}) | {repo['date']} |")
    return "\n".join(rows) + "\n"


def render_branches(cfg: dict) -> str:
    rows = ["| Repository | Remote branch | Last commit | Date | Ahead / behind the documented commit |",
            "|---|---|---|---|---|"]
    for repo in cfg["repos"]:
        root = Path(repo["path"])
        refs = git(root, "for-each-ref", "--format=%(refname:short)|%(objectname:short)|%(committerdate:short)",
                   "refs/remotes/origin").split("\n")
        for ref in refs:
            if not ref or ref.startswith("origin/HEAD") or ref.count("|") != 2:
                continue
            name, sha, date = ref.split("|")
            if name == "origin":
                continue
            try:
                ahead, behind = git(root, "rev-list", "--left-right", "--count", f"{name}...{repo['sha']}").split()
            except subprocess.CalledProcessError:
                ahead, behind = "?", "?"
            if ahead == "0" and behind == "0":
                continue  # the documented commit itself
            rows.append(f"| {repo['name']} | `{name.removeprefix('origin/')}` | `{sha}` | {date} | +{ahead} / −{behind} |")
    return "\n".join(rows) + "\n"


# ----------------------------------------------------------------------------
# block replacement
# ----------------------------------------------------------------------------

BLOCK = re.compile(r"(<!-- BEGIN GENERATED: (?P<kind>[\w-]+)(?: (?P<args>[^>]*?))? -->\n)(?P<body>.*?)(<!-- END GENERATED -->)",
                   re.S)


def fill_blocks(cfg: dict, modules: list[Module], md_path: Path) -> tuple[str, str]:
    text = md_path.read_text(encoding="utf-8")
    rel_to = str(md_path.relative_to(cfg["manual_root"]))

    def repl(m: re.Match) -> str:
        kind, args = m.group("kind"), (m.group("args") or "").strip()
        if kind == "functions":
            body = render_functions_block(cfg, modules, args, rel_to)
        elif kind == "modules":
            body = render_modules_block(cfg, modules, args, rel_to)
        elif kind == "module-table":
            body = render_module_table(cfg, modules, rel_to)
        elif kind == "function-index":
            body = render_function_index(cfg, modules, rel_to)
        elif kind == "repo-structure":
            body = render_repo_structure(cfg)
        elif kind == "baseline":
            body = render_baseline(cfg)
        elif kind == "branches":
            body = render_branches(cfg)
        else:
            return m.group(0)
        return m.group(1) + redact(body).rstrip("\n") + "\n" + m.group(5)

    return text, BLOCK.sub(repl, text)


def write_symbols(cfg: dict, modules: list[Module], path: Path) -> None:
    data = {"repos": [{k: r[k] for k in ("key", "name", "slug", "sha", "short", "branch", "date", "path")}
                      for r in cfg["repos"]],
            "modules": [{"repo": m.repo["key"], "path": m.path, "lines": m.lines, "lang": m.lang,
                         "agents": m.agents, "status": m.status, "test": m.is_test,
                         "symbols": [{"name": s.name, "kind": s.kind, "line": s.line, "end": s.end} for s in m.syms]}
                        for m in modules]}
    path.write_text(json.dumps(data, indent=1), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", type=Path, default=HERE / "manual_config.json")
    ap.add_argument("--check", action="store_true", help="exit 1 if anything would change; write nothing")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    modules = scan(cfg)
    root = cfg["manual_root"]
    changed: list[str] = []

    fref = root / cfg["function_reference_dir"]
    fref.mkdir(parents=True, exist_ok=True)
    for repo in cfg["repos"]:
        if not any(m.repo is repo for m in modules):
            continue
        target = fref / f"{repo['name']}.md"
        new = redact(render_function_reference(cfg, modules, repo))
        old = target.read_text(encoding="utf-8") if target.exists() else ""
        if new != old:
            changed.append(str(target.relative_to(root)))
            if not args.check:
                target.write_text(new, encoding="utf-8")

    for md in sorted(root.rglob("*.md")):
        if "output" in md.relative_to(root).parts or md.parent == fref:
            continue
        old, new = fill_blocks(cfg, modules, md)
        if new != old:
            changed.append(str(md.relative_to(root)))
            if not args.check:
                md.write_text(new, encoding="utf-8")

    if not args.check:  # next to the configuration used, so a run with another --config leaves this one alone
        write_symbols(cfg, modules, cfg["_dir"] / "symbols.json")

    n_cls = sum(1 for m in modules for s in m.syms if s.kind == "class")
    n_meth = sum(1 for m in modules for s in m.syms if s.kind == "method")
    n_fn = sum(1 for m in modules for s in m.syms if s.kind == "function")
    print(f"scanned {len(modules)} source files in {len(cfg['repos'])} repositories: "
          f"{n_cls} classes, {n_meth} methods, {n_fn} functions")
    errors = [m for m in modules if m.parse_error]
    for m in errors:
        print(f"PARSE ERROR {m.repo['name']}/{m.path}: {m.parse_error}", file=sys.stderr)
    unclassified = [f"{m.repo['key']}:{m.path}" for m in modules if not m.status]
    if unclassified:
        print("unclassified (add a rule to module_meta.json): " + ", ".join(unclassified), file=sys.stderr)
    if changed:
        print(("would change: " if args.check else "updated: ") + ", ".join(changed))
    return 1 if (args.check and changed) or errors else 0


if __name__ == "__main__":
    sys.exit(main())
