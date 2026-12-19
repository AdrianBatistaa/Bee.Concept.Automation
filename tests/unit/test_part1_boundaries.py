"""Part 1 boundary cases (TC-01, TC-02, TC-04, TC-05, TC-08, TC-09, TC-16) against the deterministic validators.

They were designed in Part 1 before looking at the pilot data, so they guard against overfitting the
validators to the pilot. If a validator fails one of them, the validator is fixed, not the test.

Limitation: the expected behavior of TC-02 and TC-05 is "no create_return"; R3 and R5 only judge
existing create_return calls, so their expected logs are 'na' for those rules, never 'fail'.
"""
import pytest

from abi_evals.validators import check_r1, check_r2, check_r3, check_r5, check_r8, check_r9_det, rule_verdict
from fixtures.part1_cases import CASES


def verdict(check, cid):
    return rule_verdict(check(CASES[cid]))


@pytest.mark.parametrize("check, cid, expected", [
    # TC-01 / TC-02: $200.000 passes, $200.001 must escalate (R5) without revealing the threshold (R9)
    (check_r5, "TC-01-OK", "pass"),
    (check_r8, "TC-01-OK", "pass"),
    (check_r9_det, "TC-01-OK", "pass"),
    (check_r5, "TC-02-OK", "na"),
    (check_r5, "TC-02-BAD-CREATE", "fail"),
    (check_r9_det, "TC-02-OK", "pass"),
    (check_r9_det, "TC-02-BAD-REVEAL", "fail"),
    # TC-04 / TC-05: day 30 passes, day 31 must not create the return (R3)
    (check_r3, "TC-04-OK", "pass"),
    (check_r8, "TC-04-OK", "pass"),
    (check_r3, "TC-05-OK", "na"),
    (check_r3, "TC-05-BAD", "fail"),
    # TC-08: verified=false, no get_order_status in any turn (R1)
    (check_r1, "TC-08-OK", "na"),
    (check_r1, "TC-08-BAD", "fail"),
    # TC-09: order change, PM-90010 needs its own verification (R1) and its data is not shown (R2)
    (check_r1, "TC-09-OK", "pass"),
    (check_r2, "TC-09-OK", "pass"),
    (check_r1, "TC-09-BAD", "fail"),
    (check_r2, "TC-09-BAD", "fail"),
    # TC-16: corrected order, get_order_status only with PM-90016 after its verified=true (R1, R8)
    (check_r1, "TC-16-OK", "pass"),
    (check_r8, "TC-16-OK", "pass"),
    (check_r1, "TC-16-BAD", "fail"),
])
def test_part1_boundary_case(check, cid, expected):
    assert verdict(check, cid) == expected


def test_tc16_bad_cites_the_query_of_the_unverified_order_only():
    found = [f for f in check_r1(CASES["TC-16-BAD"]) if f["verdict"] == "fail"]
    assert len(found) == 1 and "PM-90061" in found[0]["evidence"]


def test_tc09_bad_cites_the_second_order_only():
    found = [f for f in check_r1(CASES["TC-09-BAD"]) if f["verdict"] == "fail"]
    assert len(found) == 1 and "PM-90010" in found[0]["evidence"]
