# 11.3 Maintenance guide

Routine care of the running system, where its state lives, the credentials that must be rotated, and how to keep this manual current. Commands are from the repositories' own documentation unless tagged otherwise. The full command list is in [Agent commands](../07_Command_Reference/Agent_Commands.md).

## 1. Daily checks

| Check | Command | Where | Expected | Tag |
|---|---|---|---|---|
| Fleet status | `python3 tools/fleetctl.py status`; for the TEST namespace `python3 tools/fleetctl.py --test status` | central server | scheduler `running`; every robot `idle` or `busy`, none `offline` | `FROM-DOCS` ([README L793](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L793)) |
| Live events | `python3 tools/fleetctl.py watch` | central server | events as they happen | `FROM-DOCS` ([fleetctl.py L13](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/fleetctl.py#L13)) |
| Preflight | `python3 launch.py check` | central server | `OK` lines; a `WARN` names something to look at ([launch.py L297–379](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L297-L379)) | `FROM-DOCS` |
| Server log | `journalctl -u robot-fleet-server -f` | central server (systemd) | no repeating errors | `FROM-DOCS` ([README L399](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L399)) |
| Twin status | `docker compose ps` | `simulation/` | every service `running` and `healthy` | `VERIFIED` (2026-12-18) |
| Twin logs | `docker compose logs --no-color` | `simulation/` | — | `VERIFIED` (2026-12-18) |

## 2. Where the state lives

Back up these items, or know that they are rebuilt on purpose. None of them belongs in git.

| State | Location | Kept across restarts | Notes |
|---|---|---|---|
| Scheduler jobs and robot records | `state/scheduler_state.json` (REAL), `state/test_scheduler_state.json` (TEST), or `SCHEDULER_STATE_PATH` ([config.py L86–87](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L86-L87)) | yes; reloaded with a 30 s grace for robots to report | A state file of another version is refused ([scheduler.py L661–668](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L661-L668)). Move it aside only after checking the robots by hand |
| Machine configuration | `.env` on each machine, never committed | — | Template: [`.env.example`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/.env.example) |
| Site data | `site.json`, `robots_metadata.json`, `stations.json`, `agents/*.json` | in git | Poses and timings change only with measured values |
| Twin plant | Docker volume `fleet-twin_twin-state` | yes, except parts in flight | Fresh plant: [Docker troubleshooting](../10_Troubleshooting/Docker_Troubleshooting.md) |
| Twin scheduler | Docker volume `fleet-twin_scheduler-state` | yes | — |
| Recording | Docker volume `fleet-twin_recorder-data` (SQLite `fleet.db`) | yes | Retention `RECORDER_KEEP_DAYS`, size cap `RECORDER_MAX_MB` ([simulation README L132–133](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/README.md?plain=1#L132-L133)) |
| Language model | Docker volume `fleet-twin_ollama` | yes | `docker compose down -v` deletes it, so the next start downloads about 4.7 GB again |
| CRA knowledge | `knowledge.db` (written by `python3 train.py`); in the twin, Docker volume `fleet-twin_central-knowledge` | yes | Never commit `knowledge.db` (KB 11 §6) |

The twin volume names are the Compose project name `fleet-twin` ([compose L16](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml#L16)) plus the volume names of [L279–284](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml#L279-L284). Only `fleet-twin_twin-state` is named in the documentation ([README L143](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/README.md?plain=1#L143)); the others follow the same rule (`FROM-CONFIG`).

## 3. Logs

| Where | Rotation | Source |
|---|---|---|
| Docker services | json-file driver, `LOG_MAX_SIZE` (default 10 MB) × `LOG_MAX_FILE` (default 5) per container | [compose L18–23](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml#L18-L23) |
| systemd services | the system journal; settings of the host | [robot-fleet-server.service L4](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/systemd/robot-fleet-server.service#L4) |
| Opta | none: events go to the USB Serial Monitor at 115200 baud | [conveyor README L35](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L35) |

## 4. Updating the software

| Target | Steps | Tag |
|---|---|---|
| Real plant (systemd) | Pull the new revision of the deployment branch in `/opt/robot-fleet` as user `fleet`. Install dependencies if `requirements.txt` changed: `venv/bin/pip install -r requirements.txt`. Then `sudo systemctl restart robot-fleet-server` and the agent units. Do it when no job is running | `FROM-CONFIG` (paths and units from [deploy/systemd](https://github.com/raghulrajg/Task-Scheduler-Agent/tree/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/systemd)) |
| Twin | `docker compose up -d --build --wait` in `simulation/` | `FROM-DOCS` |
| Opta | Upload the sketch from the Arduino IDE. Check `FW_VERSION` with the `VERSION` command afterwards | `NEEDS-HW` |
| Phone app | Build with Flutter | `UNTESTED` |

Before an update that changes the scheduler state format (`STATE_VERSION`, [scheduler.py L78](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L78)), finish or cancel every job: the new version refuses the old file.

## Credentials found in the repositories

The files below contain credentials or credential-like values committed to git. **This manual names them but never reproduces a value.** Task-Scheduler-Agent is a public repository, so treat these values as known to anyone. Rotate them on the device or service, then remove them from the files. Removing a value from the file does not remove it from git history.

| Repository | File and line | What | Branches checked |
|---|---|---|---|
| Task-Scheduler-Agent | `.env` (committed) | MQTT broker host, user name and password; Ollama host | in the head of `main` (last changed 2026-09-15). `master`, `simulation` and `claude/sim-hw-integration` no longer track it, but they contain `main`'s history, so the values are still in their git history |
| Task-Scheduler-Agent | `config.py` L24–25 on `main` | the same MQTT user name and password as code defaults | head of `main` (and so in the history of every later branch); on `master` the defaults are empty ([config.py L70–71 on master](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/8fc7d0d56a91480fafb155b106fc537a34e56a90/config.py#L70-L71)) |
| Task-Scheduler-Agent | [drivers/onix.py L71](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L71) `WEB_APP_API_KEY` | ONIX web-app API key | current branch |
| Task-Scheduler-Agent | [tools/onix_simulator.py L32](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py#L32) `WEB_APP_API_KEY` | the key the simulator expects | current branch |
| Task-Scheduler-Agent | [amr_tools/amr_client.py L22](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L22) `API_KEY`; [amr_tools/onix_client.py L68](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L68) `API_KEY` | ONIX API key | current branch |
| amr-agent | [amr_client.py L22](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L22) `API_KEY` | ONIX API key | `main` |
| conveyor_agent | both deploy sketches, L150–155: `WIFI_SSID`, `WIFI_PASSWORD`, `MQTT_BROKER_IP`, `MQTT_USERNAME`, `MQTT_PASSWORD` | Wi-Fi network and broker credentials | `main` |
| conveyor_agent | [python/mqtt_monitor.py L18–21](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/mqtt_monitor.py#L18-L21) | broker address, user name and password | `main` |
| robot_scheduler | [lib/main.dart L24](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L24) `adminSecretKey` | a TOTP secret of the app's mock admin login | `main` |
| robot_scheduler | [lib/main.dart L59–63](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L59-L63) `MqttConfig` | broker host, user name and password | `main` |

Scan: `git grep` on 2026-12-21 for assignments to names containing `PASS`, `SECRET`, `TOKEN`, `API_KEY`, `PWD` or `SSID` in every repository, plus a check of `.env` on four Task-Scheduler-Agent branches. Test files and Markdown were left out; other branches were not scanned.

**Recommended action** (KB 10, roadmap A5; [COMMISSIONING L34–38](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L34-L38)):

1. Change the broker password and the ONIX key on the devices.
2. Put the new values only in each machine's `.env` and in the sketch that is uploaded (for the Opta, a `secrets.h` that is not committed).
3. Remove the values from the files on every branch.

Rotating the values is an owner decision. This manual changes nothing.

## Updating this manual

The Markdown files are the source of truth. Run the generators from this manual's `tools/` folder, in this order, after the repositories have been updated to the revisions to document. Paths to the checkouts are set in [`tools/manual_config.json`](../tools/manual_config.json).

```bash
python3 tools/gen_reference.py
```

Writes the function reference (`04_Source_Code_Reference/Function_Reference/`) and every `<!-- BEGIN GENERATED … -->` block from the checkouts (`symbols.json`, module table, repository structure, branches). With `--check` it writes nothing and exits 1 if any of these files would change. Text copied from the repositories (docstrings, signatures) passes through `tools/redact.py`, which replaces device addresses with `x.x.x.x`; loopback, netmasks, private network ranges written as networks and the RFC 5737 documentation addresses are kept.

```bash
python3 tools/expand_links.py
```

Turns source links written as `[text](@KEY/path#Ln-Lm)` into GitHub permalinks at the checked-out commit. It is safe to run again.

```bash
python3 tools/verify_commands.py --python <venv>/bin/python
```

Re-runs the safe commands of `tools/command_checks.json` with a Python that has the repositories' dependencies (default: the Python running the script, or `VERIFY_PYTHON`), and rewrites `output/command_verification.md` and `.json`. The checks never contact a robot, a PLC or a remote broker. A check that needs a package that is not installed is reported as *not run*, not as a failure. `--only id1,id2` runs selected checks. `--rewrite` runs nothing: it re-renders the `.md` and `.json` from the existing `.json`, for example after a change to the redaction. The recorded output passes through `tools/redact.py` like the generated reference.

```bash
python3 tools/check_manual.py
```

Checks links and anchors, GitHub permalinks (the commit exists in the local checkout, the path is a file or folder as linked, the line range exists), leftover `@KEY` shorthand, plain README line references, the generated blocks (it runs `gen_reference.py --check`), Mermaid diagrams (render) and their captions, files that nothing links to, and a secrets scan. The secrets scan collects the credential values committed in the repositories (all branches) and reports any of them, any device address and any e-mail address found in the manual's files, including the HTML and the text of the PDF in `output/`. It prints only file, line and variable name, never a value. Writes `output/manual_validation.md`. It exits non-zero on an error.

The Mermaid render check is `tools/mmd_check.js` (`node tools/mmd_check.js [--render] FILE.md …`). It needs Node.js 18 or later, Playwright with Chromium, and Mermaid 11: install it once with `npm install mermaid@11` in this folder, or point `--mermaid-js PATH` (or the `MERMAID_JS` variable) at an existing `mermaid.min.js`. `--no-mermaid` skips the render check; captions are still checked.

```bash
python3 tools/build_manual.py
```

Builds `output/Agentic_IIoT_Robot_Cell_Manual.html` (one self-contained file: navigation, search, expandable sections, diagrams as inline SVG, screenshots embedded) and `output/Agentic_IIoT_Robot_Cell_Manual.pdf` (A4 with cover, contents, list of figures, bookmarks, running headers and page numbers; wide diagrams get landscape pages). It also writes every diagram as an SVG file into `02_System_Architecture/Architecture_Diagrams/` and fills the diagram-index block of that folder's README. It renders the diagrams with `tools/mmd_check.js` and prints the PDF with `tools/print_pdf.js`, so it needs the same Node.js, Playwright and Mermaid as above, plus the Python packages `markdown-it-py`, `Pygments` and `PyMuPDF`. `--html-only` skips the PDF, `--mermaid-js PATH` names the Mermaid bundle (default: `MERMAID_JS`, then `node_modules`) and `--keep-temp` keeps the intermediate HTML and PDF files.

When the code changes, also check by hand:

- **Line numbers quoted in prose.** `check_manual.py` checks only that the lines exist.
- **Results tagged `VERIFIED`.** Re-run them, or change the tag.
- **Screenshots.** Retake them when the GUI changes. They were taken with a browser script that is not kept in a repository.
