"""The GUI's MQTT panel data (simulation/gui/mqtt_stats.py) and its wiring into the GUI's MQTT client."""
import json
import time

import config
from simulation.gui import server as gui
from simulation.gui.mqtt_stats import MqttStats, family

from mqtt_fixtures import wait_for
from test_mqtt_resilience import own_broker  # noqa: F401  (restartable mosquitto)


class Clock:
    def __init__(self, t=1000.0):
        self.t = t

    def __call__(self):
        return self.t


def beat(ts, online=True):
    return json.dumps({"online": online, "ready": True, "detail": "", "ts": ts}).encode()


def test_topic_families():
    assert family("robots/robot_01/amr/state") == "robots/+/+/state"
    assert family("robots/robot_01/arm/task") == "robots/+/+/task"
    assert family("qc/qc_01/request") == "qc/+/request"
    assert family("scheduler/events") == "scheduler/events"


def test_counts_rates_retained_and_contract_violations():
    clock = Clock()
    s = MqttStats(clock)
    s.on_message("robots/robot_01/amr/state", beat(999.9), retained=True)       # replayed on subscribe
    for _ in range(3):
        clock.t += 1
        s.on_message("robots/robot_01/amr/state", beat(clock.t - 0.05), retained=False)
    s.on_message("robots/robot_01/amr/task", json.dumps({"type": "task", "subtask_id": "x"}).encode(), False)
    s.on_message("twin/state", b"not json", False)
    s.on_message("hmi/user_prompt", b"plain text is allowed here", False)
    rows = {r["topic"]: r for r in s.snapshot()["topics"]}
    st = rows["robots/+/+/state"]
    assert (st["messages"], st["retained"], st["per_min"], st["invalid"]) == (3, 1, 3, 0)
    assert rows["robots/+/+/task"]["invalid"] == 1
    assert "missing required field 'action'" in rows["robots/+/+/task"]["last_problem"]
    assert rows["twin/state"]["invalid"] == 1
    assert rows["hmi/user_prompt"]["invalid"] == 0
    clock.t += 61
    assert {r["topic"]: r for r in s.snapshot()["topics"]}["robots/+/+/state"]["per_min"] == 0


def test_heartbeat_delay_is_reported_per_agent():
    clock = Clock()
    s = MqttStats(clock)
    for d in (0.010, 0.020, 0.030):
        s.on_message("robots/robot_01/amr/state", beat(clock.t - d), False)
    s.on_message("robots/robot_02/arm/state", json.dumps({"online": False, "ready": False, "detail": "x"}).encode(), False)
    delays = s.snapshot()["heartbeat_delay"]
    assert delays == {"robot_01/amr": {"n": 3, "p50_ms": 20.0, "max_ms": 30.0}}


def test_connects_disconnects_and_broker_statistics():
    clock = Clock()
    s = MqttStats(clock)
    s.on_connect(True)
    clock.t += 5
    s.on_disconnect("Unspecified error")
    s.on_disconnect("Unspecified error")             # repeated callback while already down: counted once
    s.on_connect(True)
    s.on_sys("$SYS/broker/version", b"mosquitto version 2.0.18")
    s.on_sys("$SYS/broker/clients/connected", b"7")
    s.on_sys("$SYS/broker/load/messages/received/1min", b"12.50")
    s.on_sys("$SYS/broker/unknown/key", b"1")
    snap = s.snapshot()
    assert snap["client"]["connects"] == 2 and snap["client"]["reconnects"] == 1 and snap["client"]["disconnects"] == 1
    assert snap["client"]["connected"] is True and snap["client"]["last_disconnect"]["reason"] == "Unspecified error"
    assert snap["broker"] == {"version": "mosquitto version 2.0.18", "clients_connected": 7, "load_received_1min": 12.5}


def test_gui_hub_counts_traffic_and_its_own_reconnect(own_broker, monkeypatch):
    monkeypatch.setattr(config, "MQTT_BROKER_HOST", own_broker.host)
    monkeypatch.setattr(config, "MQTT_BROKER_PORT", own_broker.port)
    hub = gui.Hub()
    hub.start()
    try:
        assert wait_for(lambda: hub.connected, 10)
        from test_integration_mqtt import Listener
        pub = Listener(own_broker, [])
        pub.publish(config.topic("robots/robot_01/amr/state"), {"online": True, "ready": True, "detail": "", "ts": time.time()})
        pub.publish(config.topic("robots/robot_01/amr/status"), {"subtask_id": "s1", "attempt": 1, "state": "finished"})
        rows = lambda: {r["topic"]: r for r in hub.stats.snapshot()["topics"]}
        assert wait_for(lambda: "robots/+/+/status" in rows() and "robots/+/+/state" in rows(), 5)
        assert rows()["robots/+/+/status"]["invalid"] == 1 and rows()["robots/+/+/state"]["invalid"] == 0
        assert wait_for(lambda: "version" in hub.stats.snapshot()["broker"], 5), "no $SYS statistics from mosquitto"
        assert not any(i["t"].startswith("$SYS") for i in hub.log), "$SYS messages must not reach the event log"
        # instructions and tasks are counted for the panel but stay out of the event log
        pub.publish(config.topic("robots/robot_01/amr/task"), {"type": "task"})
        pub.publish(config.topic(config.INSTRUCTION_TOPIC), {"product": "ABCD"})
        assert wait_for(lambda: "robots/+/+/task" in rows() and config.INSTRUCTION_TOPIC in rows(), 5)
        assert rows()["robots/+/+/task"]["invalid"] == 1 and rows()[config.INSTRUCTION_TOPIC]["invalid"] == 1
        assert not any(i["t"].endswith("/task") or i["t"] == config.INSTRUCTION_TOPIC for i in hub.log)
        pub.close()
        own_broker.stop()
        assert wait_for(lambda: not hub.connected, 10)
        own_broker.start()
        assert wait_for(lambda: hub.connected, 35)
        snap = hub.stats.snapshot()["client"]
        assert snap["reconnects"] == 1 and snap["disconnects"] == 1
    finally:
        hub.client.loop_stop()
        hub.client.disconnect()
