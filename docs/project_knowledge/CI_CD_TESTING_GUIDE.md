# CI/CD testing guide

How to run every check that CI runs, what the results were when they were run by hand, and how unit, integration, simulation and hardware tests are kept apart. The workflows themselves are described in [GitHub Actions architecture](GITHUB_ACTIONS_ARCHITECTURE.md).

## 1. How one CI run tests a change

```mermaid
flowchart TD
    A["push or pull request"] --> B["checkout (with submodules in VLA)"]
    B --> C["set up Python 3.9/3.10/3.12, Flutter 3.50.4<br/>or the Arduino Opta core"]
    C --> D["install the repository's own dependencies<br/>(requirements*.txt, pyproject [dev], pubspec)"]
    D --> E{"static checks"}
    E -- "syntax error, undefined name,<br/>bad JSON, invalid compose file" --> X["job fails, file and line annotated"]
    E -- ok --> F["unit tests<br/>no broker, fake clients"]
    F --> G{"does the repository test<br/>against a real broker?"}
    G -- "TSA, manipulator-agent" --> H["start Mosquitto on the runner<br/>(TSA: tests start their own;<br/>REQUIRE_MQTT_BROKER=1)"]
    H --> I["MQTT integration tests<br/>contracts, resilience, bench, GUI"]
    G -- no --> J
    I --> J["upload JUnit XML, measurements, logs"]
    J --> K{"all steps passed?"}
    K -- yes --> L["green check on the commit / pull request"]
    K -- no --> X
    A --> S["TSA only: Simulation workflow<br/>(Docker twin, see Docker simulation deployment)"]
    S --> J
```

## 2. Running the checks locally

Every CI step is an ordinary command. Use a virtual environment per repository, and Ruff 0.16.9 (`pip install ruff==0.16.9`).

**Task-Scheduler-Agent** (needs `mosquitto` on the `PATH` for the integration tests; on Ubuntu `sudo apt-get install mosquitto`):

```bash
ruff check --select E9,F63,F7,F82 . && python -m compileall -q -x '(^|/)\.git/' .
```

```bash
pip install -r requirements-dev.txt && for f in *.py; do python -c "import ${f%.py}" || exit 1; done
```

```bash
REQUIRE_MQTT_BROKER=1 python -m pytest -q -rs -m "not mqtt_integration"
```

```bash
REQUIRE_MQTT_BROKER=1 python -m pytest -q -rs -m mqtt_integration
```

```bash
cd simulation && docker compose -f docker-compose.yml config --quiet
```

**central-reasoning-agent, amr-agent:**

```bash
pip install -r requirements.txt pytest && ruff check --select E9,F63,F7,F82 . && python -m pytest -q -rs
```

**manipulator-agent** (the last command needs a broker on localhost:1883):

```bash
pip install -r requirements.txt pytest && python -m pytest -q -rs -k "not real_broker"
```

```bash
MQTT_TEST_BROKER=127.0.0.1 python -m pytest -q -rs -k real_broker
```

**conveyor_agent:**

```bash
pip install -r python/requirements.txt pytest && ruff check --select E9,F63,F7,F82 python && python -m pytest -q -rs python/tests
```

Sketches, with the Arduino CLI: `arduino-cli core install arduino:mbed_opta`, `arduino-cli lib install ArduinoMqttClient`, then `arduino-cli compile --fqbn arduino:mbed_opta:opta --warnings all arduino/<sketch>` for each of the four. Behind a proxy, arduino-cli ignores `HTTPS_PROXY` and reads `ARDUINO_NETWORK_PROXY`; the package index lists the Opta core with a plain `http://` URL, which an HTTPS-only proxy refuses (download that archive over `https://` into arduino-cli's `staging/packages` folder first).

**dobot-nova2-vla-control:**

```bash
git submodule update --init && pip install -e ".[dev]" && python -m pytest -q -rs
```

**robot_scheduler** (Flutter 3.50.4):

```bash
flutter pub get && flutter analyze --no-fatal-infos && flutter test
```

`flutter pub get` may rewrite `pubspec.lock` and `analysis_options.yaml` for the local SDK; do not commit those changes by accident.

## 3. Results of running every step locally

2026-12-26 (the Opta sketches 2026-12-27), Ubuntu 24.04 container, each step exactly as its workflow runs it (Python 3.12.3, 3.10 and 3.9.25 from `uv`; Mosquitto 2.0.18; Docker Compose v5.7.1; Flutter 3.50.4).

| Repository | Step | Result |
|---|---|---|
| TSA | Ruff `E9,F63,F7,F82` | clean |
| TSA | compileall; 25 JSON files; 3 compose configurations; import of every module | all pass |
| TSA | unit tests, Python 3.12 | 320 passed, 6 skipped (need `MIR_EMULATOR_URL`), 90 s |
| TSA | MQTT integration tests, Python 3.12, `REQUIRE_MQTT_BROKER=1` | 38 passed, 144 s |
| TSA | full suite, Python 3.9 | 358 passed, 6 skipped |
| TSA | Simulation workflow steps (fresh compose project) | healthy in 18 s; smoke PASS twice; bench OK with broker restart; `down -v` clean ([integration testing § 4](MULTI_AGENT_INTEGRATION_TESTING.md#4-docker-twin-results)) |
| CRA | Ruff, compileall, imports | pass |
| CRA | unit tests, 3.10 and 3.12 | 21 passed each |
| AMR | Ruff, compileall | pass |
| AMR | unit tests, 3.10 and 3.12 | 57 passed each |
| MANIP | Ruff, compileall | pass |
| MANIP | unit tests, 3.10 and 3.12 | 17 passed each |
| MANIP | `test_real_broker` with Mosquitto, 3.10 and 3.12 | 1 passed each |
| CONV | Ruff, compileall | pass |
| CONV | tests | 13 passed |
| CONV | compile the 4 sketches (2026-12-27: arduino-cli 1.6.1, core `arduino:mbed_opta` 4.6.0, ArduinoMqttClient 0.1.8, all warnings on) | all 4 build: flash 10–14 %, RAM 11–14 %; no warnings in the sketches, 6–10 per sketch from the core's and the library's own code (`-Wvla`, `-Wsign-compare`) |
| VLA | Ruff | clean |
| VLA | tests, 3.10 and 3.12 | 75 passed each |
| APP | `flutter analyze --no-fatal-infos` | exit 0, 4 notices (deprecations, an `unnecessary_underscores` hint) |
| APP | `flutter test` | 8 passed |
| all | `actionlint` 1.7.12 + shellcheck 0.12.0 on every workflow | no findings |

Not run here, and why:

- **Windows job of TSA**: no Windows machine; GitHub's `windows-latest` will be its first run (it starts as non-blocking).
- **Docker on Windows**: GitHub's Windows runners cannot run Linux containers, and this session had no Docker Desktop.
- **Anything on GitHub's runners**: nothing was pushed yet.
- **Fault scenarios of the twin** (`docker compose run --rm scenarios`, about 15 minutes): not re-run for this report; the weekly Simulation run includes them.

## 4. Unit, integration, simulation and hardware results

The levels are kept apart so a failure says what broke:

| Level | How it is selected | Report |
|---|---|---|
| Unit | TSA: `pytest -m "not mqtt_integration"`; others: their whole suite (manipulator-agent: `-k "not real_broker"`) | `unit.xml` (TSA, CRA, AMR, VLA), `tests …` (MANIP), `python.xml` (CONV), `flutter-test.json` (APP) |
| MQTT integration | TSA: `pytest -m mqtt_integration` (marker set automatically on every test that uses a broker fixture); MANIP: `-k real_broker` | `integration.xml`, `mqtt-measurements.jsonl` |
| Simulation | TSA's Simulation workflow | `mqtt_bench.json`, `kpis.txt`, `compose.log` |
| Hardware in the loop | manual, § 6 | written test record |

**A missing broker is a failure in CI.** On a developer machine without Mosquitto the broker tests skip, so the unit tests still run. In CI the variable `REQUIRE_MQTT_BROKER=1` turns that skip into a failure, so integration tests can never silently not run.

## 5. What is deliberately not enforced

| Not enforced | Why |
|---|---|
| Ruff's default rules and `ruff format` | 816 findings in TSA, 181 in CRA, 215 in VLA; 85 of TSA's 97 files would be reformatted. Enforcing them would mean rewriting working code. They can be enabled per repository later, one rule at a time. |
| mypy | run once on 2026-12-26 (mypy with `--ignore-missing-imports`): 139 errors in TSA, 35 in CRA, 47 in AMR, 2 in manipulator-agent. Enforcing it means changing working code first. manipulator-agent is nearly clean and could adopt it first. |
| Flutter info-level lints | `--no-fatal-infos`: deprecation notices of the SDK do not fail the build; errors and warnings do. |
| Test coverage thresholds | no baseline exists yet. |

## 6. Hardware-in-the-loop tests

Not in CI: they need the AMR, the Nova 2 arm, the Opta, the camera and the site broker, and they move machines. Before a release that changes robot-facing messages:

1. Run every repository's CI and the Simulation workflow; all green.
2. On the plant network, with the cell clear of people and e-stops tested: start the fleet in REAL mode (`launch.py`), check every heartbeat in the GUI or with `mosquitto_sub` on `robots/+/+/state`.
3. One job end to end at reduced speed, watching `robots/+/+/task` and `…/status`.
4. Pull the broker's network cable (or restart the site broker) during a navigation, reconnect, and check that the job finishes once and the AMR does not repeat the move.
5. Power-cycle the Opta during a QC step: the QC agent should time out after 60 s and the scheduler retry.
6. Record date, commits, results and anything unexpected; attach the recorder's `fleet.db` report (`simulation.tools.report`).

Moving robots or uploading firmware needs the owner's approval each time.
