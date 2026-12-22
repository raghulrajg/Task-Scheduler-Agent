# 9.2 Workflow diagrams

Workflows show what a person or the cell does, step by step, and where the decisions are. They complement the [sequence diagrams](Sequence_Diagrams.md), which show the messages, and the [state machines](State_Machine_Diagrams.md), which show the states.

Two workflows are drawn in other chapters and only linked here:

| Workflow | Where |
|---|---|
| How one job is decomposed into subtasks (navigate, pick, approach, load, QC, unload, route) | [AG02 Task Scheduler](../03_Agent_Documentation/Individual_Agent_Manuals/AG02_Task_Scheduler.md) |
| Commissioning phases 0–9 | [Physical device integration](../06_Hardware_Integration/Physical_Device_Integration.md#commissioning-phases) |

## 1. Operator workflow: from a request to a sorted part

`IMPLEMENTED` `TESTED-SIM` for orchestrator A (Reasoning Agent + Task Scheduler). On the physical cell this workflow is `NEEDS-HW-VALIDATION`.

```mermaid
flowchart TD
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    A["Operator states the job<br/>GUI prompt, fleetctl prompt,<br/>or the mobile app"]:::impl --> B{"Structured job<br/>or natural language?"}
    B -->|"natural language"| C["Reasoning agent asks the LLM<br/>and validates against site.json"]:::impl
    B -->|"structured (Submit job, fleetctl)"| F
    C --> D{"Valid instruction?"}
    D -->|"no"| D1["Feedback: not understood or invalid<br/>operator rephrases"]:::partial
    D -->|"yes"| E{"REQUIRE_CONFIRMATION?"}
    E -->|"1 (Compose default)"| E1{"Operator confirms<br/>within 300 s?"}
    E1 -->|"Reject or timeout"| E2["Discarded, nothing moves"]:::partial
    E1 -->|"Confirm"| F
    E -->|"0"| F["Scheduler validates again,<br/>decomposes the job"]:::impl
    F --> G{"Robot with capability, zone,<br/>coordinates and health?"}
    G -->|"no"| G1["Step queued until one frees up<br/>Jobs: waiting"]:::partial
    G1 --> G
    G -->|"yes"| H["Carrier fetches the part<br/>navigate + pick at the source"]:::hw
    H --> I["Carrier places the part on the QC belt"]:::hw
    I --> J["Opta runs the belt, SC3000 inspects,<br/>QC agent matches the verdict"]:::hw
    J --> K{"result.pass?"}
    K -->|"true"| L["Carrier picks at the exit,<br/>places at success_dest"]:::hw
    K -->|"false"| M["Carrier picks at the exit,<br/>places at fail_dest"]:::hw
    L --> N["task_completed (branch success)"]:::impl
    M --> O["task_completed (branch fail)"]:::impl
    H & I & J & L & M -. "failure after retries" .-> X["Robot or station in error,<br/>see recovery workflow"]:::partial
```

*Figure: Operator workflow. Blue boxes are physical actions (in the twin they are emulated). A part that fails QC is a **completed** job with branch `fail`; a **failed** job means the cell needs a person. Sources: [reasoning_agent.py](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L165-L182), [scheduler.py `_try_dispatch`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L301-L351), [`_on_done`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L406-L443), [task_decomposer.py L61](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/task_decomposer.py#L61).*

## 2. QC conveyor cycle (physical flow of one part)

`IMPLEMENTED` `NEEDS-HW-VALIDATION`. Verified in the conveyor repository's host simulation and in the digital twin, not on the plant.

```mermaid
flowchart LR
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    subgraph Carrier["Carrier robot (AMR + Nova 2)"]
        C1["approach the belt<br/>(belt reserved for this job)"]:::hw --> C2["place at the entry<br/>Dobot project place_conveyor_entry"]:::hw
        C6["pick at the exit<br/>Dobot project pick_conveyor_exit"]:::hw
    end
    subgraph Belt["Opta + SC3000"]
        O1["S1: part detected,<br/>stable 500 ms, S3 clear"]:::hw --> O2["belt runs to S2"]:::hw --> O3["settle 400 ms,<br/>camera result"]:::hw --> O4["publish verdict<br/>autonomous/product/Transformation"]:::hw --> O5["belt runs to S3,<br/>stops at the exit"]:::hw
    end
    subgraph QC["QC agent qc_01/scanner"]
        Q1["quality_check dispatched<br/>with not_before"]:::impl --> Q2["first unused verdict after not_before,<br/>refuse if ambiguous"]:::impl --> Q3["wait exit_travel_s,<br/>report pass true or false"]:::impl
    end
    C2 --> O1
    O4 --> Q2
    Q3 --> C6
    O5 --> C6
```

*Figure: One part through the QC conveyor. One job uses the belt at a time: the carrier's approach and load steps wait while another job holds the belt or the station is not idle and healthy ([scheduler.py docstring L42–52](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L42-L52), [`_conveyor_blocker`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L381-L393)). Opta timings: [sketch L205–217](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L205-L217).*

## 3. Recovery workflow after a failure

`IMPLEMENTED` (software side). The physical steps (recovering a part, clearing a jam) are the operator's; the commands are those of the code and the READMEs. Recovery after an AMR e-stop was run in the twin as scenario `amr_estop_recovery` (2026-12-18).

```mermaid
flowchart TD
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    S["A job failed or a robot shows error<br/>GUI: robot card reason, Jobs error row, event log"]:::partial --> W{"What is in error?"}
    W -->|"carrier robot"| R1["Make the robot safe on site,<br/>recover the part from the gripper or base"]:::hw
    W -->|"QC station qc_01"| Q1["Remove the part from the belt,<br/>check Opta STATUS shows mqtt_queue=0"]:::hw
    W -->|"Opta in FAULT"| P1["Remove the cause<br/>(jam, sensor, camera link)"]:::hw
    W -->|"AMR e-stop"| E1["Release the e-stop only after<br/>the area is safe"]:::hw
    E1 --> E2["Releasing restarts nothing:<br/>the robot stays in error"]:::impl
    P1 --> P2["RESET on the Opta:<br/>USER button, serial RESET, or I6 button"]:::hw
    P2 --> Q1
    R1 --> X
    Q1 --> X
    E2 --> X
    X["reset_robot for that robot<br/>GUI Reset button or fleetctl reset"]:::impl --> Y{"Accepted?"}
    Y -->|"refused: subtask in flight,<br/>carrier of an active task, or belt in use"| Z["Cancel the task or wait<br/>for the robot to confirm the cancel"]:::partial
    Z --> X
    Y -->|"yes: robot_reset event"| OK["Robot idle, queued steps dispatch again"]:::impl
```

*Figure: Recovery. The scheduler never frees a robot that may hold a part; a person decides. Sources: [scheduler.py docstring L27–36](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L27-L36), [`_cmd_reset_robot`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L571-L591), [TSA README L639–652](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L639-L652) and troubleshooting rows [L806–808](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L806-L808), [conveyor README L95–99](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L95-L99).*

## 4. Development and validation pipeline

How a change travels from a developer's machine to the cell. Each gate uses commands that exist in the repositories; the results recorded in this manual are listed in the [command verification log](../output/command_verification.md) and [Testing procedures](../11_Developer_Reference/Testing_Procedures.md).

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef sim fill:#f1e8fb,stroke:#6b3fa0,color:#2e1452
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef proposed fill:#f4f4f4,stroke:#777,stroke-dasharray:5 4,color:#333
    D["Change in a repository"]:::impl --> U["Unit tests<br/>python3 -m pytest<br/>(TSA: 316 passed, 6 skipped)"]:::impl
    U --> O["Offline demo<br/>python3 offline_demo.py -q<br/>(11/11 scenarios)"]:::impl
    O --> T["Digital twin stack<br/>docker compose up --wait,<br/>smoke test, scenarios (7/7)"]:::sim
    T --> H["Commissioning on the cell<br/>phases 4–7, supervised"]:::hw
    H --> P["Production run"]:::hw
    D -.-> CI["Continuous integration for the cell repositories<br/>(not set up)"]:::proposed
```

*Figure: Validation gates. Purple: digital twin. Grey dashed: proposed, not implemented. Only dobot-nova2-vla-control has continuous integration: GitHub Actions runs `pytest -q` on Python 3.12 for every push and pull request ([`.github/workflows/tests.yml`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/.github/workflows/tests.yml)). The other six repositories have none; see [Future development](../11_Developer_Reference/Future_Development.md). The numbers are from the runs of 2026-12-18 (pytest, twin) and 2026-12-21 (offline demo).*

## 5. Updating this manual

The Markdown files are the source of truth. The generated parts are refreshed by scripts in `tools/`.

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef store fill:#fffbe6,stroke:#8a7a00,color:#3d3600
    E["Edit the Markdown<br/>(text and Mermaid)"]:::store --> G["gen_reference.py<br/>function reference,<br/>generated tables"]:::impl
    G --> X["expand_links.py<br/>source-link shorthand<br/>to permalinks"]:::impl
    X --> V["verify_commands.py<br/>re-run the safe commands"]:::impl
    V --> C["check_manual.py<br/>links, line refs,<br/>diagrams, secrets"]:::impl
    C --> B["build_manual.py<br/>HTML and PDF"]:::impl
    B --> OUT["output/<br/>Agentic_IIoT_Robot_Cell_Manual.html<br/>Agentic_IIoT_Robot_Cell_Manual.pdf"]:::store
```

*Figure: Manual update chain. The exact commands are in the [Maintenance guide](../11_Developer_Reference/Maintenance_Guide.md#updating-this-manual).*
