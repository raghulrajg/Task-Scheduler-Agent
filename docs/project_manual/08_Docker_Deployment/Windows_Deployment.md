# 8.3 Windows deployment

> **Status: `WINDOWS-UNTESTED`.** No command on this page was run on Windows during this work. Everything here comes from the project's own files: TSA README §2 and §6.6, the `.bat` launchers, `simulation/README.md` and `.gitattributes`. It is checked against the code, but has not been tried. Validation on a Windows 10/11 machine is an open item in [Unresolved questions](../13_Appendices/Unresolved_Questions.md).

Two deployments are possible on Windows, as on Ubuntu:

- the real-mode Python programs, started by `.bat` launchers;
- the digital twin in Docker Desktop.

The commands are on [Windows commands](../07_Command_Reference/Windows_Commands.md).

## 1. Real mode with the `.bat` launchers

### Install (PowerShell, README L93–99)

```powershell
cd C:\robot-fleet
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Type `python` where the README says `python3` (README L100). The `.env` file is the same as on Ubuntu (copy `.env.example`, then edit). Keep it out of shared folders.

### Launchers

Each file in [`deploy\windows\`](https://github.com/raghulrajg/Task-Scheduler-Agent/tree/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/windows) changes to the repository root (`cd /d "%~dp0..\.."`) and runs `venv\Scripts\python.exe launch.py <role> %*`, passing its arguments on. The virtual environment must therefore be `venv\` in the repository root.

| File | Runs | Example | Machine |
|---|---|---|---|
| [`server.bat`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/windows/server.bat) | `launch.py server` | `server.bat` (`--no-llm` for the scheduler only) | central server |
| [`agents.bat`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/windows/agents.bat) | `launch.py agents` | `agents.bat agents\qc_01_conveyor.json` | central server |
| [`robot.bat`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/windows/robot.bat) | `launch.py robot` | `robot.bat robot_01` | robot PC |
| [`scanner.bat`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/windows/scanner.bat) | `launch.py scanner` | `scanner.bat qc_01` (program from `SCANNER_COMMAND` in `.env`) | scanner PC |
| [`test.bat`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/windows/test.bat) | `launch.py test` | `test.bat --jobs 3` | any |
| [`check.bat`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/windows/check.bat) | `launch.py check`, then `pause` | `check.bat robot_01` | any |

### Start at boot and stop

- **Start on boot:** create a Task Scheduler task with the trigger "At startup" that runs the launcher (README L401–403). Windows has no equivalent of the systemd units, so there is no automatic restart of the launcher itself. `launch.py` still restarts a program that crashes.
- **Stop:** press Ctrl+C in the launcher window. Do **not** close the window (README L407–408). Closing it kills the programs without the clean shutdown, in which an agent cancels its running action on the hardware first. KB known issue 8 records this Windows Ctrl+C behaviour.

### Line endings

[`.gitattributes`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/.gitattributes) sets these line endings:

- LF for every text file, because the same files are mounted into Linux containers.
- CRLF for `*.bat`, `*.cmd` and `*.ps1`.

The file was added on branch `claude/sim-hw-integration` (commit `15319ca`, in PR #6) and **is not on `main`**. A Windows clone of `main` with `core.autocrlf=true` turns the shell scripts and configuration files into CRLF. Those then fail inside the Linux containers of the twin.

## 2. Digital twin with Docker Desktop

From `simulation/README.md` L59–60:

- Docker Desktop with the **WSL 2 backend**.
- Run the commands in PowerShell or in a WSL shell. They are the same as on Ubuntu ([Docker commands](../07_Command_Reference/Docker_Commands.md)).
- **Keep the named volumes.** SQLite and the state files are not safe on a Windows bind mount, which is why the compose file uses named volumes for every piece of state.

| Topic | What applies on Windows |
|---|---|
| Starting | `cd simulation`, `copy .env.example .env` (PowerShell: `Copy-Item .env.example .env`), `docker compose up -d --build --wait` |
| Ollama already installed on Windows | `LLM_HOST=host.docker.internal` and no `llm` profile; works on Windows, macOS and Linux (simulation README L57–58) |
| GPU | `docker-compose.gpu.yml` needs NVIDIA GPU support in Docker Desktop (WSL 2); not tried |
| Ports | the same 127.0.0.1 binds as on Linux; the GUI is at `http://localhost:8080` |
| TLS-inspecting proxy | the same `docker build --secret id=extra_ca,…` route (simulation README L56) |

## 3. Device access from Windows

| Device | Native Windows program | In Docker Desktop |
|---|---|---|
| ONIX AMR (HTTP/WebSocket) | yes; the robot PC needs a route to the robot's network | not needed: the twin emulates it |
| Dobot Nova 2 (TCP 29999/30004) | yes, network only | not needed: the twin emulates it |
| Feetech gripper (USB–RS485) | COM port; the manipulator and VLA code expect Linux device names (`/dev/ttyUSB*`), so a Windows port name has to be passed explicitly. Not tried. | none: the project maps no USB or serial device into a container |
| Arduino Opta (USB) | Arduino IDE for Windows (upload, Serial Monitor) | none |
| Camera (RealSense, SC3000) | not covered by the project's Windows notes | none |

The twin is therefore the only Docker workload on Windows. Hardware-in-the-loop runs (`launch.py test --hardware …`) use the native programs.

## 4. Windows limitations

| Limitation | Effect | Source |
|---|---|---|
| Nothing was run on Windows in this work | every Windows command is `WINDOWS-UNTESTED` | this manual |
| No systemd | start at boot through Task Scheduler; no supervisor for the launcher itself | README L401–403 |
| Closing the launcher window skips the clean shutdown | an agent may not cancel its running hardware action | README L407–408, KB issue 8 |
| `.gitattributes` only on the PR branch | CRLF risk for the Docker build on `main` checkouts | `.gitattributes` header |
| AMR Agent desktop app (`amr-agent`) | its ReadMe gives the same `python` commands for Windows; not tried | [AG09](../03_Agent_Documentation/Individual_Agent_Manuals/AG09_AMR_Agent_App.md) |
| Flutter operator app | `flutter build windows` is possible in principle; the app was not built | [AG17](../03_Agent_Documentation/Individual_Agent_Manuals/AG17_Operator_Mobile_App.md) |
