# 10.2 Agent troubleshooting

Problems grouped by agent (IDs as in the [agent index](../03_Agent_Documentation/Agent_Index.md)). Messages are quoted from the code; the File column links to the line that produces them. Fix status tags are defined in [Common errors](Common_Errors.md). Commands: where a command needs the physical device it is marked `NEEDS-HW`; `fleetctl` and `launch.py check` are `FROM-DOCS` (TSA README §11, [L788–815](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L788-L815)), and the Docker forms are in [Docker commands](../07_Command_Reference/Docker_Commands.md).

## AG01 Reasoning Agent

All messages arrive on `hmi/feedback` and appear on the GUI's confirmation card and in its event log.

| Problem | Cause | File | Diagnose | Expected | Fix |
|---|---|---|---|---|---|
| `language model error: …` | Ollama not reachable, model not pulled, or the call timed out | [reasoning_agent.py L149](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L149) | Twin: `docker compose logs reasoning`; GUI Links row "language model" | Links row `ok` | Start Ollama and pull the model (`ollama-pull` service in the twin); check `OLLAMA_HOST/PORT/MODEL` in `.env`. `FROM-DOCS` |
| `not understood: …` | The model returned `{"error": …}` | [L151–153](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L151-L153) | read the card | — | Rephrase with a product, a source and the two destinations |
| Instruction rejected, for example `missing required keys`, `success_dest and fail_dest must differ` | The model's JSON failed validation against `site.json` | [validation.py L114–156](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L114-L156) | the card shows `error` and `llm_output` | — | Rephrase; location names must be those of `site.json` |
| `agent busy, prompt dropped` | More than 100 prompts waiting | [L133–135](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L133-L135) | — | — | Wait and resend |
| `confirmation timed out; prompt discarded` | No answer within 300 s | [L206–213](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L206-L213) | — | — | Resend the prompt and confirm in time |
| `nothing awaiting confirmation with this request_id` | Second answer, expired request, or a restart of the agent (pending confirmations are kept only in memory) | [L200](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L200) | — | — | Resend the prompt. A late echo does not change a card that was already forwarded |
| Jobs from the mobile app never start | The app cannot send `hmi/confirm` while `REQUIRE_CONFIRMATION=1` | [AG17](../03_Agent_Documentation/Individual_Agent_Manuals/AG17_Operator_Mobile_App.md) | `python3 tools/fleetctl.py watch` shows the waiting request | — | Confirm with the GUI or `fleetctl confirm <request_id>` ([README L373](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L373)). `FROM-DOCS` |
| Confirmation is skipped on a systemd host | Inline comment after `REQUIRE_CONFIRMATION=1` in `.env` (KB issue 5) | [config.py L28–32](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L28-L32), [L110](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L110) | `grep -n REQUIRE_CONFIRMATION /opt/robot-fleet/.env` (`FROM-CONFIG`: the unit's `EnvironmentFile`, [robot-fleet-server.service L14](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/systemd/robot-fleet-server.service#L14)) | `REQUIRE_CONFIRMATION=1` with nothing after it | Put the comment on its own line, then `sudo systemctl restart robot-fleet-server`. `SUGGESTION` |

## AG02 Task Scheduler

| Problem | Cause | File | Diagnose | Expected | Fix |
|---|---|---|---|---|---|
| `Another scheduler is already running (lock <state>.lock)` | A second scheduler on the same state file | [scheduler_service.py L44–59](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L44-L59) | `python3 tools/fleetctl.py status` | one scheduler | Stop the duplicate; there must be exactly one scheduler per namespace |
| `<state file> has state version …, expected …; move it aside to start fresh` | State file from another version | [scheduler.py L661–668](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L661-L668) | look at the file named in the message | — | Move the file aside (it holds in-flight work: check robots by hand first). `FROM-DOCS` (the message) |
| `fleetctl status`: *scheduler STOPPED* / *no status* | Scheduler not running, or `--test` does not match the stack | [README L793](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L793) | `python3 tools/fleetctl.py status` | `running` | Start `launch.py server` (or `launch.py test`). `FROM-DOCS` |
| `task_rejected` event | Instruction invalid for this site (unknown location, no robot can inspect at that zone, no base has coordinates) | [scheduler_service.py L76–86](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L76-L86) | event log, `error` field | `task_accepted` | Fix the instruction or the site data. Missing poses: see E01 in [Common errors](Common_Errors.md) |
| Job stuck, Jobs shows `waiting`; event `subtask_queued` with a reason | No robot passes the allocation checks (health, capability, zone, coordinates), or the belt is busy | [`_try_dispatch` L301–351](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L301-L351) | `python3 tools/fleetctl.py status` shows why for each robot | the step dispatches when a robot frees up | Remove the reason given; queued steps retry on every heartbeat change. `FROM-DOCS` ([README L796](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L796)) |
| Robot stays in `error` after the cause is gone | By design: the scheduler never frees a robot that may hold a part | [scheduler.py L27–36](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L27-L36) | robot card reason | — | Recover the part, then `reset_robot` (GUI **Reset** or `fleetctl reset <robot>`). `FROM-DOCS` ([README L814](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L814)) |
| `reset_robot` refused | Subtask in flight, carrier of an active task, or its belt in use | [`_cmd_reset_robot` L571–591](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L571-L591) | the `command_result` event | `robot_reset` event | Cancel the task, or wait for the robot to confirm the cancel. `FROM-DOCS` ([README L808](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L808)) |
| A retry fails at once after an e-stop or a blocked path | Retries are immediate (KB issue 13) | [`_on_failure` L445–498](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L445-L498) | event log: `subtask_retry` then failure within a second | — | Clear the cause, then `reset_robot`. A retry delay would be a design change. `SUGGESTION` |

## AG03 Robot agent runtime

Refusals are sent as a retained `failed` status and logged by the scheduler.

| Problem | Cause | File | Diagnose | Expected | Fix |
|---|---|---|---|---|---|
| `busy with <subtask>` | A second task arrived while one runs | [robot_agent.py L216](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L216) | heartbeat `busy`, `current` | — | Normal under a retry race; the scheduler retries or reassigns |
| `action '…' not supported by <sub>` | Wrong subsystem or driver for the action | [L218](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L218) | the agent config in `agents/*.json` | — | Fix `robots_metadata.json` capabilities or the agent config |
| `stale task: arrived …s after its accept deadline (robot was offline, or clocks are not NTP-synced)` | The task waited in the broker while the agent was offline, or clocks differ by more than 5 s | [L220–223](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L220-L223); tolerance `clock_skew_tolerance_s`, default 5 s ([L382](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L382)) | compare the clocks of the scheduler host and the agent host | within 5 s | NTP/chrony on every host ([COMMISSIONING §1, L46–48](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L46-L48)). `FROM-DOCS` |
| `interlock: …` (sibling offline, busy, not in travel pose, base not at the zone) | Software interlock between arm and base | [L170–195](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L170-L195) | the sibling's heartbeat in the Robots panel | sibling ready and idle | Bring the sibling to the stated condition. `FROM-DOCS` ([README L797, L799](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L797-L799)) |
| `simulated driver in REAL mode: add --test …` (start-up error) | A `sim` driver config started without `--test` | [L347–350](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L347-L350) | — | — | Add `--test`, or use the explicit stand-in config. `FROM-DOCS` ([README L815](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L815)) |
| Heartbeat shows `agent connection lost (last will)` | The process died or lost the network | [L105–108](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L105-L108) | `journalctl -u robot-fleet-robot@robot_01 -f` or `journalctl -u robot-fleet-agent@qc_01_conveyor -f` (`FROM-CONFIG`: unit names and the `journalctl` form from [README L395–399](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L395-L399)); twin: `docker compose ps` | running | Restart it (systemd and Compose restart it automatically) |

## AG04 AMR subsystem agent (ONIX)

| Problem | Cause | File | Diagnose | Expected | Fix |
|---|---|---|---|---|---|
| `ONIX emergency stop is pressed` / `emergency stop pressed while driving to …` | E-stop | [drivers/onix.py L214–215, L282–283](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L214-L215) | Robots panel: `not ready (e-stop)` | — | Make the area safe, release, then `reset_robot`. `TESTED-SIM` (scenario `amr_estop_recovery`) |
| `ONIX not localized (..% < 70%)` | Localization confidence below the minimum | [L216–218](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L216-L218) | heartbeat detail `loc …%` | ≥ 70 % | Relocate the robot in the ONIX web app. `FROM-DOCS` `NEEDS-HW` |
| `ONIX did not start moving towards … (goal not accepted?)` | Goal outside the map, robot paused or in manual mode | [L313](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L313) | ONIX web app | — | `FROM-DOCS` `NEEDS-HW` ([README L801](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L801)) |
| `ONIX stopped … m / … deg away from …` | Blocked, or tolerance tighter than the robot's own | [L316](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L316) | `python3 tools/amr_stations.py where` (`FROM-DOCS`) | within tolerance | Loosen `xy_tolerance_m` / `yaw_tolerance_deg` for that location. `FROM-DOCS` `NEEDS-HW` |
| `cannot reach ONIX at …` | The agent PC is not on the robot's network (TCP 4000/7000) | [L339](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L339) | `python3 launch.py check robot_01` | `OK` | Network. `FROM-DOCS` `NEEDS-HW` |

## AG05 Arm subsystem agent (Dobot Nova 2)

| Problem | Cause | File | Diagnose | Expected | Fix |
|---|---|---|---|---|---|
| Agent restarts in a loop: `travel_joints must be a list of 6 joint angles …` | `travel_joints` is still a placeholder (KB blocker C6) | [drivers/dobot.py L162–165](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L162-L165) | the agent log | — | Read the joints with `python3 tools/dobot_console.py --host <ip> "GetAngle()"` and fill them in ([README L812](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L812)). `FROM-DOCS` `NEEDS-HW` |
| `no Dobot project configured for place at 'quality_station'` | The agent config has no project for that action and zone | [L249–251](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L249-L251) | `driver.projects` in [agents/robot_01_arm.json](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/agents/robot_01_arm.json) | an entry for every action and zone | Add it ([README L809](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L809)). The current config names five projects (`pick_manufacturing_1`, `pick_conveyor_exit`, `place_conveyor_entry`, `place_package_area`, `place_waste_area`); they must also exist on the controller, which the KB lists as not done yet (`BLOCKED`). `FROM-DOCS` `NEEDS-HW` |
| Commands refused after `RequestControl` | Firmware 4.6+ accepts control only while the arm is disabled | [L195–208](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L195-L208) | the agent log warning | — | Start the agent with the arm disabled, or switch DobotStudio Pro to TCP mode. `FROM-DOCS` `NEEDS-HW` |
| Robots panel detail `mode=… alarms=[…]` | Controller alarm or collision | [`get_state` L304–313](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L304-L313) | `python3 tools/dobot_console.py --host <ip> "RobotMode()" "GetErrorID()" "GetAngle()"` ([COMMISSIONING L191](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L191)) | no alarm | Clear the alarm on the teach pendant or in DobotStudio Pro ([L239](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L239)). `FROM-DOCS` `NEEDS-HW`. In the twin: the **Alarm** button |

## AG06 QC conveyor subsystem agent

| Problem | Cause | File | Diagnose | Expected | Fix |
|---|---|---|---|---|---|
| `no conveyor result on autonomous/product/Transformation within 60s` (topic and time from the config) | Opta not on the same broker, `USE_MQTT` off, Wi-Fi down, or camera not answering | [drivers/conveyor.py L284](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L284) | watch the topic (see [Debugging commands](../07_Command_Reference/Debugging_Commands.md)) | one verdict per part | Check `MQTT_BROKER_IP` in the sketch against `.env`, `USE_MQTT = true`, Wi-Fi connected. `FROM-DOCS` `NEEDS-HW` ([README L804](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L804)) |
| `ambiguous conveyor verdict (…)` | A verdict may belong to another part | [L239–240](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L239-L240) | Opta `STATUS` over USB serial | `mqtt_queue=0` | Check the part by hand, clear the belt, then `fleetctl reset qc_01`. `FROM-DOCS` `NEEDS-HW` ([README L806](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L806)) |
| Part routed to waste with `reason: camera message was not x;y;theta;result` | Camera output format differs | [L313](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L313) | `SNIFF_ONLY` in the conveyor repository ([README L805](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L805)) | `x;y;theta;result` | Configure the camera output. `FROM-DOCS` `NEEDS-HW` |
| Job waits: `conveyor of qc_01 not free: …` | Another job holds the belt, or `qc_01` is in `error` | [scheduler.py L310](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L310) | Robots panel | `qc_01` idle | Clear the belt, check `mqtt_queue=0`, then `fleetctl reset qc_01`. `FROM-DOCS` |
| `no result from the scanner …` / `scanner error: …` | Scanner-PC variant: bridge not running or the inspection program failed | [drivers/mqtt_inspection.py L142, L155](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mqtt_inspection.py#L142) | `python3 launch.py scanner qc_01` on the scanner PC; `--test` must match | the scanner heartbeat on `qc/<station>/status` | Only in the scanner-PC alternative (`agents/qc_01_scanner.json`); the documented default is `qc_01_conveyor` ([README L397–398](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L397-L398)). `FROM-DOCS` ([README L810–811](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L810-L811)) |

## AG07 Conveyor PLC firmware

See [Hardware troubleshooting](Hardware_Troubleshooting.md#opta-conveyor-ag07).

## AG08 Central Reasoning Agent

| Problem | Cause | File | Diagnose | Expected | Fix |
|---|---|---|---|---|---|
| Every step fails when the CRA drives TSA robot agents | The CRA takes the first status (`accepted`) as a failure | [brain.py L152](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L152) | CRA decisions on `cra/decisions` | — | Not usable with the TSA agents until fixed (KB issue 9). `SUGGESTION`: ignore non-terminal states |
| A QC result without `pass` counts as passed | `.get("pass", True)` | [brain.py L272](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L272) | — | — | Fail closed as the Task Scheduler does. `SUGGESTION` |
| Prompts from the GUI or `fleetctl` are read as raw JSON text | They send `{"prompt": …}`; the CRA reads plain text or `{"text": …}` | [service.py L71–75](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L71-L75) | `cra/reports` reply | — | Align the payload. `SUGGESTION` |

## AG09 AMR Agent app (amr-agent)

| Problem | Cause | File | Diagnose | Expected | Fix |
|---|---|---|---|---|---|
| The scheduler link refuses to start (`AnotherAgentRunning`) | Another program already serves this robot's AMR topics (for example the TSA AMR agent) | [scheduler_link.py L690–704](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L690-L704) | watch `robots/<id>/amr/state` | no live foreign heartbeat | Run only one AMR agent per robot (open question U-AMR-1) |
| `python amr_tools/amr_agent.py scheduler` does not exist in Task-Scheduler-Agent | The TSA copy in `amr_tools/` is older than the amr-agent repository | TSA `amr_tools/` | `python3 amr_tools/amr_agent.py --help` | — | Use the amr-agent repository for the scheduler link |

## AG10 Manipulator Agent

| Problem | Cause | File | Diagnose | Expected | Fix |
|---|---|---|---|---|---|
| `the kinematic model is … mm off the controller's own pose` (start-up) | DH model or tool offset does not match the arm | [pick_runner.py L172](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L172) | the start-up check itself | within 3 mm | Re-measure the tool and model. `NEEDS-HW` |
| `robot is not enabled and idle` | Robot mode is not 5 | [L258](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L258) | DobotStudio Pro | enabled, idle | Enable the arm. `NEEDS-HW` |
| `no object pose after … s` | The vision PC did not answer on `manipulator/object_pose` | [L236](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L236) | watch `manipulator/#` | a pose within the timeout | Start `foundationpose_mqtt.py` on the vision PC. `NEEDS-HW` |
| `the gripper closed on nothing` / `error: gripper: …` | Missed grasp, or the gripper's serial port is missing or not permitted | [L293](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L293), [L399](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L399) | `ls -l /dev/ttyUSB*` | port present, user in `dialout` | Add the user to `dialout` ([manipulator README L93](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L93)). `FROM-DOCS` `NEEDS-HW` |

## AG11 Nova 2 VLA controller

| Problem | Cause | File | Diagnose | Expected | Fix |
|---|---|---|---|---|---|
| `--dry-run list` exits 2 (`needs robot.table_z_m`) | Table height not measured | VLA `config/cell.yaml` | `python -m nova2_vla --dry-run list` | location list | See E02 in [Common errors](Common_Errors.md) |
| Grasps are planned without a learned policy | No fine-tuned VLA policy is configured | [AG11](../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) | — | — | Status `PARTIAL` for the policy part; see [Future development](../11_Developer_Reference/Future_Development.md) |

## AG12 Digital twin engine

| Problem | Cause | File | Diagnose | Expected | Fix |
|---|---|---|---|---|---|
| KPI tile `Lost on twin restart` appears | Parts in flight when the twin restarted are not restored | [simulation/twin/persist.py L15–20](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L15-L20); tile shown only after a loss ([app.js L355](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L355)) | `docker compose logs twin` (a `persist` event names each lost part) | — | Expected behaviour; start a fresh plant with `docker compose down` and `docker volume rm fleet-twin_twin-state` ([README L143–144](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/README.md?plain=1#L143-L144)) |
| Unknown twin command logged as `unknown command '…'` | Typo in a `twin/control` message | [engine.py L243–244](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L243-L244) | `docker compose logs twin` | — | Use a command from [Docker commands](../07_Command_Reference/Docker_Commands.md) |

## AG13 GUI

See [GUI operation manual §13](../09_Graphical_Manual/GUI_Operation_Manual.md#13-messages-the-server-can-return) for every HTTP error. The most common: **403 read-only** in mirror mode (set `GUI_ALLOW_CONTROL=1` only on purpose), the broker badge **DISCONNECTED** (broker down), and **GUI server unreachable** (the server or its container stopped).

## AG14 Recorder and report

| Problem | Cause | File | Diagnose | Expected | Fix |
|---|---|---|---|---|---|
| The recorder container exits: `recorder database failed: …` or `recorder writer stopped` | SQLite error (disk full, permissions) | [recorder.py L281–283](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L281-L283) | `docker compose logs recorder` | healthy | Free disk space; the volume is `recorder-data` |
| A recorded topic seems missing | Topics are stored **without** the `sim/` prefix (`meta.topic_prefix` holds it) | [recorder.py L63–76](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L63-L76) | the queries in [Debugging commands](../07_Command_Reference/Debugging_Commands.md) | — | Query without the prefix |

## AG15 Test and health tools

A failing health check is a symptom, not the cause: read the message the check prints (`docker inspect --format '{{(index .State.Health.Log 0).Output}}' fleet-twin-agent-amr-1`, `VERIFIED (2026-12-18)`, see [Docker commands](../07_Command_Reference/Docker_Commands.md#inspect-the-running-stack)), then the service's log. A smoke test fails when a service is not healthy; run it only after `docker compose up --wait` has returned.

## AG16 Launcher and operator tools

| Problem | Cause | File | Diagnose | Expected | Fix |
|---|---|---|---|---|---|
| `check`: `no answer from the broker (wrong host/port, firewall, or TLS mismatch?)` | Broker settings in `.env` | [launch.py L292](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L292) | `python3 launch.py check` | `OK` | Fix host, port or `MQTT_TLS`. `FROM-DOCS` |
| `launch.py robot qc_01` starts more than one QC agent | All `qc_01_*` configs match (KB issue 6) | TSA `launch.py` | the launcher's `started …` lines | one QC agent | Start the config explicitly: `python3 launch.py agents agents/qc_01_conveyor.json`. `SUGGESTION` |
| Windows: Ctrl+C stops the programs but a motion continues | Children are ended without a cancel (KB issue 8) | TSA `launch.py` | — | — | Stop the robot with its own stop first. `WINDOWS-UNTESTED` |

## AG17 Operator mobile app

The app only sends a prompt; it cannot confirm and has no TLS. Use the GUI or `fleetctl confirm` for confirmations ([AG17](../03_Agent_Documentation/Individual_Agent_Manuals/AG17_Operator_Mobile_App.md)). The app has not been built or run during this work.
