"""
simulation/twin/world.py
------------------------
The digital twin's plant model: one shared, lock-protected world with the
ONIX base, the Dobot Nova 2 on it, the Opta conveyor with its camera, the
part source and the bins. Every part is tracked from the moment the arm
picks it up until it lands in a bin, together with its TRUE quality, so the
twin can check what the real system can't: whether each part was routed
correctly.

The hardware emulators are thin protocol layers on top of this model: the
ONIX API (onix.py, around tools/onix_simulator.py), the Dobot dashboard and
real-time feedback ports (dobot.py, feedback.py). The Opta state machine and
the camera model live here, in World. Optional seeded disturbances: noise.py;
what survives a twin restart: persist.py.
"""

import itertools
import json
import math
import random
import threading
import time
from typing import Any, Dict, List, Optional

import stations as stations_mod
from simulation.twin.noise import Noise

OPTA_STATES = ("IDLE", "RUN_TO_CAMERA", "SETTLE", "WAIT_RESULT", "WAIT_EXIT_CLEAR", "RUN_TO_EXIT", "AT_EXIT",
               "STOPPED", "FAULT")
SENSOR_WINDOW_M = 0.06


class Part:
    _ids = itertools.count(1)

    def __init__(self, product: str, defective: bool, pid: Optional[str] = None):
        self.id = pid or f"P{next(self._ids):04d}"
        self.product = product
        self.defective = defective
        self.where = "gripper"           # gripper | belt | bin | removed
        self.s = 0.0                     # position on the belt (m from S1)
        self.bin: Optional[str] = None
        self.verdict: Optional[str] = None   # OK | NG | INVALID (what the camera said)
        self.created = time.time()
        self.finished: Optional[float] = None

    def view(self) -> Dict[str, Any]:
        return {"id": self.id, "product": self.product, "defective": self.defective, "where": self.where,
                "s": round(self.s, 3), "bin": self.bin, "verdict": self.verdict}


class World:
    def __init__(self, layout: Dict[str, Any], stations_path: str, site: Dict[str, Any],
                 arm_projects: Dict[str, Dict[str, str]], speed: float = 1.0, seed: Optional[int] = None):
        self.lock = threading.RLock()
        self.layout = layout
        self.stations_path = stations_path
        self.site = site
        self.speed = speed
        self.rng = random.Random(seed)
        self.noise = Noise(layout.get("noise"), seed)   # all knobs 0 = the ideal plant (no draws)
        self.events: List[Dict[str, Any]] = []      # twin-side events, drained by the engine
        self.parts: List[Part] = []
        self.part_seq = 0                             # last part number (continues after a restore, persist.py)

        # ---- arm ------------------------------------------------------------------------
        arm = layout["arm"]
        self.travel_joints = [float(j) for j in arm["travel_joints"]]
        self.arm = {"mode": 5, "joints": list(self.travel_joints), "project": None, "action": None,
                    "location": None, "phase": None, "holding": None, "alarms": [], "register": {0: 0},
                    "fail_next": False, "progress": 0.0,
                    "qd": [0.0] * 6, "q_target": None}      # joint speed / segment target (real-time feedback)
        # project name -> (action, location), from the SAME projects map the arm agent uses
        self.projects = {proj: (action, loc) for action, by_loc in arm_projects.items() for loc, proj in by_loc.items()}

        # ---- conveyor + camera ----------------------------------------------------------
        cv = layout["conveyor"]
        self.cv = cv
        self.opta = {"state": "IDLE", "since": time.time(), "fault": "NONE", "motor": False, "cycle": 0,
                     "last": None, "jam": False, "camera_online": True, "pending_result_at": None,
                     "s1_since": None, "s3_clear_since": None, "force_next": None, "warnings": []}
        self.camera = dict(layout.get("camera", {}))
        self.publish_result = None    # set by the engine: fn(payload)

        # ---- AMR (pose lives in the ONIX emulator; set by the engine) -----------------------
        self.onix = None
        self.amr_cfg = layout["amr"]

        # ---- sources / bins / stats -------------------------------------------------------
        self.sources = {name: {"product": s.get("product", "PART"), "stock": s.get("stock")}
                        for name, s in layout.get("sources", {}).items()}
        self.bins = {name: {"count": 0, "good": 0, "bad": 0, "label": b.get("label", name), "kind": b.get("kind")}
                     for name, b in layout.get("bins", {}).items()}
        self.stats = {"picked": 0, "inspected": 0, "ok": 0, "ng": 0, "invalid": 0, "delivered": 0,
                      "correct": 0, "misrouted": 0, "lost_on_restart": 0, "cycle_times": []}

    # ------------------------------------------------------------------ helpers
    def event(self, kind: str, text: str, **fields):
        self.events.append({"ts": time.time(), "kind": kind, "text": text, **fields})

    def location_pose(self, name: str):
        data = stations_mod.load(self.stations_path)
        return stations_mod.location_pose(data, name)[:3]

    def amr_pose(self):
        st = self.onix.status() if self.onix else {"x": 0.0, "y": 0.0, "angle": 0.0}
        return st["x"], st["y"], st["angle"]

    def base_at(self, location: str) -> Optional[str]:
        """None if the base is within the arm's reach of `location`, else why not."""
        try:
            gx, gy, _ = self.location_pose(location)
        except (OSError, ValueError, stations_mod.LocationError) as e:
            return str(e)
        x, y, _ = self.amr_pose()
        d = math.hypot(x - gx, y - gy)
        if d > float(self.layout["arm"].get("reach_tolerance_m", 0.25)):
            return f"base is {d:.2f} m from {location}: out of reach"
        if self.onix and (self.onix.lin or self.onix.ang):
            return "base is moving"
        return None

    def is_conveyor_location(self, location: str) -> bool:
        return location == self.cv.get("location") or bool(
            (self.site.get("locations", {}).get(location) or {}).get("conveyor"))

    def part_on_belt(self) -> Optional[Part]:
        return next((p for p in self.parts if p.where == "belt"), None)

    def sensors(self) -> Dict[str, bool]:
        L, cam = float(self.cv["length_m"]), float(self.cv["camera_at"])
        s1 = s2 = s3 = False
        for p in self.parts:
            if p.where != "belt":
                continue
            s1 |= p.s <= SENSOR_WINDOW_M
            s2 |= abs(p.s - cam) <= SENSOR_WINDOW_M
            s3 |= p.s >= L - SENSOR_WINDOW_M
        return {"s1": s1, "s2": s2, "s3": s3}

    # ------------------------------------------------------------------ arm actions (called by dobot.py)
    def arm_grasp(self, action: str, location: str) -> Optional[str]:
        """The moment the gripper closes/opens. Returns None on success, else
        the reason the project reports failure (result register = 2)."""
        with self.lock:
            if self.arm["fail_next"]:
                self.arm["fail_next"] = False
                return "injected: grasp check failed"
            why = self.base_at(location)
            if why:
                return why
            if self.noise.arm_grasp_fails():
                return "grasp check failed (noise: arm_grasp_fail_p)"
            holding = self.arm["holding"]
            if action == "pick":
                if holding:
                    return f"gripper already holds {holding.id}"
                if self.is_conveyor_location(location):
                    p = self.part_on_belt()
                    if p is None or not self.sensors()["s3"]:
                        return "no part at the belt exit (S3)"
                    p.where = "gripper"
                    self.arm["holding"] = p
                    self.event("arm", f"picked {p.id} from the belt exit")
                    return None
                src = self.sources.get(location)
                if src is None:
                    return f"nothing to pick at {location}"
                if src["stock"] is not None and src["stock"] <= 0:
                    return f"{location} is empty"
                if src["stock"] is not None:
                    src["stock"] -= 1
                self.part_seq += 1
                p = Part(src["product"], self.rng.random() < float(self.camera.get("defect_rate", 0.0)),
                         pid=f"P{self.part_seq:04d}")
                self.parts.append(p)
                self.arm["holding"] = p
                self.stats["picked"] += 1
                self.event("arm", f"picked {p.id} ({p.product}) at {location}"
                           + (" [truly DEFECTIVE]" if p.defective else ""))
                return None
            # place
            if not holding:
                return "gripper is empty"
            if self.is_conveyor_location(location):
                if self.part_on_belt() is not None:
                    return "belt is occupied"
                holding.where, holding.s = "belt", 0.0
                self.arm["holding"] = None
                self.opta["s1_since"] = None
                self.event("conveyor", f"{holding.id} placed on the belt at S1")
                return None
            if location in self.bins:
                b = self.bins[location]
                holding.where, holding.bin, holding.finished = "bin", location, time.time()
                self.arm["holding"] = None
                b["count"] += 1
                b["bad" if holding.defective else "good"] += 1
                self.stats["delivered"] += 1
                correct = (b["kind"] == "bad") == holding.defective
                self.stats["correct" if correct else "misrouted"] += 1
                self.stats["cycle_times"] = (self.stats["cycle_times"] + [holding.finished - holding.created])[-50:]
                self.event("bin", f"{holding.id} delivered to {location}: "
                           + ("correct" if correct else "MISROUTED (true quality "
                              + ("bad" if holding.defective else "good") + ")"), correct=correct)
                return None
            holding.where = "removed"
            self.arm["holding"] = None
            self.event("arm", f"{holding.id} put down at {location} (not a bin)")
            return None

    def exit_part_ready(self) -> bool:
        with self.lock:
            return self.opta["state"] == "AT_EXIT" and self.sensors()["s3"]

    # ------------------------------------------------------------------ conveyor (Opta state machine)
    def _enter(self, state: str, why: str):
        old = self.opta["state"]
        self.opta["state"], self.opta["since"] = state, time.time()
        self.event("opta", f"{old} -> {state}: {why}")

    def _fault(self, fault: str, why: str):
        if self.opta["state"] == "FAULT":
            return
        self.opta["fault"] = fault
        self._enter("FAULT", why)

    def opta_reset(self):
        with self.lock:
            if self.opta["state"] in ("FAULT", "STOPPED"):
                self.opta["fault"] = "NONE"
                self._enter("IDLE", "RESET")

    def opta_stop(self):
        with self.lock:
            if self.opta["state"] not in ("FAULT", "STOPPED"):
                self._enter("STOPPED", "STOP")

    def _camera_verdict(self, p: Part) -> Dict[str, Any]:
        self.opta["cycle"] += 1
        cycle = self.opta["cycle"]
        forced, self.opta["force_next"] = self.opta["force_next"], None
        invalid = forced == "invalid" or (forced is None and self.rng.random() < float(self.camera.get("invalid_rate", 0)))
        if invalid:
            p.verdict = "INVALID"
            return {"x": None, "y": None, "theta": None, "result": "NG", "valid": False, "cycle": cycle,
                    "raw": "garbage"}
        if forced in ("OK", "NG"):
            ok = forced == "OK"
        elif p.defective:
            ok = self.rng.random() < float(self.camera.get("miss_rate", 0))
        else:
            ok = self.rng.random() >= float(self.camera.get("false_reject_rate", 0))
        x, y = round(self.rng.uniform(5, 45), 3), round(self.rng.uniform(5, 45), 3)
        th = round(self.rng.uniform(-180, 180), 3)
        verdict = "OK" if ok else "NG"
        p.verdict = verdict
        return {"x": x, "y": y, "theta": th, "result": verdict, "valid": True, "cycle": cycle,
                "raw": f"{x};{y};{th};{verdict};"}

    def _tick_conveyor(self, now: float, dt: float):
        o, cv = self.opta, self.cv
        L, cam = float(cv["length_m"]), float(cv["camera_at"])
        sens = self.sensors()
        st, in_state = o["state"], now - o["since"]
        o["s1_since"] = (o["s1_since"] or now) if sens["s1"] else None
        travel_to = float(cv.get("travel_timeout_s", 15))

        if st == "IDLE":
            if sens["s2"]:
                self._enter("SETTLE", "object already at camera")
            elif sens["s1"] and not sens["s3"] and now - o["s1_since"] >= float(cv.get("start_delay_s", 0.5)):
                o["belt_factor"] = self.noise.belt_speed_factor()     # 1.0 unless belt_speed_jitter
                self._enter("RUN_TO_CAMERA", "S1 detected, S3 clear")
        elif st == "RUN_TO_CAMERA":
            if sens["s2"]:
                self._enter("SETTLE", "S2 detected")
            elif in_state > travel_to:
                self._fault("S2_TIMEOUT", "object did not reach S2 (jam / sensor / drive)")
        elif st == "SETTLE":
            if in_state >= float(cv.get("settle_s", 0.4)):
                self._enter("WAIT_RESULT", "settled at camera" + (", trigger sent" if cv.get("trigger_mode") == "tcp" else ""))
                o["pending_result_at"] = (now + float(cv.get("camera_time_s", 0.8)) + self.noise.camera_delay_s()
                                          if o["camera_online"] else None)
        elif st == "WAIT_RESULT":
            if o["pending_result_at"] is None and o["camera_online"]:
                o["pending_result_at"] = now + float(cv.get("camera_time_s", 0.8)) + self.noise.camera_delay_s()
            if o["pending_result_at"] is not None and now >= o["pending_result_at"]:
                o["pending_result_at"] = None
                p = self.part_on_belt()
                if p is not None:
                    payload = self._camera_verdict(p)
                    self.stats["inspected"] += 1
                    self.stats["invalid" if not payload["valid"] else ("ok" if payload["result"] == "OK" else "ng")] += 1
                    o["last"] = {**payload, "part": p.id, "ts": now}
                    if self.publish_result:
                        self.publish_result(payload, in_state)
                    self.event("camera", f"{p.id}: {payload['result']}" + ("" if payload["valid"] else " (invalid message)")
                               + (" [truly DEFECTIVE]" if p.defective else " [truly good]"), part=p.id)
                    if sens["s3"]:
                        self._enter("WAIT_EXIT_CLEAR", "result received, S3 occupied")
                    else:
                        self._enter("RUN_TO_EXIT", "result received, S3 clear")
            elif in_state > float(cv.get("result_timeout_s", 10)):
                self._fault("RESULT_TIMEOUT", "no camera result within the timeout")
        elif st == "WAIT_EXIT_CLEAR":
            if not sens["s3"]:
                o["s3_clear_since"] = o["s3_clear_since"] or now
                if now - o["s3_clear_since"] >= float(cv.get("exit_clear_s", 0.5)):
                    o["s3_clear_since"] = None
                    self._enter("RUN_TO_EXIT", "S3 cleared")
            else:
                o["s3_clear_since"] = None
        elif st == "RUN_TO_EXIT":
            if sens["s3"]:
                self._enter("AT_EXIT", "S3 detected")
            elif in_state > travel_to:
                self._fault("S3_TIMEOUT", "object did not reach S3 (jam / sensor / drive)")
        elif st == "AT_EXIT":
            if not sens["s3"]:
                self._enter("IDLE", "object removed from S3")

        o["motor"] = o["state"] in ("RUN_TO_CAMERA", "RUN_TO_EXIT")
        if o["motor"] and not o["jam"]:
            step = float(cv.get("speed_mps", 0.15)) * self.speed * dt * o.get("belt_factor", 1.0)
            for p in self.parts:
                if p.where != "belt":
                    continue
                if o["state"] == "RUN_TO_CAMERA" and p.s < cam:
                    p.s = min(cam, p.s + step)          # the drive stops the part at S2
                else:
                    p.s = min(L, p.s + step)
        o["warnings"] = [w for w, on in (("camera offline", not o["camera_online"]),
                                          ("belt jammed", o["jam"]),
                                          ("exit blocked", o["state"] == "WAIT_EXIT_CLEAR")) if on]

    # ------------------------------------------------------------------ battery
    def _tick_battery(self, dt: float):
        sim = self.onix
        if sim is None:
            return
        a = self.amr_cfg
        with sim._lock:
            moved = abs(sim.lin) * dt
            drain = moved * float(a.get("battery_drain_per_m", 0.15)) + dt / 60 * float(a.get("battery_idle_drain_per_min", 0.05))
            charge_loc = a.get("charge_location")
            charging = False
            if charge_loc and not sim.lin and not sim.ang:
                try:
                    gx, gy, _ = self.location_pose(charge_loc)
                    charging = math.hypot(sim.x - gx, sim.y - gy) < 0.15
                except Exception:
                    charging = False
            if charging:
                sim.battery = min(100.0, sim.battery + dt / 60 * float(a.get("charge_per_min", 6.0)) * self.speed)
            else:
                sim.battery = max(0.0, sim.battery - drain)
            self.amr_charging = charging

    def tick(self, dt: float):
        with self.lock:
            now = time.time()
            self._tick_conveyor(now, dt)
            self._tick_battery(dt)

    def arm_feedback_state(self) -> Dict[str, Any]:
        """Copy of what the real-time feedback port reports, taken under the lock."""
        with self.lock:
            return {"mode": self.arm["mode"], "joints": list(self.arm["joints"]), "qd": list(self.arm["qd"]),
                    "q_target": list(self.arm["q_target"]) if self.arm["q_target"] else None}

    # ------------------------------------------------------------------ snapshot for the GUI
    def snapshot(self) -> Dict[str, Any]:
        with self.lock:
            st = self.onix.status() if self.onix else {}
            sim = self.onix
            amr = {"x": st.get("x"), "y": st.get("y"), "theta": st.get("angle"), "lin": st.get("linear_speed"),
                   "ang": st.get("angular_speed"), "battery": round(float(st.get("percentage", 0)), 1),
                   "estop": bool(st.get("emergency")), "localization": st.get("confidence"),
                   "goal": list(sim.goal) if sim and sim.goal else None,
                   "blocked": bool(sim and sim.block_after_m is not None),
                   "charging": getattr(self, "amr_charging", False),
                   "arrival_offset": getattr(sim, "last_offset", None)}
            arm = {k: self.arm[k] for k in ("mode", "joints", "project", "action", "location", "phase", "alarms",
                                            "progress")}
            arm["holding"] = self.arm["holding"].id if self.arm["holding"] else None
            o = self.opta
            conveyor = {"state": o["state"], "fault": o["fault"], "motor": o["motor"], "cycle": o["cycle"],
                        "sensors": self.sensors(), "last": o["last"], "jam": o["jam"],
                        "camera_online": o["camera_online"], "warnings": o["warnings"],
                        "in_state_s": round(time.time() - o["since"], 1)}
            ct = self.stats["cycle_times"]
            stats = {k: v for k, v in self.stats.items() if k != "cycle_times"}
            stats["avg_cycle_s"] = round(sum(ct) / len(ct), 1) if ct else None
            live = [p for p in self.parts if p.where in ("gripper", "belt")]
            recent = [p for p in self.parts if p.where == "bin"][-12:]
            return {"ts": time.time(), "speed": self.speed, "amr": amr, "arm": arm, "conveyor": conveyor,
                    "parts": [p.view() for p in live], "recent": [p.view() for p in recent],
                    "bins": self.bins, "sources": self.sources, "stats": stats, "camera": self.camera,
                    "noise": self.noise.view()}


def load_json(path: str) -> Dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)
