"""Inventory of the project's git repositories for the manual.

Why: the manual has to say which branch and commit each chapter describes,
whether the local clone matches GitHub, and how big each code base is.
The output is JSON so the counts in the completion report come from data,
not from memory. Run: python3 inventory_repos.py OUT.json REPO_DIR...
"""
import collections, json, os, subprocess, sys

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", ".pytest_cache"}

def git(repo, *args):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    return r.stdout.strip()

def inventory(repo):
    git(repo, "fetch", "-q", "--all", "--prune")
    branch = git(repo, "branch", "--show-current")
    upstream = git(repo, "rev-parse", "--abbrev-ref", "@{u}") or None
    ahead = behind = None
    if upstream:
        counts = git(repo, "rev-list", "--left-right", "--count", f"{upstream}...HEAD").split()
        if len(counts) == 2:
            behind, ahead = int(counts[0]), int(counts[1])
    remote_branches = [l.split("refs/heads/")[1] for l in git(repo, "ls-remote", "--heads", "origin").splitlines() if "refs/heads/" in l]
    default = git(repo, "symbolic-ref", "--short", "refs/remotes/origin/HEAD").replace("origin/", "") or None
    files = git(repo, "ls-files").splitlines()
    by_ext = collections.Counter()
    lines_by_ext = collections.Counter()
    for f in files:
        ext = os.path.splitext(f)[1].lower() or os.path.basename(f)
        by_ext[ext] += 1
        try:
            with open(os.path.join(repo, f), "rb") as fh:
                data = fh.read()
            if b"\0" not in data[:4096]:
                lines_by_ext[ext] += data.count(b"\n")
        except OSError:
            pass
    return {
        "path": repo,
        "remote": git(repo, "remote", "get-url", "origin"),
        "branch": branch,
        "head": git(repo, "log", "-1", "--format=%h %cs %s"),
        "commits_on_branch": int(git(repo, "rev-list", "--count", "HEAD") or 0),
        "upstream": upstream, "ahead": ahead, "behind": behind,
        "worktree_clean": git(repo, "status", "--porcelain") == "",
        "remote_branches": remote_branches,
        "default_branch": default,
        "tracked_files": len(files),
        "files_by_ext": dict(by_ext.most_common()),
        "lines_by_ext": dict(lines_by_ext.most_common()),
        "files": files,
    }

if __name__ == "__main__":
    out, repos = sys.argv[1], sys.argv[2:]
    data = {os.path.basename(r.rstrip("/")): inventory(r) for r in repos}
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
    for name, d in data.items():
        code = {k: v for k, v in d["lines_by_ext"].items() if k in (".py", ".js", ".ino", ".cpp", ".h", ".sh", ".yml", ".yaml", ".html", ".css", ".ps1", ".bat", ".json", ".md")}
        print(f"== {name}: {d['branch']} @ {d['head'][:60]} | upstream {d['upstream']} ahead {d['ahead']} behind {d['behind']} clean={d['worktree_clean']}")
        print(f"   default={d['default_branch']} remote branches={d['remote_branches']}")
        print(f"   {d['tracked_files']} files; lines: {code}")
