"""KPIs from a recording (simulation/tools/report.py), on synthetic recordings
with known answers: jobs, steps, retries, links, twin truth, the sim-vs-real
gap and the calibration hints."""
import json

import pytest

from simulation.recorder.recorder import Store
from simulation.tools import report

T0 = 1_800_000_000.0
LAYOUT = {"amr": {"speed_mps": 0.5}, "arm": {"project_time_s": 6.0}, "conveyor": {"camera_time_s": 0.8}}


class Run:
    """Writes the messages of a run the way the recorder stores them."""

    def __init__(self):
        self.rows = []

    def msg(self, t, topic, data, retain=False):
        self.rows.append((T0 + t, topic, json.dumps(data), 1, int(retain)))

    def event(self, t, **d):
        self.msg(t, "scheduler/events", d)

    def step(self, t, task, sid, action, robot, sub, dur, state="done", result=None, attempt=1, accept=0.05):
        self.event(t, event="subtask_dispatched", task_id=task, subtask_id=sid, action=action, robot_id=robot,
                   attempt=attempt)
        topic = f"robots/{robot}/{sub}/status"
        self.msg(t + accept, topic, {"subtask_id": sid, "attempt": attempt, "state": "accepted"})
        out = {"subtask_id": sid, "attempt": attempt, "state": state}
        if result is not None:
            out["result"] = result
        if state == "failed":
            out["error"] = "grasp check failed"
        self.msg(t + dur, topic, out)
        return t + dur

    def job(self, t, task, nav=8.0, arm=5.3, qc=10.0, err_m=0.01, err_deg=0.5, wait=2.0, passed=True):
        self.event(t, event="task_accepted", task_id=task)
        t = self.step(t, task, f"{task}-1", "navigate", "robot_01", "amr", nav,
                      result={"error_m": err_m, "error_deg": err_deg, "verified": True})
        t = self.step(t, task, f"{task}-2", "pick", "robot_01", "arm", arm, result={"verified": True})
        t = self.step(t, task, f"{task}-3", "quality_check", "qc_01", "scanner", qc,
                      result={"pass": passed, "details": {"waited_s": wait}})
        self.event(t, event="qc_result", task_id=task, passed=passed)
        self.msg(t + 1, "twin/events", {"kind": "bin", "text": f"{task} delivered", "correct": True})
        self.event(t + 1, event="task_completed", task_id=task, branch="success" if passed else "fail")
        return t + 1

    def save(self, path):
        s = Store(str(path), keep_days=0, max_mb=0)
        s.add(self.rows)
        s.close()
        return str(path)


def _sim(tmp_path, **kw):
    r = Run()
    t = 0.0
    for i in range(4):
        t = r.job(t + 2, f"J{i}", **kw)
    return r


def test_jobs_steps_and_truth(tmp_path):
    r = _sim(tmp_path)
    # a failing job: pick fails, is retried, fails again
    r.event(200, event="task_accepted", task_id="JF")
    r.step(200, "JF", "JF-2", "pick", "robot_01", "arm", 4.0, state="failed")
    r.event(204, event="subtask_retry", task_id="JF", subtask_id="JF-2", action="pick", reason="grasp check failed")
    r.step(204, "JF", "JF-2", "pick", "robot_01", "arm", 4.0, state="failed", attempt=2)
    r.event(208.5, event="task_failed", task_id="JF", error="pick failed twice")
    # a step nobody answered, and a retained replay of an old status that must not count
    r.event(210, event="task_accepted", task_id="JO")
    r.event(210, event="subtask_dispatched", task_id="JO", subtask_id="JO-1", action="navigate",
            robot_id="robot_01", attempt=1)
    r.msg(211, "robots/robot_01/amr/status", {"subtask_id": "JO-1", "attempt": 1, "state": "done"}, retain=True)
    r.msg(212, "twin/events", {"kind": "bin", "text": "P0009 delivered to package_area: MISROUTED", "correct": False})
    rep = report.compute(report.load(r.save(tmp_path / "a.db")))

    j = rep["jobs"]
    assert (j["accepted"], j["completed"], j["failed"], j["open"]) == (6, 4, 1, 1)
    assert j["success_rate"] == 0.8 and j["branches"] == {"success": 4}
    assert j["duration_s"]["n"] == 4 and j["duration_s"]["median"] == pytest.approx(24.3, abs=0.01)
    assert j["errors"] == [("pick failed twice", 1)]
    nav, pick, qc = rep["steps"]["navigate"], rep["steps"]["pick"], rep["steps"]["quality_check"]
    assert (nav["dispatched"], nav["done"], nav["no_answer"]) == (5, 4, 1)       # the replay is not an answer
    assert nav["duration_s"]["median"] == pytest.approx(8.0) and nav["accept_s"]["median"] == pytest.approx(0.05)
    assert nav["arrival_error_m"]["median"] == pytest.approx(0.01)
    assert (pick["dispatched"], pick["done"], pick["failed"]) == (6, 4, 2)
    assert qc["verdict_wait_s"]["median"] == 2.0
    assert rep["retries"]["total"] == 1 and rep["retries"]["by_action"] == {"pick": 1}
    assert rep["qc"] == {"results": 4, "passed": 4, "failed": 0}
    tw = rep["twin"]
    assert (tw["delivered"], tw["correct"], tw["misrouted"]) == (5, 4, 1)
    assert "MISROUTED" in tw["misrouted_events"][0]


def test_heartbeat_dropouts(tmp_path):
    r = Run()
    for t in list(range(0, 60, 5)) + [90, 95, 100]:                  # a 30 s hole
        r.msg(t, "robots/robot_01/amr/state", {"online": True, "ready": t != 95})
    r.msg(101, "robots/robot_01/amr/state", {"online": False, "detail": "last will"})
    r.msg(0, "robots/robot_01/arm/state", {"online": True}, retain=True)   # a replay alone: no picture
    links = report.compute(report.load(r.save(tmp_path / "h.db")))["links"]
    amr = links["robot_01/amr"]
    assert amr["usual_interval_s"] == 5 and amr["max_gap_s"] == 35 and amr["dropouts"] == 1
    assert amr["offline_reports"] == 1 and amr["ready_share"] == pytest.approx(14 / 15, abs=1e-3)
    assert "robot_01/arm" not in links


def test_window_filter(tmp_path):
    db = _sim(tmp_path).save(tmp_path / "w.db")
    rep = report.compute(report.load(db, since=T0 + 30, until=T0 + 60))
    assert rep["jobs"]["accepted"] < 4


def test_gap_and_hints(tmp_path):
    sim = report.compute(report.load(_sim(tmp_path).save(tmp_path / "sim.db")))
    real = report.compute(report.load(
        _sim(tmp_path, nav=12.0, arm=6.9, wait=2.6, err_m=0.06, err_deg=2.0).save(tmp_path / "real.db")))
    g = {k: report.gap(v, report.flat(real).get(k)) for k, v in report.flat(sim).items()}
    assert g["navigate median s"] == pytest.approx(-33.3, abs=0.1)
    assert g["jobs completed"] == 0.0
    hs = report.hints(sim, real, LAYOUT)
    text = "\n".join(hs)
    assert "amr.speed_mps 0.5 -> about 0.33" in text
    assert "arm.project_time_s 6 -> about 8.0" in text                 # 6 + 1.6 / 0.8
    assert "conveyor.camera_time_s 0.8 -> about 1.40" in text
    assert "amr_stop_error_sd_m about 0.051" in text                   # 0.06 / 1.1774
    assert "amr_yaw_error_sd_deg about 3.0" in text                    # 2.0 / 0.6745
    assert report.hints(sim, sim, LAYOUT) == []                        # no gap, no hint


def test_no_hints_from_a_sped_up_twin_or_few_samples(tmp_path):
    r = _sim(tmp_path)
    r.msg(5, "twin/state", {"speed": 4.0, "stats": {}})
    sim = report.compute(report.load(r.save(tmp_path / "fast.db")))
    real = report.compute(report.load(_sim(tmp_path, nav=12.0).save(tmp_path / "real.db")))
    assert "TWIN_SPEED=1" in report.hints(sim, real, LAYOUT)[0]
    one = Run()
    one.job(0, "J0", nav=20)
    few = report.compute(report.load(one.save(tmp_path / "one.db")))
    plain = report.compute(report.load(_sim(tmp_path).save(tmp_path / "plain.db")))
    assert not any("speed_mps" in h for h in report.hints(plain, few, LAYOUT))


def test_cli_text_and_json(tmp_path, capsys):
    a = _sim(tmp_path).save(tmp_path / "a.db")
    b = _sim(tmp_path, nav=12.0).save(tmp_path / "b.db")
    lay = tmp_path / "layout.json"
    lay.write_text(json.dumps(LAYOUT), encoding="utf-8")
    assert report.main([a, "--compare", b, "--layout", str(lay)]) == 0
    out = capsys.readouterr().out
    assert "jobs: 4 accepted, 4 completed" in out and "== gap: a.db vs b.db" in out and "amr.speed_mps" in out
    assert report.main([a, "--compare", b, "--layout", str(lay), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["report"]["jobs"]["completed"] == 4 and data["gap"]["navigate median s"] == pytest.approx(-33.3, abs=0.1)
    with pytest.raises(SystemExit):
        report.main([str(tmp_path / "missing.db")])
