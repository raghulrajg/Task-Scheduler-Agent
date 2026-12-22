# 11.2 Testing procedures

This page lists every test that exists in the seven repositories: how to run it, what it needs, and what it gave when it was last run during this work. Results carry their date:

- **2026-12-18**: Docker stack and full Task Scheduler suite.
- **2026-12-21**: the 50-command run logged in [command_verification.md](../output/command_verification.md), and the conveyor host simulation.

The command tags are explained in [Command conventions](../07_Command_Reference/Command_Conventions.md).

## 1. Test levels

```mermaid
flowchart LR
    U["Unit tests<br/>fakes, no broker"] --> I["Broker tests<br/>local Mosquitto<br/>TEST_MQTT_HOST"]
    I --> O["offline_demo.py<br/>11 scheduler scenarios"]
    O --> T["Docker twin<br/>smoke + 7 scenarios"]
    T --> H["TEST mode with --hardware<br/>one subsystem at a time"]
    H --> R["REAL mode<br/>supervised full job"]
    G["GUI browser checks<br/>(script not in a repository)"]:::partial
    T -.-> G
    class U,I,O,T impl
    class H,R hw
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
```

*Figure: Test levels, from the cheapest to the one that needs the cell. Green levels were run during this work; blue levels need the hardware and were not run; the orange level was run with a script that is not kept in any repository.*

## 2. Tests by repository

| Repository | Command (run in the repository root) | Needs | Last result | Tag |
|---|---|---|---|---|
| Task-Scheduler-Agent | `python3 -m pytest -q -p no:cacheprovider tests/test_validation.py tests/test_scheduler.py tests/test_modes.py tests/test_locations.py tests/test_stations.py` | `pip install -r requirements-dev.txt` | `73 passed` | `VERIFIED` (2026-12-21) |
| Task-Scheduler-Agent | `TEST_MQTT_HOST=<broker> TEST_MQTT_PORT=1883 python3 -m pytest -q` (whole suite) | a local Mosquitto for the broker tests ([mqtt_fixtures.py L59](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/mqtt_fixtures.py#L59)) | `316 passed, 6 skipped`: the six are the MiR emulator tests, which need `MIR_EMULATOR_URL` ([test_mir_emulator.py L23](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mir_emulator.py#L23)). The commits after that run changed only the README | `VERIFIED` (2026-12-18) |
| Task-Scheduler-Agent | `TEST_MQTT_HOST=<broker> TEST_MQTT_USERNAME=<user> TEST_MQTT_PASSWORD=<password> pytest` (against the plant broker) | broker credentials | not run | `FROM-DOCS` ([README L418–419](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L418-L419)) |
| Task-Scheduler-Agent | `python3 offline_demo.py -q` | nothing | `11/11 scenarios passed` | `VERIFIED` (2026-12-21) |
| Task-Scheduler-Agent | `python3 launch.py test --jobs 5`; `… --conveyor --jobs 5 --qc-pass-rate 0.5`; `… --fail-rate 0.2 --qc-pass-rate 0.5` | a broker; TEST namespace only | not run in this pass | `FROM-DOCS` ([COMMISSIONING L76–81](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L76-L81)) |
| central-reasoning-agent | `python3 -m pytest -q -p no:cacheprovider` | nothing | `19 passed` on `main`. The KB's 23 tests belong to the unmerged branch `claude/project-thread-3cz9ue` | `VERIFIED` (2026-12-21) |
| amr-agent | `python3 -m unittest -q test_scheduler_link` | nothing | `OK` | `VERIFIED` (2026-12-21) |
| manipulator-agent | `python3 test_pick_runner.py`, `python3 test_manipulator.py`, `python3 test_ik_random.py`, `python3 test_vision_mqtt.py` (scripts, not pytest) | nothing | each exits 0 (`ALL PASS` from the IK test) | `VERIFIED` (2026-12-21) |
| manipulator-agent | `python3 pick_runner.py --dry-run --fake-vision demo` | nothing | `[finished] 1 cycles, 0 failed` | `VERIFIED` (2026-12-21) |
| manipulator-agent | `test_real_broker` | `--broker HOST` and a broker | not run | — |
| dobot-nova2-vla-control | `python3 -m pytest -q -p no:cacheprovider tests` | `pip install -e ".[dev]"` | `75 passed` in about 110 s | `VERIFIED` (2026-12-21) |
| dobot-nova2-vla-control | GitHub Actions on every push and pull request: `pip install -e ".[dev]"`, then `pytest -q`, Python 3.12 | GitHub | runs on GitHub, not checked here | `FROM-CONFIG` ([tests.yml L1–14](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/.github/workflows/tests.yml#L1-L14)) |
| dobot-nova2-vla-control | `python -m nova2_vla --dry-run run "pick the object 'red_block' place the 'bin_A'"` | nothing | `=> DONE: red_block placed at bin_A …` | `VERIFIED` (2026-12-21) |
| conveyor_agent (`main`, FW 3.0) | none in the repository | — | The README reports 115 passed checks of a PC simulation ([README L232–236](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L232-L236)); that harness is not in the repository | — |
| conveyor_agent (branch `claude/multi-product-switch-v1citz`, FW 3.1) | `sh test/host_sim/run.sh` (builds both deploy sketches with stub Arduino and Mbed headers) | `g++` | `ALL PASSED (0 failed checks)` for the client and the server sketch | `VERIFIED` (2026-12-21) in an equivalent form: the same `g++` commands, with outputs in a scratch folder instead of `/tmp` |
| robot_scheduler | `flutter test` | Flutter SDK | not run (no Flutter SDK here). The only test is Flutter's template counter test. It refers to `MyApp`, which does not exist in `lib/`: the app class is `RobotFleetApp` ([main.dart L67](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L67)). So the test cannot compile as it stands | `UNTESTED` |

## 3. Digital-twin tests

Run in `simulation/` of Task-Scheduler-Agent after `docker compose up -d --build --wait` has returned.

| Test | Command | Result | Tag |
|---|---|---|---|
| Two structured jobs end to end | `docker compose run --rm smoke` | `jobs completed: 2  failed: 0 …`, then `PASS: every part went through QC and ended in the right bin` | `VERIFIED` (2026-12-18) |
| One job through the language model | `docker compose run --rm smoke python3 -m simulation.tools.smoke_test --prompt --jobs 1` | — | `FROM-DOCS` ([README L106](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/README.md?plain=1#L106)) |
| All fault and recovery scenarios (about 15 min) | `docker compose run --rm scenarios` | 7/7 passed | `VERIFIED` (2026-12-18) |
| Named scenarios | `docker compose run --rm scenarios python3 -m simulation.tools.scenarios grasp_failure_retry amr_estop_recovery` | — | `FROM-DOCS` ([README L113](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/README.md?plain=1#L113)) |
| Restart resilience | `docker compose restart broker` (also `scheduler`, `twin`), then the smoke test | healthy again, smoke test passed after each | `VERIFIED` (2026-12-18) |
| KPI report | `docker compose exec recorder python3 -m simulation.tools.report /app/state/fleet.db` | the KPI tables | `VERIFIED` (2026-12-18) |
| GUI in a browser | a Playwright script with 15 checks (links rows, SIM badges, ONIX and Dobot views, confirm and reject paths, late-refusal handling, no console errors) | 15/15 | `VERIFIED` (2026-12-18), but the script is **not in any repository**, so it cannot be re-run from the project |

### The seven scenarios

Each file in [simulation/config/scenarios/](https://github.com/raghulrajg/Task-Scheduler-Agent/tree/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/config/scenarios) describes the fault and checks the outcome against the twin's ground truth.

| Scenario | What it checks (from the file's description) |
|---|---|
| `baseline` | Two jobs, no faults: every job completes without a retry and every part reaches the right bin |
| `grasp_failure_retry` | The first pick fails its grasp check; the scheduler retries once and the job completes |
| `amr_estop_recovery` | E-stop 2 s into the first mission, released 8 s later; the robot stays in `error` until `reset_robot` |
| `belt_jam_fail_closed` | The belt jams as the first part is placed: the Opta faults (S2 timeout), no verdict arrives, QC fails closed, the job fails |
| `camera_offline_fail_closed` | The camera goes offline as the first part reaches QC: no verdict means no pass; the part never reaches a bin |
| `camera_miss_seen_by_twin` | Every part is defective and the camera passes them all; only the twin's ground truth shows the misroute |
| `noise_within_tolerance` | Seeded sim-to-real noise inside the cell's tolerances; verified arrival still holds |

## 4. Hardware acceptance tests

These are the checklist items of [COMMISSIONING.md](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md). None has been run: no hardware was available. Commands and expected results are on [Hardware troubleshooting](../10_Troubleshooting/Hardware_Troubleshooting.md#order-of-checks).

| Phase | Section | What passes | Tag |
|---|---|---|---|
| Infrastructure | [§1 L40–69](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L40-L69) | `launch.py check` passes; NTP on every host | `NEEDS-HW` |
| Simulated end to end | [§2 L70–87](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L70-L87) | `offline_demo.py` and `launch.py test` on the plant broker | `NEEDS-HW` (the plant broker) |
| Site configuration | [§3 L88–97](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L88-L97) | `tools/amr_stations.py check` exits 0 (now exit 1, see E01) | `BLOCKED` |
| ONIX alone | [§4 L98–135](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L98-L135) | `--check`, then one `--run navigate` | `NEEDS-HW` |
| Dobot alone | [§5 L136–207](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L136-L207) | `--check`; each project returns `done` | `BLOCKED` (projects, `travel_joints`) |
| QC conveyor alone | [§6 L208–243](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L208-L243) | one verdict per part; fail-closed without a part; recovery after a cancelled job | `NEEDS-HW` |
| One robot, full job | [§7 L244–262](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L244-L262) | a supervised job in REAL mode | `NEEDS-HW` |

## 5. Not tested

- **Windows.** No command was run on Windows ([Windows deployment](../08_Docker_Deployment/Windows_Deployment.md)).
- **Real language model in the twin.** The twin runs were made with `mock-llm`; `llama3:8b` was not run.
- **The CRA end to end.** It does not complete a job yet (KB issue 9).
- **GUI buttons not covered by the browser checks:** Submit job, Reset, Maintenance, Cancel, and the fault buttons other than the e-stop.
- **The Flutter app.** Not built.
- **Opta firmware on the device.** The sketches compile against the Opta core according to the conveyor README; this was not repeated here.

## 6. Continuous integration

Only dobot-nova2-vla-control has CI. Roadmap phase F proposes a GitHub Actions workflow for the other repositories, running:

- `pytest`;
- the conveyor host simulation;
- the twin smoke test with `mock-llm`.

That workflow is `PROPOSED` and does not exist ([Future development](Future_Development.md)).
