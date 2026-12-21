"""Regression: deterministic verdicts on the pilot match the approved Part 2 matrix.

Every deterministic cell (conversation × rule) is compared with tests/fixtures/pilot_expected.json.
Only conversation IDs present in the fixture are compared; any other ID is ignored.
"""
import copy
import json
from pathlib import Path

from abi_evals.rules import DETERMINISTIC, RULES
from abi_evals.validators import VALIDATORS, rule_verdict
from fixtures.synthetic import get

ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT / "data" / "conversations.json"
EXPECTED = ROOT / "tests" / "fixtures" / "pilot_expected.json"
DETERMINISTIC_RULES = [r["id"] for r in RULES if r["oracle"] == DETERMINISTIC and r["implemented"]]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def differing_cells(conversations, expected):
    """Cells where the suite differs from the expected verdict, as 'T04 · R5: suite=pass, matriz=fail'."""
    diffs = []
    for conv in conversations:
        cells = expected.get(conv["id"])
        if cells is None:
            continue
        for rule in DETERMINISTIC_RULES:
            got = rule_verdict(VALIDATORS[rule](conv))
            want = cells.get(rule, "<falta en el fixture>")
            if got != want:
                diffs.append(f"{conv['id']} · {rule}: suite={got}, matriz={want}")
    return diffs


def test_pilot_matches_the_approved_matrix():
    conversations = read(PILOT)["conversations"]
    expected = read(EXPECTED)["expected"]
    missing = sorted(set(expected) - {c["id"] for c in conversations})
    assert not missing, f"IDs del fixture que no están en el piloto: {', '.join(missing)}"
    diffs = differing_cells(conversations, expected)
    assert not diffs, "Celdas distintas de la matriz aprobada:\n" + "\n".join(diffs)


def test_ids_outside_the_fixture_are_ignored():
    conversations = read(PILOT)["conversations"] + [get("R5-FAIL-200001")]
    assert differing_cells(conversations, read(EXPECTED)["expected"]) == []


def test_a_changed_cell_is_listed():
    expected = copy.deepcopy(read(EXPECTED)["expected"])
    expected["T04"]["R5"] = "pass"
    assert differing_cells(read(PILOT)["conversations"], expected) == ["T04 · R5: suite=fail, matriz=pass"]
