# 2.4 Data flow

This page follows one job with orchestrator A (Reasoning Agent + Task Scheduler) from the operator's sentence to the part's final place, and lists every place where data is stored.

## From sentence to verdict

| # | Data | Produced by | Carried on | Consumed by | Checked by |
|---|---|---|---|---|---|
| 1 | Operator sentence, e.g. "take ABCD from manufacturing_1, check it, good parts to packaging, bad to waste" | GUI, mobile app, `fleetctl prompt` | `hmi/user_prompt` | Reasoning Agent | — |
| 2 | LLM request: system prompt generated from `site.json`, `format: "json"`, `temperature: 0` | Reasoning Agent | HTTP `/api/generate` | Ollama | — |
| 3 | Instruction `{product, source, quality_check, success_dest, fail_dest}` | LLM | HTTP response | Reasoning Agent | [`validation.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py) against `site.json` (D11) |
| 4 | Feedback, optional confirmation request (5 min time-to-live) | Reasoning Agent | `hmi/feedback` / `hmi/confirm` | GUI | operator |
| 5 | Validated instruction with `request_id` | Reasoning Agent (or GUI job form, `fleetctl submit`) | `scheduler/instructions` | Task Scheduler | re-validated by the scheduler |
| 6 | Task and its subtasks (navigate, pick, place, quality check, branches) | [`task_decomposer.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/task_decomposer.py#L61) | in memory + state file | Task Scheduler | — |
| 7 | Task message per step with `subtask_id`, `attempt`, `expires_at` | Task Scheduler | `robots/<id>/<sub>/task` | subsystem agent | agent: stale, duplicate and busy checks |
| 8 | Device command (navigate, MovJ / project run, wait for verdict) | driver | ONIX HTTP/WS, Dobot TCP 29999, broker | device or twin | verified arrival (D9), interlocks |
| 9 | Part verdict `{result: "OK"/"NG", valid, cycle, …}` | Opta + camera (or twin) | `autonomous/product/Transformation` | conveyor driver | fail-closed rule (D7): only `OK` with `valid` passes |
| 10 | Step result `{state: done, result: {pass: true/false}}` | subsystem agent | `robots/<id>/<sub>/status` | Task Scheduler | match on `(subtask_id, attempt)` (D6) |
| 11 | Branch choice: success or fail destination | Task Scheduler | next task message | carrier robot | `pass == true` only |
| 12 | Events and snapshot | Task Scheduler | `scheduler/events`, `scheduler/status` | GUI, recorder, `fleetctl` | — |

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef store fill:#fffbe6,stroke:#8a7a00,color:#3d3600
    OP["Operator sentence"] -->|hmi/user_prompt| RA["Reasoning Agent"]:::impl
    RA -->|"/api/generate"| LLM["Ollama"]:::impl
    LLM -->|"JSON form"| RA
    RA -->|"validate vs site.json"| V{"valid?"}
    V -->|no| FB["hmi/feedback error"]:::impl
    V -->|"yes (+ confirm if on)"| SI["scheduler/instructions"]:::impl
    SI --> SCH["Task Scheduler<br/>decompose · allocate"]:::impl
    SCH -->|robots/id/sub/task| AG["Subsystem agents"]:::impl
    AG --> DEV["AMR · arm · conveyor"]:::hw
    DEV -->|"OK / NG"| VER["autonomous/product/Transformation"]:::hw
    VER --> AG
    AG -->|robots/id/sub/status| SCH
    SCH -->|"pass == true"| OKD["success_dest"]
    SCH -->|"otherwise"| NGD["fail_dest"]
    SCH --> ST[("state/scheduler_state.json")]:::store
    SCH -->|scheduler/events · status| REC[("recorder fleet.db")]:::store
```

*Figure: Data flow of one job with orchestrator A. With orchestrator B the CRA replaces both the Reasoning Agent and the Task Scheduler.*

The detailed message sequence is in [Sequence diagrams](../09_Graphical_Manual/Sequence_Diagrams.md), and each payload is specified in the agent manuals ([AG01](../03_Agent_Documentation/Individual_Agent_Manuals/AG01_Reasoning_Agent.md), [AG02](../03_Agent_Documentation/Individual_Agent_Manuals/AG02_Task_Scheduler.md), [AG03](../03_Agent_Documentation/Individual_Agent_Manuals/AG03_Robot_Agent_Framework.md), [AG06](../03_Agent_Documentation/Individual_Agent_Manuals/AG06_QC_Conveyor_Agent.md)).

## Configuration data (read at start)

| File | Content | Read by | Reference |
|---|---|---|---|
| `.env` (never commit) | broker address and login, run mode, LLM host and model, confirmation, log level | every TSA program via [`config.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py) | `ENV_FILE` picks another file |
| `site.json` | locations, products, QC stations, timeouts, retries, battery limit | Reasoning Agent (system prompt), validation, scheduler | [`site.json`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/site.json) |
| `robots_metadata.json` | robots, subsystems, capabilities, zones | scheduler registry | [`robots_metadata.json`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robots_metadata.json) |
| `agents/*.json` | one subsystem: robot id, driver type and its settings | `robot_agent.py --config` | [`agents/`](https://github.com/raghulrajg/Task-Scheduler-Agent/tree/367b7622cb903918a2052c739a37d2c150dc50e0/agents) |
| `stations.json` | AMR coordinates of each named location | ONIX driver, `amr_stations.py` | [`stations.json`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.json) |
| `simulation/config/*` | twin layout, simulated fleet, scenarios, CRA fleet | twin, agents in Docker, scenario runner | `simulation/config/` |
| CRA `.env` / `fleet.json` | broker, LLM, fleet description | CRA | [`config.py`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/config.py) |
| `config/cell.yaml` | arm address, locations, strategy, policy path | VLA controller | VLA repository |

## Stored data (written at run time)

| Store | Written by | When | Survives | Reference |
|---|---|---|---|---|
| `state/scheduler_state.json` (REAL) · `state/test_scheduler_state.json` (TEST) | Task Scheduler | after every change (D16) | restart; restores tasks, robot statuses and parts on board | [`config.py` L86–87](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L86-L87) |
| Retained MQTT messages (`state`, terminal `status`, `scheduler/status`) | agents, scheduler | continuously | broker restart only if the broker persists (the twin's Mosquitto has `persistence false`) | `simulation/mosquitto/mosquitto.conf` |
| `twin_state.json` on volume `twin-state` | digital twin | every `TWIN_STATE_SAVE_S` (5 s) | twin restart; never parts in flight (D25) | `TWIN_STATE_PATH` |
| `fleet.db` (SQLite, WAL) on volume `recorder-data` | flight recorder | every message, down-sampled per topic | retention `RECORDER_KEEP_DAYS` 7, `RECORDER_MAX_MB` 500 | [AG14](../03_Agent_Documentation/Individual_Agent_Manuals/AG14_Recorder_and_Report.md) |
| `knowledge.db` (SQLite) on volume `central-knowledge` | CRA | after learning updates | restart (learned skill and recovery models) | [`knowledge.py`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py) |
| `runs/<timestamp>_<object>_to_<location>/` | VLA controller | every `run` | — | VLA `pipeline.py` |
| Container logs | every service | stdout, `json-file` driver rotated at `LOG_MAX_SIZE` × `LOG_MAX_FILE` | until rotated | compose `x-logging` |
| systemd journal | REAL-mode services | stdout of each unit | journal policy | `deploy/systemd/` |
