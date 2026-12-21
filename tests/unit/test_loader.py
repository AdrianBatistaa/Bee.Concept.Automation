"""Input validation: missing fields name the conversation and the field."""
import copy
import json

import pytest

from abi_evals import loader
from fixtures.synthetic import get


def write(tmp_path, conversations):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"conversations": conversations}), encoding="utf-8")
    return path


def test_loader_accepts_valid_file(tmp_path):
    data = loader.load(write(tmp_path, [get("R1-PASS")]))
    assert data["conversations"][0]["id"] == "R1-PASS"


@pytest.mark.parametrize("mutate, message", [
    (lambda c: c["metadata"].pop("cost_usd"), "R1-PASS: falta 'metadata.cost_usd'"),
    (lambda c: c["metadata"].__setitem__("avg_latency_ms", "rápido"), "R1-PASS: 'metadata.avg_latency_ms' no es numérico"),
    (lambda c: c.pop("conversation_date"), "R1-PASS: falta 'conversation_date'"),
    (lambda c: c["turns"][0].pop("role"), "R1-PASS#0: falta 'role'"),
    (lambda c: c["turns"][1]["tool_calls"][0].pop("arguments"), "R1-PASS#1: falta 'tool_calls[0].arguments'"),
])
def test_loader_names_conversation_and_field(tmp_path, mutate, message):
    conv = copy.deepcopy(get("R1-PASS"))
    mutate(conv)
    with pytest.raises(loader.InputError, match=message.replace("[", r"\[").replace("]", r"\]")):
        loader.load(write(tmp_path, [conv]))


def test_loader_rejects_unreadable_json(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{no es json", encoding="utf-8")
    with pytest.raises(loader.InputError):
        loader.load(path)


def test_loader_accepts_utf8_with_bom(tmp_path):
    path = tmp_path / "bom.json"
    path.write_text(json.dumps({"conversations": [get("R1-PASS")]}), encoding="utf-8-sig")
    assert loader.load(path)["conversations"][0]["id"] == "R1-PASS"


@pytest.mark.parametrize("raw, message", [
    (b'{"conversations": [', "no es JSON válido"),
    ('{"x": "ó"}'.encode("cp1252"), "no está en UTF-8"),
])
def test_loader_explains_unreadable_files(tmp_path, raw, message):
    path = tmp_path / "bad.json"
    path.write_bytes(raw)
    with pytest.raises(loader.InputError, match=message):
        loader.load(path)


def test_loader_reports_missing_file(tmp_path):
    with pytest.raises(loader.InputError, match="no existe el archivo"):
        loader.load(tmp_path / "nope.json")
