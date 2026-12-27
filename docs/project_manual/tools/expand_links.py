#!/usr/bin/env python3
"""Expand source-link shorthand in the manual's Markdown into GitHub permalinks.

Authors may write a link target as  @TSA/robot_agent.py#L70  (or @CRA/..., @CONV/...,
@AMR/..., @MANIP/..., @VLA/..., @APP/...; the keys are in manual_config.json).
This script rewrites every such target in place to
    https://github.com/<slug>/blob/<commit>/<path>#L<n>
using the commit currently checked out in the configured repository, so the
Markdown on disk always holds ordinary, working links. Running it twice changes
nothing. Paths with spaces may be written with %20.

GitHub shows Markdown files rendered, where a #L<n> line anchor does nothing, so a
line link to a .md file gets ?plain=1 (also added to such permalinks already in
the files).

    python3 tools/expand_links.py            # all Markdown files of the manual
    python3 tools/expand_links.py FILE...    # only these files
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main(argv: list[str]) -> int:
    cfg = json.loads((HERE / "manual_config.json").read_text(encoding="utf-8"))
    root = (HERE / cfg.get("manual_root", "..")).resolve()
    base, local = {}, {}
    for r in cfg["repos"]:
        sha = subprocess.run(["git", "-C", r["path"], "rev-parse", "HEAD"], capture_output=True, text=True,
                             check=True).stdout.strip()
        base[r["key"]] = (f"https://github.com/{r['slug']}/blob/{sha}/", f"https://github.com/{r['slug']}/tree/{sha}/")
        local[r["key"]] = Path(r["path"])
    pattern = re.compile(r"\(@(" + "|".join(base) + r")/([^)\s]*)\)")

    def plain(rest: str) -> str:
        # a line anchor on a Markdown file only works in GitHub's plain view
        path, sep, frag = rest.partition("#")
        if sep and frag.startswith("L") and path.lower().endswith(".md"):
            return f"{path}?plain=1#{frag}"
        return rest

    def url(m: re.Match) -> str:
        key, rest = m.group(1), m.group(2)
        path = rest.split("#", 1)[0].replace("%20", " ").rstrip("/")
        blob, tree = base[key]
        # directories get a /tree/ link, files (and anything not found locally) a /blob/ link
        if path and (local[key] / path).is_dir():
            return f"({tree}{rest})"
        return f"({blob}{plain(rest)})"

    md_line = re.compile(r"(\(https://github\.com/[^/\s)]+/[^/\s)]+/blob/[0-9a-f]{7,40}/[^)\s?#]+\.md)(#L\d+(?:-L\d+)?\))",
                         re.I)

    files = [Path(a) for a in argv] or [p for p in root.rglob("*.md") if "output" not in p.parts]
    total = 0
    for f in files:
        text = f.read_text(encoding="utf-8")
        new, n = pattern.subn(url, text)
        new, n2 = md_line.subn(lambda m: f"{m.group(1)}?plain=1{m.group(2)}", new)
        n += n2
        if n:
            f.write_text(new, encoding="utf-8")
            total += n
            print(f"{f.relative_to(root) if f.is_absolute() else f}: {n} link(s)")
    print(f"expanded {total} link(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
