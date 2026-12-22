"""
simulation/tools/report.py
--------------------------
KPIs of a recorded run (simulation/recorder), and the gap between two runs:
typically the twin and the real cell doing the same jobs. A twin is only as
useful as its measured sim-to-real gap, so this is how the twin gets
calibrated and how a change is judged before it reaches the cell.

    python3 -m simulation.tools.report state/fleet.db
    python3 -m simulation.tools.report sim.db --compare real.db       # + gap % and calibration hints
    python3 -m simulation.tools.report state/fleet.db --json
    python3 -m simulation.tools.report state/fleet.db --since 2026-12-18T10:00 --until 2026-12-18T12:00

In Docker (the recorder's volume):
    docker compose exec recorder python3 -m simulation.tools.report /app/state/fleet.db

Everything comes from what was on the wire, timed by the recorder's receive
clock: one clock for every source, so no clock sync between machines is needed.
Retained replays (retain=1) are ignored for timing: their content is old.

  jobs    scheduler/events task_accepted -> task_completed | task_failed | task_cancelled
  steps   subtask_dispatched -> the robot's terminal status for that subtask_id + attempt
          (robots/<id>/<sub>/status); accept latency = dispatch -> "accepted"
  arrival navigate results: error_m / error_deg of the verified arrival
  QC      the qc_result events; waited_s = request -> verdict, from the step result
  links   gaps in each heartbeat (robots/<id>/<sub>/state, scheduler/status):
          a gap over 3x the usual interval is counted as a dropout
  truth   (twin only) twin/events bin deliveries: correct / misrouted, lost parts

Calibration hints (with --compare) are printed, never applied: the twin's
parameters are the owner's to change, from measured values only.
"""

import argparse
import datetime
import json
import math
import os
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DEFAULT_LAYOUT = os.path.join(ROOT, "simulation", "config", "twin_layout.json")
TERMINAL = ("done", "failed", "cancelled")
DROPOUT_FACTOR = 3.0
# The twin's arm project (simulation/twin/dobot.py): 40 % approach + 40 % retract
# of project_time_s, plus a 0.3 s grasp. Used to turn a step-time gap into a value.
ARM_MOVE_SHARE = 0.8
RAYLEIGH_MEDIAN = math.sqrt(2 * math.log(2))      # radial error median / per-axis sd
HALF_NORMAL_MEDIAN = 0.6745                      # |N(0, sd)| median / sd


# ------------------------------------------------------------------ reading
def parse_time(value: Optional[str]) -> Optional[float]:
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return datetime.datetime.fromisoformat(value).timestamp()      # local time unless an offset is given


def load(path: str, since: Optional[float] = None, until: Optional[float] = None) -> List[Dict[str, Any]]:
    if not os.path.exists(path):
        raise SystemExit(f"{path}: no such recording")
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        rows = con.execute("SELECT ts, topic, payload, retain FROM messages WHERE ts >= ? AND ts <= ? ORDER BY id",
                           (since if since is not None else 0.0, until if until is not None else 1e18)).fetchall()
    finally:
        con.close()
    out = []
    for ts, topic, payload, retain in rows:
        try:
            data = json.loads(payload) if payload else None
        except ValueError:
            data = None
        out.append({"ts": ts, "topic": topic, "data": data, "retain": bool(retain)})
    return out


def stats(values: List[float]) -> Optional[Dict[str, float]]:
    v = sorted(x for x in values if x is not None)
    if not v:
        return None
    p90 = v[min(len(v) - 1, max(0, math.ceil(0.9 * len(v)) - 1))]
    return {"n": len(v), "median": round(statistics.median(v), 3), "p90": round(p90, 3),
            "mean": round(statistics.fmean(v), 3), "min": round(v[0], 3), "max": round(v[-1], 3)}


# ------------------------------------------------------------------ KPIs
def compute(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    live = [r for r in rows if not r["retain"] and isinstance(r["data"], dict)]
    events = [r for r in live if r["topic"] == "scheduler/events"]

    # ---- jobs ------------------------------------------------------------------------------
    accepted, finished = {}, {}
    for r in events:
        d, ev = r["data"], r["data"].get("event")
        if ev == "task_accepted" and d.get("task_id"):
            accepted.setdefault(d["task_id"], r["ts"])
        elif ev in ("task_completed", "task_failed", "task_cancelled") and d.get("task_id"):
            finished.setdefault(d["task_id"], (r["ts"], ev[5:], d.get("branch"), d.get("error")))
    durations = [finished[t][0] - accepted[t] for t in accepted if t in finished and finished[t][1] == "completed"]
    states = Counter(f[1] for t, f in finished.items() if t in accepted)
    n_finished = sum(states.values())
    first = min(accepted.values()) if accepted else None
    last = max((f[0] for t, f in finished.items() if t in accepted), default=None)
    span_h = (last - first) / 3600 if first is not None and last is not None and last > first else None
    jobs = {
        "accepted": len(accepted), "completed": states["completed"], "failed": states["failed"],
        "cancelled": states["cancelled"], "open": len([t for t in accepted if t not in finished]),
        "success_rate": round(states["completed"] / n_finished, 3) if n_finished else None,
        "branches": dict(Counter(f[2] for t, f in finished.items() if t in accepted and f[1] == "completed")),
        "duration_s": stats(durations),
        "throughput_per_h": round(states["completed"] / span_h, 2) if span_h else None,
        "errors": Counter(f[3] for t, f in finished.items() if t in accepted and f[3]).most_common(5),
    }

    # ---- steps -----------------------------------------------------------------------------
    statuses = defaultdict(list)     # (subtask_id, attempt) -> [(ts, state, data)]
    for r in live:
        parts = r["topic"].split("/")
        if len(parts) == 4 and parts[0] == "robots" and parts[3] == "status":
            d = r["data"]
            statuses[(d.get("subtask_id"), d.get("attempt"))].append((r["ts"], d.get("state"), d))
    by_action: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"dispatched": 0, "done": 0, "failed": 0,
                                                                  "cancelled": 0, "no_answer": 0, "_dur": [],
                                                                  "_acc": [], "_err_m": [], "_err_deg": [],
                                                                  "_wait": []})
    queued = Counter()
    for r in events:
        d = r["data"]
        if d.get("event") == "subtask_queued":
            queued[d.get("action")] += 1
        if d.get("event") != "subtask_dispatched":
            continue
        a = by_action[d.get("action") or "?"]
        a["dispatched"] += 1
        seq = [s for s in statuses.get((d.get("subtask_id"), d.get("attempt")), []) if s[0] >= r["ts"] - 1.0]
        acc = next((s for s in seq if s[1] == "accepted"), None)
        end = next((s for s in seq if s[1] in TERMINAL), None)
        if acc:
            a["_acc"].append(max(0.0, acc[0] - r["ts"]))
        if end is None:
            a["no_answer"] += 1
            continue
        a[end[1]] += 1
        if end[1] == "done":
            a["_dur"].append(max(0.0, end[0] - r["ts"]))
            res = end[2].get("result") if isinstance(end[2].get("result"), dict) else {}
            if "error_m" in res:
                a["_err_m"].append(float(res["error_m"]))
            if "error_deg" in res:
                a["_err_deg"].append(abs(float(res["error_deg"])))
            det = res.get("details") if isinstance(res.get("details"), dict) else {}
            if "waited_s" in det:
                a["_wait"].append(float(det["waited_s"]))
    steps = {}
    for action, a in sorted(by_action.items()):
        steps[action] = {k: v for k, v in a.items() if not k.startswith("_")}
        steps[action].update(queued=queued.get(action, 0), duration_s=stats(a["_dur"]), accept_s=stats(a["_acc"]))
        if a["_err_m"]:
            steps[action]["arrival_error_m"] = stats(a["_err_m"])
            steps[action]["arrival_error_deg"] = stats(a["_err_deg"])
        if a["_wait"]:
            steps[action]["verdict_wait_s"] = stats(a["_wait"])

    retries = [r["data"] for r in events if r["data"].get("event") == "subtask_retry"]
    qc = [r["data"] for r in events if r["data"].get("event") == "qc_result"]
    report = {
        "window": {"from": rows[0]["ts"] if rows else None, "to": rows[-1]["ts"] if rows else None,
                   "messages": len(rows)},
        "jobs": jobs, "steps": steps,
        "retries": {"total": len(retries), "by_action": dict(Counter(d.get("action") for d in retries)),
                    "reasons": Counter(d.get("reason") for d in retries).most_common(5),
                    "per_job": round(len(retries) / len(accepted), 3) if accepted else None},
        "qc": {"results": len(qc), "passed": sum(1 for d in qc if d.get("passed") is True),
               "failed": sum(1 for d in qc if d.get("passed") is False)},
        "links": links(rows),
        "twin": twin_truth(live),
    }
    return report


def links(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Heartbeat gaps per sender: the communication picture of the run."""
    seen = defaultdict(list)
    for r in rows:
        t = r["topic"]
        if r["retain"]:
            continue
        p = t.split("/")
        if (len(p) == 4 and p[0] == "robots" and p[3] == "state") or t == "scheduler/status":
            seen[t].append((r["ts"], r["data"] if isinstance(r["data"], dict) else {}))
    out = {}
    for t, beats in sorted(seen.items()):
        gaps = [b[0] - a[0] for a, b in zip(beats, beats[1:])]
        usual = statistics.median(gaps) if gaps else None
        name = "scheduler" if t == "scheduler/status" else "/".join(t.split("/")[1:3])
        ready = [d.get("ready") for _, d in beats if "ready" in d]
        out[name] = {"messages": len(beats), "usual_interval_s": round(usual, 2) if usual else None,
                     "max_gap_s": round(max(gaps), 2) if gaps else None,
                     "dropouts": sum(1 for g in gaps if usual and g > DROPOUT_FACTOR * usual),
                     "offline_reports": sum(1 for _, d in beats if d.get("online") is False),
                     "ready_share": round(sum(1 for x in ready if x) / len(ready), 3) if ready else None}
    return out


def twin_truth(live: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    tw_events = [r["data"] for r in live if r["topic"] == "twin/events"]
    states = [r for r in live if r["topic"] == "twin/state"]
    if not tw_events and not states:
        return None
    bins = [e for e in tw_events if e.get("kind") == "bin"]
    out = {"delivered": len(bins), "correct": sum(1 for e in bins if e.get("correct") is True),
           "misrouted": sum(1 for e in bins if e.get("correct") is False),
           "misrouted_events": [e.get("text") for e in bins if e.get("correct") is False][:10],
           "warnings": sum(1 for e in tw_events if e.get("level") == "warn")}
    if states:
        last = states[-1]["data"]
        out["speed"] = last.get("speed")
        out["final_stats"] = last.get("stats")
        out["lost_on_restart"] = (last.get("stats") or {}).get("lost_on_restart", 0)
        speeds = sorted({s["data"].get("speed") for s in states if s["data"].get("speed") is not None})
        out["speeds_seen"] = speeds
    return out


# ------------------------------------------------------------------ comparison
def flat(rep: Dict[str, Any]) -> Dict[str, Optional[float]]:
    """The KPIs worth comparing, as name -> value."""
    j = rep["jobs"]
    out = {"jobs completed": j["completed"], "job success rate": j["success_rate"],
           "job duration median s": (j["duration_s"] or {}).get("median"),
           "job duration p90 s": (j["duration_s"] or {}).get("p90"),
           "throughput jobs/h": j["throughput_per_h"], "retries per job": rep["retries"]["per_job"]}
    for action, s in rep["steps"].items():
        out[f"{action} median s"] = (s["duration_s"] or {}).get("median")
        out[f"{action} p90 s"] = (s["duration_s"] or {}).get("p90")
        out[f"{action} accept median s"] = (s["accept_s"] or {}).get("median")
        out[f"{action} failed"] = s["failed"]
        if "arrival_error_m" in s:
            out[f"{action} arrival error median m"] = s["arrival_error_m"]["median"]
            out[f"{action} arrival error median deg"] = s["arrival_error_deg"]["median"]
        if "verdict_wait_s" in s:
            out[f"{action} verdict wait median s"] = s["verdict_wait_s"]["median"]
    return out


def gap(a: Optional[float], b: Optional[float]) -> Optional[float]:
    if a is None or b is None or b == 0:
        return None
    return round((a - b) / abs(b) * 100, 1)


def hints(sim: Dict[str, Any], real: Dict[str, Any], layout: Dict[str, Any], min_n: int = 3) -> List[str]:
    """What the twin's parameters would need to be to match the real run. Printed, never applied."""
    out = []
    tw = sim.get("twin") or {}
    if tw.get("speeds_seen") and tw["speeds_seen"] != [1] and tw["speeds_seen"] != [1.0]:
        return [f"the twin ran at speed {tw['speeds_seen']}: durations are compressed, rerun it with TWIN_SPEED=1 "
                "before calibrating"]

    def med(rep, action, key="duration_s"):
        s = (rep["steps"].get(action) or {}).get(key)
        return s["median"] if s and s["n"] >= min_n else None

    def n(rep, action, key="duration_s"):
        return ((rep["steps"].get(action) or {}).get(key) or {}).get("n", 0)

    nav_s, nav_r = med(sim, "navigate"), med(real, "navigate")
    if nav_s and nav_r and abs(nav_r / nav_s - 1) > 0.1:
        v = float(layout.get("amr", {}).get("speed_mps", 0.5))
        out.append(f"navigate: real median {nav_r:.1f} s vs twin {nav_s:.1f} s (n={n(real, 'navigate')}/"
                   f"{n(sim, 'navigate')}): amr.speed_mps {v:g} -> about {v * nav_s / nav_r:.2f} "
                   "(approximate: turns and the arrival settle time don't scale with speed; same routes?)")
    for action in ("pick", "place"):
        s, r = med(sim, action), med(real, action)
        if s and r and abs(r - s) > 0.5:
            t = float(layout.get("arm", {}).get("project_time_s", 6.0))
            out.append(f"{action}: real median {r:.1f} s vs twin {s:.1f} s (n={n(real, action)}/{n(sim, action)}): "
                       f"arm.project_time_s {t:g} -> about {max(0.5, t + (r - s) / ARM_MOVE_SHARE):.1f}")
    ws, wr = med(sim, "quality_check", "verdict_wait_s"), med(real, "quality_check", "verdict_wait_s")
    if ws and wr and abs(wr - ws) > 0.3:
        c = float(layout.get("conveyor", {}).get("camera_time_s", 0.8))
        out.append(f"quality_check: real verdict wait {wr:.2f} s vs twin {ws:.2f} s: conveyor.camera_time_s {c:g} -> "
                   f"about {max(0.05, c + wr - ws):.2f} (if the belt speed and settle time already match)")
    es, er = med(sim, "navigate", "arrival_error_m"), med(real, "navigate", "arrival_error_m")
    if er is not None and (es is None or er > 1.5 * es + 0.002):
        out.append(f"navigate arrival error: real median {er * 1000:.0f} mm vs twin "
                   f"{(es or 0) * 1000:.0f} mm: noise.amr_stop_error_sd_m about {er / RAYLEIGH_MEDIAN:.3f}")
    ds, dr = med(sim, "navigate", "arrival_error_deg"), med(real, "navigate", "arrival_error_deg")
    if dr is not None and (ds is None or dr > 1.5 * ds + 0.2):
        out.append(f"navigate heading error: real median {dr:.1f} deg vs twin {ds or 0:.1f} deg: "
                   f"noise.amr_yaw_error_sd_deg about {dr / HALF_NORMAL_MEDIAN:.1f}")
    fs = {a: s["failed"] / s["dispatched"] for a, s in sim["steps"].items() if s["dispatched"] >= min_n}
    fr = {a: s["failed"] / s["dispatched"] for a, s in real["steps"].items() if s["dispatched"] >= min_n}
    if "pick" in fr and fr["pick"] > fs.get("pick", 0) + 0.02:
        out.append(f"pick failures: real {fr['pick']:.0%} vs twin {fs.get('pick', 0):.0%}: "
                   f"noise.arm_grasp_fail_p about {fr['pick']:.2f}")
    return out


# ------------------------------------------------------------------ output
def _fmt(v) -> str:
    if v is None:
        return "-"
    if isinstance(v, float):
        return f"{v:.3g}" if abs(v) < 1000 else f"{v:.0f}"
    return str(v)


def _when(ts) -> str:
    return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S") if ts else "-"


def text(rep: Dict[str, Any], name: str) -> str:
    L = [f"== {name}: {rep['window']['messages']} messages, {_when(rep['window']['from'])} .. {_when(rep['window']['to'])}"]
    j = rep["jobs"]
    L.append(f"jobs: {j['accepted']} accepted, {j['completed']} completed {j['branches'] or ''}, {j['failed']} failed, "
             f"{j['cancelled']} cancelled, {j['open']} open; success rate {_fmt(j['success_rate'])}; "
             f"throughput {_fmt(j['throughput_per_h'])} jobs/h")
    if j["duration_s"]:
        d = j["duration_s"]
        L.append(f"job duration: median {d['median']:.1f} s, p90 {d['p90']:.1f} s, min {d['min']:.1f}, max {d['max']:.1f} (n={d['n']})")
    for e, c in j["errors"]:
        L.append(f"  job error x{c}: {e}")
    L.append(f"{'step':<15}{'sent':>5}{'done':>5}{'fail':>5}{'canc':>5}{'lost':>5}{'queued':>7}"
             f"{'median s':>10}{'p90 s':>8}{'accept s':>10}  extra")
    for action, s in rep["steps"].items():
        d, a = s["duration_s"] or {}, s["accept_s"] or {}
        extra = []
        if "arrival_error_m" in s:
            extra.append(f"arrival error median {s['arrival_error_m']['median'] * 1000:.0f} mm / "
                         f"{s['arrival_error_deg']['median']:.1f} deg, max {s['arrival_error_m']['max'] * 1000:.0f} mm")
        if "verdict_wait_s" in s:
            extra.append(f"verdict wait median {s['verdict_wait_s']['median']:.2f} s")
        L.append(f"{action:<15}{s['dispatched']:>5}{s['done']:>5}{s['failed']:>5}{s['cancelled']:>5}{s['no_answer']:>5}"
                 f"{s['queued']:>7}{_fmt(d.get('median')):>10}{_fmt(d.get('p90')):>8}{_fmt(a.get('median')):>10}  "
                 + "; ".join(extra))
    r = rep["retries"]
    L.append(f"retries: {r['total']} ({_fmt(r['per_job'])} per job) {r['by_action'] or ''}")
    for why, c in r["reasons"]:
        L.append(f"  retry x{c}: {why}")
    q = rep["qc"]
    L.append(f"QC: {q['results']} results, {q['passed']} passed, {q['failed']} failed")
    if rep["links"]:
        L.append("links (heartbeats): " + "; ".join(
            f"{k} every {_fmt(v['usual_interval_s'])} s, max gap {_fmt(v['max_gap_s'])} s, {v['dropouts']} dropouts"
            + (f", {v['offline_reports']} offline" if v["offline_reports"] else "")
            for k, v in rep["links"].items()))
    tw = rep["twin"]
    if tw:
        L.append(f"twin truth: {tw['delivered']} delivered, {tw['correct']} correct, {tw['misrouted']} MISROUTED, "
                 f"{tw.get('lost_on_restart', 0)} lost on restart, speed {tw.get('speeds_seen')}")
        for t in tw["misrouted_events"]:
            L.append(f"  {t}")
    return "\n".join(L)


def comparison(a: Dict[str, Any], b: Dict[str, Any], name_a: str, name_b: str, layout: Dict[str, Any]) -> str:
    fa, fb = flat(a), flat(b)
    keys = list(fa) + [k for k in fb if k not in fa]
    w = max(len(k) for k in keys) if keys else 10
    L = [f"== gap: {name_a} vs {name_b} (gap % = ({name_a} - {name_b}) / {name_b})",
         f"{'KPI':<{w}}  {name_a[:12]:>12}  {name_b[:12]:>12}  {'gap %':>7}"]
    for k in keys:
        g = gap(fa.get(k), fb.get(k))
        L.append(f"{k:<{w}}  {_fmt(fa.get(k)):>12}  {_fmt(fb.get(k)):>12}  {_fmt(g):>7}")
    hs = hints(a, b, layout)
    L.append("calibration hints for the twin (printed only, nothing is changed):" if hs else
             "calibration hints: none (no gap beyond the thresholds, or too few samples: n >= 3 per step)")
    L += [f"  - {h}" for h in hs]
    return "\n".join(L)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("db", help="recording (the recorder's SQLite file)")
    p.add_argument("--compare", help="a second recording: gap %% of DB against it (e.g. sim.db --compare real.db)")
    p.add_argument("--since", help="ISO time or epoch seconds")
    p.add_argument("--until", help="ISO time or epoch seconds")
    p.add_argument("--layout", default=DEFAULT_LAYOUT, help="the twin's layout, for calibration hints")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    args = p.parse_args(argv)
    since, until = parse_time(args.since), parse_time(args.until)
    rep = compute(load(args.db, since, until))
    other = compute(load(args.compare, since, until)) if args.compare else None
    if args.json:
        out = {"report": rep}
        if other is not None:
            with open(args.layout, encoding="utf-8") as f:
                layout = json.load(f)
            out.update(compare=other, gap={k: gap(v, flat(other).get(k)) for k, v in flat(rep).items()},
                       hints=hints(rep, other, layout))
        print(json.dumps(out, indent=1, default=str))
        return 0
    print(text(rep, os.path.basename(args.db)))
    if other is not None:
        print()
        print(text(other, os.path.basename(args.compare)))
        print()
        with open(args.layout, encoding="utf-8") as f:
            layout = json.load(f)
        print(comparison(rep, other, os.path.basename(args.db), os.path.basename(args.compare), layout))
    return 0


if __name__ == "__main__":
    sys.exit(main())
