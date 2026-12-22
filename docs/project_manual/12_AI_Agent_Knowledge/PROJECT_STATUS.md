# 12.4 Project status

Snapshot **2026-12-21**. Each status below rests on a run, a code reading or a document, named in the Evidence column. A run gives its date; "code" means the behaviour was read in the source, not observed. The maturity map is drawn in [System diagrams](../09_Graphical_Manual/System_Diagrams.md).

## 1. Components

| Component | Status | Evidence |
|---|---|---|
| Reasoning agent → scheduler → robot agents (planner path) | `IMPLEMENTED` `TESTED-SIM` | Twin smoke test 2/2 and 7/7 scenarios (2026-12-18); TSA suite 316 passed / 6 skipped (2026-12-18) |
| ONIX AMR driver and agent | `IMPLEMENTED` `NEEDS-HW-VALIDATION` | Tests against the ONIX simulator; never run on the robot in this work |
| Dobot arm driver and agent | `IMPLEMENTED` `BLOCKED` | No DobotStudio Pro projects; `travel_joints` is a placeholder (config, 2026-12-21) |
| QC conveyor driver and agent | `IMPLEMENTED` `NEEDS-HW-VALIDATION` | Unit tests ([tests/test_conveyor.py](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py)); the twin's Opta model |
| Opta firmware FW 3.0 (`main`) | `IMPLEMENTED` `NEEDS-HW-VALIDATION` | The conveyor README: "not yet tested on real hardware" |
| Opta firmware FW 3.1 (branch) | `IMPLEMENTED` `TESTED-SIM` | Host simulation `ALL PASSED` for both sketches (2026-12-21); not compiled for the Opta here |
| Central Reasoning Agent | `PARTIAL` | 19 unit tests pass on `main` (2026-12-21); cannot complete a job (KB issue 9, code) |
| AMR Agent app and scheduler link | `IMPLEMENTED` (link unit-tested) | `test_scheduler_link` OK (2026-12-21) |
| Manipulator Agent (vision pick) | `IMPLEMENTED` `NEEDS-HW-VALIDATION` | Four test scripts and a dry-run demo pass (2026-12-21); not connected to the scheduler |
| Nova 2 VLA controller | `IMPLEMENTED` `TESTED-SIM` (dry run) | 75 tests pass and a dry-run pick-and-place completes (2026-12-21); CI on GitHub; no fine-tuned policy |
| Digital twin, GUI, recorder, scenarios, health checks | `IMPLEMENTED` `TESTED-SIM` | Docker stack healthy in about 30 s; broker, scheduler and twin restarts recovered; 15/15 GUI browser checks (2026-12-18) |
| Mirror GUI on the plant broker | `NEEDS-HW-VALIDATION` | Configuration validated only (`docker compose … config`, 2026-12-21) |
| Operator mobile app | `UNTESTED` | Not built; its only test is the Flutter template and does not match the app (code) |
| Windows deployment | `WINDOWS-UNTESTED` | Nothing run on Windows |

## 2. Blockers before the first real cycle

| Blocker | Owner action | State |
|---|---|---|
| Poses of `package_area`, `waste_area`, `rest_position` | Teach on the robot | open (`amr_stations.py check` exits 1, 2026-12-21) |
| `travel_joints` | Read with `GetAngle()` and enter | open |
| DobotStudio Pro projects (5) | Create on the controller | open |
| Safety: e-stop chain, arm/base interlock, Opta inputs | Design, wire and test | no record that it exists |
| Measured S2→S3 belt time (`exit_travel_s`) | Measure | open (8 s placeholder) |
| Camera programs (SCMVS) and the Opta's Wi-Fi reaching the broker | Configure and confirm | unconfirmed |
| Default branch `main` is stale and holds credentials | Switch the default to `master`; rotate the credentials | open (default is still `main`) |

## 3. Open pull requests

Checked through the GitHub API on 2026-12-21. conveyor_agent, manipulator-agent, amr-agent and robot_scheduler could not be queried from this session.

| Pull request | From → into | State |
|---|---|---|
| [Task-Scheduler-Agent PR #2](https://github.com/raghulrajg/Task-Scheduler-Agent/pull/2) | `claude/multi-product-switch-v1citz` → `master` | open, draft |
| [Task-Scheduler-Agent PR #4](https://github.com/raghulrajg/Task-Scheduler-Agent/pull/4) | `simulation` → `master` | open |
| [Task-Scheduler-Agent PR #5](https://github.com/raghulrajg/Task-Scheduler-Agent/pull/5) | `claude/sim-hw-integration` → `simulation` | open, draft |
| [Task-Scheduler-Agent PR #6](https://github.com/raghulrajg/Task-Scheduler-Agent/pull/6) | `claude/sim-hw-integration` → `main` | open |
| [central-reasoning-agent PR #1](https://github.com/raghulrajg/central-reasoning-agent/pull/1) | `claude/project-thread-3cz9ue` → `main` | open |

Closed: Task-Scheduler-Agent PR #1 (merged 2026-10-13), PR #3 (closed without merging). dobot-nova2-vla-control PRs #1–#7 are all merged, the last on 2026-12-20.

## 4. Known issues

The fourteen issues of the knowledge base (numbered 1–15; there is no 11), with severity and workaround, are in [Common errors](../10_Troubleshooting/Common_Errors.md). The ones that matter most:

| Issue | Effect |
|---|---|
| 5 + 10 | Operator confirmation can be silently off: the code default is off, and systemd keeps inline comments in `.env` |
| 9 | The CRA cannot drive the TSA robot agents |
| 13 | A retry happens at once, so a fault lasting a few seconds uses it up |
| 1, 2 | On the multi-product branch, a part can be routed even when the camera-program switch was not acknowledged |

New findings of this documentation work are in [Discrepancies](../13_Appendices/Discrepancies.md).

## 5. Last verified runs

| Date (UTC) | What | Result |
|---|---|---|
| 2026-12-18 | Docker twin: `up --wait`; smoke; 7 scenarios; restarts; recorder KPI report | healthy in 29–30 s; 2/2; 7/7; all recovered; report produced |
| 2026-12-18 | Task-Scheduler-Agent full pytest with a local broker | 316 passed, 6 skipped |
| 2026-12-18 | GUI browser checks (script not in a repository) | 15/15 |
| 2026-12-19 | GUI screenshots in [GUI operation manual](../09_Graphical_Manual/GUI_Operation_Manual.md) | 12 images |
| 2026-12-21 05:11 | 50 command checks across the seven repositories ([log](../output/command_verification.md)) | 50/50 as expected (three are expected non-zero exits) |
| 2026-12-21 | Conveyor FW 3.1 host simulation (branch) | `ALL PASSED`, client and server |
