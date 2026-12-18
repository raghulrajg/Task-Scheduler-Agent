"""
simulation/twin/persist.py
--------------------------
What the digital twin keeps across its own restart (TWIN_STATE_PATH, on the
twin-state volume in Docker). Without it, restarting the twin (a code update,
a crash, `docker compose up` after a change) zeroes the KPI counters and bins
of a long soak run, and teleports the AMR back to its start pose while the
scheduler, whose own state survives on its volume, still has it elsewhere.

Kept: what is physically still there after a plant restart (bin contents,
source stock, where the AMR and the arm stand, the battery) and the
bookkeeping the KPIs depend on (counters, recent cycle times, the part and
Opta cycle numbering, so ids stay unique across restarts).

Not kept, on purpose:
  * parts in flight (in the gripper or on the belt). The twin cannot know what
    the real controllers would do with a cycle cut in half, so those parts are
    dropped and counted in stats["lost_on_restart"]. The step that was handling
    one then fails visibly (e.g. "gripper is empty") and the scheduler retries
    or fails the job: fail-closed, never a silent misroute.
  * goals, running projects, the Opta state machine (it restarts in IDLE with
    an empty belt), alarms and every twin/control injection (e-stop, jam,
    camera offline, noise, camera rates, speed). The twin restarts like a plant
    after a power cycle: in its configured state.
  * the random streams: a seeded run is reproducible from a fresh start only.

A hard kill loses at most the last save period (TWIN_STATE_SAVE_S). Writes are
atomic (temp file, fsync, rename), so a kill mid-write leaves the previous
file. A file that can't be used is moved aside (never deleted) and the twin
starts fresh, with a warning event.
"""

import json
import logging
import math
import os
import time
from typing import Any, Dict, List, Optional

TWIN_STATE_VERSION = 1      # this file's format (unrelated to the scheduler's STATE_VERSION)
COUNTERS = ("picked", "inspected", "ok", "ng", "invalid", "delivered", "correct", "misrouted", "lost_on_restart")

logger = logging.getLogger("twin.persist")


class StateError(ValueError):
    pass


def dump(world) -> Dict[str, Any]:
    """The part of the world that survives a restart, as plain JSON data."""
    with world.lock:
        data = {
            "version": TWIN_STATE_VERSION,
            "stats": {**{k: world.stats.get(k, 0) for k in COUNTERS},
                      "cycle_times": list(world.stats.get("cycle_times", []))},
            "bins": {n: {k: b[k] for k in ("count", "good", "bad")} for n, b in world.bins.items()},
            "sources": {n: {"stock": s["stock"]} for n, s in world.sources.items()},
            "arm": {"joints": list(world.arm["joints"])},
            "counters": {"part_seq": world.part_seq, "opta_cycle": world.opta["cycle"]},
            "in_flight": [{"id": p.id, "where": p.where, "defective": p.defective}
                          for p in world.parts if p.where in ("gripper", "belt")],
            "amr": None,
        }
        sim = world.onix
        if sim is not None:
            with sim._lock:     # rounded to what matters, so an idle drain of 0.05 %/min doesn't force a write every period
                data["amr"] = {"x": round(sim.x, 4), "y": round(sim.y, 4), "theta": round(sim.theta, 4),
                               "battery": round(sim.battery, 2)}
        return data


def _num(v, what) -> float:
    try:
        f = float(v)
    except (TypeError, ValueError):
        raise StateError(f"{what} is not a number: {v!r}")
    if not math.isfinite(f):
        raise StateError(f"{what} is not finite: {v!r}")
    return f


def _count(v, what) -> int:
    n = _num(v, what)
    if n < 0 or n != int(n):
        raise StateError(f"{what} is not a count: {v!r}")
    return int(n)


def restore(world, data: Dict[str, Any]) -> List[str]:
    """Apply a dump() to a freshly built world, before its emulators serve
    anyone. Everything is validated first, so a bad file changes nothing.
    Returns what was done (for the log and twin/events)."""
    if not isinstance(data, dict):
        raise StateError("not a JSON object")
    if data.get("version") != TWIN_STATE_VERSION:
        raise StateError(f"format version {data.get('version')!r}, this twin reads {TWIN_STATE_VERSION}")

    # ---- validate everything ------------------------------------------------------------
    st = data.get("stats") or {}
    stats = {k: _count(st.get(k, 0), f"stats.{k}") for k in COUNTERS}
    cycle_times = [_num(v, "stats.cycle_times[]") for v in (st.get("cycle_times") or [])][-50:]
    bins, dropped_bins = {}, []
    for name, b in (data.get("bins") or {}).items():
        if name in world.bins:
            bins[name] = {k: _count((b or {}).get(k, 0), f"bins.{name}.{k}") for k in ("count", "good", "bad")}
        else:
            dropped_bins.append(name)
    stock = {}
    for name, s in (data.get("sources") or {}).items():
        if name in world.sources and world.sources[name]["stock"] is not None and (s or {}).get("stock") is not None:
            stock[name] = _count(s["stock"], f"sources.{name}.stock")
    joints = (data.get("arm") or {}).get("joints")
    if joints is not None:
        if not isinstance(joints, list) or len(joints) != 6:
            raise StateError(f"arm.joints must be 6 numbers, not {joints!r}")
        joints = [_num(j, "arm.joints[]") for j in joints]
    c = data.get("counters") or {}
    part_seq = _count(c.get("part_seq", 0), "counters.part_seq")
    opta_cycle = _count(c.get("opta_cycle", 0), "counters.opta_cycle")
    amr = data.get("amr")
    if amr is not None:
        amr = {k: _num(amr.get(k), f"amr.{k}") for k in ("x", "y", "theta", "battery")}
        amr["battery"] = max(0.0, min(100.0, amr["battery"]))
    lost = [p for p in (data.get("in_flight") or []) if isinstance(p, dict)]

    # ---- apply ---------------------------------------------------------------------------
    notes = []
    with world.lock:
        world.stats.update(stats, cycle_times=cycle_times)
        world.stats["lost_on_restart"] += len(lost)
        for name, b in bins.items():
            world.bins[name].update(b)
        for name, n in stock.items():
            world.sources[name]["stock"] = n
        if joints is not None:
            world.arm["joints"] = joints
        world.part_seq = max(world.part_seq, part_seq)
        world.opta["cycle"] = max(world.opta["cycle"], opta_cycle)
        if amr is not None and world.onix is not None:
            sim = world.onix
            with sim._lock:
                sim.x, sim.y, sim.theta, sim.battery, sim.goal = amr["x"], amr["y"], amr["theta"], amr["battery"], None
    bin_text = ", ".join(f"{n}={b['count']}" for n, b in bins.items()) or "-"
    notes.append(f"restored {stats['delivered']} delivered parts ({stats['correct']} correct, "
                 f"{stats['misrouted']} misrouted), bins {bin_text}")
    if amr is not None:
        notes.append(f"AMR at ({amr['x']:.2f}, {amr['y']:.2f}, {amr['theta']:.2f} rad), battery {amr['battery']:.0f}%")
    for p in lost:
        notes.append(f"{p.get('id')} was {'in the gripper' if p.get('where') == 'gripper' else 'on the belt'} "
                     "when the twin stopped: counted as lost_on_restart")
    if dropped_bins:
        notes.append(f"bins no longer in the layout, their counts dropped: {', '.join(sorted(dropped_bins))}")
    return notes


def save(path: str, data: Dict[str, Any]) -> None:
    """Atomic: the file is either the previous state or this one, never half."""
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def load(path: str) -> Optional[Dict[str, Any]]:
    """None if there is no saved state; StateError if there is one we can't read."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None
    except (OSError, ValueError) as e:
        raise StateError(f"cannot read {path}: {e}")


class Persister:
    """Restores the world at start, then saves it every `period_s` when it
    changed, and once more at shutdown."""

    def __init__(self, world, path: str, period_s: float = 5.0):
        self.world = world
        self.path = path
        self.period_s = max(0.5, float(period_s))
        self._last_saved: Optional[str] = None
        self._last_try = 0.0
        self.saves = 0

    def restore(self) -> bool:
        w = self.world
        try:
            data = load(self.path)
            if data is None:
                w.event("persist", f"no saved twin state at {self.path}: starting fresh")
                return False
            notes = restore(w, data)
        except StateError as e:
            aside = f"{self.path}.bad-{time.strftime('%Y%m%d-%H%M%S')}"
            try:
                os.replace(self.path, aside)
                kept = f"kept as {aside}"
            except OSError as e2:
                kept = f"could not move it aside ({e2})"
            w.event("persist", f"saved twin state unusable ({e}); {kept}; starting fresh", level="warn")
            return False
        for n in notes:
            w.event("persist", n, level="warn" if "lost_on_restart" in n or "dropped" in n else "info")
        self._last_saved = json.dumps(dump(w), sort_keys=True)
        return True

    def maybe_save(self, now: Optional[float] = None) -> bool:
        now = time.time() if now is None else now
        if now - self._last_try < self.period_s:
            return False
        self._last_try = now
        return self.save_now()

    def save_now(self) -> bool:
        data = dump(self.world)
        text = json.dumps(data, sort_keys=True)
        if text == self._last_saved:
            return False
        try:
            save(self.path, {**data, "saved_at": time.time()})
        except OSError as e:
            logger.warning("could not save twin state to %s: %s", self.path, e)
            return False
        self._last_saved = text
        self.saves += 1
        return True
