# 7.6 Debugging commands

Commands for finding out **what the system is doing** without changing it. The only exception is the last section (fault injection), which works on the twin only. Tags are defined in [Command conventions](Command_Conventions.md). Fault-finding by symptom is in chapter 10, [Troubleshooting](../10_Troubleshooting/Common_Errors.md).

## 1. More log output

These programs read `LOG_LEVEL` (default `INFO`). They import `config` first, which loads `.env`, so the variable also works from `.env`:

- [`reasoning_agent.py` L46](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L46)
- [`scheduler_service.py` L37](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L37)
- [`robot_agent.py` L60](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L60)
- [twin L56](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L56)
- [GUI L58](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L58)
- [recorder L291](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L291)

| Where | Command | Tag |
|---|---|---|
| One program, Ubuntu | `LOG_LEVEL=DEBUG python3 scheduler_service.py --test` (any of the programs above) | `FROM-CONFIG` |
| Every program of a deployment | `LOG_LEVEL=DEBUG` in the repository's `.env` (the line is commented out in [`.env.example` L35](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/.env.example#L35)) | `FROM-DOCS` |
| Docker stack | `LOG_LEVEL=DEBUG` in `simulation/.env` ([`.env.example` L65](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/.env.example#L65)), then `docker compose up -d`. Compose passes it to every fleet container ([compose L51](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml#L51)). | `FROM-DOCS` |

Under systemd, do not put a comment on the same line as a value in `.env` (KB known issue 5): systemd reads the comment as part of the value.

## 2. Logs

| What | Command | Tag |
|---|---|---|
| Real-mode central server | `journalctl -u robot-fleet-server -f` | `FROM-DOCS` (TSA README L399) |
| Real-mode robot PC | `journalctl -u robot-fleet-robot@robot_01 -f` | `FROM-DOCS` (COMMISSIONING L292) |
| Real-mode QC agent | `journalctl -u robot-fleet-agent@qc_01_conveyor -f` | `FROM-CONFIG` |
| CRA service | `journalctl -u central-agent -f` | `FROM-CONFIG` |
| Docker stack, all services | `docker compose logs --no-color` | `VERIFIED (2026-12-18)` |
| Docker stack, one service | `docker compose logs -f <service>` | `FROM-CONFIG` |
| Launcher in the foreground | Each child program's lines carry its name as a prefix ([`launch.py` docstring](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L1-L29)). | `FROM-DOCS` |
| Opta | Arduino IDE Serial Monitor at 115200 baud | `FROM-DOCS` `NEEDS-HW` |
| VLA controller | `runs/<…>/` per task; the path is printed at the end of each task | `VERIFIED` (dry run) |

## 3. MQTT traffic

The topic layout is in [Communication architecture](../02_System_Architecture/Communication_Architecture.md). In TEST mode every topic has the prefix `sim/`.

**Docker stack** (anonymous broker, `FROM-CONFIG`): the broker container has the Mosquitto clients.

| Watch | Command |
|---|---|
| Everything | `docker compose exec broker mosquitto_sub -t 'sim/#' -v` |
| Robot heartbeats | `docker compose exec broker mosquitto_sub -t 'sim/robots/+/+/state' -v` |
| Robot task and status traffic | `docker compose exec broker mosquitto_sub -t 'sim/robots/+/+/task' -t 'sim/robots/+/+/status' -v` |
| Scheduler | `docker compose exec broker mosquitto_sub -t 'sim/scheduler/#' -v` |
| Operator and LLM | `docker compose exec broker mosquitto_sub -t 'sim/hmi/#' -v` |
| Opta verdicts | `docker compose exec broker mosquitto_sub -t 'sim/autonomous/product/Transformation' -v` |
| Twin | `docker compose exec broker mosquitto_sub -t 'sim/twin/#' -v` |

**Real plant**:

| Watch | Command | Tag |
|---|---|---|
| Opta verdicts | `mosquitto_sub -h <broker> -u <user> -P <password> -t autonomous/product/Transformation -v` | `FROM-DOCS` (COMMISSIONING L218) `NEEDS-HW` |
| Everything of the fleet | `mosquitto_sub -h <broker> -u <user> -P <password> -t 'robots/#' -t 'scheduler/#' -t 'hmi/#' -t 'autonomous/#' -v` (the same set the recorder takes in REAL mode) | `FROM-CONFIG` (`REAL_MODE_TOPICS`, [recorder L76](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L76)) |
| Scheduler events, formatted | `python3 tools/fleetctl.py watch` | `FROM-DOCS` |
| Fleet and task snapshot | `python3 tools/fleetctl.py status` | `FROM-DOCS` |

The Mosquitto clients come from the Ubuntu package `mosquitto-clients`. Prefer a client that reads the password from a file or prompt over typing it on the command line, where it stays in the shell history.

## 4. Health and readiness

| What | Command | Tag | Healthy means |
|---|---|---|---|
| Every container | `docker compose ps` | `VERIFIED (2026-12-18)` | `running` and `healthy` (`central` has no health check) |
| Why a container is unhealthy | `docker inspect --format '{{(index .State.Health.Log 0).Output}}' fleet-twin-<service>-1` | `VERIFIED (2026-12-18)` | the last check's own explanation, e.g. `healthy: scheduler running, status 3.7 s old` |
| One check by hand | `docker compose exec <service> python3 -m simulation.tools.healthcheck {agent <robot>/<sub> \| scheduler \| llm \| http <url> \| sqlite <file>}` | `FROM-CONFIG` (kinds from `--help`, `VERIFIED`) | exit 0 |
| Real plant, everything | `python3 launch.py check` · with a robot's hardware: `python3 launch.py check robot_01` | `FROM-DOCS` (TSA README L215–217) `NEEDS-HW` | each line OK |
| GUI | `curl -s http://127.0.0.1:8080/api/health` | `FROM-CONFIG` | HTTP 200 |

A robot that is e-stopped or not ready is still a **healthy** container. Health only says that the program is alive and publishing; readiness is the scheduler's business ([healthcheck docstring](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L1-L35)).

## 5. Driver self-checks (real devices, nothing moves)

| Device | Command | Tag |
|---|---|---|
| AMR (ONIX) | `python3 robot_agent.py --config agents/robot_01_amr.json --check` (pose, localization, at_location) | `FROM-DOCS` (COMMISSIONING L123) `NEEDS-HW` |
| Arm (Dobot) | `python3 robot_agent.py --config agents/robot_01_arm.json --check` | `FROM-DOCS` `NEEDS-HW` |
| Arm, raw dashboard | `python3 tools/dobot_console.py --host <controller-ip> "RobotMode()" "GetErrorID()" "GetAngle()"` | `FROM-DOCS` (COMMISSIONING L191) `NEEDS-HW` |
| Stations and poses | `python3 tools/amr_stations.py check` | `VERIFIED` (exit 1 today) |
| Manipulator controller | `python3 dobot_tcp.py --ip <controller-ip>` (in `manipulator-agent`) | `FROM-DOCS` `NEEDS-HW` |
| VLA environment | `python -m nova2_vla check` · with the controller: `check --robot` | `FROM-DOCS` (`--robot`: `NEEDS-HW`) |
| AMR Agent app link | `python amr_agent.py scheduler --stations FILE --check` (in `amr-agent`) | `FROM-DOCS` `NEEDS-HW` |
| Opta | serial `STATUS`, `VERSION`, `PING` | `FROM-DOCS` `NEEDS-HW` |

`dobot_console.py` sends whatever dashboard command it is given. Commands such as `EnableRobot()` or `RunScript()` move the arm, so use only the read-only ones above while debugging.

## 6. Recorded traffic

The recorder stores every message in SQLite: table `messages (id, ts, topic, payload, qos, retain)` and table `meta (key, value)` ([schema L63–75](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L63-L75)). Topics are stored **without** the run mode's prefix; `meta.topic_prefix` says which one it was. `ts` is a Unix time in seconds.

The queries below are `VERIFIED` (2026-12-21) read-only against a recording made in the twin on 2026-12-18. The output is shown as observed. In the stack, prefix each command with `docker compose exec recorder` and use the path `/app/state/fleet.db`.

```bash
# message count per topic
python3 -c "import sqlite3; c=sqlite3.connect('file:state/fleet.db?mode=ro', uri=True); print(*c.execute('SELECT topic, count(*) FROM messages GROUP BY topic ORDER BY 2 DESC LIMIT 5'), sep='\n')"
```

```text
('twin/state', 170)
('robots/robot_01/arm/state', 60)
('twin/events', 57)
('robots/robot_01/amr/state', 53)
('robots/qc_01/scanner/state', 42)
```

```bash
# the last scheduler events, newest first
python3 -c "import sqlite3; c=sqlite3.connect('file:state/fleet.db?mode=ro', uri=True); print(*c.execute(\"SELECT datetime(ts, 'unixepoch'), substr(payload, 1, 90) FROM messages WHERE topic = 'scheduler/events' ORDER BY ts DESC LIMIT 3\"), sep='\n')"
```

```text
('2026-12-18 05:02:47', '{"event": "task_completed", "ts": 1797570167.9263055, "task_id": "97afb861227d", "request_')
('2026-12-18 05:02:42', '{"event": "subtask_dispatched", "ts": 1797570162.658802, "task_id": "97afb861227d", "reque')
('2026-12-18 05:02:34', '{"event": "subtask_dispatched", "ts": 1797570154.6072502, "task_id": "97afb861227d", "requ')
```

```bash
# what the recorder itself counted (run mode, prefix, received / stored / downsampled / dropped)
python3 -c "import sqlite3; c=sqlite3.connect('file:state/fleet.db?mode=ro', uri=True); print(*c.execute('SELECT key, value FROM meta'), sep='\n')"
```

For the KPIs use the report instead of hand-written SQL: `python3 -m simulation.tools.report state/fleet.db` (`--json`, `--since`, `--until`, `--compare`; see [AG14](../03_Agent_Documentation/Individual_Agent_Manuals/AG14_Recorder_and_Report.md)).

## 7. Fault injection (twin only)

The GUI's fault panel and these messages exercise the recovery paths without hardware. The full list of `cmd` values is in [Docker commands](Docker_Commands.md#inspect-the-running-stack). Tag `FROM-CONFIG`.

```bash
docker compose exec broker mosquitto_pub -t sim/twin/control -m '{"cmd": "amr_estop", "on": true}'
docker compose exec broker mosquitto_pub -t sim/twin/control -m '{"cmd": "amr_estop", "on": false}'
docker compose exec broker mosquitto_pub -t sim/twin/control -m '{"cmd": "camera_force", "verdict": "NG"}'
```

Never publish on `twin/control` without the `sim/` prefix on a real broker. No real device subscribes to it, so it would do nothing, but it would confuse anyone reading the traffic.
