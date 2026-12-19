"""Metric logic moved from scripts/pilot_metrics.py (option B)."""
import copy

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


def test_average_latency_skips_conversations_without_it():
    missing = copy.deepcopy(get("SLA-FAIL-LIMITS"))
    del missing["metadata"]["avg_latency_ms"]
    summary = pilot_summary([get("SLA-PASS-LIMITS"), missing])
    assert summary["avg_latency_ms"] == 1500 and summary["avg_latency_count"] == 1
    assert summary["worst_latency_ms"] == 8001
    assert pilot_summary([missing])["avg_latency_ms"] is None
