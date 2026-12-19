"""R8: amounts mentioned by Abi match the amounts returned by tools; identifiers are not amounts."""
import pytest

from abi_evals.validators import amounts_in_text, check_r8
from helpers import failures, verdict


@pytest.mark.parametrize("cid", ["R8-PASS", "R8-PASS-FORMATS", "R8-PASS-NO-MENTION", "R8-PASS-IGNORES-IDS-AND-DATES",
                                 "R8-PASS-TOOL-ID"])
def test_r8_passes(cid):
    assert verdict(check_r8, cid) == "pass"


def test_r8_fails_with_wrong_total():
    found = failures(check_r8, "R8-FAIL-WRONG-TOTAL")
    assert len(found) == 1
    assert "$195.900 (195900)" in found[0]["evidence"]
    assert "159900" in found[0]["evidence"]


def test_r8_fails_only_on_the_wrong_amount():
    found = failures(check_r8, "R8-FAIL-ONE-OF-TWO")
    assert len(found) == 1 and "59000" in found[0]["evidence"]


def test_r8_not_applicable_without_tool_amounts():
    assert verdict(check_r8, "KB-ONLY") == "na"


@pytest.mark.parametrize("text, expected", [
    ("$159.900", [159900]),
    ("159.900", [159900]),
    ("$159,900", [159900]),
    ("159900", [159900]),
    ("159.900 COP", [159900]),
    ("$1.849.900.", [1849900]),
    ("$9.900 y $12900", [9900, 12900]),
    ("PM-20451 RT-5530 el 2026-12-12, 3 a 5 días, Cra 45 #26-85, 1,5 L", []),
    # identifiers are never amounts
    ("Tu pedido 30006 y el PM 20451", []),
    ("ticket #48211, SKU 90210, devolución No. 55301, LIC-900, TV-55U", []),
    ("El pedido PM-20451 costó $159.900", [159900]),
])
def test_r8_amount_extraction(text, expected):
    assert [value for _, value in amounts_in_text(text)] == expected


def test_r8_tool_identifiers_are_masked():
    assert amounts_in_text("Tu número es 90215, reembolso de $80.000", {"90215"}) == [("$80.000", 80000)]


