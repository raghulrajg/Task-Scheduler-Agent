# GitHub Actions architecture

One workflow file per repository does the ordinary checks; Task-Scheduler-Agent has a second one for the Docker digital twin, because that run takes minutes and needs Docker. Each repository is tested on its own, with its own dependencies; no workflow needs a secret, publishes an image or touches hardware.

All workflow files are on the local branch `claude/ci-mqtt-validation` of each repository and pass [actionlint](https://github.com/rhysd/actionlint) 1.7.12 (with shellcheck 0.12.0). Every step was also run by hand in this sandbox ([CI/CD testing guide § 3](CI_CD_TESTING_GUIDE.md#3-results-of-running-every-step-locally)). They have not run on GitHub yet: see [§ 7](#7-what-has-and-has-not-run-on-github).

## 1. Overview

```mermaid
flowchart LR
    subgraph TSA["Task-Scheduler-Agent (public)"]
        T1["CI<br/>static checks<br/>tests: Ubuntu 3.9 and 3.12 with Mosquitto,<br/>Windows 3.12 without broker"]
        T2["Simulation<br/>Docker twin: build, up --wait,<br/>smoke jobs, MQTT bench,<br/>broker restart, KPIs"]
        C["mqtt_contracts.py<br/>(message contracts)"]
    end
    subgraph CRA["central-reasoning-agent (private)"]
        R1["CI<br/>static checks<br/>unit tests 3.10 and 3.12"]
    end
    subgraph AMR["amr-agent"]
        A1["CI<br/>static checks<br/>unit tests 3.10 and 3.12"]
    end
    subgraph MANIP["manipulator-agent"]
        M1["CI<br/>static checks<br/>unit tests + MqttLink<br/>through Mosquitto"]
    end
    subgraph CONV["conveyor_agent"]
        V1["CI<br/>compile 4 Opta sketches<br/>PC tool tests"]
    end
    subgraph VLA["dobot-nova2-vla-control (private)"]
        L1["tests<br/>3.10 and 3.12,<br/>with the MANIP submodule"]
    end
    subgraph APP["robot_scheduler"]
        P1["CI<br/>flutter analyze<br/>flutter test"]
    end
    C -. "robot task contract<br/>(robot_agent, scheduler_link, CRA)" .-> A1
    C -. "same contract" .-> R1
    MANIP -- "git submodule" --> VLA
    T2 -. "builds the CRA as service 'central'<br/>(not in CI yet, gap G2)" .-> CRA
    HIL["Hardware-in-the-loop<br/>(robots, Opta, camera)<br/>manual, not in CI"]
    T1 ~~~ HIL
```

Solid arrows are build-time links; dotted ones are run-time interfaces whose shape is fixed by a written contract.

## 2. The workflows

| Repository | File | Workflow / job names (= status check names) | Runs on |
|---|---|---|---|
| TSA | `.github/workflows/ci.yml` | **CI** / `static checks`, `tests (ubuntu-latest, Python 3.9)`, `tests (ubuntu-latest, Python 3.12)`, `tests (windows-latest, Python 3.12)` | push to `main` (not for Markdown or `docs/` only), every pull request, manual |
| TSA | `.github/workflows/simulation.yml` | **Simulation** / `Docker twin (health, jobs, MQTT, broker restart)` | push to `main` and pull requests that change Python, requirements, JSON or `simulation/`; manual (input `scenarios`); weekly, Monday 02:37 UTC, with the fault scenarios |
| CRA | `.github/workflows/ci.yml` | **CI** / `static checks`, `unit tests (Python 3.10)`, `unit tests (Python 3.12)` | push to `main` (not Markdown/docs), pull requests, manual |
| AMR | `.github/workflows/ci.yml` | **CI** / `static checks`, `unit tests (Python 3.10)`, `unit tests (Python 3.12)` | same |
| MANIP | `.github/workflows/ci.yml` | **CI** / `static checks`, `tests (Python 3.10)`, `tests (Python 3.12)` | same |
| CONV | `.github/workflows/ci.yml` | **CI** / `compile the Opta sketches`, `PC tools (static checks and tests)` | push to `main` (not Markdown), pull requests, manual |
| VLA | `.github/workflows/tests.yml` (existing, extended) | **tests** / `test (Python 3.10)`, `test (Python 3.12)` | every push and pull request (as before), manual |
| APP | `.github/workflows/ci.yml` | **CI** / `analyze and test` | push to `main` (not Markdown), pull requests, manual |

### What each job checks

| Check | TSA | CRA | AMR | MANIP | CONV | VLA | APP |
|---|---|---|---|---|---|---|---|
| Syntax errors and undefined names (Ruff `E9,F63,F7,F82`, pinned 0.16.9) | ✓ | ✓ | ✓ | ✓ | ✓ (`python/`) | ✓ | – |
| Every module compiles (`compileall`) | ✓ | ✓ | ✓ | ✓ | ✓ | – (pytest imports all) | – |
| Every module imports | ✓ (each `*.py` at the root) | ✓ (main modules) | via tests | via tests | via tests | via tests | – |
| Configuration valid | ✓ every `*.json` parses; `docker compose config` for the base, GPU and mirror files | – | – | – | – | – | `flutter pub get` |
| Unit tests | ✓ `pytest -m "not mqtt_integration"` | ✓ | ✓ | ✓ | ✓ fake camera over loopback TCP, MQTT monitor | ✓ | ✓ 8 tests (6 widget, 2 operator store) |
| MQTT integration tests (real Mosquitto) | ✓ `pytest -m mqtt_integration`, broker required | – (no broker code under test) | – (fake client) | ✓ `test_real_broker` | – | – | – |
| Firmware build | – | – | – | – | ✓ 4 sketches for `arduino:mbed_opta:opta` with ArduinoMqttClient | – | – |
| Static analysis (language) | – | – | – | – | compiler warnings report | – | `flutter analyze --no-fatal-infos` |
| Docker build, start, health | ✓ Simulation workflow | – | – | – | – | – | – |
| Multi-agent simulation | ✓ smoke jobs end to end, twin checks every part's route | – | – | – | – | – | – |
| MQTT performance and broker restart | ✓ `mqtt_bench.py` | – | – | – | – | – | – |
| Reports uploaded | JUnit XML, MQTT measurements, bench JSON, KPIs, compose logs | JUnit | JUnit | JUnit | JUnit, sketch size/warnings | JUnit | test JSON |

Where a column has "–", the repository has nothing of that kind to check, or (for VLA's `compileall`) another step already covers it.

### Why some things are not in CI

- **C++ with CMake/CTest**: the only C++ is the Opta firmware (built by the Arduino toolchain, above) and Flutter's generated desktop runners. There is no C++ library with CTest tests in any repository.
- **Docker on Windows**: GitHub's Windows runners cannot run Linux containers, so the twin runs on Ubuntu only. The Windows job of TSA runs the unit tests (no broker on Windows runners) and starts as non-blocking (`continue-on-error`) until it has passed once on GitHub.
- **The Central Reasoning Agent against the twin**: written, run locally, and not enabled, because the agent's plan cannot pass the twin's conveyor QC station yet ([gap G2](MQTT_COMMUNICATION_ARCHITECTURE.md#7-gaps-found-and-what-was-done)). The job definition is kept in the project manual's CI chapter, ready to enable.
- **Hardware-in-the-loop**: needs the robots, the Opta and the camera. It stays a manual procedure ([CI/CD testing guide § 6](CI_CD_TESTING_GUIDE.md#6-hardware-in-the-loop-tests)).

## 3. Design choices

- **One workflow per repository, no reusable workflow.** The Python repositories share about ten lines (Ruff and `compileall`). A shared reusable workflow would put every repository's CI under one repository's control, and a private repository can only call another repository's reusable workflow after an access setting is changed. The duplication is small; if it grows, a reusable workflow in TSA (public), called by commit SHA, is the way to share it.
- **Pinned tools.** Ruff is pinned (0.16.9) so a new Ruff release cannot fail a build on its own; Flutter is pinned (3.50.4) for the same reason. Actions are pinned by major version (`actions/checkout@v7`, `actions/setup-python@v7`, `actions/upload-artifact@v7`, `subosito/flutter-action@v2`, `arduino/compile-sketches@v1`); pinning by commit SHA is stricter and can be done with a tool such as Dependabot.
- **Least privilege.** Every workflow sets `permissions: contents: read`. No workflow uses a secret or a registry login, and the Docker images built in the Simulation workflow (`fleet-twin:ci-<run id>`) never leave the runner.
- **Concurrency.** A newer push to the same branch cancels the older run (`concurrency` with `cancel-in-progress`).
- **Test levels kept apart.** Unit, MQTT integration, simulation and hardware tests run as separate steps or workflows and produce separate reports, so a failure says which level broke.
- **A missing broker fails CI.** The TSA tests skip broker tests on a developer machine without Mosquitto, but CI sets `REQUIRE_MQTT_BROKER=1`, which turns that skip into a failure ([testing guide § 4](CI_CD_TESTING_GUIDE.md#4-unit-integration-simulation-and-hardware-results)).

## 4. Cross-repository coordination

The repositories are coupled only at run time, through MQTT. They stay compatible through a written contract and pinned versions, not through shared code:

1. **The contract is code.** [`mqtt_contracts.py`](MQTT_MESSAGE_CONTRACTS.md) in TSA lists every scheduler-side topic with its publishers, subscribers, QoS, retain rule and required fields. TSA's CI checks live traffic against it, so a change to a message without a change to the contract fails the build.
2. **Changes are additive.** A new field is optional first; consumers must ignore fields they do not know (all current consumers do). Removing or renaming a field needs a migration ([message contracts § 6](MQTT_MESSAGE_CONTRACTS.md#6-versioning-and-migration)).
3. **Pinned versions for cross-repository jobs.** A job that tests repository A against repository B checks out B at a fixed commit SHA (`actions/checkout` with `repository:` and `ref:`), and the SHA is changed deliberately. TSA is public, so other repositories can check it out without a token.
4. **Private repositories need a token.** GitHub Actions cannot read a private repository with the default `GITHUB_TOKEN`. A TSA job that builds the private CRA would need a read-only token (a fine-grained personal access token or a GitHub App installation token) saved as a repository secret, for example `CRA_READ_TOKEN`, and passed to `actions/checkout` as `token:`. No such secret exists and none was created.

## 5. Status checks and branch protection

No branch protection was changed. If the owner turns it on for `main`, these job names are the ones to require once each has passed on GitHub at least once:

| Repository | Required checks to consider |
|---|---|
| TSA | `static checks`, `tests (ubuntu-latest, Python 3.9)`, `tests (ubuntu-latest, Python 3.12)`, `Docker twin (health, jobs, MQTT, broker restart)` |
| CRA | `static checks`, `unit tests (Python 3.10)`, `unit tests (Python 3.12)` |
| AMR | `static checks`, `unit tests (Python 3.10)`, `unit tests (Python 3.12)` |
| MANIP | `static checks`, `tests (Python 3.10)`, `tests (Python 3.12)` |
| CONV | `compile the Opta sketches`, `PC tools (static checks and tests)` |
| VLA | `test (Python 3.10)`, `test (Python 3.12)` (the old single check was called `test`) |
| APP | `analyze and test` |

The Windows job of TSA is left out until it is no longer experimental. The Simulation workflow only runs when relevant paths change, so requiring it would block pull requests that touch only other files; GitHub treats a required check that never started as pending.

## 6. Secrets

None of the workflows needs a secret. Credentials that exist in the code (MQTT, Wi-Fi, web-app keys; see the security notes in the project manual) are not read by any CI step, and the twin uses its own anonymous broker. If a future job needs a credential, it goes into **Settings → Secrets and variables → Actions** and is read as `${{ secrets.NAME }}`; it never goes into a workflow file.

## 7. What has and has not run on GitHub

| Repository | Workflow file committed locally | Pushed | Run observed on GitHub |
|---|---|---|---|
| all seven | yes, branch `claude/ci-mqtt-validation` | **no** (waiting for the owner's approval) | no |

The only workflow that has run on GitHub so far is VLA's earlier `tests.yml` (last run on `main` succeeded on 2026-12-20). This table must be updated after a push, from the Actions tab or `gh api repos/<owner>/<repo>/actions/runs`.
