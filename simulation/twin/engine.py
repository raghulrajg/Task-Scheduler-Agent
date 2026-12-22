"""
simulation/twin/engine.py
-------------------------
The digital twin of the cell. One process that stands in for all the
hardware, speaking each device's REAL interface, so the real agents run
against it unchanged:

  ONIX AMR        HTTP :3000 /map/live, WS :4000 nav, WS :7000 status   (onix.py around tools/onix_simulator.py)
  Dobot Nova 2    TCP :29999 dashboard, RunScript("<project>")           (dobot.py)
                  TCP :30004 real-time feedback, 1440 bytes / 8 ms      (feedback.py)
  Opta conveyor   MQTT <prefix>autonomous/product/Transformation         (world.py state machine, like the deploy sketch)
  SC3000 camera   verdict per part, from the part's TRUE quality         (world.py)

Every part is tracked with its true quality, so the twin also checks the
whole process: was every bad part sent to the reject bin?

With TWIN_STATE_PATH set (Docker: the twin-state volume), counters, bins,
stock and where the AMR and arm stand survive a twin restart (persist.py).

It also publishes:
  <prefix>twin/state     ~5 Hz  full world snapshot (GUI)
  <prefix>twin/events           what happened in the plant (GUI log)
  <prefix>twin/links     0.5 Hz who is connected to each emulated device interface (GUI links panel)
and takes fault injections / operator actions on <prefix>twin/control.

TEST mode only (topics under "sim/"): it refuses to start in REAL mode, so a
simulated verdict can never reach the real fleet.

    RUN_MODE=test python3 -m simulation.twin.engine --config-dir simulation/config
"""

import argparse
import json
import logging
import os
import signal
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)

import modes  # noqa: E402
modes.apply_cli_mode()
import config  # noqa: E402
from mqtt_common import connected_ok, guarded, make_client, parse_json, start, stop  # noqa: E402
from simulation.twin.dobot import DobotEmulator  # noqa: E402
from simulation.twin.feedback import FeedbackServer  # noqa: E402
from simulation.twin.onix import TwinOnix  # noqa: E402
from simulation.twin.persist import Persister  # noqa: E402
from simulation.twin.world import World, load_json  # noqa: E402
import stations as stations_mod  # noqa: E402

logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("twin")


def build_map(stations_path: str):
    data = stations_mod.load(stations_path)
    return {"header": {"mapName": (data.get("map") or {}).get("name", "digital twin")},
            "advancedPointList": [{"instanceName": n, "className": s.get("class", "LocationMark"),
                                   "pos": {"x": s["x"], "y": s["y"]}, "dir": s["theta"]}
                                  for n, s in data.get("stations", {}).items()]}


class TwinEngine:
    def __init__(self, args):
        cdir = args.config_dir
        self.layout = load_json(os.path.join(cdir, "twin_layout.json"))
        self.stations_path = os.path.join(cdir, "stations.json")
        site = load_json(os.environ.get("SITE_CONFIG_PATH", os.path.join(ROOT, "site.json")))
        arm_cfg = load_json(os.path.join(cdir, "agents", "robot_01_arm.json"))
        self.world = World(self.layout, self.stations_path, site, arm_cfg["driver"]["projects"],
                           speed=args.speed, seed=args.seed)
        a = self.layout["amr"]
        self.onix = TwinOnix(build_map(self.stations_path), ports=tuple(args.onix_ports),
                             speed=float(a.get("speed_mps", 0.5)) * args.speed,
                             turn_speed=float(a.get("turn_speed_rps", 1.0)) * args.speed,
                             status_hz=5.0, start=tuple(a.get("start", (0, 0, 0))), host=args.host,
                             noise=self.world.noise)
        self.onix.battery = float(a.get("battery_start", 90.0))
        self.world.onix = self.onix
        # restore before the Dobot port opens: the agents wait for it (compose health check)
        self.persist = Persister(self.world, args.state_path, args.state_save_s) if args.state_path else None
        if self.persist:
            self.persist.restore()
        self.dobot = DobotEmulator(self.world, host=args.host, port=args.dobot_port)
        self.feedback = (FeedbackServer(self.world.arm_feedback_state, host=args.host, port=args.feedback_port)
                         if args.feedback_port >= 0 else None)
        self.world.publish_result = self._publish_result
        self.client = make_client("digital_twin", clean_session=True)
        self.t_state = config.topic("twin/state")
        self.t_events = config.topic("twin/events")
        self.t_control = config.topic("twin/control")
        self.t_result = config.topic(self.layout["conveyor"]["result_topic"])
        self.hz = args.hz
        self.t_links = config.topic("twin/links")
        self.last_verdict_at = None
        self._stop = threading.Event()
        logger.info("ONIX emulator %s, Dobot emulator :%s, Opta results on %s", self.onix.ports, self.dobot.port,
                    self.t_result)
        if self.world.noise.active:
            logger.info("sim-to-real noise ON (seed %s): %s", args.seed, self.world.noise.view()["knobs"])

    # ---- MQTT -----------------------------------------------------------------------------
    def _publish_result(self, payload, _in_state):
        if self.layout["conveyor"].get("add_age_ms"):
            payload = {**payload, "age_ms": 0}
        self.client.publish(self.t_result, json.dumps(payload), qos=0)
        self.last_verdict_at = time.time()
        logger.info("Opta -> %s %s", self.t_result, payload)

    def links(self):
        """The emulated device interfaces and who uses them: the device side of the GUI's links panel."""
        now = time.time()

        def age(t):
            return round(now - t, 1) if t else None
        o, d, ports = self.onix, self.dobot, self.onix.ports
        last_cmd = d.last_command
        out = [{"device": "ONIX AMR", "interface": f"WS :{ports['control']} navigation",
                "clients": o.ws_clients["control"], "last_s": age(o.last_goal_at), "last": "goal"},
               {"device": "ONIX AMR", "interface": f"WS :{ports['status']} status", "clients": o.ws_clients["status"],
                "last_s": age(o.ws_last["status"]), "last": "connection"},
               {"device": "Dobot Nova 2", "interface": f"TCP :{d.port} dashboard", "clients": len(d.clients),
                "last_s": age(last_cmd[0]) if last_cmd else None, "last": last_cmd[1] if last_cmd else None}]
        if self.feedback:
            fb = self.feedback.stats()
            out.append({"device": "Dobot Nova 2", "interface": f"TCP :{fb['port']} real-time feedback (8 ms)",
                        "clients": len(fb["clients"]), "packets": fb["sent"]})
        out.append({"device": "Opta + SC3000", "interface": f"MQTT {self.t_result}",
                    "last_s": age(self.last_verdict_at), "last": "verdict"})
        return {"ts": now, "links": out}

    def _on_connect(self, c, u, flags, rc, props):
        if connected_ok(rc):
            c.subscribe(self.t_control, qos=1)
            c.publish(config.topic("twin/info"), json.dumps({
                "ts": time.time(), "layout": self.layout, "stations": stations_mod.load(self.stations_path),
                "onix_ports": self.onix.ports, "dobot_port": self.dobot.port,
                "feedback_port": self.feedback.port if self.feedback else None,
                "state_path": self.persist.path if self.persist else None,
                "noise": self.world.noise.view()}), qos=1, retain=True)

    def _on_message(self, c, u, msg):
        cmd = parse_json(msg)
        if isinstance(cmd, dict):
            try:
                self.control(cmd)
            except Exception as e:
                logger.exception("control command failed")
                self.world.event("control", f"command {cmd.get('cmd')} failed: {e}", level="warn")

    # ---- fault injection / operator actions ----------------------------------------------
    def control(self, cmd):
        w, sim, name = self.world, self.onix, cmd.get("cmd")
        on = bool(cmd.get("on", True))
        with w.lock:
            if name == "amr_estop":
                with sim._lock:
                    sim.emergency = 1 if on else 0
                    if on:
                        sim.goal = None
                w.event("control", f"AMR e-stop {'PRESSED' if on else 'released'}", level="warn" if on else "info")
            elif name == "amr_localization":
                with sim._lock:
                    sim.confidence = float(cmd.get("value", 95))
                w.event("control", f"AMR localization = {sim.confidence:.0f}%")
            elif name == "amr_block":
                with sim._lock:
                    sim.block_after_m = 0.0 if on else None
                    sim._driven = 0.0
                w.event("control", f"AMR path {'BLOCKED' if on else 'clear'}", level="warn" if on else "info")
            elif name == "amr_battery":
                with sim._lock:
                    sim.battery = max(0.0, min(100.0, float(cmd.get("value", 100))))
                w.event("control", f"AMR battery set to {sim.battery:.0f}%")
            elif name == "amr_teleport":
                x, y, th = w.location_pose(cmd["location"]) if cmd.get("location") else (cmd["x"], cmd["y"], cmd.get("theta", 0))
                with sim._lock:
                    sim.x, sim.y, sim.theta, sim.goal = float(x), float(y), float(th), None
                w.event("control", f"AMR moved by hand to ({x:.2f}, {y:.2f})")
            elif name == "arm_alarm":
                if on:
                    w.arm["mode"], w.arm["alarms"] = 9, [int(cmd.get("code", 22))]
                else:
                    w.arm["alarms"] = []
                    if w.arm["mode"] in (9, 11):
                        w.arm["mode"] = 5
                w.event("control", f"arm alarm {'RAISED' if on else 'cleared'}", level="warn" if on else "info")
            elif name == "arm_fail_next":
                w.arm["fail_next"] = True
                w.event("control", "next arm project will fail its grasp check", level="warn")
            elif name == "arm_home":
                w.arm["joints"] = list(w.travel_joints)
                w.arm["qd"], w.arm["q_target"] = [0.0] * 6, None
                w.event("control", "arm jogged back to its travel pose")
            elif name == "camera_offline":
                w.opta["camera_online"] = not on
                w.event("control", f"camera {'OFFLINE' if on else 'online'}", level="warn" if on else "info")
            elif name == "camera_force":
                w.opta["force_next"] = cmd.get("verdict")
                w.event("control", f"next camera result forced to {cmd.get('verdict')}")
            elif name == "camera_rates":
                for k in ("defect_rate", "miss_rate", "false_reject_rate", "invalid_rate"):
                    if k in cmd:
                        w.camera[k] = max(0.0, min(1.0, float(cmd[k])))
                w.event("control", "camera model: " + ", ".join(f"{k}={v}" for k, v in w.camera.items()
                                                                 if not k.startswith("_")))
            elif name == "belt_jam":
                w.opta["jam"] = on
                w.event("control", f"belt {'JAMMED' if on else 'running free'}", level="warn" if on else "info")
            elif name == "opta_reset":
                w.opta_reset()
            elif name == "opta_stop":
                w.opta_stop()
            elif name == "clear_part":
                where = cmd.get("where", "belt")
                for p in w.parts:
                    if p.where == where:
                        p.where = "removed"
                        if where == "gripper":
                            w.arm["holding"] = None
                        w.event("control", f"operator removed {p.id} from the {where}")
            elif name == "speed":
                w.speed = max(0.1, min(10.0, float(cmd.get("value", 1.0))))
                a = self.layout["amr"]
                sim.set_nominal_speed(float(a.get("speed_mps", 0.5)) * w.speed,
                                      float(a.get("turn_speed_rps", 1.0)) * w.speed)
                w.event("control", f"twin speed x{w.speed:g}")
            elif name == "noise":           # {"knobs": {...}, "seed": N}: replaces every knob (missing = 0)
                w.noise.configure(cmd.get("knobs") or {}, cmd.get("seed"))
                w.event("control", "sim-to-real noise " + (f"ON {w.noise.view()['knobs']} seed {w.noise.seed}"
                                                          if w.noise.active else "OFF"))
            elif name == "reset_stats":
                for k in w.stats:
                    w.stats[k] = [] if k == "cycle_times" else 0
                for b in w.bins.values():
                    b.update(count=0, good=0, bad=0)
                w.event("control", "counters reset")
            else:
                w.event("control", f"unknown command {name!r}", level="warn")

    # ---- main loop ---------------------------------------------------------------------------
    def run(self):
        self.client.on_connect = guarded(self._on_connect)
        self.client.on_message = guarded(self._on_message)
        start(self.client)
        signal.signal(signal.SIGTERM, lambda *_: self._stop.set())
        period = 1.0 / self.hz
        physics_dt = 0.05
        last_pub = last_links = 0.0
        last = time.time()
        try:
            while not self._stop.wait(physics_dt):
                now = time.time()
                self.world.tick(now - last)
                last = now
                with self.world.lock:
                    events, self.world.events = self.world.events, []
                for e in events:
                    logger.info("[%s] %s", e["kind"], e["text"])
                    self.client.publish(self.t_events, json.dumps(e), qos=0)
                if now - last_pub >= period:
                    last_pub = now
                    self.client.publish(self.t_state, json.dumps(self.world.snapshot(), default=str), qos=0)
                if now - last_links >= 2.0:
                    last_links = now
                    self.client.publish(self.t_links, json.dumps(self.links()), qos=0)
                if self.persist:
                    self.persist.maybe_save(now)
        except KeyboardInterrupt:
            pass
        finally:
            if self.persist and self.persist.save_now():
                logger.info("twin state saved to %s", self.persist.path)
            stop(self.client)
            self.dobot.close()
            if self.feedback:
                self.feedback.close()
            self.onix.close()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config-dir", default=os.environ.get("TWIN_CONFIG_DIR", os.path.join(ROOT, "simulation", "config")))
    p.add_argument("--host", default=os.environ.get("TWIN_BIND", "0.0.0.0"))
    p.add_argument("--onix-ports", nargs=3, type=int, default=[3000, 4000, 7000])
    p.add_argument("--dobot-port", type=int, default=29999)
    p.add_argument("--feedback-port", type=int, default=int(os.environ.get("TWIN_FEEDBACK_PORT", "30004")),
                   help="Nova 2 real-time feedback port (-1 = off)")
    p.add_argument("--speed", type=float, default=float(os.environ.get("TWIN_SPEED", "1.0")),
                   help="plant runs this many times faster (robots, belt, battery)")
    p.add_argument("--hz", type=float, default=5.0, help="twin/state publish rate")
    p.add_argument("--seed", type=int, default=int(os.environ["TWIN_SEED"]) if os.environ.get("TWIN_SEED") else None,
                   help="random seed (part quality, camera, noise): same seed, same plant")
    p.add_argument("--state-path", default=os.environ.get("TWIN_STATE_PATH", ""),
                   help="keep counters, bins, stock and AMR/arm pose across restarts in this file ('' = off)")
    p.add_argument("--state-save-s", type=float, default=float(os.environ.get("TWIN_STATE_SAVE_S", "5")),
                   help="save the twin state at most this often (only when it changed), and at shutdown")
    args = p.parse_args()
    if not config.TEST_MODE:
        sys.exit("The digital twin only runs in TEST mode (RUN_MODE=test, topics under 'sim/'), so a simulated "
                 "verdict or robot can never answer for the real fleet.")
    logger.info(config.describe_mode())
    TwinEngine(args).run()


if __name__ == "__main__":
    main()
