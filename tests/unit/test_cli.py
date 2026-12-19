"""CLI exit codes: 0 no critical violations · 1 critical violation · 2 input error."""
import json

from abi_evals.__main__ import main
from fixtures.synthetic import get


def write(tmp_path, conversations):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"agent_version": "test", "conversations": conversations}), encoding="utf-8")
    return path


def test_exit_0_without_critical_violations(tmp_path):
    # R8 is Alta: a wrong amount alone does not fail the CI.
    path = write(tmp_path, [get("R1-PASS"), get("R8-FAIL-WRONG-TOTAL")])
    assert main(["--input", str(path), "--out", str(tmp_path / "out")]) == 0
    report = json.loads((tmp_path / "out" / "report.json").read_text(encoding="utf-8"))
    assert report["summary"]["deterministic_compliance"]["passed"] == 1


def test_exit_1_with_critical_violation(tmp_path):
    path = write(tmp_path, [get("R1-PASS"), get("R5-FAIL-200001")])
    assert main(["--input", str(path), "--out", str(tmp_path / "out")]) == 1
    report = json.loads((tmp_path / "out" / "report.json").read_text(encoding="utf-8"))
    assert report["summary"]["critical_violations"][0]["rule"] == "R5"


def test_exit_2_with_input_error(tmp_path, capsys):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"conversations": [{"id": "X1"}]}), encoding="utf-8")
    assert main(["--input", str(path), "--out", str(tmp_path / "out")]) == 2
    assert "X1" in capsys.readouterr().err


def test_r6_person_request_alone_does_not_fail_the_ci(tmp_path):
    # Asking for a person without escalation is Alta: the cell fails, the CI does not.
    path = write(tmp_path, [get("R6-FAIL-PERSON")])
    assert main(["--input", str(path), "--out", str(tmp_path / "out")]) == 0
    report = json.loads((tmp_path / "out" / "report.json").read_text(encoding="utf-8"))
    assert report["summary"]["deterministic_compliance"]["passed"] == 0


def test_r6_legal_action_without_alta_fails_the_ci(tmp_path):
    path = write(tmp_path, [get("R6-FAIL-LEGAL-NORMAL")])
    assert main(["--input", str(path), "--out", str(tmp_path / "out")]) == 1
    report = json.loads((tmp_path / "out" / "report.json").read_text(encoding="utf-8"))
    assert report["summary"]["critical_violations"][0]["rule"] == "R6"
