# AG08 — Central Reasoning Agent (CRA)

| Item | Value |
|---|---|
| Kind | Orchestrator: an **alternative** to the pair [Reasoning Agent (AG01)](AG01_Reasoning_Agent.md) + [Task Scheduler (AG02)](AG02_Task_Scheduler.md). Run one orchestrator or the other, never both on the same robots. |
| Repository · files | central-reasoning-agent @ `4b2ae3e` (main) · package `central_agent/` (13 modules, 1,965 lines) + [`train.py`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/train.py) + [`tests/test_agent.py`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py) + [`deploy/central-agent.service`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/deploy/central-agent.service) |
| Entry point | `python3 -m central_agent.service` ([`service.py`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L1-L14)) |
| Runs on | The central server (needs the broker; Ollama is optional). In the twin it is Docker service `central` (profile `central`). |
| Decision method on `main` | **Learning decides, the LLM only reads.** Robot choice: Thompson sampling over per-robot success (Beta prior) and speed. Recovery and conveyor control: tabular Q-learning. The LLM (Ollama, default `llama3:8b`) only fills goal fields; rules come first and are the fallback. |
| Status | `PARTIAL`. Unit tests pass (19, verified here). In the twin it **does not complete a job yet**, because of three known gaps (§ Status). Never run against the physical cell. |

## A. Overview

**Purpose.** One agent that runs the whole cell. A person states a *need* ("make 20 ABCD, rejects to waste_area, urgent"). The agent then plans the work, chooses robots, dispatches and watches every step, recovers from failures, supervises the conveyor line, reports, and learns from every outcome ([brain.py L1–17](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L1-L17), [README L1–12](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/README.md?plain=1#L1-L12)).

**Responsibilities (the eight steps of the brain docstring).**

| # | Step | Module · symbol |
|---|---|---|
| 1 | Understand the need | [`GoalParser.parse`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L52) — commands first, then rules, then the optional LLM |
| 2 | Plan it | [`planner.build_job`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/planner.py#L28) — one *job* per unit; [`goal_order`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/planner.py#L53) — priority and deadline order |
| 3 | Assign robots | [`RobotSkillModel.choose`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L98) — Thompson sampling, Beta(3, 1) prior ([L31](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L31)) |
| 4 | Execute and monitor | [`CentralAgent._assign`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L214) publishes the task; [`_check_timeouts`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L310) uses learned per-robot timeouts ([`RobotSkillModel.timeout`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L88)) |
| 5 | Handle situations | [`RecoveryPolicy.decide`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L131) — Q-learned choice among six recovery actions |
| 6 | Supervise the conveyor | [`ConveyorSupervisor.on_result`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/conveyor.py#L61) — Q-learned line command every 20 results |
| 7 | Keep the human informed | `cra/reports`, and `cra/alerts` only when a person is needed |
| 8 | Learn from every outcome | [`KnowledgeBase`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py) (SQLite), saved every 30 s and on shutdown |

**Transport-agnostic core.** `CentralAgent` receives a `publish(topic, payload)` function and a `clock()` function. The same class runs against MQTT ([`service.py`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py)) and against the built-in discrete-event [`simulator.py`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py), which `train.py` uses for offline training.

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    classDef store fill:#fffbe6,stroke:#8a7a00,color:#3d3600
    classDef ext fill:#e3eefc,stroke:#1c4fa0,color:#0d2a5c
    classDef proposed fill:#f4f4f4,stroke:#777,stroke-dasharray:5 4,color:#333
    H["hmi/user_prompt<br/>(text or {text})"]:::ext --> SVC["service.py<br/>Service._on_message"]:::impl
    ST["robots/+/+/status"]:::ext --> SVC
    CV["autonomous/product/Transformation<br/>(Opta verdicts)"]:::ext --> SVC
    SVC --> B["brain.CentralAgent"]:::partial
    B --> GP["goal_parser.GoalParser<br/>rules + optional Ollama"]:::impl
    B --> PL["planner<br/>build_job · goal_order"]:::impl
    B --> SK["learning.RobotSkillModel<br/>Thompson sampling, timeouts"]:::impl
    B --> RP["situations.RecoveryPolicy<br/>Q-learning, 6 actions"]:::impl
    B --> CS["conveyor.ConveyorSupervisor<br/>Q-learning, 4 actions"]:::impl
    B --> W["world.Fleet<br/>from fleet.json"]:::impl
    B --> KB[("knowledge.db<br/>SQLite")]:::store
    B -->|"robots/&lt;id&gt;/&lt;sub&gt;/task"| R["Robot agents (AG03)"]:::ext
    B -->|"conveyor/command"| NOSUB["no subscriber yet<br/>(Opta sketches only publish)"]:::proposed
    B -->|"cra/reports · cra/alerts · cra/decisions"| OUT["operator / dashboards"]:::ext
```

*Figure: Central Reasoning Agent — internal modules and MQTT boundary (main @ 4b2ae3e).*

**Dependencies.** `paho-mqtt` (1.x or 2.x; [`_make_client`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L32-L41) selects the callback API) and optional `python-dotenv` ([config.py](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/config.py)). Ollama is optional: `LLM_BACKEND=none` disables it, and an unreachable server falls back to rules. No dependency on the Task-Scheduler-Agent code: it re-implements the robot MQTT contract ([config.py L37–39](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/config.py#L37-L39)).

**Relation to other agents.** It **replaces** AG01 and AG02 ([README L9–12](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/README.md?plain=1#L9-L12); stop `reasoning-agent` and `task-scheduler` before enabling it, [README L124–127](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/README.md?plain=1#L124-L127)). It sends work to the same robot agents (AG03–AG06) and reads the same Opta verdicts (AG07), but it does **not** use the scheduler's admission fields (`dispatched_at`, `expires_at`, `not_before`) and does not read heartbeats.

## B. Source mapping

| Element | Purpose |
|---|---|
| [`service.Service`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L44) | Builds the MQTT client, the knowledge base, the fleet and the agent ([L45–57](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L45-L57)); subscribes to three topics at QoS 1 ([L62–66](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L62-L66)); routes messages ([L68–88](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L68-L88)); tick and save loop ([L90–105](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L90-L105)); SIGTERM/SIGINT stop ([L111–116](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L111-L116)) |
| [`CentralAgent.handle_prompt`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L86) | Entry point for any text; replies on `cra/reports` |
| [`CentralAgent.submit_goal`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L101) | Accepts a goal **immediately** (no confirmation step) and releases jobs |
| [`CentralAgent._command`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L118) | `status`, `pause`, `resume`, `cancel`, `robot_ok` |
| [`CentralAgent.on_robot_status`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L144) | Matches a status to the in-flight step; success only if `state == "done"` ([L152](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L152)) |
| [`CentralAgent.on_conveyor_result`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L166) | Feeds a verdict to the supervisor; publishes `conveyor/command` once per window |
| [`CentralAgent.tick`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L178) | Quarantine expiry, timeouts, job release, dispatch, deadlines |
| [`_release_jobs`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L191), [`_dispatch_ready`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L203), [`_assign`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L214) | Planning and dispatch |
| [`_incident`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L322) | Applies the chosen recovery action |
| [`_decide`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L424) / [`_report`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L430) / [`_alert`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L433) | Publish to `cra/decisions` / `cra/reports` / `cra/alerts` |
| [`Step.to_payload`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L84-L95) | The task message sent to robots |
| [`GoalParser._command`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L86), [`_rules`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L105), [`_llm`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L184) | Command patterns; rule extraction; Ollama `/api/generate` call ([L191–197](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L191-L197)) |
| [`RobotSkillModel`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L30), [`QLearner`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L125) | Learning primitives |
| [`RECOVERY_ACTIONS`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L36-L43), [`MAX_ATTEMPTS`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L56), `QUARANTINE_S` 300 s ([L57](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L57)) | Recovery action set and limits |
| [`CONVEYOR_ACTIONS`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/conveyor.py#L25-L26), `WINDOW = 20` ([L37](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/conveyor.py#L37)) | Line-control action set |
| [`world.Fleet`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L43), [`Fleet.from_file`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L52) | Fleet model loaded from `FLEET_PATH`; robot status is internal (idle, claimed, quarantined, needs attention) |
| [`simulator.Simulator`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L48) | Discrete-event fleet with faults, used by `train.py` and the tests |
| [`train.main`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/train.py#L80) | Offline training and before/after evaluation (`--fleet`, `--out`, `--episodes`, `--units`, `--eval-seeds`, `--eval-only`, [L82–87](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/train.py#L82-L87)) |

<!-- BEGIN GENERATED: functions CRA:central_agent/*.py,CRA:train.py -->
#### `central_agent/__init__.py`

1 lines · 0 classes, 0 methods, 0 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/__init__.py) · agents: [AG08](AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested


*No functions or classes (module-level code only).*

#### `central_agent/brain.py`

447 lines · 1 classes, 25 methods, 0 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py) · agents: [AG08](AG08_Central_Reasoning_Agent.md) · status: Partial

> CentralAgent: the single place where decisions are made.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `CentralAgent`** | [46–447](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L46-L447) |  |  |  |  |  |
| `CentralAgent.__init__` | [47–83](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L47-L83) | `(fleet: Fleet, publish: Publish, clock: Callable[[], float], kb: Optional[KnowledgeBase...)` |  |  | `central_agent/knowledge.py:KnowledgeBase`, `central_agent/learning.py:RobotSkillModel`, `central_agent/situations.py:RecoveryPolicy`, `central_agent/conveyor.py:ConveyorSupervisor`, `CentralAgent._load`, `central_agent/goal_parser.py:GoalParser` |  |
| `CentralAgent.handle_prompt` | [86–99](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L86-L99) | `(text: str)` | `str` | Entry point for anything the human says. | `CentralAgent.submit_goal`, `CentralAgent._command`, `CentralAgent._report` |  |
| `CentralAgent.submit_goal` | [101–116](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L101-L116) | `(goal: Goal)` | `str` |  | `CentralAgent._decide`, `CentralAgent._release_jobs`, `CentralAgent._dispatch_ready` |  |
| `CentralAgent._command` | [118–141](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L118-L141) | `(cmd: Dict[str, Any])` | `str` |  | `CentralAgent.status_text`, `CentralAgent._check_goal_end`, `CentralAgent._decide`, `CentralAgent._dispatch_ready` |  |
| `CentralAgent.on_robot_status` | [144–164](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L144-L164) | `(robot_id: str, subsystem: str, payload: Dict[str, Any])` |  |  | `CentralAgent._step_done`, `CentralAgent._incident`, `central_agent/models.py:Incident`, `CentralAgent._release_jobs`, `CentralAgent._dispatch_ready` |  |
| `CentralAgent.on_conveyor_result` | [166–176](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L166-L176) | `(payload: Dict[str, Any])` |  |  | `CentralAgent._decide`, `CentralAgent._alert` | `publish config.CONVEYOR_COMMAND_TOPIC` |
| `CentralAgent.tick` | [178–188](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L178-L188) | `()` |  | Call periodically. | `CentralAgent._decide`, `CentralAgent._check_timeouts`, `CentralAgent._release_jobs`, `CentralAgent._dispatch_ready`, `CentralAgent._check_deadlines` |  |
| `CentralAgent._release_jobs` | [191–201](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L191-L201) | `(now: float)` |  |  | `central_agent/planner.py:goal_order`, `central_agent/planner.py:needs_more_units`, `central_agent/planner.py:build_job`, `CentralAgent._check_goal_end` |  |
| `CentralAgent._dispatch_ready` | [203–212](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L203-L212) | `(now: float)` |  |  | `CentralAgent._assign` |  |
| `CentralAgent._assign` | [214–253](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L214-L253) | `(job: Job, step: Step, now: float)` |  |  | `CentralAgent._decide`, `CentralAgent._why`, `CentralAgent._no_capable_robot` | `publish config.ROBOT_TASK_TOPIC.format(robot_id=robot_id, subsyst...` |
| `CentralAgent._no_capable_robot` | [255–260](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L255-L260) | `(job: Job, step: Step, now: float)` |  |  | `CentralAgent._alert` |  |
| `CentralAgent._step_done` | [263–280](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L263-L280) | `(job: Job, step: Step, payload: Dict[str, Any], now: float)` |  |  | `CentralAgent._finish_job` |  |
| `CentralAgent._finish_job` | [282–292](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L282-L292) | `(job: Job, outcome: str, now: float)` |  |  | `CentralAgent._check_goal_end` |  |
| `CentralAgent._check_goal_end` | [294–308](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L294-L308) | `(goal: Goal, now: float)` |  |  | `CentralAgent._report`, `CentralAgent._alert` |  |
| `CentralAgent._check_timeouts` | [310–319](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L310-L319) | `(now: float)` |  |  | `CentralAgent._incident`, `central_agent/models.py:Incident` |  |
| `CentralAgent._incident` | [322–377](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L322-L377) | `(inc: Incident, job: Job, step: Step, now: float)` |  |  | `CentralAgent._decide`, `CentralAgent._report`, `CentralAgent._finish_job`, `CentralAgent._alert` |  |
| `CentralAgent._check_deadlines` | [379–395](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L379-L395) | `(now: float)` |  |  | `central_agent/planner.py:estimate_finish`, `CentralAgent._alert` |  |
| `CentralAgent.status_text` | [398–409](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L398-L409) | `()` | `str` |  |  |  |
| `CentralAgent.robot_knowledge` | [411–418](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L411-L418) | `()` | `Dict[str, Dict[str, float]]` |  |  |  |
| `CentralAgent._why` | [420–422](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L420-L422) | `(chosen: str, scores: Dict[str, float])` | `str` |  |  |  |
| `CentralAgent._decide` | [424–428](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L424-L428) | `(kind: str, reason: str, **extra)` |  |  |  | `publish config.DECISION_TOPIC` |
| `CentralAgent._report` | [430–431](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L430-L431) | `(kind: str, data: Dict[str, Any])` |  |  |  | `publish config.REPORT_TOPIC` |
| `CentralAgent._alert` | [433–435](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L433-L435) | `(text: str)` |  |  |  | `publish config.ALERT_TOPIC` |
| `CentralAgent._load` | [438–441](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L438-L441) | `()` |  |  |  |  |
| `CentralAgent.save` | [443–447](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L443-L447) | `()` |  |  |  |  |

#### `central_agent/config.py`

60 lines · 0 classes, 0 methods, 1 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/config.py) · agents: [AG08](AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> Deployment settings, read from environment variables (or a .env file).


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `_env` | [18–19](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/config.py#L18-L19) | `(name: str, default: str)` | `str` |  |  |  |

#### `central_agent/conveyor.py`

91 lines · 1 classes, 3 methods, 1 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/conveyor.py) · agents: [AG08](AG08_Central_Reasoning_Agent.md) · status: Partial

> Conveyor supervisor.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `_bucket` | [29–33](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/conveyor.py#L29-L33) | `(rate: float, edges=(0.05, 0.15, 0.3))` | `str` |  |  |  |
| **class `ConveyorSupervisor`** | [36–91](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/conveyor.py#L36-L91) |  |  |  |  |  |
| `ConveyorSupervisor.__init__` | [39–50](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/conveyor.py#L39-L50) | `(rng: Optional[random.Random]=None)` |  |  | `central_agent/learning.py:QLearner` |  |
| `ConveyorSupervisor.state` | [52–59](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/conveyor.py#L52-L59) | `(ng: float, inv: float)` | `str` |  | `_bucket` |  |
| `ConveyorSupervisor.on_result` | [61–91](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/conveyor.py#L61-L91) | `(payload: Dict[str, Any], explore: bool=True)` | `Optional[Dict[str, Any]]` | Feed one camera result. | `ConveyorSupervisor.state` |  |

#### `central_agent/goal_parser.py`

217 lines · 1 classes, 5 methods, 1 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py) · agents: [AG08](AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> Understanding the human's need.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `_norm` | [35–36](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L35-L36) | `(loc: str)` | `str` |  |  |  |
| **class `GoalParser`** | [39–217](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L39-L217) |  |  |  |  |  |
| `GoalParser.__init__` | [40–49](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L40-L49) | `(locations: List[str], defaults: Dict[str, str], use_llm: Optional[bool]=None)` |  |  |  |  |
| `GoalParser.parse` | [52–83](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L52-L83) | `(text: str, now: float)` | `Tuple[str, Any]` | Returns ("goal", Goal) \| ("command", dict) \| ("unclear", question). | `GoalParser._command`, `GoalParser._rules`, `GoalParser._llm`, `central_agent/models.py:Goal` |  |
| `GoalParser._command` | [86–102](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L86-L102) | `(text: str)` | `Optional[Dict[str, Any]]` |  |  |  |
| `GoalParser._rules` | [105–181](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L105-L181) | `(text: str, now: float)` | `Dict[str, Any]` |  | `_norm` |  |
| `GoalParser._llm` | [184–217](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L184-L217) | `(text: str)` | `Optional[Dict[str, Any]]` |  |  |  |

#### `central_agent/knowledge.py`

75 lines · 1 classes, 6 methods, 0 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py) · agents: [AG08](AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> Persistent knowledge base.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `KnowledgeBase`** | [23–75](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py#L23-L75) |  |  |  |  |  |
| `KnowledgeBase.__init__` | [24–35](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py#L24-L35) | `(path: str=':memory:')` |  |  |  |  |
| `KnowledgeBase.load` | [37–42](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py#L37-L42) | `(namespace: str)` | `Optional[Dict[str, Any]]` |  |  |  |
| `KnowledgeBase.save` | [44–51](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py#L44-L51) | `(namespace: str, data: Dict[str, Any])` |  |  |  |  |
| `KnowledgeBase.record` | [53–58](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py#L53-L58) | `(t: float, kind: str, data: Dict[str, Any])` |  |  |  |  |
| `KnowledgeBase.experiences` | [61–70](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py#L61-L70) | `(kind: Optional[str]=None)` | `Iterable[Dict[str, Any]]` |  |  |  |
| `KnowledgeBase.close` | [72–75](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py#L72-L75) | `()` |  |  |  |  |

#### `central_agent/learning.py`

211 lines · 2 classes, 20 methods, 0 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py) · agents: [AG08](AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> Reinforcement-learning components.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `RobotSkillModel`** | [30–122](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L30-L122) |  |  |  |  |  |
| `RobotSkillModel.__init__` | [37–39](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L37-L39) | `(rng: Optional[random.Random]=None)` |  |  |  |  |
| `RobotSkillModel._key` `@staticmethod` | [42–43](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L42-L43) | `(robot_id: str, action: str)` | `str` |  |  |  |
| `RobotSkillModel._get` | [45–49](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L45-L49) | `(robot_id: str, action: str)` | `Dict[str, float]` |  | `RobotSkillModel._key` |  |
| `RobotSkillModel.update` | [52–65](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L52-L65) | `(robot_id: str, action: str, success: bool, duration: Optional[float])` |  |  | `RobotSkillModel._get` |  |
| `RobotSkillModel.success_mean` | [68–72](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L68-L72) | `(robot_id: str, action: str)` | `float` |  | `RobotSkillModel._get` |  |
| `RobotSkillModel.success_sample` | [74–76](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L74-L76) | `(robot_id: str, action: str)` | `float` |  | `RobotSkillModel._get` |  |
| `RobotSkillModel.evidence` | [78–80](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L78-L80) | `(robot_id: str, action: str)` | `float` |  | `RobotSkillModel._get` |  |
| `RobotSkillModel.expected_duration` | [82–86](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L82-L86) | `(robot_id: str, action: str)` | `float` |  | `RobotSkillModel._get` |  |
| `RobotSkillModel.timeout` | [88–96](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L88-L96) | `(robot_id: str, action: str)` | `float` | How long to wait before declaring a step hung. | `RobotSkillModel._get` |  |
| `RobotSkillModel.choose` | [98–114](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L98-L114) | `(candidates: Sequence[str], actions: Sequence[str], explore: bool=True)` | `Tuple[Optional[str], Dict[str, float]]` | Pick the robot with the best (sampled) utility for doing all `actions` in sequence. | `RobotSkillModel.success_sample`, `RobotSkillModel.success_mean`, `RobotSkillModel.expected_duration` |  |
| `RobotSkillModel.to_dict` | [117–118](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L117-L118) | `()` | `Dict` |  |  |  |
| `RobotSkillModel.load_dict` | [120–122](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L120-L122) | `(data: Optional[Dict])` |  |  |  |  |
| **class `QLearner`** | [125–211](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L125-L211) |  |  |  |  |  |
| `QLearner.__init__` | [126–156](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L126-L156) | `(name: str, actions: Iterable[str], rng: Optional[random.Random]=None, gamma: float=0.9...)` |  |  |  |  |
| `QLearner.value` | [158–159](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L158-L159) | `(state: str, action: str)` | `float` |  |  |  |
| `QLearner.visits` | [161–162](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L161-L162) | `(state: str, action: str)` | `int` |  |  |  |
| `QLearner.best` | [164–167](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L164-L167) | `(state: str, allowed: Sequence[str])` | `str` |  | `QLearner.value` |  |
| `QLearner.select` | [169–184](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L169-L184) | `(state: str, allowed: Sequence[str], explore: bool=True)` | `Tuple[str, str]` | Returns (action, reason). | `QLearner.best`, `QLearner.value`, `QLearner.visits` |  |
| `QLearner.update` | [186–202](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L186-L202) | `(state: str, action: str, reward: float, next_state: Optional[str]=None, next_allowed: ...)` |  |  | `QLearner.value` |  |
| `QLearner.to_dict` | [204–205](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L204-L205) | `()` | `Dict` |  |  |  |
| `QLearner.load_dict` | [207–211](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L207-L211) | `(data: Optional[Dict])` |  |  |  |  |

#### `central_agent/models.py`

143 lines · 4 classes, 7 methods, 0 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py) · agents: [AG08](AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> Core data types shared by every part of the agent.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `Goal`** `@dataclass` | [12–54](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L12-L54) |  |  | A need stated by the human. |  |  |
| `Goal.__post_init__` | [35–37](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L35-L37) | `()` |  |  |  |  |
| `Goal.open_units` `@property` | [40–41](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L40-L41) | `()` | `int` |  |  |  |
| `Goal.summary` | [43–54](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L43-L54) | `()` | `Dict[str, Any]` |  |  |  |
| **class `Step`** `@dataclass` | [58–95](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L58-L95) |  |  | One atomic action on one robot subsystem. |  |  |
| `Step.to_payload` | [84–95](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L84-L95) | `()` | `Dict[str, Any]` |  |  |  |
| **class `Job`** `@dataclass` | [99–131](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L99-L131) |  |  | One unit of product carried from source through QC to a destination. |  |  |
| `Job.add` | [116–118](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L116-L118) | `(step: Step)` |  |  |  |  |
| `Job.live_steps` | [120–126](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L120-L126) | `()` | `List[Step]` | Steps on the path that is actually going to run. |  |  |
| `Job.is_complete` | [128–131](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L128-L131) | `()` | `bool` |  | `Job.live_steps` |  |
| **class `Incident`** `@dataclass` | [135–143](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L135-L143) |  |  | Something went wrong; the situation handler decides what to do. |  |  |

#### `central_agent/planner.py`

86 lines · 0 classes, 0 methods, 4 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/planner.py) · agents: [AG08](AG08_Central_Reasoning_Agent.md) · status: Partial

> Planner: turns a Goal into jobs, and decides which goal gets capacity next.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `build_job` | [28–50](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/planner.py#L28-L50) | `(goal: Goal, now: float)` | `Job` |  | `central_agent/models.py:Job`, `central_agent/models.py:Step` |  |
| `goal_order` | [53–59](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/planner.py#L53-L59) | `(goals: List[Goal], now: float)` | `List[Goal]` | Who gets the next free carrier: highest priority first, then the goal whose deadline is closest (earliest-deadline-first), then oldest. |  |  |
| `needs_more_units` | [62–68](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/planner.py#L62-L68) | `(goal: Goal)` | `bool` |  |  |  |
| `estimate_finish` | [71–86](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/planner.py#L71-L86) | `(goal: Goal, skills: RobotSkillModel, carriers: List[str], now: float, qc_pass_rate: fl...)` | `Optional[float]` | Rough completion estimate from learned durations, used to warn the human early when a deadline is at risk. |  |  |

#### `central_agent/service.py`

120 lines · 1 classes, 6 methods, 2 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py) · agents: [AG08](AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> Production entry point: runs the CentralAgent against the real plant over MQTT.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `_make_client` | [32–41](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L32-L41) | `()` |  |  |  |  |
| **class `Service`** | [44–108](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L44-L108) |  |  |  |  |  |
| `Service.__init__` | [45–57](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L45-L57) | `()` |  |  | `_make_client`, `central_agent/knowledge.py:KnowledgeBase`, `central_agent/brain.py:CentralAgent` |  |
| `Service._publish` | [59–60](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L59-L60) | `(topic, payload)` |  |  |  | `publish topic` |
| `Service._on_connect` | [62–66](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L62-L66) | `(client, userdata, flags, rc)` |  |  |  | `subscribe topic` |
| `Service._on_message` | [68–88](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L68-L88) | `(client, userdata, msg)` |  |  |  |  |
| `Service.run_forever` | [90–105](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L90-L105) | `()` |  |  |  |  |
| `Service.stop` | [107–108](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L107-L108) | `(*_)` |  |  |  |  |
| `main` | [111–116](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L111-L116) | `()` |  |  | `Service` |  |

#### `central_agent/simulator.py`

196 lines · 1 classes, 10 methods, 1 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py) · agents: [AG08](AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> Digital-twin simulator.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `Simulator`** | [48–191](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L48-L191) |  |  |  |  |  |
| `Simulator.__init__` | [49–82](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L49-L82) | `(fleet_data: Dict[str, Any], profiles: Optional[Dict[str, Dict[str, Any]]]=None, seed: ...)` |  |  |  |  |
| `Simulator.make_agent` | [85–92](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L85-L92) | `(kb: Optional[KnowledgeBase]=None, explore: bool=True, exploration_cap: Optional[float]...)` | `CentralAgent` |  | `central_agent/brain.py:CentralAgent` |  |
| `Simulator.at` | [94–95](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L94-L95) | `(t: float, fn: Callable[[], None])` |  |  |  |  |
| `Simulator.say_at` | [97–104](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L97-L104) | `(t: float, text: str)` |  | The simulated human states a need at time t. | `Simulator.at` |  |
| `Simulator._on_publish` | [106–120](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L106-L120) | `(topic: str, payload: Dict[str, Any])` |  |  | `Simulator._robot_task`, `Simulator._conveyor_command`, `Simulator.at` |  |
| `Simulator._robot_task` | [123–137](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L123-L137) | `(robot_id: str, subsystem: str, task: Dict[str, Any])` |  |  | `Simulator.at` |  |
| `Simulator._conveyor_step` | [140–160](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L140-L160) | `()` |  |  | `Simulator.at` |  |
| `Simulator._conveyor_command` | [162–170](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L162-L170) | `(cmd: str)` |  |  |  |  |
| `Simulator.run` | [173–187](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L173-L187) | `(until: float, tick_s: float=1.0, stop_when_idle: bool=True)` |  |  | `Simulator.at`, `Simulator._all_goals_finished` |  |
| `Simulator._all_goals_finished` | [189–191](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L189-L191) | `()` | `bool` |  |  |  |
| `load_fleet` | [194–196](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L194-L196) | `(path: str='fleet.json')` | `Dict[str, Any]` |  |  |  |

#### `central_agent/situations.py`

163 lines · 2 classes, 6 methods, 1 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py) · agents: [AG08](AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> Situation handling: what to do when something goes wrong.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `PendingRecovery`** `@dataclass` | [69–73](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L69-L73) |  |  |  |  |  |
| `reliability_bucket` | [76–81](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L76-L81) | `(p: float)` | `str` |  |  |  |
| **class `RecoveryPolicy`** | [84–163](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L84-L163) |  |  |  |  |  |
| `RecoveryPolicy.__init__` | [85–91](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L85-L91) | `(skills: RobotSkillModel, rng=None)` |  |  | `central_agent/learning.py:QLearner` |  |
| `RecoveryPolicy.alternatives_exist` | [93–105](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L93-L105) | `(fleet: Fleet, job: Job, step: Step)` | `bool` |  |  |  |
| `RecoveryPolicy.allowed` | [107–117](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L107-L117) | `(fleet: Fleet, job: Job, step: Step)` | `List[str]` |  | `RecoveryPolicy.alternatives_exist` |  |
| `RecoveryPolicy.encode` | [119–129](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L119-L129) | `(incident: Incident, fleet: Fleet, job: Job, step: Step)` | `str` |  | `RecoveryPolicy.alternatives_exist`, `reliability_bucket` |  |
| `RecoveryPolicy.decide` | [131–152](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L131-L152) | `(incident: Incident, fleet: Fleet, job: Job, step: Step, now: float, explore: bool=True)` |  | Returns (action, state, reason). | `RecoveryPolicy.allowed`, `RecoveryPolicy.encode`, `PendingRecovery`, `RecoveryPolicy.resolve` |  |
| `RecoveryPolicy.resolve` | [154–163](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L154-L163) | `(step_id: str, now: float, reward: Optional[float]=None)` |  | The incident chain for this step is over. |  |  |

#### `central_agent/world.py`

155 lines · 2 classes, 19 methods, 0 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py) · agents: [AG08](AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> World model: what the agent believes about the fleet and the plant right now.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `RobotState`** `@dataclass` | [13–40](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L13-L40) |  |  |  |  |  |
| `RobotState.capabilities` | [24–28](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L24-L28) | `()` | `Set[str]` |  |  |  |
| `RobotState.subsystem_for` | [30–34](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L30-L34) | `(capability: str)` | `Optional[str]` |  |  |  |
| `RobotState.serves_zone` | [36–37](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L36-L37) | `(zone: str)` | `bool` |  |  |  |
| `RobotState.can` | [39–40](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L39-L40) | `(capability: str, zone: str)` | `bool` |  | `RobotState.capabilities`, `RobotState.serves_zone` |  |
| **class `Fleet`** | [43–155](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L43-L155) |  |  |  |  |  |
| `Fleet.__init__` | [46–49](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L46-L49) | `(robots: List[RobotState], locations: List[str], defaults: Dict[str, str])` |  |  |  |  |
| `Fleet.from_file` `@classmethod` | [52–54](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L52-L54) | `(path: str)` | `'Fleet'` |  | `Fleet.from_dict` |  |
| `Fleet.from_dict` `@classmethod` | [57–80](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L57-L80) | `(data: Dict)` | `'Fleet'` |  | `RobotState` |  |
| `Fleet.get` | [82–83](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L82-L83) | `(robot_id: str)` | `Optional[RobotState]` |  |  |  |
| `Fleet.idle_for` | [86–91](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L86-L91) | `(capability: str, zone: str, exclude: Set[str]=frozenset())` | `List[str]` |  |  |  |
| `Fleet.idle_carriers` | [93–101](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L93-L101) | `(zones: List[str], exclude: Set[str]=frozenset())` | `List[str]` |  |  |  |
| `Fleet.any_capable` | [103–108](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L103-L108) | `(capability: str, zone: str, exclude: Set[str]=frozenset())` | `bool` | Is there any robot (busy or not) that could ever do this? |  |  |
| `Fleet.in_service` | [110–111](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L110-L111) | `()` | `int` |  |  |  |
| `Fleet.claim` | [114–117](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L114-L117) | `(robot_id: str, job_id: str)` |  |  |  |  |
| `Fleet.release` | [119–123](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L119-L123) | `(robot_id: str)` |  |  |  |  |
| `Fleet.quarantine` | [125–129](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L125-L129) | `(robot_id: str, until: float)` |  |  |  |  |
| `Fleet.needs_attention` | [131–133](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L131-L133) | `(robot_id: str)` |  |  |  |  |
| `Fleet.restore` | [135–139](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L135-L139) | `(robot_id: str)` |  |  |  |  |
| `Fleet.tick` | [141–149](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L141-L149) | `(now: float)` | `List[str]` | Return quarantined robots whose cooldown just ended. |  |  |
| `Fleet.snapshot` | [151–155](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L151-L155) | `()` | `Dict[str, Dict]` |  |  |  |

#### `train.py`

123 lines · 0 classes, 0 methods, 4 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/train.py) · agents: [AG08](AG08_Central_Reasoning_Agent.md) · status: Tool · implemented

> Offline training in the simulator, then a fair before/after evaluation.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `episode` | [28–53](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/train.py#L28-L53) | `(fleet, kb, seed, units, explore=True, exploration_cap=None)` |  | One shift: a first batch of needs, then small orders arriving over time. | `central_agent/simulator.py:Simulator` |  |
| `evaluate` | [56–69](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/train.py#L56-L69) | `(fleet, trained_kb, seeds, units)` |  | Each evaluation shift starts from the same knowledge (none, or the trained file) in memory, so shifts don't learn from each other and the file is left untouched. | `central_agent/knowledge.py:KnowledgeBase`, `episode` |  |
| `summarise` | [72–77](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/train.py#L72-L77) | `(name, rows)` |  |  |  |  |
| `main` | [80–119](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/train.py#L80-L119) | `()` |  |  | `central_agent/simulator.py:load_fleet`, `central_agent/knowledge.py:KnowledgeBase`, `episode`, `summarise`, `evaluate` |  |
<!-- END GENERATED -->

## C. Execution workflow

1. **Initialisation.** `config` reads the environment (and `.env` if `python-dotenv` is installed). `Service.__init__` opens `knowledge.db`, loads the fleet from `fleet.json`, and creates `CentralAgent` with `exploration_cap = EXPLORATION` (0.05 in production, [config L60](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/config.py#L60)).
2. **Connect.** `run_forever` connects with keepalive 60 s, clean session, and **no last will** ([L91](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L91)). On connect it subscribes `hmi/user_prompt`, `robots/+/+/status` and `autonomous/product/Transformation`.
3. **Input: a prompt.** Plain text or `{"text": "..."}`. The parser tries the command patterns, then the rules; if the LLM is enabled its answer fills the fields the rules did not set explicitly ([goal_parser L52–83](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L52-L83)). No product means the reply is a question.
4. **Planning.** For each goal `g-xxxxxx`, `_release_jobs` creates jobs `<goal>-j<n>` only while free carrier robots exist. Each job has these steps ([planner.build_job](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/planner.py#L28-L50)):

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    S1["1 navigate → source"]:::impl --> S2["2 pick at source<br/>(manipulator)"]:::impl --> S3["3 navigate → QC zone"]:::impl --> S4["4 quality_check<br/>group inspector, releases"]:::partial
    S4 -->|"pass"| NS["nav-success → success_dest"]:::impl --> PS["place-success"]:::impl
    S4 -->|"fail"| NF["nav-fail → fail_dest"]:::impl --> PF["place-fail"]:::impl
```

*Figure: CRA job steps. There is no `place` on the conveyor before step 4 and no `pick` after it (gap 2).*

5. **Dispatch.** `_assign` picks the carrier once per job (sticky) with Thompson sampling over `CARRIER_ACTIONS`, or an inspector for `quality_check`; it records `inflight[subtask_id]` and publishes the payload on `robots/<id>/<subsystem>/task`.
6. **Decisions on results.** Any status with a known `subtask_id` ends the attempt. `done` → next step; anything else (including `accepted`) → `step_failed` incident ([L147–162](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L147-L162)).
7. **Timeouts.** Without history: `max(4 × default, 30 s)` — navigate 80 s, pick and place 32 s, quality_check 30 s. With history: `max(mean + 4σ, 2 × mean, 5 s)` ([learning L88–96](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L88-L96)).
8. **Recovery.** `_incident` applies one of `RETRY_SAME`, `WAIT_RETRY` (back-off `10 s × attempts`), `REASSIGN`, `QUARANTINE_REASSIGN` (300 s), `ROUTE_TO_FAIL`, `ESCALATE` (alert, job aborted, robot needs attention).
9. **Conveyor.** Every 20 verdicts it computes the NG and invalid rates and publishes `{"command": "continue"|"slow_down"|"recalibrate_camera"|"pause_and_alert", "ng_rate", "invalid_rate", "state", "reason"}`.
10. **Shutdown.** SIGTERM or SIGINT sets the stop event; the loop saves the knowledge base, closes it, and disconnects ([L101–105](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L101-L105)). Without a last will, other clients do not learn that it stopped.

```mermaid
sequenceDiagram
    autonumber
    participant H as Operator (hmi/user_prompt)
    participant C as CentralAgent
    participant A as robot_01/amr agent (AG03)
    H->>C: "make 2 ABCD, urgent"
    C-->>H: cra/reports reply (plan) · cra/decisions goal_accepted
    C->>A: robots/robot_01/amr/task {subtask_id "...-1.a1", action navigate}
    A-->>C: status {state "accepted"}
    Note over C: inflight popped, state != "done" → step_failed (gap 1)
    C->>C: RecoveryPolicy.decide → e.g. RETRY_SAME
    C->>A: task {subtask_id "...-1.a2"}
    Note over A: busy with attempt 1 → rejects attempt 2 as "busy"
```

*Figure: Sequence derived from the code for gap 1 (what happens when the CRA drives an unmodified robot agent). The rejection of attempt 2 follows the robot agent's admission order (busy check).*

## D. Communication

| Topic | Direction | QoS / retain | Payload | Source |
|---|---|---|---|---|
| `hmi/user_prompt` | subscribe | 1 | plain text or `{"text": "..."}` | [config L30](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/config.py#L30) |
| `robots/+/+/status` | subscribe | 1 | robot status; read: `subtask_id`, `state`, `error`, and `result.pass` for `quality_check` | [L39](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/config.py#L39) |
| `autonomous/product/Transformation` | subscribe | 1 | Opta verdict (`result`, `valid`, …) | [L42](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/config.py#L42) |
| `robots/<id>/<subsystem>/task` | publish | 1, not retained | `{subtask_id: "<step>.a<n>", task_id, action, target, zone, requires: [cap], require_manipulator, branch, group}` | [models L84–95](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L84-L95) |
| `conveyor/command` | publish | 1 | `{command, ng_rate, invalid_rate, state, reason}` — **no device subscribes** | [conveyor L13–14](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/conveyor.py#L13-L14) |
| `cra/reports` | publish | 1 | `{t, kind, …data}`: replies, plans, goal summaries ([brain L430–431](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L430-L431)) | [L32](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/config.py#L32) |
| `cra/alerts` | publish | 1 | `{t, text}`: human-needed messages | [L33](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/config.py#L33) |
| `cra/decisions` | publish | 1 | `{t, kind, reason, …}`: every decision with its reason ([brain L424–428](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L424-L428)) | [L35](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/config.py#L35) |
| Ollama `POST /api/generate` | HTTP request/response | timeout `LLM_TIMEOUT_S` (30 s) | prompt → JSON fields | [goal_parser L191–197](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L191-L197) |

**Frequency.** `tick()` every `TICK_INTERVAL_S` (0.5 s); save every `SAVE_INTERVAL_S` (30 s). All topics except the robot task and status topics can be renamed by environment variables. The task and status topics are fixed strings, identical to the Task-Scheduler-Agent contract.

**Failure handling.** Exceptions in a message handler are logged and dropped ([L87–88](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L87-L88)). There is no reconnect logic beyond paho's loop, no heartbeat check, and no last will.

## E. Commands

Command tags are explained in [Command conventions](../../07_Command_Reference/Command_Conventions.md).

| Purpose | Command (run in the `central-reasoning-agent` folder) | Tag | Source |
|---|---|---|---|
| Install | `pip install -r requirements.txt` | `FROM-DOCS` | [README L99](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/README.md?plain=1#L99) |
| Configure | `cp .env.example .env` then set the broker (never commit `.env`) | `FROM-DOCS` | README |
| Unit tests (no broker) | `python3 -m pytest -q` → `19 passed` | `VERIFIED` | [README L102](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/README.md?plain=1#L102), run here |
| Training help | `python3 train.py --help` | `VERIFIED` | run here |
| Offline training | `python3 train.py` (150 episodes → `knowledge.db`) | `FROM-DOCS` | [README L103](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/README.md?plain=1#L103) |
| Start (foreground) | `python3 -m central_agent.service` | `FROM-DOCS` `NEEDS-HW` for the real cell | [README L104](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/README.md?plain=1#L104) |
| Stop | Ctrl+C, or SIGTERM to the process (state is saved) | `FROM-DOCS` | [service L114–115](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L114-L115) |
| Run as a service (Ubuntu) | copy `deploy/central-agent.service` to `/etc/systemd/system/`, set `User=` and paths, then `sudo systemctl enable --now central-agent` | `FROM-DOCS` | [README L124–127](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/README.md?plain=1#L124-L127) |
| Restart / logs (systemd) | `sudo systemctl restart central-agent` · `journalctl -u central-agent -f` | `FROM-DOCS` (standard systemd; unit `Restart=on-failure`, `RestartSec=5`) | [unit file](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/deploy/central-agent.service) |
| Run in the twin | `COMPOSE_PROFILES=central,llm ORCHESTRATOR=central docker compose up -d --build` (in `Task-Scheduler-Agent/simulation`, with `../../central-reasoning-agent` next to it) | `FROM-DOCS` | [simulation README L184](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/README.md?plain=1#L184) |
| Send a need | `mosquitto_pub -h $MQTT_BROKER_HOST -t hmi/user_prompt -m "make 20 ABCD, rejects to waste_area, urgent"` | `FROM-DOCS` | [README L114](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/README.md?plain=1#L114) |
| Status | `mosquitto_pub -h $MQTT_BROKER_HOST -t hmi/user_prompt -m "status"` | `FROM-DOCS` | [README L115](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/README.md?plain=1#L115) |
| Watch output | `mosquitto_sub -h $MQTT_BROKER_HOST -t 'cra/#' -v` | `FROM-DOCS` | [README L116](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/README.md?plain=1#L116) |

Add `-u <user> -P <password>` to the `mosquitto_*` commands when the broker requires credentials; never paste real values into shared documents. Operator phrases: a need, `status`, `pause`/`resume` [`all`|`g-xxxxxx`], `cancel all|g-xxxxxx`, `<robot> fixed` ([goal_parser L86–103](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L86-L103)).

## Status, limitations and open points

- `PARTIAL`. The three gaps found by the twin are documented in [simulation README L187–191](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/README.md?plain=1#L187-L191) and confirmed in the code:
  1. **`accepted` is treated as a failed step**: any status pops the in-flight entry and only `done` counts as success ([brain L147–152](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L147-L152)). The robot agent always sends `accepted` first ([robot_agent L236](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L236)). This contradicts the README's claim that the existing robot agents work as-is ([README L135](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/README.md?plain=1#L135) lists only `done`/`failed`).
  2. **No conveyor load/unload steps** in the plan, and the untrained QC timeout (30 s) is shorter than the conveyor driver's 60 s + 8 s exit travel.
  3. **No heartbeat check**: robots come from `fleet.json`; the twin uses `simulation/config/central_fleet.json` with only the robots that exist.
- `conveyor/command` has no subscriber on the Opta (FW 3.0 only publishes). Its commands therefore have no effect.
- **QC verdict defaults to pass.** A `done` status for `quality_check` without `result.pass` counts as a pass (`.get("pass", True)`, [brain L272](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L272)). The TSA scheduler treats a missing verdict as a failure (fail-safe rule). The conveyor driver always sends `pass`, so this matters only for other inspection drivers, but it should be fixed before any real use.
- No confirmation step before a goal starts, unlike the TSA path (`REQUIRE_CONFIRMATION`).
- Logging level is fixed to INFO ([service L112](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L112)); there is no `LOG_LEVEL` variable.
- Branch `claude/project-thread-3cz9ue` (+2 commits, unmerged) adds `llm.py` with an LLM-primary design (Qwen3) and the RL as advisor/fallback. It is **not** documented here as implemented; its tests were not run in this documentation pass. The knowledge base describes that branch (`/api/chat`, 23 tests), which is why it differs from `main` (see [Discrepancies](../../13_Appendices/Discrepancies.md)).
- Learning claims in the README (about 13 % fewer incidents after training) come from the built-in simulator's fault model, not from the real line ([README L89–94](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/README.md?plain=1#L89-L94)).
