# 9.3 Sequence diagrams

These sequences show who sends what to whom, in order. They were derived from the code of Task-Scheduler-Agent at the baseline commit; where a sequence was also run in the digital twin, the figure caption says so. Topics are written without the `sim/` prefix that TEST mode adds (see [Communication architecture](../02_System_Architecture/Communication_Architecture.md)).

Sequences already drawn elsewhere in the manual are not repeated here:

| Sequence | Where |
|---|---|
| One job end to end with orchestrator A (Reasoning Agent + Task Scheduler) | [Agent execution workflows](../03_Agent_Documentation/Agent_Execution_Workflows.md) |
| One job with orchestrator B (Central Reasoning Agent) | [Agent execution workflows](../03_Agent_Documentation/Agent_Execution_Workflows.md) |
| Scheduler ↔ subsystem agent message exchange (task, accepted, heartbeat, done) | [Agent communication](../03_Agent_Documentation/Agent_Communication.md) |
| Subtask dispatch and supervision | [AG02 Task Scheduler](../03_Agent_Documentation/Individual_Agent_Manuals/AG02_Task_Scheduler.md) |
| Prompt handling with and without confirmation (agent view) | [AG01 Reasoning Agent](../03_Agent_Documentation/Individual_Agent_Manuals/AG01_Reasoning_Agent.md) |
| Verified AMR navigation | [AG04 AMR subsystem agent](../03_Agent_Documentation/Individual_Agent_Manuals/AG04_AMR_Subsystem_Agent.md) |
| Project-based pick on the Dobot | [AG05 Arm subsystem agent](../03_Agent_Documentation/Individual_Agent_Manuals/AG05_Arm_Subsystem_Agent.md) |
| Conveyor inspection hand-over (place, verdict, pick at the exit) | [AG06 QC conveyor agent](../03_Agent_Documentation/Individual_Agent_Manuals/AG06_QC_Conveyor_Agent.md) |
| CRA driving an unmodified robot agent (gap 1) | [AG08 Central Reasoning Agent](../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) |
| Vision-guided pick cycle | [AG10 Manipulator Agent](../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) |

## 1. Operator job from the GUI, with confirmation

`IMPLEMENTED` `TESTED-SIM`. The browser never talks MQTT: the GUI server relays HTTP requests to the broker and streams every subscribed message back over Server-Sent Events.

```mermaid
sequenceDiagram
    autonumber
    actor Op as Operator
    participant UI as Browser (app.js)
    participant GS as GUI server (server.py)
    participant B as MQTT broker
    participant RA as Reasoning agent
    participant L as LLM (Ollama or mock-llm)
    participant S as Task Scheduler
    UI->>GS: GET /events (Server-Sent Events, kept open)
    Op->>UI: types a prompt, presses Send to LLM
    UI->>GS: POST /api/prompt {prompt}
    GS->>B: hmi/user_prompt {prompt, request_id}
    GS-->>UI: 200 {ok, request_id}
    B->>RA: hmi/user_prompt
    RA->>L: POST /api/generate (system prompt lists the site.json locations)
    L-->>RA: JSON instruction
    RA->>RA: validate_instruction against site.json
    RA->>B: hmi/feedback {request_id, needs_confirmation, instruction}
    B->>GS: hmi/feedback
    GS-->>UI: SSE event, card shows Understood as
    Op->>UI: presses Confirm
    UI->>GS: POST /api/confirm {request_id, confirm: true}
    GS->>B: hmi/confirm {request_id, confirm: true}
    B->>RA: hmi/confirm
    RA->>B: scheduler/instructions {product, source, quality_check, success_dest, fail_dest, request_id}
    RA->>B: hmi/feedback {request_id, forwarded: true}
    B->>S: scheduler/instructions
    S->>S: submit_instruction, decompose into subtasks
    S->>B: scheduler/events task_accepted, then subtask_dispatched
    B->>GS: feedback and events
    GS-->>UI: SSE events, card shows Sent to the scheduler, job appears in Jobs
```

*Figure: Operator job through the GUI. With `REQUIRE_CONFIRMATION` off, the agent goes from step 9 straight to steps 17–18, and steps 10–16 do not happen. Run in the digital twin with the mock LLM during the GUI checks of 2026-12-18 and the screenshots of 2026-12-19. Sources: [server.py `do_POST` L389–430](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L389-L430), [app.js L473–486](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L473-L486), [reasoning_agent.py L117–213](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L117-L213), [scheduler_service.py `on_instruction` L76–86](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L76-L86).*

The **Submit job** form skips the language model: it posts the five fields to `/api/job`, which publishes them directly on `scheduler/instructions` ([server.py L413–419](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L413-L419)). The **Count** field repeats the post 1–50 times ([app.js L487–491](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L487-L491)).

## 2. Heartbeat, last will and allocation

`IMPLEMENTED` `TESTED-SIM`. Liveness is carried by the retained `state` topic. The scheduler does not poll the robots; it judges each heartbeat by age.

```mermaid
sequenceDiagram
    autonumber
    participant D as Driver (vendor API)
    participant A as Robot agent robot_01/amr
    participant B as MQTT broker
    participant S as Task Scheduler (registry)
    participant G as GUI server (links panel)
    A->>B: CONNECT with last will on robots/robot_01/amr/state {online false}
    loop every 5 s (heartbeat_s)
        A->>D: get_state()
        D-->>A: ready, estop, battery, detail, location
        A->>B: robots/robot_01/amr/state {online, ready, estop, battery, busy, ts} retained
        B->>S: state
        S->>S: update_health, retry queued steps if allocatability changed
        B->>G: state, link age shown in the Links panel
    end
    Note over A,B: process killed or network lost
    B->>S: last will {online false, detail agent connection lost (last will)}
    S->>S: robot_01 not allocatable (amr offline), status unchanged
    Note over S: a heartbeat older than 15 s makes the robot not allocatable as well
    A->>B: reconnects, publishes a fresh heartbeat
    B->>S: state online=true, ready=true
    S->>S: _drain_pending dispatches the queued steps
```

*Figure: Heartbeats and the last will. Sources: [robot_agent.py last will L105–108](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L105-L108), [`_publish_heartbeat` L146–167](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L146-L167), [`run_forever` L289–298](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L289-L298), [scheduler.py `on_robot_heartbeat` L199–206](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L199-L206), [robot_registry.py `update_health` L250–283](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L250-L283), [`health_problem` L107–122](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L107-L122).*

## 3. E-stop during a mission, and operator recovery

`IMPLEMENTED` `TESTED-SIM`. This is the scenario `amr_estop_recovery` ([scenario file](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/config/scenarios/amr_estop_recovery.json)): the AMR e-stop is pressed 2 s into the first mission and released 8 s later. The scenario passed on 2026-12-18 (7 of 7 scenarios). The message order below is derived from the code; the scenario itself checks the outcome (one job completed, none failed, at least one failed `navigate`, one part delivered) and that the release alone dispatches nothing.

```mermaid
sequenceDiagram
    autonumber
    actor Op as Operator or scenario runner
    participant T as Digital twin (ONIX emulator)
    participant A as Robot agent robot_01/amr
    participant S as Task Scheduler
    Op->>T: twin/control {cmd amr_estop, on true}
    T->>T: emergency = 1, current goal dropped
    A->>T: status read during the drive
    T-->>A: emergency 1
    A->>S: status failed (emergency stop pressed while driving)
    S->>A: retry, attempt 2 (navigate allows 1 retry)
    A->>S: status failed (ONIX emergency stop is pressed)
    S->>S: robot_01 to error, task reassigned (nothing on board yet)
    S->>S: no allocatable carrier, step queued
    Op->>T: twin/control {cmd amr_estop, on false}
    Note over S: releasing the e-stop restarts nothing, robot_01 stays in error
    Op->>S: scheduler/commands {cmd reset_robot, robot_id robot_01}
    S->>S: robot_01 idle (event robot_reset), queued step dispatched
    S->>A: navigate, new attempt number
    A-->>S: accepted, then done
    S->>S: job continues to completion
```

*Figure: E-stop and recovery. In the GUI, the same steps are the **E-stop** toggle in the fault panel and the **Reset** button on the robot card. Sources: [engine.py `control` L157–244](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L157-L244), [drivers/onix.py L214–215 and L282–283](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L214-L215), [scheduler.py `_on_failure` L445–498](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L445-L498), [`_cmd_reset_robot` L571–591](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L571-L591).*

The design rule behind step 11 is stated in the scenario description: resetting an e-stop must not restart a machine. A person must check the robot and send `reset_robot`.

## 4. Cancelling a job

`IMPLEMENTED`. The **Cancel** button in the Jobs table sends `cancel_task`. A cancel is not an e-stop: the robot agent asks its driver to stop the current action.

```mermaid
sequenceDiagram
    autonumber
    actor Op as Operator
    participant GS as GUI server
    participant S as Task Scheduler
    participant A as Robot agent (step in flight)
    participant D as Driver
    Op->>GS: Cancel (POST /api/command {cmd cancel_task, task_id})
    GS->>S: scheduler/commands
    S->>S: _fail_task(state cancelled), queued steps of the task dropped
    S->>A: robots/id/sub/task {type cancel, subtask_id, attempt, reason task cancelled}
    S->>GS: scheduler/events task_cancelled, command_result
    A->>D: cancel event set, driver.cancel()
    D-->>A: action stopped
    A->>S: status cancelled (retained)
    S->>S: _release_after_inactive frees or flags the robot
```

*Figure: Cancel. If the cancelled step was a `pick` or `place`, or the product may be on the robot, the robot is set to `error` instead of `idle`, because the gripper state is unknown ([`_release_after_inactive` L520–539](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L520-L539)). Sources: [`_cmd_cancel_task` L549–569](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L549-L569), [`_fail_task` L500–518](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L500-L518), [robot_agent.py `_handle_cancel` L260–278](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L260-L278).*

## 5. Scheduler restart with work in flight

`IMPLEMENTED` `TESTED-SIM` (restart of the scheduler container followed by a passing smoke test, 2026-12-18). Task and robot state is written to disk after every change and restored at start.

```mermaid
sequenceDiagram
    autonumber
    participant S as Task Scheduler (new process)
    participant F as State file (state volume)
    participant B as MQTT broker
    participant A as Robot agent
    S->>S: single-instance lock on the state file
    S->>F: _load_state (tasks, pending, in flight, robot statuses)
    S->>S: deadlines of in-flight steps pushed to now + 30 s (startup_grace_s)
    S->>B: CONNECT, subscribe robots/+/+/status, robots/+/+/state, instructions, commands
    B-->>S: retained heartbeats and retained terminal statuses
    S->>S: on_robot_status applies a done or failed that arrived while it was down
    A->>B: next heartbeat
    S->>S: tick every 1 s, scheduler/status published every 5 s (retained)
```

*Figure: Restart recovery. Terminal statuses are retained by the robot agents precisely so that a restarted scheduler still sees them ([robot_agent.py L11–12](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L11-L12)). Sources: [scheduler_service.py `main` L63–136](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L63-L136), [scheduler.py `_load_state` L661–688](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L661-L688), [mqtt_client.py L56–67](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L56-L67).*

## 6. Stopping the stack

`IMPLEMENTED`. `docker compose down` (or `systemctl stop`, or Ctrl+C on the launcher) sends SIGTERM to every process. Each one handles it differently:

```mermaid
sequenceDiagram
    autonumber
    participant DC as docker compose down
    participant A as Robot agents
    participant S as Task Scheduler
    participant T as Digital twin
    participant R as Recorder
    participant B as MQTT broker
    DC->>A: SIGTERM
    A->>A: cancel the running action, join the worker up to 10 s
    A->>B: robots/id/sub/state {online false, detail agent stopped} retained
    DC->>S: SIGTERM
    S->>B: scheduler/status {scheduler stopped} retained
    DC->>T: SIGTERM
    T->>T: save twin state (persist.save_now)
    DC->>R: SIGTERM
    R->>R: stop the MQTT client, writer drains the queue, database closed
    DC->>B: SIGTERM (broker stops last among these, no persistence)
```

*Figure: Shutdown. Compose stops services in reverse dependency order and waits 10 s (Docker's default; no `stop_grace_period` is set in the Compose file) before SIGKILL. The systemd units allow 20–40 s (`TimeoutStopSec`). Sources: [robot_agent.py `shutdown` L300–317](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L300-L317), [scheduler_service.py L127–136](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L127-L136), [engine.py L251–278](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L251-L278), [recorder.py L268–287](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L268-L287), [Docker architecture](../08_Docker_Deployment/Docker_Architecture.md).*

The robot agent's 10 s worker join and Docker's 10 s default grace period are equal, so an action that takes longer to cancel can be killed before the `agent stopped` heartbeat is sent; the broker then publishes the last will instead. This was not observed during the verification runs and is recorded as a suggestion, not a verified problem, in [Docker troubleshooting](../10_Troubleshooting/Docker_Troubleshooting.md).
