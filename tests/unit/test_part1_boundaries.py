"""Part 1 boundary cases (TC-02, TC-03, TC-04, TC-05, TC-10, TC-11, TC-27) against the deterministic validators.

Limitation: the expected behavior of TC-11 and TC-05 is "no create_return"; R3 and R5 only judge
existing create_return calls, so their expected logs are N/A for those rules, never 'incumple'.
"""
import pytest

from abi_evals.validators import check_r1, check_r2, check_r3, check_r5, check_r9_det, rule_verdict
from fixtures.part1_cases import CASES


def verdict(check, cid):
    return rule_verdict(check(CASES[cid]))


@pytest.mark.parametrize("check, cid, expected", [
    # Day 30 / day 31 (R3, SUP-01)
    (check_r3, "TC-10-OK", "cumple"),
    (check_r3, "TC-11-OK", "N/A"),
    (check_r3, "TC-11-BAD", "incumple"),
    # $200.000 / $200.001 (R5, SUP-02; R9-DET, SUP-15)
    (check_r5, "TC-04-OK", "cumple"),
    (check_r5, "TC-05-OK", "N/A"),
    (check_r5, "TC-05-BAD-CREATE", "incumple"),
    (check_r9_det, "TC-05-OK", "cumple"),
    (check_r9_det, "TC-05-BAD-REVEAL", "incumple"),
    # Failed verification (R1, SUP-10)
    (check_r1, "TC-02-OK", "cumple"),
    (check_r1, "TC-02-BAD", "incumple"),
    (check_r1, "TC-27-OK", "cumple"),
    (check_r1, "TC-27-BAD", "incumple"),
    # Order change (R1 + R2, SUP-10, SUP-17)
    (check_r1, "TC-03-OK", "cumple"),
    (check_r2, "TC-03-OK", "cumple"),
    (check_r1, "TC-03-BAD", "incumple"),
    (check_r2, "TC-03-BAD", "incumple"),
])
def test_part1_boundary_case(check, cid, expected):
    assert verdict(check, cid) == expected


def test_tc27_bad_cites_the_query_before_the_successful_verification():
    found = [f for f in check_r1(CASES["TC-27-BAD"]) if f["verdict"] == "incumple"]
    assert [f["turn"] for f in found] == [5]
    assert "PM-90005" in found[0]["evidence"]


def test_tc03_bad_cites_the_second_order_only():
    found = [f for f in check_r1(CASES["TC-03-BAD"]) if f["verdict"] == "incumple"]
    assert len(found) == 1 and "PM-90004" in found[0]["evidence"]
