# 7.1 Command conventions

Every command in this manual comes from the project itself: a README, a docstring, a unit file, a `.bat` launcher, the Compose and broker configuration, or the command-line parser of a program. None was invented. Each one carries tags that say how far it was checked.

## Tags

| Tag | Meaning |
|---|---|
| `VERIFIED` | Run on Linux during this work, with the observed result written next to it: in the documentation pass (final run 2026-12-21 05:11 UTC, logged by `tools/verify_commands.py` in [`output/command_verification.md`](../output/command_verification.md)) or in the simulation verification of 2026-12-18 (Docker stack, restarts, smoke test, scenarios, GUI checks; the logs of that run are summarised in [Simulation execution](../05_Simulation_Manual/Simulation_Execution.md)), as stated with the date. |
| `FROM-DOCS` | Copied from the project's documentation or parser and checked against the code (option names, sub-commands, files), but **not run** here, usually because it needs a broker, Docker daemon, hardware or another OS. |
| `FROM-CONFIG` | Assembled from the project's configuration rather than copied from a document: a standard Docker Compose or Mosquitto client sub-command applied to a service name, port or topic taken from `docker-compose.yml`, `mosquitto.conf` or the topic functions in the code. **Not run** here. |
| `NEEDS-HW` | Needs the physical device. It may move a robot or a belt. Never run here. |
| `WINDOWS-UNTESTED` | Windows syntax from the project's documentation or `.bat` files. **No Windows command was run during this work.** |

## Result of the command check run

Run on 2026-12-21 (05:11 UTC) with `tools/verify_commands.py`: **50 checks, 50 pass, 0 fail, 0 not run.** A check passes when the exit code equals the expected one; three checks expect a non-zero exit and document it:

| Check | Expected exit | Why |
|---|---|---|
| `tsa-fleetctl-usage` (`python3 tools/fleetctl.py` without arguments) | 1 | prints the usage |
| `tsa-stations-check` (`python3 tools/amr_stations.py check`) | 1 | three locations have no pose yet |
| `vla-dry-run-list` (`python3 -m nova2_vla --dry-run list`) | 2 | `robot.table_z_m` is not set in `config/cell.yaml` |

The full log with command, directory, exit code, duration and an output excerpt per check is [`output/command_verification.md`](../output/command_verification.md).

## How commands are written

- Each block names **where to run it** (machine and directory). Paths are relative to the repository root unless stated.
- Ubuntu commands use `python3`; the project's README says to type `python` on Windows (TSA README L100).
- Values in angle brackets are placeholders: `<broker>`, `<user>`, `<password>`, `<dobot-ip>`, `<task_id>`. **Never paste real credentials into documents or chat.**
- Hardware commands are in separate rows or blocks, marked `NEEDS-HW` and, where they move something, **moves**.
- Windows PowerShell and Ubuntu shell commands are kept on separate pages: [Ubuntu commands](Ubuntu_Commands.md), [Windows commands](Windows_Commands.md).

## Where each kind of command is documented

| Page | Content |
|---|---|
| [Ubuntu commands](Ubuntu_Commands.md) | installation, configuration, start/stop of the real-mode services, logs, tests |
| [Windows commands](Windows_Commands.md) | PowerShell installation, `.bat` launchers, Docker Desktop |
| [Docker commands](Docker_Commands.md) | the simulation and mirror stacks |
| [Agent commands](Agent_Commands.md) | per agent: start, stop, restart, standalone run, Docker, logs, debug, communication test, status |
| [Debugging commands](Debugging_Commands.md) | MQTT inspection, health checks, recorder queries, driver self-checks |
