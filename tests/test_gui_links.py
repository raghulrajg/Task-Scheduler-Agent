"""The GUI's links panel (simulation/gui/server.py build_links / probe_llm) and the
twin's device-side counters it shows (simulation/twin: dashboard and WebSocket clients)."""
import json
import os
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from simulation.gui import server as gui

NOW = 1_800_000_000.0
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, "simulation", "config")


def item(p, age=1.0, retained=False):
    return {"p": p, "ts": NOW - age, "retained": retained}


def rows_by_name(rows):
    return {r["name"]: r for r in rows}


def test_infrastructure_and_agents():
    latest = {
        "scheduler/status": item({"ts": NOW - 3, "scheduler": "running", "pending": 2}),
        "robots/robot_01/amr/state": item({"ts": NOW - 2, "online": True, "ready": True, "detail": "at package_area"}),
        "robots/robot_01/arm/state": item({"ts": NOW - 2, "online": True, "ready": False, "detail": "mode=RUNNING"}),
        "robots/qc_01/scanner/state": item({"online": False, "detail": "last will"}, retained=True),
        "robots/robot_02/amr/state": item({"ts": NOW - 60, "online": True, "ready": True}),
        "robots/robot_03/amr/state": item({"online": True, "ready": True}, retained=True),     # replay, no ts
    }
    r = rows_by_name(gui.build_links(latest, True, "broker:1883", {}, NOW, stale_s=15, mode="mirror"))
    assert r["MQTT broker"]["state"] == "ok"
    assert r["scheduler"]["state"] == "ok" and "2 pending" in r["scheduler"]["detail"] and r["scheduler"]["age_s"] == 3
    assert r["robot_01/amr"]["state"] == "ok" and r["robot_01/amr"]["detail"] == "at package_area"
    assert r["robot_01/arm"]["state"] == "warn"                         # alive, not ready
    assert r["qc_01/scanner"]["state"] == "bad" and "last will" in r["qc_01/scanner"]["detail"]
    assert r["robot_02/amr"]["state"] == "bad" and "no heartbeat for 60 s" in r["robot_02/amr"]["detail"]
    assert r["robot_03/amr"]["state"] == "bad" and r["robot_03/amr"]["age_s"] is None
    assert "language model" not in r and not any(x.get("sim") for x in r.values())   # mirror: no device rows


def test_broker_down_and_scheduler_stopped():
    latest = {"scheduler/status": item({"ts": NOW - 1, "scheduler": "stopped"})}
    r = rows_by_name(gui.build_links(latest, False, "broker:1883", {}, NOW))
    assert r["MQTT broker"]["state"] == "bad" and r["MQTT broker"]["detail"] == "DISCONNECTED"
    assert r["scheduler"]["state"] == "bad"
    r = rows_by_name(gui.build_links({}, True, "b", {}, NOW))
    assert r["scheduler"]["detail"] == "no status yet"


def test_twin_device_rows_are_marked_simulated():
    links = {"ts": NOW - 1, "links": [
        {"device": "ONIX AMR", "interface": "WS :4000 navigation", "clients": 1, "last_s": 12.0, "last": "goal"},
        {"device": "Dobot Nova 2", "interface": "TCP :30004 real-time feedback (8 ms)", "clients": 0, "packets": 99},
        {"device": "Opta + SC3000", "interface": "MQTT x", "last_s": None, "last": "verdict"}]}
    rows = gui.build_links({"twin/links": item(links)}, True, "b", {}, NOW, mode="twin")
    dev = [r for r in rows if r["group"] == "devices"]
    assert len(dev) == 3 and all(r["sim"] for r in dev)
    assert dev[0]["state"] == "ok" and dev[0]["detail"] == "1 client, last goal 12 s ago"
    assert dev[1]["state"] == "idle" and "99 packets" in dev[1]["detail"]
    stale = gui.build_links({"twin/links": item({**links, "ts": NOW - 30})}, True, "b", {}, NOW, mode="twin")
    assert [r["detail"] for r in stale if r["group"] == "devices"] == ["twin silent for 30 s"]
    none = gui.build_links({}, True, "b", {}, NOW, mode="twin")
    assert [r["state"] for r in none if r["group"] == "devices"] == ["bad"]


def test_a_link_used_by_short_connections_is_in_use():
    # The ONIX driver opens a WebSocket per request and closes it: 0 clients between
    # requests, but a recent connection means the link is in use.
    links = {"ts": NOW - 1, "links": [
        {"device": "ONIX AMR", "interface": "WS :7000 status", "clients": 0, "last_s": 2.0, "last": "connection"},
        {"device": "ONIX AMR", "interface": "WS :4000 navigation", "clients": 0, "last_s": 300.0, "last": "goal"},
        {"device": "ONIX AMR", "interface": "WS :4000 navigation", "clients": 0, "last_s": None, "last": "goal"}]}
    dev = [r for r in gui.build_links({"twin/links": item(links)}, True, "b", {}, NOW, stale_s=15, mode="twin")
           if r["group"] == "devices"]
    assert [r["state"] for r in dev] == ["ok", "idle", "idle"]
    assert dev[0]["detail"] == "0 clients, last connection 2 s ago"


@pytest.fixture
def tags_server():
    models = {"models": [{"name": "llama3:latest"}]}

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            raw = json.dumps(models).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def log_message(self, *a):
            pass
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield srv.server_address[1], models
    srv.shutdown()


def test_llm_probe(tags_server, monkeypatch):
    port, models = tags_server
    monkeypatch.setattr(gui.config, "OLLAMA_HOST", "127.0.0.1")
    monkeypatch.setattr(gui.config, "OLLAMA_PORT", port)
    monkeypatch.setattr(gui.config, "OLLAMA_MODEL", "llama3")
    gui.probe_llm()
    assert gui.LLM["ok"] is True and "loaded" in gui.LLM["detail"] and gui.LLM["checked"]
    monkeypatch.setattr(gui.config, "OLLAMA_MODEL", "llama3:70b")
    gui.probe_llm()
    assert gui.LLM["ok"] is False and "NOT pulled" in gui.LLM["detail"]
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        free = s.getsockname()[1]
    monkeypatch.setattr(gui.config, "OLLAMA_PORT", free)
    gui.probe_llm(timeout=1.0)
    assert gui.LLM["ok"] is False and "unreachable" in gui.LLM["detail"]
    row = rows_by_name(gui.build_links({}, True, "b", {**gui.LLM, "endpoint": "x"}, time.time()))["language model"]
    assert row["state"] == "bad"


def test_twin_counts_its_clients():
    pytest.importorskip("websockets")
    from websockets.sync.client import connect
    from simulation.twin.dobot import DobotEmulator
    from simulation.twin.onix import TwinOnix
    from simulation.twin.world import World, load_json
    from mqtt_fixtures import wait_for

    layout = load_json(os.path.join(CFG, "twin_layout.json"))
    arm_cfg = load_json(os.path.join(CFG, "agents", "robot_01_arm.json"))
    world = World(layout, os.path.join(CFG, "stations.json"), load_json(os.path.join(ROOT, "site.json")),
                  arm_cfg["driver"]["projects"], seed=1)
    onix = TwinOnix(ports=(0, 0, 0), noise=world.noise)
    world.onix = onix
    dobot = DobotEmulator(world, host="127.0.0.1", port=0)
    try:
        with socket.create_connection(("127.0.0.1", dobot.port), 2) as s:
            s.sendall(b"RobotMode()\n")
            assert s.recv(256).startswith(b"0,")
            assert len(dobot.clients) == 1 and dobot.last_command[1] == "RobotMode"
        assert wait_for(lambda: dobot.clients == [], timeout=3)
        with connect(f"ws://127.0.0.1:{onix.ports['status']}") as ws:
            assert wait_for(lambda: onix.ws_clients["status"] == 1, timeout=3)
            ws.send(json.dumps({"key": onix.api_key, "request": {"api_id": "7004"}}))
            assert json.loads(ws.recv(timeout=3))["status"] is True
        assert wait_for(lambda: onix.ws_clients["status"] == 0, timeout=3)
        assert onix.ws_clients["control"] == 0
        assert onix.ws_last["status"] is not None and time.time() - onix.ws_last["status"] < 5
        assert onix.ws_last["control"] is None
    finally:
        dobot.close()
        onix.close()
