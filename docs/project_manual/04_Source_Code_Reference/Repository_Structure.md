# 4.1 Repository structure

The cell's software lives in seven GitHub repositories. The table and trees below are **generated** from the checked-out commits by `tools/gen_reference.py`; run it again after the code changes (see [Maintenance guide](../11_Developer_Reference/Maintenance_Guide.md#updating-this-manual)).

| Repository | Short name in links | Language | What it contains | Manual chapters |
|---|---|---|---|---|
| `raghulrajg/Task-Scheduler-Agent` | TSA | Python, JavaScript (GUI) | Reasoning Agent, Task Scheduler, robot agents and drivers, launcher, deployment files, the Docker digital twin, GUI, recorder, tests | AG01–AG06, AG12–AG16 |
| `raghulrajg/central-reasoning-agent` | CRA | Python | Central Reasoning Agent (alternative orchestrator), its simulator and tests | AG08 |
| `raghulrajg/conveyor_agent` | CONV | C++ (Arduino sketches), Python helpers | Opta firmware variants, fake camera, TCP test tools, MQTT monitor | AG07 |
| `raghulrajg/amr-agent` | AMR | Python | ONIX AMR desktop app and CLI, alternative AMR subsystem agent | AG09 |
| `raghulrajg/manipulator-agent` | MANIP | Python | Vision-guided pick program (arm side and vision PC side), kinematics, gripper, fakes | AG10 |
| `raghulrajg/dobot-nova2-vla-control` | VLA | Python | VLA / scripted pick-and-place controller (includes manipulator-agent as a submodule) | AG11 |
| `raghulrajg/robot_scheduler` | APP | Dart (Flutter) | Operator mobile/desktop app | AG17 |

## Baseline commits

<!-- BEGIN GENERATED: baseline -->
| Repository | Local checkout | Branch documented | Commit | Commit date |
|---|---|---|---|---|
| [Task-Scheduler-Agent](https://github.com/raghulrajg/Task-Scheduler-Agent) | `/home/user/raghulrajg/task-scheduler-agent` | `claude/sim-hw-integration` | [`367b762`](https://github.com/raghulrajg/Task-Scheduler-Agent/commit/367b7622cb903918a2052c739a37d2c150dc50e0) | 2026-12-19 |
| [central-reasoning-agent](https://github.com/raghulrajg/central-reasoning-agent) | `/home/user/central-reasoning-agent` | `main` | [`4b2ae3e`](https://github.com/raghulrajg/central-reasoning-agent/commit/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015) | 2026-11-09 |
| [conveyor_agent](https://github.com/raghulrajg/conveyor_agent) | `/home/user/raghulrajg/conveyor_agent` | `main` | [`843a0d6`](https://github.com/raghulrajg/conveyor_agent/commit/843a0d6a7ec60c282dba906b2ffc4b2aa322a988) | 2026-10-12 |
| [amr-agent](https://github.com/raghulrajg/amr-agent) | `/home/user/raghulrajg/amr-agent` | `main` | [`51665d8`](https://github.com/raghulrajg/amr-agent/commit/51665d8b7312df199f31b1cc06a8711aaf02ce76) | 2026-11-03 |
| [manipulator-agent](https://github.com/raghulrajg/manipulator-agent) | `/home/user/raghulrajg/manipulator-agent` | `main` | [`ca758da`](https://github.com/raghulrajg/manipulator-agent/commit/ca758da3df78e46c3b4afb24cad7c5dca24432db) | 2026-10-18 |
| [dobot-nova2-vla-control](https://github.com/raghulrajg/dobot-nova2-vla-control) | `/home/user/dobot-nova2-vla-control` | `main` | [`a30bb13`](https://github.com/raghulrajg/dobot-nova2-vla-control/commit/a30bb13ab8dd86e1f9c1139fec31265a93ab4830) | 2026-12-20 |
| [robot_scheduler](https://github.com/raghulrajg/robot_scheduler) | `/home/user/raghulrajg/robot_scheduler` | `main` | [`87a9610`](https://github.com/raghulrajg/robot_scheduler/commit/87a96102745dddee7678a397c6c6f596bf2bd578) | 2026-10-13 |
<!-- END GENERATED -->

## Directory trees

<!-- BEGIN GENERATED: repo-structure -->
#### Task-Scheduler-Agent

Branch `claude/sim-hw-integration` at [`367b762`](https://github.com/raghulrajg/Task-Scheduler-Agent/tree/367b7622cb903918a2052c739a37d2c150dc50e0) (2026-12-19), 165 tracked files. Counts are tracked files only; build output, virtual environments and submodule contents are not counted.

```text
Task-Scheduler-Agent/
├── agents/                               7 files     158 lines
│   ├── examples/                         2 files      47 lines
├── amr_tools/                            8 files    3325 lines
│   ├── maps/                             1 files       1 lines
├── deploy/                              13 files     211 lines
│   ├── emqx/                             1 files      37 lines
│   ├── mosquitto/                        2 files      59 lines
│   ├── systemd/                          4 files      88 lines
│   ├── windows/                          6 files      27 lines
├── docs/                                 2 files     435 lines
├── drivers/                             12 files    2443 lines
├── simulation/                          55 files    8267 lines
│   ├── config/                          14 files     410 lines
│   ├── docs/                            12 files    2764 lines
│   ├── gui/                              5 files    1256 lines
│   ├── mosquitto/                        1 files      22 lines
│   ├── recorder/                         2 files     309 lines
│   ├── tools/                            6 files    1338 lines
│   ├── twin/                             8 files    1528 lines
├── tests/                               29 files    5155 lines
├── tools/                               11 files    1498 lines
├── .dockerignore                             9 lines
├── .env.example                             35 lines
├── .gitattributes                           14 lines
├── .gitignore                               19 lines
├── LICENSE                                 674 lines
├── README.md                               840 lines
├── allocator.py                             42 lines
├── config.py                               110 lines
├── launch.py                               454 lines
├── manual_runner.py                         79 lines
├── modes.py                                 22 lines
├── mqtt_client.py                          111 lines
├── mqtt_common.py                          117 lines
├── offline_demo.py                         454 lines
├── pytest.ini                                2 lines
├── reasoning_agent.py                      234 lines
├── requirements-dev.txt                      3 lines
├── requirements.txt                          3 lines
├── robot_agent.py                          387 lines
├── robot_registry.py                       314 lines
├── robots_metadata.json                     68 lines
├── scheduler.py                            688 lines
├── scheduler_service.py                    140 lines
├── site.json                                35 lines
├── stations.json                            59 lines
├── stations.py                             169 lines
├── task_decomposer.py                      143 lines
├── validation.py                           158 lines
```

#### central-reasoning-agent

Branch `main` at [`4b2ae3e`](https://github.com/raghulrajg/central-reasoning-agent/tree/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015) (2026-11-09), 23 tracked files. Counts are tracked files only; build output, virtual environments and submodule contents are not counted.

```text
central-reasoning-agent/
├── central_agent/                       13 files    1964 lines
├── deploy/                               1 files      16 lines
├── tests/                                2 files     201 lines
├── .env.example                             22 lines
├── .gitignore                                8 lines
├── LICENSE                                 674 lines
├── README.md                               161 lines
├── fleet.json                              159 lines
├── requirements.txt                          4 lines
├── train.py                                123 lines
```

#### conveyor_agent

Branch `main` at [`843a0d6`](https://github.com/raghulrajg/conveyor_agent/tree/843a0d6a7ec60c282dba906b2ffc4b2aa322a988) (2026-10-12), 11 tracked files. Counts are tracked files only; build output, virtual environments and submodule contents are not counted.

```text
conveyor_agent/
├── arduino/                              4 files    3184 lines
│   ├── opta_deploy_tcp_client_mqtt/      1 files    1270 lines
│   ├── opta_deploy_tcp_server_mqtt/      1 files    1270 lines
│   ├── opta_tcp_client_test/             1 files     319 lines
│   ├── opta_tcp_server_test/             1 files     325 lines
├── python/                               5 files     986 lines
├── LICENSE                                 674 lines
├── README.md                               236 lines
```

#### amr-agent

Branch `main` at [`51665d8`](https://github.com/raghulrajg/amr-agent/tree/51665d8b7312df199f31b1cc06a8711aaf02ce76) (2026-11-03), 10 tracked files. Counts are tracked files only; build output, virtual environments and submodule contents are not counted.

```text
amr-agent/
├── .env.example                             17 lines
├── .gitignore                               19 lines
├── LICENSE                                 674 lines
├── ReadMe.md                               149 lines
├── amr_agent.py                            208 lines
├── amr_client.py                           662 lines
├── amr_gui.py                             1424 lines
├── requirements.txt                          5 lines
├── scheduler_link.py                      1074 lines
├── test_scheduler_link.py                  700 lines
```

#### manipulator-agent

Branch `main` at [`ca758da`](https://github.com/raghulrajg/manipulator-agent/tree/ca758da3df78e46c3b4afb24cad7c5dca24432db) (2026-10-18), 35 tracked files. Counts are tracked files only; build output, virtual environments and submodule contents are not counted.

```text
manipulator-agent/
├── Docs/                                 2 files   27253 lines
├── Helpers scripts/                      5 files     535 lines
├── scservo_sdk/                          8 files    1117 lines
├── .gitignore                               18 lines
├── LICENSE                                 674 lines
├── README.md                               535 lines
├── dobot_tcp.py                            287 lines
├── fake_dobot.py                           183 lines
├── fk_from_joints.py                        69 lines
├── foundationpose_mqtt.py                 2102 lines
├── gripper.py                              211 lines
├── ik_from_pose.py                         247 lines
├── manipulator_agent.py                    308 lines
├── manipulator_kinematics.py               455 lines
├── mqtt_link.py                            272 lines
├── pick_from_pose.py                       143 lines
├── pick_runner.py                          444 lines
├── requirements.txt                          4 lines
├── simulate_pick.py                        289 lines
├── test_ik_random.py                       333 lines
├── test_manipulator.py                     234 lines
├── test_pick_runner.py                     464 lines
├── test_vision_mqtt.py                     283 lines
```

#### dobot-nova2-vla-control

Branch `main` at [`a30bb13`](https://github.com/raghulrajg/dobot-nova2-vla-control/tree/a30bb13ab8dd86e1f9c1139fec31265a93ab4830) (2026-12-20), 46 tracked files. Counts are tracked files only; build output, virtual environments and submodule contents are not counted.

```text
dobot-nova2-vla-control/
├── .github/                              1 files      14 lines
│   ├── workflows/                        1 files      14 lines
├── config/                               2 files      85 lines
├── docs/                                 1 files     112 lines
├── nova2_vla/                           29 files    4219 lines
│   ├── data/                             2 files     157 lines
│   ├── perception/                       4 files     670 lines
│   ├── policy/                           3 files     146 lines
│   ├── robot/                            7 files     807 lines
├── objects/                              2 files      54 lines
│   ├── example_part/                     1 files       7 lines
├── tests/                                5 files     926 lines
├── third_party/                          1 files       0 lines
├── .gitignore                                9 lines
├── .gitmodules                               3 lines
├── README.md                               352 lines
├── pyproject.toml                           35 lines
├── requirements.txt                          7 lines
```

#### robot_scheduler

Branch `main` at [`87a9610`](https://github.com/raghulrajg/robot_scheduler/tree/87a96102745dddee7678a397c6c6f596bf2bd578) (2026-10-13), 132 tracked files. Counts are tracked files only; build output, virtual environments and submodule contents are not counted.

```text
robot_scheduler/
├── android/                             19 files     275 lines
│   ├── app/                             14 files     199 lines
│   ├── gradle/                           1 files       5 lines
├── ios/                                 40 files    1273 lines
│   ├── Flutter/                          3 files      26 lines
│   ├── Runner.xcodeproj/                 5 files     786 lines
│   ├── Runner.xcworkspace/               3 files      23 lines
│   ├── Runner/                          27 files     392 lines
│   ├── RunnerTests/                      1 files      12 lines
├── lib/                                  2 files     466 lines
├── linux/                               10 files     467 lines
│   ├── flutter/                          4 files     137 lines
│   ├── runner/                           4 files     201 lines
├── macos/                               28 files    1906 lines
│   ├── Flutter/                          3 files      14 lines
│   ├── Runner.xcodeproj/                 3 files     854 lines
│   ├── Runner.xcworkspace/               2 files      15 lines
│   ├── Runner/                          18 files    1004 lines
│   ├── RunnerTests/                      1 files      12 lines
├── test/                                 1 files      30 lines
├── web/                                  7 files     192 lines
│   ├── icons/                            4 files      97 lines
├── windows/                             18 files    1189 lines
│   ├── flutter/                          4 files     158 lines
│   ├── runner/                          12 files     906 lines
├── .gitignore                               45 lines
├── .metadata                                45 lines
├── LICENSE                                 674 lines
├── README.md                                17 lines
├── analysis_options.yaml                    28 lines
├── pubspec.lock                            426 lines
├── pubspec.yaml                             93 lines
```
<!-- END GENERATED -->

## Where to find what (TSA)

| Need | Location |
|---|---|
| Change locations, products, timeouts, retries | `site.json` |
| Add or change a robot or subsystem | `robots_metadata.json` and `agents/<robot>_<subsystem>.json` |
| AMR coordinates of a location | `stations.json` (tool: `tools/amr_stations.py`) |
| Broker, LLM, run mode, confirmation | `.env` (template: `.env.example`), read by `config.py` |
| A new device type | a new driver in `drivers/` registered in `drivers/__init__.py` (decision D3) |
| Start-on-boot services | `deploy/systemd/`; Windows launchers `deploy/windows/` |
| Broker access control examples | `deploy/emqx/acl.conf.example`, `deploy/mosquitto/` |
| Digital twin, GUI, recorder, scenarios | `simulation/` (`docker-compose.yml`, `twin/`, `gui/`, `recorder/`, `tools/`, `config/`) |
| Tests | `tests/` (pytest; `pytest.ini` at the root) |
