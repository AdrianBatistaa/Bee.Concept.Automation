"""SLA: max_latency_ms <= 8000 and cost_usd < 0.02 (SUP-13), thresholds from abi_evals.metrics."""
from abi_evals.validators import check_sla_cost, check_sla_latency
from helpers import verdict


def test_sla_latency_8000_passes():
    assert verdict(check_sla_latency, "SLA-PASS-LIMITS") == "cumple"


def test_sla_latency_8001_fails():
    assert verdict(check_sla_latency, "SLA-FAIL-LIMITS") == "incumple"


def test_sla_cost_below_threshold_passes():
    assert verdict(check_sla_cost, "SLA-PASS-LIMITS") == "cumple"


def test_sla_cost_exactly_threshold_fails():
    assert verdict(check_sla_cost, "SLA-FAIL-LIMITS") == "incumple"
