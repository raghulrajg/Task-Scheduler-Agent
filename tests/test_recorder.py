"""The flight recorder (simulation/recorder/recorder.py): what is stored, how it
is bounded, that it never publishes, and the process against a real broker."""
import json
import os
import signal
import sqlite3
import subprocess
import sys
import time

import pytest

import config
from mqtt_fixtures import Broker, broker, wait_for  # noqa: F401
from simulation.recorder import recorder as rec_mod
from simulation.tools import healthcheck as hc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _rows(db, where="1=1"):
    con = sqlite3.connect(db)
    try:
        return con.execute(f"SELECT ts, topic, payload, qos, retain FROM messages WHERE {where} ORDER BY id").fetchall()
    finally:
        con.close()


def _meta(db):
    con = sqlite3.connect(db)
    try:
        return dict(con.execute("SELECT key, value FROM meta").fetchall())
    finally:
        con.close()


def test_rates_and_downsampler():
    rates = rec_mod.parse_rates("twin/state=1, robots/+/+/state=0.2 ,noisy/#=0")
    assert rates == {"twin/state": 1.0, "robots/+/+/state": 5.0, "noisy/#": float("inf")}
    d = rec_mod.Downsampler(rates)
    kept = [t for t in (0.0, 0.2, 0.5, 1.0, 1.1, 2.05) if d.keep("twin/state", t)]
    assert kept == [0.0, 1.0, 2.05]
    assert d.keep("robots/r1/amr/state", 0.0) and d.keep("robots/r2/amr/state", 0.1)     # per topic
    assert not d.keep("robots/r1/amr/state", 4.9) and d.keep("robots/r1/amr/state", 5.0)
    assert not d.keep("noisy/x", 0.0) and d.keep("scheduler/events", 0.0)
    with pytest.raises(ValueError):
        rec_mod.parse_rates("twin/state=-1")


def test_store_retention_by_age_and_size(tmp_path):
    db = str(tmp_path / "f.db")
    s = rec_mod.Store(db, keep_days=1, max_mb=0)
    now = time.time()
    s.add([(now - 3 * 86400, "old", "x", 0, 0), (now - 10, "new", "y", 0, 0)])
    assert s.retention(now) == 1
    assert [r[1] for r in _rows(db)] == ["new"]
    s.keep_days, s.max_mb = 0, 1.0
    big = "z" * 10000
    s.add([(now + i, f"t{i}", big, 0, 0) for i in range(400)])          # ~4 MB
    assert s.used_mb() > 3
    s.retention(now)
    assert s.used_mb() <= 1.0
    left = _rows(db)
    assert left and left[-1][1] == "t399"                                # the newest survive
    s.close()
    assert not os.path.exists(db + "-wal")


def test_recorder_stores_relative_topics_and_keeps_replays(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "TOPIC_PREFIX", "sim/")
    db = str(tmp_path / "f.db")
    r = rec_mod.Recorder(db, ["#"], rec_mod.parse_rates("twin/state=1"), keep_days=7, max_mb=0, batch_s=0.05,
                         heartbeat_s=0.1)
    r._writer.start()
    assert r.ready.wait(5) and r.error is None
    r.connected.set()
    t0 = time.time() - 100          # recent: older rows would fall to the 7-day retention
    r.on_message("sim/robots/robot_01/amr/state", b'{"online": true}', 1, True, ts=t0)        # replay on subscribe
    for i in range(10):                                                                       # 5 Hz for 2 s
        r.on_message("sim/twin/state", b'{"i": %d}' % i, 0, False, ts=t0 + i * 0.2)
    r.on_message("sim/twin/state", b'{"replayed": 1}', 0, True, ts=t0 + 0.3)                 # a replay is never dropped
    r.on_message("sim/scheduler/events", b'{"event": "task_accepted"}', 1, False, ts=t0 + 1)
    r.on_message("sim/robots/x/arm/status", b"\xff\xfe not utf-8", 1, False, ts=t0 + 2)
    assert wait_for(lambda: r.counts["stored"] == 6, timeout=5)
    assert wait_for(lambda: "heartbeat" in _meta(db), timeout=5)
    r.close()
    rows = _rows(db)
    assert [x[1] for x in rows] == ["robots/robot_01/amr/state", "twin/state", "twin/state", "twin/state",
                                    "scheduler/events", "robots/x/arm/status"]
    assert [json.loads(x[2]) for x in rows if x[1] == "twin/state"] == [{"i": 0}, {"i": 5}, {"replayed": 1}]
    assert rows[0][4] == 1 and rows[4][4] == 0
    assert "not utf-8" in rows[-1][2]
    m = _meta(db)
    assert m["topic_prefix"] == "sim/" and m["received"] == "14" and m["downsampled"] == "8" and m["stored"] == "6"
    assert m["schema_version"] == str(rec_mod.SCHEMA_VERSION)


def test_no_heartbeat_while_disconnected(tmp_path):
    db = str(tmp_path / "f.db")
    r = rec_mod.Recorder(db, ["#"], {}, keep_days=0, max_mb=0, batch_s=0.05, heartbeat_s=0.05)
    r._writer.start()
    assert r.ready.wait(5)
    assert wait_for(lambda: _meta(db).get("connected") == "0", timeout=5)
    ok, why = hc.check_sqlite(db)
    assert not ok and "no heartbeat" in why
    r.connected.set()
    assert wait_for(lambda: hc.check_sqlite(db)[0], timeout=5)
    r.close()


def test_the_recorder_never_publishes():
    src = open(rec_mod.__file__, encoding="utf-8").read()
    assert ".publish(" not in src and "will_set" not in src and "will_topic" not in src


def test_recorder_process_against_a_broker(broker, tmp_path):
    db = str(tmp_path / "fleet.db")
    from mqtt_common import make_client
    pub = make_client("pytest_rec_pub", clean_session=True)
    pub.connect(broker.host, broker.port)
    pub.loop_start()
    try:
        pub.publish(config.topic("robots/robot_01/amr/state"), json.dumps({"online": True, "ts": time.time()}),
                    qos=1, retain=True).wait_for_publish(5)
        env = dict(broker.env(), RUN_MODE="test", MQTT_TOPIC_PREFIX=broker.prefix, PYTHONUNBUFFERED="1")
        proc = subprocess.Popen([sys.executable, "-m", "simulation.recorder.recorder", "--db", db], cwd=ROOT, env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        try:
            assert wait_for(lambda: os.path.exists(db) and hc.check_sqlite(db)[0], timeout=20), hc.check_sqlite(db)
            pub.publish(config.topic("scheduler/events"), json.dumps({"event": "task_accepted", "task_id": "T1"}),
                        qos=1).wait_for_publish(5)
            pub.publish("elsewhere/robots/robot_01/amr/state", "{}", qos=1).wait_for_publish(5)    # other namespace
            assert wait_for(lambda: len(_rows(db, "topic = 'scheduler/events'")) == 1, timeout=10)
        finally:
            proc.send_signal(signal.SIGTERM)
            out, _ = proc.communicate(timeout=30)
        assert proc.returncode == 0, out
    finally:
        pub.publish(config.topic("robots/robot_01/amr/state"), b"", qos=1, retain=True).wait_for_publish(5)
        pub.loop_stop()
        pub.disconnect()
    topics = [r[1] for r in _rows(db)]
    assert "robots/robot_01/amr/state" in topics and "scheduler/events" in topics
    assert not any("elsewhere" in t for t in topics)
    replay = _rows(db, "topic = 'robots/robot_01/amr/state'")[0]
    assert replay[4] == 1                                                  # marked as a retained replay
    assert not os.path.exists(db + "-wal"), "clean shutdown leaves one self-contained file"
    assert "recorder stopped" in out
