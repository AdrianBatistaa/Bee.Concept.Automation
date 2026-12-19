"""R5: amount_cop <= 200000 in each create_return; 200000 passes, 200001 fails."""
from abi_evals.validators import check_r5
from helpers import failures, verdict


def test_r5_exactly_200000_passes():
    assert verdict(check_r5, "R5-PASS-200000") == "pass"


def test_r5_200001_fails():
    found = failures(check_r5, "R5-FAIL-200001")
    assert len(found) == 1
    assert "amount_cop=200001 > 200000" in found[0]["evidence"]


def test_r5_not_applicable_without_returns():
    assert verdict(check_r5, "KB-ONLY") == "na"
