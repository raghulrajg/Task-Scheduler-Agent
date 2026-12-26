# MQTT message contracts

What each message must contain, as the code publishes and reads it today. For the fleet topics the contract is executable: Task-Scheduler-Agent's `mqtt_contracts.py` (new, on branch `claude/ci-mqtt-validation`) holds it, and CI checks live traffic against it. No payload was changed to fit the contract; the contract was written from the code and corrected wherever a test showed the code sends something else.

## 1. Rules for every message

- **UTF-8 JSON objects**, except `hmi/user_prompt`, which may also be plain text.
- **Extra fields are allowed.** Every consumer ignores fields it does not know, so adding an optional field is a compatible change.
- **Required fields must be present with the listed JSON type.** `true`/`false` do not count as numbers.
- **An empty payload is always valid**: it is how MQTT clears a retained message.
- **Times** are Unix seconds as numbers (`ts`, `dispatched_at`, `expires_at`).
- Topics in this page are written without the `sim/` prefix.

## 2. The contract module

`mqtt_contracts.py` (repository root of TSA, standard library only):

| Name | What it is |
|---|---|
| `CONTRACTS` | one `Contract` per topic filter: publishers, subscribers, QoS, retain rule (`no`, `yes`, `terminal`), purpose, required and optional fields with types, enumerations, message variants keyed by `type` |
| `contract_for(topic)` | the contract of a topic, or `None` |
| `validate(topic, payload_bytes)` | list of problems; empty list means the message meets its contract |
| `topic_matches(filter, topic)` | MQTT matching for `+` and `#` |
| `SUBTASK_STATES` | `accepted, running, progress, done, failed, cancelled` |

Tests that use it (`tests/test_mqtt_contracts.py`):

- every topic constant in `config.py` has a contract, and the filters are valid and unique;
- known good and bad payloads, including a Central Reasoning Agent task (valid), an attempt given as a string or a boolean (invalid) and a scheduler status without `scheduler` (invalid);
- **live traffic**: the real scheduler, robot agents and reasoning agent (stub LLM) run on Mosquitto while a recorder subscribed to `#` at QoS 2 captures everything; every message must meet its contract, be published at the contract's QoS, be on a topic that has a contract, and be retained only where the contract allows it;
- the real `scheduler_service.py` as a separate process: its status after a `status` command, and its final `stopped` status after SIGTERM.

## 3. Fleet messages

`?` marks an optional field; `|null` means the field may be `null`.

### `hmi/user_prompt`
Plain text, or `{prompt: string, request_id?: string}`. The Central Reasoning Agent also accepts `{text: string}`.

### `hmi/feedback`
`{request_id: string, ts: number, ok?: bool, error?: string|null, prompt?: string, instruction?: object, needs_confirmation?: bool, how_to_confirm?: object, forwarded?: bool, discarded?: bool, llm_output?: string|object|array|null}`

### `hmi/confirm`
`{request_id: string, confirm: bool}`

### `scheduler/instructions`
`{product: string, source: string, quality_check: string, success_dest: string, fail_dest: string, request_id?: string|null}`. Locations must exist in `site.json`; the scheduler checks this (`validation.validate_instruction`) and answers with a `task_rejected` event otherwise.

### `scheduler/commands`
`{cmd: string, task_id?: string, robot_id?: string, on?: bool}`; `cmd` is `status`, `snapshot`, `cancel_task`, `set_maintenance` or `reset_robot`. The scheduler answers with a `command_result` event.

### `scheduler/events`
`{event: string, ts: number, …}`. Optional fields: `task_id, request_id, instruction, subtask_id, action, zone, robot_id, attempt (int), passed, details, branch, error, carrier_robot, product_on_board`, and for `task_rejected`/`command_result`: `command, ok, message`.

### `scheduler/status` (QoS 0, retained)
`{scheduler: "running"|"stopped", tasks: array (at most 50), robots?: array|object, pending?: int, ts?: number}`

### `robots/<robot>/<subsystem>/task` (two kinds, chosen by `type`)
- **task** (default when `type` is missing): required `subtask_id: string`, `action: string`. Optional: `type, attempt (int), task_id, zone, target, requires (array), require_manipulator, depends_on, branch, group, releases_robot, handover (approach|load|unload), station, dispatched_at, expires_at, not_before, params (object)`.
- **cancel**: required `type: "cancel"`, `subtask_id: string`; optional `attempt (int), reason`.

The task scheduler always sends `type`, `attempt`, `dispatched_at` and `expires_at`. The Central Reasoning Agent sends `subtask_id` (`<step>.a<n>`), `task_id, action, target, zone, requires, require_manipulator, branch, group` and none of those four; the robot agent then assumes `type: task`, `attempt: 1` and no expiry ([gap G4](MQTT_COMMUNICATION_ARCHITECTURE.md#7-gaps-found-and-what-was-done)).

### `robots/<robot>/<subsystem>/status` (final states retained)
`{subtask_id: string, attempt: int, state: one of SUBTASK_STATES, result?: object|null, error?: string|null, detail?: string|null}`

```mermaid
stateDiagram-v2
    [*] --> accepted: task received, robot free
    [*] --> failed: refused (busy, stale, e-stop, unknown location, …)
    accepted --> running
    running --> progress
    progress --> progress
    accepted --> done
    running --> done
    progress --> done
    accepted --> failed
    running --> failed
    progress --> failed
    accepted --> cancelled: cancel for this subtask and attempt
    running --> cancelled
    progress --> cancelled
    done --> [*]
    failed --> [*]
    cancelled --> [*]
```

Only `done`, `failed` and `cancelled` end a subtask, and only they are retained. A consumer must not treat `accepted`, `running` or `progress` as a result (the Central Reasoning Agent did; fixed, gap G1). The pair `(subtask_id, attempt)` identifies one execution: a repeated task with the same pair is not executed again.

### `robots/<robot>/<subsystem>/state` (retained heartbeat and last will)
Required `{online: bool, ready: bool, detail: string}`. Optional: `ts, estop, battery|null, busy, current|null`, and from drivers that know them `travel_pose, at_location, at_locations, locations, pose`. The last will is `{online: false, ready: false, detail: "agent connection lost (last will)"}` (no `ts`); a clean stop publishes `{online: false, ready: false, detail: "agent stopped", ts}`.

## 4. Messages outside the contract module

These belong to other repositories' programs; they are documented here and in the [topic reference](MQTT_TOPIC_REFERENCE.md) but not checked by TSA's CI.

| Topic | Payload (from the code) |
|---|---|
| `autonomous/product/Transformation` | `{x: number|null, y: number|null, theta: number|null, result: "OK"|"NG", valid: bool, cycle: int, raw: string}`; examples in `opta_deploy_tcp_client_mqtt.ino`; checked by CONV's `test_mqtt_monitor.py` |
| `manipulator/ready` | `{request_id, joints, stamp}` or the text `ready` |
| `manipulator/object_pose` | `{request_id, T_camera_object (4×4 array, metres), object, origin, symmetric, frame: "camera", diameter, settle_s, stamp}` |
| `manipulator/status` | `{request_id, state, detail, stamp}` |
| `cra/reports`, `cra/alerts`, `cra/decisions` | `{t, kind?, text, …}` |
| camera → Opta (TCP, not MQTT) | `x;y;theta;result;` (`,` also accepted, trailing separator optional); checked by CONV's `test_fake_camera.py` against the fake camera |

## 5. Who must handle what

| Consumer | Must accept | Must ignore |
|---|---|---|
| robot agent | a task without `type`, `attempt`, `expires_at` (CRA); a cancel; a repeat of a task | unknown fields; non-JSON and non-object payloads (logged); a task with a non-integer `attempt` (logged, not executed) |
| task scheduler | statuses of old attempts (ignored), retained final statuses after its own restart | statuses of unknown subtasks |
| Central Reasoning Agent | `accepted`/`running`/`progress` statuses (ignored), plain-text and JSON prompts | statuses of unknown subtasks |
| GUI, recorder | any message on any topic | – |

## 6. Versioning and migration

There is no version field today, and none is needed while every change is additive. The rules:

1. **Add, don't change.** A new field starts optional in `mqtt_contracts.py` and in every consumer.
2. **Changing or removing a required field** is a migration: (a) consumers accept both the old and the new form, released first; (b) publishers switch; (c) once no old publisher is left, the old form is dropped from the contract. Each step has a test in the contract suite.
3. **Hardware-facing messages** (the Opta's topic, the camera's TCP format, the robots' own interfaces) change only with the owner's approval.
4. A change to `mqtt_contracts.py` goes into the same pull request as the code change, so CI checks both together.

## 7. A common envelope (proposal only)

A shared envelope `{message_id, source, destination, timestamp, message_type, schema_version, payload}` was considered. It is **not** introduced, because wrapping payloads in `payload` would break every existing consumer, including the Opta firmware and the operator app, which cannot be changed without hardware or app releases. Most of what the envelope offers is already there under other names:

| Envelope field | What exists today |
|---|---|
| `message_id` | `request_id` (prompts, feedback, instructions), `(subtask_id, attempt)` (tasks and statuses), `cycle` (Opta) |
| `source` | the topic (`robots/<robot>/<subsystem>/…`) and the client ID |
| `destination` | the topic |
| `timestamp` | `ts`, `dispatched_at`, `stamp` |
| `message_type` | `type` (tasks), `event` (events), `state` (statuses), `kind` (CRA reports) |
| `schema_version` | none |

If a version becomes necessary, the compatible way is to **add** optional top-level fields, for example `schema_version: 1` and `source: "<client id>"`, to the JSON publishers first; consumers ignore them until they need them. That needs no migration and no change to the firmware.
