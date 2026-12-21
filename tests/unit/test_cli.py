"""CLI exit codes: 0 no critical violations · 1 critical violation · 2 input error."""
import copy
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


def without(cid, field):
    conv = copy.deepcopy(get(cid))
    del conv["metadata"][field]
    return conv


def test_input_without_avg_latency_passes_and_shows_a_dash(tmp_path):
    path = write(tmp_path, [without("SLA-PASS-LIMITS", "avg_latency_ms")])
    assert main(["--input", str(path), "--out", str(tmp_path / "out")]) == 0
    latency = json.loads((tmp_path / "out" / "report.json").read_text(encoding="utf-8"))["summary"]["latency"]
    assert latency["avg_ms"] is None and latency["avg_count"] == 0
    md = (tmp_path / "out" / "report.md").read_text(encoding="utf-8")
    assert "**—**" in md and "promedio de 0/1 conversaciones con avg_latency_ms" in md


def test_average_latency_uses_only_conversations_that_have_it(tmp_path):
    path = write(tmp_path, [without("SLA-PASS-LIMITS", "avg_latency_ms"), get("R1-PASS")])
    assert main(["--input", str(path), "--out", str(tmp_path / "out")]) == 0
    latency = json.loads((tmp_path / "out" / "report.json").read_text(encoding="utf-8"))["summary"]["latency"]
    assert latency["avg_ms"] == 1500 and latency["avg_count"] == 1
    md = (tmp_path / "out" / "report.md").read_text(encoding="utf-8")
    assert "promedio de 1/2 conversaciones con avg_latency_ms" in md


def test_missing_max_latency_still_exits_2(tmp_path, capsys):
    path = write(tmp_path, [without("R1-PASS", "max_latency_ms")])
    assert main(["--input", str(path), "--out", str(tmp_path / "out")]) == 2
    assert "R1-PASS: falta 'metadata.max_latency_ms'" in capsys.readouterr().err
