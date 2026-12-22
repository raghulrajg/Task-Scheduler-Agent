# 13.4 Research status

This appendix keeps research ideas apart from what the code does. A technique from a paper or a project report counts as part of the system only when code exists on a documented branch. It counts as *verified* only when a recorded run shows it working.

The levels are those of the [Technology review](../01_Project_Introduction/Technology_Review.md#research-status-levels):

- **Concept**: an idea from the literature; nothing in the repositories implements it.
- **Proposed**: the reports, the roadmap or the owner plan it; there is no code.
- **Implemented**: code exists on a documented branch.
- **Verified**: implemented and shown working, in simulation (`TESTED-SIM`) or on the physical cell. **No run on the physical cell is recorded in any repository.**

## The 18 papers of the literature review

The owner's list `Recent_Papers_2024-2026.md` has 18 papers from 2024–2026 in four groups. The [paper-by-paper table](../01_Project_Introduction/Technology_Review.md#paper-by-paper-status) gives each paper, its finding and the closest project element. In summary:

```mermaid
pie showData
    title The 18 reviewed papers by project status
    "Concept: no code" : 9
    "Proposed" : 1
    "Partly implemented" : 3
    "Implemented, verified in simulation" : 4
    "Architecture reference only" : 1
```

*Figure: Status of the 18 reviewed papers in this project. "Partly implemented" means that part of the idea has code and the rest is proposed. No paper's technique has been verified on the physical cell.*

| Status | Papers (numbers of the review table) | What exists |
|---|---|---|
| Implemented, verified in simulation | 1 (implemented differently), 2, 13, 14 | <br>• Natural language → validated job → robot agents. Here the LLM only parses the request; robot choice is deterministic. <br>• The flight recorder and KPI report with a sim-vs-real table. <br>• The same agent code drives the twin and the real devices. |
| Partly implemented | 3, 7, 12 | <br>• CRA recovery uses Q-learning; LLM re-planning exists only on an unmerged branch. <br>• "RL advises the LLM" exists only on the same branch. <br>• A read-only mirror GUI exists; a twin kept in sync with the real robot does not. |
| Proposed | 17 | The multi-product camera program switch (unmerged branches). Inspection itself is the SC3000 camera's own program, with no machine learning |
| Concept | 4, 5, 8, 9, 10, 11, 15, 16, 18 | Nothing. The project has no LLM real-time controller, no MARL, no look-ahead or tree-search scheduler, no moving-object grasping and no ML inspection |
| Architecture reference | 6 | The three-layer description (LLM agents, digital twin, automation) used in [Overall architecture](../02_System_Architecture/Overall_Architecture.md) |

The knowledge base notes a gap that is still open: **there are no ablation, latency or sim-vs-real measurements yet** (KB 09 §6).

## The project's own research claims

The project reports and decks describe several research results. This table checks each against the code and the recorded runs.

| Claim | Code | Evidence found | Status |
|---|---|---|---|
| A local LLM turns an operator's sentence into a validated job | [reasoning_agent.py](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py), [validation.py L114–156](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L114-L156) | The Docker twin with the **rule-based mock LLM**: smoke 2/2 and 7/7 scenarios (2026-12-18). The real `llama3:8b` has never been run in the twin (KB 06 L238) | Implemented; verified with the mock LLM only |
| RL picks robots, handles recovery and drives the conveyor (bandit + Q-learning) | [central_agent/learning.py](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py) | CRA unit tests: 19 passed on `main` (2026-12-21). The CRA cannot finish a job with the TSA robot agents ([DX-06](Discrepancies.md#repository-documentation-vs-code)) | Implemented; unit-tested; not integrated |
| The LLM is the brain, RL its experience and fallback (decision D13) | CRA branch `claude/project-thread-3cz9ue` (`llm.py`) | 23 tests according to the KB; not re-run here | Implemented on an unmerged branch |
| A digital twin runs the real agent code against emulated device interfaces | [simulation/](https://github.com/raghulrajg/Task-Scheduler-Agent/tree/367b7622cb903918a2052c739a37d2c150dc50e0/simulation) | Stack healthy in 29–30 s, smoke 2/2, scenarios 7/7, 316 tests passed (2026-12-18) | Implemented; verified in simulation |
| Sim-to-real gap measurement | [recorder.py](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py), [tools/report.py](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py), [twin/noise.py](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py) | A KPI report from simulated runs (2026-12-18). No real-plant recording exists to compare | Implemented; no real-vs-sim numbers |
| Closed-form inverse kinematics for the Nova 2 | [manipulator_kinematics.py](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py) | The manipulator demo with fake hardware: `[finished] 1 cycles, 0 failed` (2026-12-21) | Implemented; verified with fakes; real arm unrecorded (KB C5) |
| Hybrid NN + Jacobian IK (decision D20) | Not in the analysed repositories. `PGDT-for-Inverse-Kinematics` was not cloned | — | Reported only |
| VLA pick-and-place (SmolVLA in the code; OpenVLA fine-tuning in the reports) | [nova2_vla/policy/](https://github.com/raghulrajg/dobot-nova2-vla-control/tree/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/policy) | `pytest` 75 passed; the dry-run pick works with the **scripted** grasp (2026-12-21). No trained checkpoint is configured (`policy_path: null`) | Pipeline implemented; learned policy proposed |
| Arrival verified to 0.10 m / 5° | [drivers/onix.py](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py) | The tolerance is in the config and works in the twin. No real arrival log exists (KB C10) | Implemented; verified in simulation |
| Multi-product camera switch | TSA PR #2 branch; conveyor branch `claude/multi-product-switch-v1citz` | Host simulation `ALL PASSED` for client and server (2026-12-21). Never compiled for the Opta core ([U-10](Unresolved_Questions.md#site-and-hardware-details)) | Implemented on unmerged branches |

## Maturity at a glance

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    classDef proposed fill:#f4f4f4,stroke:#777,stroke-dasharray: 4 3,color:#333
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    subgraph C["Concept"]
        c1["MARL, look-ahead and<br/>tree-search schedulers"]:::proposed
        c2["moving-object grasping,<br/>ML inspection"]:::proposed
    end
    subgraph P["Proposed"]
        p1["fine-tuned VLA policy"]:::proposed
        p2["twin synced to the plant (WP3)"]:::proposed
        p3["real-model twin run"]:::proposed
    end
    subgraph I["Implemented, not fully verified"]
        i1["CRA RL + LLM brain"]:::partial
        i2["multi-product switch"]:::partial
        i3["read-only mirror"]:::partial
    end
    subgraph V["Verified in simulation"]
        v1["LLM job parsing<br/>(mock LLM)"]:::impl
        v2["digital twin, recorder,<br/>scenarios"]:::impl
        v3["closed-form IK,<br/>VLA dry-run pick"]:::impl
    end
    subgraph H["Verified on the physical cell"]
        h1["nothing recorded<br/>in the repositories"]:::hw
    end
    C ~~~ P ~~~ I ~~~ V ~~~ H
```

*Figure: Research items by maturity, left to right. The right-most column is empty: the reports describe hardware demonstrations, but no repository holds a log of one.*
