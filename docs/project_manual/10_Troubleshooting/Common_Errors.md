# 10.1 Common errors

This chapter lists problems with their cause, the file involved, a command to diagnose them, the expected behaviour, and the fix. The fix column always says how much is known about the fix:

| Fix status | Meaning |
|---|---|
| `VERIFIED FIX` | The fix was applied during this work and the expected behaviour was observed afterwards. |
| `FROM-DOCS` | The fix is the one given by the project's own README or guide; it was not run here. |
| `SUGGESTION` | This manual's recommendation, derived from the code; not run. |
| `NEEDS-HW` | The diagnosis or fix needs the physical device. |

Commands follow the tags of the [command conventions](../07_Command_Reference/Command_Conventions.md). Problems that belong to one agent are in [Agent troubleshooting](Agent_Troubleshooting.md), container problems in [Docker troubleshooting](Docker_Troubleshooting.md), device problems in [Hardware troubleshooting](Hardware_Troubleshooting.md).

## First checks

Run these before looking anything up. Each is listed with its tag in chapter 07.

| Situation | Command | Healthy result |
|---|---|---|
| Digital twin stack | `docker compose ps` (in `simulation/`) | every service `running` and, where it has a health check, `(healthy)` |
| Digital twin, end to end | `docker compose run --rm smoke` (`VERIFIED` 2026-12-18) | `jobs completed: 2  failed: 0 …`, then `PASS: every part went through QC and ended in the right bin`, exit code 0 |
| Real plant, all links | `python3 launch.py check` (`FROM-DOCS`, `NEEDS-HW`) | every line `OK` |
| Fleet and tasks | `python3 tools/fleetctl.py status` (`FROM-DOCS`) | each robot `idle` and healthy; "scheduler STOPPED / no status" means the scheduler is not running |
| AMR locations | `python3 tools/amr_stations.py check` (`VERIFIED`) | `[OK]` for every location of `site.json` |

## Errors observed during this work

These were seen while verifying the repositories (2026-12-18 to 2026-12-21) and are reproducible at the documented commits.

| # | Problem (exact message) | Cause | File | Diagnose | Expected behaviour | Fix and status |
|---|---|---|---|---|---|---|
| E01 | `[MISS] package_area: no pose -- jobs using it will be rejected` (also `waste_area`, `rest_position`); the command exits 1 | The AMR has no taught pose for three of the five locations | TSA `stations.json`, [`tools/amr_stations.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py) | `python3 tools/amr_stations.py check` | `[OK]` for all five locations, exit 0 | Teach or set the poses on the robot with `tools/amr_stations.py assign/teach/set` ([README L798](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L798)). `FROM-DOCS` `NEEDS-HW`. Until then every real job that uses these locations is rejected at submit. |
| E02 | `error: …/config/locations.json: location 'bin_A': "z": "table" needs robot.table_z_m in the cell config`; exit 2 | `robot.table_z_m` is `null` in `config/cell.yaml` | VLA `config/cell.yaml`, `config/locations.json` | `python -m nova2_vla --dry-run list` | the location list, exit 0 | Measure the table height: `python -m nova2_vla measure-table --write` ([AG11](../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md)). `FROM-DOCS` `NEEDS-HW` |
| E03 | `amr_tools/amr_agent.py` fails at import (`requests` missing) | `amr_tools/requirements.txt` is not part of `requirements.txt` | TSA [`amr_tools/requirements.txt`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/requirements.txt) | `python3 amr_tools/amr_agent.py --help` | the help text | `pip install -r amr_tools/requirements.txt`. `VERIFIED FIX` (the help printed after installing it) |
| E04 | `docker compose -f docker-compose.mirror.yml …` stops with `set MQTT_BROKER_HOST (the plant EMQX)` | The mirror file requires the broker address and has no default | TSA [`simulation/docker-compose.mirror.yml` L23](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.mirror.yml#L23) | `docker compose -f docker-compose.mirror.yml config --services` | `gui-mirror` | Set `MQTT_BROKER_HOST` in `simulation/.env` or the shell. `VERIFIED FIX` (validated with a documentation address; never connected to a plant) |
| E05 | `fatal: destination path … already exists and is not an empty directory` (exit 128) when following the install steps | `useradd -m -d /opt/robot-fleet` copies `/etc/skel` into the directory, then `git clone` refuses a non-empty directory | TSA [`docs/COMMISSIONING.md` L59–60](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L59-L60) | `ls -A /opt/robot-fleet` | an empty directory before the clone | Create the user without `-m`, or clone into an empty directory and move it. `SUGGESTION` (the failure was reproduced in a scratch directory; the fix was not run). See [Ubuntu deployment](../08_Docker_Deployment/Ubuntu_Deployment.md) |
| E06 | `pip install` inside `docker build` fails with a certificate error behind a TLS-inspecting proxy | The proxy's CA is not in the image | TSA [`simulation/Dockerfile` L8–12](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/Dockerfile#L8-L12) | the build log | packages install | Pass the CA as a build secret: `docker build --secret id=extra_ca,src=<ca bundle> …` as the Dockerfile comment says. `VERIFIED FIX` (2026-12-18, see [Docker troubleshooting](Docker_Troubleshooting.md)) |
| E07 | `python3 tools/fleetctl.py` prints its usage and exits 1 | No verb was given; this is not a fault | TSA [`tools/fleetctl.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/fleetctl.py) | — | — | Give a verb, for example `status` or `watch` |

## Known issues from the knowledge base

The project's knowledge base keeps a list of known issues (file `08_IMPLEMENTATION_STATUS.md`, section 3). Their state at the documented commits:

| KB # | Issue | Where | Severity (KB) | Effect and workaround |
|---|---|---|---|---|
| 1 | `switch_ok: false` still routes the part on its verdict; an OK from the previous product's camera program can pass | TSA PR #2 branch (`drivers/conveyor.py`), not on the documented commit | major | Only relevant once multi-product switching is merged. Fix before merging (fail closed). `SUGGESTION` |
| 2 | Product-name request skipped while the QC agent is disconnected; a retry after a product mismatch reports a misleading "ambiguous verdict" | TSA PR #2 branch | medium | As above |
| 3 | The TCP-server deploy sketch has `USE_MQTT = false` committed, so it can neither publish nor receive product names | conveyor_agent, both branches | medium | Use the TCP-client sketch, which publishes over MQTT (`USE_MQTT = true`, [L148](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L148)) |
| 4 | An old broker address in the conveyor `main` sketch and README | conveyor_agent `main` | medium | Set the site broker address (from the site `.env`) in the sketch before flashing. `NEEDS-HW` |
| 5 | Inline comments in `.env` disable `REQUIRE_CONFIRMATION` when the file is read by systemd | TSA README §3.1 sample ([L117](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L117)) | major: the safety gate fails open | systemd's `EnvironmentFile=` keeps a trailing `# comment` as part of the value, and [`config._bool`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L28-L32) then reads `1   # …` as false. Put comments on their own lines in any `.env` used by systemd. `SUGGESTION` |
| 6 | `launch.py robot qc_01` would start all three `qc_01_*` configs, including the always-pass stand-in, under one client id | TSA `launch.py` | medium | Start the QC agent with its explicit config, `launch.py agents agents/qc_01_conveyor.json`. `SUGGESTION` |
| 7 | The Mosquitto ACL example misses `qc/…`, `autonomous/product/Transformation` and `fleet/preflight/#`, and repeats `persistence_location` | TSA `deploy/mosquitto/` | minor | Add the missing topics before enabling the ACL. `SUGGESTION` |
| 8 | On Windows, Ctrl+C on the launcher ends the children without cancelling a running motion | TSA `launch.py` on Windows | minor | Stop a moving robot with its own stop or e-stop first. See [Windows deployment](../08_Docker_Deployment/Windows_Deployment.md) |
| 9 | CRA: `accepted` is taken as a failure; no conveyor steps; QC timeout 30 s; robots without heartbeats | `central_agent/brain.py`, `planner.py` | blocker for the CRA | Do not drive the TSA robot agents with the CRA until fixed; see [AG08](../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) |
| 10 | `config.py` defaults `REQUIRE_CONFIRMATION` to `False` when `.env` does not set it | TSA `config.py` | design choice, risky | Always set `REQUIRE_CONFIRMATION=1` in `.env` (the Compose file sets it) |
| 12 | `.gitignore` misses HAR captures, alternate env files and TLS keys | TSA | minor | Do not commit captures or keys; add the patterns. `SUGGESTION` |
| 13 | A failed step is retried immediately, without a delay and without looking at the reason, so a cause that lasts seconds (e-stop, blocked path) uses up the retry budget | TSA `scheduler.py` [`_on_failure`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L445-L498) | — | The operator recovers with `reset_robot` after the cause is gone (scenario `amr_estop_recovery`). A delay before retries is a design change, not made here |
| 14 | The ONIX simulator never wraps the heading (`450 deg` after several missions) | TSA `tools/onix_simulator.py` | cosmetic, twin only | None needed; the driver compares wrapped angles |
| 15 | GUI confirm card kept its buttons during the answer, and a late echo turned a forwarded job's card into an error | TSA `simulation/gui/static/app.js` | fixed | Fixed on the documented branch and covered by the GUI checks of 2026-12-18 |

The knowledge base has no issue 11.

## Two configuration traps

- **Two places for one setting.** `OLLAMA_TIMEOUT_S` is 120 in the Compose file but defaults to 60 in `config.py`; `REQUIRE_CONFIRMATION` is 1 in the Compose file and the examples but `False` in `config.py`. A program started outside Compose without a complete `.env` gets the code defaults. See [Discrepancies](../13_Appendices/Discrepancies.md).
- **TEST and REAL namespaces.** TEST mode prefixes every topic with `sim/` and adds `-test` to client ids. A tool started without `--test` against the twin, or with `--test` against the plant, sees nothing. `fleetctl status` shows "no status" in that case ([TSA README L793](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L793)).
