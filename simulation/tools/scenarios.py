"""
simulation/tools/scenarios.py
-----------------------------
Fault and recovery scenarios against the running simulation stack: the smoke
test's big brother. Each scenario (simulation/config/scenarios/*.json) gives
the fleet jobs, injects faults through the twin's control topic at defined
moments (a time, or the n-th scheduler event of a kind), then checks:

  * the ground truth that only the twin can see: no part in the wrong bin
    (no_misroute) and no part in a good bin without an OK verdict from the
    camera for THAT part (no_unchecked_pass, the fail-closed QC rule);
  * the scenario's own expectations on the run's KPIs, computed by
    report.compute() from the messages this runner saw (jobs completed or
    failed, retries, failed steps, ...).

Then it restores the plant and the fleet (standard teardown: cancel this
run's active tasks, release every injected fault, noise off, camera rates
back to the layout's, Opta reset, belt and gripper cleared, robots in error
reset) and waits until every robot is idle and healthy, so the next scenario
starts clean. A scenario that can't be cleaned up stops the whole run.

    python3 -m simulation.tools.scenarios                     # every scenario
    python3 -m simulation.tools.scenarios camera_offline      # one or more, by file name
    python3 -m simulation.tools.scenarios --list
    docker compose run --rm scenarios                         # inside the stack (profile "test")

Exit code 0 = every scenario passed; --out FILE writes the results as JSON.

The agents' and scheduler's timeouts are wall-clock: TWIN_SPEED makes the
plant faster, not the timeouts, so scenarios that wait for a timeout take as
long as they would on the real cell. TEST mode only (topics under "sim/").

Scenario file:
  description   what it shows
  setup         twin/control commands sent before the jobs
  jobs          number of jobs (structured instruction, like the smoke test), or
                {"count": N, "instruction": {...}, "spacing_s": S}
  faults        [{"when": {"after_s": S} | {"event": "subtask_dispatched", "action": "pick",
                           "nth": 1, "delay_s": 0.5}, "twin": {...} | "scheduler": {...}}]
  expect        {"jobs.completed": 2, "retries.total": ">=1", "twin.misrouted": 0, ...}
                (paths into the result; a number means ==, or a string "<op><number>")
  quiet         [{"after_fault": 1, "before_fault": 2, "event": "subtask_dispatched"}]: no such
                scheduler event of this run between those two faults (indices into faults),
                e.g. nothing restarts between an e-stop release and the operator's reset
  invariants    default ["no_misroute", "no_unchecked_pass"]
  teardown      twin/control commands sent before the standard teardown
  timeout_s     for the jobs to finish (default 600)
"""

import argparse
import glob
import json
import os
import re
import sys
import threading
import time
import uuid
from typing import Any, Callable, Dict, List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
os.environ.setdefault("RUN_MODE", "test")

import config  # noqa: E402
from mqtt_common import connected_ok, guarded, make_client, parse_json, start, stop  # noqa: E402
from simulation.tools import report  # noqa: E402

SCENARIO_DIR = os.path.join(ROOT, "simulation", "config", "scenarios")
JOB = {"product": "ABCD", "source": "manufacturing_1", "quality_check": "quality_station",
       "success_dest": "package_area", "fail_dest": "waste_area"}
FINAL = ("task_completed", "task_failed", "task_cancelled", "task_rejected")
OPS = {">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b, "==": lambda a, b: a == b, "!=": lambda a, b: a != b,
       ">": lambda a, b: a > b, "<": lambda a, b: a < b}
RESTORE = [{"cmd": "amr_estop", "on": False}, {"cmd": "amr_block", "on": False}, {"cmd": "camera_offline", "on": False},
           {"cmd": "belt_jam", "on": False}, {"cmd": "arm_alarm", "on": False}, {"cmd": "noise", "knobs": {}},
           {"cmd": "opta_reset"}, {"cmd": "clear_part", "where": "belt"}, {"cmd": "clear_part", "where": "gripper"}]
ROBOTS = ("robot_01", "qc_01")


class ScenarioError(ValueError):
    pass


# ------------------------------------------------------------------ scenario files
def load_scenario(path: str) -> Dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        sc = json.load(f)
    sc["name"] = os.path.splitext(os.path.basename(path))[0]
    jobs = sc.get("jobs", 1)
    sc["jobs"] = {"count": jobs} if isinstance(jobs, int) else dict(jobs)
    sc["jobs"].setdefault("instruction", JOB)
    sc["jobs"].setdefault("spacing_s", 0.5)
    for f in sc.get("faults", []):
        w = f.get("when") or {}
        if not (("after_s" in w) ^ ("event" in w)):
            raise ScenarioError(f"{sc['name']}: a fault needs when.after_s or when.event: {f}")
        if not (("twin" in f) ^ ("scheduler" in f)):
            raise ScenarioError(f"{sc['name']}: a fault sends either 'twin' or 'scheduler': {f}")
    for k, v in (sc.get("expect") or {}).items():
        parse_expect(v)
    n_faults = len(sc.get("faults", []))
    for q in sc.get("quiet", []):
        a, b = q.get("after_fault"), q.get("before_fault")
        if not (isinstance(a, int) and isinstance(b, int) and 0 <= a < b < n_faults and q.get("event")):
            raise ScenarioError(f"{sc['name']}: quiet needs after_fault < before_fault (fault indices) and an event: {q}")
    unknown = set(sc.get("invariants", [])) - {"no_misroute", "no_unchecked_pass"}
    if unknown:
        raise ScenarioError(f"{sc['name']}: unknown invariants {sorted(unknown)}")
    return sc


def parse_expect(v):
    if isinstance(v, bool) or v is None:
        return "==", v
    if isinstance(v, (int, float)):
        return "==", v
    m = re.fullmatch(r"\s*(>=|<=|==|!=|>|<)\s*(-?\d+(?:\.\d+)?)\s*", str(v))
    if not m:
        raise ScenarioError(f"bad expectation {v!r}: use a number or '<op><number>' (>= <= == != > <)")
    return m.group(1), float(m.group(2))


def lookup(result: Dict[str, Any], path: str):
    cur: Any = result
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def check_expectations(result: Dict[str, Any], expect: Dict[str, Any]) -> List[str]:
    failures = []
    for path, want in expect.items():
        op, value = parse_expect(want)
        got = lookup(result, path)
        if got is None and value is not None:
            failures.append(f"{path}: missing (expected {op} {value})")
        elif not OPS[op](got, value):
            failures.append(f"{path} = {got}, expected {op} {value:g}" if isinstance(value, float)
                            else f"{path} = {got}, expected {op} {value}")
    return failures


def check_invariants(rows: List[Dict[str, Any]], bins: Dict[str, Any], invariants: List[str]) -> List[str]:
    """The twin's ground truth: every bin delivery, every camera verdict, per part."""
    events = [r["data"] for r in rows if r["topic"] == "twin/events" and isinstance(r["data"], dict)]
    failures = []
    if "no_misroute" in invariants:
        for e in events:
            if e.get("kind") == "bin" and e.get("correct") is False:
                failures.append(f"misroute: {e.get('text')}")
    if "no_unchecked_pass" in invariants:
        ok_parts = set()
        for e in events:
            text = e.get("text") or ""
            if e.get("kind") == "camera" and e.get("part") and re.match(r"\S+: OK\b", text):
                ok_parts.add(e["part"])
            elif e.get("kind") == "bin":
                m = re.match(r"(\S+) delivered to (\S+):", text)
                if m and (bins.get(m.group(2)) or {}).get("kind") != "bad" and m.group(1) not in ok_parts:
                    failures.append(f"unchecked pass: {m.group(1)} reached {m.group(2)} without an OK verdict")
    return failures


def check_quiet(rows: List[Dict[str, Any]], quiet: List[Dict[str, Any]], fired_at: Dict[int, float]) -> List[str]:
    failures = []
    for q in quiet:
        a, b = fired_at.get(q["after_fault"]), fired_at.get(q["before_fault"])
        if a is None or b is None:
            continue                      # reported as a fault that never fired
        hits = [r["data"] for r in rows if r["topic"] == config.EVENT_TOPIC and isinstance(r["data"], dict)
                and r["data"].get("event") == q["event"] and a < r["ts"] < b]
        for d in hits:
            failures.append(f"not quiet: {q['event']} {d.get('subtask_id') or d.get('task_id')} "
                            f"between fault {q['after_fault']} and fault {q['before_fault']}")
    return failures


# ------------------------------------------------------------------ the bus
class Bus:
    """One MQTT connection: sends jobs and commands, records what it sees."""

    def __init__(self):
        self.lock = threading.Lock()
        self.rows: List[Dict[str, Any]] = []
        self.status: Optional[Dict[str, Any]] = None
        self.twin: Optional[Dict[str, Any]] = None
        self.info: Optional[Dict[str, Any]] = None
        # Tasks whose final event we have seen. scheduler/status is a snapshot up to
        # 5 s old, so it can still list them as active right after they finished.
        self.finished: set = set()
        self.listeners: List[Callable[[Dict[str, Any]], None]] = []
        self.connected = threading.Event()
        self._last_state_row = 0.0
        self.client = make_client(f"scenarios_{uuid.uuid4().hex[:6]}", clean_session=True)
        self.client.on_connect = guarded(self._on_connect)
        self.client.on_message = guarded(self._on_message)

    def _on_connect(self, c, u, flags, rc, props):
        if connected_ok(rc):
            c.subscribe(config.topic("#"), qos=1)
            self.connected.set()

    def _on_message(self, c, u, msg):
        topic = msg.topic[len(config.TOPIC_PREFIX):]
        data = parse_json(msg) if msg.payload else None
        now = time.time()
        with self.lock:
            if topic == "twin/state":
                self.twin = data
                if now - self._last_state_row < 1.0:
                    return
                self._last_state_row = now
            elif topic == config.FLEET_STATUS_TOPIC:
                self.status = data
            elif topic == "twin/info":
                self.info = data
            elif topic == config.EVENT_TOPIC and isinstance(data, dict) and data.get("event") in FINAL \
                    and data.get("task_id"):
                self.finished.add(data["task_id"])
            row = {"ts": now, "topic": topic, "data": data, "retain": bool(msg.retain)}
            self.rows.append(row)
            listeners = list(self.listeners)
        for fn in listeners:
            fn(row)

    def connect(self):
        start(self.client)
        if not self.connected.wait(30):
            raise SystemExit("FAIL: no broker connection")

    def close(self):
        stop(self.client)

    def twin_cmd(self, cmd: Dict[str, Any]):
        self.client.publish(config.topic("twin/control"), json.dumps(cmd), qos=1)

    def scheduler_cmd(self, cmd: Dict[str, Any]):
        self.client.publish(config.topic(config.COMMAND_TOPIC), json.dumps(cmd), qos=1)

    def submit(self, instruction: Dict[str, Any]) -> str:
        rid = uuid.uuid4().hex[:8]
        self.client.publish(config.topic(config.INSTRUCTION_TOPIC), json.dumps({**instruction, "request_id": rid}), qos=1)
        return rid

    def wait(self, pred: Callable[[], bool], timeout: float, step: float = 0.5) -> bool:
        end = time.time() + timeout
        while time.time() < end:
            with self.lock:
                if pred():
                    return True
            time.sleep(step)
        with self.lock:
            return pred()

    # ---- fleet state (call under self.lock) --------------------------------------------------
    def fleet_ready(self) -> bool:
        st = self.status
        if not st or self.twin is None or time.time() - float(st.get("ts", 0)) > 30:
            return False
        robots = {r["id"]: r for r in st.get("robots", [])}
        return all(robots.get(r, {}).get("healthy") and robots[r].get("status") == "idle" for r in ROBOTS) \
            and not any(t.get("state") == "active" for t in st.get("tasks", []))

    def plant_clear(self) -> bool:
        tw = self.twin or {}
        return not tw.get("parts") and (tw.get("conveyor") or {}).get("state") == "IDLE"

    def why_not_ready(self) -> str:
        st = self.status or {}
        robots = {r["id"]: r for r in st.get("robots", [])}
        out = [f"{r}: {robots.get(r, {}).get('status')} {robots.get(r, {}).get('health_problem') or ''}".strip()
               for r in ROBOTS]
        active = [t.get("task_id") for t in st.get("tasks", []) if t.get("state") == "active"]
        tw = self.twin or {}
        return "; ".join(out) + (f"; active tasks {active}" if active else "") + \
            f"; belt {(tw.get('conveyor') or {}).get('state')}, parts {[p.get('id') for p in tw.get('parts') or []]}"


# ------------------------------------------------------------------ running one scenario
def run_scenario(bus: Bus, sc: Dict[str, Any], log=print) -> Dict[str, Any]:
    started = time.time()
    mine: set = set()
    finals: Dict[str, str] = {}
    fired: List[str] = []
    fired_at: Dict[int, float] = {}
    timers: List[threading.Timer] = []
    start_index = len(bus.rows)
    first_job_at = [None]

    def fire(i, f):
        if "twin" in f:
            bus.twin_cmd(f["twin"])
        else:
            bus.scheduler_cmd(f["scheduler"])
        fired_at[i] = time.time()
        fired.append(json.dumps(f.get("twin") or f.get("scheduler")))
        log(f"    fault {i}: {fired[-1]}")

    counters = [0] * len(sc.get("faults", []))

    def on_row(row):
        d = row["data"]
        if row["topic"] != config.EVENT_TOPIC or not isinstance(d, dict) or d.get("request_id") not in mine:
            return
        if d.get("event") in FINAL:
            finals[d.get("task_id") or d.get("request_id")] = d["event"]
        for i, f in enumerate(sc.get("faults", [])):
            w = f["when"]
            if w.get("event") != d.get("event"):
                continue
            if any(d.get(k) != w[k] for k in ("action", "zone", "robot_id", "branch") if k in w):
                continue
            counters[i] += 1
            if counters[i] == int(w.get("nth", 1)):
                t = threading.Timer(float(w.get("delay_s", 0.0)), fire, args=(i, f))
                t.daemon = True
                timers.append(t)
                t.start()

    with bus.lock:
        bus.listeners.append(on_row)
    try:
        for cmd in sc.get("setup", []):
            bus.twin_cmd(cmd)
        time.sleep(1.0 if sc.get("setup") else 0.0)
        n = int(sc["jobs"]["count"])
        for i in range(n):
            mine.add(bus.submit(sc["jobs"]["instruction"]))
            first_job_at[0] = first_job_at[0] or time.time()
            time.sleep(float(sc["jobs"]["spacing_s"]))
        for i, f in enumerate(sc.get("faults", [])):
            if "after_s" in f["when"]:
                t = threading.Timer(max(0.0, first_job_at[0] + float(f["when"]["after_s"]) - time.time()), fire,
                                    args=(i, f))
                t.daemon = True
                timers.append(t)
                t.start()
        timeout = float(sc.get("timeout_s", 600))
        finished = bus.wait(lambda: len(finals) >= n, timeout)
        time.sleep(2.0)                         # late twin events (a bin delivery) and statuses
    finally:
        with bus.lock:
            bus.listeners.remove(on_row)
        for t in timers:
            t.cancel()
    with bus.lock:
        rows = bus.rows[start_index:]
        bins = ((bus.info or {}).get("layout") or {}).get("bins") or {}
    ours = [r for r in rows if r["topic"] != config.EVENT_TOPIC
            or (isinstance(r["data"], dict) and r["data"].get("request_id") in mine)]
    result = report.compute(ours)
    result.update(scenario=sc["name"], duration_s=round(time.time() - started, 1), faults_fired=fired,
                  finished=finished)
    failures = [] if finished else [f"timeout: {len(finals)} of {n} jobs finished in {sc.get('timeout_s', 600)} s"]
    failures += check_invariants(rows, bins, sc.get("invariants", ["no_misroute", "no_unchecked_pass"]))
    failures += check_expectations(result, sc.get("expect") or {})
    expected_faults = len(sc.get("faults", []))
    if len(fired) < expected_faults:
        failures.append(f"only {len(fired)} of {expected_faults} faults fired (their trigger never happened)")
    failures += check_quiet(ours, sc.get("quiet", []), fired_at)
    result["failures"] = failures
    result["passed"] = not failures
    return result


def teardown(bus: Bus, sc: Optional[Dict[str, Any]], log=print, timeout: float = 240) -> bool:
    """Bring the plant and the fleet back to a clean, idle state."""
    for cmd in (sc or {}).get("teardown", []):
        bus.twin_cmd(cmd)
    with bus.lock:
        active = [t["task_id"] for t in (bus.status or {}).get("tasks", [])
                  if t.get("state") == "active" and t.get("task_id") not in bus.finished]
        camera = {k: v for k, v in (((bus.info or {}).get("layout") or {}).get("camera") or {}).items()
                  if not k.startswith("_")}
    for tid in active:
        log(f"    teardown: cancel {tid}")
        bus.scheduler_cmd({"cmd": "cancel_task", "task_id": tid})
    for cmd in RESTORE + ([{"cmd": "camera_rates", **camera}] if camera else []):
        bus.twin_cmd(cmd)
    end = time.time() + timeout
    while time.time() < end:
        with bus.lock:
            if bus.fleet_ready() and bus.plant_clear():
                return True
            robots = {r["id"]: r for r in (bus.status or {}).get("robots", [])}
            busy_tasks = any(t.get("state") == "active" for t in (bus.status or {}).get("tasks", []))
        if not busy_tasks:
            for rid in ROBOTS:
                if robots.get(rid, {}).get("status") in ("error", "maintenance"):
                    bus.scheduler_cmd({"cmd": "reset_robot", "robot_id": rid})
                    if robots[rid].get("status") == "maintenance":
                        bus.scheduler_cmd({"cmd": "set_maintenance", "robot_id": rid, "on": False})
        for cmd in ({"cmd": "opta_reset"}, {"cmd": "clear_part", "where": "belt"}):
            bus.twin_cmd(cmd)
        with bus.lock:
            arm = (bus.twin or {}).get("arm") or {}
            travel = (((bus.info or {}).get("layout") or {}).get("arm") or {}).get("travel_joints")
        if arm.get("project") is None and travel and arm.get("joints") is not None and \
                any(abs(float(a) - float(b)) > 0.5 for a, b in zip(arm["joints"], travel)):
            bus.twin_cmd({"cmd": "arm_home"})        # a cancelled project leaves the arm where it stopped
        time.sleep(3)
    with bus.lock:
        log(f"    teardown did not settle: {bus.why_not_ready()}")
    return False


def summary_line(r: Dict[str, Any]) -> str:
    j = r["jobs"]
    tw = r.get("twin") or {}
    return (f"{'PASS' if r['passed'] else 'FAIL'}  {r['scenario']:<26} {r['duration_s']:>6.0f} s  "
            f"jobs {j['completed']}/{j['accepted']} done, {j['failed']} failed, {j['cancelled']} cancelled; "
            f"retries {r['retries']['total']}; delivered {tw.get('delivered', 0)}, misrouted {tw.get('misrouted', 0)}")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("names", nargs="*", help="scenario file names (default: all)")
    p.add_argument("--dir", default=os.environ.get("SCENARIO_DIR", SCENARIO_DIR))
    p.add_argument("--list", action="store_true")
    p.add_argument("--out", help="write the results as JSON")
    p.add_argument("--keep-going", action="store_true", help="run the next scenario even if a teardown failed")
    args = p.parse_args(argv)
    if not config.TEST_MODE:
        sys.exit("Scenarios inject faults into the digital twin: TEST mode only (RUN_MODE=test).")
    paths = sorted(glob.glob(os.path.join(args.dir, "*.json")))
    if args.names:
        by_name = {os.path.splitext(os.path.basename(pth))[0]: pth for pth in paths}
        missing = [n for n in args.names if n not in by_name]
        if missing:
            sys.exit(f"unknown scenario(s) {missing}; have {sorted(by_name)}")
        paths = [by_name[n] for n in args.names]
    scenarios = [load_scenario(pth) for pth in paths]
    if args.list:
        for sc in scenarios:
            print(f"{sc['name']:<28} {sc.get('description', '')}")
        return 0

    bus = Bus()
    bus.connect()
    print(f"{config.describe_mode()}\nwaiting for an idle, healthy fleet and the twin...", flush=True)
    if not bus.wait(lambda: bus.fleet_ready() and bus.info is not None, 300, 1.0):
        print("the fleet is not idle: cleaning up first", flush=True)
        if not teardown(bus, None):
            bus.close()
            sys.exit("FAIL: the fleet never became idle and healthy")
    results = []
    try:
        for sc in scenarios:
            print(f"\n== {sc['name']}: {sc.get('description', '')}", flush=True)
            try:
                res = run_scenario(bus, sc, log=lambda m: print(m, flush=True))
            finally:
                clean = teardown(bus, sc, log=lambda m: print(m, flush=True))
            res["teardown_clean"] = clean
            if not clean:
                res["failures"].append("teardown: the fleet did not return to idle and healthy")
                res["passed"] = False
            results.append(res)
            print("  " + summary_line(res), flush=True)
            for f in res["failures"]:
                print(f"    - {f}", flush=True)
            if not clean and not args.keep_going:
                print("stopping: the next scenario would not start from a clean plant", flush=True)
                break
    finally:
        bus.close()
    print("\n" + "\n".join(summary_line(r) for r in results))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=1, default=str)
    passed = all(r["passed"] for r in results) and len(results) == len(scenarios)
    print(f"\n{sum(r['passed'] for r in results)} of {len(scenarios)} scenarios passed")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
