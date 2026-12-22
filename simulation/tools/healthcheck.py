"""
simulation/tools/healthcheck.py
-------------------------------
Container health checks for the services that have no port of their own to
probe: the robot agents, the scheduler, the reasoning agent, the mock LLM and
the traffic recorder. docker-compose.yml runs this inside the service's own
container; exit code 0 marks it healthy.

Why these signals: an agent or the scheduler can be a live process whose MQTT
link is dead or whose loop is stuck. What the rest of the fleet relies on is
what they publish, so that is what is checked:

  * a robot agent's retained heartbeat robots/<id>/<sub>/state is refreshed
    every heartbeat_s (5 s) and replaced by its last will (online: false)
    when the connection drops -> healthy = online and recent;
  * the scheduler's retained scheduler/status is refreshed every 5 s and
    says "stopped" on a clean exit -> healthy = running and recent;
  * the reasoning agent publishes nothing periodically and is only useful
    when its LLM answers -> healthy = the LLM endpoint answers;
  * the recorder writes a heartbeat row into its own database.

An e-stopped or not-ready robot is still a HEALTHY container: readiness is
the scheduler's business, health only says the program is alive and talking.
Every check honours the run mode's topic prefix (config.topic), so the same
command works in TEST (sim/...) and REAL mode.

    python3 -m simulation.tools.healthcheck agent robot_01/amr
    python3 -m simulation.tools.healthcheck scheduler
    python3 -m simulation.tools.healthcheck llm                 # OLLAMA_HOST:OLLAMA_PORT/api/tags
    python3 -m simulation.tools.healthcheck http http://127.0.0.1:11434/api/tags
    python3 -m simulation.tools.healthcheck sqlite /app/state/fleet.db     # the recorder

Exit code 0 = healthy, 1 = not; one line on stdout says why (docker inspect
<container> shows it under State.Health).
"""

import argparse
import json
import os
import sqlite3
import sys
import threading
import time
import urllib.request
import uuid
from typing import Any, Optional, Tuple

if __name__ == "__main__":      # --test / --real on the command line (must run before config import)
    ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, ROOT)
    import modes
    modes.apply_cli_mode()

import config  # noqa: E402
from mqtt_common import connected_ok, guarded, make_client, state_topic  # noqa: E402

Result = Tuple[bool, str]


def read_retained(topic: str, wait_s: float = 4.0, host: Optional[str] = None,
                  port: Optional[int] = None) -> Tuple[Optional[Any], str]:
    """The retained message on `topic` decoded as JSON, or (None, why not)."""
    host = host or config.MQTT_BROKER_HOST
    port = port or config.MQTT_BROKER_PORT
    got = {}
    done = threading.Event()
    c = make_client(f"healthcheck_{uuid.uuid4().hex[:8]}", clean_session=True)

    def on_connect(cl, userdata, flags, rc, props):
        if connected_ok(rc):
            cl.subscribe(topic, qos=0)
        else:
            got["error"] = f"broker refused the connection: {rc}"
            done.set()

    def on_message(cl, userdata, msg):
        got["payload"] = msg.payload
        done.set()

    c.on_connect = guarded(on_connect)
    c.on_message = guarded(on_message)
    try:
        c.connect(host, port, keepalive=10)
    except OSError as e:
        return None, f"cannot reach the broker at {host}:{port}: {e}"
    c.loop_start()
    try:
        done.wait(wait_s)
    finally:
        c.loop_stop()
        try:
            c.disconnect()
        except Exception:
            pass
    if "error" in got:
        return None, got["error"]
    if "payload" not in got:
        return None, f"nothing retained on {topic} within {wait_s:.0f} s"
    try:
        return json.loads(got["payload"].decode("utf-8")), "ok"
    except (UnicodeDecodeError, ValueError):
        return None, f"payload on {topic} is not JSON"


def _age(ts: Any, now: float) -> Optional[float]:
    try:
        return now - float(ts)
    except (TypeError, ValueError):
        return None


def check_agent(name: str, max_age_s: float = 20.0, wait_s: float = 4.0, host: Optional[str] = None,
                port: Optional[int] = None, now: Optional[float] = None) -> Result:
    """name = '<robot_id>/<subsystem>', e.g. robot_01/amr."""
    try:
        robot_id, subsystem = name.split("/")
    except ValueError:
        return False, f"agent name must be <robot_id>/<subsystem>, not {name!r}"
    topic = state_topic(robot_id, subsystem)
    data, why = read_retained(topic, wait_s, host, port)
    if not isinstance(data, dict):
        return False, why if data is None else f"heartbeat on {topic} is not an object"
    if not data.get("online", False):
        return False, f"{name} heartbeat says offline ({data.get('detail', '')})".rstrip(" ()")
    age = _age(data.get("ts"), time.time() if now is None else now)
    if age is None:
        return False, f"{name} heartbeat has no timestamp"
    if age > max_age_s:
        return False, f"{name} heartbeat is {age:.0f} s old (limit {max_age_s:.0f} s)"
    return True, f"{name} online, heartbeat {max(age, 0.0):.1f} s old, ready={bool(data.get('ready'))}"


def check_scheduler(max_age_s: float = 20.0, wait_s: float = 4.0, host: Optional[str] = None,
                    port: Optional[int] = None, now: Optional[float] = None) -> Result:
    topic = config.topic(config.FLEET_STATUS_TOPIC)
    data, why = read_retained(topic, wait_s, host, port)
    if not isinstance(data, dict):
        return False, why if data is None else f"status on {topic} is not an object"
    if data.get("scheduler") != "running":
        return False, f"scheduler status says {data.get('scheduler')!r}"
    age = _age(data.get("ts"), time.time() if now is None else now)
    if age is None:
        return False, "scheduler status has no timestamp"
    if age > max_age_s:
        return False, f"scheduler status is {age:.0f} s old (limit {max_age_s:.0f} s)"
    return True, f"scheduler running, status {max(age, 0.0):.1f} s old"


def check_http(url: str, timeout_s: float = 3.0) -> Result:
    try:
        with urllib.request.urlopen(url, timeout=timeout_s) as r:
            code = r.status
    except Exception as e:  # URLError, HTTPError, timeouts, refused connections
        return False, f"{url}: {e}"
    return (200 <= code < 300), f"{url}: HTTP {code}"


def check_llm(timeout_s: float = 3.0) -> Result:
    return check_http(f"http://{config.OLLAMA_HOST}:{config.OLLAMA_PORT}/api/tags", timeout_s)


def check_sqlite(path: str, max_age_s: float = 30.0, now: Optional[float] = None) -> Result:
    """The recorder keeps meta(key='heartbeat', value=<epoch s>) fresh while it runs."""
    if not os.path.exists(path):
        return False, f"{path} does not exist"
    try:
        con = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=2.0)
        try:
            row = con.execute("SELECT value FROM meta WHERE key = 'heartbeat'").fetchone()
        finally:
            con.close()
    except sqlite3.Error as e:
        return False, f"{path}: {e}"
    if not row:
        return False, f"{path}: no heartbeat row yet"
    age = _age(row[0], time.time() if now is None else now)
    if age is None or age > max_age_s:
        return False, f"{path}: recorder heartbeat is {age if age is None else round(age)} s old"
    return True, f"{path}: recorder heartbeat {max(age, 0.0):.1f} s old"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="kind", required=True)
    a = sub.add_parser("agent", help="a robot agent's retained heartbeat")
    a.add_argument("name", help="<robot_id>/<subsystem>, e.g. robot_01/amr")
    a.add_argument("--max-age", type=float, default=20.0)
    s = sub.add_parser("scheduler", help="the scheduler's retained status")
    s.add_argument("--max-age", type=float, default=20.0)
    sub.add_parser("llm", help="the LLM endpoint (OLLAMA_HOST, OLLAMA_PORT)")
    h = sub.add_parser("http", help="any URL answering 2xx")
    h.add_argument("url")
    q = sub.add_parser("sqlite", help="the recorder's heartbeat row")
    q.add_argument("path")
    q.add_argument("--max-age", type=float, default=30.0)
    args = p.parse_args(argv)

    if args.kind == "agent":
        ok, why = check_agent(args.name, args.max_age)
    elif args.kind == "scheduler":
        ok, why = check_scheduler(args.max_age)
    elif args.kind == "llm":
        ok, why = check_llm()
    elif args.kind == "http":
        ok, why = check_http(args.url)
    else:
        ok, why = check_sqlite(args.path, args.max_age)
    print(("healthy: " if ok else "UNHEALTHY: ") + why)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
