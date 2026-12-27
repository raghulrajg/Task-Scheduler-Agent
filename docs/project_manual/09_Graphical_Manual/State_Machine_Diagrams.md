# 9.4 State machine diagrams

Every state machine below was read from the code at the commits listed in the [baseline](../README.md#baseline-what-was-documented). Each diagram names the function that makes each transition, so it can be checked and kept up to date. Line links point at those commits.

Colours follow the [diagram legend](../02_System_Architecture/Architecture_Diagrams/README.md): green states belong to code that is implemented and tested in simulation, orange to partial code, and blue to firmware that runs on a physical device and has not been validated on the plant.

| # | State machine | Owner | Status |
|---|---|---|---|
| 1 | [Task (scheduler)](#1-task-life-cycle-task-scheduler) | Task-Scheduler-Agent `scheduler.py` | `IMPLEMENTED` `TESTED-SIM` |
| 2 | [Subtask dispatch](#2-subtask-dispatch-and-supervision-task-scheduler) | Task-Scheduler-Agent `scheduler.py` | `IMPLEMENTED` `TESTED-SIM` |
| 3 | [Robot status in the registry](#3-robot-status-in-the-registry-task-scheduler) | Task-Scheduler-Agent `robot_registry.py`, `scheduler.py` | `IMPLEMENTED` `TESTED-SIM` |
| 4 | [Subsystem robot agent](#4-subsystem-robot-agent) | Task-Scheduler-Agent `robot_agent.py` | `IMPLEMENTED` `TESTED-SIM` |
| 5 | [Operator prompt (reasoning agent)](#5-operator-prompt-reasoning-agent) | Task-Scheduler-Agent `reasoning_agent.py` | `IMPLEMENTED` `TESTED-SIM` |
| 6 | [Confirmation card (GUI)](#6-confirmation-card-simulation-gui) | Task-Scheduler-Agent `simulation/gui/static/app.js` | `IMPLEMENTED` `TESTED-SIM` |
| 7 | [Opta conveyor firmware](#7-opta-conveyor-firmware-fw-30) | conveyor_agent Opta sketch | `IMPLEMENTED` `NEEDS-HW-VALIDATION` |
| 8 | [Goal, job and step (CRA)](#8-goal-job-and-step-central-reasoning-agent) | central-reasoning-agent `central_agent/` | `PARTIAL` |
| 9 | [Scheduler link (AMR Agent app)](#9-scheduler-link-amr-agent-app) | amr-agent `scheduler_link.py` | `IMPLEMENTED` `NEEDS-HW-VALIDATION` |

## 1. Task life cycle (Task Scheduler)

A task is created by [`submit_instruction`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L119-L152) only if the instruction passes validation. An invalid instruction never becomes a task: `scheduler_service.py` publishes a `task_rejected` event instead ([L84](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L84)). The three end states are `TERMINAL_STATES`'s task counterparts; the robot-side terminal states are listed at [L76–77](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L76-L77).

```mermaid
stateDiagram-v2
    direction LR
    [*] --> active: submit_instruction, valid (event task_accepted)
    [*] --> rejected: InstructionError (event task_rejected, no task stored)
    active --> active: subtask done, next step dispatched
    active --> active: carrier failed before the pick, reassigned (at most 2 times)
    active --> completed: last step of the branch done (event task_completed)
    active --> failed: retries exhausted, QC failed, or timeout after retries (event task_failed)
    active --> cancelled: cancel_task from the operator (event task_cancelled)
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
    rejected --> [*]
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    class active,completed impl
    class failed,cancelled,rejected partial
```

*Figure: Task states. Orange marks the end states that need operator attention. Sources: [`_on_done`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L406-L443) (completed), [`_on_failure`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L445-L498) (retry, reassign, fail), [`_fail_task`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L500-L518) (failed or cancelled), [`_cmd_cancel_task`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L549-L569).*

What happens to the robots when a task ends badly ([`_on_failure`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L445-L498), [`_fail_task`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L500-L518)):

| Situation | Carrier robot | QC station | Task |
|---|---|---|---|
| Carrier `navigate` fails before the pick, reassignments left (`max_task_reassignments` = 2, [site.json L30](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/site.json#L30)) | `error` | — | stays `active`, all subtasks get a new attempt number, roots re-dispatched (`task_reassigned`) |
| Carrier fails after the pick, or `pick`/`place` fails | `error` ("product may be on robot … recover it, then reset_robot") | — | `failed` |
| QC step fails after its retries | `error` if it still holds the product; otherwise released to `idle` | `error` | `failed` |
| Task ends while its part may be on the belt | unchanged | `error` ("clear the belt, then reset_robot") | `failed` or `cancelled` |

## 2. Subtask dispatch and supervision (Task Scheduler)

The scheduler tracks each dispatched subtask in `_in_flight` with a deadline. A status message is applied only if subtask id, robot, subsystem and attempt all match the record ([L164–170](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L164-L170)); anything else is ignored as stale, duplicate or foreign.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> waiting: dependency done (or root step)
    waiting --> queued: no allocatable robot or belt busy (event subtask_queued)
    queued --> dispatched: robot freed or heartbeat changed health (_drain_pending)
    waiting --> dispatched: robot claimed, task published (event subtask_dispatched)
    dispatched --> accepted: status accepted, deadline becomes the action timeout
    dispatched --> failing: no accepted within 30 s (cancel sent)
    accepted --> done: status done
    accepted --> failing: status failed or cancelled, or action timeout (cancel sent)
    failing --> dispatched: tries within max_retries, attempt + 1 (event subtask_retry)
    failing --> [*]: retries exhausted, see task life cycle
    done --> [*]
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    class waiting,queued,dispatched,accepted,done impl
    class failing partial
```

*Figure: One subtask as the scheduler sees it. `waiting` and `failing` are descriptive names for this page; in the code they are "not in `_in_flight`" and the body of `_on_failure`. Sources: [`_try_dispatch`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L301-L351), [`_queue`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L353-L358), [`on_robot_status`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L154-L197), [`tick`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L229-L252).*

Timeouts and retry budgets, from [`validation.py` L21–22](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L21-L22) and [`site.json` L15–29](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/site.json#L15-L29) (both hold the same values):

| Action | Accept deadline (s) | Action timeout after `accepted` (s) | Retries (`max_retries`) |
|---|---|---|---|
| `navigate` | 30 | 300 | 1 |
| `pick` | 30 | 120 | 1 |
| `place` | 30 | 120 | 0 |
| `quality_check` | 30 | 90 | 1 |

A `quality_check` that reports `done` without a boolean `result.pass` is treated as a failure ([L408–413](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L408-L413)), so a garbled verdict is retried and then escalated, never passed.

## 3. Robot status in the registry (Task Scheduler)

The registry holds one of four statuses per robot ([`VALID_STATUSES`, L41](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L41)). Health is kept separately: a robot whose heartbeat is missing, older than `heartbeat_timeout_s` (15 s), reports an e-stop, is not ready, or has a battery below `min_battery_percent` (25 %) is simply not allocatable ([`health_problem`, L107–122](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L107-L122)); its status does not change.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> idle: loaded from robots_metadata.json
    idle --> busy: try_claim (atomic search and mark)
    busy --> idle: step with releases_robot done, or retry of an inspector step
    busy --> error: step failed after retries, or holds the product of a failed task
    idle --> error: part of a failed task may be on its belt
    error --> idle: reset_robot (operator, after recovery)
    idle --> maintenance: set_maintenance on
    error --> maintenance: set_maintenance on
    maintenance --> idle: set_maintenance off
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    class idle,busy,maintenance impl
    class error partial
```

*Figure: Robot status. Sources: [`try_claim`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L213-L234), [`set_status`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L237-L244), [`mark_idle`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L246-L247), [`_cmd_reset_robot`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L571-L591), [`_cmd_set_maintenance`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L593-L606).*

The operator commands refuse unsafe changes:

| Command | Refused when | Message (from the code) |
|---|---|---|
| `reset_robot` | the robot has a subtask in flight | "… has a subtask in flight; cancel the task first" |
| `reset_robot` | the robot is the carrier of an active task | "… is the carrier of active task(s) …; cancel first" |
| `reset_robot` | its conveyor is still in use by a task | "the conveyor of … is still in use by task(s) …" |
| `set_maintenance on` | the robot is `busy` | "… is busy; cancel its task first" |
| `set_maintenance off` | the robot is not in maintenance | "… is …, not in maintenance" |

## 4. Subsystem robot agent

One `robot_agent.py` process serves one subsystem (`amr`, `arm` or `scanner`). It runs at most one task at a time; the hardware action runs on a worker thread so a cancel can arrive while the robot moves.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Connecting: start, last will registered
    Connecting --> Idle: connected, subscribed, heartbeat sent
    Idle --> Idle: task refused, failed status retained (busy, unsupported action, stale, interlock)
    Idle --> Idle: duplicate of a finished task, stored result re-sent
    Idle --> Running: task admitted, heartbeat busy=true, then accepted
    Running --> Running: duplicate of the running task, accepted re-sent
    Running --> Idle: driver returns done or failed, heartbeat first, then retained result
    Running --> Cancelling: cancel for this subtask and attempt
    Cancelling --> Idle: driver stops, cancelled result retained
    Idle --> Stopped: SIGTERM or Ctrl+C
    Running --> Stopped: SIGTERM, task cancelled, worker joined up to 10 s
    Stopped --> [*]: retained heartbeat online=false (agent stopped)
    Connecting --> Connecting: broker unreachable, retry every 1 to 30 s
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    class Connecting,Idle,Running,Cancelling,Stopped impl
```

*Figure: Robot agent states. The connection is asynchronous and retries in the background ([`mqtt_common.start`, L79–86](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L79-L86); back-off at [L75](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L75)), and the same retry applies after a lost connection. If the process dies without `shutdown()`, the broker publishes the last will `{"online": false, "ready": false, "detail": "agent connection lost (last will)"}` on the retained `state` topic. Sources: [last will L105–108](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L105-L108), [`_handle_task`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L197-L237), [`_run`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L239-L258), [`_handle_cancel`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L260-L278), [`shutdown`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L300-L317).*

The admission checks run in this order inside [`_handle_task`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L197-L237): stored result for the same `(subtask_id, attempt)` → same task already running → busy with another task → action not supported by the driver → task arrived later than `expires_at` plus the clock-skew tolerance → sibling interlock ([`_interlock_problem`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L170-L195)). A cancel for a task that has not started is remembered, so a late copy of that task is refused.

## 5. Operator prompt (reasoning agent)

```mermaid
stateDiagram-v2
    direction LR
    [*] --> queued: prompt on hmi/user_prompt
    [*] --> dropped: queue full (100), feedback agent busy
    queued --> calling_llm: worker thread takes it
    calling_llm --> rejected: LLM error, not understood, or validation failed
    calling_llm --> awaiting_confirmation: valid and REQUIRE_CONFIRMATION=1
    calling_llm --> forwarded: valid and confirmation off
    awaiting_confirmation --> forwarded: hmi/confirm with confirm=true
    awaiting_confirmation --> discarded: hmi/confirm with confirm=false
    awaiting_confirmation --> expired: no answer within 300 s
    forwarded --> [*]: instruction on scheduler/instructions
    rejected --> [*]
    discarded --> [*]
    expired --> [*]
    dropped --> [*]
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    class queued,calling_llm,awaiting_confirmation,forwarded,discarded impl
    class rejected,expired,dropped partial
```

*Figure: One operator prompt. Every transition publishes a message on `hmi/feedback` with the same `request_id`. Sources: [`_on_message`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L117-L135), [`process_prompt`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L142-L163), [`_work`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L165-L182), [`_handle_confirm`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L189-L204), [`_expire_confirmations`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L206-L213), `CONFIRM_TTL_S` = 300 ([L50](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L50)).*

`REQUIRE_CONFIRMATION` defaults to off in `config.py` but is set to `1` in the Compose file and the example `.env` files; see [Discrepancies](../13_Appendices/Discrepancies.md).

## 6. Confirmation card (simulation GUI)

The GUI merges all `hmi/feedback` messages of one `request_id` into one card. The card asks for an answer only while the request is awaiting confirmation and this browser has not answered yet ([`awaiting`, app.js L363](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L363)).

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Thinking: prompt sent (POST /api/prompt)
    Thinking --> UnderstoodAs: feedback needs_confirmation
    Thinking --> SentToScheduler: feedback forwarded (confirmation off)
    Thinking --> NotAccepted: feedback ok=false
    UnderstoodAs --> Confirming: Confirm button
    UnderstoodAs --> Rejecting: Reject button
    Confirming --> SentToScheduler: feedback forwarded
    Rejecting --> Discarded: feedback discarded
    Confirming --> UnderstoodAs: POST /api/confirm failed, buttons shown again
    Rejecting --> UnderstoodAs: POST /api/confirm failed, buttons shown again
    UnderstoodAs --> NotAccepted: confirmation timed out (300 s)
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    class Thinking,UnderstoodAs,Confirming,Rejecting,SentToScheduler,Discarded,NotAccepted impl
```

*Figure: Card headings as shown in the GUI ("Thinking…", "Understood as (confirm before robots move)", "Confirming…", "Rejecting…", "Sent to the scheduler", "Discarded", "Not accepted"). A late "nothing awaiting confirmation" echo cannot undo a forwarded or discarded card ([L442–443](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L442-L443)). Sources: [`answer`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L364-L371), [`renderFeedback`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L372-L393).*

## 7. Opta conveyor firmware (FW 3.0)

The belt controller is a finite state machine in the Opta sketch `opta_deploy_tcp_client_mqtt.ino` (FW "OPTA-CONVEYOR 3.0"). States are declared at [L231–238](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L231-L238); the transitions are in [`runStateMachine`, L475–522](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L475-L522).

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> SETTLE: part already at S2
    IDLE --> RUN_TO_CAMERA: S1 stable 500 ms and S3 clear 500 ms
    RUN_TO_CAMERA --> SETTLE: S2 detected
    SETTLE --> WAIT_RESULT: 400 ms settled
    WAIT_RESULT --> WAIT_EXIT_CLEAR: result received, S3 occupied
    WAIT_RESULT --> RUN_TO_EXIT: result received, S3 clear
    WAIT_EXIT_CLEAR --> RUN_TO_EXIT: S3 clear 500 ms
    RUN_TO_EXIT --> AT_EXIT: S3 detected
    AT_EXIT --> IDLE: product removed
    RUN_TO_CAMERA --> FAULT: S2_TIMEOUT 15 s or S3_UNEXPECTED
    WAIT_RESULT --> FAULT: RESULT_TIMEOUT 10 s
    RUN_TO_EXIT --> FAULT: S3_TIMEOUT 15 s
    IDLE --> FAULT: ESTOP (I4) or DRIVE (I5)
    RUN_TO_CAMERA --> STOPPED: STOP
    WAIT_RESULT --> STOPPED: STOP
    RUN_TO_EXIT --> STOPPED: STOP
    STOPPED --> IDLE: RESET or START (restart)
    FAULT --> IDLE: RESET, refused while E-stop or drive fault is active
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    class IDLE,RUN_TO_CAMERA,SETTLE,WAIT_RESULT,WAIT_EXIT_CLEAR,RUN_TO_EXIT,AT_EXIT,STOPPED,FAULT hw
```

*Figure: Opta belt states (blue: firmware on the physical PLC, verified in the host simulation and the digital twin, not on the plant). For readability, STOP and the safety faults are drawn from a few states only: STOP is accepted in every state except FAULT and STOPPED ([`requestStop`, L467–473](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L467-L473)), and the E-stop and drive faults are checked in every state ([`checkSafetyInputs`, L524–527](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L524-L527)). The first fault is kept until reset ([`raiseFault`, L441–447](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L441-L447)).*

| Trigger | Where it comes from | Code |
|---|---|---|
| `RESET` / `START` | USB serial command | [L1163–1164](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1163-L1164) → [`requestReset`, L449–465](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L449-L465) |
| `STOP` | USB serial command | [L1165–1166](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1165-L1166) |
| USER button | STOP while running, RESET when stopped or faulted | [L1252–1256](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1252-L1256) |
| External reset button on I6 (`USE_EXT_RESET` = true) | RESET | [L1257](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1257) |
| E-stop input I4 (`USE_ESTOP_INPUT` = true) | fault `ESTOP` | [L525](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L525) |
| ATV12 fault relay on I5 (`USE_DRIVE_OK_INPUT` = false, not wired) | fault `DRIVE` | [L526](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L526) |

The timing constants are at [L205–217](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L205-L217). A camera answer that is neither `OK` nor `NG` is treated as NG (`UNKNOWN_RESULT_IS_NG` = true, [L202](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L202)). The Opta does not subscribe to MQTT, so none of these triggers can be sent over the network. The wiring of I4–I6 on the plant is not documented; see [Unresolved questions](../13_Appendices/Unresolved_Questions.md).

## 8. Goal, job and step (Central Reasoning Agent)

The CRA (orchestrator B) plans in three levels: a **goal** is the operator's request ("20 good parts"), a **job** moves one unit, and a **step** is one robot action. The states are declared in `central_agent/models.py` ([goal L27](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L27), [step L75](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L75), [job L111–112](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L111-L112)).

```mermaid
stateDiagram-v2
    direction LR
    state "Goal" as G {
        [*] --> g_active
        g_active --> g_paused: pause
        g_paused --> g_active: resume
        g_active --> g_cancelled: cancel
        g_paused --> g_cancelled: cancel
        g_active --> g_done: passed units reach the quantity
        g_active --> g_failed: no open units and max units started (yield too low)
    }
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    class g_active,g_paused,g_cancelled,g_done,g_failed partial
```

*Figure: Goal states. Sources: [`_command`, L118–141](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L118-L141), [`_check_goal_end`, L294–308](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L294-L308). Cancelling lets units that are already moving finish.*

```mermaid
stateDiagram-v2
    direction LR
    [*] --> waiting
    waiting --> dispatched: robot assigned and task published (_assign)
    dispatched --> done: status state done
    dispatched --> failed: any other status, or no answer within the learned timeout
    failed --> waiting: RETRY_SAME, WAIT_RETRY (10 s x attempts), REASSIGN, QUARANTINE_REASSIGN
    failed --> skipped: ROUTE_TO_FAIL (quality_check only)
    failed --> [*]: ESCALATE, job ends as escalated
    done --> [*]
    skipped --> [*]
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    class waiting,dispatched,done,failed,skipped partial
```

*Figure: Step states and the recovery actions chosen by the learned policy (orange: partial, because the CRA has not been verified against the TSA robot agents). Sources: [`on_robot_status`, L144–164](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L144-L164), [`_assign`, L214–253](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L214-L253), [`_check_timeouts`, L310–319](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L310-L319), [`_incident`, L322–377](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L322-L377), [`RecoveryPolicy.allowed`, situations.py L107–117](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L107-L117). After 6 attempts the policy always escalates ([`MAX_ATTEMPTS`, L56](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L56)).*

A job is `active` until all live steps are done or skipped (outcome `passed` or `rejected`, state `done`) or a step is escalated (outcome `aborted`, state `escalated`) ([`_finish_job`, L282–292](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L282-L292)). The comment in `models.py` also lists a job state `aborted`, which the code never sets.

Two findings follow directly from these machines and are recorded in [Discrepancies](../13_Appendices/Discrepancies.md):

- `on_robot_status` takes the first status for a step and treats everything except `done` as a failure ([L152](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L152)). The TSA robot agents always send `accepted` first, so an unmodified TSA agent makes every CRA step fail.
- A QC result without `pass` counts as a pass (`.get("pass", True)`, [L272](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L272)); the Task Scheduler treats the same message as a failure.

## 9. Scheduler link (AMR Agent app)

The stand-alone AMR Agent app (`amr-agent`) speaks the same `robots/<id>/<sub>/…` contract. Before it serves, it makes sure no other agent is already serving the same robot ([`_wait_until_alone`, L663–710](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L663-L710)).

```mermaid
stateDiagram-v2
    [*] --> Probe: run_forever
    Probe --> Refuse: live foreign heartbeat
    Probe --> Watch: retained heartbeat younger than 15 s
    Watch --> Refuse: a live heartbeat arrives within 16 s
    Watch --> Serving: none arrives
    Probe --> Serving: no heartbeat
    Serving --> Running: task admitted (accepted)
    Running --> Serving: done, failed or cancelled (retained)
    Serving --> Stopping: another agent starts publishing
    Running --> Stopping: another agent starts publishing (cancel and stop robot)
    Serving --> Stopping: Ctrl+C or SIGTERM
    Refuse --> [*]
    Stopping --> [*]: agent stopped heartbeat, clean disconnect
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    class Probe,Watch,Serving,Running,Stopping,Refuse hw
```

*Figure: Scheduler-link life cycle (blue: drives the physical AMR, not validated with the scheduler on the plant). Sources: [`_check_foreign`, L633–649](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L633-L649), [`_wait_until_alone`, L663–710](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L663-L710), [`_handle_task`, L782–820](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L782-L820), [`start_serving`, L862–866](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L862-L866). Which of the two AMR agents is deployed on site is open question U-AMR-1 in [Unresolved questions](../13_Appendices/Unresolved_Questions.md).*
