# Multi-agent integration testing

How the agents' MQTT communication is tested, from a single message up to the whole cell in Docker, and what the tests measured on 2026-12-26. Every number below comes from a run made that day (Ubuntu 24.04 container; Mosquitto 2.0.18 for the test brokers, 2.0.20 in the twin; paho-mqtt 2.2.0; Python 3.12.3 unless stated). No performance target is claimed: the numbers are measurements, and the tests assert only functional properties (nothing lost, nothing executed twice, everyone reconnects within the configured back-off).

## 1. Test levels

| Level | What runs | Broker | Where |
|---|---|---|---|
| Unit | one module, fake MQTT client or none | none | every repository's CI |
| Contract | payloads checked against `mqtt_contracts.py` | none / real | TSA CI |
| Agent integration | real scheduler, real robot agents (simulated drivers), real reasoning agent (stub LLM) in one process | real Mosquitto, one per test session or per test | TSA CI (`pytest -m mqtt_integration`), manipulator-agent CI (`test_real_broker`) |
| Fault tolerance | the same stack while the broker is stopped and started, duplicates and malformed messages are injected | Mosquitto started and stopped by the test | TSA CI |
| Simulation | the whole cell in Docker: twin, three robot agents, scheduler, reasoning agent, GUI, recorder | twin broker | TSA Simulation workflow |
| Hardware in the loop | the real robots, Opta and camera | site broker | manual only ([CI/CD testing guide § 6](CI_CD_TESTING_GUIDE.md#6-hardware-in-the-loop-tests)) |

## 2. What is tested, relationship by relationship

| Relationship | Messages | Tests |
|---|---|---|
| broker ↔ every TSA client | connect, subscribe in `on_connect`, will, reconnect | `test_job_survives_broker_restart` (11 clients), `test_integration_mqtt.py` (10 tests), GUI live test |
| operator → reasoning agent | `hmi/user_prompt` JSON and plain text | live traffic contract test |
| reasoning agent → operator | `hmi/feedback` (accepted, rejected) | live traffic contract test |
| reasoning agent → scheduler | `scheduler/instructions` | live traffic contract test; smoke test in the twin |
| operator → scheduler | `scheduler/commands` (`cancel_task`, `status`) | live traffic test (cancel while running); `scheduler_service.py` subprocess test (status, SIGTERM) |
| scheduler → robot agents | `robots/+/+/task` task and cancel | live traffic test; resilience tests; robot agent unit tests |
| robot agents → scheduler | `robots/+/+/status` (accepted … done, cancelled; final retained) | live traffic test; retained-state test |
| robot agents → everyone | `robots/+/+/state` heartbeat and will | retained-state test; bench heartbeat observation; health checks |
| scheduler → GUI, recorder | `scheduler/events`, `scheduler/status` (QoS 0, retained) | live traffic test; GUI statistics live test |
| Opta (twin) → QC agent | `autonomous/product/Transformation` | `test_conveyor.py`, `test_mqtt_scanner.py` (10 tests); smoke test |
| Central Reasoning Agent ↔ robot agents | tasks without `type`/`attempt`, status `accepted`/`done` | contract unit test (a CRA task is valid); CRA `test_progress_states_are_not_failures`; run against the twin (§ 5) |
| AMR scheduler link ↔ scheduler | AMR task topic, statuses, heartbeat, arm interlock | amr-agent `test_scheduler_link.py` (57 tests, fake client) |
| arm ↔ vision PC | `manipulator/ready`, `manipulator/object_pose` | manipulator-agent `test_real_broker` through Mosquitto |
| camera → Opta (TCP) | `x;y;theta;result;` | conveyor_agent `test_fake_camera.py` (5 tests, loopback TCP) |

## 3. Task-Scheduler-Agent tests

Unit level: 326 tests (6 skipped: they need a MiR emulator URL). Integration level (real Mosquitto): 38 tests. Both pass on Python 3.12 and 3.9. The MQTT-specific files added in this work:

### `tests/test_mqtt_contracts.py` (27 unit, 2 integration)
- Every topic in `config.py` has a contract; filters are valid and unique; payload checks for good and bad messages.
- **Live traffic:** the real scheduler, three robot agents and the reasoning agent (stub LLM) on a real broker; a recorder subscribed to everything at QoS 2. Exercised: a JSON prompt, a plain-text prompt, a job to completion, a second job cancelled while running, a fleet status. Asserted: every message meets its contract and was published at the contract's QoS; no topic without a contract; retained messages only where the contract allows (final states only on `…/status`); all client IDs differ.
- **`scheduler_service.py` as a process:** a `status` command re-publishes a complete status (this found gap G5); SIGTERM leaves a final retained `scheduler: "stopped"`.

### `tests/test_mqtt_resilience.py` (5 integration)
| Test | Fault | Asserted | Measured |
|---|---|---|---|
| `test_job_survives_broker_restart` [without persistence] | broker stopped for 2 s during a running subtask, then started | all clients back within the back-off bound (35 s); the job completes; no subtask executed twice; all robots end idle | 11 clients reconnected **0.955 s** after the broker came back |
| `test_job_survives_broker_restart` [with persistence] | the same, broker with `persistence true` | the same | **0.954 s** |
| `test_duplicate_task_delivery_executes_once` | identical task bytes published twice (QoS 1 redelivery) | executed once; the result is re-sent | – |
| `test_malformed_and_stale_tasks_are_not_executed` | non-JSON, invalid UTF-8, a JSON list, a JSON string, missing fields, unknown `type`, `attempt` as a string (this found gap G6), an expired task | nothing executed; the agent stays online; a following valid job completes | – |
| `test_late_subscriber_gets_the_retained_fleet_state` | a subscriber (GUI, health check, restarted scheduler) that connects after the agents started | within 3 s it has every agent's heartbeat as a retained message, each saying `online: true`, without waiting for the next beat | – |

The reconnection times are written to the JUnit report (test-suite properties) and to `MQTT_MEASUREMENTS_FILE`.

### `tests/test_mqtt_bench.py` (2 integration) and `tests/test_gui_mqtt_stats.py` (4 unit, 2 integration)
The bench tool reports no loss on a healthy broker and reports missing agents as a problem (exit code 1). The GUI's statistics count valid and invalid messages per topic family, read the broker's `$SYS` topics, keep `$SYS` and statistics-only topics out of the GUI log, and count exactly one disconnect and one reconnect across a broker restart.

## 4. Docker twin results

The Simulation workflow's steps, run in a compose project of its own (fresh volumes), 2026-12-26 07:52–07:58 UTC:

| Step | Result |
|---|---|
| `docker compose up -d --wait` | all services healthy after 18 s |
| smoke test (2 jobs) | **PASS** in 112 s: 2 jobs completed, 2 parts delivered, 0 misrouted |
| MQTT bench (below) | OK, no problems |
| `docker compose restart broker` (inside the bench) | the bench's client reconnected 0.63 s after the command started; first message 0.64 s |
| `up --wait` again | healthy at once |
| smoke test again | **PASS** in 112 s |
| `down -v` | clean; the project's volumes removed |

MQTT bench on the twin broker (`simulation/tools/mqtt_bench.py`, one process publishing and subscribing, 256-byte payloads):

| Measurement | QoS 0 | QoS 1 |
|---|---|---|
| Latency, 300 messages at 5 ms intervals: p50 / p95 / p99 / max | 0.586 / 0.843 / 1.114 / 3.738 ms | 0.544 / 0.779 / 1.137 / 1.661 ms |
| Lost / duplicated | 0 / 0 | 0 / 0 |
| Burst of 2000 messages | – | 2000 delivered in 0.486 s (**4114 messages/s**), 0 lost, 0 duplicated, 0 out of order |

Heartbeats observed for 20 s: 3 agents online and ready, every 5.00 s (p50 interval 5.001–5.004 s); delay from the agent's `ts` to arrival p50 0.99–4.1 ms (depends on the containers sharing one clock).

KPIs from the recorder for the whole run (3500 messages): 4 jobs accepted, 4 completed (all successful), 0 failed, 0 retries; job duration median 81.3 s, p90 108.4 s; steps: navigate 12 (median 7.84 s), pick 8 (5.26 s), place 8 (5.27 s), quality_check 4 (10.2 s, of which waiting for the conveyor verdict 2.15 s); twin truth: 4 delivered, 4 correct, 0 misrouted. Heartbeat gaps at most 5.04 s, no dropouts; the recorder logged one `online: false` for 2 of the 3 agents, which are the last wills Mosquitto publishes when it is restarted gracefully ([troubleshooting § 3](COMMUNICATION_TROUBLESHOOTING.md#3-broker-failure-and-recovery)).

These numbers describe one container on one machine with the broker on the same host. They are not a capacity statement for the plant network, where Wi-Fi (Opta, AMR) dominates latency.

## 5. The Central Reasoning Agent against the twin

Run on 2026-12-26 with `COMPOSE_PROFILES=central,mock-llm ORCHESTRATOR=central CENTRAL_LLM_BACKEND=none` and the CRA image built from its checkout; smoke test `--prompt --central --jobs 1`:

1. **First run: FAIL.** The CRA parsed the goal ("1 good ABCD") and dispatched the first step, but treated the robot's `accepted` as a failure and re-dispatched it three more times within about 0.13 s; the robot refused each (`busy with …`) and after six failures the CRA escalated to a human. Fixed (G1).
2. **Second run, with the fix: FAIL, further on.** Navigate, pick and navigate completed; the quality check waited 60 s for a conveyor verdict that never came, because the CRA's plan has no step that puts the part on the belt (G2), and its time-out re-dispatch hit the busy QC agent (G3). Not fixed: a change to what the CRA sends the robots, proposed in [architecture § 7](MQTT_COMMUNICATION_ARCHITECTURE.md#7-gaps-found-and-what-was-done).

So the CRA's integration with the current fleet is **not verified end to end**; the prepared CI job is not enabled.

## 6. Running the tests

From the Task-Scheduler-Agent root, with `pip install -r requirements-dev.txt` and `mosquitto` on the `PATH`:

```bash
REQUIRE_MQTT_BROKER=1 python -m pytest -q -m "not mqtt_integration"
```

```bash
REQUIRE_MQTT_BROKER=1 MQTT_MEASUREMENTS_FILE=reports/mqtt-measurements.jsonl python -m pytest -q -m mqtt_integration
```

Against an existing broker instead of one started by the tests, set `TEST_MQTT_HOST` (and `TEST_MQTT_PORT`); the broker-restart tests are then skipped, because they must control the broker.

The twin: [Docker simulation deployment § 4](DOCKER_SIMULATION_DEPLOYMENT.md#4-running-it-on-ubuntu).
