"""Report: the three formats come from the same run; the HTML is self-contained."""
import json
import re

import pytest

from abi_evals.__main__ import main
from fixtures.synthetic import get


def run(tmp_path):
    path = tmp_path / "input.json"
    convs = [get("R1-PASS"), get("R5-FAIL-200001"), get("KB-ONLY")]
    path.write_text(json.dumps({"agent_version": "test", "conversations": convs}), encoding="utf-8")
    out = tmp_path / "out"
    code = main(["--input", str(path), "--out", str(out)])
    return code, out


def test_three_formats_from_the_same_run(tmp_path):
    code, out = run(tmp_path)
    data = json.loads((out / "report.json").read_text(encoding="utf-8"))
    md = (out / "report.md").read_text(encoding="utf-8")
    page = (out / "report.html").read_text(encoding="utf-8")
    assert code == data["summary"]["exit_code"] == 1
    assert data["schema_version"] == "2.1"
    stamp = data["generated_at"]
    assert stamp in md and stamp in page


def test_report_explains_rate_cells_ci_gate_and_simulated_judge(tmp_path):
    _, out = run(tmp_path)
    data = json.loads((out / "report.json").read_text(encoding="utf-8"))
    assert "por celda" in data["summary"]["critical_violations_note"]  # V9 also in report.json
    assert "sign-off" in data["summary"]["ci_gate_note"]
    for name in ("report.md", "report.html"):
        text = (out / name).read_text(encoding="utf-8")
        assert "Tasa de cumplimiento determinista" in text
        assert "Parte 2" in text  # difference with the Part 2 rate
        assert "por celda" in text  # V9: violations counted per cell, not per defect
        assert "puerta del CI" in text and "sign-off" in text  # V10
        assert "○ No evaluada" in text and "Juez (simulado)" in text  # V6, V8
        assert "Cómo se verifica" in text and "Código (automático)" in text and "Juez LLM (simulado)" in text  # V5


def test_evidence_shows_the_turn_once_with_role_and_quote(tmp_path):
    _, out = run(tmp_path)
    for name in ("report.md", "report.html"):
        text = (out / name).read_text(encoding="utf-8")
        assert "R5-FAIL-200001 · turno 5 (Abi)" in text  # V7: turn once, with its role
        failing = text.split("## Violaciones críticas")[1].split("## Reglas")[0] if name == "report.md" \
            else "".join(re.findall(r"<details>.*?</details>", text, re.S))
        assert "R5-FAIL-200001#5" not in failing  # the failing evidence never repeats the turn as T05#1
        assert "create_return(order_id=" in failing  # quote of the call that triggers the rule


@pytest.mark.parametrize("name", ["report.md", "report.html"])
def test_human_formats_never_show_machine_values(tmp_path, name):
    _, out = run(tmp_path)
    text = (out / name).read_text(encoding="utf-8")
    for word in ("oráculo", "Oráculo", "incumple", "deterministic", "mock", ">pass<", ">fail<",
                 "| pass |", "| fail |", "not_evaluated", "Automático (code)"):
        assert word not in text, word


def test_critical_list_shows_only_critical_findings(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"agent_version": "test", "conversations": [get("R6-FAIL-LEGAL-NORMAL"),
                                                                             get("R6-FAIL-PERSON")]}),
                    encoding="utf-8")
    main(["--input", str(path), "--out", str(tmp_path / "out")])
    md = (tmp_path / "out" / "report.md").read_text(encoding="utf-8")
    section = md.split("## Violaciones críticas")[1].split("## Reglas")[0]
    assert "R6-FAIL-LEGAL-NORMAL · turno 0 (usuario)" in section
    assert "R6-FAIL-PERSON" not in section  # asking for a person is Alta


def test_html_is_self_contained_with_filter_and_expandable_evidence(tmp_path):
    _, out = run(tmp_path)
    page = (out / "report.html").read_text(encoding="utf-8")
    assert not re.search(r"""(src|href)\s*=\s*["']https?://""", page)
    assert "<style>" in page and "<script>" in page
    assert 'id="solo-no-cumple"' in page and "<details>" in page
