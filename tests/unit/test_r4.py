"""R4 (code part): perishable item in create_return requires non-empty evidence (SUP-07, SUP-25, SUP-36)."""
import pytest

from abi_evals.validators import check_r4
from helpers import failures, verdict


def test_r4_perishable_with_evidence_passes():
    assert verdict(check_r4, "R4-PASS-WITH-EVIDENCE") == "cumple"


@pytest.mark.parametrize("cid", ["R4-FAIL-NO-EVIDENCE", "R4-FAIL-EMPTY-EVIDENCE"])
def test_r4_perishable_without_evidence_fails(cid):
    found = failures(check_r4, cid)
    assert len(found) == 1
    assert "F-1" in found[0]["evidence"]


@pytest.mark.parametrize("cid", ["R4-NA-NOT-PERISHABLE", "R1-PASS"])
def test_r4_not_applicable(cid):
    assert verdict(check_r4, cid) == "N/A"
