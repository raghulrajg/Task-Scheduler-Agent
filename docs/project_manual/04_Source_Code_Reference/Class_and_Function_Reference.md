# 4.3 Class and function reference

The complete class, method and function reference is split into one **generated** page per repository in [`Function_Reference/`](Function_Reference/). For each source file it lists every class, method and function with its line range (linked to GitHub at the documented commit), its inputs and return annotation, the functions of the same repository it calls, the MQTT topics it publishes or subscribes to, and the first sentence of its docstring.

<!-- BEGIN GENERATED: function-index -->
| Repository | Branch @ commit | Source files | Lines | Classes | Methods | Functions | Reference |
|---|---|---|---|---|---|---|---|
| Task-Scheduler-Agent | `claude/sim-hw-integration` @ `367b762` | 93 | 20,108 | 79 | 578 | 611 | [Task-Scheduler-Agent.md](Function_Reference/Task-Scheduler-Agent.md) |
| central-reasoning-agent | `main` @ `4b2ae3e` | 16 | 2,290 | 17 | 112 | 30 | [central-reasoning-agent.md](Function_Reference/central-reasoning-agent.md) |
| conveyor_agent | `main` @ `843a0d6` | 8 | 4,169 | 4 | 22 | 141 | [conveyor_agent.md](Function_Reference/conveyor_agent.md) |
| amr-agent | `main` @ `51665d8` | 5 | 4,068 | 31 | 254 | 58 | [amr-agent.md](Function_Reference/amr-agent.md) |
| manipulator-agent | `main` @ `ca758da` | 29 | 7,976 | 39 | 252 | 119 | [manipulator-agent.md](Function_Reference/manipulator-agent.md) |
| dobot-nova2-vla-control | `main` @ `a30bb13` | 34 | 5,145 | 67 | 191 | 129 | [dobot-nova2-vla-control.md](Function_Reference/dobot-nova2-vla-control.md) |
| robot_scheduler | `main` @ `87a9610` | 3 | 496 | 11 | 23 | 0 | [robot_scheduler.md](Function_Reference/robot_scheduler.md) |
| **Total** | | **188** | **44,252** | **248** | **1432** | **1088** | |
<!-- END GENERATED -->

## How the reference is produced

- Python files are parsed with the standard `ast` module; C++ sketches (`*.ino`), Dart and JavaScript files with regular expressions (functions and classes only).
- "Calls in this repository" is static analysis: calls through variables, callbacks or `getattr` are not seen.
- Default values that look like credentials are shown as `…` (pattern `secret_name_pattern` in `tools/manual_config.json`), so no secret is reproduced.
- `tools/symbols.json` holds the same data in machine-readable form; `tools/check_manual.py` uses it to confirm that every line reference in the manual points inside the named file.

## Most important entry points

| Agent | Entry point | Main classes and functions |
|---|---|---|
| AG01 Reasoning Agent | [`reasoning_agent.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py) | `ReasoningAgent`, `ReasoningAgent._work`; `validate_instruction` ([`validation.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py)) |
| AG02 Task Scheduler | [`scheduler_service.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py) | `TaskScheduler` ([`scheduler.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py)): `submit_instruction`, `on_robot_status`, `tick`, `_try_dispatch`, `_on_done`, `_on_failure`; `RobotRegistry.try_claim`; `decompose_pick_qc_route` |
| AG03 Robot agent | [`robot_agent.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py) | `RobotAgent`, `create_driver` ([`drivers/__init__.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/__init__.py)), `Driver` base class ([`drivers/base.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py)) |
| AG04–AG06 drivers | [`drivers/onix.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py), [`drivers/dobot.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py), [`drivers/conveyor.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py) | one driver class each |
| AG08 CRA | [`central_agent/service.py`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py) | `Service`, `CentralAgent` ([`brain.py`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py)), `RobotSkillModel`, `QLearner` ([`learning.py`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py)) |
| AG10 Manipulator | [`pick_runner.py`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py) | `PickRunner.cycle`; `DobotTCP` ([`dobot_tcp.py`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py)); vision side `main` ([`foundationpose_mqtt.py`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/foundationpose_mqtt.py)) |
| AG11 VLA | [`nova2_vla/cli.py`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py) | `PickPlaceCell` ([`pipeline.py`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py)) |
| AG12 Twin | [`simulation/twin/engine.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py) | `TwinEngine` and `TwinEngine.control`; `World` ([`world.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py)); emulators `TwinOnix` ([`onix.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/onix.py)), `DobotEmulator` ([`dobot.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/dobot.py)), `FeedbackServer` ([`feedback.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py)); `Noise`, `Persister` |
| AG13 GUI | [`simulation/gui/server.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py) | `Hub` (MQTT side), `Handler` (`do_GET`, `do_POST`, `_sse`, `_authorized`), `build_links`; front end [`static/app.js`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js) |

The exact class and function names in this table are checked against `tools/symbols.json` by `tools/check_manual.py`.
