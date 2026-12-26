"""
simulation/gui/server.py
------------------------
Web GUI for the fleet: a live plant view (digital twin), the robots, the
jobs, the event log, an operator console for natural-language jobs (through
the reasoning agent and the local Llama model), and fault injection.

Two modes:
  GUI_MODE=twin     (default) RUN_MODE=test. Shows the simulated plant from the
                    digital twin (sim/twin/state) and lets you inject faults.
  GUI_MODE=mirror   RUN_MODE=real. Connects to the REAL broker and mirrors the
                    real plant from the agents' heartbeats, the scheduler status
                    and the Opta's verdicts. READ-ONLY unless GUI_ALLOW_CONTROL=1.

No build step and no extra Python packages: the standard library HTTP server,
paho-mqtt (already a dependency) and Server-Sent Events to the browser.

Links panel (_gui/links, every 2 s): the state of every communication link,
judged on THIS server's clock from what it receives: the broker connection,
each agent's heartbeat and the scheduler's status (age against the site's
heartbeat_timeout_s), the LLM endpoint (probed every GUI_LLM_PROBE_S, 0 = off)
and, in twin mode, the twin's emulated device interfaces (twin/links: who is
connected to the ONIX, Dobot and feedback ports). Simulated links carry a SIM
badge so nobody mistakes them for the real cell.

    RUN_MODE=test python3 -m simulation.gui.server --port 8080
"""

import argparse
import base64
import hmac
import json
import logging
import mimetypes
import os
import queue
import sys
import re
import threading
import time
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)

GUI_MODE = os.environ.get("GUI_MODE", "twin").strip().lower()
if GUI_MODE not in ("twin", "mirror"):
    raise SystemExit("GUI_MODE must be 'twin' or 'mirror'")
os.environ.setdefault("RUN_MODE", "test" if GUI_MODE == "twin" else "real")

import config  # noqa: E402
from mqtt_common import connected_ok, guarded, make_client, start  # noqa: E402
from mqtt_contracts import topic_matches  # noqa: E402
from simulation.gui.mqtt_stats import MqttStats  # noqa: E402

logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("gui")

STATIC = os.path.join(HERE, "static")
CONFIG_DIR = os.environ.get("TWIN_CONFIG_DIR", os.path.join(ROOT, "simulation", "config"))
ALLOW_CONTROL = GUI_MODE == "twin" or os.environ.get("GUI_ALLOW_CONTROL", "0").lower() in ("1", "true", "yes")
GUI_USER = os.environ.get("GUI_USERNAME", "operator")
GUI_PASSWORD = os.environ.get("GUI_PASSWORD", "")
SCHEDULER_COMMANDS = ("cancel_task", "reset_robot", "set_maintenance", "status")
INSTRUCTION_KEYS = ("product", "source", "quality_check", "success_dest", "fail_dest")
LINKS_PERIOD_S = 2.0
LLM_PROBE_S = float(os.environ.get("GUI_LLM_PROBE_S", "10"))
TWIN_LINKS_STALE_S = 10.0


def _load(path: str, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


class Hub:
    """MQTT -> browsers. Keeps the latest value of every 'state' topic so a
    browser that connects later gets the whole picture at once."""

    def __init__(self):
        self.clients: List[queue.Queue] = []
        self.lock = threading.Lock()
        self.latest: Dict[str, Any] = {}
        self.log: List[Dict[str, Any]] = []
        self.connected = False
        p = config.TOPIC_PREFIX
        self.prefix = p
        result_topic = os.environ.get("CONVEYOR_RESULT_TOPIC", "autonomous/product/Transformation")
        self.subs = [
            (p + "robots/+/+/state", 1), (p + "robots/+/+/status", 1),
            (p + config.FLEET_STATUS_TOPIC, 0), (p + config.EVENT_TOPIC, 1),
            (p + config.HMI_FEEDBACK_TOPIC, 1), (p + config.HMI_PROMPT_TOPIC, 1),
            (p + "twin/state", 0), (p + "twin/events", 0), (p + "twin/info", 1), (p + "twin/links", 0),
            (p + result_topic, 0), (p + "qc/+/request", 0),
            # Central Reasoning Agent (when it runs instead of the scheduler)
            (p + "cra/reports", 0), (p + "cra/alerts", 0), (p + "cra/decisions", 0),
            # the broker's own statistics, if it publishes them (MQTT panel); never shown in the log
            ("$SYS/broker/#", 0),
        ]
        # counted for the MQTT panel only (never logged or sent to browsers), so the panel sees
        # the whole job path: instruction -> task -> result
        self.stats_only = [p + config.INSTRUCTION_TOPIC, p + "robots/+/+/task"]
        self.subs += [(t, 0) for t in self.stats_only]
        self.stats = MqttStats()
        self.client = make_client(f"fleet_gui_{uuid.uuid4().hex[:6]}", clean_session=True)
        self.client.on_connect = guarded(self._on_connect)
        self.client.on_disconnect = guarded(self._on_disconnect)
        self.client.on_message = guarded(self._on_message)

    def start(self):
        start(self.client)

    def _on_connect(self, c, u, flags, rc, props):
        self.connected = connected_ok(rc)
        self.stats.on_connect(self.connected)
        if self.connected:
            c.subscribe(self.subs)
        self.broadcast({"t": "_gui/broker", "p": {"connected": self.connected, "rc": str(rc)}})

    def _on_disconnect(self, c, u, flags, rc, props):
        self.connected = False
        self.stats.on_disconnect(str(rc))
        self.broadcast({"t": "_gui/broker", "p": {"connected": False, "rc": str(rc)}})

    def _on_message(self, c, u, msg):
        if msg.topic.startswith("$SYS/"):
            self.stats.on_sys(msg.topic, msg.payload)
            return
        topic = msg.topic[len(self.prefix):] if msg.topic.startswith(self.prefix) else msg.topic
        self.stats.on_message(topic, msg.payload, bool(msg.retain))
        if any(topic_matches(f, msg.topic) for f in self.stats_only):
            return
        try:
            payload = json.loads(msg.payload.decode("utf-8")) if msg.payload else None
        except (ValueError, UnicodeDecodeError):
            payload = msg.payload.decode("utf-8", "replace")
        item = {"t": topic, "p": payload, "ts": time.time(), "retained": bool(msg.retain)}
        with self.lock:
            if topic.endswith("/state") or topic in (config.FLEET_STATUS_TOPIC, "twin/info", "twin/state", "twin/links"):
                self.latest[topic] = item
            elif not msg.retain or topic.endswith("/status"):
                self.log.append(item)
                self.log = self.log[-300:]
        self.broadcast(item)

    def broadcast(self, item):
        data = json.dumps(item, default=str)
        with self.lock:
            for q in list(self.clients):
                try:
                    q.put_nowait(data)
                except queue.Full:
                    pass        # a stalled browser drops frames instead of blocking MQTT

    def subscribe(self) -> queue.Queue:
        q: queue.Queue = queue.Queue(maxsize=500)
        with self.lock:
            for item in list(self.latest.values()) + self.log[-150:]:
                q.put_nowait(json.dumps(item, default=str))
            self.clients.append(q)
        return q

    def unsubscribe(self, q):
        with self.lock:
            if q in self.clients:
                self.clients.remove(q)

    def publish(self, base_topic: str, payload: Dict[str, Any]):
        self.client.publish(config.topic(base_topic), json.dumps(payload), qos=1)


HUB = Hub()


# ------------------------------------------------------------------ links panel
def _age(item: Optional[Dict[str, Any]], now: float) -> Optional[float]:
    """How old the information is: the sender's own ts if it sent one, else when it
    arrived here; None for a retained replay without ts (its age is unknown)."""
    if not item:
        return None
    p = item.get("p")
    ts = p.get("ts") if isinstance(p, dict) else None
    if isinstance(ts, (int, float)):
        return max(0.0, now - float(ts))
    return None if item.get("retained") else max(0.0, now - item["ts"])


def build_links(latest: Dict[str, Any], connected: bool, broker: str, llm: Dict[str, Any], now: float,
                stale_s: float = 15.0, mode: str = "twin") -> List[Dict[str, Any]]:
    rows = [{"group": "infrastructure", "name": "MQTT broker", "endpoint": broker,
             "state": "ok" if connected else "bad", "detail": "connected" if connected else "DISCONNECTED"}]
    item = latest.get(config.FLEET_STATUS_TOPIC)
    age = _age(item, now)
    running = isinstance((item or {}).get("p"), dict) and item["p"].get("scheduler") == "running"
    rows.append({"group": "infrastructure", "name": "scheduler", "endpoint": config.FLEET_STATUS_TOPIC, "age_s": age,
                 "state": "ok" if running and age is not None and age <= stale_s else "bad",
                 "detail": "no status yet" if item is None else
                 (f"{item['p'].get('scheduler')}, {item['p'].get('pending', 0)} pending" if isinstance(item["p"], dict)
                  else "unreadable status")})
    if llm.get("checked"):
        rows.append({"group": "infrastructure", "name": "language model", "endpoint": llm["endpoint"],
                     "state": "ok" if llm["ok"] else "bad", "age_s": now - llm["checked"], "detail": llm["detail"]})
    for topic in sorted(latest):
        m = re.fullmatch(r"robots/([^/]+)/([^/]+)/state", topic)
        if not m:
            continue
        item, p = latest[topic], latest[topic].get("p") or {}
        age = _age(item, now)
        online = isinstance(p, dict) and p.get("online") is True
        fresh = age is not None and age <= stale_s
        state = "bad" if not online or not fresh else ("ok" if p.get("ready") else "warn")
        detail = ("offline (last will)" if isinstance(p, dict) and p.get("online") is False else
                  "no heartbeat for %.0f s" % age if age is not None and not fresh else
                  str(p.get("detail") or ("ready" if p.get("ready") else "not ready")))
        rows.append({"group": "agents", "name": f"{m.group(1)}/{m.group(2)}", "endpoint": "heartbeat",
                     "age_s": age, "state": state, "detail": detail})
    if mode == "twin":
        item = latest.get("twin/links")
        age = _age(item, now)
        if item is None or age is None or age > TWIN_LINKS_STALE_S:
            rows.append({"group": "devices", "name": "digital twin", "endpoint": "twin/links", "sim": True,
                         "state": "bad", "age_s": age, "detail": "no word from the twin" if item is None else
                         "twin silent for %.0f s" % age})
        else:
            for ln in (item["p"] or {}).get("links", []):
                bits = []
                if "clients" in ln:
                    bits.append(f"{ln['clients']} client{'s' if ln['clients'] != 1 else ''}")
                if ln.get("packets") is not None:
                    bits.append(f"{ln['packets']} packets sent")
                if ln.get("last_s") is not None:
                    bits.append(f"last {ln.get('last') or 'message'} {ln['last_s']:.0f} s ago")
                rows.append({"group": "devices", "name": ln.get("device"), "endpoint": ln.get("interface"),
                             "sim": True, "state": _device_state(ln, stale_s),
                             "detail": ", ".join(bits) or "-"})
    return rows


def _site_stale_s() -> float:
    path = config.SITE_CONFIG_PATH if os.path.isabs(config.SITE_CONFIG_PATH) else os.path.join(ROOT, config.SITE_CONFIG_PATH)
    return float((_load(path, {}) or {}).get("heartbeat_timeout_s", 15))


def _device_state(ln: Dict[str, Any], stale_s: float) -> str:
    """ok = someone is connected or used the interface within stale_s (the ONIX driver opens a
    WebSocket per request, so 0 clients between requests is normal); idle = nobody uses it."""
    if "clients" not in ln or ln["clients"]:
        return "ok"
    last = ln.get("last_s")
    return "ok" if last is not None and last <= stale_s else "idle"


LLM = {"endpoint": f"{config.OLLAMA_HOST}:{config.OLLAMA_PORT}", "ok": None, "detail": "", "checked": None}


def probe_llm(timeout: float = 3.0) -> None:
    url = f"http://{config.OLLAMA_HOST}:{config.OLLAMA_PORT}/api/tags"
    t0 = time.time()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            models = [m.get("name", "") for m in (json.loads(r.read() or b"{}").get("models") or [])]
        ms = (time.time() - t0) * 1000
        want = config.OLLAMA_MODEL
        have = want in models or (":" not in want and f"{want}:latest" in models)   # Ollama's default tag
        LLM.update(ok=have, detail=(f"answers in {ms:.0f} ms, model {want} " + ("loaded" if have else
                                    f"NOT pulled (has {', '.join(models) or 'none'})")))
    except Exception as e:
        LLM.update(ok=False, detail=f"unreachable: {e}")
    LLM["checked"] = time.time()


def links_loop(stop: threading.Event) -> None:
    stale_s = _site_stale_s()
    next_probe = 0.0
    while not stop.wait(LINKS_PERIOD_S):
        now = time.time()
        if LLM_PROBE_S > 0 and now >= next_probe:
            next_probe = now + LLM_PROBE_S
            probe_llm()
        with HUB.lock:
            latest = dict(HUB.latest)
        rows = build_links(latest, HUB.connected, f"{config.MQTT_BROKER_HOST}:{config.MQTT_BROKER_PORT}", LLM,
                           time.time(), stale_s, GUI_MODE)
        item = {"t": "_gui/links", "p": {"ts": now, "rows": rows}, "ts": now, "retained": False}
        mqtt_item = {"t": "_gui/mqtt", "p": HUB.stats.snapshot(), "ts": now, "retained": False}
        with HUB.lock:
            HUB.latest["_gui/links"] = item
            HUB.latest["_gui/mqtt"] = mqtt_item
        HUB.broadcast(item)
        HUB.broadcast(mqtt_item)


def gui_config() -> Dict[str, Any]:
    twin = HUB.latest.get("twin/info", {}).get("p") or {}
    layout = twin.get("layout") or _load(os.path.join(CONFIG_DIR, "twin_layout.json"), {})
    if GUI_MODE == "twin":
        stations = twin.get("stations") or _load(os.path.join(CONFIG_DIR, "stations.json"), {})
    else:
        stations = _load(os.environ.get("STATIONS_PATH", os.path.join(ROOT, "stations.json")), {})
    site = _load(config.SITE_CONFIG_PATH if os.path.isabs(config.SITE_CONFIG_PATH)
                 else os.path.join(ROOT, config.SITE_CONFIG_PATH), {})
    return {"mode": GUI_MODE, "prefix": config.TOPIC_PREFIX, "describe": config.describe_mode(),
            "control": ALLOW_CONTROL, "broker": f"{config.MQTT_BROKER_HOST}:{config.MQTT_BROKER_PORT}",
            "connected": HUB.connected, "llm": {"model": config.OLLAMA_MODEL,
                                                 "host": f"{config.OLLAMA_HOST}:{config.OLLAMA_PORT}"},
            "layout": layout, "stations": stations,
            "locations": list((site.get("locations") or {}).keys()),
            "orchestrator": os.environ.get("ORCHESTRATOR", "planner")}


class Handler(BaseHTTPRequestHandler):
    server_version = "FleetTwinGUI/1.0"

    def log_message(self, fmt, *args):
        logger.debug("%s - " + fmt, self.address_string(), *args)

    # ---- helpers -------------------------------------------------------------------------
    def _authorized(self) -> bool:
        if not GUI_PASSWORD or self.path == "/api/health":
            return True
        header = self.headers.get("Authorization", "")
        if header.startswith("Basic "):
            try:
                user, _, pw = base64.b64decode(header[6:]).decode().partition(":")
            except Exception:
                user, pw = "", ""
            if hmac.compare_digest(user, GUI_USER) and hmac.compare_digest(pw, GUI_PASSWORD):
                return True
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="fleet"')
        self.end_headers()
        return False

    def _json(self, code: int, body: Any):
        raw = json.dumps(body, default=str).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _body(self) -> Dict[str, Any]:
        n = int(self.headers.get("Content-Length") or 0)
        if n > 65536:
            raise ValueError("body too large")
        data = json.loads(self.rfile.read(n) or b"{}")
        if not isinstance(data, dict):
            raise ValueError("expected a JSON object")
        return data

    # ---- GET -----------------------------------------------------------------------------
    def do_GET(self):
        if not self._authorized():
            return
        path = self.path.split("?")[0]
        if path == "/api/health":
            return self._json(200 if HUB.connected else 503, {"ok": HUB.connected, "mode": GUI_MODE})
        if path == "/api/config":
            return self._json(200, gui_config())
        if path == "/events":
            return self._sse()
        if path == "/":
            path = "/index.html"
        full = os.path.normpath(os.path.join(STATIC, path.lstrip("/")))
        if not full.startswith(STATIC + os.sep) or not os.path.isfile(full):
            self.send_response(404)
            self.end_headers()
            return
        with open(full, "rb") as f:
            raw = f.read()
        self.send_response(200)
        self.send_header("Content-Type", (mimetypes.guess_type(full)[0] or "application/octet-stream")
                         + ("; charset=utf-8" if full.endswith((".html", ".js", ".css")) else ""))
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(raw)

    def _sse(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Accel-Buffering", "no")
        self.end_headers()
        q = HUB.subscribe()
        try:
            self.wfile.write(f"data: {json.dumps({'t': '_gui/broker', 'p': {'connected': HUB.connected}})}\n\n".encode())
            while True:
                try:
                    data = q.get(timeout=15)
                    self.wfile.write(f"data: {data}\n\n".encode())
                except queue.Empty:
                    self.wfile.write(b": keepalive\n\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass
        finally:
            HUB.unsubscribe(q)

    # ---- POST ----------------------------------------------------------------------------
    def do_POST(self):
        if not self._authorized():
            return
        path = self.path.split("?")[0]
        try:
            body = self._body()
        except ValueError as e:
            return self._json(400, {"ok": False, "error": str(e)})
        if not ALLOW_CONTROL:
            return self._json(403, {"ok": False, "error": "this GUI mirrors the real plant read-only "
                                                          "(set GUI_ALLOW_CONTROL=1 to allow operator actions)"})
        if path == "/api/prompt":
            text = str(body.get("prompt", "")).strip()
            if not text or len(text) > 2000:
                return self._json(400, {"ok": False, "error": "prompt must be 1-2000 characters"})
            rid = uuid.uuid4().hex[:8]
            HUB.publish(config.HMI_PROMPT_TOPIC, {"prompt": text, "request_id": rid})
            return self._json(200, {"ok": True, "request_id": rid})
        if path == "/api/confirm":
            rid = str(body.get("request_id", ""))
            if not rid:
                return self._json(400, {"ok": False, "error": "request_id missing"})
            HUB.publish(config.HMI_CONFIRM_TOPIC, {"request_id": rid, "confirm": bool(body.get("confirm"))})
            return self._json(200, {"ok": True})
        if path == "/api/job":
            instr = {k: str(body.get(k, "")).strip() for k in INSTRUCTION_KEYS}
            if not all(instr.values()):
                return self._json(400, {"ok": False, "error": f"all of {INSTRUCTION_KEYS} are required"})
            instr["request_id"] = uuid.uuid4().hex[:8]
            HUB.publish(config.INSTRUCTION_TOPIC, instr)
            return self._json(200, {"ok": True, "request_id": instr["request_id"]})
        if path == "/api/command":
            if body.get("cmd") not in SCHEDULER_COMMANDS:
                return self._json(400, {"ok": False, "error": f"cmd must be one of {SCHEDULER_COMMANDS}"})
            HUB.publish(config.COMMAND_TOPIC, body)
            return self._json(200, {"ok": True})
        if path == "/api/twin":
            if GUI_MODE != "twin":
                return self._json(403, {"ok": False, "error": "fault injection exists only in the digital twin"})
            HUB.publish("twin/control", body)
            return self._json(200, {"ok": True})
        return self._json(404, {"ok": False, "error": "unknown endpoint"})


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--host", default=os.environ.get("GUI_BIND", "0.0.0.0"))
    p.add_argument("--port", type=int, default=int(os.environ.get("GUI_PORT", "8080")))
    args = p.parse_args()
    if GUI_MODE == "mirror" and config.TEST_MODE:
        logger.warning("GUI_MODE=mirror with RUN_MODE=test: mirroring the TEST namespace")
    logger.info("%s | GUI mode %s | operator control %s", config.describe_mode(), GUI_MODE,
                "ON" if ALLOW_CONTROL else "OFF (read-only)")
    HUB.start()
    threading.Thread(target=links_loop, args=(threading.Event(),), name="links", daemon=True).start()
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    srv.daemon_threads = True
    logger.info("GUI on http://%s:%s", args.host, args.port)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
