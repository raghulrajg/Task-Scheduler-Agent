#!/usr/bin/env python3
"""Validate the project manual before a release. Read-only: nothing in the
repositories or in the Markdown is changed.

Checks
  links       relative links and #anchors between the manual's files (GitHub heading
              slugs), and images
  permalinks  GitHub /blob/, /tree/ and /commit/ links: the commit is available locally,
              the file or folder exists at that commit, and #L line ranges lie inside it
  shorthand   no unexpanded (@KEY/...) source links are left (run expand_links.py)
  plain-refs  text such as "README L123" or "COMMISSIONING L40-69": the line exists and
              is not blank (heuristic; reported as warnings)
  generated   the generated blocks are up to date (gen_reference.py --check)
  mermaid     every ```mermaid block parses and renders (node tools/mmd_check.js --render;
              needs Node, Playwright with Chromium, and Mermaid 11)
  captions    every diagram is followed by an italic "*Figure: ...*" caption (warning)
  orphans     every Markdown file is linked from another one (warning)
  secrets     no credential value or IP address from the repositories, and no e-mail
              address, appears in the manual, its tools or its outputs (HTML, PDF text).
              Addresses allowed by tools/redact.py (loopback, netmasks, network ranges,
              RFC 5737 documentation addresses) are not reported.
              Findings name the file, the line and the NAME of the matching variable;
              values are never printed or written. Values that are plain words or
              UPPER_SNAKE identifiers are not searched for: they cannot be told apart
              from ordinary text (a credential that is a plain word is weak anyway).

Writes output/manual_validation.md and exits 1 if any check found an error.

    python3 tools/check_manual.py [--no-mermaid] [--mermaid-js PATH]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from redact import addresses  # noqa: E402

CFG = json.loads((HERE / "manual_config.json").read_text(encoding="utf-8"))
ROOT = (HERE / CFG.get("manual_root", "..")).resolve()
REPOS = {r["slug"].lower(): r for r in CFG["repos"]}
KEYS = [r["key"] for r in CFG["repos"]]

errors: dict[str, list[str]] = defaultdict(list)
warnings: dict[str, list[str]] = defaultdict(list)
stats: dict[str, int] = defaultdict(int)


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def md_files() -> list[Path]:
    out = []
    for p in sorted(ROOT.rglob("*.md")):
        parts = p.relative_to(ROOT).parts
        if parts[0] == "output" or "node_modules" in parts:
            continue
        out.append(p)
    return out


# ---------------------------------------------------------------------------
# Markdown helpers
# ---------------------------------------------------------------------------

FENCE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE = re.compile(r"`[^`\n]*`")
LINK = re.compile(r"(!?)\[([^\]\n]*)\]\(([^)\s]+)\)")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
HTML_ID = re.compile(r"<a\s+(?:id|name)=\"([^\"]+)\"")


def prose_lines(text: str) -> list[str]:
    """The file's lines with fenced code blanked out (line numbers are kept)."""
    out, in_fence = [], False
    for line in text.split("\n"):
        if FENCE.match(line):
            in_fence = not in_fence
            out.append("")
            continue
        out.append("" if in_fence else line)
    return out


def slugify(heading: str) -> str:
    """GitHub's heading anchor: rendered text, lower case, punctuation removed, spaces to hyphens."""
    t = re.sub(r"<[^>]+>", "", heading)
    t = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = t.replace("`", "")
    t = re.sub(r"\*+", "", t)
    t = t.strip().lower()
    t = re.sub(r"[^\w\- ]", "", t)
    return t.replace(" ", "-")


@lru_cache(maxsize=None)
def anchors(path: Path) -> frozenset:
    seen: dict[str, int] = defaultdict(int)
    out = set()
    for line in prose_lines(path.read_text(encoding="utf-8")):
        m = HEADING.match(line)
        if m:
            base = slugify(m.group(2))
            n = seen[base]
            seen[base] += 1
            out.add(base if n == 0 else f"{base}-{n}")
        for a in HTML_ID.findall(line):
            out.add(a)
    return frozenset(out)


# ---------------------------------------------------------------------------
# git helpers (repositories are only read)
# ---------------------------------------------------------------------------

def git(repo: dict, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", repo["path"], *args], capture_output=True)


@lru_cache(maxsize=None)
def has_commit(slug: str, sha: str) -> bool:
    return git(REPOS[slug], "cat-file", "-e", f"{sha}^{{commit}}").returncode == 0


@lru_cache(maxsize=None)
def object_type(slug: str, sha: str, path: str) -> str | None:
    spec = f"{sha}:{path}" if path else f"{sha}^{{tree}}"
    r = git(REPOS[slug], "cat-file", "-t", spec)
    return r.stdout.decode().strip() if r.returncode == 0 else None


@lru_cache(maxsize=None)
def line_count(slug: str, sha: str, path: str) -> int:
    data = git(REPOS[slug], "cat-file", "-p", f"{sha}:{path}").stdout.decode("utf-8", "replace")
    if not data:
        return 0
    return data.count("\n") + (0 if data.endswith("\n") else 1)


# ---------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------

GH = re.compile(r"^https://github\.com/([^/\s]+/[^/\s]+)/(blob|tree|commit)/([0-9a-f]{7,40})(?:/([^?#\s]*))?"
                r"(?:\?[^#\s]*)?(?:#L(\d+)(?:-L(\d+))?)?$")


def check_links(files: list[Path]) -> set[Path]:
    targets: set[Path] = set()
    for f in files:
        for ln, line in enumerate(prose_lines(f.read_text(encoding="utf-8")), 1):
            line = INLINE_CODE.sub(lambda m: " " * len(m.group(0)), line)
            if re.search(r"\(@(" + "|".join(KEYS) + r")/", line):
                errors["shorthand"].append(f"{rel(f)}:{ln} unexpanded source link: run tools/expand_links.py")
            for m in LINK.finditer(line):
                target = m.group(3)
                stats["links"] += 1
                if target.startswith(("http://", "https://")):
                    check_url(f, ln, target)
                    continue
                if target.startswith("mailto:"):
                    errors["links"].append(f"{rel(f)}:{ln} mailto link (no e-mail addresses in the manual)")
                    continue
                path, _, frag = target.partition("#")
                dest = f if not path else (f.parent / unquote(path)).resolve()
                if not dest.exists():
                    errors["links"].append(f"{rel(f)}:{ln} broken link: {target}")
                    continue
                try:
                    dest.relative_to(ROOT)
                except ValueError:
                    warnings["links"].append(f"{rel(f)}:{ln} link leaves the manual folder: {target}")
                    continue
                if dest.suffix == ".md":
                    targets.add(dest)
                if frag and dest.suffix == ".md" and frag not in anchors(dest):
                    errors["anchors"].append(f"{rel(f)}:{ln} no heading '#{frag}' in {rel(dest)}")
                stats["internal links"] += 1
    return targets


def check_url(f: Path, ln: int, url: str) -> None:
    m = GH.match(url)
    if not m or m.group(1).lower() not in REPOS:
        stats["external links (not fetched)"] += 1
        return
    slug, kind, sha, path, a, b = m.group(1).lower(), m.group(2), m.group(3), unquote(m.group(4) or ""), m.group(5), m.group(6)
    path = path.rstrip("/")
    stats["permalinks"] += 1
    where = f"{rel(f)}:{ln}"
    if not has_commit(slug, sha):
        warnings["permalinks"].append(f"{where} commit {sha[:7]} of {REPOS[slug]['name']} is not available locally; not checked")
        return
    if kind == "commit":
        return
    typ = object_type(slug, sha, path)
    if typ is None:
        errors["permalinks"].append(f"{where} {REPOS[slug]['name']}@{sha[:7]} has no '{path}'")
        return
    if kind == "tree" and typ != "tree":
        errors["permalinks"].append(f"{where} /tree/ link to a file: {path}")
        return
    if kind == "blob" and typ != "blob":
        errors["permalinks"].append(f"{where} /blob/ link to a folder: {path}")
        return
    if a:
        first, last = int(a), int(b or a)
        n = line_count(slug, sha, path)
        if not 1 <= first <= last <= n:
            errors["permalinks"].append(f"{where} lines L{first}-L{last} outside {REPOS[slug]['name']}/{path} ({n} lines)")
        stats["line ranges checked"] += 1


PLAIN = re.compile(r"(simulation README|conveyor README|amr-agent ReadMe|CRA README|VLA README|manipulator README|"
                   r"TSA README|ReadMe|README|COMMISSIONING|guide)[ ,]+L(\d+)(?:[–-]L?(\d+))?")
AG_REPO = {"AG07": "CONV", "AG08": "CRA", "AG09": "AMR", "AG10": "MANIP", "AG11": "VLA", "AG17": "APP"}


def check_plain_refs(files: list[Path]) -> None:
    by_key = {r["key"]: Path(r["path"]) for r in CFG["repos"]}
    readme = {k: ("ReadMe.md" if (p / "ReadMe.md").exists() and not (p / "README.md").exists() else "README.md")
              for k, p in by_key.items()}
    named = {"simulation README": ("TSA", "simulation/README.md"), "COMMISSIONING": ("TSA", "docs/COMMISSIONING.md"),
             "guide": ("TSA", "docs/COMMISSIONING.md"), "conveyor README": ("CONV", "README.md"),
             "amr-agent ReadMe": ("AMR", "ReadMe.md"), "CRA README": ("CRA", "README.md"),
             "VLA README": ("VLA", "README.md"), "manipulator README": ("MANIP", "README.md"),
             "TSA README": ("TSA", "README.md")}
    for f in files:
        r = rel(f)
        if "Function_Reference" in r:
            continue
        m0 = re.match(r".*/(AG\d\d)_", r)
        default = AG_REPO.get(m0.group(1), "TSA") if m0 else "TSA"
        for ln, line in enumerate(prose_lines(f.read_text(encoding="utf-8")), 1):
            # only plain text: a linked reference is checked through its permalink
            line = LINK.sub("", line)
            for m in PLAIN.finditer(line):
                kind, a = m.group(1), int(m.group(2))
                b = int(m.group(3) or a)
                if kind in named:
                    candidates = [named[kind]]
                else:  # a bare "README": the page's repository, else the TSA README or the simulation README
                    candidates = [(default, readme[default]), ("TSA", "README.md"), ("TSA", "simulation/README.md")]
                stats["plain line references"] += 1
                fits = []
                for key, sub in dict.fromkeys(candidates):
                    path = by_key[key] / sub
                    if path.exists():
                        lines = path.read_text(encoding="utf-8", errors="replace").split("\n")
                        if b <= len(lines) and lines[a - 1].strip():
                            fits.append(f"{key}/{sub}")
                if not fits:
                    tried = ", ".join(f"{k}/{s}" for k, s in dict.fromkeys(candidates))
                    warnings["plain-refs"].append(f"{r}:{ln} '{m.group(0)}' fits none of: {tried} "
                                                  "(out of range or a blank first line)")


def check_generated() -> None:
    r = subprocess.run([sys.executable, str(HERE / "gen_reference.py"), "--check"], capture_output=True, text=True)
    if r.returncode != 0:
        errors["generated"].append("generated blocks are out of date: run tools/gen_reference.py "
                                   f"({(r.stdout + r.stderr).strip().splitlines()[-1:]})")


def check_mermaid(files: list[Path], mermaid_js: str | None) -> None:
    with_diagrams = [f for f in files if "```mermaid" in f.read_text(encoding="utf-8")]
    for f in with_diagrams:  # captions
        lines = f.read_text(encoding="utf-8").split("\n")
        in_m = False
        for i, line in enumerate(lines):
            if not in_m and re.match(r"^```mermaid\s*$", line):
                in_m, start = True, i + 1
                continue
            if in_m and re.match(r"^```\s*$", line):
                in_m = False
                stats["diagrams"] += 1
                nxt = next((x for x in lines[i + 1:] if x.strip()), "")
                if not nxt.startswith("*Figure"):
                    warnings["captions"].append(f"{rel(f)}:{start} diagram without a '*Figure: ...*' caption")
    if mermaid_js is None:
        warnings["mermaid"].append("render check skipped (--no-mermaid)")
        return
    if not shutil.which("node"):
        warnings["mermaid"].append("render check not run: node is not installed")
        return
    env = dict(os.environ)
    if mermaid_js:
        env["MERMAID_JS"] = mermaid_js
    r = subprocess.run(["node", str(HERE / "mmd_check.js"), "--render", *[rel(f) for f in with_diagrams]],
                       cwd=ROOT, capture_output=True, text=True, env=env)
    for line in r.stdout.splitlines():
        if line.startswith("FAIL "):
            errors["mermaid"].append(line[5:])
        elif "diagram(s) checked" in line:
            stats["diagrams rendered"] = int(line.split()[0])
    if r.returncode != 0 and not errors["mermaid"]:
        tail = (r.stderr or r.stdout).strip().splitlines()[-1:] or ["no output"]
        warnings["mermaid"].append(f"render check could not run: {tail[0][:200]}")


def check_orphans(files: list[Path], targets: set[Path]) -> None:
    for f in files:
        if f == ROOT / "README.md" or f in targets:
            continue
        warnings["orphans"].append(f"{rel(f)} is not linked from any other file")


# ---------------------------------------------------------------------------
# secrets
# ---------------------------------------------------------------------------

SECRET_NAME = re.compile(r"(?i)passw|pwd|secret|token|api_?key|apikey|ssid|username|^user$|_user$|cred|totp")
ASSIGN = [
    # NAME = "value", NAME[] = "value", const char NAME[] = "value"
    re.compile(r"(?P<name>[A-Za-z_][\w.]*)\s*(?:\[\s*\])?\s*=\s*[rbf]?(?P<q>[\"'])(?P<val>[^\"'\n]+)(?P=q)"),
    # get("NAME", "value") / getenv('NAME', 'value')
    re.compile(r"[\"'](?P<name>[A-Za-z_]\w*)[\"']\s*,\s*[rbf]?(?P<q>[\"'])(?P<val>[^\"'\n]+)(?P=q)"),
    # "name": "value", name: 'value'
    re.compile(r"[\"']?(?P<name>[A-Za-z_][\w-]*)[\"']?\s*:\s*[rbf]?(?P<q>[\"'])(?P<val>[^\"'\n]+)(?P=q)"),
]
ENV_LINE = re.compile(r"^\s*(?:export\s+)?(?P<name>[A-Za-z_]\w*)=(?P<val>.*)$")
PLACEHOLDER = re.compile(r"(?i)^(changeme|change[-_ ]?me|your[-_ ]?\w*|x{3,}|\*+|<[^>]*>|none|null|true|false|example|"
                         r"password|secret|token|user|username|test|\.\.\.|\$\{?.*|%\w+%)$")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")


def repo_text_files(repo: dict) -> list[tuple[str, str, str]]:
    """(ref, path, text) for every text file at the documented commit, plus files that differ on remote branches."""
    out = []
    head = git(repo, "rev-parse", "HEAD").stdout.decode().strip()
    seen = set()
    wanted = [(head, p) for p in git(repo, "ls-files").stdout.decode().splitlines()]
    for ref in git(repo, "for-each-ref", "--format=%(refname:short)", "refs/remotes/origin").stdout.decode().split():
        if ref.endswith("/HEAD") or ref == "origin":
            continue
        for p in git(repo, "diff", "--name-only", head, ref).stdout.decode().splitlines():
            wanted.append((ref, p))
    # A copy of this manual committed in the repository (on any branch) is the manual itself, not
    # project source: its own settings (secret_name_pattern, …) would otherwise be reported as found.
    paths = {p for _, p in wanted}
    copies = tuple(p.removesuffix("tools/check_manual.py") for p in paths
                   if p.endswith("/tools/check_manual.py") and p.removesuffix("check_manual.py") + "manual_config.json" in paths)
    for ref, p in wanted:
        if (ref, p) in seen or any(part in CFG["skip_dirs"] for part in p.split("/")) or p.startswith(copies):
            continue
        seen.add((ref, p))
        if re.search(r"\.(png|jpe?g|gif|ico|pdf|zip|stl|dae|pt|pth|bin|onnx|db|whl|ttf|woff2?)$", p, re.I):
            continue
        r = git(repo, "cat-file", "-p", f"{ref}:{p}")
        if r.returncode != 0 or len(r.stdout) > 2_000_000 or b"\0" in r.stdout[:4096]:
            continue
        out.append((ref, p, r.stdout.decode("utf-8", "replace")))
    return out


def plain_word(val: str) -> bool:
    s = val.strip()
    return s.isalpha() or re.fullmatch(r"[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+", s) is not None


def collect_secrets() -> tuple[dict[str, str], set[str]]:
    """value -> description (repository, file, line, NAME). Values stay in memory only."""
    values: dict[str, str] = {}
    sources: dict[str, list[str]] = defaultdict(list)
    ips: set[str] = set()
    for repo in CFG["repos"]:
        for ref, path, text in repo_text_files(repo):
            is_env = re.search(r"(^|/)\.env(\.[\w-]+)?$", path) is not None
            for ln, line in enumerate(text.split("\n"), 1):
                ips.update(addresses(line))
                found = []
                if is_env:
                    m = ENV_LINE.match(line)
                    if m:
                        found.append((m.group("name"), m.group("val").split(" #")[0].strip().strip("\"'")))
                for rx in ASSIGN:
                    for m in rx.finditer(line):
                        found.append((m.group("name"), m.group("val")))
                for name, val in found:
                    short = name.split(".")[-1]
                    if not SECRET_NAME.search(short) or len(val) < 4 or PLACEHOLDER.match(val):
                        continue
                    if plain_word(val):
                        stats["plain-word values not searched"] += 1
                        continue
                    if re.fullmatch(r"[\w./-]+/[\w./-]*", val) and "/" in val and not re.search(r"\d", val):
                        continue  # topics and paths, not secrets
                    src = f"{repo['name']} {ref.removeprefix('origin/')[:12]}:{path}:{ln}"
                    if src not in sources[val]:
                        sources[val].append(src)
                    values.setdefault(val, f"value of {short}")
    for val, srcs in sources.items():
        more = f"; also {len(srcs) - 1} other place(s)" if len(srcs) > 1 else ""
        values[val] = f"{values[val]} ({srcs[0]}{more})"
    SOURCES.update(sources)
    return values, ips


SOURCES: dict[str, list[str]] = {}


def scan_targets() -> list[Path]:
    out = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or "node_modules" in p.parts or p.name == "manual_validation.md":
            continue
        if p.suffix.lower() in {".md", ".html", ".htm", ".json", ".js", ".py", ".txt", ".svg", ".css", ".csv", ".pdf"}:
            out.append(p)
    return out


def text_of(p: Path) -> str | None:
    if p.suffix.lower() == ".pdf":
        try:
            import pymupdf  # PyMuPDF
        except ImportError:
            try:
                import fitz as pymupdf  # older PyMuPDF releases
            except ImportError:
                warnings["secrets"].append(f"{rel(p)} not scanned: PyMuPDF is not installed")
                return None
        with pymupdf.open(p) as doc:
            return "\n".join(page.get_text() for page in doc)
    return p.read_text(encoding="utf-8", errors="replace")


def check_secrets() -> None:
    values, ips = collect_secrets()
    stats["credential values from the repositories (not shown)"] = len(values)
    stats["IP addresses from the repositories (not shown)"] = len(ips)
    long_vals = [v for v in values if len(v) >= 8]
    short_vals = [(v, re.compile(r"(?<![\w-])" + re.escape(v) + r"(?![\w-])")) for v in values if len(v) < 8]
    for p in scan_targets():
        text = text_of(p)
        if text is None:
            continue
        stats["files scanned for secrets"] += 1
        for ln, line in enumerate(text.split("\n"), 1):
            where = f"{rel(p)}:{ln}"
            for v in long_vals:
                if v in line:
                    errors["secrets"].append(f"{where} contains the {values[v]}")
            for v, rx in short_vals:
                if rx.search(line):
                    warnings["secrets"].append(f"{where} contains a short value equal to the {values[v]}")
            for s in addresses(line):
                (errors if s in ips else warnings)["secrets"].append(
                    f"{where} contains an IPv4 address{' used in the repositories' if s in ips else ''}")
            for e in EMAIL.finditer(line):
                if e.group(0).lower().endswith((".png", ".svg", ".js")):
                    continue
                errors["secrets"].append(f"{where} contains an e-mail address")


# ---------------------------------------------------------------------------

def write_report(started: dt.datetime) -> Path:
    out = ROOT / "output" / "manual_validation.md"
    out.parent.mkdir(exist_ok=True)
    names = ["links", "anchors", "permalinks", "shorthand", "plain-refs", "generated", "mermaid", "captions",
             "orphans", "secrets"]
    commits = []
    for r in CFG["repos"]:
        sha = git(r, "rev-parse", "--short", "HEAD").stdout.decode().strip()
        branch = git(r, "rev-parse", "--abbrev-ref", "HEAD").stdout.decode().strip()
        commits.append(f"{r['name']} `{branch}` @ `{sha}`")
    n_err = sum(len(v) for v in errors.values())
    n_warn = sum(len(v) for v in warnings.values())
    lines = [
        "# Manual validation report", "",
        f"Generated by `tools/check_manual.py` on {started:%Y-%m-%d %H:%M} UTC. Result: **{'FAIL' if n_err else 'PASS'}** "
        f"({n_err} error(s), {n_warn} warning(s)).", "",
        "Repositories checked against: " + "; ".join(commits) + ".", "",
        "| Check | Errors | Warnings |", "|---|---|---|",
        *[f"| {n} | {len(errors[n])} | {len(warnings[n])} |" for n in names], "",
        "| Counter | Value |", "|---|---|",
        *[f"| {k} | {v} |" for k, v in sorted(stats.items())], "",
        "Secret findings name only the file, the line and the variable whose value matched; values are never shown.", "",
    ]
    for title, store in (("Errors", errors), ("Warnings", warnings)):
        lines += [f"## {title}", ""]
        if not any(store.values()):
            lines += ["None.", ""]
        for n in names:
            if store[n]:
                lines += [f"### {n}", "", *[f"- {x}" for x in store[n]], ""]
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--no-mermaid", action="store_true", help="skip the render check (captions are still checked)")
    ap.add_argument("--mermaid-js", default="", help="path to mermaid.min.js (default: $MERMAID_JS or node_modules)")
    args = ap.parse_args()
    started = dt.datetime.now(dt.timezone.utc)
    files = md_files()
    stats["Markdown files"] = len(files)
    targets = check_links(files)
    check_orphans(files, targets)
    check_plain_refs(files)
    check_generated()
    check_mermaid(files, None if args.no_mermaid else args.mermaid_js)
    check_secrets()
    out = write_report(started)
    n_err = sum(len(v) for v in errors.values())
    n_warn = sum(len(v) for v in warnings.values())
    for n in sorted(set(errors) | set(warnings)):
        print(f"{n:12} errors {len(errors[n]):4}  warnings {len(warnings[n]):4}")
    print(f"{'FAIL' if n_err else 'PASS'}: {n_err} error(s), {n_warn} warning(s); report: {rel(out)}")
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main())
