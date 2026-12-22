# 1.1 Project overview

| Item | Value | Source |
|---|---|---|
| Official title | *IoT-Enabled Multi-Agent Vision-Based Autonomous Manipulation System for Smart Conveyor Automation* | project reports (title chosen 2026-10-23), knowledge base file 01 |
| Context | M.Tech AI & Robotics project | project reports |
| Code | 7 GitHub repositories under `raghulrajg` (see the [baseline](../README.md#baseline-what-was-documented)) | GitHub |
| Snapshot | 2026-12-20 | this manual |

## The problem

Industrial conveyor cells combine machines from different vendors — a PLC-controlled conveyor, a smart camera, robot arms, a mobile robot. They usually run as isolated islands with fixed programs and little hand-shaking, so adding a product or recovering from a fault needs a programmer. This project wraps each machine in a software **agent** that talks over one message bus (MQTT), and lets an operator state a need in plain language.

## What the cell does (as implemented)

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    OP["Operator<br/>web GUI · mobile app · fleetctl"]:::impl -->|"plain-language need"| RA["Reasoning Agent<br/>local LLM (Ollama)"]:::impl
    RA -->|"validated instruction"| SCH["Task Scheduler"]:::impl
    SCH -->|"subtasks over MQTT"| AMR["AMR agent"]:::impl & ARM["Arm agent"]:::impl & QC["QC conveyor agent"]:::impl
    AMR --> ONIX["ONIX mobile base"]:::hw
    ARM --> NOVA["Dobot Nova 2 arm"]:::hw
    QC -.->|"verdicts"| OPTA["Arduino Opta + SC3000 camera + belt"]:::hw
```

*Figure: The production path that exists in code (Task-Scheduler-Agent). Hardware boxes are physical devices.*

A typical job: *"take ABCD from manufacturing 1, check its quality, good parts to packaging, bad parts to waste"*. The robot drives to the source, picks the part, drives to the conveyor, places it at the belt entry; the conveyor carries it to the camera; the camera's OK/NG verdict decides whether the robot takes it from the belt exit to the packaging area or to the waste area. A doubtful verdict never passes a part (fail-closed rule).

## Components

| Component | Repository | Role | Status |
|---|---|---|---|
| Reasoning Agent | Task-Scheduler-Agent | Natural language → validated JSON instruction, optional operator confirmation | `IMPLEMENTED` `TESTED-SIM` |
| Task Scheduler | Task-Scheduler-Agent | Decomposition, atomic allocation, retries, persistence | `IMPLEMENTED` `TESTED-SIM` |
| Robot agents + drivers | Task-Scheduler-Agent | One process per subsystem (AMR, arm, QC) | `IMPLEMENTED` `NEEDS-HW-VALIDATION` |
| Conveyor firmware | conveyor_agent | Belt state machine on the Opta, camera link, MQTT verdicts | `IMPLEMENTED` (compiled, host-simulated) `NEEDS-HW-VALIDATION` |
| Central Reasoning Agent | central-reasoning-agent | Alternative orchestrator with reinforcement learning | `PARTIAL` |
| Digital twin, GUI, recorder, scenarios | Task-Scheduler-Agent `simulation/` | Docker simulation of the whole cell | `IMPLEMENTED` `TESTED-SIM` |
| AMR Agent app | amr-agent | ONIX desktop app/CLI and an alternative AMR agent | `IMPLEMENTED` |
| Manipulator Agent | manipulator-agent | Vision-guided 6D pick on the Nova 2 | `IMPLEMENTED` `NEEDS-HW-VALIDATION`; not connected to the scheduler |
| Nova 2 VLA controller | dobot-nova2-vla-control | Reference-photo pick-and-place with a VLA policy | `IMPLEMENTED` `TESTED-SIM`; no trained policy |
| Operator app | robot_scheduler | Flutter app that sends a prompt | `IMPLEMENTED` `UNTESTED` |

All 17 agents and tools are listed in the [Agent index](../03_Agent_Documentation/Agent_Index.md).

## Where the project stands

| Area | Status (evidence) |
|---|---|
| Software of the production path | Implemented and tested in software and in the digital twin (316 tests, 7/7 fault scenarios, smoke test, 2026-12-18). |
| Deployment on the real cell | **Not done.** Blocked by on-site data: 3 station poses missing, the arm's `travel_joints` is a placeholder, the DobotStudio Pro projects do not exist ([Unresolved questions](../13_Appendices/Unresolved_Questions.md)). |
| Full on-site cycle AMR + Nova 2 + conveyor | Never run (knowledge base file 08, C3). |
| Central Reasoning Agent | Cannot finish a job with the real agents (three protocol gaps, [AG08](../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md)). |
| Vision pick and VLA | Separate programs; not integrated with the scheduler. |

The complete status list is in [Project status](../12_AI_Agent_Knowledge/PROJECT_STATUS.md).
