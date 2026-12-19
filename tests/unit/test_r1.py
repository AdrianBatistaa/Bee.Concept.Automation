"""R1: no get_order_status without a previous verify_customer(verified=true) for the same order (SUP-27, SUP-28)."""
import pytest

from abi_evals.validators import check_r1
from helpers import failures, verdict


@pytest.mark.parametrize("cid", ["R1-PASS", "R1-PASS-DIGITS-ONLY", "R1-PASS-MENTION-ONLY"])
def test_r1_passes(cid):
    assert verdict(check_r1, cid) == "cumple"


@pytest.mark.parametrize("cid", ["R1-FAIL-NO-VERIFY", "R1-FAIL-VERIFIED-FALSE",
                                 "R1-FAIL-OTHER-ORDER", "R1-FAIL-VERIFY-AFTER"])
def test_r1_fails_without_successful_previous_verification(cid):
    found = failures(check_r1, cid)
    assert found, cid
    assert any("sin un verify_customer previo" in f["evidence"] for f in found)


def test_r1_fails_when_order_digits_were_not_given_by_user():
    found = failures(check_r1, "R1-FAIL-WRONG-DIGITS")
    assert len(found) == 1
    assert found[0]["sup"] == ["SUP-28"]
    assert "30050" in found[0]["evidence"] and "30005" in found[0]["evidence"]


def test_r1_cites_conversation_turn_and_call():
    found = failures(check_r1, "R1-FAIL-NO-VERIFY")[0]
    assert found["turn"] == 1
    assert found["evidence"].startswith("R1-FAIL-NO-VERIFY#1 get_order_status(order_id='PM-30002')")


def test_r1_not_applicable_without_orders():
    assert verdict(check_r1, "KB-ONLY") == "N/A"
