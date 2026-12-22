# 12.3 Agent capabilities

What each agent can and cannot do, in one table per group, for planning a change. The IDs, statuses and full details are in the [Agent index](../03_Agent_Documentation/Agent_Index.md) and the individual manuals. Status badges are explained in the [README](../README.md).

## 1. Planner path (Task-Scheduler-Agent)

| Agent | Can | Cannot / limits | Inputs → outputs | Status |
|---|---|---|---|---|
| AG01 Reasoning Agent | Turn one sentence into a job instruction with the local model; validate it against `site.json`; hold it for operator confirmation (300 s); queue up to 100 prompts | Use a cloud model (excluded by decision); plan anything outside the instruction schema: `product`, `source`, `quality_check`, `success_dest`, `fail_dest` ([validation.py L18](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L18)); keep pending confirmations across a restart | `hmi/user_prompt`, `hmi/confirm` → `scheduler/instructions`, `hmi/feedback` | `IMPLEMENTED` `TESTED-SIM` (mock model) |
| AG02 Task Scheduler | Decompose a job into subtasks; allocate them by health, capability, zone and coordinates; keep the carrier sticky; lock the belt; retry, reassign (at most 2) and time out; persist and resume; take `cancel_task`, `reset_robot`, `set_maintenance` | Free a robot in `error` by itself (by design); wait before a retry (KB issue 13); run twice on one state file | `scheduler/instructions`, `scheduler/commands`, robot `status` and `state` → robot `task`, `scheduler/events`, `scheduler/status` (every 5 s) | `IMPLEMENTED` `TESTED-SIM` |
| AG03 Robot agent runtime | Run one driver per subsystem; refuse duplicate, unsupported, stale (past the accept deadline by more than the 5 s clock tolerance) and interlocked tasks; cancel; publish a heartbeat with a last will | Run a `sim` driver in REAL mode without an explicit stand-in setting | `robots/<id>/<sub>/task` → `…/status`, `…/state` | `IMPLEMENTED` `TESTED-SIM` |
| AG04 AMR agent (`onix` driver) | `navigate` to a pose from `stations.json`; declare arrival only when verified (position, heading, stopped, localized); fail on e-stop or localization loss | Drive without a taught pose; work off the robot's network | task → ONIX HTTP and WebSocket | `IMPLEMENTED` `NEEDS-HW-VALIDATION` |
| AG05 Arm agent (`dobot` driver) | `pick` and `place` by running a DobotStudio Pro project per action and location; read the result register; check the travel pose; refuse when the base is not at the zone | Plan its own motion (the projects hold it); run until the projects and `travel_joints` exist | task → Dobot dashboard TCP 29999 | `IMPLEMENTED` `BLOCKED` |
| AG06 QC agent (`conveyor_inspection` driver) | `quality_check`: take the first unused Opta verdict after `not_before`; fail closed on no verdict, an ambiguous verdict or a bad camera message; wait for the part to reach the exit | Command the Opta (FW 3.0 has no command input) | Opta verdicts → task `status` with `pass` | `IMPLEMENTED` `NEEDS-HW-VALIDATION` |

Driver types the factory offers ([drivers/__init__.py L34–61](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/__init__.py#L34-L61)):

- `sim`
- `mir` and `http_amr` (navigate)
- `ur` and `dobot` (pick, place)
- `onix` (navigate)
- `mqtt_inspection` and `conveyor_inspection` (quality_check)

`drivers/inspection.py` also defines HTTP and TCP inspection drivers, but nothing creates or imports them.

## 2. Devices and firmware

| Agent | Can | Cannot / limits | Status |
|---|---|---|---|
| AG07 Opta firmware (FW 3.0) | Run the belt state machine (S1, S2, S3, motor), trigger and read the camera over TCP, publish each verdict as JSON (queue of 16), raise and hold the first fault, take RESET / STOP / STATUS / SIM over USB serial, the USER button and I6 | Take commands over MQTT; stop the belt for a network problem (by design); switch the camera program per product (FW 3.1 on a branch) | `IMPLEMENTED` `NEEDS-HW-VALIDATION` |
| AG12 Digital twin engine | Emulate the ONIX API, the Dobot dashboard (29999) and real-time feed (30004), the Opta and the camera; take 18 fault and setting commands on `twin/control` ([engine.py L157–244](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L157-L244)); add seeded noise; keep the plant across restarts | Represent measured geometry (placeholders); model the FW 3.1 product switch; run in REAL mode | `IMPLEMENTED` `TESTED-SIM` |

## 3. Alternatives and stand-alone controllers

| Agent | Can | Cannot / limits | Status |
|---|---|---|---|
| AG08 Central Reasoning Agent | Turn goals into jobs with its own steps; choose robots with a Thompson bandit; learn timeouts and recovery; keep a SQLite knowledge base; report on `cra/*` | Complete a job with the TSA robot agents yet: it treats `accepted` as a failure, has no conveyor load/unload steps, and its QC result defaults to pass (KB issue 9) | `PARTIAL` |
| AG09 AMR Agent app | Find, watch and inspect the ONIX robot; export maps; lidar scans; serve the AMR topics as an alternative to AG04 (refuses to start if another agent serves them) | Run alongside AG04 for the same robot (open question U-AMR-1) | tools `REPORTED`; scheduler link `IMPLEMENTED` (unit-tested) |
| AG10 Manipulator Agent | Ask the vision PC for a 6D object pose over `manipulator/*`, plan with its own IK above the table, pick with grasp checks, drive the serial gripper | Receive tasks from the scheduler (not connected; decision C1) | `IMPLEMENTED` `NEEDS-HW-VALIDATION` |
| AG11 Nova 2 VLA controller | Turn a pick-and-place sentence into checked arm motion; dry-run without a robot; measure the table and teach locations by touch | Use a fine-tuned VLA policy (not configured); take scheduler tasks; list locations until `table_z_m` is measured (E02) | `IMPLEMENTED` `TESTED-SIM` (dry run) |

## 4. Operator and support tools

| Agent | Can | Cannot / limits | Status |
|---|---|---|---|
| AG13 GUI | Show the plant, robots, jobs, KPIs and links live (Server-Sent Events); send prompts, confirmations, jobs and scheduler commands; drive twin faults; mirror the real plant read-only | Write in mirror mode unless `GUI_ALLOW_CONTROL=1`; ask for a login unless `GUI_PASSWORD` is set | twin `TESTED-SIM`; mirror `NEEDS-HW-VALIDATION` |
| AG14 Recorder and report | Store every message in SQLite (twin state at 1 Hz) with retention; compute KPIs; compare sim with real | Record the real plant until it runs in mirror mode | `IMPLEMENTED` `TESTED-SIM` |
| AG15 Test and health tools | Smoke test, 7 scenarios with ground truth, per-service health checks, a mock language model | Test hardware | `IMPLEMENTED` `TESTED-SIM` |
| AG16 Launcher and operator tools | Start the roles (`check`, `test`, `server`, `robot`, `agents`, `scanner`); systemd units and Windows batch files; `fleetctl` (status, submit, cancel, reset, maintenance, watch, prompt, confirm, reject); pose and Dobot console tools | Cancel a running motion on Windows before ending its children (KB issue 8); start only one QC config with `robot qc_01` (KB issue 6) | `IMPLEMENTED`; real roles `NEEDS-HW-VALIDATION` |
| AG17 Operator mobile app | Send a prompt as plain text on `hmi/user_prompt` | Confirm a job; use TLS; log in for real (mock admin) | `IMPLEMENTED` `UNTESTED` |
