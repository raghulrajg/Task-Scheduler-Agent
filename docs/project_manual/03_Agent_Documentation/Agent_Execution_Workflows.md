# 3.3 Agent execution workflows

This page shows how the agents work **together**. Each agent's internal workflow is in section C of its own manual.

## Job execution with orchestrator A (implemented, tested in simulation)

```mermaid
sequenceDiagram
    autonumber
    actor OP as Operator
    participant GUI as AG13 GUI / AG17 app
    participant RA as AG01 Reasoning
    participant LLM as Ollama
    participant SCH as AG02 Scheduler
    participant AMR as AG04 robot_01/amr
    participant ARM as AG05 robot_01/arm
    participant QC as AG06 qc_01/scanner
    participant OPTA as AG07 Opta + camera
    OP->>GUI: "take ABCD from manufacturing_1, check it, …"
    GUI->>RA: hmi/user_prompt {prompt, request_id}
    RA->>LLM: POST /api/generate (system prompt from site.json)
    LLM-->>RA: JSON instruction
    RA->>RA: validate against site.json
    RA-->>GUI: hmi/feedback {ok, instruction, needs_confirmation}
    opt REQUIRE_CONFIRMATION = 1
        OP->>GUI: Confirm
        GUI->>RA: hmi/confirm {request_id, confirm: true}
    end
    RA->>SCH: scheduler/instructions
    SCH->>SCH: decompose → claim robot_01 as carrier
    SCH->>AMR: task navigate source
    AMR-->>SCH: accepted … done (verified arrival)
    SCH->>ARM: task pick (base at_location interlock)
    ARM-->>SCH: done (part on board)
    SCH->>AMR: task navigate quality_station
    AMR-->>SCH: done
    SCH->>ARM: task place, handover = load
    ARM-->>SCH: done (part on the belt)
    SCH->>QC: task quality_check (not_before)
    OPTA-->>QC: autonomous/product/Transformation {result: OK | NG, valid}
    QC-->>SCH: done {pass: true | false}
    SCH->>ARM: task pick, handover = unload (after exit_travel_s)
    ARM-->>SCH: done
    alt pass == true
        SCH->>AMR: navigate success_dest
        SCH->>ARM: place (releases robot)
    else fail, invalid or missing
        SCH->>AMR: navigate fail_dest
        SCH->>ARM: place (releases robot)
    end
    SCH-->>GUI: scheduler/events task_completed · scheduler/status
```

*Figure: One job end to end with orchestrator A. Every task and result travels through the broker (omitted for clarity). Source: reasoning_agent.py, scheduler.py, task_decomposer.py L61, robot_agent.py, drivers/.*

## Job execution with orchestrator B (partial)

The Central Reasoning Agent replaces both the Reasoning Agent and the Task Scheduler. Its job steps and decisions are documented in [AG08](Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md). In the digital twin it **does not complete a job yet**, because the TSA robot agents answer `accepted` first (the CRA counts this as a failure) and because the GUI's prompt payload is not the one the CRA reads.

```mermaid
sequenceDiagram
    autonumber
    participant OP as Operator / app
    participant CRA as AG08 CRA
    participant AG as Subsystem agents
    participant OPTA as Opta
    OP->>CRA: hmi/user_prompt (plain text or {"text"})
    CRA->>CRA: goal_parser (LLM, rule fallback) → goal → plan steps
    CRA->>CRA: RobotSkillModel.choose (Thompson sampling)
    CRA->>AG: robots/id/sub/task {subtask_id "#lt;step#gt;.a#lt;n#gt;", …}
    AG-->>CRA: status accepted
    Note over CRA: brain.py L147–152 treats "accepted" as a failure → recovery
    AG-->>CRA: status done | failed
    OPTA-->>CRA: autonomous/product/Transformation
    Note over CRA: QC verdict read with .get("pass", True): defaults to pass (brain.py L272)
    CRA-->>OP: cra/reports · cra/alerts · cra/decisions
```

*Figure: CRA job path and the two points where it diverges from the TSA contract.*

## Start-up order

### Digital twin (Docker Compose)

Compose starts services in dependency order and, with `docker compose up -d --wait`, returns only when every long-running service with a health check is healthy (header of `simulation/docker-compose.yml`).

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef sim fill:#f1e8fb,stroke:#6b3fa0,color:#2e1452
    B["broker<br/>healthy: mosquitto_sub $SYS"]:::impl --> T["twin<br/>healthy: TCP 29999"]:::sim
    B --> S["scheduler<br/>healthy: scheduler/status fresh"]:::impl
    B --> R["reasoning<br/>healthy: LLM answers"]:::impl
    B --> G["gui<br/>healthy: /api/health"]:::impl
    B --> RC["recorder<br/>healthy: SQLite writable"]:::impl
    B --> C["central (no health check)"]:::impl
    O["ollama<br/>healthy: ollama list"]:::impl --> P["ollama-pull (one shot)"]:::impl
    T --> A1["agent-amr<br/>healthy: heartbeat robot_01/amr"]:::impl
    T --> A2["agent-arm<br/>healthy: heartbeat robot_01/arm"]:::impl
    T --> A3["agent-qc<br/>healthy: heartbeat qc_01/scanner"]:::impl
```

*Figure: Start-up dependencies of the twin stack (`depends_on` with `condition: service_healthy`). The reasoning container does not wait for Ollama; its health check fails until the model answers.*

### Real plant (REAL mode)

1. Broker (EMQX) and Ollama run as their own services (outside the repositories).
2. `robot-fleet-server.service` → `launch.py server` → scheduler + reasoning agent. Units wait for `network-online.target`.
3. `robot-fleet-robot@robot_01` → `launch.py robot robot_01` → AMR and arm agents.
4. `robot-fleet-agent@qc_01_conveyor` → conveyor QC agent.
5. The Opta powers up with the belt and opens the camera link (as TCP client or server, depending on which deploy sketch is flashed); it publishes to the broker when Wi-Fi is available, but the belt never waits for it (D17).
6. Optional check before production: `python3 launch.py check robot_01` (see [AG16](Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md)).

The scheduler does not need the agents to start first: robots without a fresh heartbeat are simply not allocated, and `startup_grace_s` (30 s, `site.json`) gives agents time to report after a scheduler restart.

## Shutdown behaviour

| Agent | On SIGTERM / Ctrl+C | What other agents see |
|---|---|---|
| AG01 Reasoning | stop event, disconnect | jobs awaiting confirmation are lost (memory only) |
| AG02 Scheduler | final retained `scheduler/status` with `"scheduler": "stopped"`, disconnect; state already on disk | GUI shows the scheduler stopped; robots keep their state |
| AG03–06 subsystem agents | cancel the running step, publish `online: false`, disconnect, close the driver | scheduler stops allocating; a crash instead triggers the last will |
| AG08 CRA | save and close `knowledge.db`, disconnect; **no last will** | nothing: other clients do not learn that it stopped |
| AG12 Twin | stop the loop, save the state | agents lose their device connections |
| AG14 Recorder | stop MQTT, let the writer drain the queue (up to 60 s), checkpoint the WAL and close SQLite ([recorder L158–163](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L158-L163), [L268–287](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L268-L287)) | — |
| `launch.py` | stop all children, wait up to 25 s, then kill | as above, per child |
| systemd units | `TimeoutStopSec`: server 30 s, robot and agent 40 s, scanner 20 s | as above |

```mermaid
stateDiagram-v2
    [*] --> Starting: process start
    Starting --> Online: connected, retained state online=true
    Online --> Busy: task accepted
    Busy --> Online: done / failed / cancelled
    Online --> Offline: SIGTERM → state online=false
    Busy --> Cancelling: SIGTERM or cancel
    Cancelling --> Offline: step stopped, state online=false
    Online --> Lost: process or network dies
    Busy --> Lost: process or network dies
    Lost --> Offline: broker publishes last will (online=false)
    Offline --> [*]
```

*Figure: Life cycle of a subsystem agent as seen on its retained `state` topic (robot_agent.py).*
