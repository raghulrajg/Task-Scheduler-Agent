# 7.4 Docker commands

**Where to run:** `Task-Scheduler-Agent/simulation/`, on any host with Docker Engine and the Compose plugin (Ubuntu) or Docker Desktop (Windows). The Compose project is named `fleet-twin` ([`docker-compose.yml` L16](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml#L16)); the mirror file's project is `fleet-mirror` ([`docker-compose.mirror.yml` L10](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.mirror.yml#L10)). Containers are named `fleet-twin-<service>-1`.

**Sources:** [`simulation/README.md`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/README.md) (line numbers below) and the comments in `simulation/docker-compose*.yml`.

**What was run.** The Docker daemon was not running during the documentation pass of 2026-12-20/21. Only the `config` checks, which need no daemon, were run then; they are logged in [`output/command_verification.md`](../output/command_verification.md).

The stack commands tagged `VERIFIED (2026-12-18)` were run on Ubuntu during the WP1/WP2 verification of 2026-12-18. That run used the working tree that became commit `cae4ac3`; the later commits (`0f07f06`, `367b762`) changed only the README and its images.

In this cloud environment the image had to be built with the proxy's CA certificate. The verified start was therefore `docker build … --secret id=extra_ca,…` followed by `docker compose up -d --no-build --wait` (the path README L56 describes), not `up --build`.

## Validate the configuration (no daemon needed)

| Purpose | Command | Tag | Expected |
|---|---|---|---|
| All services of every profile | `docker compose --profile planner --profile mock-llm --profile llm --profile central --profile test config --services` | `VERIFIED` (check `sim-compose-services`, 2026-12-21) | 15 names in varying order: `broker`, `ollama`, `ollama-pull`, `mock-llm`, `twin`, `agent-amr`, `agent-arm`, `agent-qc`, `scheduler`, `reasoning`, `central`, `gui`, `recorder`, `smoke`, `scenarios` |
| Services without `.env` | `docker compose config --services` | `VERIFIED` (check `sim-compose-default`) | the 7 services that have no profile: `broker`, `recorder`, `twin`, `agent-amr`, `agent-arm`, `agent-qc`, `gui`. With `.env` copied from `.env.example`, `COMPOSE_PROFILES=planner,llm` adds `scheduler`, `reasoning`, `ollama` and `ollama-pull`. |
| Mirror file | `MQTT_BROKER_HOST=<broker address> docker compose -f docker-compose.mirror.yml config --services` | `VERIFIED` (check `sim-compose-mirror`, run with a documentation address) | `gui-mirror`. Without `MQTT_BROKER_HOST`, Compose stops with `set MQTT_BROKER_HOST (the plant EMQX)` ([mirror L23](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.mirror.yml#L23)). |

## Life cycle of the twin stack

| Purpose | Command | Tag | Expected | If it fails |
|---|---|---|---|---|
| Create the settings file | `cp .env.example .env` | `FROM-DOCS` (README L40) | `.env` exists. Choose the profiles, model, ports and GUI password in it. | — |
| Build and start, wait for health (documented form) | `docker compose up -d --build --wait` | `FROM-DOCS` (README L41) | Returns when every service is healthy. With profile `llm`, the first start downloads `llama3:8b` (about 4.7 GB). | `--wait` fails and names the service that is not up (README L46–48). See [Docker troubleshooting](../10_Troubleshooting/Docker_Troubleshooting.md). |
| Build behind a TLS-inspecting proxy | `docker build --secret id=extra_ca,src=/path/ca.crt -f simulation/Dockerfile -t fleet-twin ..` | `FROM-DOCS` (README L56). `VERIFIED (2026-12-18)` in the equivalent form run from the repository root with build context `.`. | Image `fleet-twin:latest`. The certificate is mounted only during the build ([Dockerfile L9–12](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/Dockerfile#L9-L12)). | Never disable TLS checks to get past the proxy. |
| Start without rebuilding | `docker compose up -d --no-build --wait` | `VERIFIED (2026-12-18)` with `COMPOSE_PROFILES=planner,mock-llm` and `LLM_HOST=mock-llm` | Every container `Healthy`. Returned exit 0 after 29–30 s. | as above |
| Follow the model download (profile `llm`) | `docker compose logs -f ollama-pull` | `FROM-DOCS` (README L42) | Ends with `success`, once. | Check the network and the free disk space. |
| Status | `docker compose ps` | `VERIFIED (2026-12-18)` (run as `docker compose ps --format 'table {{.Service}}\t{{.State}}\t{{.Health}}'`) | Every service `running` and `healthy`. `central` has no health check (README L46). | `unhealthy`: read the health output (see [Inspect the running stack](#inspect-the-running-stack)) and `docker compose logs <service>`. |
| Logs of all services | `docker compose logs --no-color` | `VERIFIED (2026-12-18)` | Every service's log. Logs are rotated at `LOG_MAX_SIZE` × `LOG_MAX_FILE` (README L51). | — |
| Logs of one service, followed | `docker compose logs -f scheduler` (any service name) | `FROM-CONFIG` | That service's log as it is written. | — |
| Restart the broker | `docker compose restart broker` | `VERIFIED (2026-12-18)` | All services healthy again 20 s later; a smoke test afterwards passed. | The broker keeps no state (`persistence false`); publishers rebuild the retained messages. |
| Restart the scheduler | `docker compose restart scheduler` | `VERIFIED (2026-12-18)` | A smoke test afterwards passed (2/2). The queue is kept on the `scheduler-state` volume. | — |
| Restart the twin | `docker compose restart twin` | `VERIFIED (2026-12-18)` | Counters, bins and poses are restored. A part held in the gripper is counted as `lost_on_restart` (README L141–142). | — |
| Stop and remove containers | `docker compose down` | `FROM-DOCS` (README L143) | Containers are removed; volumes are kept. | — |
| Fresh plant | `docker compose down`, then `docker volume rm fleet-twin_twin-state` | `FROM-DOCS` (README L143) | Counters, bins and poses start again from `twin_layout.json`. | "volume is in use": stop the stack first. |
| Remove everything | `docker compose down -v` | `FROM-DOCS` (README L144) | **Also deletes the scheduler state, the recording and the downloaded model.** | — |

## Tests inside the stack (profile `test`)

| Purpose | Command | Tag | Expected |
|---|---|---|---|
| Two structured jobs end to end | `docker compose run --rm smoke` | `VERIFIED (2026-12-18)` (run as `… smoke python3 -m simulation.tools.smoke_test --jobs 2`, which is the default command) | `jobs completed: 2  failed: 0 …`, then `PASS: every part went through QC and ended in the right bin`, exit 0 |
| One job through the LLM | `docker compose run --rm smoke python3 -m simulation.tools.smoke_test --prompt --jobs 1` | `FROM-DOCS` (README L106) | as above |
| All seven scenarios | `docker compose run --rm scenarios` | `VERIFIED (2026-12-18)` (run with `--out /out/results3.json --keep-going` and a mounted output folder) | `7 of 7 scenarios passed`, exit 0, in about 15 minutes (README L111) |
| List the scenarios | `docker compose run --rm scenarios python3 -m simulation.tools.scenarios --list` | `FROM-DOCS` (README L112). The same module with `--list` is `VERIFIED` without Docker (check `sim-scenarios-list`). | seven names |
| Chosen scenarios | `docker compose run --rm scenarios python3 -m simulation.tools.scenarios grasp_failure_retry amr_estop_recovery` | `FROM-DOCS` (README L113) | one `PASS` line each |
| KPIs of the recording | `docker compose exec recorder python3 -m simulation.tools.report /app/state/fleet.db` | `VERIFIED (2026-12-18)` (with `exec -T`) | KPI tables: jobs, success rate, throughput, step times, accept latency, QC wait, retries, heartbeat gaps and misroutes (README L134–136) |

## Variants

| Variant | Command | Tag | Note |
|---|---|---|---|
| Offline LLM stand-in | In `.env`: `COMPOSE_PROFILES=planner,mock-llm` and `LLM_HOST=mock-llm`. Then start as above. | `VERIFIED (2026-12-18)` | A rule-based stand-in for Ollama, with no model download (README L55). |
| Smaller model | `OLLAMA_MODEL=llama3.2:3b` (or `llama3.2:1b`) in `.env` | `FROM-DOCS` (README L54) | For CPU-only machines. |
| Ollama already on the host | `LLM_HOST=host.docker.internal` and no `llm` profile | `FROM-DOCS` (README L57–58) | On Linux, the host's Ollama must listen beyond 127.0.0.1. |
| NVIDIA GPU | `docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d` | `FROM-DOCS` (README L53) | Needs the NVIDIA Container Toolkit. |
| Orchestrator B (CRA) | `COMPOSE_PROFILES=central,llm ORCHESTRATOR=central docker compose up -d --build` | `FROM-DOCS` (README L184) | Needs `central-reasoning-agent` checked out next to the repository (or `CENTRAL_AGENT_DIR`). The CRA does not complete a job yet (README L187–191). |
| Mirror the real plant | `docker compose -f docker-compose.mirror.yml --env-file ../.env up -d --build` | `FROM-DOCS` (README L154), `NEEDS-HW` (needs the plant broker) | GUI on `http://<server>:8081`. Read-only unless `GUI_ALLOW_CONTROL=1` (README L148). |
| Open the ports to the network | `BROKER_BIND=0.0.0.0`, `GUI_BIND=0.0.0.0`, `OLLAMA_BIND=0.0.0.0` in `.env`, then set `GUI_PASSWORD` | `FROM-DOCS` (README L48–51) | The broker is anonymous. By default every port listens on 127.0.0.1 only. |

## Inspect the running stack

| Purpose | Command | Tag | Expected |
|---|---|---|---|
| A recent health-check output of a container (Docker keeps the last five results; index 0 is the oldest of them) | `docker inspect --format '{{(index .State.Health.Log 0).Output}}' fleet-twin-agent-amr-1` | `VERIFIED (2026-12-18)` | e.g. `healthy: robot_01/amr online, heartbeat 2.7 s old, ready=True` |
| Health of one agent by hand | `docker compose exec agent-amr python3 -m simulation.tools.healthcheck agent robot_01/amr` | `FROM-CONFIG`. The same command is the container's health check ([compose L145](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml#L145)); its output is `VERIFIED` in the row above. | exit 0 and a `healthy:` line |
| Scheduler health by hand | `docker compose exec scheduler python3 -m simulation.tools.healthcheck scheduler` | `FROM-CONFIG` ([compose L173](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml#L173)) | `healthy: scheduler running, status … s old` |
| Watch all simulated traffic from inside the broker container | `docker compose exec broker mosquitto_sub -t 'sim/#' -v` | `FROM-CONFIG`. The broker image has `mosquitto_sub`: its health check uses it ([compose L75](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml#L75)). Listener 1883 carries the TEST namespace under `sim/` ([mosquitto.conf](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/mosquitto/mosquitto.conf)). | one line per message: the topic, then the payload |
| Watch from the host (needs the `mosquitto-clients` package) | `mosquitto_sub -h 127.0.0.1 -p 1883 -t 'sim/#' -v` | `FROM-CONFIG` (port bound to 127.0.0.1 by default; anonymous listener) | as above |
| Inject a fault without the GUI | `docker compose exec broker mosquitto_pub -t sim/twin/control -m '{"cmd": "belt_jam", "on": true}'` | `FROM-CONFIG`. Topic `<prefix>twin/control` ([engine L96](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L96)); command names from [`TwinEngine.control` L157–244](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L157-L244). | A `belt JAMMED` event in the GUI's event log. Send `"on": false` to clear it. |

The twin accepts these `cmd` values on `twin/control`. Parameters are in brackets.

- **AMR:** `amr_estop`, `amr_localization` (`value`), `amr_block`, `amr_battery` (`value`), `amr_teleport` (`location`, or `x`, `y`, `theta`).
- **Arm:** `arm_alarm` (`code`), `arm_fail_next`, `arm_home`.
- **Camera:** `camera_offline`, `camera_force` (`verdict`), `camera_rates`.
- **Belt and Opta:** `belt_jam`, `opta_reset`, `opta_stop`, `clear_part` (`where`).
- **Twin:** `speed` (`value`), `noise` (`knobs`, `seed`), `reset_stats`.

Switch-type commands take `"on": true|false` (default `true`). An unknown name is logged as `unknown command`.
