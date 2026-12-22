# AG02 — Task Scheduler

| Item | Value |
|---|---|
| Kind | Orchestrator (job decomposition, allocation, dispatch, supervision) |
| Repository · files | Task-Scheduler-Agent · [`scheduler_service.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py) (process) · [`scheduler.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py) (`TaskScheduler`) · [`task_decomposer.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/task_decomposer.py) · [`robot_registry.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py) · [`allocator.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/allocator.py) · [`mqtt_client.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py) · [`validation.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py) |
| Process | one process per broker namespace; client id `task_scheduler_service` (`-test` suffix in TEST mode); a file lock allows a single instance per state file |
| Runs on | central server (REAL) · Docker service `scheduler` (profile `planner`) |
| Talks to | [AG01](AG01_Reasoning_Agent.md) and HMIs (instructions, commands) · every robot subsystem agent ([AG03](AG03_Robot_Agent_Framework.md)–[AG06](AG06_QC_Conveyor_Agent.md)) · GUI / `fleetctl` (events, status) |
| Status | `IMPLEMENTED` `TESTED-SIM`. Covered by unit tests, MQTT integration tests and the Docker twin (smoke 2/2, scenarios 7/7 on 2026-12-18). Never run against the real plant. |

## A. Overview

**Purpose.** The scheduler accepts a validated job, splits it into robot-sized steps, gives each step to a healthy robot and supervises it until the job ends. It is the only component that knows the whole job and where the product physically is.

**Responsibilities.** The scheduler module states seven guarantees, quoted from its docstring ([`scheduler.py` L1–49](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L1-L49)):

1. **Sticky carrier.** The robot that picks a product also places it (`task["carrier_robot"]`).
2. **Atomic claims and a pending queue.** `RobotRegistry.try_claim()` searches and marks a robot busy under one lock. Steps that cannot be placed wait in a FIFO queue, which is retried whenever a robot frees up or a heartbeat changes.
3. **Only trusted, expected acks.** A status message counts only if it matches the exact `(subtask, robot, subsystem, attempt)` in flight. Duplicates, late acks and wrong-robot acks are ignored.
4. **Timeouts.**
   - A robot must accept a step within `accept` (30 s).
   - It must then finish within the action's timeout.
   - `tick()` cancels and fails anything overdue.
5. **Failure handling that respects physics.** Retries go up to `max_retries`. After that:
   - Nothing on board: the task is reassigned to another robot, a bounded number of times.
   - Product possibly on board: the robot goes to `error` and the task fails. A human recovers the product and sends `reset_robot`.
6. **Fail-safe QC.**
   - Only an explicit boolean `result.pass` routes the part.
   - For a conveyor station:
     - only one job uses the belt at a time;
     - the QC step carries `not_before`;
     - a job that ends with its part possibly on the belt puts the station in `error`.
7. **Persistence.** All task and robot state is written to disk after every change and restored at start (`STATE_VERSION = 2`).

> The scheduler is **not a safety system**. E-stops, safety scanners, speed limits and arm/base interlocks must be enforced by the controllers ([L48–49](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L48-L49)).

**Internal architecture**

```mermaid
flowchart TB
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef store fill:#fffbe6,stroke:#8a7a00,color:#3d3600
    classDef ext fill:#e3eefc,stroke:#1c4fa0,color:#0d2a5c
    SVC["scheduler_service.main<br/>1 s loop: tick + status every 5 s"]:::impl
    MC["SchedulerMQTTClient<br/>(mqtt_client.py)"]:::impl
    TS["TaskScheduler<br/>(scheduler.py)"]:::impl
    VAL["validate_instruction"]:::impl
    DEC["decompose<br/>(task_decomposer.py)"]:::impl
    REG["RobotRegistry<br/>try_claim / health"]:::impl
    ALLOC["TaskAllocator"]:::impl
    ST[("state/scheduler_state.json<br/>atomic write + file lock")]:::store
    SITE[("site.json")]:::store
    META[("robots_metadata.json")]:::store
    BRK["MQTT broker"]:::ext
    BRK <--> MC
    MC -->|"on_instruction / on_command"| SVC
    MC -->|"on_status / on_state"| TS
    SVC --> TS
    TS --> VAL --> DEC
    TS --> REG
    TS --> ALLOC
    TS <--> ST
    SITE --> TS
    META --> REG
    TS -->|"publish_task / publish_cancel / publish_event"| MC
```

*Figure: Scheduler process structure.*

**Dependencies.** The scheduler needs Python with `paho-mqtt>=2.0,<3` and `python-dotenv`, plus a broker. It reads three files:

- `site.json`: locations, timeouts, retries, conveyor link and health limits;
- `robots_metadata.json`: robots, subsystems, capabilities and zones;
- its state file.

It needs no LLM.

## B. Source mapping

| File | Main elements |
|---|---|
| [`scheduler_service.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py) | `STATUS_PERIOD_S = 5.0` ([L41](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L41)) · [`acquire_single_instance_lock`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L44) (fcntl on Linux, msvcrt on Windows) · [`main`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L63) (wiring, 1 s watchdog loop, final retained `"scheduler":"stopped"` status) |
| [`scheduler.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py) | [`TaskScheduler`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L81): [`submit_instruction`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L119), [`on_robot_status`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L154), [`on_robot_heartbeat`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L199), [`handle_command`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L208), [`tick`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L229), [`snapshot`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L273), [`_try_dispatch`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L301), [`_on_done`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L406), [`_on_failure`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L445), [`_save_state`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L643) / [`_load_state`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L661) |
| [`task_decomposer.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/task_decomposer.py) | [`decompose_pick_qc_route`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/task_decomposer.py#L61) (subtask chain, conveyor handover), [`decompose`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/task_decomposer.py#L135) |
| [`robot_registry.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py) | [`Robot.health_problem`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L107) (offline, stale, e-stop, not ready, low battery), [`RobotRegistry.try_claim`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L213) (atomic; highest battery wins), [`update_health`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L250), [`reachable_locations`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L178) |
| [`allocator.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/allocator.py) | [`TaskAllocator.allocate`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/allocator.py#L23) |
| [`mqtt_client.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py) | [`SchedulerMQTTClient`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L31): subscriptions in [`_on_connect`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L56), routing in [`_on_message`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L73), [`publish_task`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L94), [`publish_cancel`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L100), [`publish_event`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L106), [`publish_fleet_status`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L109) |

**Key functions (hand-written explanation)**

| Function | Purpose | Inputs → output | Internal processing | Calls / peers |
|---|---|---|---|---|
| `submit_instruction` | Start a job | instruction dict → `task_id` or `InstructionError` | Validates again, this time with QC zones and the locations some base has coordinates for. Then it decomposes the job, stores the task, emits `task_accepted`, dispatches the root step and persists. | `validate_instruction`, `decompose`, `_dispatch_roots`, `_commit` |
| `on_robot_status` | Apply an agent ack | robot id, subsystem, payload | Ignores the ack unless it matches the in-flight `(subtask, robot, subsystem, attempt)`. `accepted` starts the action deadline. `done` goes to `_on_done` and `failed` to `_on_failure`. | registry, events |
| `on_robot_heartbeat` | Track health | heartbeat payload | Updates `SubsystemHealth`, then drains the pending queue, because a robot may have become allocatable. | `RobotRegistry.update_health` |
| `_try_dispatch` | Allocate and send a step | subtask | Carrier steps reuse `carrier_robot`. Conveyor steps target `station` and respect the belt claim. Other steps call `try_claim` (capability, zone, coordinates, health, battery). If no robot is available the step is queued. Sends the task with `expires_at = now + accept timeout` and, for QC on a belt, `not_before`. | `try_claim`, `publish_task` |
| `_on_done` | Advance the job | finished step | A QC step sets the branch from `result.pass`; only `True` means success. The scheduler then releases robots (`releases_robot`), dispatches the next step(s) of the branch and completes the task after the final place. | `_task_complete` |
| `_on_failure` | Recover or escalate | failed step, reason | Retries with a new attempt number up to `max_retries`. After that it reassigns (the carrier failed before the pick, at most `max_task_reassignments` = 2 times) or fails the task and puts the robot(s) in `error`. | `_fail_task` |
| `tick` | Watchdog | — | Cancels overdue steps (no `accepted` within 30 s, or an action timeout) and treats them as failures. It then drains the queue, prunes finished tasks (`finished_task_retention` 200) and persists. | `publish_cancel`, `_on_failure` |
| `handle_command` | Operator commands | `{"cmd": ...}` | Handles `cancel_task`, `reset_robot`, `set_maintenance` and `status`; anything else returns `ok:false`. | `_cmd_*` |

**Complete function tables (generated)**

<!-- BEGIN GENERATED: functions TSA:scheduler_service.py,TSA:scheduler.py,TSA:task_decomposer.py,TSA:robot_registry.py,TSA:allocator.py,TSA:mqtt_client.py -->
#### `scheduler_service.py`

140 lines · 0 classes, 0 methods, 2 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py) · agents: [AG02](AG02_Task_Scheduler.md) · status: Implemented · tested in simulation

> Production entry point for the scheduler. MQTT is the only transport.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `acquire_single_instance_lock` | [44–60](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L44-L60) | `(state_path: str)` |  | Exclusive lock file so two schedulers can't run from the same state directory. |  |  |
| `main` | [63–136](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L63-L136) | `()` |  |  | `config.py:describe_mode`, `acquire_single_instance_lock`, `robot_registry.py:RobotRegistry`, `mqtt_client.py:SchedulerMQTTClient`, `scheduler.py:TaskScheduler`, `config.py:topic` |  |

#### `scheduler.py`

688 lines · 1 classes, 32 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py) · agents: [AG02](AG02_Task_Scheduler.md) · status: Implemented · tested in simulation

> The task planning and scheduling agent.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `TaskScheduler`** | [81–688](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L81-L688) |  |  |  |  |  |
| `TaskScheduler.__init__` | [82–114](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L82-L114) | `(registry: RobotRegistry, mqtt_client, site: SiteConfig, state_path: Optional[str]=None...)` |  |  | `allocator.py:TaskAllocator`, `TaskScheduler._load_state` |  |
| `TaskScheduler.submit_instruction` | [119–152](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L119-L152) | `(instruction: Any)` | `str` | Validate, decompose and start a task. | `validation.py:validate_instruction`, `task_decomposer.py:decompose`, `TaskScheduler._event`, `TaskScheduler._dispatch_roots`, `TaskScheduler._commit` |  |
| `TaskScheduler.on_robot_status` | [154–197](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L154-L197) | `(robot_id: str, subsystem: str, payload: Any)` |  |  | `TaskScheduler._commit`, `TaskScheduler._release_after_inactive`, `TaskScheduler._on_done`, `TaskScheduler._on_failure`, `TaskScheduler._drain_pending` |  |
| `TaskScheduler.on_robot_heartbeat` | [199–206](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L199-L206) | `(robot_id: str, subsystem: str, payload: Any)` |  |  | `TaskScheduler._drain_pending`, `TaskScheduler._commit` |  |
| `TaskScheduler.handle_command` | [208–227](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L208-L227) | `(cmd: Any)` | `Dict[str, Any]` | Operator commands (from scheduler/commands). | `TaskScheduler._cmd_cancel_task`, `TaskScheduler._cmd_reset_robot`, `TaskScheduler._cmd_set_maintenance`, `TaskScheduler.snapshot`, `TaskScheduler._drain_pending`, `TaskScheduler._commit` |  |
| `TaskScheduler.tick` | [229–252](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L229-L252) | `(now: Optional[float]=None)` |  | Watchdog. | `TaskScheduler._release_after_inactive`, `TaskScheduler._on_failure`, `TaskScheduler._drain_pending`, `TaskScheduler._prune`, `TaskScheduler._commit` |  |
| `TaskScheduler.task_state` | [255–258](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L255-L258) | `(task_id: str)` | `Optional[str]` |  |  |  |
| `TaskScheduler.get_task` | [260–263](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L260-L263) | `(task_id: str)` | `Optional[Dict[str, Any]]` |  |  |  |
| `TaskScheduler.pending` | [265–267](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L265-L267) | `()` | `List[Tuple[str, str]]` |  |  |  |
| `TaskScheduler.in_flight` | [269–271](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L269-L271) | `()` | `Dict[str, Dict[str, Any]]` |  |  |  |
| `TaskScheduler.snapshot` | [273–290](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L273-L290) | `()` | `Dict[str, Any]` |  |  |  |
| `TaskScheduler._dispatch_roots` | [295–299](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L295-L299) | `(task_id: str)` |  | Internals (self._lock held) | `TaskScheduler._try_dispatch` |  |
| `TaskScheduler._try_dispatch` | [301–351](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L301-L351) | `(task_id: str, sid: str, from_queue: bool=False)` | `bool` |  | `TaskScheduler._conveyor_blocker`, `TaskScheduler._queue`, `TaskScheduler._fail_task`, `TaskScheduler._event` |  |
| `TaskScheduler._queue` | [353–358](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L353-L358) | `(task_id: str, sid: str, sub, from_queue: bool, reason: str)` |  |  | `TaskScheduler._event` |  |
| `TaskScheduler._belt_station` | [360–370](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L360-L370) | `(task, since=('load',))` | `Optional[str]` | The conveyor QC station of this task, if one of its `since` steps has been dispatched and its unload pick is not done yet. |  |  |
| `TaskScheduler._part_on_belt` | [372–375](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L372-L375) | `(task)` | `Optional[str]` | The conveyor QC station whose belt may hold this task's part: from the moment the load step was dispatched until the unload pick is done. | `TaskScheduler._belt_station` |  |
| `TaskScheduler._belt_claimed` | [377–379](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L377-L379) | `(task)` | `Optional[str]` | The conveyor this task is using: from its drive there until the unload pick is done. | `TaskScheduler._belt_station` |  |
| `TaskScheduler._conveyor_blocker` | [381–393](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L381-L393) | `(task, sub)` | `Optional[str]` | Why this approach/load step may not go to the belt now, or None. | `TaskScheduler._belt_claimed` |  |
| `TaskScheduler._drain_pending` | [395–404](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L395-L404) | `()` |  |  | `TaskScheduler._try_dispatch` |  |
| `TaskScheduler._on_done` | [406–443](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L406-L443) | `(task, sub, robot_id: str, payload: Dict[str, Any])` |  |  | `TaskScheduler._on_failure`, `TaskScheduler._event`, `TaskScheduler._try_dispatch`, `TaskScheduler._task_complete` |  |
| `TaskScheduler._on_failure` | [445–498](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L445-L498) | `(task, sub, robot_id: str, reason: str)` |  |  | `TaskScheduler._event`, `TaskScheduler._try_dispatch`, `TaskScheduler._fail_task`, `TaskScheduler._dispatch_roots` |  |
| `TaskScheduler._fail_task` | [500–518](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L500-L518) | `(task, error: str, state: str='failed')` |  |  | `TaskScheduler._part_on_belt`, `TaskScheduler._event` |  |
| `TaskScheduler._release_after_inactive` | [520–539](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L520-L539) | `(task, sub, robot_id: str, state: str)` |  | A terminal status/timeout arrived for a task that is already failed/cancelled. | `TaskScheduler._part_on_belt` |  |
| `TaskScheduler._task_complete` | [541–546](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L541-L546) | `(task)` | `bool` |  |  |  |
| `TaskScheduler._cmd_cancel_task` | [549–569](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L549-L569) | `(task_id)` | `Dict[str, Any]` |  | `TaskScheduler._part_on_belt`, `TaskScheduler._fail_task` |  |
| `TaskScheduler._cmd_reset_robot` | [571–591](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L571-L591) | `(robot_id)` | `Dict[str, Any]` |  | `TaskScheduler._belt_claimed`, `TaskScheduler._part_on_belt`, `TaskScheduler._event` |  |
| `TaskScheduler._cmd_set_maintenance` | [593–606](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L593-L606) | `(robot_id, on: bool)` | `Dict[str, Any]` |  |  |  |
| `TaskScheduler._event` | [609–617](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L609-L617) | `(event: str, task_id: Optional[str], **fields)` |  |  |  |  |
| `TaskScheduler._prune` | [619–631](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L619-L631) | `(now: float)` |  |  |  |  |
| `TaskScheduler._commit` | [633–641](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L633-L641) | `()` |  |  | `TaskScheduler._save_state` |  |
| `TaskScheduler._save_state` | [643–659](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L643-L659) | `()` |  |  |  |  |
| `TaskScheduler._load_state` | [661–688](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L661-L688) | `()` |  |  |  |  |

#### `task_decomposer.py`

143 lines · 0 classes, 0 methods, 2 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/task_decomposer.py) · agents: [AG02](AG02_Task_Scheduler.md) · status: Implemented · tested in simulation

> Turns the reasoning agent's structured instruction into an ordered list of atomic subtasks. Two new fields versus the first version matter a lot now that robots are mobile-manipulator combos with two subsystems:


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `decompose_pick_qc_route` | [61–132](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/task_decomposer.py#L61-L132) | `(instruction: Dict[str, Any], conveyor: Optional[Dict[str, Any]]=None)` | `List[Dict[str, Any]]` | Handles: { product, source, quality_check, success_dest, fail_dest } Produces: navigate -&gt; pick -&gt; navigate -&gt; quality_check -&gt; (branch) -&gt; navigate -&gt; place With a conveyor at th… |  |  |
| `decompose` | [135–143](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/task_decomposer.py#L135-L143) | `(instruction: Dict[str, Any], site=None)` | `List[Dict[str, Any]]` | Dispatch to the right decomposition strategy based on instruction shape. | `decompose_pick_qc_route` |  |

#### `robot_registry.py`

314 lines · 3 classes, 23 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py) · agents: [AG02](AG02_Task_Scheduler.md) · status: Implemented · tested in simulation

> Fleet metadata plus live health, with atomic claim helpers.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `SubsystemHealth`** `@dataclass` | [45–54](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L45-L54) |  |  |  |  |  |
| **class `Robot`** `@dataclass` | [58–122](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L58-L122) |  |  |  |  |  |
| `Robot.topics` | [68–69](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L68-L69) | `()` | `List[str]` |  |  |  |
| `Robot.has_capability` | [71–72](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L71-L72) | `(capability: str)` | `bool` |  |  |  |
| `Robot.manipulator_matches` | [74–80](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L74-L80) | `(require_manipulator: Optional[bool], capability: str)` | `bool` |  |  |  |
| `Robot.can_operate_in` | [82–85](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L82-L85) | `(zone: Optional[str])` | `bool` |  |  |  |
| `Robot.navigation_topics` | [87–88](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L87-L88) | `()` | `List[str]` |  |  |  |
| `Robot.missing_locations` | [90–98](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L90-L98) | `(needed: Iterable[str])` | `List[str]` | Locations from `needed` that this robot's base has no coordinates for. | `Robot.navigation_topics` |  |
| `Robot.subsystem_for_capability` | [100–105](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L100-L105) | `(capability: str)` | `Optional[str]` | MQTT topic segment of the subsystem providing this capability. |  |  |
| `Robot.health_problem` | [107–122](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L107-L122) | `(now: float, heartbeat_timeout_s: float, min_battery: float)` | `Optional[str]` | None if every subsystem is healthy, else a human-readable reason. | `Robot.topics` |  |
| **class `RobotRegistry`** | [125–314](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L125-L314) |  |  | Thread-safe in-memory registry of robots, backed by a JSON file. |  |  |
| `RobotRegistry.__init__` | [128–138](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L128-L138) | `(metadata_path: str, require_heartbeat: bool=True, heartbeat_timeout_s: float=15.0, min...)` |  |  | `RobotRegistry._load` |  |
| `RobotRegistry._load` | [140–159](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L140-L159) | `()` |  |  | `Robot` |  |
| `RobotRegistry.all` | [162–164](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L162-L164) | `()` | `List[Robot]` |  |  |  |
| `RobotRegistry.get` | [166–168](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L166-L168) | `(robot_id: str)` | `Optional[Robot]` |  |  |  |
| `RobotRegistry.zones_with_capability` | [170–176](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L170-L176) | `(capability: str)` | `List[str]` |  |  |  |
| `RobotRegistry.reachable_locations` | [178–186](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L178-L186) | `()` | `Optional[Set[str]]` | Union of the locations the fleet's bases report coordinates for, or None when no base reports any (then nothing is checked). |  |  |
| `RobotRegistry.is_allocatable` | [188–194](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L188-L194) | `(robot: Robot, now: Optional[float]=None)` | `bool` |  |  |  |
| `RobotRegistry._matches` | [196–210](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L196-L210) | `(robot: Robot, required_capabilities: List[str], zone: Optional[str], require_manipulat...)` | `bool` |  | `RobotRegistry.is_allocatable` |  |
| `RobotRegistry.try_claim` | [213–234](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L213-L234) | `(required_capabilities: List[str], zone: Optional[str]=None, require_manipulator: Optio...)` | `Optional[Robot]` | Atomically find an allocatable, capable robot and mark it busy. | `RobotRegistry._matches` |  |
| `RobotRegistry.set_status` | [237–244](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L237-L244) | `(robot_id: str, status: str, reason: str='')` |  |  |  |  |
| `RobotRegistry.mark_idle` | [246–247](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L246-L247) | `(robot_id: str)` |  |  | `RobotRegistry.set_status` |  |
| `RobotRegistry.update_health` | [250–283](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L250-L283) | `(robot_id: str, topic: str, payload: Dict[str, Any], now: Optional[float]=None)` | `bool` | Apply a heartbeat. | `SubsystemHealth` |  |
| `RobotRegistry.snapshot_statuses` | [286–288](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L286-L288) | `()` | `Dict[str, Dict[str, str]]` |  |  |  |
| `RobotRegistry.restore_statuses` | [290–296](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L290-L296) | `(statuses: Dict[str, Dict[str, str]])` |  |  |  |  |
| `RobotRegistry.fleet_view` | [298–314](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L298-L314) | `(now: Optional[float]=None)` | `List[Dict[str, Any]]` |  |  |  |

#### `allocator.py`

42 lines · 2 classes, 2 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/allocator.py) · agents: [AG02](AG02_Task_Scheduler.md) · status: Implemented · tested in simulation

> Thin wrapper around RobotRegistry.try_claim for a single subtask. Atomicity lives in the registry (one lock, search + claim together).


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `AllocationError`** | [15–16](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/allocator.py#L15-L16) | bases: Exception |  | Nothing allocatable right now. |  |  |
| **class `TaskAllocator`** | [19–42](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/allocator.py#L19-L42) |  |  |  |  |  |
| `TaskAllocator.__init__` | [20–21](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/allocator.py#L20-L21) | `(registry: RobotRegistry)` |  |  |  |  |
| `TaskAllocator.allocate` | [23–42](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/allocator.py#L23-L42) | `(subtask: Dict[str, Any], locations: Optional[List[str]]=None)` | `Robot` | locations: every place the claimed robot will drive to for this job (carrier claims); robots whose base lacks coordinates for one are skipped. | `AllocationError` |  |

#### `mqtt_client.py`

111 lines · 1 classes, 10 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py) · agents: [AG02](AG02_Task_Scheduler.md) · status: Implemented · tested in simulation

> Scheduler-side MQTT transport.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `SchedulerMQTTClient`** | [31–111](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L31-L111) |  |  |  |  |  |
| `SchedulerMQTTClient.__init__` | [32–47](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L32-L47) | `(client_id: str='task_scheduler', on_status: Optional[Callable[[str, str, dict], None]]...)` |  |  | `mqtt_common.py:make_client`, `mqtt_common.py:guarded` |  |
| `SchedulerMQTTClient.connect` | [49–50](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L49-L50) | `()` |  |  | `mqtt_common.py:start` |  |
| `SchedulerMQTTClient.disconnect` | [52–53](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L52-L53) | `()` |  |  | `mqtt_common.py:stop` |  |
| `SchedulerMQTTClient._on_connect` | [56–67](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L56-L67) | `(client, userdata, flags, reason_code, properties)` |  |  | `mqtt_common.py:connected_ok`, `mqtt_common.py:status_topic`, `mqtt_common.py:state_topic`, `config.py:topic` | `subscribe subs` |
| `SchedulerMQTTClient._on_disconnect` | [69–71](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L69-L71) | `(client, userdata, flags, reason_code, properties)` |  |  |  |  |
| `SchedulerMQTTClient._on_message` | [73–91](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L73-L91) | `(client, userdata, msg)` |  |  | `mqtt_common.py:parse_json`, `config.py:topic`, `mqtt_common.py:parse_robot_topic` |  |
| `SchedulerMQTTClient.publish_task` | [94–98](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L94-L98) | `(robot_id: str, subsystem: str, subtask: dict)` |  |  | `mqtt_common.py:task_topic` | `publish topic` |
| `SchedulerMQTTClient.publish_cancel` | [100–104](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L100-L104) | `(robot_id: str, subsystem: str, subtask_id: str, attempt: int, reason: str)` |  |  | `mqtt_common.py:task_topic` | `publish topic` |
| `SchedulerMQTTClient.publish_event` | [106–107](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L106-L107) | `(event: dict)` |  |  | `config.py:topic` | `publish config.topic(config.EVENT_TOPIC)` |
| `SchedulerMQTTClient.publish_fleet_status` | [109–111](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L109-L111) | `(snapshot: dict)` |  |  | `config.py:topic` | `publish config.topic(config.FLEET_STATUS_TOPIC)` |
<!-- END GENERATED -->

## C. Execution workflow

1. **Initialisation** ([`main`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L63)).
   - Logs the run mode and takes the single-instance lock on the state file.
   - Loads `site.json` and builds the `RobotRegistry` with `require_heartbeat`, `heartbeat_timeout_s` (15 s) and `min_battery_percent` (25).
   - Creates the MQTT client and the `TaskScheduler`, which restores the state file.
   - Connects to the broker.
2. **Configuration.**
   - `RUN_MODE` / `--test` decides the namespace (`sim/`) and the state file: `state/scheduler_state.json` (REAL) or `state/test_scheduler_state.json` (TEST), [`config.py` L86–87](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L86-L87).
   - Topic names can be overridden by environment variables ([L90–96](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L90-L96)).
   - `REQUIRE_HEARTBEAT` (default `True`).
3. **Input.**
   - Instructions on `scheduler/instructions`, commands on `scheduler/commands`.
   - Statuses on `robots/+/+/status`, heartbeats on `robots/+/+/state`.
4. **Processing and decisions.**
   - The job is decomposed (see the chain below).
   - Each step is dispatched to a robot that passes `health_problem` and has the capability, the zone and coordinates for every location of the job. The robot with the most battery wins.
5. **Communication.** Tasks and cancels go to `robots/<id>/<sub>/task`, events to `scheduler/events`, and a retained snapshot to `scheduler/status` every 5 s.
6. **Output.** The physical result: the part ends at `success_dest` or `fail_dest`. The logical result: `task_completed` / `task_failed` events and the final snapshot.
7. **Error handling.**
   - Rejected instructions produce a `task_rejected` event that carries the `request_id`.
   - Watchdog exceptions are logged and the loop continues.
   - Robots that may hold a part are never freed automatically.
8. **Shutdown.** On SIGTERM or Ctrl+C the scheduler publishes a final retained snapshot with `"scheduler": "stopped"` and disconnects. Robots that were mid-task keep their state in the state file.

**Subtask chain of one job with the conveyor QC station** (from [`decompose_pick_qc_route`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/task_decomposer.py#L61); `site.json` sets `quality_station.conveyor.station = qc_01`):

```mermaid
flowchart LR
    classDef carrier fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef inspector fill:#e3eefc,stroke:#1c4fa0,color:#0d2a5c
    N1["1 navigate<br/>source"]:::carrier --> P1["2 pick<br/>source"]:::carrier --> N2["3 navigate<br/>quality_station<br/>handover=approach"]:::carrier --> L["4 place<br/>handover=load"]:::carrier --> QC["5 quality_check<br/>qc_01 · not_before"]:::inspector --> U["6 pick<br/>handover=unload"]:::carrier
    U -->|"pass == true"| NS["nav-success<br/>success_dest"]:::carrier --> PS["place-success<br/>releases robot"]:::carrier
    U -->|"otherwise"| NF["nav-fail<br/>fail_dest"]:::carrier --> PF["place-fail<br/>releases robot"]:::carrier
```

*Figure: Decomposed job. Green steps run on the sticky carrier robot (AMR or arm subsystem); blue is the inspector step on the conveyor's own station.*

**Task state machine** (states from `TERMINAL_STATES` and `PROGRESS_STATES`, [L76–77](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L76-L77)):

```mermaid
stateDiagram-v2
    [*] --> active: submit_instruction (valid)
    [*] --> rejected: InstructionError (event task_rejected)
    active --> active: subtask done → next step / retry / reassign
    active --> completed: final place done
    active --> failed: retries exhausted with product on board, QC failure, accept/action timeout after retries
    active --> cancelled: cancel_task
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
```

*Figure: Life cycle of a task in the scheduler.*

**Subtask dispatch and supervision**

```mermaid
sequenceDiagram
    autonumber
    participant S as Scheduler
    participant R as RobotRegistry
    participant A as Robot agent (robots/#lt;id#gt;/#lt;sub#gt;)
    S->>R: try_claim(capability, zone, locations)
    alt no robot allocatable
        S->>S: queue step (FIFO) — event subtask_queued
    else robot claimed
        S->>A: task {subtask_id, attempt, action, zone, expires_at, not_before?}
        A-->>S: status accepted (within 30 s)
        A-->>S: heartbeat busy=true (retained)
        A-->>S: status done | failed (retained)
        alt done
            S->>S: _on_done → next step or task_completed
        else failed or timeout
            S->>S: _on_failure → retry (attempt+1) / reassign / task_failed + robot error
        end
    end
```

*Figure: How one subtask is dispatched and supervised.*

## D. Communication

| Topic (REAL; TEST adds `sim/`) | Direction | QoS · retain | Payload | Frequency / timing |
|---|---|---|---|---|
| `scheduler/instructions` | subscribe | 1 | instruction JSON (5 keys + optional `request_id`) | per job |
| `scheduler/commands` | subscribe | 1 | `{"cmd":"cancel_task","task_id"}` · `{"cmd":"reset_robot","robot_id"}` · `{"cmd":"set_maintenance","robot_id","on":bool}` · `{"cmd":"status"}` | per operator action |
| `robots/+/+/status` | subscribe | 1 | `{subtask_id, attempt, state, result?, error?}` | per step change |
| `robots/+/+/state` | subscribe | 1 (retained by agents) | heartbeat (see [AG03](AG03_Robot_Agent_Framework.md)) | every 5 s per agent; stale after 15 s |
| `robots/<id>/<sub>/task` | publish | 1 | `{"type":"task", subtask_id, attempt, action, zone, target, requires, group, depends_on, branch, releases_robot, handover, station, dispatched_at, expires_at, not_before?}` · `{"type":"cancel", subtask_id, attempt, reason}` | per dispatch / cancel |
| `scheduler/events` | publish | 1 | `task_accepted`, `task_rejected`, `task_completed`, `task_failed`, `task_cancelled`, `task_reassigned`, `subtask_dispatched`, `subtask_queued`, `subtask_retry`, `qc_result`, `command_result`, `robot_reset` | per event |
| `scheduler/status` | publish | retained | snapshot: robots, tasks, pending, `"scheduler":"running"` / `"stopped"`, `ts` | every 5 s ([L41](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L41)) |

Timeouts and limits come from [`site.json`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/site.json):

| Setting | Value |
|---|---|
| `timeouts_s` | `accept` 30, `navigate` 300, `pick` 120, `place` 120, `quality_check` 90 |
| `max_retries` | `navigate` 1, `pick` 1, `place` 0, `quality_check` 1 |
| Reassignment, health and retention limits | `max_task_reassignments` 2 · `min_battery_percent` 25 · `heartbeat_timeout_s` 15 · `startup_grace_s` 30 · `finished_task_retention` 200 |

## E. Commands

All commands run in the Task-Scheduler-Agent root with the virtual environment active.

| Purpose | Command | Source / verification |
|---|---|---|
| Start in REAL mode (scheduler + reasoning agent) | `python3 launch.py server` | README L282 `FROM-DOCS` |
| Start without the LLM | `python3 launch.py server --no-llm` | `tsa-launch-server-help` `VERIFIED` |
| Run the scheduler alone | `python3 scheduler_service.py` (REAL) · `python3 scheduler_service.py --test` | `modes.apply_cli_mode` `FROM-DOCS` |
| TEST mode with simulated robots | `python3 launch.py test --jobs 3 --speed 5` | `tsa-launch-test-help` `VERIFIED` |
| Offline dry run (no broker) | `python3 offline_demo.py` · `python3 offline_demo.py --list` | `tsa-offline-demo-run` (11/11 scenarios pass) `VERIFIED` |
| Linux service | `sudo systemctl enable --now robot-fleet-server` · `journalctl -u robot-fleet-server -f` | README L394–399 `FROM-DOCS` |
| Windows | `deploy\windows\server.bat` | file in repo `WINDOWS-UNTESTED` |
| Docker (simulation) | `docker compose up -d --wait` (profile `planner`) · `docker compose logs -f scheduler` · `docker compose restart scheduler` | `VERIFIED` 2026-12-18 for `up --wait` (as `up -d --no-build --wait` after a CA-secret build) and `restart scheduler` (smoke 2/2 afterwards); `logs -f scheduler` is `FROM-CONFIG` |
| Health | `docker compose ps scheduler` · inside: `python3 -m simulation.tools.healthcheck scheduler` | health check `VERIFIED` 2026-12-18 (output `healthy: scheduler running, status 3.7 s old`) |
| Status / events | `python3 tools/fleetctl.py status` · `python3 tools/fleetctl.py watch` (add `--test` after the script name for TEST mode) | `tools/fleetctl.py` docstring `FROM-DOCS` |
| Submit a structured job (no LLM) | `python3 tools/fleetctl.py submit` (default ABCD job) · `python3 tools/fleetctl.py submit my_instruction.json` | `FROM-DOCS` |
| Operator commands | `python3 tools/fleetctl.py cancel <task_id>` · `reset <robot_id>` · `maintenance <robot_id> on\|off` | `FROM-DOCS` |
| Preflight (broker, scheduler, heartbeats) | `python3 launch.py check` · `python3 launch.py check --test` | `role_check` reads the retained `scheduler/status` and heartbeats `FROM-DOCS` |
| Unit tests | `python3 -m pytest -q tests/test_scheduler.py` | part of `tsa-pytest-offline` (73 passed) `VERIFIED` |
| State file inspection | `python3 -m json.tool state/scheduler_state.json` | path from `config.py` L86–87 |

## Status, limitations and open points

- **Immediate retries.** A failed step is retried at once, without a delay and without looking at the reason. A cause that lasts seconds, such as an e-stop or a blocked path, uses up the retry budget immediately (known issue 13). This is an owner decision: add a retry delay, or skip the retry for e-stop failures.
- **Not a safety system.** See the quote above. A hardware interlock and the e-stop chain are commissioning requirements.
- **Fleet files contain sample robots.** `robots_metadata.json` lists `robot_01..04` and `qc_01..02`. Only `robot_01` and `qc_01` exist physically, and the simulation uses `simulation/config/robots_metadata.json` with only those two.
- **Not deployable on the plant yet.** Every real job is rejected while `package_area`, `waste_area` and `rest_position` have no pose (check `tsa-stations-check` exits 1).
