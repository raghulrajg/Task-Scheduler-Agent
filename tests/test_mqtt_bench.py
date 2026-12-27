"""simulation/tools/mqtt_bench.py against the test broker: it measures and reports correctly.
No performance bound is asserted; the numbers depend on the machine."""
import json

from simulation.tools import mqtt_bench

from mqtt_fixtures import broker  # noqa: F401


def test_bench_reports_latency_and_throughput_without_loss(broker, tmp_path):
    out = tmp_path / "bench.json"
    rc = mqtt_bench.main(["--host", broker.host, "--port", str(broker.port), "--prefix", broker.prefix,
                          "--latency-n", "40", "--latency-interval-ms", "2", "--throughput-n", "300",
                          "--report", str(out)])
    r = json.loads(out.read_text())
    assert rc == 0, r["problems"]
    assert [(x["qos"], x["received"], x["lost"]) for x in r["latency"]] == [(0, 40, 0), (1, 40, 0)]
    assert r["throughput"]["received"] == 300 and r["throughput"]["lost"] == 0
    assert r["latency"][1]["latency_ms"]["p50"] > 0
    assert r["namespace"].startswith(broker.prefix + "bench/")


def test_bench_reports_missing_agents_as_a_problem(broker, tmp_path):
    out = tmp_path / "bench.json"
    rc = mqtt_bench.main(["--host", broker.host, "--port", str(broker.port), "--prefix", broker.prefix,
                          "--latency-n", "5", "--throughput-n", "10", "--observe", "1", "--expect-agents", "2",
                          "--report", str(out)])
    r = json.loads(out.read_text())
    assert rc == 1
    assert any("expected at least 2" in p for p in r["problems"])
