# 2.2 Multi-agent architecture

## The agents

Seventeen documented components are grouped below by role. Full details are in the [Agent index](../03_Agent_Documentation/Agent_Index.md).

| Role | Agents |
|---|---|
| Operator front ends | [AG13 Simulation GUI](../03_Agent_Documentation/Individual_Agent_Manuals/AG13_Simulation_GUI.md) · [AG17 Operator mobile app](../03_Agent_Documentation/Individual_Agent_Manuals/AG17_Operator_Mobile_App.md) · [AG16 fleetctl](../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md) |
| Orchestrator A ("planner") | [AG01 Reasoning Agent](../03_Agent_Documentation/Individual_Agent_Manuals/AG01_Reasoning_Agent.md) + [AG02 Task Scheduler](../03_Agent_Documentation/Individual_Agent_Manuals/AG02_Task_Scheduler.md) |
| Orchestrator B ("central") | [AG08 Central Reasoning Agent](../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) |
| Subsystem agents | [AG03 framework](../03_Agent_Documentation/Individual_Agent_Manuals/AG03_Robot_Agent_Framework.md) running [AG04 AMR](../03_Agent_Documentation/Individual_Agent_Manuals/AG04_AMR_Subsystem_Agent.md), [AG05 arm](../03_Agent_Documentation/Individual_Agent_Manuals/AG05_Arm_Subsystem_Agent.md), [AG06 QC conveyor](../03_Agent_Documentation/Individual_Agent_Manuals/AG06_QC_Conveyor_Agent.md); alternative AMR agent [AG09](../03_Agent_Documentation/Individual_Agent_Manuals/AG09_AMR_Agent_App.md) |
| Embedded controller | [AG07 Conveyor Opta firmware](../03_Agent_Documentation/Individual_Agent_Manuals/AG07_Conveyor_Opta_Firmware.md) |
| Stand-alone arm programs | [AG10 Manipulator Agent](../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · [AG11 Nova 2 VLA controller](../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) |
| Simulation and test | [AG12 Digital twin](../03_Agent_Documentation/Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md) · [AG14 Recorder and report](../03_Agent_Documentation/Individual_Agent_Manuals/AG14_Recorder_and_Report.md) · [AG15 Test and health tools](../03_Agent_Documentation/Individual_Agent_Manuals/AG15_Test_and_Health_Tools.md) |

## Two orchestrators, one contract

Both orchestrators speak the same subsystem contract, `robots/<id>/<sub>/task|status|state`, but they are **alternatives**: run exactly one. In the twin, the choice is made with `COMPOSE_PROFILES` (`planner` or `central`) and `ORCHESTRATOR` (which one the GUI talks to), per `simulation/.env.example` L3–10. In the plant, it is the choice of which service is started.

| Aspect | A · Reasoning Agent + Task Scheduler (TSA) | B · Central Reasoning Agent (CRA, main @ `4b2ae3e`) |
|---|---|---|
| Natural language | LLM (`/api/generate`, `llama3:8b`) fills a JSON form; [`validation.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py) checks it against `site.json` | Goal parser: LLM with a rule-based fallback ([`goal_parser.py`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py)) |
| Operator confirmation | Optional, `REQUIRE_CONFIRMATION` (5 min time-to-live) | None |
| Allocation | Deterministic: first idle, healthy, capable robot with the most battery ([`try_claim`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L213-L235)) | Thompson-sampling bandit over success rate and expected duration ([`RobotSkillModel.choose`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L98-L115)) |
| Failure handling | Retry per `site.json` `max_retries`, then reassign (max 2); immediate retry (known issue 13) | Q-learning picks a recovery action from `RECOVERY_ACTIONS`; escalate after 6 attempts; 300 s quarantine |
| QC verdict | Fail-closed (only `pass: true` is OK) | **Defaults to pass** when the field is missing (`brain.py` L272) — a deviation from D7 |
| Status `accepted` | Understood | Treated as a failure (`brain.py` L147–152), so the TSA robot agents do not work with it unchanged |
| State persistence | JSON state file after every change | SQLite `knowledge.db` (learned models) |
| Verified | Simulation: unit tests, Docker twin, scenarios, GUI end to end | 19 unit tests with its own simulator; **not** verified against the TSA agents |

## Task allocation

### Orchestrator A (Task Scheduler)

[`RobotRegistry.try_claim`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L213-L235) searches and claims under one lock (decision D5). A robot is a candidate only if [`_matches`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L196-L210) holds; among candidates the one whose **lowest subsystem battery** is highest wins. Once a task's first carrier subtask has a robot, every later carrier subtask reuses it ([`_try_dispatch`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L313-L330), decision D4).

```mermaid
flowchart TD
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    S["Subtask ready to dispatch<br/>scheduler._try_dispatch"]:::impl --> C{"group = carrier<br/>and task has carrier_robot?"}
    C -->|yes| R1["Reuse that robot (sticky carrier, D4)"]:::impl
    C -->|no| CL["registry.try_claim (one lock, D5)"]:::impl
    CL --> F1{"status idle?"}
    F1 -->|no| X["skip robot"]
    F1 -->|yes| F2{"every subsystem heartbeat:<br/>online, ready, no e-stop,<br/>seen within heartbeat_timeout_s (15 s),<br/>battery ≥ min_battery_percent (25)"}
    F2 -->|no| X
    F2 -->|yes| F3{"base has coordinates for<br/>every location of the job?"}
    F3 -->|no| X
    F3 -->|yes| F4{"has every required capability,<br/>may operate in the zone,<br/>manipulator requirement met?"}
    F4 -->|no| X
    F4 -->|yes| CAND["candidate"]:::impl
    CAND --> PICK["max over candidates of<br/>min(battery of its subsystems)"]:::impl
    PICK --> BUSY["mark busy → publish task"]:::impl
    X --> NONE{"any candidate left?"}
    NONE -->|none| Q["queue subtask; retry on next tick"]:::impl
```

*Figure: How the Task Scheduler chooses a robot (robot_registry.py L107–235, scheduler.py L301–352).*

### Orchestrator B (Central Reasoning Agent)

[`Brain._assign`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L214-L250) asks the fleet model for idle candidates (first excluding robots that already failed this step, then without the exclusion), then `RobotSkillModel.choose` samples a success probability per robot and action and scores `p × SUCCESS_VALUE − expected duration × TIME_COST`. A carrier is chosen once per job for all carrier actions; every decision is published on `cra/decisions` with its reason.

```mermaid
flowchart TD
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    A["Step needs a robot<br/>Brain._assign"]:::partial --> G{"carrier step?"}
    G -->|"yes, none chosen yet"| C1["idle carriers for source, QC, success and fail zones<br/>(excluding failed ones, else all)"]:::partial
    G -->|"yes, already chosen"| C0["job.carrier_robot"]:::partial
    G -->|no, pinned| P["the pinned robot, if idle"]:::partial
    G -->|no| C2["idle robots with the capability in the zone"]:::partial
    C1 & C2 --> TS["Thompson sampling: score = p·SUCCESS_VALUE − duration·TIME_COST<br/>learning.py L98–115"]:::partial
    TS --> CL["fleet.claim → publish robots/id/sub/task"]:::partial
    C0 --> CL
    P --> CL
    TS --> D["cra/decisions {kind, reason, scores}"]:::partial
```

*Figure: How the Central Reasoning Agent chooses a robot. Orange: partial, because the CRA is not verified against the TSA robot agents.*

## Agent interaction rules (both orchestrators)

| Rule | Where it is enforced | Decision |
|---|---|---|
| A subsystem accepts one task at a time; a robot (AMR + arm) has one whole-robot busy lock | [`robot_agent.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py) | D2 |
| Duplicates and late acknowledgements are matched on `(subtask_id, attempt)` | robot agent result cache; scheduler in-flight table | D6 |
| The arm works only when its base reports `at_location` for the target | arm driver interlock via sibling heartbeats | D9 |
| A task delivered after `expires_at` + clock-skew tolerance is refused as stale | robot agent | — |
| One part on the belt at a time; verdict = first unused after `not_before` | conveyor driver + scheduler `_conveyor_blocker` | D8 |
| TEST traffic lives under `sim/`; simulated drivers refuse REAL mode | `config.py` L36–51; drivers | D15 |
