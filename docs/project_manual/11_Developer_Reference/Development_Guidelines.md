# 11.1 Development guidelines

These are the rules the project already works by. They come from the knowledge base's instructions for developers and AI agents (KB 11 §3–§6). Each one was checked against the code where that was possible, and the check is linked. Nothing here is a new rule. Where the code does not follow a documented rule, the gap is stated and listed in [Discrepancies](../13_Appendices/Discrepancies.md).

## 1. Where to work

| Repository | Start from | Notes |
|---|---|---|
| Task-Scheduler-Agent | `master` for deployment fixes; `simulation` for twin and GUI work; `claude/multi-product-switch-v1citz` for product-switch work | `main` is the GitHub default branch but stale since 2026-09-15 and has a committed `.env` with credentials (KB C6). The KB says never to build on it. Its replacement is an owner decision (roadmap A4). |
| conveyor_agent | `claude/multi-product-switch-v1citz` for firmware changes (FW 3.1); `main` holds FW 3.0 | — |
| central-reasoning-agent | `claude/project-thread-3cz9ue` (the local-LLM brain, open PR [#1](https://github.com/raghulrajg/central-reasoning-agent/pull/1)) | `main` holds the RL-and-rules version |
| amr-agent, manipulator-agent, dobot-nova2-vla-control, robot_scheduler | `main` | dobot-nova2-vla-control is the only repository with CI |

**Process** (KB 11 §3, a project instruction proposed on 2026-10-13):

1. Branch from the right base.
2. Open a **draft** pull request.
3. Get its tests passing before asking for review.

Merging is the owner's decision. The open pull requests on 2026-12-21 are listed in [Project status](../12_AI_Agent_Knowledge/PROJECT_STATUS.md).

## 2. Languages and versions

| Part | Language | Version facts | Source |
|---|---|---|---|
| Task Scheduler, CRA, AMR, manipulator, VLA | Python | All 92 Python files of Task-Scheduler-Agent parse with the Python 3.9 grammar (checked 2026-12-21 with `ast.parse(..., feature_version=(3, 9))`, a syntax-level check only). The Docker image uses `python:3.12-slim`. The VLA package needs Python ≥ 3.10 and its CI runs 3.12. The tests in this manual ran on Python 3.13 | [Dockerfile L3](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/Dockerfile#L3), [VLA pyproject.toml L10](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/pyproject.toml#L10), [tests.yml L10–12](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/.github/workflows/tests.yml#L10-L12) |
| MQTT client library | Python | `paho-mqtt>=2.0,<3` in Task-Scheduler-Agent and amr-agent; `>=1.6` in the CRA, the conveyor tools and the manipulator agent. Aligning them is roadmap item G | [TSA requirements.txt](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/requirements.txt), [CRA requirements.txt](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/requirements.txt) |
| Opta firmware | Arduino C++ (Mbed OS Opta core, M7) | FW 3.0 on `main`, 3.1 on the branch | [sketch L127](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L127) |
| Operator app | Dart / Flutter | SDK `^3.12.2`, `flutter_lints ^6.0.0`; not built during this work | [pubspec.yaml](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/pubspec.yaml) |
| Simulation GUI | JavaScript, HTML, CSS | No build step; served as static files by `simulation/gui/server.py` | [simulation/gui/static](https://github.com/raghulrajg/Task-Scheduler-Agent/tree/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static) |

No repository configures a linter or formatter for Python (no `ruff`, `flake8`, `black` or pre-commit files were found). The Flutter app uses `analysis_options.yaml`.

## 3. Code conventions

| Convention (KB 11 §4) | Evidence in the code |
|---|---|
| Every module starts with a docstring that explains *why* | e.g. [scheduler.py L1–52](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L1-L52) |
| Entry points call `modes.apply_cli_mode()` **before** `import config`, so `--test` is seen in time | [scheduler_service.py L29–31](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L29-L31), [robot_agent.py L52–54](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L52-L54), [reasoning_agent.py L40–42](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L40-L42) |
| Topics are built with `config.topic(NAME)`, which adds the `sim/` prefix in TEST mode. Never write `sim/` or a root topic by hand | [config.py L46–57](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L46-L57) (base names at [L90–96](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L90-L96)) |
| MQTT callbacks are wrapped with `mqtt_common.guarded`; long work runs in worker threads, never inside a paho callback | [mqtt_common.py L105](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L105) |
| A driver returns `done()`, `failed()` or `cancelled()` and reports health with `robot_state(...)` | [drivers/base.py L24–48](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L24-L48) |
| Configuration lives in JSON files and `.env`; secrets appear in agent configs only as `"${VAR}"` | Only the MiR example uses it (`${MIR_USERNAME}`, `${MIR_PASSWORD}`). The ONIX driver keeps an API key as a constant in the code; see [Maintenance guide](Maintenance_Guide.md#credentials-found-in-the-repositories) |
| Tests use pytest with fakes: `fake_dobot.py`, `fake_ur.py`, `fake_amr.py`, `FakeMQTT`, `Clock` | [tests/conftest.py L23, L44](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/conftest.py#L23-L44) |
| READMEs are operating manuals; update them with every change in behaviour | the TSA README §11 troubleshooting table is an example: [L788–815](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L788-L815) |
| The two Opta deploy sketches stay identical except `OPTA_IS_TCP_SERVER` and the committed `USE_MQTT`; bump `FW_VERSION` with every change | **Not so on `main`**: the sketches also differ at L134 and L136–137 (camera and Opta network settings), L150–151 (settings with credentials; values not reproduced) and L216 (`CAMERA_BOOT_GRACE_MS`: 45000 in the client sketch, 15000 in the server sketch). See [Discrepancies](../13_Appendices/Discrepancies.md) |

## 4. Constraints that must be kept

These seven come from KB 11 §5. Each is implemented in the code linked here; breaking one breaks other parts of the system.

| # | Constraint | Implemented in |
|---|---|---|
| 1 | The robot MQTT contract: `robots/<id>/<sub>/task`, `…/status` (`accepted`, `running`, `done`, `failed`, `cancelled`), `…/state` (retained heartbeat with last will), and the Opta's JSON on `autonomous/product/Transformation`. The firmware, agents, CRA and twin all depend on it | [robot_agent.py L9–16](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L9-L16); [Topic reference](../02_System_Architecture/Communication_Architecture.md) |
| 2 | Fail-closed QC, exact in-flight matching, sticky carrier, verified arrival, and the base-at-zone check for the arm | [scheduler.py L406–443](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L406-L443), [L164–170](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L164-L170), [robot_agent.py L170–195](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L170-L195) |
| 3 | TEST/REAL isolation: `sim/` prefix, `-test` client ids, a separate state file. Simulated drivers and the twin refuse REAL mode | [config.py L46–52](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L46-L52), [L86–87](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L86-L87), [robot_agent.py L347–350](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L347-L350) |
| 4 | LLM output is validated against the site's locations before anything reaches a robot; operator confirmation stays available | [validation.py L114–156](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L114-L156), [reasoning_agent.py L189–204](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L189-L204) |
| 5 | Local LLM only (Ollama). No cloud LLM back-ends (owner decision 2026-11-09) | [reasoning_agent.py](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py) |
| 6 | Software is not the safety system. Never remove a check because "the hardware will handle it", and never claim a software change makes the cell safe | [COMMISSIONING L15–32](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L15-L32) |
| 7 | The Opta never stops the belt because of a network problem; MQTT is a queued output | [Opta sketch](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino) |

## 5. Changing a module safely

1. Read the module's docstring and the matching README section first.
2. Make the smallest change. Keep public function names and payload fields.
3. If a contract has to change, change every consumer in the same series of pull requests: scheduler, drivers, CRA, twin, Opta, GUI. Document the change in the topic reference.
4. Keep the coupled values consistent:
   - QC: `timeout_s` + `exit_travel_s` (60 + 8 s, [qc_01_conveyor.json L15–16](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/agents/qc_01_conveyor.json#L15-L16)) must stay below `quality_check` in `site.json` (90 s, [site.json L15–22](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/site.json#L15-L22)).
   - AMR: the ONIX `mission_timeout_s` (280 s, [onix.py L157](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L157)) must stay below `navigate` (300 s).
5. The persisted scheduler state has `STATE_VERSION = 2` ([scheduler.py L78](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L78)). If its shape changes, raise the version and handle old files.
6. Never commit `.env`, credentials, HAR captures or `knowledge.db`.
7. Do not change hardware values (addresses, poses, joint angles, timings) without a measured value from the owner.
8. Update the README, the knowledge base (status, contracts, decisions) and this manual ([Maintenance guide](Maintenance_Guide.md#updating-this-manual)).

## 6. Adding a device driver

KB 11 §4 gives the pattern. The files named here all exist.

```mermaid
flowchart LR
    A["drivers/&lt;name&gt;.py<br/>subclass of drivers.base.Driver"] --> B["create_driver branch<br/>drivers/__init__.py"]
    B --> C["agents/examples/&lt;name&gt;.json<br/>secrets as ${VAR}"]
    C --> D["tests/fake_&lt;device&gt;.py<br/>+ tests/test_&lt;name&gt;.py"]
    D --> E["README: driver table<br/>and troubleshooting rows"]
    E --> F["robots_metadata.json /<br/>site.json capabilities"]
    class A,B,C,D,E,F impl
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
```

*Figure: Steps to add a driver. Base class [drivers/base.py L48](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L48); factory [drivers/__init__.py L34](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/__init__.py#L34); existing fakes in [tests/](https://github.com/raghulrajg/Task-Scheduler-Agent/tree/367b7622cb903918a2052c739a37d2c150dc50e0/tests).*

A driver for a real device also needs the device's interface specification. Where that is missing, ask the owner. Do not infer a protocol from a vendor's general documentation ([Physical device integration](../06_Hardware_Integration/Physical_Device_Integration.md)).

## 7. Before opening a pull request

| Check | Command | Where |
|---|---|---|
| Unit tests of the repository you changed | see [Testing procedures](Testing_Procedures.md) | that repository |
| The scheduler without a broker | `python3 offline_demo.py -q` (`VERIFIED` 2026-12-21: `11/11 scenarios passed`) | Task-Scheduler-Agent |
| The whole fleet in the twin, offline LLM | `COMPOSE_PROFILES=planner,mock-llm LLM_HOST=mock-llm docker compose up -d --build --wait`, then `docker compose run --rm smoke` (`FROM-DOCS`: KB 11 §7 and [simulation README L55](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/README.md?plain=1#L55)) | `simulation/` |
| No secrets in the diff | review the diff by hand; no secret scanner is configured in any repository | — |
