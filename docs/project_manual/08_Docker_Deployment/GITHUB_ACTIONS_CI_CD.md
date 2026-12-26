# 8.4 GitHub Actions CI/CD

Each of the seven repositories gets its own GitHub Actions workflow, adapted to what the repository contains. Every change is then checked automatically: syntax, imports, configuration, unit tests, MQTT integration tests against a real broker, the Opta firmware build, the Flutter app, and, for Task-Scheduler-Agent, the whole digital twin in Docker. This page describes the workflows, what they check, how to read a failure, and how the repositories stay compatible without depending on each other's code.

**State of this page (2026-12-27).** The workflows are committed on the branch `claude/ci-mqtt-validation` of every repository and pass `actionlint` 1.7.12. Every step was run by hand on Ubuntu 24.04 with the results in [§ 6](#6-verified-results). They have **not run on GitHub yet**: the branches were not pushed when this page was written. VLA's earlier `tests.yml` is the only workflow that has run on GitHub (last run on `main`: success, 2026-12-20).

## 1. Overview

```mermaid
flowchart LR
    PR["push to main,<br/>pull request,<br/>or manual run"] --> W
    subgraph W["one workflow per repository"]
        S1["static checks<br/>Ruff E9/F63/F7/F82, compileall,<br/>imports, JSON, compose config"]
        S2["unit tests<br/>pytest, Python 3.10/3.12<br/>(TSA: 3.9/3.12 + Windows)"]
        S3["MQTT integration tests<br/>real Mosquitto on the runner<br/>(TSA, manipulator-agent)"]
        S4["firmware and app<br/>4 Opta sketches,<br/>flutter analyze + test"]
        S1 --> S2 --> S3
    end
    W --> R["JUnit XML, measurements,<br/>logs as artifacts"]
    PR --> SIM["TSA Simulation workflow:<br/>docker compose build, up --wait,<br/>smoke jobs, MQTT bench,<br/>broker restart, KPIs, down"]
    SIM --> R
    HIL["hardware-in-the-loop:<br/>manual, never in CI"]
```

*Figure: What one push or pull request starts. Each repository runs its own workflow; Task-Scheduler-Agent also runs the Docker twin. Hardware tests stay manual.*

| Repository | Workflow file | Jobs (the names GitHub shows as status checks) |
|---|---|---|
| Task-Scheduler-Agent | `.github/workflows/ci.yml` | `static checks`; `tests (ubuntu-latest, Python 3.9)`; `tests (ubuntu-latest, Python 3.12)`; `tests (windows-latest, Python 3.12)` (non-blocking until it has passed once) |
| Task-Scheduler-Agent | `.github/workflows/simulation.yml` | `Docker twin (health, jobs, MQTT, broker restart)` |
| central-reasoning-agent | `.github/workflows/ci.yml` | `static checks`; `unit tests (Python 3.10)`; `unit tests (Python 3.12)` |
| amr-agent | `.github/workflows/ci.yml` | `static checks`; `unit tests (Python 3.10)`; `unit tests (Python 3.12)` |
| manipulator-agent | `.github/workflows/ci.yml` | `static checks`; `tests (Python 3.10)`; `tests (Python 3.12)` |
| conveyor_agent | `.github/workflows/ci.yml` | `compile the Opta sketches`; `PC tools (static checks and tests)` |
| dobot-nova2-vla-control | `.github/workflows/tests.yml` (extended) | `test (Python 3.10)`; `test (Python 3.12)` |
| robot_scheduler | `.github/workflows/ci.yml` | `analyze and test` |

## 2. Triggers

| Workflow | Runs on |
|---|---|
| CI (all repositories except VLA) | push to `main`, except commits that only change Markdown or `docs/`; every pull request; manual run (`workflow_dispatch`) |
| VLA `tests` | every push and pull request, as before; manual run |
| TSA Simulation | push to `main` and pull requests that change Python files, requirements, JSON or `simulation/`; manual run with an option to include the fault scenarios; every Monday 02:37 UTC with the scenarios |

A newer push to the same branch cancels the run still going for the older one.

## 3. What each workflow does

### 3.1 Task-Scheduler-Agent: CI

1. **static checks** (Python 3.12): Ruff 0.16.9 with the rules for syntax errors and undefined names (`E9, F63, F7, F82`); `python -m compileall`; every `*.json` parses; `docker compose config` for the base file, the GPU overlay and the mirror file.
2. **tests**, three entries in a matrix:
   - Ubuntu, Python 3.9 and 3.12: installs Mosquitto (stopping its system service; the tests start their own brokers) and sets `REQUIRE_MQTT_BROKER=1`, so a missing broker fails instead of skipping. Steps: install `requirements-dev.txt`; import every top-level module; **unit tests** (`pytest -m "not mqtt_integration"`); **MQTT integration tests** (`pytest -m mqtt_integration`). The marker is set automatically on every test that uses a broker (`tests/conftest.py`).
   - Windows, Python 3.12, no broker: unit tests only, marked experimental (`continue-on-error`) until it has passed once on GitHub.
3. Reports: `reports/unit.xml`, `reports/integration.xml`, `reports/mqtt-measurements.jsonl` (reconnection times), uploaded as `tests-<os>-py<version>`.

### 3.2 Task-Scheduler-Agent: Simulation

On `ubuntu-latest`, in `simulation/`, with `COMPOSE_PROFILES=planner,mock-llm` (scheduler and reasoning agent with the rule-based stand-in for Ollama) and `REQUIRE_CONFIRMATION=0`:

1. `docker compose build` (image `fleet-twin:ci-<run id>`, never pushed);
2. `docker compose up -d --wait --wait-timeout 300`: every health check must pass;
3. `docker compose run --rm smoke`: two jobs end to end; the twin checks that every part went through QC and into the right bin;
4. `python -m simulation.tools.mqtt_bench … --restart-cmd "docker compose … restart broker"`: latency, throughput, heartbeats of 3 agents, and the reconnection after a broker restart;
5. `up --wait` again and a second smoke run: the fleet recovered from the broker restart;
6. the fault scenarios (`docker compose run --rm scenarios`) on the weekly run or when asked for;
7. KPIs from the recorder, `docker compose ps` and all logs, uploaded as `simulation-reports`;
8. `docker compose down -v --remove-orphans`, always.

### 3.3 The other repositories

| Repository | Static | Tests | Notes |
|---|---|---|---|
| central-reasoning-agent | Ruff, `compileall` | import of the main modules; `pytest` (goal parser, planner, learning, the simulated fleet, the robot-status handling, the prompt formats) | private repository: works with the default token |
| amr-agent | Ruff, `compileall` | `pytest` (`test_scheduler_link.py`: the AMR's task topic with a fake robot and a fake MQTT client) | |
| manipulator-agent | Ruff, `compileall` | unit tests; then Mosquitto is started and `test_real_broker` sends the arm/vision exchange through it (`MQTT_TEST_BROKER=127.0.0.1`) | `conftest.py` provides the broker address; without it the test is skipped |
| conveyor_agent | Ruff and `compileall` on `python/` | the fake camera over loopback TCP in both modes (the test plays the Opta: format, auto-reply, options, reconnect); the MQTT monitor with the result messages the sketches document | `arduino/compile-sketches@v1` compiles the four sketches for `arduino:mbed_opta:opta` with the ArduinoMqttClient library and reports size and warnings |
| dobot-nova2-vla-control | Ruff | `pip install -e ".[dev]"`, `pytest`, with the `manipulator-agent` submodule checked out | the `[vla]` extra (LeRobot) is not installed |
| robot_scheduler | `flutter analyze --no-fatal-infos` | 8 tests: 6 widget tests of the login and registration screens, 2 of the operator store on the device (no broker needed) | Flutter pinned to 3.50.4 |

## 4. Design rules

- **Each repository is tested on its own**, with its own dependencies and Python versions. Nothing assumes that two repositories share a dependency set.
- **No reusable workflow.** The shared part is about ten lines (Ruff and `compileall`); putting it in one repository would let that repository change everyone's CI, and a private repository needs an access setting to call another repository's workflow. If shared steps grow, a reusable workflow in Task-Scheduler-Agent (public), called by commit SHA, is the place.
- **Pinned tools**: Ruff 0.16.9, Flutter 3.50.4, actions by major version (`actions/checkout@v7`, `actions/setup-python@v7`, `actions/upload-artifact@v7`, `subosito/flutter-action@v2`, `arduino/compile-sketches@v1`).
- **Least privilege**: `permissions: contents: read` everywhere; no secret, no registry login, no image push.
- **Separate levels**: unit, MQTT integration, simulation and hardware-in-the-loop results are separate steps, workflows and reports.
- **Style is not enforced.** Ruff's full rule set and `ruff format` would flag hundreds of lines of working code (816 findings in TSA alone, 85 of 97 files would be reformatted); CI enforces only what is an error.

## 5. Cross-repository compatibility

The repositories meet only on MQTT. They stay compatible through a contract and pinned versions:

- **Message contracts as code.** `mqtt_contracts.py` in Task-Scheduler-Agent lists every fleet topic with its publishers, subscribers, QoS, retain rule and fields; CI checks the live traffic of the real scheduler, robot agents and reasoning agent against it.
- **Additive changes only**, unless a migration is planned: new fields start optional; consumers ignore unknown fields.
- **Pinned checkouts.** A job that tests one repository against another checks the other out at a fixed commit SHA and is bumped on purpose. Task-Scheduler-Agent is public, so this needs no token. The reverse (TSA building the private central-reasoning-agent) would need a read-only token stored as a repository secret (for example `CRA_READ_TOKEN`); none exists.

### Prepared, not enabled: the Central Reasoning Agent against the twin

Running the Central Reasoning Agent as the twin's orchestrator found two problems. One is fixed: the agent took a robot's `accepted` status for a failure. The other stays open: the agent's plan has no conveyor `load`/`unload` steps, so a job cannot pass the twin's conveyor QC station (the QC waits 60 s for a part that never comes). Until the planner handles conveyor stations, this job would always fail, so it is kept here instead of in the workflow. To enable it, add it under `jobs:` in central-reasoning-agent's `ci.yml`:

```yaml
  fleet-twin:
    name: with the fleet's digital twin (integration)
    needs: tests
    runs-on: ubuntu-latest
    timeout-minutes: 30
    env:
      TSA_REPOSITORY: raghulrajg/Task-Scheduler-Agent
      TSA_REF: <full commit SHA of Task-Scheduler-Agent to test against>
      COMPOSE_PROFILES: central,mock-llm
      ORCHESTRATOR: central
      CENTRAL_LLM_BACKEND: none
      LLM_HOST: mock-llm
      CENTRAL_AGENT_DIR: ${{ github.workspace }}/cra
      FLEET_TAG: ci-${{ github.run_id }}
    defaults:
      run:
        working-directory: tsa/simulation
    steps:
      - uses: actions/checkout@v7
        with:
          path: cra
      - uses: actions/checkout@v7
        with:
          repository: ${{ env.TSA_REPOSITORY }}
          ref: ${{ env.TSA_REF }}
          path: tsa
          persist-credentials: false
      - run: docker compose build
      - run: docker compose up -d --wait --wait-timeout 300
      - run: docker compose run --rm smoke python3 -m simulation.tools.smoke_test --prompt --central --jobs 1 --timeout 600
      - if: always()
        run: docker compose down -v --remove-orphans
```

## 6. Verified results

Run by hand on 2026-12-26, the Opta sketches on 2026-12-27 (Ubuntu 24.04 container, Docker Compose v5.7.1, Mosquitto 2.0.18 on the host and 2.0.20 in the twin), step by step as the workflows run them:

| Repository | Static | Unit | MQTT integration | Other |
|---|---|---|---|---|
| Task-Scheduler-Agent | Ruff clean; compileall; 25 JSON files valid; 3 compose configurations valid; all modules import | Python 3.12: 320 passed, 6 skipped (MiR emulator tests need `MIR_EMULATOR_URL`) | Python 3.12: 38 passed | Python 3.9: full suite 358 passed, 6 skipped |
| central-reasoning-agent | Ruff clean; compileall; imports | 21 passed on 3.10 and on 3.12 | – | – |
| amr-agent | Ruff clean; compileall | 57 passed on 3.10 and on 3.12 | – | – |
| manipulator-agent | Ruff clean; compileall | 17 passed on 3.10 and on 3.12 | 1 passed on 3.10 and 3.12 | – |
| conveyor_agent | Ruff clean; compileall | 13 passed | – | the 4 sketches compile for the Opta (2026-12-27, core 4.6.0, ArduinoMqttClient 0.1.8): flash 10–14 %, RAM 11–14 %, no warnings in the sketches |
| dobot-nova2-vla-control | Ruff clean | 75 passed on 3.10 and on 3.12 | – | – |
| robot_scheduler | `flutter analyze`: exit 0, 4 notices | 8 passed | – | – |

The Simulation workflow's steps, run in a compose project of their own: all services healthy after 18 s; smoke test PASS (2 jobs, 112 s); MQTT bench without loss (QoS 1 latency p50 0.544 ms, p95 0.779 ms; 2000-message burst at 4114 messages/s, nothing lost, duplicated or out of order; 3 agents' heartbeats every 5.0 s); `docker compose restart broker` followed by a reconnect 0.63 s after the command; healthy again and a second smoke test PASS; `down -v` clean. The recorder's KPIs for the run: 4 jobs, all successful, no retries, median job 81.3 s.

Not verified here: the Windows job (no Windows machine) and anything on GitHub's runners.

## 7. When a run fails

1. **Actions** tab → the run → the red job → the red step. Ruff and the compile step annotate the file and line.
2. Download the artifacts at the bottom of the run page: JUnit reports, MQTT measurements, and for the Simulation workflow the bench report, KPIs, `compose-ps.txt` and the full `compose.log`.
3. Reproduce with the step's own command (all of them run on a developer machine; the twin needs Docker, the integration tests need `mosquitto` on the `PATH`).
4. Fix the cause. Re-running a flaky job until it passes is not a fix; record a flaky test as an issue.
5. From a terminal: `gh run list --workflow CI`, `gh run view <run id> --log-failed`, `gh run download <run id>`.

## 8. Branch protection

`main` is not protected in any of the seven repositories (checked through the GitHub API), and this work did not change that. If the owner turns protection on, the checks to require are the job names in § 1, once each has passed on GitHub; leave out the experimental Windows job and, because it only runs for some paths, the Simulation workflow.

## 9. Secrets

No workflow needs one. A future job that needs a credential reads it from **Settings → Secrets and variables → Actions** as `${{ secrets.NAME }}`. Credentials never go into a workflow file, and no CI step reads the `.env` files or the firmware's constants.
