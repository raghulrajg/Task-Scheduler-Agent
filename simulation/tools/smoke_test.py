"""
simulation/tools/smoke_test.py
------------------------------
End-to-end check of the running simulation stack: waits until the fleet is
up, gives it work, and passes only when every part ended in the RIGHT bin
according to the digital twin's ground truth.

    python3 -m simulation.tools.smoke_test --jobs 3               # structured jobs straight to the scheduler
    python3 -m simulation.tools.smoke_test --prompt --jobs 1      # natural language -> local Llama -> scheduler
    python3 -m simulation.tools.smoke_test --prompt --central     # the Central Reasoning Agent instead
    docker compose run --rm smoke                                 # same, inside the stack

Exit code 0 = pass.
"""

import argparse
import json
import os
import sys
import threading
import time
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
os.environ.setdefault("RUN_MODE", "test")

import config  # noqa: E402
from mqtt_common import connected_ok, make_client, parse_json, start, stop  # noqa: E402

PROMPT = "take ABCD from manufacturing 1, check its quality, good parts to packaging, bad parts to waste"
JOB = {"product": "ABCD", "source": "manufacturing_1", "quality_check": "quality_station",
       "success_dest": "package_area", "fail_dest": "waste_area"}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--jobs", type=int, default=2)
    p.add_argument("--prompt", action="store_true", help="send natural-language prompts through the LLM")
    p.add_argument("--central", action="store_true", help="the Central Reasoning Agent orchestrates (no scheduler)")
    p.add_argument("--timeout", type=float, default=float(os.environ.get("SMOKE_TIMEOUT_S", "600")))
    args = p.parse_args()

    lock = threading.Lock()
    s = {"status": None, "twin": None, "done": 0, "failed": [], "feedback": {}, "connected": False}
    mine = set()          # request ids of THIS run (other traffic on the broker is ignored)
    c = make_client(f"smoke_{uuid.uuid4().hex[:6]}", clean_session=True)

    def on_connect(cl, u, flags, rc, props):
        s["connected"] = connected_ok(rc)
        cl.subscribe([(config.topic(config.FLEET_STATUS_TOPIC), 0), (config.topic(config.EVENT_TOPIC), 1),
                      (config.topic(config.HMI_FEEDBACK_TOPIC), 1), (config.topic("twin/state"), 0),
                      (config.topic("cra/reports"), 0), (config.topic("cra/alerts"), 0)])

    def on_message(cl, u, msg):
        data = parse_json(msg)
        t = msg.topic[len(config.TOPIC_PREFIX):]
        with lock:
            if t == config.FLEET_STATUS_TOPIC:
                s["status"] = data
            elif t == "twin/state":
                s["twin"] = data
            elif t == config.EVENT_TOPIC and isinstance(data, dict):
                if data.get("request_id") not in mine:
                    return
                if data.get("event") == "task_completed":
                    s["done"] += 1
                    print(f"  task {data.get('task_id')} completed ({data.get('branch')})", flush=True)
                elif data.get("event") in ("task_failed", "task_rejected", "task_cancelled"):
                    s["failed"].append(data)
                    print(f"  !! {data.get('event')} {data.get('task_id')}: {data.get('error') or data.get('reason')}", flush=True)
            elif t == config.HMI_FEEDBACK_TOPIC and isinstance(data, dict) and data.get("request_id") in mine:
                s["feedback"][data.get("request_id")] = data
                print(f"  LLM feedback: {json.dumps(data)}", flush=True)
                if data.get("needs_confirmation"):
                    cl.publish(config.topic(config.HMI_CONFIRM_TOPIC),
                               json.dumps({"request_id": data["request_id"], "confirm": True}), qos=1)
            elif t.startswith("cra/"):
                print(f"  central agent {t}: {json.dumps(data)[:300]}", flush=True)

    c.on_connect, c.on_message = on_connect, on_message
    start(c)
    deadline = time.time() + args.timeout
    print(f"{config.describe_mode()}\nwaiting for the twin" + ("" if args.central else ", the scheduler") + " and healthy robots...", flush=True)
    while time.time() < deadline:
        with lock:
            twin_ok = s["twin"] is not None
            st = s["status"]
            fleet_ok = args.central or (st and all(r["healthy"] for r in st.get("robots", []) if r["id"] in ("robot_01", "qc_01"))
                                        and time.time() - float(st.get("ts", 0)) < 30)
        if twin_ok and fleet_ok:
            break
        time.sleep(1)
    else:
        stop(c)
        sys.exit("FAIL: the stack did not come up (twin state / scheduler status / robot heartbeats missing)")
    time.sleep(3 if args.central else 1)
    with lock:
        start_delivered = s["twin"]["stats"]["delivered"]
        start_misrouted = s["twin"]["stats"]["misrouted"]
    print(f"fleet is up; sending {args.jobs} job(s) {'as prompts' if args.prompt else 'as structured instructions'}", flush=True)
    for i in range(args.jobs):
        if args.prompt:
            rid = uuid.uuid4().hex[:8]
            mine.add(rid)
            c.publish(config.topic(config.HMI_PROMPT_TOPIC), json.dumps({"prompt": PROMPT, "request_id": rid}), qos=1)
        else:
            rid = uuid.uuid4().hex[:8]
            mine.add(rid)
            c.publish(config.topic(config.INSTRUCTION_TOPIC), json.dumps({**JOB, "request_id": rid}), qos=1)
        time.sleep(0.5)

    while time.time() < deadline:
        with lock:
            delivered = s["twin"]["stats"]["delivered"] - start_delivered
            finished = delivered if args.central else s["done"] + len(s["failed"])
            llm_refused = [f for f in s["feedback"].values() if f.get("ok") is False]
        if llm_refused:
            stop(c)
            sys.exit(f"FAIL: the reasoning agent refused the prompt: {llm_refused[0].get('error')}")
        if finished >= args.jobs and delivered >= args.jobs - len(s["failed"]):
            break
        time.sleep(1)
    stop(c)
    stats = s["twin"]["stats"]
    misrouted = stats["misrouted"] - start_misrouted
    print(f"\njobs completed: {s['done']}  failed: {len(s['failed'])}  parts delivered: {delivered}  "
          f"misrouted: {misrouted}  (twin totals: {json.dumps(stats)})")
    if delivered < args.jobs or s["failed"] or misrouted:
        sys.exit("FAIL")
    print("PASS: every part went through QC and ended in the right bin")


if __name__ == "__main__":
    main()
