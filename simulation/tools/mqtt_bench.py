#!/usr/bin/env python3
"""
Measure the MQTT layer of a running fleet: latency, throughput, message loss,
reconnection time after a broker restart, and the agents' heartbeats.

    python3 -m simulation.tools.mqtt_bench --host 127.0.0.1 --port 1883
    python3 -m simulation.tools.mqtt_bench --observe 20 --expect-agents 10 \
        --restart-cmd "docker compose restart broker" --report reports/mqtt_bench.json

What it does
  * latency    N messages at QoS 0 and N at QoS 1, paced, each timed from publish to
               delivery back to this process (one clock, so no clock skew);
  * throughput a burst of messages at QoS 1 as fast as the client sends them;
               delivered/s, lost, duplicated, out of order;
  * reconnect  (--restart-cmd) runs the command (e.g. a broker restart) and times
               the disconnect, the reconnect and the first message through the
               restored subscription;
  * observe    (--observe S) listens to robots/+/+/state for S seconds: heartbeats
               per agent, their interval, and the delay between the agent's "ts"
               and arrival (this one depends on the clocks of both machines).

The test traffic stays in its own namespace, <prefix>bench/<run id>/, and is
never retained, so it does not reach any agent. Nothing is published on the
fleet's own topics.

Exit code: 0 when the run is functionally sound; 1 when QoS 1 messages were
lost or duplicated beyond what QoS 1 allows (lost), the client did not
reconnect within --reconnect-timeout, or fewer agents than --expect-agents sent
heartbeats. Performance numbers are reported, not judged: pass --max-p95-ms to
fail on a latency bound you have chosen.
"""
import argparse
import json
import os
import platform
import shlex
import statistics
import subprocess
import sys
import threading
import time
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
os.environ.setdefault("RUN_MODE", "test")

import paho.mqtt  # noqa: E402

import config  # noqa: E402
from mqtt_common import connected_ok, make_client  # noqa: E402


def pct(values, p):
    if not values:
        return None
    s = sorted(values)
    k = max(0, min(len(s) - 1, int(round(p / 100.0 * (len(s) - 1)))))
    return s[k]


def summary_ms(values_s):
    ms = [v * 1000.0 for v in values_s]
    if not ms:
        return {"n": 0}
    return {"n": len(ms), "min": round(min(ms), 3), "p50": round(pct(ms, 50), 3), "p95": round(pct(ms, 95), 3),
            "p99": round(pct(ms, 99), 3), "max": round(max(ms), 3), "mean": round(statistics.fmean(ms), 3)}


class Bench:
    def __init__(self, host, port, prefix):
        self.host, self.port = host, port
        self.ns = f"{prefix}bench/{uuid.uuid4().hex[:8]}/"
        self.received = {}          # topic -> list of (seq, t_recv)
        self.lock = threading.Lock()
        self.connected = threading.Event()
        self.disconnected = threading.Event()
        self.connects = 0
        self.client = make_client(f"mqtt_bench_{uuid.uuid4().hex[:6]}", clean_session=True)
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message   # default in-flight window, as the fleet's clients use

    # -- callbacks (paho callback API v2, as mqtt_common.make_client sets it up)
    def _on_connect(self, c, u, flags, rc, props=None):
        if connected_ok(rc):
            c.subscribe(self.ns + "#", qos=1)
            self.connects += 1
            self.disconnected.clear()
            self.connected.set()

    def _on_disconnect(self, c, u, flags, rc, props=None):
        self.connected.clear()
        self.disconnected.set()

    def _on_message(self, c, u, m):
        t = time.perf_counter()
        try:
            seq = int(json.loads(m.payload)["seq"])
        except (ValueError, KeyError, TypeError):
            return
        with self.lock:
            self.received.setdefault(m.topic, []).append((seq, t))

    def connect(self, timeout=15.0):
        t0 = time.perf_counter()
        self.client.connect_async(self.host, self.port, keepalive=config.MQTT_KEEPALIVE_S)
        self.client.loop_start()
        if not self.connected.wait(timeout):
            raise SystemExit(f"could not connect to {self.host}:{self.port} within {timeout} s")
        time.sleep(0.3)             # let the SUBACK arrive
        return time.perf_counter() - t0

    def close(self):
        self.client.disconnect()
        self.client.loop_stop()

    def _payload(self, seq, size):
        body = {"seq": seq, "pad": ""}
        pad = max(0, size - len(json.dumps(body)))
        body["pad"] = "x" * pad
        return json.dumps(body)

    def latency(self, qos, n, interval_s, size):
        topic = self.ns + f"latency/qos{qos}"
        sent = {}
        for seq in range(n):
            sent[seq] = time.perf_counter()
            self.client.publish(topic, self._payload(seq, size), qos=qos)
            time.sleep(interval_s)
        self._wait_for(topic, n, 10.0)
        with self.lock:
            got = list(self.received.get(topic, []))
        lat = [t - sent[s] for s, t in got if s in sent]
        seqs = [s for s, _ in got]
        return {"qos": qos, "sent": n, "received": len(set(seqs)), "lost": n - len(set(seqs)),
                "duplicates": len(seqs) - len(set(seqs)), "payload_bytes": size,
                "interval_ms": interval_s * 1000.0, "latency_ms": summary_ms(lat)}

    def throughput(self, n, size, qos=1):
        topic = self.ns + "throughput"
        t0 = time.perf_counter()
        infos = [self.client.publish(topic, self._payload(seq, size), qos=qos) for seq in range(n)]
        for info in infos:
            info.wait_for_publish(30)
        t_sent = time.perf_counter()
        self._wait_for(topic, n, 30.0)
        with self.lock:
            got = list(self.received.get(topic, []))
        seqs = [s for s, _ in got]
        last = max((t for _, t in got), default=t_sent)
        out_of_order = sum(1 for a, b in zip(seqs, seqs[1:]) if b < a)
        elapsed = max(last - t0, 1e-9)
        return {"qos": qos, "sent": n, "received": len(set(seqs)), "lost": n - len(set(seqs)),
                "duplicates": len(seqs) - len(set(seqs)), "out_of_order": out_of_order, "payload_bytes": size,
                "publish_s": round(t_sent - t0, 4), "total_s": round(elapsed, 4),
                "delivered_per_s": round(len(set(seqs)) / elapsed, 1)}

    def reconnect(self, cmd, timeout_s):
        """Run cmd (e.g. a broker restart) and time the client's way back."""
        probe = self.ns + "reconnect"
        t0 = time.perf_counter()
        proc = subprocess.run(shlex.split(cmd), capture_output=True, text=True)
        t_cmd = time.perf_counter()
        noticed = self.disconnected.wait(timeout_s) or not self.connected.is_set()
        t_down = time.perf_counter() if noticed else None
        back = self.connected.wait(timeout_s)
        t_up = time.perf_counter() if back else None
        t_msg = None
        if back:
            seq, end = 0, time.perf_counter() + timeout_s
            while time.perf_counter() < end and t_msg is None:
                self.client.publish(probe, self._payload(seq, 64), qos=1)
                if self._wait_for(probe, 1, 1.0):
                    t_msg = time.perf_counter()
                seq += 1
        return {"command": cmd, "command_exit": proc.returncode, "command_s": round(t_cmd - t0, 3),
                "disconnect_noticed": bool(noticed),
                "reconnected": bool(back), "reconnect_s_after_command": round(t_up - t_cmd, 3) if t_up else None,
                "first_message_s_after_command": round(t_msg - t_cmd, 3) if t_msg else None,
                "down_s": round(t_up - t_down, 3) if (t_up and t_down) else None}

    def _wait_for(self, topic, n, timeout):
        end = time.perf_counter() + timeout
        while time.perf_counter() < end:
            with self.lock:
                if len({s for s, _ in self.received.get(topic, [])}) >= n:
                    return True
            time.sleep(0.01)
        return False


def observe(host, port, prefix, seconds):
    """Heartbeats of every agent for `seconds`: count, interval, arrival delay vs the agent's ts."""
    beats, nonjson = {}, [0]
    lock = threading.Lock()
    c = make_client(f"mqtt_bench_obs_{uuid.uuid4().hex[:6]}", clean_session=True)
    filt = prefix + "robots/+/+/state"
    c.on_connect = lambda cl, u, f, rc, p=None: cl.subscribe(filt, qos=1)

    def on_message(cl, u, m):
        now = time.time()
        if m.retain:
            return                  # a stored heartbeat says nothing about timing
        try:
            p = json.loads(m.payload)
        except ValueError:
            with lock:
                nonjson[0] += 1
            return
        if isinstance(p, dict):
            with lock:
                beats.setdefault(m.topic[len(prefix):], []).append((now, p))

    c.on_message = on_message
    c.connect(host, port, keepalive=config.MQTT_KEEPALIVE_S)
    c.loop_start()
    time.sleep(seconds)
    c.loop_stop()
    c.disconnect()
    agents = {}
    for topic, items in sorted(beats.items()):
        arrivals = [t for t, _ in items]
        delays = [t - p["ts"] for t, p in items if isinstance(p.get("ts"), (int, float))]
        agents[topic.split("/")[1] + "/" + topic.split("/")[2]] = {
            "heartbeats": len(items), "online": bool(items[-1][1].get("online")),
            "ready": bool(items[-1][1].get("ready")),
            "interval_s": summary_ms([b - a for a, b in zip(arrivals, arrivals[1:])]),
            "delay_ms_clock_dependent": summary_ms(delays)}
    for a in agents.values():          # summary_ms works in ms; intervals read better in s
        iv = a["interval_s"]
        for k in ("min", "p50", "p95", "p99", "max", "mean"):
            if k in iv:
                iv[k] = round(iv[k] / 1000.0, 3)
    return {"seconds": seconds, "agents": agents, "non_json": nonjson[0]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--host", default=config.MQTT_BROKER_HOST)
    ap.add_argument("--port", type=int, default=config.MQTT_BROKER_PORT)
    ap.add_argument("--prefix", default=config.TOPIC_PREFIX, help="namespace prefix of the fleet (default from RUN_MODE)")
    ap.add_argument("--latency-n", type=int, default=300)
    ap.add_argument("--latency-interval-ms", type=float, default=5.0)
    ap.add_argument("--throughput-n", type=int, default=2000)
    ap.add_argument("--payload-bytes", type=int, default=256, help="about the size of a heartbeat")
    ap.add_argument("--restart-cmd", help="command that interrupts the broker, e.g. 'docker compose restart broker'")
    ap.add_argument("--reconnect-timeout", type=float, default=60.0)
    ap.add_argument("--observe", type=float, default=0.0, help="seconds to watch the agents' heartbeats")
    ap.add_argument("--expect-agents", type=int, default=0, help="fail if fewer agents send heartbeats")
    ap.add_argument("--max-p95-ms", type=float, help="optional: fail if QoS 1 p95 latency is above this")
    ap.add_argument("--report", help="write the results as JSON to this file")
    a = ap.parse_args(argv)

    report = {"started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "broker": f"{a.host}:{a.port}",
              "python": platform.python_version(), "paho_mqtt": getattr(paho.mqtt, "__version__", "?"),
              "platform": platform.platform()}
    problems = []
    b = Bench(a.host, a.port, a.prefix)
    report["namespace"] = b.ns
    report["connect_s"] = round(b.connect(), 3)
    report["latency"] = [b.latency(q, a.latency_n, a.latency_interval_ms / 1000.0, a.payload_bytes) for q in (0, 1)]
    report["throughput"] = b.throughput(a.throughput_n, a.payload_bytes)
    for r in report["latency"][1:] + [report["throughput"]]:
        if r["lost"]:
            problems.append(f"{r['lost']} QoS 1 messages lost ({r['sent']} sent)")
    if a.max_p95_ms is not None and (report["latency"][1]["latency_ms"].get("p95") or 0) > a.max_p95_ms:
        problems.append(f"QoS 1 p95 latency {report['latency'][1]['latency_ms']['p95']} ms > {a.max_p95_ms} ms")
    if a.restart_cmd:
        report["reconnect"] = r = b.reconnect(a.restart_cmd, a.reconnect_timeout)
        if r["command_exit"] != 0:
            problems.append(f"restart command failed with exit code {r['command_exit']}")
        if not r["reconnected"] or r["first_message_s_after_command"] is None:
            problems.append(f"no reconnect and message flow within {a.reconnect_timeout} s")
    b.close()
    if a.observe:
        report["observe"] = obs = observe(a.host, a.port, a.prefix, a.observe)
        seen = [k for k, v in obs["agents"].items() if v["heartbeats"] > 0]
        if len(seen) < a.expect_agents:
            problems.append(f"heartbeats from {len(seen)} agents, expected at least {a.expect_agents}")
    report["problems"] = problems

    print_summary(report)
    if a.report:
        os.makedirs(os.path.dirname(os.path.abspath(a.report)), exist_ok=True)
        with open(a.report, "w") as f:
            json.dump(report, f, indent=1)
    return 1 if problems else 0


def print_summary(r):
    print(f"MQTT bench against {r['broker']} (paho-mqtt {r['paho_mqtt']}, Python {r['python']})")
    print(f"  connect: {r['connect_s']} s")
    for x in r["latency"]:
        lm = x["latency_ms"]
        print(f"  latency QoS {x['qos']}: n={x['received']}/{x['sent']} p50={lm.get('p50')} ms "
              f"p95={lm.get('p95')} ms p99={lm.get('p99')} ms max={lm.get('max')} ms dup={x['duplicates']}")
    t = r["throughput"]
    print(f"  throughput QoS {t['qos']}: {t['received']}/{t['sent']} delivered in {t['total_s']} s = "
          f"{t['delivered_per_s']} msg/s, lost={t['lost']} dup={t['duplicates']} out-of-order={t['out_of_order']}")
    if "reconnect" in r:
        x = r["reconnect"]
        print(f"  reconnect after '{x['command']}': reconnected={x['reconnected']} "
              f"after {x['reconnect_s_after_command']} s, first message after {x['first_message_s_after_command']} s")
    if "observe" in r:
        o = r["observe"]
        print(f"  heartbeats over {o['seconds']} s from {len(o['agents'])} agents (non-JSON: {o['non_json']}):")
        for k, v in o["agents"].items():
            print(f"    {k:24} n={v['heartbeats']:3} online={v['online']} interval p50={v['interval_s'].get('p50')} s "
                  f"max={v['interval_s'].get('max')} s delay p50={v['delay_ms_clock_dependent'].get('p50')} ms")
    print("  result: " + ("OK" if not r["problems"] else "PROBLEMS: " + "; ".join(r["problems"])))


if __name__ == "__main__":
    sys.exit(main())
