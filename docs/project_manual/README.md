# Agentic IIoT Robot Cell — System Manual, Agent Documentation and Operational Handbook

This manual documents the **existing** software of the agentic IIoT robot cell (an ONIX mobile base carrying a Dobot Nova 2 arm, and a camera-inspected conveyor controlled by an Arduino Opta), as found in seven GitHub repositories on 2026-12-20. It was written by reading the source code first and checking documentation against it. **No application code was changed to write it.**

| Audience | Start here |
|---|---|
| New team members and reviewers | [Project overview](01_Project_Introduction/Project_Overview.md) → [Overall architecture](02_System_Architecture/Overall_Architecture.md) |
| Operators | [GUI operation manual](09_Graphical_Manual/GUI_Operation_Manual.md) → [Simulation execution](05_Simulation_Manual/Simulation_Execution.md) → [Common errors](10_Troubleshooting/Common_Errors.md) |
| Software developers | [Agent index](03_Agent_Documentation/Agent_Index.md) → [Module reference](04_Source_Code_Reference/Module_Reference.md) → [Development guidelines](11_Developer_Reference/Development_Guidelines.md) |
| Robotics and hardware engineers | [Hardware architecture](06_Hardware_Integration/Hardware_Architecture.md) → [Physical device integration](06_Hardware_Integration/Physical_Device_Integration.md) |
| Maintainers and DevOps | [Docker architecture](08_Docker_Deployment/Docker_Architecture.md) → [Command reference](07_Command_Reference/Command_Conventions.md) → [Maintenance guide](11_Developer_Reference/Maintenance_Guide.md) |
| AI coding agents | [Master project context](12_AI_Agent_Knowledge/MASTER_PROJECT_CONTEXT.md) → [AI agent instructions](12_AI_Agent_Knowledge/AI_AGENT_INSTRUCTIONS.md) |

## How to read the status marks

Every feature, agent and command carries one or more marks. They are deliberately conservative: a mark is only as strong as the evidence named next to it.

| Mark | Meaning |
|---|---|
| `IMPLEMENTED` | The code exists in the named repository and commit. |
| `TESTED-SIM` | Exercised in simulation (digital twin, simulated robots or fakes) with a recorded pass. |
| `NEEDS-HW-VALIDATION` | Implemented, but never confirmed with the physical device. |
| `PARTIAL` | Implemented with known gaps that stop it from doing its job end to end. |
| `PROPOSED` | Described in reports, roadmap or research only; **not implemented**. |
| `PHYSICAL-HW` | A physical device or wiring, not software. |
| `BLOCKED` | Implemented, but cannot run until missing on-site data is supplied. |
| `UNTESTED` | Implemented, with no automated test and not run in this documentation pass. |

Commands carry the tags `VERIFIED` (run on Linux during this work, with the observed result and date: the documentation pass of 2026-12-20/21, whose 50-check run is logged in `output/command_verification.md`, or the simulation verification of 2026-12-18), `FROM-DOCS` (copied from a README, docstring or unit file and checked against the code, but not run here), `FROM-CONFIG` (a standard Docker or Mosquitto sub-command applied to a service, port or topic from the project's configuration; not run here), `NEEDS-HW` (needs the physical device; never run here) and `WINDOWS-UNTESTED`. See [Command conventions](07_Command_Reference/Command_Conventions.md).

Diagram colours: green = implemented, orange = partial, grey dashed = proposed, blue with a thick border = physical hardware, purple = simulation, yellow = data store.

## Baseline: what was documented

<!-- BEGIN GENERATED: baseline -->
| Repository | Local checkout | Branch documented | Commit | Commit date |
|---|---|---|---|---|
| [Task-Scheduler-Agent](https://github.com/raghulrajg/Task-Scheduler-Agent) | `/home/user/raghulrajg/task-scheduler-agent` | `claude/sim-hw-integration` | [`367b762`](https://github.com/raghulrajg/Task-Scheduler-Agent/commit/367b7622cb903918a2052c739a37d2c150dc50e0) | 2026-12-19 |
| [central-reasoning-agent](https://github.com/raghulrajg/central-reasoning-agent) | `/home/user/central-reasoning-agent` | `main` | [`4b2ae3e`](https://github.com/raghulrajg/central-reasoning-agent/commit/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015) | 2026-11-09 |
| [conveyor_agent](https://github.com/raghulrajg/conveyor_agent) | `/home/user/raghulrajg/conveyor_agent` | `main` | [`843a0d6`](https://github.com/raghulrajg/conveyor_agent/commit/843a0d6a7ec60c282dba906b2ffc4b2aa322a988) | 2026-10-12 |
| [amr-agent](https://github.com/raghulrajg/amr-agent) | `/home/user/raghulrajg/amr-agent` | `main` | [`51665d8`](https://github.com/raghulrajg/amr-agent/commit/51665d8b7312df199f31b1cc06a8711aaf02ce76) | 2026-11-03 |
| [manipulator-agent](https://github.com/raghulrajg/manipulator-agent) | `/home/user/raghulrajg/manipulator-agent` | `main` | [`ca758da`](https://github.com/raghulrajg/manipulator-agent/commit/ca758da3df78e46c3b4afb24cad7c5dca24432db) | 2026-10-18 |
| [dobot-nova2-vla-control](https://github.com/raghulrajg/dobot-nova2-vla-control) | `/home/user/dobot-nova2-vla-control` | `main` | [`a30bb13`](https://github.com/raghulrajg/dobot-nova2-vla-control/commit/a30bb13ab8dd86e1f9c1139fec31265a93ab4830) | 2026-12-20 |
| [robot_scheduler](https://github.com/raghulrajg/robot_scheduler) | `/home/user/raghulrajg/robot_scheduler` | `main` | [`87a9610`](https://github.com/raghulrajg/robot_scheduler/commit/87a96102745dddee7678a397c6c6f596bf2bd578) | 2026-10-13 |
<!-- END GENERATED -->

The other remote branches. **+ahead** counts commits that are on the branch but not in the documented code; those are **not** documented as implemented. **−behind** counts documented commits the branch lacks. A branch with +0 is fully contained in what this manual documents:

<!-- BEGIN GENERATED: branches -->
| Repository | Remote branch | Last commit | Date | Ahead / behind the documented commit |
|---|---|---|---|---|
| Task-Scheduler-Agent | `claude/multi-product-switch-v1citz` | `5a90a40` | 2026-10-13 | +3 / −6 |
| Task-Scheduler-Agent | `claude/system-manual` | `65abeba` | 2026-12-22 | +1 / −0 |
| Task-Scheduler-Agent | `claude/task-scheduler-deploy-prep-3do74y` | `a641745` | 2026-10-13 | +0 / −7 |
| Task-Scheduler-Agent | `main` | `a8ce4e4` | 2026-12-22 | +1 / −0 |
| Task-Scheduler-Agent | `master` | `8fc7d0d` | 2026-10-13 | +0 / −6 |
| Task-Scheduler-Agent | `simulation` | `2363663` | 2026-12-03 | +0 / −5 |
| central-reasoning-agent | `claude/project-thread-3cz9ue` | `debc233` | 2026-11-09 | +2 / −0 |
| conveyor_agent | `claude/multi-product-switch-v1citz` | `b2e8d7c` | 2026-10-13 | +3 / −0 |
| manipulator-agent | `digital-twin` | `0f15231` | 2026-10-30 | +10 / −0 |
| dobot-nova2-vla-control | `claude/zen-lovelace-kv37dm` | `2af8de7` | 2026-12-20 | +0 / −1 |
| robot_scheduler | `claude/multi-product-switch-v1citz` | `0ff3caa` | 2026-10-13 | +2 / −0 |
<!-- END GENERATED -->

## Contents

| Chapter | Files |
|---|---|
| 01 Project introduction | [Project overview](01_Project_Introduction/Project_Overview.md) · [Objectives and requirements](01_Project_Introduction/Objectives_and_Requirements.md) · [Technology review](01_Project_Introduction/Technology_Review.md) |
| 02 System architecture | [Overall](02_System_Architecture/Overall_Architecture.md) · [Multi-agent](02_System_Architecture/Multi_Agent_Architecture.md) · [Communication](02_System_Architecture/Communication_Architecture.md) · [Data flow](02_System_Architecture/Data_Flow.md) · [Diagram index](02_System_Architecture/Architecture_Diagrams/README.md) |
| 03 Agent documentation | [Agent index](03_Agent_Documentation/Agent_Index.md) · [Agent communication](03_Agent_Documentation/Agent_Communication.md) · [Execution workflows](03_Agent_Documentation/Agent_Execution_Workflows.md) · 17 [individual manuals](03_Agent_Documentation/Agent_Index.md#individual-manuals) |
| 04 Source code reference | [Repository structure](04_Source_Code_Reference/Repository_Structure.md) · [Module reference](04_Source_Code_Reference/Module_Reference.md) · [Class and function reference](04_Source_Code_Reference/Class_and_Function_Reference.md) · [Source code mapping](04_Source_Code_Reference/Source_Code_Mapping.md) |
| 05 Simulation | [Architecture](05_Simulation_Manual/Simulation_Architecture.md) · [Execution](05_Simulation_Manual/Simulation_Execution.md) · [Configuration](05_Simulation_Manual/Simulation_Configuration.md) |
| 06 Hardware integration | [Hardware architecture](06_Hardware_Integration/Hardware_Architecture.md) · [Communication interfaces](06_Hardware_Integration/Communication_Interfaces.md) · [Physical device integration](06_Hardware_Integration/Physical_Device_Integration.md) |
| 07 Command reference | [Conventions](07_Command_Reference/Command_Conventions.md) · [Ubuntu](07_Command_Reference/Ubuntu_Commands.md) · [Windows](07_Command_Reference/Windows_Commands.md) · [Docker](07_Command_Reference/Docker_Commands.md) · [Agents](07_Command_Reference/Agent_Commands.md) · [Debugging](07_Command_Reference/Debugging_Commands.md) |
| 08 Docker deployment | [Docker architecture](08_Docker_Deployment/Docker_Architecture.md) · [Ubuntu](08_Docker_Deployment/Ubuntu_Deployment.md) · [Windows](08_Docker_Deployment/Windows_Deployment.md) · [GitHub Actions CI/CD](08_Docker_Deployment/GITHUB_ACTIONS_CI_CD.md) |
| 09 Graphical manual | [System diagrams](09_Graphical_Manual/System_Diagrams.md) · [Workflow diagrams](09_Graphical_Manual/Workflow_Diagrams.md) · [Sequence diagrams](09_Graphical_Manual/Sequence_Diagrams.md) · [State machines](09_Graphical_Manual/State_Machine_Diagrams.md) · [GUI operation manual](09_Graphical_Manual/GUI_Operation_Manual.md) |
| 10 Troubleshooting | [Common errors](10_Troubleshooting/Common_Errors.md) · [Agents](10_Troubleshooting/Agent_Troubleshooting.md) · [Docker](10_Troubleshooting/Docker_Troubleshooting.md) · [Hardware](10_Troubleshooting/Hardware_Troubleshooting.md) |
| 11 Developer reference | [Guidelines](11_Developer_Reference/Development_Guidelines.md) · [Testing](11_Developer_Reference/Testing_Procedures.md) · [Maintenance](11_Developer_Reference/Maintenance_Guide.md) · [Future development](11_Developer_Reference/Future_Development.md) |
| 12 AI agent knowledge | [Master context](12_AI_Agent_Knowledge/MASTER_PROJECT_CONTEXT.md) · [Instructions](12_AI_Agent_Knowledge/AI_AGENT_INSTRUCTIONS.md) · [Capabilities](12_AI_Agent_Knowledge/AGENT_CAPABILITIES.md) · [Status](12_AI_Agent_Knowledge/PROJECT_STATUS.md) |
| 13 Appendices | [Technical decisions](13_Appendices/Technical_Decisions.md) · [Discrepancies](13_Appendices/Discrepancies.md) · [Unresolved questions](13_Appendices/Unresolved_Questions.md) · [Research status](13_Appendices/Research_Status.md) · [Glossary](13_Appendices/Glossary.md) |

## Outputs and how they are built

The Markdown files in this folder are the **editable source of truth**. The HTML and PDF editions are generated from them and must not be edited by hand.

| Output | Location |
|---|---|
| Standalone HTML manual (navigation, search, embedded diagrams and screenshots) | `output/Agentic_IIoT_Robot_Cell_Manual.html` |
| Consolidated PDF manual (cover, table of contents, numbered sections, page numbers) | `output/Agentic_IIoT_Robot_Cell_Manual.pdf` |
| Diagram files (one SVG per figure, with an index) | [`02_System_Architecture/Architecture_Diagrams/`](02_System_Architecture/Architecture_Diagrams/README.md) |
| Command verification log of this pass | [`output/command_verification.md`](output/command_verification.md) |
| Manual validation report (links, code references, diagrams, secrets scan) | `output/manual_validation.md` |

The generators live in `tools/`: `gen_reference.py` (function reference and the generated blocks in these files), `expand_links.py` (source-link shorthand to GitHub permalinks), `verify_commands.py` (runs the safe commands; `--rewrite` re-renders the log without running them), `redact.py` (replaces device addresses in text copied from the repositories), `check_manual.py` (validation), `mmd_check.js` (renders the Mermaid diagrams) and `build_manual.py` with `print_pdf.js` (the HTML and PDF editions, the diagram SVG files and the diagram index). See [Maintenance guide](11_Developer_Reference/Maintenance_Guide.md#updating-this-manual).

## Credentials

Several committed files contain credentials (broker passwords, Wi-Fi settings, an API key, a TOTP secret). **This manual names the files and constants but never reproduces a value.** The list is in the [Maintenance guide](11_Developer_Reference/Maintenance_Guide.md#credentials-found-in-the-repositories). Rotate them, because one repository is public.
