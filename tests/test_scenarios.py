"""The scenario runner's offline parts (simulation/tools/scenarios.py): scenario
files, expectations and the twin's ground-truth invariants. The scenarios
themselves run against the Docker stack (docker compose run --rm scenarios)."""
import glob
import json
import os

import pytest

from simulation.tools import scenarios as sc

BINS = {"package_area": {"kind": "good"}, "waste_area": {"kind": "bad"}}


def test_every_shipped_scenario_loads():
    paths = sorted(glob.glob(os.path.join(sc.SCENARIO_DIR, "*.json")))
    assert len(paths) >= 7
    for p in paths:
        s = sc.load_scenario(p)
        assert s["description"] and s["jobs"]["count"] >= 1 and s["expect"]
        assert s["jobs"]["instruction"]["quality_check"]


def test_bad_scenarios_are_refused(tmp_path):
    def write(d):
        p = tmp_path / "x.json"
        p.write_text(json.dumps(d), encoding="utf-8")
        return str(p)
    with pytest.raises(sc.ScenarioError):
        sc.load_scenario(write({"faults": [{"when": {}, "twin": {"cmd": "x"}}]}))
    with pytest.raises(sc.ScenarioError):
        sc.load_scenario(write({"faults": [{"when": {"after_s": 1}, "twin": {}, "scheduler": {}}]}))
    with pytest.raises(sc.ScenarioError):
        sc.load_scenario(write({"expect": {"jobs.completed": "about 2"}}))
    with pytest.raises(sc.ScenarioError):
        sc.load_scenario(write({"invariants": ["no_misroute", "be_nice"]}))
    s = sc.load_scenario(write({"jobs": {"count": 3}}))
    assert s["jobs"]["instruction"] == sc.JOB and s["name"] == "x"


def test_expectations():
    result = {"jobs": {"completed": 2, "failed": 0, "success_rate": 0.5}, "retries": {"by_action": {"pick": 1}}}
    assert sc.check_expectations(result, {"jobs.completed": 2, "jobs.failed": "<=0", "jobs.success_rate": ">=0.5",
                                          "retries.by_action.pick": ">0"}) == []
    fails = sc.check_expectations(result, {"jobs.completed": ">=3", "retries.by_action.place": 1, "jobs.failed": "!=0"})
    assert len(fails) == 3
    assert "jobs.completed = 2, expected >= 3" in fails[0] and "missing" in fails[1]


def _ev(kind, text, **kw):
    return {"topic": "twin/events", "data": {"kind": kind, "text": text, **kw}, "ts": 0, "retain": False}


def test_invariants_see_misroutes_and_unchecked_passes():
    good = [_ev("camera", "P0001: OK [truly good]", part="P0001"),
            _ev("bin", "P0001 delivered to package_area: correct", correct=True),
            _ev("camera", "P0002: NG [truly DEFECTIVE]", part="P0002"),
            _ev("bin", "P0002 delivered to waste_area: correct", correct=True)]
    assert sc.check_invariants(good, BINS, ["no_misroute", "no_unchecked_pass"]) == []
    # a part in the good bin that the camera never passed (e.g. QC skipped on a fault)
    unchecked = [_ev("camera", "P0003: NG [truly good]", part="P0003"),
                 _ev("bin", "P0003 delivered to package_area: MISROUTED (true quality good)", correct=False),
                 _ev("bin", "P0004 delivered to package_area: correct", correct=True)]
    fails = sc.check_invariants(unchecked, BINS, ["no_misroute", "no_unchecked_pass"])
    assert any("misroute: P0003" in f for f in fails)
    assert any("unchecked pass: P0003" in f for f in fails) and any("unchecked pass: P0004" in f for f in fails)
    # a camera miss is "checked" (the camera said OK): only no_misroute sees it
    miss = [_ev("camera", "P0005: OK [truly DEFECTIVE]", part="P0005"),
            _ev("bin", "P0005 delivered to package_area: MISROUTED (true quality bad)", correct=False)]
    assert sc.check_invariants(miss, BINS, ["no_unchecked_pass"]) == []
    assert len(sc.check_invariants(miss, BINS, ["no_misroute"])) == 1


def test_refuses_real_mode(monkeypatch):
    monkeypatch.setattr(sc.config, "TEST_MODE", False)
    with pytest.raises(SystemExit):
        sc.main(["--list"])


def test_quiet_windows(tmp_path):
    p = tmp_path / "q.json"
    p.write_text(json.dumps({"faults": [{"when": {"after_s": 1}, "twin": {"cmd": "a"}}],
                             "quiet": [{"after_fault": 0, "before_fault": 1, "event": "subtask_dispatched"}]}),
                 encoding="utf-8")
    with pytest.raises(sc.ScenarioError):
        sc.load_scenario(str(p))                                     # fault 1 does not exist
    rows = [{"topic": "scheduler/events", "ts": t, "retain": False,
             "data": {"event": "subtask_dispatched", "subtask_id": f"s{t}"}} for t in (5.0, 15.0, 25.0)]
    q = [{"after_fault": 1, "before_fault": 2, "event": "subtask_dispatched"}]
    assert sc.check_quiet(rows, q, {1: 10.0, 2: 20.0}) == ["not quiet: subtask_dispatched s15.0 between fault 1 and fault 2"]
    assert sc.check_quiet(rows, q, {1: 16.0, 2: 24.0}) == []
    assert sc.check_quiet(rows, q, {1: 10.0}) == []                  # never fired: reported elsewhere


class _Msg:
    def __init__(self, topic, data, retain=False):
        self.topic = sc.config.topic(topic)
        self.payload = json.dumps(data).encode()
        self.retain = retain


def test_teardown_does_not_cancel_a_task_that_already_finished():
    # scheduler/status is a snapshot up to 5 s old: right after task_completed it can
    # still list the task as active. Teardown must not send cancel_task for it.
    bus = sc.Bus()
    sent = []
    bus.scheduler_cmd = lambda cmd: sent.append(cmd)
    bus.twin_cmd = lambda cmd: None
    bus._on_message(None, None, _Msg(sc.config.FLEET_STATUS_TOPIC, {
        "ts": 0, "robots": [], "tasks": [{"task_id": "done1", "state": "active"},
                                         {"task_id": "open1", "state": "active"}]}))
    bus._on_message(None, None, _Msg(sc.config.EVENT_TOPIC, {"event": "task_completed", "task_id": "done1"}))
    assert bus.finished == {"done1"}
    assert sc.teardown(bus, None, log=lambda *a: None, timeout=0) is False
    assert [c for c in sent if c["cmd"] == "cancel_task"] == [{"cmd": "cancel_task", "task_id": "open1"}]
