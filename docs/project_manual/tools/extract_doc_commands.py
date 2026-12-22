"""Collect the command blocks of every Markdown file in the project's repos.

Why: the manual's command reference may only contain commands that the
project itself documents or that were run and checked. This index records
where each documented command lives (file and line) so the manual can cite it.
Run: python3 extract_doc_commands.py OUT.json NAME=REPO_DIR ...
"""
import json, os, re, subprocess, sys

FENCE = re.compile(r"^(\s*)(```|~~~)\s*([\w+-]*)\s*$")

def blocks(path):
    out, cur, lang, start = [], None, "", 0
    for n, line in enumerate(open(path, encoding="utf-8", errors="replace"), 1):
        m = FENCE.match(line)
        if m and cur is None:
            cur, lang, start = [], m.group(3).lower(), n
        elif m and cur is not None:
            out.append({"line": start, "lang": lang, "text": "".join(cur)})
            cur = None
        elif cur is not None:
            cur.append(line)
    return out

if __name__ == "__main__":
    data = {}
    for spec in sys.argv[2:]:
        name, root = spec.split("=", 1)
        files = subprocess.run(["git", "-C", root, "ls-files", "*.md"], capture_output=True, text=True).stdout.split()
        for f in files:
            if "third_party/" in f:
                continue
            bl = [b for b in blocks(os.path.join(root, f)) if b["lang"] in ("", "bash", "sh", "shell", "console", "powershell", "ps1", "bat", "cmd")]
            if bl:
                data[f"{name}/{f}"] = bl
    json.dump(data, open(sys.argv[1], "w", encoding="utf-8"), indent=1)
    for k, v in data.items():
        print(f"{k}: {len(v)} blocks, {sum(b['text'].count(chr(10)) for b in v)} lines")
