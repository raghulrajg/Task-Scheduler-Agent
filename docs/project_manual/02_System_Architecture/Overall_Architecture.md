# 2.1 Overall architecture

The cell is controlled by **independent agents that only talk to each other over MQTT** (decision D1). Hardware details are confined to drivers and per-agent JSON files (D3), so the same agent code drives the digital twin and the real devices; only addresses and the run mode change (D15, D19).

## Layers

| Layer | What lives there | Repositories | Status |
|---|---|---|---|
| 1. Operator interfaces | Web GUI (twin and mirror modes), Flutter mobile app, `fleetctl` command line, plain `mosquitto_pub` | TSA `simulation/gui/`, `tools/fleetctl.py`; robot_scheduler | GUI `TESTED-SIM`; app `UNTESTED` |
| 2. Reasoning | Natural language → validated job. Reasoning Agent with a local LLM (orchestrator A) or the Central Reasoning Agent's goal parser (orchestrator B) | TSA `reasoning_agent.py`; CRA `goal_parser.py` | A `TESTED-SIM`; B `PARTIAL` |
| 3. Orchestration | Decompose jobs, allocate robots, dispatch steps, retry, reassign, route QC branches | TSA `scheduler*.py`, `task_decomposer.py`, `allocator.py`, `robot_registry.py`; CRA `brain.py`, `planner.py`, `learning.py` | A `TESTED-SIM`; B `PARTIAL` |
| 4. Subsystem agents | One `robot_agent.py` process per subsystem (D2): `robot_01/amr`, `robot_01/arm`, `qc_01/scanner` | TSA `robot_agent.py`, `agents/*.json` | `IMPLEMENTED` `TESTED-SIM` `NEEDS-HW-VALIDATION` |
| 5. Drivers | ONIX (HTTP + WebSocket), Dobot (TCP 29999), conveyor inspection (MQTT result topic), simulated drivers | TSA `drivers/` | as layer 4 |
| 6. Devices and firmware | ONIX AMR, Dobot Nova 2, Arduino Opta with ATV12 drive, S1–S3 sensors and SC3000 camera | conveyor_agent sketches (Opta) | `PHYSICAL-HW` |
| Infrastructure | MQTT broker (EMQX on the plant, Mosquitto in the twin), Ollama | compose services `broker`, `ollama` | `IMPLEMENTED` |
| Simulation | Digital twin (emulated device interfaces), flight recorder, scenario runner, smoke test | TSA `simulation/` | `TESTED-SIM` |
| Stand-alone arm programs | 6D-pose pick cycle with a vision PC; VLA pick-and-place controller | manipulator-agent; dobot-nova2-vla-control | `IMPLEMENTED`; **not connected** to layers 2–4 |

```mermaid
flowchart TB
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    classDef proposed fill:#f4f4f4,stroke:#777,stroke-dasharray:5 4,color:#333
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef sim fill:#f1e8fb,stroke:#6b3fa0,color:#2e1452
    classDef store fill:#fffbe6,stroke:#8a7a00,color:#3d3600

    subgraph L1["1 · Operator interfaces"]
      GUI["Web GUI<br/>simulation/gui"]:::impl
      APP["Flutter app<br/>robot_scheduler"]:::impl
      CLI["fleetctl / mosquitto_pub"]:::impl
    end
    subgraph L23["2–3 · Reasoning and orchestration (choose one)"]
      RA["A · Reasoning Agent<br/>reasoning_agent.py"]:::impl
      SCH["A · Task Scheduler<br/>scheduler_service.py"]:::impl
      CRA["B · Central Reasoning Agent<br/>central_agent.service"]:::partial
    end
    LLM["Ollama · llama3:8b"]:::impl
    BRK(("MQTT broker<br/>EMQX real · Mosquitto twin")):::impl
    subgraph L45["4–5 · Subsystem agents and drivers"]
      AMRA["robot_01/amr<br/>robot_agent + onix driver"]:::impl
      ARMA["robot_01/arm<br/>robot_agent + dobot driver"]:::impl
      QCA["qc_01/scanner<br/>robot_agent + conveyor_inspection"]:::impl
    end
    subgraph L6["6 · Devices"]
      AMR["ONIX AMR<br/>HTTP 3000 · WS 4000/7000"]:::hw
      ARM["Dobot Nova 2<br/>TCP 29999"]:::hw
      OPTA["Arduino Opta<br/>+ ATV12 + S1–S3"]:::hw
      CAM["SC3000 camera<br/>TCP 8000"]:::hw
    end
    TWIN["Digital twin<br/>emulates the device interfaces"]:::sim
    REC[("Recorder<br/>fleet.db")]:::store
    SA["Manipulator Agent · VLA controller<br/>(stand-alone)"]:::partial

    GUI & APP & CLI -->|hmi/user_prompt| BRK
    BRK --> RA
    RA -->|/api/generate| LLM
    RA -->|scheduler/instructions| BRK
    BRK --> SCH
    SCH -->|robots/id/sub/task| BRK
    BRK -.->|alternative| CRA
    BRK --> AMRA & ARMA & QCA
    AMRA --> AMR
    ARMA --> ARM
    OPTA <-->|Ethernet| CAM
    OPTA -->|autonomous/product/Transformation| BRK
    QCA -.->|reads verdicts via broker| BRK
    AMRA -.->|TEST mode| TWIN
    ARMA -.->|TEST mode| TWIN
    TWIN -.->|emulated Opta verdicts| BRK
    BRK --> REC
    SA -->|TCP 29999| ARM
```

*Figure: Layers of the cell. Solid lines are the REAL-mode paths; dashed lines to the twin are TEST mode. The stand-alone arm programs talk to the arm directly and are not orchestrated.*

## Deployment views

### Real plant (REAL mode)

The roles below are what [`launch.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L1-L30) and the systemd units in `deploy/` start. The knowledge base reports that the whole stack (agents, broker and Llama) was moved to one local machine (decision D21, from the December deck); the code allows either one machine or several.

| Machine role | Started by | Processes | Talks to |
|---|---|---|---|
| Central server | `python3 launch.py server` or `robot-fleet-server.service` ("scheduler + reasoning agent") | `scheduler_service.py`, `reasoning_agent.py` | broker, Ollama |
| Conveyor QC agent (any machine that reaches the broker) | `python3 launch.py agents agents/qc_01_conveyor.json` or `robot-fleet-agent@qc_01_conveyor` | `robot_agent.py` with the `conveyor_inspection` driver | broker only (it reads the Opta's verdict topic) |
| Robot PC | `python3 launch.py robot robot_01` or `robot-fleet-robot@robot_01` | `robot_agent.py` for `robot_01_amr.json` and `robot_01_arm.json` | broker, ONIX controller, Dobot controller |
| Broker | EMQX (not in the repositories) | — | all agents, Opta over Wi-Fi, phone app |
| LLM | Ollama, outside the repositories | `llama3:8b` | reasoning agent |
| Conveyor | Opta firmware (flashed) | state machine, camera client or server, MQTT publish | camera (Ethernet), broker (Wi-Fi) |
| Vision PC (manipulator only) | `python3 foundationpose_mqtt.py …` | RealSense + YOLO + SAM + FoundationPose | broker (`manipulator/*` topics) |

Details: [AG16 Launcher and operator tools](../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md), [Ubuntu deployment](../08_Docker_Deployment/Ubuntu_Deployment.md).

### Digital twin (TEST mode, Docker)

`simulation/docker-compose.yml` runs the same agent code in containers on one private bridge network. Every service is in TEST mode (`RUN_MODE: test`, topics under `sim/`), so it cannot command the real robots even if pointed at the real broker. See [Docker architecture](../08_Docker_Deployment/Docker_Architecture.md).

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    classDef sim fill:#f1e8fb,stroke:#6b3fa0,color:#2e1452
    classDef store fill:#fffbe6,stroke:#8a7a00,color:#3d3600
    subgraph HOST["Host (Ubuntu verified · Windows untested)"]
      subgraph NET["compose network fleet-twin_default"]
        broker(("broker<br/>Mosquitto 1883/1884/9001")):::impl
        twin["twin<br/>3000 4000 7000 29999 30004"]:::sim
        aamr["agent-amr"]:::impl
        aarm["agent-arm"]:::impl
        aqc["agent-qc"]:::impl
        sched["scheduler · planner"]:::impl
        reas["reasoning · planner"]:::impl
        cen["central · central"]:::partial
        oll["ollama · llm<br/>or mock-llm"]:::impl
        gui["gui :8080"]:::impl
        rec["recorder"]:::store
      end
      V1[("scheduler-state")]:::store
      V2[("twin-state")]:::store
      V3[("recorder-data")]:::store
      V4[("ollama")]:::store
      V5[("central-knowledge")]:::store
    end
    aamr -->|HTTP/WS| twin
    aarm -->|TCP 29999| twin
    twin --> broker
    aqc & sched & reas & gui & rec --> broker
    cen -->|port 1884, mount sim/| broker
    reas --> oll
    sched --- V1
    twin --- V2
    rec --- V3
    oll --- V4
    cen --- V5
    USER["Browser 127.0.0.1:8080"] --> gui
```

*Figure: Containers of the digital twin stack and their named volumes. Labels after the dot are Compose profiles; services without one always start.*
