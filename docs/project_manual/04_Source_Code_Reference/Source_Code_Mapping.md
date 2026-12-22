# 4.4 Source code mapping

Where each feature of the cell is implemented. Every link opens the exact lines on GitHub at the documented commit. The line ranges were taken from the generated symbol index (`tools/symbols.json`), not typed by hand, and `tools/check_manual.py` re-checks them on every validation run.

## Operator request to job (orchestrator A)

| Feature | Code | Agent |
|---|---|---|
| Receive an operator prompt (text or JSON) | [`ReasoningAgent._on_message`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L117-L135) | AG01 |
| Build the LLM system prompt from `site.json` | [`build_system_prompt`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L53-L69) | AG01 |
| Call Ollama (`/api/generate`, JSON format) | [`call_ollama`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L72-L88) | AG01 |
| Process one prompt end to end | [`ReasoningAgent.process_prompt`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L142-L163), [`ReasoningAgent._work`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L165-L182) | AG01 |
| Validate an instruction against `site.json` (D11) | [`validate_instruction`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L99-L158) | AG01, AG02 |
| Operator confirmation and its 5-minute expiry | [`ReasoningAgent._handle_confirm`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L189-L204), [`ReasoningAgent._expire_confirmations`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L206-L213) | AG01 |
| Forward a job to the scheduler | [`ReasoningAgent._forward`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L184-L187) | AG01 |

## Scheduling and supervision

| Feature | Code | Agent |
|---|---|---|
| Accept an instruction and create a task | [`TaskScheduler.submit_instruction`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L119-L152) | AG02 |
| Decompose a job into steps with QC branches | [`decompose_pick_qc_route`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/task_decomposer.py#L61-L132) | AG02 |
| Robot health: heartbeat age, e-stop, ready, battery | [`Robot.health_problem`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L107-L122) | AG02 |
| Atomic robot claim, highest battery wins (D5) | [`RobotRegistry.try_claim`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L213-L234) | AG02 |
| Dispatch a step; sticky carrier (D4) | [`TaskScheduler._try_dispatch`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L301-L351) | AG02 |
| One part on the belt at a time (D8) | [`TaskScheduler._conveyor_blocker`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L381-L393) | AG02 |
| Match a robot status to the in-flight step (D6) | [`TaskScheduler.on_robot_status`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L154-L197) | AG02 |
| Step done: next step, QC branch, release | [`TaskScheduler._on_done`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L406-L443) | AG02 |
| Step failed: retry, reassign or fail the task | [`TaskScheduler._on_failure`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L445-L498) | AG02 |
| Accept and action timeouts, queue draining | [`TaskScheduler.tick`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L229-L252) | AG02 |
| Operator commands: cancel, reset, maintenance, status | [`TaskScheduler.handle_command`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L208-L227) | AG02 |
| Persist and restore the scheduler state (D16) | [`TaskScheduler._save_state`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L643-L659), [`TaskScheduler._load_state`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L661-L688) | AG02 |

## Subsystem agents and drivers

| Feature | Code | Agent |
|---|---|---|
| Receive a task: duplicate, stale, busy and interlock checks | [`RobotAgent._handle_task`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L197-L237) | AG03 |
| Run the driver for one step | [`RobotAgent._run`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L239-L258) | AG03 |
| Cancel a running step | [`RobotAgent._handle_cancel`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L260-L278) | AG03 |
| Publish the retained heartbeat | [`RobotAgent._publish_heartbeat`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L146-L167) | AG03 |
| Interlocks with sibling subsystems | [`RobotAgent._interlock_problem`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L170-L195) | AG03, AG05 |
| Clean shutdown (offline heartbeat) | [`RobotAgent.shutdown`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L300-L317) | AG03 |
| MQTT client with last will, TLS, reconnect | [`make_client`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L58-L76) | all TSA agents |
| Navigate the AMR and verify arrival (D9) | [`OnixDriver.execute`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L195-L248), [`OnixDriver._follow`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L250-L324) | AG04 |
| Arm preflight and DobotStudio Pro project run (D10) | [`DobotDriver._preflight`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L225-L244), [`DobotDriver.execute`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L247-L299) | AG05 |
| Wait for and judge the conveyor verdict, fail-closed (D7) | [`ConveyorInspectionDriver.execute`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L249-L304), [`ConveyorInspectionDriver._verdict`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L306-L321) | AG06 |
| Run-mode namespace (`sim/`) (D15) | [`topic`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L55-L57), [`apply_cli_mode`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/modes.py#L17-L22) | all TSA agents |

## Conveyor firmware (Opta, FW 3.0, TCP-client variant)

| Feature | Code | Agent |
|---|---|---|
| Belt state machine | [`runStateMachine`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L475-L522) | AG07 |
| Safety inputs (e-stop, drive OK) | [`checkSafetyInputs`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L524-L527) | AG07 |
| Parse and classify the camera result | [`parseCameraMessage`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L618-L656), [`classifyResult`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L658-L668) | AG07 |
| Queue and publish the verdict over MQTT (D17) | [`publishResult`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L991-L1010), [`mqttTask`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1012-L1087) | AG07 |
| USB serial commands | [`processCommand`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1151-L1190) | AG07 |

## Central Reasoning Agent (orchestrator B)

| Feature | Code | Agent |
|---|---|---|
| Parse a goal: commands, rules, LLM | [`GoalParser.parse`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L52-L83) | AG08 |
| Assign a robot to a step | [`CentralAgent._assign`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L214-L253) | AG08 |
| Thompson-sampling robot choice | [`RobotSkillModel.choose`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L98-L114) | AG08 |
| Q-learning action choice (recovery, conveyor) | [`QLearner.select`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L169-L184) | AG08 |

## Alternative AMR agent and stand-alone arm programs

| Feature | Code | Agent |
|---|---|---|
| Scheduler link (alternative AMR subsystem agent) | [`SchedulerLink`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L536-L916) | AG09 |
| Refuse to start while another AMR agent is alive | [`SchedulerLink._wait_until_alone`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L663-L710) | AG09 |
| Vision-guided pick cycle | [`PickRunner.cycle`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L251-L300) | AG10 |
| Accept a pose only after it has settled | [`PoseGate`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L123-L179) | AG10 |
| VLA / scripted pick-and-place | [`PickPlaceCell._pick_and_place`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L227-L267) | AG11 |
| Grasp strategies | [`PickPlaceCell.vla_grasp`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L407-L486), [`PickPlaceCell.scripted_grasp`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L383-L405) | AG11 |

## Simulation, verification and operator tools

| Feature | Code | Agent |
|---|---|---|
| Twin fault injection and operator actions | [`TwinEngine.control`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L157-L244) | AG12 |
| Twin state save and restore (D25) | [`Persister`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L180-L233) | AG12 |
| Seeded sim-to-real noise (D24) | [`Noise`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py#L39-L107) | AG12 |
| Dobot port-30004 feedback emulation | [`FeedbackServer`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py#L117-L178) | AG12 |
| GUI HTTP API and event stream | [`Handler.do_POST`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L389-L430), [`Handler._sse`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L367-L386) | AG13 |
| GUI access control | [`Handler._authorized`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L305-L319) | AG13 |
| Flight recorder (D26) | [`Recorder`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L166-L287) | AG14 |
| KPIs and sim-vs-real comparison | [`compute`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L96-L187), [`comparison`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L366-L379) | AG14 |
| Container health checks (D22) | [`check_agent`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L112-L130), [`check_scheduler`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L133-L146) | AG15 |
| Fault/recovery scenarios judged on twin ground truth (D27) | [`run_scenario`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L283-L366) | AG15 |
| Process supervision with back-off | [`supervise`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L90-L128) | AG16 |
| Preflight check before production | [`role_check`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L239-L404) | AG16 |
| Mobile app: connect and send a prompt | [`_SchedulerScreenState._connectToBroker`](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L232), [`_SchedulerScreenState._sendCommand`](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L279) | AG17 |

## Features that are not implemented

| Feature | Where it is described | Status |
|---|---|---|
| Hardware link layer, twin-sync and twin↔plant bridge (WP3); real-device adapters (WP4) | implementation plan; decision D28 | `PROPOSED`, waiting for the owner's answers |
| Multi-product camera program switch | TSA PR #2, conveyor FW 3.1, app branch (all unmerged) | `PROPOSED` for this baseline |
| LLM-first CRA with RL as advisor (decision D13) | CRA branch `claude/project-thread-3cz9ue` (unmerged) | `PROPOSED` for this baseline |
| Hardware e-stop chain and arm/base interlock wiring | knowledge base file 05 | `PHYSICAL-HW`, not recorded as installed |
| Picking parts from a moving conveyor | research review (papers 15, 16) | concept only |
