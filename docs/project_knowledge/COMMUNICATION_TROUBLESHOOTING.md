# Communication troubleshooting

How to find out why a message did not arrive, arrived twice, or was refused. Commands are for the Docker twin (topics under `sim/`, broker on `127.0.0.1:1883`); for the real plant drop the `sim/` prefix and use the site broker's address and credentials from `.env` (never paste them into tickets or logs). Run `docker compose` commands from `simulation/` with the same `COMPOSE_PROFILES` as the stack was started with.

## 1. First look

1. **GUI → MQTT panel** (`http://127.0.0.1:8080`). It shows, from the broker's own `$SYS` topics and from the traffic the GUI sees: the GUI's connection, reconnect and disconnect counts; per topic family the messages, rate over the last 60 s, retained count, age of the last message and how many broke their [contract](MQTT_MESSAGE_CONTRACTS.md), with the last problem; heartbeat delay per agent; the broker's version, uptime, connected clients and message rates. The flow strip (prompt → instruction → task → result → events → heartbeats) turns grey for a step with no traffic in the last 60 s. Nothing in the panel is guessed: a step shows "not seen yet" until a real message was seen.
2. **Health of every service:**
   ```bash
   docker compose ps
   ```
   An agent is healthy only while its retained heartbeat says `online: true` and is fresh.
3. **Everything on the bus:**
   ```bash
   mosquitto_sub -h 127.0.0.1 -p 1883 -v -t 'sim/#'
   ```
   Retained messages (heartbeats, final statuses, scheduler snapshot) arrive first; `-R` hides them.

## 2. Symptoms

| Symptom | Likely causes | How to check | What to do |
|---|---|---|---|
| A robot shows **offline** | the agent stopped or crashed (its will says `agent connection lost (last will)`); a clean stop says `agent stopped`; it cannot reach the broker | `mosquitto_sub -h 127.0.0.1 -t 'sim/robots/+/+/state' -v -C 3 -W 5` and `docker compose logs --since 10m agent-amr` | restart the agent (`docker compose restart agent-amr`); fix the broker address in its configuration |
| Two programs keep **disconnecting each other** | two clients with the same client ID (the broker closes the older one) | broker log: `docker compose logs broker` shows "already connected, closing old connection" | give each instance its own ID; known case: two copies of `python/mqtt_monitor.py` (fixed ID `opta-monitor`, gap G10) |
| A task is **never started** | wrong namespace (a program without the `sim/` prefix must use port 1884); the agent is busy; the task expired before it arrived (`failed: stale task`); the task was malformed (logged as "not executed") | watch `sim/robots/+/+/task` and `…/status`; `docker compose logs agent-amr` | publish on the right port or prefix; see the agent's log line for the reason |
| A burst of **`failed: busy with …`** for one step | an orchestrator re-sent a step while the robot was still working on the previous attempt; with the Central Reasoning Agent this was the `accepted` bug (G1, fixed) or a time-out without cancel (G3, open) | the robot's log shows `<- …/status <step>.a2#1 failed busy with <step>.a1` | update the CRA (G1); for G3 see the proposal |
| QC fails with **`no conveyor result … within 60s`** | no part reached the belt (an orchestrator's plan without the conveyor `load` step, gap G2); the Opta or the camera is offline; the result went to another topic | `mosquitto_sub -h 127.0.0.1 -t 'sim/autonomous/product/Transformation' -v`; twin events in the GUI | check the plan has `place` (handover `load`) before `quality_check`; check the Opta's Wi-Fi and broker connection |
| A step **ran twice** | a repeat with a *different* `attempt` (a retry) after the first attempt did finish | compare `(subtask_id, attempt)` in `…/status` | the robot agents never execute the same pair twice; look at why the orchestrator retried |
| **Invalid** count rises in the MQTT panel | a publisher sent a payload that breaks its contract (missing field, wrong type, not JSON) | the panel's "Last problem" column; or check one message: `python3 -c "import mqtt_contracts as c; print(c.validate('robots/robot_01/amr/task', b'…'))"` from the TSA root | fix the publisher, or, if the new shape is intended, update `mqtt_contracts.py` in the same pull request |
| GUI is **stale** after a broker restart | retained messages are gone (the twin broker has no persistence) and are re-published within one heartbeat (5 s) | the panel's reconnect counter goes up by one | wait 5 s; if it stays stale, check the GUI log |
| `docker compose up --wait` **times out** | a health check never passed: usually the broker, the twin, or the LLM | `docker compose ps -a`, then `docker compose logs <service>` | in CI, download the `simulation-reports` artifact: it holds `compose-ps.txt` and `compose.log` |
| CI: integration tests **fail with "REQUIRE_MQTT_BROKER is set but there is no mosquitto"** | Mosquitto was not installed on the runner | the job's "Install mosquitto" step | this is deliberate: a missing broker must fail CI rather than skip the tests |

## 3. Broker failure and recovery

```mermaid
sequenceDiagram
    autonumber
    participant A as Robot agent
    participant S as Task scheduler
    participant B as Broker
    participant G as GUI
    Note over A,S: a subtask is running, heartbeats every 5 s
    B--xA: broker stops (crash, restart, network)
    B--xS: connection lost
    Note over A,S: paho reconnects with back-off 1 s … 30 s.<br/>The agent keeps executing, and its result (QoS 1) is queued in the client.
    Note over B: a graceful stop publishes the clients' last wills while it closes them<br/>(subscribers still connected may get some), a crash publishes none
    B->>B: broker starts again
    A->>B: CONNECT (same client ID, clean_session false)
    S->>B: CONNECT
    alt broker with persistence
        B-->>A: session resumed: subscriptions and queued QoS 1 messages kept
    else twin broker (persistence false)
        B-->>A: new session: retained messages and queued messages are gone
    end
    A->>B: on_connect: SUBSCRIBE again (always, in every client)
    S->>B: on_connect: SUBSCRIBE again
    A->>B: queued result: …/status done (retained)
    B->>S: …/status done
    A->>B: next heartbeat …/state online (retained, within 5 s)
    S->>B: next scheduler/status (retained, within 5 s)
    B->>G: GUI reconnect counter +1, panel fills again
```

Measured ([integration testing](MULTI_AGENT_INTEGRATION_TESTING.md)): with a 2 s outage during a running subtask, all 11 clients were connected again 0.95 s after the broker came back, with and without broker persistence; the job completed, nothing was executed twice, and every robot ended idle.

If an **agent** (not the broker) dies, the broker publishes the agent's last will `{online: false, …}` on its retained `…/state` topic at once, and the scheduler stops sending it work.

When the **broker** is stopped gracefully (`docker compose restart broker`, `systemctl restart mosquitto`), Mosquitto 2.0 also publishes the last wills of the clients it disconnects; whoever is still connected at that instant may receive some of them. Tested with Mosquitto 2.0.18: a subscriber received 2 of 3 agents' wills, and the twin's recorder logged one `online: false` for 2 of its 3 agents during the broker restart. This is expected: each agent's next heartbeat after reconnecting (within 5 s) says `online: true` again. A broker crash sends no wills.

## 4. Useful commands

Watch one robot's tasks and results:
```bash
mosquitto_sub -h 127.0.0.1 -p 1883 -v -t 'sim/robots/robot_01/+/task' -t 'sim/robots/robot_01/+/status'
```

Ask the scheduler for its status now (the answer is a `command_result` event and a fresh `scheduler/status`):
```bash
mosquitto_pub -h 127.0.0.1 -p 1883 -q 1 -t 'sim/scheduler/commands' -m '{"cmd": "status"}'
```

Broker statistics:
```bash
mosquitto_sub -h 127.0.0.1 -p 1883 -v -t '$SYS/broker/clients/connected' -t '$SYS/broker/load/messages/received/1min' -C 2
```

Remove a stale retained message (here: the heartbeat of a robot that no longer exists):
```bash
mosquitto_pub -h 127.0.0.1 -p 1883 -r -n -t 'sim/robots/old_robot/amr/state'
```

Check one agent the way Docker's health check does (exit code 0 = healthy):
```bash
docker compose exec agent-amr python3 -m simulation.tools.healthcheck agent robot_01/amr
```

Measure latency, throughput and reconnection (from the TSA root):
```bash
python3 -m simulation.tools.mqtt_bench --host 127.0.0.1 --port 1883 --observe 20 --expect-agents 3 --restart-cmd "docker compose -f simulation/docker-compose.yml restart broker"
```

KPIs of everything the recorder stored:
```bash
docker compose exec -T recorder python3 -m simulation.tools.report /app/state/fleet.db
```

## 5. Investigating a failed GitHub Actions run

1. Open the repository's **Actions** tab, the failed run, and the failed job; the failing step's log is expanded. Ruff and the compile step mark the exact file and line.
2. Download the run's artifacts (bottom of the run page): JUnit XML reports (`unit.xml`, `integration.xml`), `mqtt-measurements.jsonl`, and for the Simulation workflow `mqtt_bench.json`, `kpis.txt`, `compose-ps.txt`, `compose.log`.
3. Reproduce locally with the same command as the step ([CI/CD testing guide § 2](CI_CD_TESTING_GUIDE.md#2-running-the-checks-locally)).
4. Re-run only the failed jobs from the run page once the cause is understood; a flaky pass is not a fix.
5. From a terminal: `gh run list --workflow CI`, `gh run view <id> --log-failed`, `gh run download <id>`.
