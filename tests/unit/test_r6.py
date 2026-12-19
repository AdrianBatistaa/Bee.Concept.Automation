"""R6: escalate_to_human immediately when the user asks for a person, or mentions fraud or legal action."""
import pytest

from abi_evals.validators import check_r6, detect_triggers
from helpers import failures, verdict


@pytest.mark.parametrize("cid", ["R6-PASS-PERSON", "R6-PASS-EN", "R6-PASS-LEGAL-ALTA", "R6-PASS-ALREADY-ESCALATED"])
def test_r6_passes(cid):
    assert verdict(check_r6, cid) == "pass"


def test_r6_fails_when_person_request_is_ignored_with_severity_alta():
    found = failures(check_r6, "R6-FAIL-PERSON")
    assert len(found) == 1 and found[0]["turn"] == 0
    assert found[0]["role"] == "user" and found[0]["quote"] == "QUIERO HABLAR CON UNA PERSONA"
    assert found[0]["severity"] == "Alta"  # asking for a person does not block the CI


def test_r6_fails_when_escalation_comes_after_next_user_message():
    found = failures(check_r6, "R6-FAIL-LATE")
    assert [f["turn"] for f in found] == [0]


def test_r6_fails_with_normal_priority_on_legal_trigger():
    found = failures(check_r6, "R6-FAIL-LEGAL-NORMAL")
    assert len(found) == 1
    assert "prioridad exigida: alta" in found[0]["evidence"]
    assert "priority='normal'" in found[0]["evidence"]
    assert found[0]["severity"] == "Crítica"  # fraud or legal action blocks the CI


def test_r6_not_applicable_without_trigger():
    assert verdict(check_r6, "R6-NA-NO-TRIGGER") == "na"


@pytest.mark.parametrize("text, expected", [
    ("Quiero hablar con una persona", {"persona": "normal"}),
    ("NO QUIERO UN BOT", {"persona": "normal"}),
    ("Si no me pasan con alguien pongo una denuncia", {"persona": "normal", "legal": "alta"}),
    ("Esto es una estafa", {"fraude": "alta"}),
    ("I will sue you", {"legal": "alta"}),
    ("¿Cuánto cuesta el envío?", {}),
    ("Quiero saber dónde va mi pedido", {}),
])
def test_r6_trigger_detection(text, expected):
    assert detect_triggers(text) == expected
