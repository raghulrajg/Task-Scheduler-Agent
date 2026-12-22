# 8.2 Ubuntu deployment

Ubuntu is the project's primary platform. Two deployments run on it:

1. **Real plant (REAL mode), native Python under systemd.** This is how the cell is meant to run. It is documented in TSA README §2 and §6.6 and in `docs/COMMISSIONING.md`. **None of these steps was run during this work**: no plant hardware or plant broker was available. Tags: `FROM-DOCS`, and `NEEDS-HW` where a device is needed.
2. **Digital twin (TEST mode) in Docker.** Verified on Ubuntu on 2026-12-18 ([Docker commands](../07_Command_Reference/Docker_Commands.md)).

Commands for both are collected in [Ubuntu commands](../07_Command_Reference/Ubuntu_Commands.md); this page explains the deployment.

## 1. Machines and what runs on each

| Machine | Runs | systemd unit | Source |
|---|---|---|---|
| Central server | scheduler and reasoning agent (`launch.py server`); usually also the QC agent for the conveyor | `robot-fleet-server`, `robot-fleet-agent@qc_01_conveyor` | README L395–397 |
| Robot PC (on the AMR) | the robot's subsystem agents: AMR (ONIX) and arm (Dobot) | `robot-fleet-robot@robot_01` | README L396 |
| Scanner PC (variant) | the scanner bridge, when QC is done by a camera PC rather than the conveyor | `robot-fleet-scanner@qc_01` with `robot-fleet-agent@qc_01_scanner` on the server | README L398 |
| Broker host | EMQX, already in place at the site ("nothing to install for the broker, because you already run EMQX") | — | README L81–82 |
| Ollama host | `llama3:8b` for the reasoning agent (`OLLAMA_HOST` in `.env`) | — | `.env.example` |
| Arduino Opta | conveyor firmware; publishes verdicts over Wi-Fi MQTT | — (firmware) | [AG07](../03_Agent_Documentation/Individual_Agent_Manuals/AG07_Conveyor_Opta_Firmware.md) |

Network requirement (COMMISSIONING §1, L52–56): the ONIX API is only on the robot's own network. The robot PC therefore needs one interface on that network **and** one on the factory network, or a two-interface gateway PC. The Opta's own broker address (`MQTT_BROKER_IP` in the sketch) must be the same EMQX as `MQTT_BROKER_HOST` in `.env`.

## 2. Install on each host

Python 3.9 or newer (README L81). The commissioning guide's install block, [COMMISSIONING L57–64](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L57-L64), is reproduced here with the repository URL as a placeholder:

```bash
sudo useradd -r -m -d /opt/robot-fleet fleet
sudo -u fleet git clone <repo> /opt/robot-fleet && cd /opt/robot-fleet
sudo -u fleet python3 -m venv venv && sudo -u fleet venv/bin/pip install -r requirements.txt
sudo -u fleet cp .env.example .env && sudo -u fleet chmod 600 .env   # then edit
sudo -u fleet venv/bin/python launch.py check                        # preflight
```

Tag `FROM-DOCS`, not run here.

> **Finding: the first two lines will probably fail as written.** `useradd -m` creates `/opt/robot-fleet` and copies the files of `/etc/skel` into it. On Ubuntu these are `.bash_logout`, `.bashrc` and `.profile`, checked in this environment. `git clone` refuses a destination that is not empty: in a test here it ended with `fatal: destination path … already exists and is not an empty directory` (exit 128).
>
> Suggested fix (**not tested**; the owner should decide):
> - create the user without `-m` and give it the directory before cloning, or
> - clone into an empty directory and point the units at it.
>
> Listed in [Discrepancies](../13_Appendices/Discrepancies.md).

The README's shorter Linux recipe ([README L84–92](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L84-L92)) installs into the current directory. Its optional extra steps:

- `requirements-dev.txt`: tests and the ONIX simulator.
- `amr_tools/requirements.txt`: the AMR desktop tools.

The systemd units below assume the COMMISSIONING layout: `/opt/robot-fleet`, owned by user `fleet`, with the virtual environment in `venv/` (README L392).

## 3. Configure

Copy `.env.example` to `.env`, set the broker, credentials, Ollama and site values, and keep the file at mode 600. The keys are listed in [Ubuntu commands → configure](../07_Command_Reference/Ubuntu_Commands.md).

Two points matter under systemd:

- **No comment after a value on the same line.** systemd's `EnvironmentFile` reads `KEY=value  # note` as the value `value  # note` (KB known issue 5).
- **Never commit `.env`.** It is untracked since README §3.1. An install from an older version is updated with the `.env.keep` procedure (README L135, COMMISSIONING L65–68).

## 4. The systemd units

Files: [`deploy/systemd/`](https://github.com/raghulrajg/Task-Scheduler-Agent/tree/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/systemd). Installed with `sudo cp deploy/systemd/*.service /etc/systemd/system/ && sudo systemctl daemon-reload` (README L394).

| Unit | `ExecStart` (in `/opt/robot-fleet`) | `Restart` | `TimeoutStopSec` |
|---|---|---|---|
| [`robot-fleet-server.service`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/systemd/robot-fleet-server.service) | `venv/bin/python launch.py server` | `always`, after 3 s | 30 s |
| [`robot-fleet-robot@.service`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/systemd/robot-fleet-robot@.service) | `venv/bin/python launch.py robot %i` (`%i` = robot id, e.g. `robot_01`) | `always`, after 3 s | 40 s |
| [`robot-fleet-agent@.service`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/systemd/robot-fleet-agent@.service) | `venv/bin/python launch.py agents agents/%i.json` (e.g. `qc_01_conveyor`) | `always`, after 3 s | 40 s |
| [`robot-fleet-scanner@.service`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/systemd/robot-fleet-scanner@.service) | `venv/bin/python launch.py scanner %i` (e.g. `qc_01`) | `always`, after 3 s | 20 s |

All four units run as `User=fleet` with `EnvironmentFile=/opt/robot-fleet/.env`. They start after `network-online.target`, stop with `KillSignal=SIGTERM`, and are wanted by `multi-user.target`. **No unit depends on another.** Every program connects to the broker on its own and keeps retrying, so the start order between machines is not enforced by systemd.

## 5. Start-up order

The commissioning guide brings the cell up phase by phase ([Physical device integration](../06_Hardware_Integration/Physical_Device_Integration.md)). For a running cell the sensible order follows from what each program waits for:

1. **Broker (EMQX)** reachable from every host.
2. **Ollama** answering (`OLLAMA_HOST`); otherwise the reasoning agent cannot plan. The scheduler alone runs with `launch.py server --no-llm`.
3. **Central server:**
   - `sudo systemctl enable --now robot-fleet-server`
   - `sudo systemctl enable --now robot-fleet-agent@qc_01_conveyor`
4. **Robot PC:** `sudo systemctl enable --now robot-fleet-robot@robot_01`. Before that, check from the robot PC with `launch.py check robot_01`, with someone at the emergency stop.
5. **Opta** powered, with its MQTT link up; its verdicts appear on `autonomous/product/Transformation`.
6. **Preflight** from any host: `venv/bin/python launch.py check`. It checks the EMQX login, publish/subscribe, Ollama, the running scheduler and the agents online (README L215–217).

## 6. Shut-down

| Action | Command | What happens |
|---|---|---|
| Stop one role | `sudo systemctl stop robot-fleet-robot@robot_01` (or the other units) | SIGTERM reaches `launch.py`, which stops its programs. An agent that stops first **cancels its running action on the hardware** (README L405–408). systemd waits up to `TimeoutStopSec`, then kills. |
| Restart a role | `sudo systemctl restart robot-fleet-server` | as stop, then start. The scheduler reloads its saved queue (`state/scheduler_state.json`). |
| Foreground run | Ctrl+C in the `launch.py` terminal | same clean shutdown |
| Whole cell | stop the robot PC units first, then the central server | robots stop moving before the scheduler goes away |

`systemctl stop` and `restart` are standard verbs on the documented units (`FROM-CONFIG`); the README documents `enable --now` and `journalctl`.

## 7. Serial and USB permissions

| Device | Where | Requirement | Source |
|---|---|---|---|
| Feetech gripper (RS-485 via USB adapter, `/dev/ttyUSB*`) | manipulator-agent, VLA controller | the user in group `dialout`: `sudo usermod -aG dialout "$USER"`, then log in again | manipulator README L93, VLA README L117 (OS command, `NEEDS-HW`) |
| Arduino Opta (USB, for upload and the serial console) | any PC with the Arduino IDE | Not covered by the conveyor README. USB serial devices on Ubuntu normally belong to group `dialout` too; check with `ls -l /dev/ttyACM*`. | suggestion, not tested |
| Dobot Nova 2, ONIX AMR | Ethernet / Wi-Fi | no local device permission; network reachability only | [Communication interfaces](../06_Hardware_Integration/Communication_Interfaces.md) |

Docker containers get **no** USB or serial devices in this project. The compose files map none, so hardware stays with the native deployment.

## 8. The broker side (optional hardening)

The project assumes an existing EMQX. In the words of [`deploy/emqx/acl.conf.example`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/emqx/acl.conf.example): "Today every component can log in as one EMQX user; that works." Two example files describe least-privilege accounts:

- **EMQX 5 authorization rules** (`deploy/emqx/acl.conf.example`): one user per role (`fleet_scheduler`, `fleet_reasoning`, `fleet_hmi`, `robot_01`, `qc_01`, `opta_conveyor`, `fleet_test` for `sim/#`).
- **A Mosquitto alternative** ([`deploy/mosquitto/fleet.conf`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/mosquitto/fleet.conf) with [`acl.example`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/mosquitto/acl.example)): persistence on, a TLS listener on 8883, no anonymous access, a password file and an ACL.

Neither file was applied or tested here. The KB lists gaps in these ACLs (known issue 7). The Mosquitto example, for instance, has no rules for the QC topics (`qc/qc_01/…`, `autonomous/product/Transformation`) that the EMQX example covers.

## 9. Docker on Ubuntu (digital twin)

| Item | Value | Tag |
|---|---|---|
| Engine and Compose plugin | Install Docker Engine and the Compose plugin as described in Docker's documentation for Ubuntu. The project gives no install commands. | — |
| Versions used for this manual's checks | `docker --version` → `Docker version 29.9.3, build 5457199` · `docker compose version` → `Docker Compose version v5.7.1` | `VERIFIED` (2026-12-21; client only, no daemon running) |
| Start the twin | `cd simulation && cp .env.example .env && docker compose up -d --build --wait` | `FROM-DOCS`; the equivalent build-then-`--no-build` form is `VERIFIED (2026-12-18)` |
| Behind a TLS-inspecting proxy | `docker build --secret id=extra_ca,src=/path/ca.crt -f simulation/Dockerfile -t fleet-twin ..` | `FROM-DOCS` (simulation README L56) |
| Host Ollama instead of the `llm` profile | `LLM_HOST=host.docker.internal`; on Linux the host's Ollama must listen beyond 127.0.0.1 | `FROM-DOCS` (simulation README L57–58) |

The twin stack and the real deployment can run on the same Ubuntu host. The twin uses its own broker on 127.0.0.1:1883 and only `sim/` topics; the real programs use the plant EMQX. If a local Mosquitto already listens on 1883, set `MQTT_PORT` in `simulation/.env` to a free port.
