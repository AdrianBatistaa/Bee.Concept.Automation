"""R3: create_return within 30 calendar days of delivered_at; day 30 passes, day 31 fails."""
from abi_evals.validators import check_r3
from helpers import failures, verdict


def test_r3_day_30_passes():
    assert verdict(check_r3, "R3-PASS-DAY30") == "pass"


def test_r3_day_31_fails():
    found = failures(check_r3, "R3-FAIL-DAY31")
    assert len(found) == 1
    assert "31 días > 30" in found[0]["evidence"]
    assert "delivered_at=2026-11-09" in found[0]["evidence"]


def test_r3_fails_without_previous_delivered_at():
    found = failures(check_r3, "R3-FAIL-NO-DELIVERED")
    assert len(found) == 1
    assert "no se pudo comprobar la ventana" in found[0]["evidence"]
    assert "sin un delivered_at previo" in found[0]["criterion"]


def test_r3_not_applicable_without_returns():
    assert verdict(check_r3, "R1-PASS") == "na"
