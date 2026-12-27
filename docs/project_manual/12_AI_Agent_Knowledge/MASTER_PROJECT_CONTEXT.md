# 12.1 Master project context

> **Start here.** This page gives an AI coding agent, or a new developer, the whole project on one page, with links to the detailed chapters. Snapshot: **2026-12-21**. Every repository checkout named below was at its remote head on that date. The project's own knowledge base (KB 01–12) was written on 2026-12-18. Where the KB and the code disagree, this page follows the code; the differences are in [Discrepancies](../13_Appendices/Discrepancies.md).

## 1. Purpose

**Problem:** multi-vendor conveyor cells run as isolated islands. There is no plain-language control and no automatic recovery, and each product needs manual reprogramming.

**Goal:** an agentic IIoT control layer. An operator states a need in plain language; a local language model turns it into a validated job; a scheduler assigns the steps to per-device agents for a mobile base, an arm and a conveyor quality station. They all talk over MQTT, with inspection-based routing and automatic recovery.

**Cell:**

- **robot_01**: an ONIX AMR with a Dobot Nova 2 arm on top.
- **qc_01**: a conveyor quality station, an Arduino Opta controlling the belt with a Hikrobot SC3000 camera.

No other robot exists: the sample entries `robot_02…04` and `qc_02` are not real.

## 2. Repositories

| Key | Repository | Checked-out branch @ commit | Role | CI |
|---|---|---|---|---|
| TSA | Task-Scheduler-Agent (public; GitHub default `main` is stale) | `claude/sim-hw-integration` @ `367b762` | reasoning agent, scheduler, robot agents, drivers, launcher, Docker twin, GUI | none |
| CRA | central-reasoning-agent | `main` @ `4b2ae3e` | alternative orchestrator (RL and rules; the LLM brain is on a branch) | none |
| CONV | conveyor_agent | `main` @ `843a0d6` | Opta firmware FW 3.0, camera and MQTT test tools | none |
| AMR | amr-agent | `main` @ `51665d8` | ONIX desktop and CLI tools; alternative AMR scheduler link | none |
| MANIP | manipulator-agent | `main` @ `ca758da` | vision-guided pick (FoundationPose over MQTT, own IK, gripper) | none |
| VLA | dobot-nova2-vla-control | `main` @ `a30bb13` | language-to-pick-and-place controller for the Nova 2, dry-run capable | GitHub Actions |
| APP | robot_scheduler | `main` @ `87a9610` | Flutter operator app: sends prompts only | none |

The branches, pull requests and their states are in [Future development](../11_Developer_Reference/Future_Development.md#2-unmerged-branches-2026-12-21). Two further repositories named in the KB (`5DOF-Manipulator-*`, `PGDT-for-Inverse-Kinematics`) were not available and are not covered.

## 3. Architecture

```mermaid
flowchart LR
    OP["Operator<br/>GUI / fleetctl / app"] -->|"hmi/user_prompt"| B(("MQTT broker<br/>site: EMQX"))
    B --> RA["AG01 Reasoning agent<br/>Ollama, local"]
    RA -->|"scheduler/instructions"| B
    B --> S["AG02 Scheduler"]
    S -->|"robots/id/sub/task"| B
    B --> AMR["AG04 amr agent<br/>onix driver"] --> ONIX["ONIX AMR"]:::hw
    B --> ARM["AG05 arm agent<br/>dobot driver"] --> NOVA["Dobot Nova 2"]:::hw
    OPTA["AG07 Opta + SC3000"]:::hw -->|"autonomous/product/Transformation"| B
    B --> QC["AG06 qc agent<br/>conveyor driver"]
    CRA["AG08 Central Reasoning Agent"]:::partial -.->|"same robot contract"| B
    MAN["AG10 Manipulator / AG11 VLA"]:::partial -.-> NOVA
    TW["AG12 Digital twin"]:::sim -.->|"emulates"| ONIX & NOVA & OPTA
    class OP,B,RA,S,AMR,ARM,QC impl
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef sim fill:#f1e8fb,stroke:#6b3fa0,color:#2e1452
```

*Figure: The cell in one diagram. Orange parts are not connected to the planner path; purple is the simulation. Details: [Overall architecture](../02_System_Architecture/Overall_Architecture.md).*

## 4. Main modules

All modules are in Task-Scheduler-Agent unless noted. The full table is [Module reference](../04_Source_Code_Reference/Module_Reference.md).

| Module | Role |
|---|---|
| `reasoning_agent.py` | Sentence → Ollama `/api/generate` → `validate_instruction` → optional operator confirmation (300 s) → `scheduler/instructions` |
| `scheduler.py`, `scheduler_service.py` | Validate, decompose, allocate (atomic claim), sticky carrier, queue, watchdog, retries and reassignments, conveyor belt lock, persistence (`STATE_VERSION = 2`) |
| `task_decomposer.py` | navigate → pick → navigate (approach) → place (load) → quality_check → pick (unload) → navigate + place on the pass or fail branch |
| `robot_registry.py` | Fleet and heartbeat health: online, ready, no e-stop, heartbeat ≤ 15 s, battery ≥ 25 % |
| `robot_agent.py` | One agent per subsystem: duplicate and stale refusal, cancel, interlocks, heartbeat with last will |
| `drivers/onix.py`, `drivers/dobot.py`, `drivers/conveyor.py` | AMR navigation with verified arrival; DobotStudio Pro projects with a result register; the Opta verdict, fail-closed |
| `launch.py`, `tools/fleetctl.py`, `tools/amr_stations.py` | Supervisor and roles; operator console; pose maintenance |
| `simulation/` | Docker twin (ONIX, Dobot, Opta and camera emulators), GUI on 8080, mirror on 8081, mock LLM, recorder and KPI report, 7 fault scenarios, health checks |
| conveyor `opta_deploy_*` | Belt state machine, camera TCP, MQTT output with a 16-message queue |
| CRA `central_agent/` | Goals → jobs; Thompson bandit robot choice; learned timeouts and recovery; SQLite knowledge |

## 5. Rules that must hold

These are listed with their code in [Development guidelines §4](../11_Developer_Reference/Development_Guidelines.md#4-constraints-that-must-be-kept):

- the robot MQTT contract;
- fail-closed QC, exact in-flight matching, sticky carrier, verified arrival, the base-at-zone check;
- TEST/REAL isolation;
- validated LLM output with confirmation available;
- a **local LLM only**;
- software is not the safety system;
- the Opta never stops the belt for a network problem.

## 6. Status in one paragraph

**Works in software and tested in simulation:** the planner path (AG01–AG06) runs end to end in the Docker twin:

- smoke test 2/2;
- the 7 fault and recovery scenarios;
- restarts of the broker, scheduler and twin;
- the full TSA suite, 316 passed / 6 skipped (2026-12-18).

The other repositories' tests pass (2026-12-21), as does the Opta host simulation on the FW 3.1 branch.

**Not done:**

- any run on the real cell;
- three AMR poses, `travel_joints` and the Dobot projects (blockers, owner);
- a CRA job end to end;
- connecting the vision pick (AG10/AG11) to the scheduler;
- a real language model in the twin;
- anything on Windows.

Full picture: [Project status](PROJECT_STATUS.md).

## 7. Information that does not exist

Do not invent any of this:

- hardware datasheets and electrical specifications;
- safety wiring (e-stop chain, arm/base interlock, Opta inputs I4–I6);
- measured belt timing;
- the untaught poses;
- confirmation of the Dobot controller address;
- the Ollama server's GPU;
- any real-plant run log or measured cycle time;
- the conversations before the project's first pull request.

The list with owners is in [Unresolved questions](../13_Appendices/Unresolved_Questions.md).

## 8. Where things are

| Need | Go to |
|---|---|
| Rules for changing code | [AI agent instructions](AI_AGENT_INSTRUCTIONS.md), [Development guidelines](../11_Developer_Reference/Development_Guidelines.md) |
| What each agent can do | [Agent capabilities](AGENT_CAPABILITIES.md) |
| Topics and payloads | [Communication architecture](../02_System_Architecture/Communication_Architecture.md) |
| Every function with its line | [Class and function reference](../04_Source_Code_Reference/Class_and_Function_Reference.md) |
| Commands | [Command reference](../07_Command_Reference/Command_Conventions.md) |
| Decisions and their reasons | [Technical decisions](../13_Appendices/Technical_Decisions.md) |
| In the repositories | TSA `README.md` (the operating manual), `docs/COMMISSIONING.md`, `simulation/README.md`; conveyor `README.md`; CRA `README.md` |
