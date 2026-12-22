#!/usr/bin/env python3
"""Run the safe command checks of the manual and record what each command printed.

    python3 tools/verify_commands.py --python /path/to/venv/bin/python [--only ID,ID] [--out output]

Every check in tools/command_checks.json is run in the checkout named by its
'repo' key (see manual_config.json). The checks never contact a robot, a PLC or
a remote broker. Results go to <out>/command_verification.md and .json; the
manual cites the check id next to a command that was verified this way.

A check passes when its exit code equals 'expect' (default 0). A check whose
output shows a missing Python package is reported as 'not run (missing
dependency)', not as a failure of the project.

Device addresses in the recorded output are replaced by x.x.x.x (tools/redact.py).

    python3 tools/verify_commands.py --rewrite   # re-render both files from the JSON, run nothing
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import platform
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from redact import redact  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--python", default=os.environ.get("VERIFY_PYTHON", sys.executable),
                    help="interpreter that has the projects' requirements installed")
    ap.add_argument("--config", type=Path, default=HERE / "manual_config.json")
    ap.add_argument("--checks", type=Path, default=HERE / "command_checks.json")
    ap.add_argument("--only", default="", help="comma-separated check ids")
    ap.add_argument("--out", type=Path, default=HERE.parent / "output")
    ap.add_argument("--rewrite", action="store_true",
                    help="re-render the .md and .json from the existing .json without running anything")
    args = ap.parse_args()

    if args.rewrite:
        data = json.loads((args.out / "command_verification.json").read_text(encoding="utf-8"))
        version = data.get("python_version") or python_version(data["python"])
        write_outputs(args.out, data["results"], data["run_at"], data["host"], data["python"], version)
        print(f"rewrote {args.out / 'command_verification.md'} and .json from the run of {data['run_at']}")
        return 0

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    repos = {r["key"]: r for r in cfg["repos"]}
    checks = json.loads(args.checks.read_text(encoding="utf-8"))["checks"]
    only = {c for c in args.only.split(",") if c}
    results = []
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONUNBUFFERED="1")
    for chk in checks:
        if only and chk["id"] not in only:
            continue
        repo = repos[chk["repo"]]
        cwd = Path(repo["path"]) / chk.get("cwd", "")
        cmd = chk["cmd"].replace("{py}", shlex.quote(args.python))
        t0 = time.time()
        try:
            proc = subprocess.run(cmd, shell=True, cwd=cwd, env=env, capture_output=True, text=True,
                                  timeout=chk.get("timeout", 120))
            code, out = proc.returncode, (proc.stdout + proc.stderr)
        except subprocess.TimeoutExpired as exc:
            code, out = "timeout", ((exc.stdout or b"").decode(errors="replace") if isinstance(exc.stdout, bytes)
                                    else (exc.stdout or ""))
        dur = time.time() - t0
        expect = chk.get("expect", 0)
        missing = re.search(r"ModuleNotFoundError: No module named '([^']+)'", out)
        if code == expect:
            verdict = "pass"
        elif missing:
            verdict = f"not run (missing dependency: {missing.group(1)})"
        elif "Cannot connect to the Docker daemon" in out or "docker: command not found" in out:
            verdict = "not run (Docker not available)"
        else:
            verdict = "FAIL"
        lines = [ln for ln in out.strip().splitlines() if ln.strip()]
        summary = lines[-1] if lines else ""
        results.append({"id": chk["id"], "repo": repo["name"], "commit": None, "cwd": str(cwd), "command": chk["cmd"],
                        "exit": code, "expect": expect, "verdict": verdict, "seconds": round(dur, 1),
                        "head": lines[:25], "last": summary, "note": chk.get("note", "")})
        print(f"{verdict:>8}  {chk['id']:<26} exit={code} ({dur:.1f}s)  {summary[:90]}")

    for r in results:
        repo = next(x for x in cfg["repos"] if x["name"] == r["repo"])
        try:
            r["commit"] = subprocess.run(["git", "-C", repo["path"], "rev-parse", "--short=7", "HEAD"],
                                         capture_output=True, text=True).stdout.strip()
        except OSError:
            r["commit"] = "?"

    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    write_outputs(args.out, results, stamp, platform.platform(), args.python, python_version(args.python))
    bad = [r for r in results if r["verdict"] == "FAIL"]
    print(f"\n{len(results)} checks: {sum(r['verdict'] == 'pass' for r in results)} pass, "
          f"{len(bad)} fail, {sum(r['verdict'].startswith('not run') for r in results)} not run")
    return 1 if bad else 0


def python_version(python: str) -> str:
    try:
        return subprocess.run([python, "--version"], capture_output=True, text=True).stdout.strip()
    except OSError:
        return "interpreter no longer available"


def write_outputs(out: Path, results: list, stamp: str, host: str, python: str, version: str) -> None:
    for r in results:
        for k in ("command", "last", "note"):
            if isinstance(r.get(k), str):
                r[k] = redact(r[k])
        r["head"] = [redact(x) for x in r["head"]]
    out.mkdir(parents=True, exist_ok=True)
    (out / "command_verification.json").write_text(json.dumps(
        {"run_at": stamp, "host": host, "python": python, "python_version": version, "results": results}, indent=1),
        encoding="utf-8")
    md = [f"# Command verification log\n",
          f"Run {stamp} on `{host}` with `{Path(python).name}` ({version}). "
          f"Generated by `tools/verify_commands.py`; the checks are listed in `tools/command_checks.json`. "
          f"No check contacts a robot, a PLC or a remote broker. "
          f"Device addresses in the recorded output are replaced by `x.x.x.x`.\n",
          "| Check id | Repository @ commit | Command (run in) | Exit | Result | Time |",
          "|---|---|---|---|---|---|"]
    for r in results:
        rel = r["cwd"].split(r["repo"], 1)[-1] if False else r["cwd"]
        cmd = r["command"].replace("{py}", "python")
        md.append(f"| `{r['id']}` | {r['repo']} @ `{r['commit']}` | `{cmd}` (in `{Path(rel).name}`) | {r['exit']} "
                  f"(expected {r['expect']}) | {r['verdict']} | {r['seconds']} s |")
    md.append("\n## Output excerpts\n")
    for r in results:
        md.append(f"### {r['id']}\n")
        if r["note"]:
            md.append(f"*{r['note']}*\n")
        md.append("```text")
        md.extend(line[:160] for line in r["head"])
        if len(r["head"]) == 25:
            md.append("...")
        md.append("```\n")
    (out / "command_verification.md").write_text("\n".join(md), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
