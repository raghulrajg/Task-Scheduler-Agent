# GitHub repository inventory

Seven repositories make up the robot cell. All seven were cloned and inspected on 2026-12-26 with the session's GitHub access, which can read and push to every one of them. None was inaccessible.

Facts on this page were read from the code at the commits named below, and from the GitHub REST API (visibility, default branch, branch protection, workflow runs). Nothing here is assumed from documentation alone.

## 1. The repositories

| Key | Repository | Visibility | Default branch (commit inspected) | Technology | What it does |
|---|---|---|---|---|---|
| TSA | [raghulrajg/Task-Scheduler-Agent](https://github.com/raghulrajg/Task-Scheduler-Agent) | public | `main` (`a8ce4e4`) | Python 3 (paho-mqtt 2), Docker Compose, HTML/JS GUI | Task scheduler, robot agents (AMR, arm, QC), natural-language reasoning agent, the MQTT conventions (`mqtt_common.py`, `config.py`), and the Docker digital twin of the whole cell (`simulation/`) |
| CRA | raghulrajg/central-reasoning-agent | **private** | `main` (`4b2ae3e`) | Python 3 (paho-mqtt 1 or 2) | Central Reasoning Agent: turns goals ("make 6 ABCD") into jobs, dispatches robot tasks itself (`ORCHESTRATOR=central`), learns per-robot reliability, supervises the conveyor camera |
| CONV | [raghulrajg/conveyor_agent](https://github.com/raghulrajg/conveyor_agent) | public | `main` (`843a0d6`) | Arduino C++ for the Arduino Opta (4 sketches), Python PC tools | Conveyor controller: reads the Hikrobot camera over TCP, drives the belt and lamps, publishes each verdict on MQTT; PC tools emulate the camera and watch MQTT |
| AMR | [raghulrajg/amr-agent](https://github.com/raghulrajg/amr-agent) | public | `main` (`51665d8`) | Python 3 (Tk GUI, paho-mqtt 2) | Desktop client for the ONIX AMR, and `scheduler_link.py`, which serves the scheduler's AMR task topic |
| MANIP | [raghulrajg/manipulator-agent](https://github.com/raghulrajg/manipulator-agent) | public | `main` (`ca758da`) | Python 3 (paho-mqtt 1 or 2) | Dobot Nova 2 pick pipeline: kinematics, pick runner, gripper, vision-pose exchange over MQTT (`manipulator/*` topics) |
| VLA | raghulrajg/dobot-nova2-vla-control | **private** | `main` (`a30bb13`) | Python ≥ 3.10 package (`pyproject.toml`), git submodule `third_party/manipulator-agent` | Vision-language-action control of the Nova 2 (data collection, twin, LeRobot policy in the optional `[vla]` extra) |
| APP | [raghulrajg/robot_scheduler](https://github.com/raghulrajg/robot_scheduler) | public | `main` (`87a9610`) | Flutter / Dart (Android, iOS, desktop, web) | Operator app: login and registration, then sends plain-text prompts to `hmi/user_prompt` |

## 2. Build, test and CI state before this work

| Key | Dependencies | Docker | Tests found | GitHub Actions before | Baseline result (2026-12-26, Ubuntu 24.04, Python 3.12) |
|---|---|---|---|---|---|
| TSA | `requirements.txt`, `requirements-dev.txt`, `amr_tools/requirements.txt` | `simulation/Dockerfile`, `docker-compose.yml` (+ GPU and mirror overlays), Mosquitto config | 27 test files (pytest) | none | 316 passed, 6 skipped with Mosquitto installed (the 6 need a MiR emulator URL); 289 passed, 33 skipped without Mosquitto |
| CRA | `requirements.txt` | none in the repo (TSA's compose builds it as the `central` service) | `tests/test_agent.py` | none | 19 passed |
| CONV | `python/requirements.txt` (paho-mqtt) | none | none on `main` (a host test harness exists only on branch `claude/multi-product-switch-v1citz`) | none | the 4 Python tools parse; sketches not compiled that day (the Arduino download host was blocked in this sandbox); on 2026-12-27, with the host allowed, all 4 compile for the Opta |
| AMR | `requirements.txt` | none | `test_scheduler_link.py` | none | 56 passed |
| MANIP | `requirements.txt` | none | 4 test files | none | 17 passed, **1 error**: `test_pick_runner.py::test_real_broker` asked for a pytest fixture `host` that did not exist |
| VLA | `pyproject.toml` (`[dev]`, `[vla]` extras) | none | 5 test files | `tests.yml` (push and pull request, Python 3.12, `pytest -q`); last run on `main` succeeded | 75 passed |
| APP | `pubspec.yaml` / `pubspec.lock` | none | `test/widget_test.dart` | none | **`flutter analyze` error**: the test was the Flutter template, referring to a `MyApp` class that does not exist (the root widget is `RobotFleetApp`); `flutter test` could not compile |

Static analysis baseline (Ruff 0.16.9, no configuration in any repository): the rules for syntax errors and undefined names (`E9, F63, F7, F82`) find nothing in any repository. Ruff's default rule set finds 816 (TSA), 181 (CRA), 10 (CONV), 126 (AMR), 85 (MANIP) and 215 (VLA) style issues, and `ruff format --check` would reformat 85 of TSA's 97 files. CI therefore enforces only the error rules; style and formatting are not enforced, because enforcing them would mean reformatting working code ([CI/CD testing guide](CI_CD_TESTING_GUIDE.md#5-what-is-deliberately-not-enforced)).

## 3. Branch protection

The REST API reports `protected: false` for `main` in all seven repositories. Nothing was changed. The checks that could be made required are listed in [GitHub Actions architecture § 5](GITHUB_ACTIONS_ARCHITECTURE.md#5-status-checks-and-branch-protection); turning protection on is the owner's decision.

## 4. How the repositories depend on each other

There are no package dependencies between the repositories (no repository installs another), with one exception: VLA includes MANIP as a git submodule. The other couplings are run-time interfaces:

| From | To | Interface | Pinned how |
|---|---|---|---|
| TSA scheduler | robot agents (TSA `robot_agent.py`, AMR `scheduler_link.py`) | MQTT `robots/<id>/<subsystem>/task` and `/status`, heartbeat on `/state` | message contract in TSA [`mqtt_contracts.py`](MQTT_MESSAGE_CONTRACTS.md) |
| CRA | the same robot agents | the same task and status topics | same contract; the CRA's plan does not yet include the conveyor load and unload steps ([gap G2](MQTT_COMMUNICATION_ARCHITECTURE.md#7-gaps-found-and-what-was-done)) |
| Opta firmware (CONV) | TSA QC agent, CRA conveyor supervisor | MQTT `autonomous/product/Transformation` | JSON format documented in the sketch; the TSA twin emulates it |
| APP | TSA reasoning agent or CRA | MQTT `hmi/user_prompt`, plain text | none (no version field) |
| TSA `docker-compose.yml` | CRA source | build context `${CENTRAL_AGENT_DIR:-../../central-reasoning-agent}` | whatever checkout is next to TSA |
| VLA | MANIP | git submodule `third_party/manipulator-agent` | submodule commit (`ca758da`) |

## 5. Work branches

Every repository has a local branch `claude/ci-mqtt-validation`, made from `origin/main` at the commit in § 1. The new workflows, tests and fixes are on those branches. **Nothing has been pushed.** A workflow only counts as running on GitHub once its branch has been pushed and a run has been observed; [GitHub Actions architecture § 7](GITHUB_ACTIONS_ARCHITECTURE.md#7-what-has-and-has-not-run-on-github) records that state.
