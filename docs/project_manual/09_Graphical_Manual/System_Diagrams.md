# 9.1 System diagrams

This chapter collects the manual's diagrams in one place. Each diagram is written in Mermaid inside the page that explains it, so text and picture are edited together; this page lists them by purpose and adds three overview diagrams that do not belong to any single chapter. The complete list, with links to rendered SVG copies, is generated into the [diagram index](../02_System_Architecture/Architecture_Diagrams/README.md) by `tools/build_manual.py`.

Colour legend (used in every diagram):

| Style | Meaning |
|---|---|
| Green box | Implemented |
| Orange box | Partial: implemented with gaps |
| Grey dashed box | Proposed, not implemented |
| Blue box with a thick border | Physical hardware, or code that drives it and is not validated on the plant |
| Purple box | Simulation (digital twin) |
| Yellow box | Data store |

## Diagrams by purpose

| Purpose | Diagram | Page |
|---|---|---|
| Overall system architecture | Layers of the cell (REAL and TEST paths) | [Overall architecture](../02_System_Architecture/Overall_Architecture.md) |
| | Production path that exists in code | [Project overview](../01_Project_Introduction/Project_Overview.md) |
| | Containers of the digital twin stack | [Overall architecture](../02_System_Architecture/Overall_Architecture.md) |
| Agent communication | MQTT topic tree | [Communication architecture](../02_System_Architecture/Communication_Architecture.md) |
| | Dependencies between agents | [Agent index](../03_Agent_Documentation/Agent_Index.md) |
| Execution sequence | One job end to end, orchestrator A and B | [Agent execution workflows](../03_Agent_Documentation/Agent_Execution_Workflows.md) |
| | Operator job from the GUI, e-stop recovery, cancel | [Sequence diagrams](Sequence_Diagrams.md) |
| Task allocation | How the Task Scheduler chooses a robot; how the CRA chooses a robot | [Multi-agent architecture](../02_System_Architecture/Multi_Agent_Architecture.md) |
| | Decomposed job (subtask chain) | [AG02 Task Scheduler](../03_Agent_Documentation/Individual_Agent_Manuals/AG02_Task_Scheduler.md) |
| Message exchange | Scheduler ↔ subsystem agent | [Agent communication](../03_Agent_Documentation/Agent_Communication.md) |
| | Heartbeat, last will and allocation | [Sequence diagrams](Sequence_Diagrams.md#2-heartbeat-last-will-and-allocation) |
| | Data flow of one job | [Data flow](../02_System_Architecture/Data_Flow.md) |
| Initialisation and shutdown | Start-up order of the Compose stack | [Docker architecture](../08_Docker_Deployment/Docker_Architecture.md) |
| | Start-up dependencies; agent life cycle on the `state` topic | [Agent execution workflows](../03_Agent_Documentation/Agent_Execution_Workflows.md) |
| | Scheduler restart; stopping the stack | [Sequence diagrams](Sequence_Diagrams.md#5-scheduler-restart-with-work-in-flight) |
| | Machine roles and what `launch.py` starts | [AG16 Launcher and operator tools](../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md) |
| State machines | Task, subtask, robot status, robot agent, prompt, GUI card, Opta, CRA, AMR link | [State machine diagrams](State_Machine_Diagrams.md) |
| Workflows | Operator workflow, QC conveyor cycle, recovery, validation pipeline, manual update | [Workflow diagrams](Workflow_Diagrams.md) |
| Simulation | Inside the twin (emulated device interfaces) | [Simulation architecture](../05_Simulation_Manual/Simulation_Architecture.md) |
| Hardware | Physical topology; commissioning order | [Hardware architecture](../06_Hardware_Integration/Hardware_Architecture.md), [Physical device integration](../06_Hardware_Integration/Physical_Device_Integration.md) |

## Repository map

Seven repositories make up the project. The diagram shows what each one contributes and how they connect at run time (solid) or at build and source level (dashed).

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    APP["robot_scheduler<br/>Flutter operator app (AG17)"]:::impl
    subgraph TSA["Task-Scheduler-Agent"]
        RA["reasoning_agent.py (AG01)"]:::impl
        SC["scheduler_service.py (AG02)"]:::impl
        RB["robot_agent.py + drivers/ (AG03–AG06)"]:::impl
        SIM["simulation/: twin, GUI, recorder, tools<br/>(AG12–AG15)"]:::impl
        DEP["launch.py, deploy/, tools/ (AG16)"]:::impl
        AT["amr_tools/ (older copy of amr-agent)"]:::partial
    end
    CRA["central-reasoning-agent<br/>orchestrator B (AG08)"]:::partial
    CONV["conveyor_agent<br/>Opta firmware FW 3.0 (AG07), Python tools"]:::hw
    AMR["amr-agent<br/>AMR Agent app (AG09)"]:::hw
    MAN["manipulator-agent<br/>vision-guided pick (AG10)"]:::hw
    VLA["dobot-nova2-vla-control<br/>VLA controller (AG11)"]:::hw
    APP -->|"hmi/user_prompt"| RA
    APP -->|"hmi/user_prompt"| CRA
    RA -->|"scheduler/instructions"| SC
    SC -->|"robots/id/sub/task"| RB
    CRA -->|"robots/id/sub/task"| RB
    CONV -->|"autonomous/product/Transformation"| RB
    AMR -. "same robots/... contract,<br/>alternative AMR agent" .-> SC
    AMR -. "source copied into" .-> AT
    SIM -. "builds the central container from<br/>CENTRAL_AGENT_DIR" .-> CRA
    VLA -. "git submodule<br/>third_party/manipulator-agent" .-> MAN
```

*Figure: Repository map. AG10 and AG11 talk to the arm directly and are not connected to either orchestrator. Which AMR agent is deployed on site (TSA's `onix` subsystem agent or the amr-agent app) is open question U-AMR-1 in [Unresolved questions](../13_Appendices/Unresolved_Questions.md). Sources: [VLA `.gitmodules`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/.gitmodules), [twin Compose file, central service](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml#L194-L202), [Repository structure](../04_Source_Code_Reference/Repository_Structure.md).*

## Maturity map

Where each part of the system stands. "Tested in simulation" means it ran against the digital twin or a repository's own simulator during this documentation work (2026-12-18 to 2026-12-21); nothing has been recorded as validated on the physical cell.

```mermaid
flowchart TB
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    classDef proposed fill:#f4f4f4,stroke:#777,stroke-dasharray:5 4,color:#333
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef sim fill:#f1e8fb,stroke:#6b3fa0,color:#2e1452
    subgraph T["Implemented and tested in simulation"]
        direction LR
        t1["AG01 Reasoning"]:::impl
        t2["AG02 Scheduler"]:::impl
        t3["AG03 Robot agent runtime"]:::impl
        t4["AG11 VLA dry run"]:::impl
        t5["AG12 Twin"]:::sim
        t6["AG13 GUI (twin mode)"]:::sim
        t7["AG14 Recorder and report"]:::sim
        t8["AG15 Tests and health checks"]:::impl
    end
    subgraph H["Implemented, needs hardware validation"]
        direction LR
        h1["AG04 AMR agent"]:::hw
        h2["AG06 QC conveyor agent"]:::hw
        h3["AG07 Opta firmware"]:::hw
        h4["AG10 Manipulator Agent"]:::hw
        h5["AG09 AMR Agent app"]:::hw
        h6["AG16 real-mode roles"]:::hw
        h7["AG13 GUI (mirror mode)"]:::hw
    end
    subgraph P["Partial, blocked or untested"]
        direction LR
        p1["AG05 Arm agent<br/>blocked: Dobot projects missing"]:::partial
        p2["AG08 CRA<br/>gaps against the TSA contract"]:::partial
        p3["AG17 mobile app<br/>not built or run"]:::partial
    end
    subgraph X["Proposed, not implemented"]
        direction LR
        x1["WP3 hardware link layer,<br/>twin-sync and bridge"]:::proposed
        x2["WP4 real-device adapters<br/>(30004, ONIX 7000, Opta FW 3.1)"]:::proposed
        x3["CI for the cell repositories"]:::proposed
    end
    T ~~~ H ~~~ P ~~~ X
```

*Figure: Maturity of each component. The statuses are those of the [agent index](../03_Agent_Documentation/Agent_Index.md); the proposed items are from the integration plan and the [future development](../11_Developer_Reference/Future_Development.md) page. WP3 and WP4 have not been approved for implementation.*

## How to read a status badge

| Badge | Meaning in this manual |
|---|---|
| `IMPLEMENTED` | The code exists at the documented commit. |
| `TESTED-SIM` | Ran successfully against the digital twin, a simulator or unit tests during this work, with the result recorded. |
| `NEEDS-HW-VALIDATION` | Implemented, but never recorded as run on the physical device. |
| `PARTIAL` | Implemented with known gaps, listed in the component's manual. |
| `PROPOSED` | Planned or recommended; no code. |
| `PHYSICAL-HW` | A physical device, not software. |
| `BLOCKED` | Cannot work until something outside the code is done (named in the manual). |
| `UNTESTED` | Code exists but was not run during this work. |
