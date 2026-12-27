# 12.2 Instructions for AI coding agents

Read this page and [Master project context](MASTER_PROJECT_CONTEXT.md) before touching any code. It restates the project's own instructions (KB 11), corrected where the code or the repositories now say otherwise (snapshot 2026-12-21). Each correction is marked **(corrected)**.

## 1. Reading order

1. [Master project context](MASTER_PROJECT_CONTEXT.md): everything in one place.
2. This page.
3. [Project status](PROJECT_STATUS.md): what works and what is blocked.
4. [Communication architecture](../02_System_Architecture/Communication_Architecture.md): the MQTT contract you must not break.
5. [Module reference](../04_Source_Code_Reference/Module_Reference.md) and [Class and function reference](../04_Source_Code_Reference/Class_and_Function_Reference.md): where things are.
6. In the repositories:
   - Task-Scheduler-Agent `README.md`, the authoritative operating manual;
   - `docs/COMMISSIONING.md` and `simulation/README.md`;
   - the conveyor and CRA READMEs.

## 2. Where to start a branch

| Repository | Work on top of | Never build on |
|---|---|---|
| Task-Scheduler-Agent | `master` (deployment fixes), `simulation` (twin and GUI), `claude/multi-product-switch-v1citz` (product switch) | `main`: stale, the GitHub default, committed credentials |
| conveyor_agent | `claude/multi-product-switch-v1citz` for firmware changes (FW 3.1); `main` is FW 3.0 | — |
| central-reasoning-agent | `claude/project-thread-3cz9ue` (local-LLM brain, owner-approved direction) | — |
| amr-agent, manipulator-agent, dobot-nova2-vla-control, robot_scheduler | `main` **(corrected: the KB had no access to these)** | — |

Then:

1. Open a **draft** pull request.
2. Drive it to passing tests before asking for review.
3. Leave merging to the owner.

## 3. Things you must never do without the owner's explicit approval

- merge, delete a branch, or push to `master` or `main`;
- change broker credentials, rotate keys, or edit `.env` on a machine;
- move a robot, start a motion, or upload firmware;
- change a hardware value (address, pose, joint angle, timing) without a measured value from the owner;
- commit `.env`, credentials, HAR captures or `knowledge.db`.

## 4. Handling credentials

Several files contain committed credentials ([list](../11_Developer_Reference/Maintenance_Guide.md#credentials-found-in-the-repositories)).

- Never print, copy, log or quote their values, in code, commits, pull requests, chat or documentation.
- Refer to them by file, line and constant name only.
- When you search files that may contain credentials, show line numbers and names, not the lines.
- Never ask a person to paste a secret into a chat.

## 5. Code conventions and hard constraints

See [Development guidelines](../11_Developer_Reference/Development_Guidelines.md): conventions in §3, the seven constraints in §4, the change checklist in §5. In short:

- Build topics with `config.topic()`.
- Call `modes.apply_cli_mode()` before `import config`.
- Do no long work in paho callbacks.
- Drivers return `done` / `failed` / `cancelled`.
- Keep the coupled timeouts consistent.
- Raise `STATE_VERSION` when the state shape changes.
- Keep the README current.

## 6. How to test

Commands, and the results to expect on 2026-12-21. **(corrected:** the KB's counts were 231/27 for TSA and 23 for the CRA**)**

```bash
# Task-Scheduler-Agent (repository root)
pip install -r requirements-dev.txt
python3 offline_demo.py -q                       # 11/11 scenarios passed, no broker
python3 -m pytest -q tests/test_validation.py tests/test_scheduler.py tests/test_modes.py tests/test_locations.py tests/test_stations.py   # 73 passed
TEST_MQTT_HOST=<local broker> TEST_MQTT_PORT=1883 python3 -m pytest -q   # 316 passed, 6 skipped (2026-12-18)
```

```bash
# Twin (Task-Scheduler-Agent/simulation)
COMPOSE_PROFILES=planner,mock-llm LLM_HOST=mock-llm docker compose up -d --build --wait
docker compose run --rm smoke                    # jobs completed: 2, failed: 0, then PASS
```

```bash
# central-reasoning-agent: 19 passed on main (23 on the LLM-brain branch, per the KB)
python3 -m pytest -q
```

```bash
# conveyor_agent, branch claude/multi-product-switch-v1citz only (needs g++)
sh test/host_sim/run.sh                          # ALL PASSED (0 failed checks), client and server
```

```bash
# amr-agent
python3 -m unittest -q test_scheduler_link       # OK
```

```bash
# manipulator-agent (scripts, not pytest)
python3 test_pick_runner.py && python3 test_manipulator.py && python3 test_ik_random.py && python3 test_vision_mqtt.py
```

```bash
# dobot-nova2-vla-control (also runs in GitHub Actions)
pip install -e ".[dev]" && python3 -m pytest -q tests   # 75 passed
```

Re-run only the failing tests while fixing, then the whole suite before opening a pull request. Details: [Testing procedures](../11_Developer_Reference/Testing_Procedures.md).

## 7. What must not be assumed

- That `robot_02…04` or `qc_02` exist. Only `robot_01` and `qc_01` are physical.
- That `package_area`, `waste_area` or `rest_position` have real poses. The twin's values are placeholders.
- That the DobotStudio Pro projects exist, or that `travel_joints` is known.
- That the CRA completes a job. It does not yet: it treats `accepted` as a failure (KB issue 9).
- That the vision-guided pick (manipulator-agent), the VLA controller or the mobile app are connected to the scheduler. **(corrected:** the code exists in their own repositories, but none of them is wired into the scheduler's arm contract; that is decision C1**)**
- That research-paper techniques (MARL, real-is-sim synchronisation, MCTS, a fine-tuned VLA policy) are implemented. They are not; see [Research status](../13_Appendices/Research_Status.md).
- Any hardware specification that no configuration file or README gives, any address beyond those in configuration files, or the Dobot address in the code being the cell's real one.
- That `REQUIRE_CONFIRMATION` is on. The code default is off ([config.py L110](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L110)); the Compose file sets 1.
- That a real Ollama model was tested in the twin. Only the mock was.
- That anything was run on Windows.

## 8. When requirements are unclear

- Ask the owner one concrete question with a recommended option.
- If the step is reversible (a branch, a draft pull request), continue on the most likely reading and say which reading you chose.
- When sources conflict, follow the code first, then the repository README, then the reports. Record the conflict ([Discrepancies](../13_Appendices/Discrepancies.md)).
- If information is missing, write "unknown". Never fill a gap with a plausible value.

## 9. Keeping the knowledge current

When you change behaviour:

1. Update the repository README.
2. Update the knowledge base files: status (KB 08), contracts (KB 04), decisions (KB 09) and the snapshot date of KB 12.
3. Run this manual's generators ([Maintenance guide](../11_Developer_Reference/Maintenance_Guide.md#updating-this-manual)).
