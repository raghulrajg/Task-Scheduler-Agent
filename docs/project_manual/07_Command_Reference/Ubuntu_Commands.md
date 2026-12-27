# 7.2 Ubuntu commands

Shell: bash. Tags as defined in [Command conventions](Command_Conventions.md). Docker commands are on [Docker commands](Docker_Commands.md); per-agent commands on [Agent commands](Agent_Commands.md).

## Install the Task-Scheduler-Agent (any host)

Where: the host's install directory (`/opt/robot-fleet` in the project's deployment). Source: TSA README L84–92. Tag `FROM-DOCS` (the same packages were installed in a virtual environment for the checks of this pass).

```bash
cd /opt/robot-fleet
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

```bash
pip install -r requirements-dev.txt
```

The second line is only for tests and the ONIX simulator (adds `pytest`, `websockets`). `amr_tools/requirements.txt` is needed only for the AMR desktop tools (adds `requests`; without it `amr_tools/amr_agent.py` fails at import, observed in this pass).

The production install from the commissioning guide (§1, L59–63) creates a dedicated user `fleet` and protects `.env`:

```bash
sudo useradd -r -m -d /opt/robot-fleet fleet
```

```bash
sudo -u fleet cp .env.example .env && sudo -u fleet chmod 600 .env
```

| Expected | Errors and fixes |
|---|---|
| `pip` ends with "Successfully installed …" | `ModuleNotFoundError: paho` later → the venv is not active, or `requirements.txt` was not installed |

## Configure

Edit `.env` (never commit it). Keys: broker host, port, user and password, `RUN_MODE`, `OLLAMA_HOST`/`OLLAMA_MODEL`, `REQUIRE_CONFIRMATION`, `LOG_LEVEL`. Site data: `site.json`, `robots_metadata.json`, `agents/*.json`, `stations.json` (see [Data flow](../02_System_Architecture/Data_Flow.md#configuration-data-read-at-start)).

Known pitfall (known issue 5): an inline comment after a value in `.env` can break the value under systemd, for example disabling `REQUIRE_CONFIRMATION`. Put comments on their own lines.

## Preflight (nothing moves)

Where: any host with the `.env` of the deployment. Tag `FROM-DOCS` (`--help` `VERIFIED`).

```bash
python3 launch.py check
```

Expected: a report of broker login and publish/subscribe, Ollama, the running scheduler, agents online. Add a robot id (`check robot_01`) to read that robot's hardware state, `--test` for the TEST namespace.

## Start in the foreground (REAL mode)

Tag `FROM-DOCS`; robot roles `NEEDS-HW`. Ctrl+C stops all child programs (25 s grace, then kill).

| Machine | Command | Starts |
|---|---|---|
| Central server | `python3 launch.py server` | scheduler + reasoning agent (`--no-llm` without the reasoning agent) |
| Central server | `python3 launch.py agents agents/qc_01_conveyor.json` | conveyor QC agent |
| Robot PC | `python3 launch.py robot robot_01` | AMR and arm agents of `robot_01` — **moves the robot when jobs arrive** (`NEEDS-HW`) |
| Scanner PC (variant) | `python3 launch.py scanner qc_01 --command "<program>"` | scanner bridge (not used with the conveyor) |

## Start on boot (systemd)

Where: each host, project installed at `/opt/robot-fleet` and owned by `fleet`. Source: TSA README L391–399 and commissioning guide §9. Tag `FROM-DOCS`; unit names checked in `deploy/systemd/`.

```bash
sudo cp deploy/systemd/*.service /etc/systemd/system/ && sudo systemctl daemon-reload
```

```bash
sudo systemctl enable --now robot-fleet-server
```

```bash
sudo systemctl enable --now robot-fleet-robot@robot_01
```

```bash
sudo systemctl enable --now robot-fleet-agent@qc_01_conveyor
```

| Action | Command | Note |
|---|---|---|
| Status | `systemctl status robot-fleet-server` | standard systemd verb on the project's unit |
| Stop | `sudo systemctl stop robot-fleet-robot@robot_01` | the agent cancels its running action first; the guide asks to check that this stops a driving robot (`NEEDS-HW`) |
| Restart | `sudo systemctl restart robot-fleet-server` | the scheduler restores its state file |
| Follow the log | `journalctl -u robot-fleet-server -f` | scheduler + reasoning agent (README L399) |
| Follow robot logs | `journalctl -u robot-fleet-robot@robot_01 -f` | commissioning cheat-sheet |

Units restart on failure (`Restart=always`, `RestartSec=3`); stop timeouts are 30 s (server), 40 s (robot, agent) and 20 s (scanner).

## Operate (operator console)

Where: any host with the deployment's `.env`. Source: `tools/fleetctl.py` L5–18, README L370–389. Tag `FROM-DOCS` (usage `VERIFIED`). Add `--test` to address the TEST namespace.

```bash
python3 tools/fleetctl.py status
```

| Purpose | Command | Expected |
|---|---|---|
| Fleet and tasks | `python3 tools/fleetctl.py status` | robots, health problems, tasks; "scheduler STOPPED / no status" if the scheduler is not running |
| Live events | `python3 tools/fleetctl.py watch` | stream of `scheduler/events` |
| Natural-language job | `python3 tools/fleetctl.py prompt "take ABCD from manufacturing_1, check it, good to packaging"` | waits up to 90 s for `hmi/feedback`; prints the confirm command when needed |
| Confirm or reject | `python3 tools/fleetctl.py confirm <request_id>` · `reject <request_id>` | only when `REQUIRE_CONFIRMATION=1` |
| Structured job | `python3 tools/fleetctl.py submit my_job.json` | `task_accepted` or `task_rejected` |
| Cancel | `python3 tools/fleetctl.py cancel <task_id>` | robots stop their current action |
| Reset after recovery | `python3 tools/fleetctl.py reset <robot_id>` | refused while the robot carries an active task; **check physically first** |
| Maintenance | `python3 tools/fleetctl.py maintenance <robot_id> on` (`off` to return) | robot not allocated |
| Follow one job | `python3 manual_runner.py` (or `manual_runner.py my_job.json`) | submits to the running scheduler and follows it |

## Tests and dry runs

Where: the repository named. Tag `VERIFIED` with the results of the 2026-12-21 check run unless stated.

| Repository | Command | Result |
|---|---|---|
| TSA | `python3 offline_demo.py -q` | 11 scenarios PASS, 1.3 s |
| TSA | `python3 -m pytest -q -p no:cacheprovider tests/test_validation.py tests/test_scheduler.py tests/test_modes.py …` (offline subset, see `tools/command_checks.json`) | 73 passed |
| TSA | `python3 -m pytest` (full suite, with a local Mosquitto for the broker tests) | 316 passed, 6 skipped (2026-12-18) |
| CRA | `python3 -m pytest -q` | 19 passed |
| amr-agent | `python3 -m unittest -q test_scheduler_link` | OK |
| manipulator-agent | `python3 test_pick_runner.py` · `test_manipulator.py` · `test_ik_random.py` · `test_vision_mqtt.py` | each exits 0 |
| dobot-nova2-vla-control | `python3 -m pytest -q tests` | 75 passed (about 110 s) |

## USB and serial access

The manipulator and VLA READMEs require the user to be in the `dialout` group for the gripper's USB–RS-485 adapter (manipulator README L93, VLA README L117). The standard Ubuntu command for that requirement (an operating-system command, not from the project; log out and in afterwards):

```bash
sudo usermod -aG dialout "$USER"
```

The Opta is programmed and monitored over USB with the Arduino IDE (Serial Monitor at 115200 baud, conveyor README L35).
