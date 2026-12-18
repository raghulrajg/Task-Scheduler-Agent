"""Container health checks (simulation/tools/healthcheck.py).

The MQTT checks need a broker (local mosquitto or TEST_MQTT_*); the HTTP and
SQLite checks need nothing."""
import json
import sqlite3
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

import config
from mqtt_common import make_client, state_topic
from simulation.tools import healthcheck as hc

from mqtt_fixtures import Broker, broker, wait_for  # noqa: F401


def _retain(b, topic, payload):
    c = make_client(f"hc_pub_{uuid.uuid4().hex[:6]}", clean_session=True)
    c.connect(b.host, b.port)
    c.loop_start()
    c.publish(topic, json.dumps(payload) if payload is not None else b"", qos=1, retain=True).wait_for_publish(3)
    c.loop_stop()
    c.disconnect()


def test_agent_healthy_when_online_and_fresh(broker):
    _retain(broker, state_topic("robot_01", "amr"), {"online": True, "ready": False, "ts": time.time()})
    ok, why = hc.check_agent("robot_01/amr", host=broker.host, port=broker.port)
    assert ok, why
    assert "ready=False" in why            # not ready (e.g. e-stop) is still a healthy container


def test_agent_unhealthy_when_stale_offline_or_missing(broker):
    _retain(broker, state_topic("robot_01", "arm"), {"online": True, "ts": time.time() - 60})
    ok, why = hc.check_agent("robot_01/arm", max_age_s=20, host=broker.host, port=broker.port)
    assert not ok and "s old (limit 20 s)" in why

    _retain(broker, state_topic("robot_01", "arm"), {"online": False, "detail": "last will"})
    ok, why = hc.check_agent("robot_01/arm", host=broker.host, port=broker.port)
    assert not ok and "offline" in why

    ok, why = hc.check_agent("robot_09/amr", wait_s=1.0, host=broker.host, port=broker.port)
    assert not ok and "nothing retained" in why


def test_agent_check_stays_inside_its_namespace(broker):
    # a fresh heartbeat in ANOTHER run mode's namespace must not count
    _retain(broker, "elsewhere/" + state_topic("robot_02", "amr"), {"online": True, "ts": time.time()})
    ok, _ = hc.check_agent("robot_02/amr", wait_s=1.0, host=broker.host, port=broker.port)
    assert not ok


def test_scheduler_running_vs_stopped(broker):
    topic = config.topic(config.FLEET_STATUS_TOPIC)
    _retain(broker, topic, {"ts": time.time(), "scheduler": "running", "robots": {}})
    ok, why = hc.check_scheduler(host=broker.host, port=broker.port)
    assert ok, why
    _retain(broker, topic, {"ts": time.time(), "scheduler": "stopped"})
    ok, why = hc.check_scheduler(host=broker.host, port=broker.port)
    assert not ok and "stopped" in why


def test_unreachable_broker_is_unhealthy_not_a_crash():
    ok, why = hc.check_scheduler(wait_s=1.0, host="127.0.0.1", port=1)
    assert not ok and "cannot reach" in why


@pytest.fixture
def http_server():
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            code = 200 if self.path == "/api/tags" else 503
            self.send_response(code)
            self.end_headers()
            self.wfile.write(b"{}")

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield srv.server_address[1]
    srv.shutdown()
    srv.server_close()


def test_http_and_llm_checks(http_server, monkeypatch):
    ok, why = hc.check_http(f"http://127.0.0.1:{http_server}/api/tags")
    assert ok, why
    ok, why = hc.check_http(f"http://127.0.0.1:{http_server}/other")
    assert not ok and "503" in why
    monkeypatch.setattr(config, "OLLAMA_HOST", "127.0.0.1")
    monkeypatch.setattr(config, "OLLAMA_PORT", http_server)
    assert hc.check_llm()[0]
    monkeypatch.setattr(config, "OLLAMA_PORT", 1)
    assert not hc.check_llm()[0]


def test_sqlite_heartbeat(tmp_path):
    db = str(tmp_path / "fleet.db")
    assert not hc.check_sqlite(db)[0]                       # no file yet
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT)")
    con.commit()
    assert "no heartbeat" in hc.check_sqlite(db)[1]
    con.execute("INSERT INTO meta VALUES ('heartbeat', ?)", (str(time.time()),))
    con.commit()
    assert hc.check_sqlite(db)[0]
    con.execute("UPDATE meta SET value = ? WHERE key = 'heartbeat'", (str(time.time() - 120),))
    con.commit()
    con.close()
    ok, why = hc.check_sqlite(db, max_age_s=30)
    assert not ok and "old" in why


def test_cli_exit_codes(capsys, tmp_path):
    assert hc.main(["sqlite", str(tmp_path / "missing.db")]) == 1
    assert "UNHEALTHY" in capsys.readouterr().out
    assert hc.main(["agent", "not-a-name"]) == 1
