# 7.5 Agent commands

This page puts the nine command categories asked for in §3 E side by side for every agent: **start, stop, restart, run standalone, Docker, logs, debug, test communication, status**. Each agent manual's section E has the full list with sources; this page is the quick reference. Tags are defined in [Command conventions](Command_Conventions.md).

Conventions used below:

- **Where:** the repository folder to run in, with its virtual environment active. Ubuntu syntax; on Windows type `python` instead of `python3` (TSA README L100) and see [Windows commands](Windows_Commands.md).
- **Ctrl+C** stops a program that runs in the foreground. What each program does when it stops is in [Agent execution workflows → shutdown](../03_Agent_Documentation/Agent_Execution_Workflows.md).
- `systemctl stop` / `restart` and `docker compose logs -f` / `restart` on a unit or service name from the project are tagged `FROM-CONFIG` unless the run is recorded.
- **Moves** marks a command that can move a robot or the belt. Run it only on a commissioned cell with someone at the emergency stop.
- `<broker>`, `<user>`, `<password>`, `<controller-ip>`, `<robot-ip>` are placeholders. Never paste real credentials into a shared shell or document.

## AG01 Reasoning agent

Where: `Task-Scheduler-Agent/`. Manual: [AG01 §E](../03_Agent_Documentation/Individual_Agent_Manuals/AG01_Reasoning_Agent.md#e-commands).

| Category | Command | Tag |
|---|---|---|
| Start (with the scheduler) | `python3 launch.py server` | `FROM-DOCS` (README L282) |
| Stop | Ctrl+C in the `launch.py` terminal · `sudo systemctl stop robot-fleet-server` | `FROM-CONFIG` |
| Restart | `sudo systemctl restart robot-fleet-server` (stops and starts the scheduler with it) | `FROM-CONFIG` |
| Run standalone | `python3 reasoning_agent.py` (REAL) · `python3 reasoning_agent.py --test` | `FROM-DOCS` |
| Docker | service `reasoning` (profile `planner`): `docker compose up -d --wait` in `simulation/` | `VERIFIED (2026-12-18)` with the mock LLM |
| Logs | `journalctl -u robot-fleet-server -f` · `docker compose logs -f reasoning` | `FROM-DOCS` (README L399) · `FROM-CONFIG` |
| Debug | `LOG_LEVEL=DEBUG python3 reasoning_agent.py --test` | `FROM-CONFIG` (`LOG_LEVEL` is read in the code) |
| Test communication | `python3 tools/fleetctl.py --test prompt "take ABCD from manufacturing_1 to quality_station"` then `python3 tools/fleetctl.py --test confirm <request_id>` | `FROM-DOCS` (needs a broker) |
| Status | in the stack: `docker compose exec reasoning python3 -m simulation.tools.healthcheck llm` · plant: `curl http://<OLLAMA_HOST>:11434/api/tags` | `FROM-CONFIG` (the health check output was `VERIFIED` 2026-12-18) |

## AG02 Task scheduler

Where: `Task-Scheduler-Agent/`. Manual: [AG02 §E](../03_Agent_Documentation/Individual_Agent_Manuals/AG02_Task_Scheduler.md#e-commands).

| Category | Command | Tag |
|---|---|---|
| Start | `python3 launch.py server` · scheduler only: `python3 launch.py server --no-llm` | `FROM-DOCS` (README L282–283) |
| Stop | Ctrl+C · `sudo systemctl stop robot-fleet-server` | `FROM-CONFIG` |
| Restart | `sudo systemctl restart robot-fleet-server` · in the stack: `docker compose restart scheduler` | `FROM-CONFIG` · `VERIFIED (2026-12-18)` (smoke 2/2 afterwards) |
| Run standalone | `python3 scheduler_service.py` · `python3 scheduler_service.py --test` · without any broker: `python3 offline_demo.py` | `FROM-DOCS` · `VERIFIED` (`11/11 scenarios passed`) |
| Docker | service `scheduler` (profile `planner`) | `VERIFIED (2026-12-18)` |
| Logs | `journalctl -u robot-fleet-server -f` · `docker compose logs -f scheduler` | `FROM-DOCS` (README L399) · `FROM-CONFIG` |
| Debug | `python3 -m json.tool state/scheduler_state.json` (the saved queue) · `python3 tools/fleetctl.py watch` | `FROM-CONFIG` · `FROM-DOCS` |
| Test communication | `python3 tools/fleetctl.py --test submit` (default ABCD job, no LLM) | `FROM-DOCS` (needs a broker) |
| Status | `python3 tools/fleetctl.py status` · `python3 launch.py check` · in the stack: `docker compose exec scheduler python3 -m simulation.tools.healthcheck scheduler` | `FROM-DOCS` · `FROM-DOCS` (README L215–217) · `FROM-CONFIG` |

## AG03 Robot agent framework (`robot_agent.py`)

Where: `Task-Scheduler-Agent/`. Manual: [AG03 §E](../03_Agent_Documentation/Individual_Agent_Manuals/AG03_Robot_Agent_Framework.md#e-commands).

| Category | Command | Tag |
|---|---|---|
| Start | all agents of a robot: `python3 launch.py robot robot_01` · chosen files: `python3 launch.py agents agents/qc_01_conveyor.json` | `FROM-DOCS` (README L288, L311) `NEEDS-HW` |
| Stop | Ctrl+C · `sudo systemctl stop robot-fleet-robot@robot_01` | `FROM-CONFIG` |
| Restart | `sudo systemctl restart robot-fleet-robot@robot_01` (`launch.py` also restarts a program that crashes) | `FROM-CONFIG` |
| Run standalone | `python3 robot_agent.py --config agents/robot_01_amr.json` · simulated: `python3 robot_agent.py --test --robot-id qc_01 --subsystem scanner` | `FROM-DOCS` |
| Docker | services `agent-amr`, `agent-arm`, `agent-qc` (no profile) | `VERIFIED (2026-12-18)` (healthy) |
| Logs | `journalctl -u robot-fleet-robot@robot_01 -f` · `docker compose logs -f agent-amr agent-arm agent-qc` | `FROM-DOCS` (COMMISSIONING L292) · `FROM-CONFIG` |
| Debug | driver state, no MQTT, nothing moves: `python3 robot_agent.py --config agents/robot_01_amr.json --check` | `FROM-DOCS` (COMMISSIONING L123) `NEEDS-HW` |
| Test communication | `mosquitto_sub -h <broker> -u <user> -P <password> -t 'robots/+/+/state' -v` (heartbeats) | `FROM-CONFIG` (topic from `mqtt_common.state_topic`) |
| Status | `python3 launch.py check robot_01` · in the stack: `docker compose exec agent-amr python3 -m simulation.tools.healthcheck agent robot_01/amr` | `FROM-DOCS` (README L215–217) `NEEDS-HW` · `FROM-CONFIG` |

## AG04 AMR subsystem agent

Where: `Task-Scheduler-Agent/`. Manual: [AG04 §E](../03_Agent_Documentation/Individual_Agent_Manuals/AG04_AMR_Subsystem_Agent.md#e-commands).

| Category | Command | Tag |
|---|---|---|
| Start | part of `python3 launch.py robot robot_01` | `FROM-DOCS` (README L288) `NEEDS-HW` |
| Stop / restart | as AG03 (unit `robot-fleet-robot@robot_01`) | `FROM-CONFIG` |
| Run standalone | `python3 robot_agent.py --config agents/robot_01_amr.json` · against a local ONIX stand-in: `python3 tools/onix_simulator.py` | `FROM-DOCS` `NEEDS-HW` · `VERIFIED` (help) |
| Docker | service `agent-amr` | `VERIFIED (2026-12-18)` |
| Logs | `docker compose logs -f agent-amr` · plant: `journalctl -u robot-fleet-robot@robot_01 -f` | `FROM-CONFIG` · `FROM-DOCS` |
| Debug | `python3 robot_agent.py --config agents/robot_01_amr.json --check` · one move without MQTT (**moves**): `… --run navigate manufacturing_1` | `FROM-DOCS` (COMMISSIONING L123, L127) `NEEDS-HW` |
| Test communication | real base, rest simulated: `python3 launch.py test --hardware agents/robot_01_amr.json` (**moves**) | `FROM-DOCS` (README L260) `NEEDS-HW` |
| Status | `python3 tools/amr_stations.py check` (exit 1 while poses are missing) · `python3 tools/amr_stations.py list` | `VERIFIED` (exit 1 today: three locations without a pose) |

## AG05 Arm subsystem agent

Where: `Task-Scheduler-Agent/`. Manual: [AG05 §E](../03_Agent_Documentation/Individual_Agent_Manuals/AG05_Arm_Subsystem_Agent.md#e-commands).

| Category | Command | Tag |
|---|---|---|
| Start | part of `python3 launch.py robot robot_01` · arm only (when the AMR Agent app drives the base): `python3 launch.py agents agents/robot_01_arm.json` | `FROM-DOCS` (README L288; amr-agent ReadMe L108) `NEEDS-HW` |
| Stop / restart | as AG03 | `FROM-CONFIG` |
| Run standalone | `python3 robot_agent.py --config agents/robot_01_arm.json` · against a local fake controller: `python3 offline_demo.py drivers` | `FROM-DOCS` `NEEDS-HW` · `VERIFIED` |
| Docker | service `agent-arm` | `VERIFIED (2026-12-18)` |
| Logs | `docker compose logs -f agent-arm` · plant: `journalctl -u robot-fleet-robot@robot_01 -f` | `FROM-CONFIG` · `FROM-DOCS` |
| Debug | `python3 tools/dobot_console.py --host <controller-ip> "RobotMode()" "GetErrorID()" "GetAngle()"` | `FROM-DOCS` (COMMISSIONING L191) `NEEDS-HW` |
| Test communication | `python3 robot_agent.py --config agents/robot_01_arm.json --check` · one pick without MQTT (**moves**): `… --run pick manufacturing_1` · real arm, rest simulated: `python3 launch.py test --hardware agents/robot_01_arm.json` | `FROM-DOCS` (README L259) `NEEDS-HW` |
| Status | `python3 tools/dobot_console.py --host <controller-ip> "RobotMode()"` (mode names in [AG05](../03_Agent_Documentation/Individual_Agent_Manuals/AG05_Arm_Subsystem_Agent.md)) | `FROM-DOCS` `NEEDS-HW` |

## AG06 QC conveyor agent

Where: `Task-Scheduler-Agent/` on the central server. Manual: [AG06 §E](../03_Agent_Documentation/Individual_Agent_Manuals/AG06_QC_Conveyor_Agent.md#e-commands).

| Category | Command | Tag |
|---|---|---|
| Start | `python3 launch.py agents agents/qc_01_conveyor.json` · service: `sudo systemctl enable --now robot-fleet-agent@qc_01_conveyor` | `FROM-DOCS` (README L311, L397) `NEEDS-HW` |
| Stop | Ctrl+C · `sudo systemctl stop robot-fleet-agent@qc_01_conveyor` | `FROM-CONFIG` |
| Restart | `sudo systemctl restart robot-fleet-agent@qc_01_conveyor` | `FROM-CONFIG` |
| Run standalone | TEST mode with a simulated Opta: `python3 launch.py test --conveyor` · the simulated Opta alone: `python3 tools/conveyor_sim.py --test` | `FROM-DOCS` (README L241) · `VERIFIED` (help) |
| Docker | service `agent-qc` (health: `qc_01/scanner` heartbeat) | `VERIFIED (2026-12-18)` |
| Logs | `journalctl -u robot-fleet-agent@qc_01_conveyor -f` · `docker compose logs -f agent-qc` | `FROM-CONFIG` |
| Debug | after clearing the belt: `python3 tools/fleetctl.py reset qc_01` | `FROM-DOCS` |
| Test communication | `mosquitto_sub -h <broker> -u <user> -P <password> -t autonomous/product/Transformation -v` (the Opta's verdicts) | `FROM-DOCS` (COMMISSIONING L218) `NEEDS-HW` |
| Status | `python3 tools/fleetctl.py status` (fleet and task snapshot, including `qc_01`) | `FROM-DOCS` |

## AG07 Conveyor Opta firmware

Where: the `conveyor_agent` checkout and the Arduino IDE (board package for the Opta). Manual: [AG07 §E](../03_Agent_Documentation/Individual_Agent_Manuals/AG07_Conveyor_Opta_Firmware.md#e-commands).

| Category | Command | Tag |
|---|---|---|
| Start | upload `arduino/opta_deploy_tcp_client_mqtt` (camera = TCP server) or `arduino/opta_deploy_tcp_server_mqtt` (camera = TCP client) with the Arduino IDE; the sketch starts at power-on | `FROM-DOCS` (conveyor README L169–173) `NEEDS-HW` |
| Stop | `STOP` on the USB serial console (motor off, state `STOPPED`); the sketches subscribe to no MQTT topic, so there is no remote stop | `FROM-DOCS` ([sketch L1145](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1145)) `NEEDS-HW` |
| Restart | `RESET` or `START` on the serial console (clears a fault unless the E-stop or the drive fault is still active; restarts from `STOPPED`) · or power-cycle | `FROM-DOCS` ([`requestReset` L449–465](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L449-L465)) `NEEDS-HW` **moves** |
| Run standalone | link test sketches: `arduino/opta_tcp_server_test` with `python python/tcp_test_client.py --host <Opta address>`, or `arduino/opta_tcp_client_test` with `python python/tcp_test_server.py` | `FROM-DOCS` (conveyor README L151–159) `NEEDS-HW` |
| Docker | none for the firmware; the twin's Opta model stands in for it in the simulation (service `twin`) | — |
| Logs | Arduino IDE Serial Monitor at 115200 baud (event lines `BOOT`, `FAULT`, `RESET`, `TRIGGER` …) | `FROM-DOCS` (`Serial.begin(115200)`) `NEEDS-HW` |
| Debug | serial `SIM 12.5;30.2;45.0;OK;` (inject a camera result in `WAIT_RESULT`) · `TRIG` (send the camera trigger) · `RECONNECT` · `HELP` | `FROM-DOCS` (sketch L1145–1148) `NEEDS-HW` |
| Test communication | fake camera: `python python/fake_camera.py --mode server` or `--mode client --host <Opta address>` · results: `python python/mqtt_monitor.py` (**the script holds hard-coded broker credentials**, see [Maintenance guide](../11_Developer_Reference/Maintenance_Guide.md#credentials-found-in-the-repositories)) | `FROM-DOCS` (conveyor README L170, L173, L194) `NEEDS-HW` |
| Status | serial `STATUS` (state, fault, sensors, counters) · `VERSION` (`OPTA-CONVEYOR 3.0` on `main`) · `PING` | `FROM-DOCS` `NEEDS-HW` |

## AG08 Central Reasoning Agent (orchestrator B)

Where: `central-reasoning-agent/`. Manual: [AG08 §E](../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md#e-commands).

| Category | Command | Tag |
|---|---|---|
| Start | `python3 -m central_agent.service` | `FROM-DOCS` (CRA README L104) `NEEDS-HW` for the real cell |
| Stop | Ctrl+C or SIGTERM (state is saved) · `sudo systemctl stop central-agent` | `FROM-DOCS` · `FROM-CONFIG` |
| Restart | `sudo systemctl restart central-agent` (the unit has `Restart=on-failure`) | `FROM-CONFIG` |
| Run standalone | offline training: `python3 train.py` (writes `knowledge.db`) · unit tests: `python3 -m pytest -q` | `FROM-DOCS` · `VERIFIED` (19 passed) |
| Docker | in the twin: `COMPOSE_PROFILES=central,llm ORCHESTRATOR=central docker compose up -d --build` (service `central`, no health check) | `FROM-DOCS` (simulation README L184) |
| Logs | `journalctl -u central-agent -f` · `docker compose logs -f central` | `FROM-CONFIG` |
| Debug | `python3 train.py --help` (training options) | `VERIFIED` |
| Test communication | `mosquitto_pub -h <broker> -t hmi/user_prompt -m "make 20 ABCD, rejects to waste_area, urgent"` and `mosquitto_sub -h <broker> -t 'cra/#' -v` | `FROM-DOCS` (CRA README L114, L116) |
| Status | `mosquitto_pub -h <broker> -t hmi/user_prompt -m "status"` | `FROM-DOCS` (CRA README L115) |

The CRA does not complete a job yet (four gaps in [AG08](../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md)).

## AG09 AMR Agent desktop app (`amr-agent`)

Where: `amr-agent/` (Windows: the same commands in PowerShell, `WINDOWS-UNTESTED`). Manual: [AG09 §E](../03_Agent_Documentation/Individual_Agent_Manuals/AG09_AMR_Agent_App.md#e-commands).

| Category | Command | Tag |
|---|---|---|
| Start | GUI: `python amr_agent.py` · scheduler link (**moves**): `python amr_agent.py scheduler --stations ../Task-Scheduler-Agent/stations.json` | `FROM-DOCS` (ReadMe L29, L89) `NEEDS-HW` |
| Stop | Ctrl+C in its terminal, or close the window | — |
| Restart | start it again | — |
| Run standalone | `python amr_agent.py status` · `python amr_agent.py watch` · `python amr_agent.py maps` | `FROM-DOCS` (ReadMe L61–65) `NEEDS-HW` |
| Docker | none | — |
| Logs | the terminal; set `LOG_LEVEL=DEBUG` before `scheduler` for more | `FROM-CONFIG` (read in `run_from_cli`) |
| Debug | unit tests without robot or broker: `python -m unittest test_scheduler_link -v` | `VERIFIED` (OK) |
| Test communication | link check, nothing moves: `python amr_agent.py scheduler --stations FILE --check` · find robots: `python amr_agent.py find` | `FROM-DOCS` (ReadMe L95, L59) `NEEDS-HW` |
| Status | `python amr_agent.py status` | `FROM-DOCS` (ReadMe L61) `NEEDS-HW` |

## AG10 Manipulator agent (`manipulator-agent`)

Where: `manipulator-agent/`. Manual: [AG10 §E](../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md#e-commands).

| Category | Command | Tag |
|---|---|---|
| Start (**moves**) | `python3 pick_runner.py --table-z <measured> --place -0.25 0.40 --cycles 0` · vision PC: `python3 foundationpose_mqtt.py` | `FROM-DOCS` (README L160, L99–104) `NEEDS-HW` |
| Stop | Ctrl+C in its terminal | — |
| Restart | start it again | — |
| Run standalone | fake robot, gripper and vision: `python3 pick_runner.py --dry-run --fake-vision demo` | `VERIFIED` (`[finished] 1 cycles, 0 failed`) |
| Docker | none | — |
| Logs | the terminal | — |
| Debug | read-only controller check: `python3 dobot_tcp.py --ip <controller-ip>` · gripper test (opens and closes): `python3 gripper.py --arm left` | `FROM-DOCS` (README L155–156) `NEEDS-HW` |
| Test communication | `python3 test_vision_mqtt.py` (no camera, no GPU) · `mosquitto_sub -h <broker> -t 'manipulator/#' -v` | `VERIFIED` · `FROM-CONFIG` |
| Status | the `manipulator/#` status topics (see [AG10 §D](../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md#d-communication)) | `FROM-CONFIG` |

## AG11 Nova 2 VLA controller (`dobot-nova2-vla-control`)

Where: `dobot-nova2-vla-control/`. Manual: [AG11 §E](../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md#e-commands).

| Category | Command | Tag |
|---|---|---|
| Start (**moves**) | `python -m nova2_vla shell` · one task: `python -m nova2_vla run "pick the object 'red_block' place the 'bin_A'"` | `FROM-DOCS` (README L244–246) `NEEDS-HW` |
| Stop | Ctrl+C | — |
| Restart | start it again | — |
| Run standalone | `python -m nova2_vla --dry-run run "pick the object 'red_block' place the 'bin_A'"` | `VERIFIED` (`=> DONE: red_block placed at bin_A …`) |
| Docker | none | — |
| Logs | one folder per task under `runs/` (the path is printed at the end: `log in runs/…`) | `VERIFIED` (dry run) |
| Debug | `python -m nova2_vla check` (GPU, packages, config, reach) · `python -m nova2_vla jog` (**moves**) | `FROM-DOCS` (README L107–115, L128–143) |
| Test communication | read-only controller connection: `python -m nova2_vla check --robot` | `FROM-DOCS` `NEEDS-HW` |
| Status | `python -m nova2_vla list` (known objects and places; exits 2 in dry run until `robot.table_z_m` is set) | `VERIFIED` (exit 2, expected) |

## AG12 Digital twin engine

Where: `Task-Scheduler-Agent/simulation/` (Docker) or `Task-Scheduler-Agent/` (outside Docker). Manual: [AG12 §E](../03_Agent_Documentation/Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md#e-commands).

| Category | Command | Tag |
|---|---|---|
| Start | `docker compose up -d` (the twin has no profile) | `VERIFIED (2026-12-18)` (as `up -d --no-build --wait`) |
| Stop | `docker compose stop twin` · whole stack: `docker compose down` | `FROM-CONFIG` · `FROM-DOCS` |
| Restart | `docker compose restart twin` (state restored from the `twin-state` volume) | `VERIFIED (2026-12-18)` |
| Run standalone | `RUN_MODE=test python3 -m simulation.twin.engine --config-dir simulation/config` (needs a broker) | `FROM-DOCS` (engine docstring L29) |
| Docker | service `twin` (exposes 3000, 4000, 7000, 29999, 30004 to the other containers) | `VERIFIED (2026-12-18)` |
| Logs | `docker compose logs -f twin` | `FROM-CONFIG` |
| Debug | fault injection: `docker compose exec broker mosquitto_pub -t sim/twin/control -m '{"cmd": "belt_jam", "on": true}'` | `FROM-CONFIG` |
| Test communication | `docker compose exec broker mosquitto_sub -t 'sim/twin/#' -v` (state, events, links, info) | `FROM-CONFIG` |
| Status | `docker compose ps twin` (healthy = the Dobot dashboard port 29999 accepts) | `FROM-CONFIG` (`ps` `VERIFIED` 2026-12-18) |

## AG13 Simulation GUI

Where: `Task-Scheduler-Agent/simulation/`. Manual: [AG13 §E](../03_Agent_Documentation/Individual_Agent_Manuals/AG13_Simulation_GUI.md#e-commands); buttons: [GUI operation manual](../09_Graphical_Manual/GUI_Operation_Manual.md).

| Category | Command | Tag |
|---|---|---|
| Start | with the stack, then open `http://127.0.0.1:8080` | `TESTED-SIM` 2026-12-18 |
| Stop | `docker compose stop gui` | `FROM-CONFIG` |
| Restart | `docker compose restart gui` | `FROM-CONFIG` |
| Run standalone | `RUN_MODE=test python3 -m simulation.gui.server --port 8080` | `FROM-DOCS` (server docstring L26) |
| Docker | service `gui` (port `GUI_PORT`, default 8080, bound to `GUI_BIND`, default 127.0.0.1) · mirror: service `gui-mirror` on 8081 | `VERIFIED (2026-12-18)` · `FROM-DOCS` `NEEDS-HW` |
| Logs | `docker compose logs -f gui` | `FROM-CONFIG` |
| Debug | the browser's developer console; the page's live updates come from the event stream `/events` ([app.js L518](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L518)) | `FROM-CONFIG` |
| Test communication | the GUI's **Links** panel (broker, scheduler, LLM, each heartbeat, each simulated device) | `TESTED-SIM` (GUI checks 2026-12-18) |
| Status | `curl -s http://127.0.0.1:8080/api/health` (no password needed for this path) | `FROM-CONFIG` |

## AG14 Recorder and KPI report

Where: `Task-Scheduler-Agent/simulation/` (Docker) or `Task-Scheduler-Agent/`. Manual: [AG14 §E](../03_Agent_Documentation/Individual_Agent_Manuals/AG14_Recorder_and_Report.md#e-commands).

| Category | Command | Tag |
|---|---|---|
| Start | with the stack (service `recorder`, no profile) | `VERIFIED (2026-12-18)` |
| Stop / restart | `docker compose stop recorder` · `docker compose restart recorder` | `FROM-CONFIG` |
| Run standalone | `RUN_MODE=test python3 -m simulation.recorder.recorder --db state/fleet.db` | `FROM-DOCS` (recorder docstring L36) |
| Docker | service `recorder`, database on the `recorder-data` volume (`/app/state/fleet.db`) | `VERIFIED (2026-12-18)` |
| Logs | `docker compose logs -f recorder` | `FROM-CONFIG` |
| Debug | `python3 -m simulation.tools.report state/fleet.db --json` | `FROM-DOCS` (report docstring L11) |
| Test communication | the recorder only subscribes; its health check reads the database heartbeat: `python3 -m simulation.tools.healthcheck sqlite /app/state/fleet.db` | `FROM-CONFIG` (compose L255) |
| Status | `docker compose exec recorder python3 -m simulation.tools.report /app/state/fleet.db` | `VERIFIED (2026-12-18)` |

## AG15 Test and health tools

These are one-shot tools; start, stop and restart do not apply. Manual: [AG15 §E](../03_Agent_Documentation/Individual_Agent_Manuals/AG15_Test_and_Health_Tools.md#e-commands); procedures: [Testing procedures](../11_Developer_Reference/Testing_Procedures.md).

| Category | Command | Tag |
|---|---|---|
| Run standalone | `python3 -m pytest -q tests/test_validation.py tests/test_scheduler.py tests/test_modes.py tests/test_locations.py tests/test_stations.py` | `VERIFIED` (73 passed) |
| Docker | `docker compose run --rm smoke` · `docker compose run --rm scenarios` | `VERIFIED (2026-12-18)` |
| Debug | one scenario: `docker compose run --rm scenarios python3 -m simulation.tools.scenarios grasp_failure_retry` | `FROM-DOCS` (simulation README L113) |
| Test communication | `TEST_MQTT_HOST=<broker> TEST_MQTT_USERNAME=<user> TEST_MQTT_PASSWORD=<password> pytest` | `FROM-DOCS` (README L418–419) |
| Status | `python3 -m simulation.tools.healthcheck --help` (kinds: `agent`, `scheduler`, `llm`, `http`, `sqlite`) | `VERIFIED` (help) |

## AG16 Launcher and operator tools

Where: `Task-Scheduler-Agent/`. Manual: [AG16 §E](../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md#e-commands).

| Category | Command | Tag |
|---|---|---|
| Start | `python3 launch.py server` · `robot robot_01` · `agents <file>` · `scanner qc_01` · `test` | `FROM-DOCS` (README L237–241, L282–311, L365) |
| Stop | Ctrl+C stops every program the launcher started (on Windows see [Windows commands](Windows_Commands.md)) | `FROM-DOCS` (README L407–408) |
| Restart | automatic for a crashed program; whole role: `sudo systemctl restart robot-fleet-server` (or the robot/agent unit) | `FROM-DOCS` (launcher docstring) · `FROM-CONFIG` |
| Run standalone | `python3 offline_demo.py -q` | `VERIFIED` (`11/11 scenarios passed`) |
| Docker | not used by the launcher (Docker is the simulation's route) | — |
| Logs | the launcher prefixes each program's lines with its name · services: `journalctl -u robot-fleet-server -f` | `FROM-DOCS` (README L399) |
| Debug | `python3 launch.py check` (EMQX login, publish/subscribe, Ollama, scheduler, agents) | `FROM-DOCS` (README L215) |
| Test communication | `python3 tools/fleetctl.py watch` · `python3 tools/fleetctl.py --test status` | `FROM-DOCS` (README L370–389) |
| Status | `python3 tools/fleetctl.py status` | `FROM-DOCS` (usage `VERIFIED`) |

## AG17 Operator mobile app (`robot_scheduler`, Flutter)

Where: `robot_scheduler/`. Not built or run during this work. Manual: [AG17 §E](../03_Agent_Documentation/Individual_Agent_Manuals/AG17_Operator_Mobile_App.md#e-commands).

| Category | Command | Tag |
|---|---|---|
| Start | `flutter run` (a connected phone or desktop) | `FROM-CONFIG` `NEEDS-HW` |
| Stop / restart | `q` / `R` in the `flutter run` terminal (Flutter's own keys) | `FROM-CONFIG` |
| Run standalone | `flutter pub get`, then `flutter build apk` or `flutter build windows` | `FROM-CONFIG` |
| Docker | none | — |
| Logs | the `flutter run` terminal | — |
| Debug | `flutter analyze` | `FROM-CONFIG` |
| Test communication | `mosquitto_sub -h <broker> -t hmi/user_prompt -v` (what the app sends) | `FROM-CONFIG` |
| Status | — (the app has no status command) | — |
