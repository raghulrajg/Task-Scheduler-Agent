# 9.5 GUI operation manual

The operator web GUI is part of Task-Scheduler-Agent (`simulation/gui/`). It is a single page served by a small Python HTTP server; the browser never talks MQTT. Its manual for developers is [AG13 Simulation and mirror GUI](../03_Agent_Documentation/Individual_Agent_Manuals/AG13_Simulation_GUI.md); this page is for the person using it.

**About the screenshots.** All images on this page are real captures of the running GUI. They were taken on 2026-12-19 from the digital twin stack (`GUI_MODE=twin`, mock LLM) during one operator job and then an AMR e-stop injected from the fault panel. No image shows the physical cell, and no screen on this page is a proposal. The GUI in mirror mode (connected to the real plant) has not been captured because it has not been run against the cell.

| Mode | Started by | Shows | Controls |
|---|---|---|---|
| `twin` (default) | `docker compose up` in `simulation/` (service `gui`) | the simulated plant from `sim/twin/state` | always on, plus fault injection |
| `mirror` | `docker compose -f docker-compose.mirror.yml up` (service `gui-mirror`) | the real plant, from heartbeats, the scheduler status and the Opta verdicts | read-only unless `GUI_ALLOW_CONTROL=1`; fault injection never |

Source: [server.py docstring L1–27](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L1-L27), [`ALLOW_CONTROL` L63](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L63).

## 1. Opening the GUI

| Step | Twin mode | Mirror mode |
|---|---|---|
| Address | <http://localhost:8080> (Compose publishes `${GUI_BIND:-127.0.0.1}:${GUI_PORT:-8080}`, [compose L235–236](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml#L235-L236)) | `http://<server>:8081` ([README L155](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/README.md?plain=1#L155)). The mirror file publishes the port **without** a bind address, so it listens on every interface; see [Docker architecture](../08_Docker_Deployment/Docker_Architecture.md) |
| Login | none unless `GUI_PASSWORD` is set; then HTTP Basic, user `operator` (or `GUI_USERNAME`) | same |
| Health | `GET /api/health` answers 200 while the server is connected to the broker, 503 otherwise, and needs no login ([server.py L306, L344–345](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L344-L345)) | same |

Set `GUI_PASSWORD` in `simulation/.env` before exposing the GUI beyond the local machine ([compose comment L235](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml#L235)). The password travels as HTTP Basic, which is readable on the network without TLS.

## 2. Screen layout

![Full dashboard of the simulation GUI](images/00_full_dashboard.png)

*Figure: The whole page after two operator jobs (twin mode, 2026-12-19). Top bar with four badges; then, left to right and top to bottom: Plant, Operator, KPIs, Robots, QC conveyor and Arm, Jobs, Fault injection, Links, Event log.*

| Area | Element in `index.html` | Drawn by (`app.js`) | Fed by (MQTT topic, without `sim/`) |
|---|---|---|---|
| Top bar | [L10–24](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/index.html#L10-L24) | [`boot`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L504-L524), [`onMsg`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L425-L456) | `GET /api/config`, broker state from the server |
| Plant | [L28–42](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/index.html#L28-L42) | [`renderPlant`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L138-L197) | `twin/state` (twin); heartbeats (mirror) |
| Operator | [L45–66](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/index.html#L45-L66) | [`renderFeedback`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L372-L393) | `hmi/feedback`, `hmi/user_prompt` |
| KPIs | [L69](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/index.html#L69) | [`renderKpis`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L343-L357) | `scheduler/status`, `twin/state` |
| Robots | [L72–75](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/index.html#L72-L75) | [`renderRobots`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L275-L321) | `scheduler/status`, `robots/+/+/state` |
| QC conveyor and Arm | [L78–84](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/index.html#L78-L84) | [`renderStation`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L210-L238), [`renderArmSide`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L240-L272) | `twin/state` |
| Jobs | [L87–90](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/index.html#L87-L90) | [`renderJobs`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L323-L341) | `scheduler/status` |
| Fault injection | [L93–126](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/index.html#L93-L126) | [`syncControls`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L459-L465), [`wireControls`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L466-L496) | `twin/state` (toggle and slider positions) |
| Links | [L129–132](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/index.html#L129-L132) | [`renderLinks`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L396-L407) | `_gui/links`, computed by the server every 2 s ([`build_links`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L178-L227)) |
| Event log | [L135–145](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/index.html#L135-L145) | [`addLog`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L410-L416) | `scheduler/events`, `robots/+/+/status`, `twin/events`, `hmi/*`, the Opta verdict topic, `qc/+/request`, `cra/*` |

The server subscribes to exactly these topics ([server.py L94–102](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L94-L102)) and streams each message to the browser over `GET /events` (Server-Sent Events, [L367–386](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L367-L386)).

## 3. Top bar

| Badge | Shows | Source |
|---|---|---|
| Mode | `DIGITAL TWIN · simulated plant`, or `MIRROR · real plant (read-only)` / `(control ON)` | [app.js L507–509](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L507-L509) |
| Orchestrator | `Task Scheduler + reasoning agent`, or `Central Reasoning Agent` when `ORCHESTRATOR=central` | [L510](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L510) |
| LLM | the configured model name (`OLLAMA_MODEL`) | [L511](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L511) |
| Broker | `broker <host:port>` in green, `broker DISCONNECTED`, or `GUI server unreachable` when the event stream breaks | [L428](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L428), [L520](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L520) |

The line under the title is the run-mode description from `config.describe_mode()`, for example "TEST mode: simulated robots, topics under 'sim/', client ids end with '-test', state in state/test_scheduler_state.json".

## 4. Plant

![Plant map with the AMR carrying a part](images/01_plant_map_amr_carrying_part.png)

*Figure: `robot_01` carries part P0002 (grey: not inspected yet) to the QC station.*

The map is drawn from the twin layout (`twin_layout.json`) and the station poses. Each location is a circle; the AMR is the blue box with its heading arrow; parts are small squares coloured by the twin's ground truth: green OK, red NG, grey not inspected. The two bins at the top and bottom count delivered parts as `count (good✓ bad✕)`.

| Control | Effect | Source |
|---|---|---|
| **show true quality** checkbox | colours parts by their true quality (known only to the twin); when off, bins show only the count | [index.html L34](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/index.html#L34), [app.js L109, L189](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L109) |

The line under the map shows the AMR pose, location, battery and localization, and the arm mode. The heading is not wrapped: after several missions it can read, for example, `450 deg`. This is known issue 14 of the knowledge base; the driver compares headings with wrapped errors, so arrival checks are not affected.

![Plant map during the e-stop](images/09_plant_map_estop.png)

*Figure: The same map while the AMR e-stop is active: the AMR turns red.*

## 5. Operator panel

![Operator console waiting for confirmation](images/02_operator_console_confirm.png)

*Figure: The model's understanding of the request, waiting for Confirm or Reject.*

| Control | What it sends | Consumed by | Tested |
|---|---|---|---|
| **Prompt** text box and **Send to LLM** | `POST /api/prompt {prompt}` → `hmi/user_prompt {prompt, request_id}`; an empty box sends the placeholder text | reasoning agent ([`_on_message`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L117-L135)) | `TESTED-SIM` (GUI checks 2026-12-18) |
| **Confirm** on a card | `POST /api/confirm {request_id, confirm: true}` → `hmi/confirm` | [`_handle_confirm`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L189-L204) | `TESTED-SIM` (GUI checks 2026-12-18) |
| **Reject** on a card | `POST /api/confirm {request_id, confirm: false}` → `hmi/confirm` | same; the card ends as "Discarded" | `TESTED-SIM` (GUI checks 2026-12-18) |
| **Structured job (no LLM)**: Product, Source, QC, Good →, Bad →, Count, **Submit job** | `POST /api/job` with the five fields → `scheduler/instructions`, repeated Count times (1–50) | Task Scheduler ([`on_instruction`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L76-L86)) | `UNTESTED` through the GUI (the same topic is used by the smoke test, which passed) |

Code: [index.html L45–66](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/index.html#L45-L66), [app.js `wireControls` L473–491](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L473-L491), [server.py L400–419](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L400-L419). The drop-downs list the locations of `site.json` ([`fillSelects`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L497-L501)). A prompt must be 1–2000 characters.

Each card shows the request id, the prompt, the parsed instruction and its outcome. The card headings and their transitions are drawn in [State machine diagrams §6](State_Machine_Diagrams.md#6-confirmation-card-simulation-gui). Up to four recent cards are shown.

With `REQUIRE_CONFIRMATION=1` (the Compose default), nothing moves until **Confirm** is pressed; an unanswered card expires after 300 s.

## 6. KPIs

![KPI tiles](images/06_kpis.png)

*Figure: KPI tiles, counted against the twin's ground truth.*

| Tile | Meaning | Source |
|---|---|---|
| Jobs done / Jobs failed / Active | tasks in the scheduler snapshot by state (failed includes cancelled) | [`renderKpis`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L343-L357) |
| Inspected, OK, NG | parts the emulated camera inspected (NG includes invalid answers) | `twin/state` `stats` |
| Routed right / Misrouted | parts delivered to the bin that matches their **true** quality, or not | twin ground truth |
| Avg cycle | mean time per delivered part | twin |
| Lost on twin restart | parts that were in flight when the twin restarted; shown only after it happened | twin |

"Misrouted" is something the real cell cannot measure: it is the twin's way of showing a camera miss. In mirror mode only the job tiles have data.

## 7. Robots

![Robot cards during the e-stop](images/10_robots_estop.png)

*Figure: The AMR subsystem is "not ready" while its e-stop is active.*

Each robot card shows the scheduler's status pill (`idle`, `busy`, `error`, `maintenance`), a red health pill when the scheduler judges the robot unhealthy, the reason text, and one row per subsystem with its heartbeat detail, a state pill (`offline`, `busy`, `ready`, `not ready`) and a battery bar.

| Button | What it sends | Consumed by | Refused when | Tested |
|---|---|---|---|---|
| **Reset** | `POST /api/command {cmd: reset_robot, robot_id}` → `scheduler/commands` | [`_cmd_reset_robot`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L571-L591) | the robot has a subtask in flight, carries an active task, or its belt is in use | button `UNTESTED`; command unit-tested and run by scenario `amr_estop_recovery` (2026-12-18) |
| **Maintenance** / **End maintenance** | `{cmd: set_maintenance, robot_id, on}` | [`_cmd_set_maintenance`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L593-L606) | the robot is busy (on); not in maintenance (off) | button `UNTESTED`; command unit-tested |

Code: [app.js L307–315](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L307-L315). Use **Reset** only after a person has made the robot safe and recovered any part it may hold: the scheduler deliberately leaves such robots in `error` (see [Workflow diagrams §3](Workflow_Diagrams.md#3-recovery-workflow-after-a-failure)). The answer of a command appears in the event log as `command_result`.

## 8. QC conveyor and Arm

![Arm placing a part on the conveyor](images/03_arm_placing_part_on_conveyor.png)

*Figure: The Nova 2 places the part on the belt (Dobot project `place_conveyor_entry`, phase approach).*

![Part under the camera](images/04_conveyor_part_under_camera.png)

*Figure: The part waits under the SC3000 for its verdict (S2 lit, state `WAIT_RESULT`).*

The belt view shows the three sensors S1 (entry), S2 (camera) and S3 (exit), the parts on the belt, and the emulated Opta state in the pill at the top right; the line under it shows the motor, the time in the current state and the last verdict. The states are those of the real firmware ([State machine diagrams §7](State_Machine_Diagrams.md#7-opta-conveyor-firmware-fw-30)). The arm view is a schematic side view of the Nova 2 on its base with the current joint angles and the running Dobot project and phase. There are no controls in this panel.

## 9. Jobs

![Jobs table](images/05_jobs_active.png)

*Figure: One job at its quality check, one completed.*

| Column | Meaning |
|---|---|
| Task | scheduler task id |
| Product | product name from the instruction |
| State | `active`, `completed`, `failed`, `cancelled` |
| Now | steps in flight as `action@zone (robot)`, or `waiting` when a step is queued |
| Branch | `success` or `fail` after the quality check |
| (button) | **Cancel** on active jobs when control is allowed |

A failed or cancelled job shows its error message in a red row underneath. The header shows the number of queued steps. Up to 25 jobs are listed ([`renderJobs`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L323-L341)).

| Button | What it sends | Consumed by | Tested |
|---|---|---|---|
| **Cancel** | `{cmd: cancel_task, task_id}` → `scheduler/commands` | [`_cmd_cancel_task`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L549-L569); the robot doing the current step receives a cancel ([Sequence diagrams §4](Sequence_Diagrams.md#4-cancelling-a-job)) | button `UNTESTED`; command unit-tested |

## 10. Fault injection and plant controls (twin only)

![Fault injection panel with the e-stop on](images/08_fault_controls_estop_on.png)

*Figure: The fault panel with the AMR e-stop on (a pressed toggle is highlighted).*

Every control posts to `/api/twin`, which the server publishes on `twin/control` ([server.py L425–429](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L425-L429)); the twin applies it in [`TwinEngine.control`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L157-L244). Toggle buttons send `on: true/false` and follow the twin's state ([`syncControls`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L459-L465)). In mirror mode the panel is greyed out and the server answers 403 "fault injection exists only in the digital twin".

| Group | Control | Twin command | Effect in the twin (engine.py) | Exercised |
|---|---|---|---|---|
| ONIX base | **E-stop** (toggle) | `amr_estop` | emergency flag on the emulated ONIX, current goal dropped ([L161–166](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L161-L166)) | `TESTED-SIM`: scenario `amr_estop_recovery` (2026-12-18) and the screenshot run (2026-12-19) |
| | **Block path** (toggle) | `amr_block` | the AMR stops after 0 m on its next drive ([L171–175](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L171-L175)) | not exercised |
| | **Lose localization** / **Relocalize** | `amr_localization` 40 / 95 | localization confidence set to 40 % or 95 % ([L167–170](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L167-L170)) | not exercised |
| | **Battery 15%** / **Battery 100%** | `amr_battery` | battery level ([L176–179](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L176-L179)) | not exercised |
| Dobot arm | **Alarm** (toggle) | `arm_alarm` | arm mode 9 with alarm code 22; clearing returns to mode 5 ([L185–192](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L185-L192)) | not exercised |
| | **Fail next grasp** | `arm_fail_next` | the next Dobot project fails its grasp check ([L193–195](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L193-L195)) | `TESTED-SIM`: scenario `grasp_failure_retry` |
| | **Jog to travel pose** | `arm_home` | joints set to the travel pose ([L196–199](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L196-L199)) | not exercised |
| | **Remove part from gripper** | `clear_part` where=gripper | the part is marked removed ([L219–226](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L219-L226)) | not exercised |
| Conveyor / camera | **Jam belt** (toggle) | `belt_jam` | the emulated belt stops moving parts ([L212–214](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L212-L214)) | `TESTED-SIM`: scenario `belt_jam_fail_closed` |
| | **Camera offline** (toggle) | `camera_offline` | the emulated camera stops answering ([L200–202](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L200-L202)) | `TESTED-SIM`: scenario `camera_offline_fail_closed` |
| | **Next = OK** / **Next = NG** / **Next = garbage** | `camera_force` verdict OK / NG / invalid | forces the next camera answer ([L203–205](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L203-L205)) | not exercised |
| | **Opta RESET** | `opta_reset` | same as RESET on the real Opta ([L215–216](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L215-L216)) | not exercised |
| | **Clear belt** | `clear_part` where=belt | parts on the belt are marked removed | not exercised |
| Model | **Defect rate** slider (0–1) | `camera_rates` defect_rate | share of defective parts ([L206–211](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L206-L211)) | the same command is `TESTED-SIM` in scenario `camera_miss_seen_by_twin` |
| | **Camera miss rate** slider (0–1) | `camera_rates` miss_rate | share of defects the camera misses | as above |
| | **Speed** slider (0.5–5) | `speed` | twin time factor, clamped to 0.1–10 ([L227–232](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L227-L232)) | not exercised |
| | **Reset counters** | `reset_stats` | KPI counters and bin counts set to zero ([L237–242](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L237-L242)) | not exercised |

Buttons: [index.html L96–124](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/index.html#L96-L124); handlers: [app.js L467–472](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L467-L472). "Not exercised" means the button was not pressed and the command was not sent during this work; the code path was read but not run. The twin also accepts `amr_teleport`, `opta_stop` and `noise`, which have no button.

## 11. Links

![Links panel](images/07_links.png)

*Figure: Every communication link and how fresh it is; emulated device interfaces carry a SIM badge.*

The GUI server judges each link on its own clock every 2 s and sends the table as `_gui/links` ([`links_loop`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L262-L278), [`build_links`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L178-L227)).

| Row | Endpoint | `ok` when | Other states |
|---|---|---|---|
| MQTT broker | `broker:1883` | the server is connected | `bad`: DISCONNECTED |
| scheduler | `scheduler/status` | running and the last snapshot is younger than the heartbeat timeout | `bad` otherwise |
| language model | `<host>:11434` | the probe (every `GUI_LLM_PROBE_S`, default 10 s) succeeds | `bad`; row absent when the probe is off (0) |
| one row per agent | `heartbeat` | online, fresh and ready | `warn`: online but not ready; `bad`: offline or stale |
| device rows (twin only, SIM) | ONIX WS :4000 / :7000, Dobot TCP :29999 / :30004, Opta MQTT topic | a client used the interface recently | `idle`: no recent use |

The GUI checks of 2026-12-18 confirmed that every row was present and none was `bad`, that the ONIX rows showed the agent's goals and status polls, and that the Dobot dashboard row showed its client.

## 12. Event log

![Event log](images/11_event_log.png)

*Figure: Scheduler, robot, plant and operator events, newest first.*

The log keeps the 400 newest entries. The four checkboxes (**scheduler**, **plant**, **robots**, **HMI/LLM**) hide or show each category ([index.html L137–142](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/index.html#L137-L142), [app.js L492–495](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L492-L495)). Colours: green for completions and `done`, orange for queued, retry and reassigned, red for failures and rejections ([`onMsg`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L425-L456)).

| Category | Entries |
|---|---|
| scheduler | `scheduler/events` (task and subtask events, `command_result`), CRA reports and alerts |
| robots | non-retained `robots/<id>/<sub>/status` messages (accepted, done, failed, cancelled) |
| plant | `twin/events`, Opta verdicts, `qc/<id>/request` announcements |
| HMI/LLM | prompts, model answers, confirmations, GUI errors (a failed POST is logged here) |

## 13. Messages the server can return

| HTTP | Message | Cause |
|---|---|---|
| 400 | `prompt must be 1-2000 characters` | empty or too long prompt |
| 400 | `request_id missing` | confirm without a request id |
| 400 | `all of (...) are required` | a structured job with an empty field |
| 400 | `cmd must be one of (...)` | unknown scheduler command |
| 401 | (login dialog) | `GUI_PASSWORD` is set and the login is missing or wrong |
| 403 | `this GUI mirrors the real plant read-only (set GUI_ALLOW_CONTROL=1 to allow operator actions)` | any POST in mirror mode without control |
| 403 | `fault injection exists only in the digital twin` | `/api/twin` in mirror mode |
| 404 | `unknown endpoint` | wrong path |
| 503 | `/api/health` `{"ok": false}` | the server lost the broker |

Source: [server.py `do_POST` L389–430](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L389-L430). The browser shows these messages in the event log under HMI/LLM.

## 14. Limitations

- Mirror mode has not been run against the physical cell; its screens are not shown here.
- The GUI is not a safety device. The e-stop toggle only exists in the twin; on the plant, use the physical e-stops.
- The confirm buttons are the only way, besides `fleetctl confirm`, to answer a confirmation: the mobile app cannot ([AG17](../03_Agent_Documentation/Individual_Agent_Manuals/AG17_Operator_Mobile_App.md)).
- Login is HTTP Basic without TLS. Keep the GUI on `127.0.0.1` or a trusted network.
