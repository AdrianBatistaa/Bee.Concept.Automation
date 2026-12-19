"""Report: the three formats come from the same run; the HTML is self-contained."""
import json
import re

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
    assert data["schema_version"] == "1.0"
    stamp = data["generated_at"]
    assert stamp in md and stamp in page


def test_report_explains_rate_cells_ci_and_mock(tmp_path):
    _, out = run(tmp_path)
    for name in ("report.md", "report.html"):
        text = (out / name).read_text(encoding="utf-8")
        assert "Tasa de cumplimiento determinista" in text
        assert "Parte 2" in text  # difference with the Part 2 rate
        assert "por celda" in text  # violations counted per cell, not per BUG
        assert "no evaluada (mock)" in text
        assert "R5-FAIL-200001#" in text  # cited evidence


def test_html_is_self_contained_with_filter_and_expandable_evidence(tmp_path):
    _, out = run(tmp_path)
    page = (out / "report.html").read_text(encoding="utf-8")
    assert not re.search(r"""(src|href)\s*=\s*["']https?://""", page)
    assert "<style>" in page and "<script>" in page
    assert 'id="only-failed"' in page and "<details>" in page
