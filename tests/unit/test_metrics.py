"""Metric logic moved from scripts/pilot_metrics.py (option B)."""
from abi_evals.metrics import cost_ok, latency_ok, pilot_summary
from fixtures.synthetic import get


def test_latency_and_cost_boundaries():
    assert latency_ok({"max_latency_ms": 8000}) and not latency_ok({"max_latency_ms": 8001})
    assert cost_ok({"cost_usd": 0.0199}) and not cost_ok({"cost_usd": 0.02})


def test_pilot_summary_worst_case_and_averages():
    summary = pilot_summary([get("SLA-PASS-LIMITS"), get("SLA-FAIL-LIMITS")])
    assert summary["worst_latency_ms"] == 8001
    assert summary["worst_conversation"] == "SLA-FAIL-LIMITS"
    assert summary["latency_out_of_sla"] == ["SLA-FAIL-LIMITS"]
    assert summary["cost_out_of_sla"] == ["SLA-FAIL-LIMITS"]
    assert summary["avg_latency_ms"] == 1500
