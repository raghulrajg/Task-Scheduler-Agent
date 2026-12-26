"""
MQTT traffic statistics for the GUI's MQTT panel (_gui/mqtt, every 2 s).

Everything here is what the GUI's own MQTT client observed: messages per topic
family, messages that break their contract (mqtt_contracts.py), retained
messages, the client's own connects and disconnects, the agents' heartbeat
delay (arrival time minus the agent's "ts", so it includes any clock offset
between the two machines), and the broker's own statistics if the broker
publishes them under $SYS (mosquitto does every sys_interval seconds; brokers
that do not, such as EMQX with default ACLs, show "not published"). Nothing is
inferred: an agent that sends nothing simply has no row.
"""
import json
import re
import statistics
import threading
import time
from collections import deque
from typing import Any, Deque, Dict, Optional

import mqtt_contracts

RATE_WINDOW_S = 60.0
DELAY_SAMPLES = 50
# $SYS/broker/<key> topics shown in the panel (mosquitto names)
SYS_KEYS = {
    "version": "version", "uptime": "uptime", "clients/connected": "clients_connected",
    "clients/total": "clients_total", "messages/received": "messages_received",
    "messages/sent": "messages_sent", "load/messages/received/1min": "load_received_1min",
    "load/messages/sent/1min": "load_sent_1min", "retained messages/count": "retained_messages",
    "subscriptions/count": "subscriptions",
}
_FAMILIES = (
    (re.compile(r"^robots/[^/]+/[^/]+/(task|status|state)$"), lambda m: f"robots/+/+/{m.group(1)}"),
    (re.compile(r"^qc/[^/]+/(.+)$"), lambda m: f"qc/+/{m.group(1)}"),
)


def family(topic: str) -> str:
    for rx, name in _FAMILIES:
        m = rx.match(topic)
        if m:
            return name(m)
    return topic


class MqttStats:
    def __init__(self, clock=time.time):
        self.clock = clock
        self.lock = threading.Lock()
        self.families: Dict[str, Dict[str, Any]] = {}
        self.connects = 0
        self.disconnects = 0
        self.connected = False
        self.connected_since: Optional[float] = None
        self.last_disconnect: Optional[Dict[str, Any]] = None
        self.broker: Dict[str, Any] = {}
        self.broker_ts: Optional[float] = None
        self.delays: Dict[str, Deque[float]] = {}

    # ---------------------------------------------------------------- client events
    def on_connect(self, ok: bool) -> None:
        with self.lock:
            self.connected = ok
            if ok:
                self.connects += 1
                self.connected_since = self.clock()

    def on_disconnect(self, reason: str) -> None:
        with self.lock:
            if self.connected:
                self.disconnects += 1
            self.connected = False
            self.connected_since = None
            self.last_disconnect = {"ts": self.clock(), "reason": reason}

    # ---------------------------------------------------------------- messages
    def on_sys(self, topic: str, payload: bytes) -> None:
        key = SYS_KEYS.get(topic[len("$SYS/broker/"):]) if topic.startswith("$SYS/broker/") else None
        if key is None:
            return
        value: Any = payload.decode("utf-8", "replace").strip()[:80]
        try:
            value = float(value.split()[0]) if key not in ("version", "uptime") else value
            if isinstance(value, float) and value.is_integer():
                value = int(value)
        except (ValueError, IndexError):
            pass
        with self.lock:
            self.broker[key] = value
            self.broker_ts = self.clock()

    def on_message(self, topic: str, payload: bytes, retained: bool) -> None:
        """topic without the namespace prefix."""
        now = self.clock()
        problems = mqtt_contracts.validate(topic, payload)
        if mqtt_contracts.contract_for(topic) is None and payload and not _is_json(payload):
            problems = ["payload is not JSON"]        # every other fleet topic carries JSON
        fam = family(topic)
        with self.lock:
            f = self.families.get(fam)
            if f is None:
                f = self.families[fam] = {"messages": 0, "retained": 0, "bytes": 0, "invalid": 0,
                                          "last": None, "last_problem": None, "times": deque()}
            if retained:
                f["retained"] += 1            # stored copies replayed on subscribe: not traffic
            else:
                f["messages"] += 1
                f["bytes"] += len(payload)
                f["times"].append(now)
                f["last"] = now
            if problems:
                f["invalid"] += 1
                f["last_problem"] = f"{topic}: {problems[0]}"
            if fam == "robots/+/+/state" and not retained and not problems:
                self._heartbeat_delay(topic, payload, now)

    def _heartbeat_delay(self, topic: str, payload: bytes, now: float) -> None:
        try:
            ts = json.loads(payload).get("ts")
        except (ValueError, AttributeError):
            return
        if isinstance(ts, (int, float)) and not isinstance(ts, bool):
            agent = "/".join(topic.split("/")[1:3])
            self.delays.setdefault(agent, deque(maxlen=DELAY_SAMPLES)).append(now - ts)

    # ---------------------------------------------------------------- panel data
    def snapshot(self) -> Dict[str, Any]:
        now = self.clock()
        with self.lock:
            rows = []
            for name, f in sorted(self.families.items()):
                while f["times"] and now - f["times"][0] > RATE_WINDOW_S:
                    f["times"].popleft()
                rows.append({"topic": name, "messages": f["messages"], "per_min": len(f["times"]),
                             "retained": f["retained"], "bytes": f["bytes"], "invalid": f["invalid"],
                             "last_age_s": None if f["last"] is None else round(now - f["last"], 1),
                             "last_problem": f["last_problem"]})
            delays = {a: {"n": len(d), "p50_ms": round(statistics.median(d) * 1000.0, 1),
                          "max_ms": round(max(d) * 1000.0, 1)} for a, d in sorted(self.delays.items()) if d}
            return {
                "ts": now,
                "client": {"connected": self.connected, "connects": self.connects,
                           "reconnects": max(0, self.connects - 1), "disconnects": self.disconnects,
                           "connected_for_s": None if self.connected_since is None else round(now - self.connected_since, 1),
                           "last_disconnect": self.last_disconnect},
                "topics": rows,
                "heartbeat_delay": delays,
                "broker": dict(self.broker),
                "broker_age_s": None if self.broker_ts is None else round(now - self.broker_ts, 1),
            }


def _is_json(payload: bytes) -> bool:
    try:
        json.loads(payload.decode("utf-8"))
        return True
    except (ValueError, UnicodeDecodeError):
        return False
