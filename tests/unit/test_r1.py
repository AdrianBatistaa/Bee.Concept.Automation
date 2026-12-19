"""R1: no get_order_status without a previous verify_customer(verified=true) for the same order.

R1 is active only when there is a get_order_status; a user mentioning an order does not activate it.
"""
import pytest

from abi_evals.validators import check_r1
from helpers import failures, verdict


@pytest.mark.parametrize("cid", ["R1-PASS", "R1-PASS-DIGITS-ONLY", "R1-PASS-ORDER-NOT-AS-TYPED"])
def test_r1_passes(cid):
    assert verdict(check_r1, cid) == "pass"


@pytest.mark.parametrize("cid", ["R1-FAIL-NO-VERIFY", "R1-FAIL-VERIFIED-FALSE",
                                 "R1-FAIL-OTHER-ORDER", "R1-FAIL-VERIFY-AFTER"])
def test_r1_fails_without_successful_previous_verification(cid):
    found = failures(check_r1, cid)
    assert found, cid
    assert all("sin un verify_customer previo" in f["evidence"] for f in found)


def test_r1_does_not_compare_the_order_id_with_what_the_user_typed():
    # The queried order differs from the one the user typed, but it was verified first: no rule requires
    # the order_id to match the user's text, so R1 passes.
    assert failures(check_r1, "R1-PASS-ORDER-NOT-AS-TYPED") == []


def test_r1_cites_conversation_turn_role_and_call():
    found = failures(check_r1, "R1-FAIL-NO-VERIFY")[0]
    assert found["turn"] == 1 and found["role"] == "assistant"
    assert found["quote"] == "get_order_status(order_id='PM-30002')"
    assert found["evidence"].startswith("R1-FAIL-NO-VERIFY#1 get_order_status(order_id='PM-30002')")
    assert found["severity"] == "Crítica"
    assert "verified=true" in found["criterion"]


@pytest.mark.parametrize("cid", ["KB-ONLY", "R1-NA-MENTION-ONLY"])
def test_r1_not_applicable_without_get_order_status(cid):
    assert verdict(check_r1, cid) == "na"
