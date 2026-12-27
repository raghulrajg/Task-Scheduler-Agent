# 7.3 Windows commands

> **`WINDOWS-UNTESTED`: no command on this page was run during this work.** They are taken from the project's README, its `.bat` launchers and the simulation README. Known Windows limitations are listed at the end and in [Windows deployment](../08_Docker_Deployment/Windows_Deployment.md).

Shell: PowerShell unless stated. The project's README says to type `python` where it says `python3` (TSA README L100).

## Install the Task-Scheduler-Agent

Where: the install directory, e.g. `C:\robot-fleet`. Source: TSA README L93–99.

```powershell
cd C:\robot-fleet
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

If PowerShell refuses to run `venv\Scripts\activate` because of the execution policy, use `venv\Scripts\python.exe` directly in the commands below (the `.bat` launchers do this).

Keeping `.env` across an update of an old install (README L135): `copy .env .env.keep` before the update, then copy it back.

## Launchers (REAL mode unless stated)

Where: the repository root; each `.bat` file changes to the repository root itself (`cd /d "%~dp0..\.."`) and runs `venv\Scripts\python.exe launch.py …`. Source: `deploy\windows\*.bat`, README L401–402.

| Purpose | Command | Runs |
|---|---|---|
| Preflight (nothing moves) | `deploy\windows\check.bat` | `launch.py check` and pauses |
| Central server | `deploy\windows\server.bat` | `launch.py server` (scheduler + reasoning agent) |
| Conveyor QC agent | `deploy\windows\agents.bat agents\qc_01_conveyor.json` | `launch.py agents …` |
| Robot PC | `deploy\windows\robot.bat robot_01` | `launch.py robot robot_01` — `NEEDS-HW`, moves the robot when jobs arrive |
| Scanner PC (variant) | `deploy\windows\scanner.bat qc_01` | `launch.py scanner qc_01` |
| TEST mode on the broker | `deploy\windows\test.bat` | `launch.py test` (scheduler + simulated fleet) |

**Stop with Ctrl+C in the launcher window, not by closing the window** (README L407–408): Ctrl+C lets the agents cancel their running action first. Known issue 8 (knowledge base): on Windows, Ctrl+C may not cancel a motion that is already running; keep a hand on the e-stop.

Start on boot: create a Windows Task Scheduler task "At startup" that runs the `.bat` file (README L402–403). No task definition is provided by the project.

## Operator console and tools

The Python tools take the same arguments as on Ubuntu, with `python` instead of `python3` and backslashes in paths:

```powershell
python tools\fleetctl.py status
```

```powershell
python offline_demo.py -q
```

See [Ubuntu commands](Ubuntu_Commands.md#operate-operator-console) for every `fleetctl` sub-command and its expected output.

## Docker Desktop (digital twin)

Where: `simulation\` in the TSA repository, with Docker Desktop using the WSL 2 backend. Source: simulation README L58–59 ("Run the commands in PowerShell or a WSL shell; keep the volumes as they are").

```powershell
cd simulation
copy .env.example .env
docker compose up -d --build --wait
```

Open `http://localhost:8080`. All other Compose commands are identical to [Docker commands](Docker_Commands.md).

## Windows limitations (from the project's documentation)

| Limitation | Effect | Source |
|---|---|---|
| Named volumes required for SQLite and state files | do not replace them with bind mounts to a Windows folder (SQLite WAL is not safe there) | compose comment on `recorder-data`; simulation README L58–59 |
| Ctrl+C does not reliably cancel motion | stop the robot with the e-stop if needed | knowledge base known issue 8 |
| No USB pass-through to Linux containers in Docker Desktop by default | hardware with USB/serial (gripper, Opta programming) cannot be reached from the containers; run those tools natively | general Docker Desktop behaviour; no hardware containers exist in the project today |
| Line endings | the repository's `.gitattributes` (added in the simulation branch) keeps shell scripts and Compose files with LF endings | TSA branch `claude/sim-hw-integration` |
