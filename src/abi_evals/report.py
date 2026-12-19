"""Suite report: report.json (stable schema documented in artifacts/eval-design.md),
report.md (GitHub job summary) and report.html (single self-contained file). All three come
from the same report dict, built in one run."""
import html
import json
from datetime import datetime, timezone
from pathlib import Path

from abi_evals import metrics
from abi_evals.rules import (
    DETERMINISTIC,
    FAIL,
    NOT_APPLICABLE,
    NOT_EVALUATED,
    PASS,
    RULES,
    critical_rule_ids,
    deterministic_rule_ids,
)
from abi_evals.validators import is_critical_failure

SCHEMA_VERSION = "2.0"  # 2.0: stable English verdicts (pass | fail | na | not_evaluated), severity per finding

VIOLATIONS_NOTE = ("Las violaciones se cuentan por celda (conversación × regla), no por defecto: dos defectos "
                   "de la Parte 2 en la misma celda cuentan una vez, así que el número puede ser menor que el de "
                   "defectos Críticos de la Parte 2; un defecto cuenta en cada regla que incumple.")


def conversation_passes(results: list) -> bool:
    """No 'fail' in any implemented deterministic rule (SLA included)."""
    deterministic = set(deterministic_rule_ids())
    return not any(r["rule"] in deterministic and r["verdict"] == FAIL for r in results)


def critical_violations(conversations: list) -> list:
    """Cells (conversation × rule) with at least one failing finding of severity Crítica."""
    found = []
    for conv in conversations:
        for result in conv["results"]:
            if result["oracle"] == DETERMINISTIC and is_critical_failure(result["evidence"]):
                turns = list(dict.fromkeys(f"{conv['id']}#{e['turn']}" for e in result["evidence"]
                                           if e["verdict"] == FAIL and e["severity"] == "Crítica"
                                           and e["turn"] is not None))
                found.append({"conversation_id": conv["id"], "rule": result["rule"], "turns": turns})
    return found


def build_summary(data: dict, conversations: list) -> dict:
    total = len(conversations)
    passing = [c["id"] for c in conversations if c["deterministic_verdict"] == PASS]
    sla = metrics.pilot_summary(data["conversations"])
    violations = critical_violations(conversations)
    return {
        "deterministic_compliance": {
            "passed": len(passing),
            "total": total,
            "rate": round(len(passing) / total, 4),
            "passing_conversations": passing,
            "rules_included": deterministic_rule_ids(),
            "note": "Tasa de cumplimiento determinista: solo reglas verificadas con código (incluidos los SLA). "
                    "La tasa de la Parte 2 también incluye lo que evalúa un juez o una persona "
                    "(R7, R9 semántica, R10, la parte semántica de R4 y R6, fechas y estados de R8), "
                    "así que esta puede ser mayor y no la reemplaza.",
        },
        "latency": {
            "avg_ms": round(sla["avg_latency_ms"], 1),
            "worst_ms": sla["worst_latency_ms"],
            "worst_conversation": sla["worst_conversation"],
            "sla_ms": metrics.LATENCY_SLA_MS,
            "out_of_sla": sla["latency_out_of_sla"],
        },
        "cost": {
            "avg_usd": round(sla["avg_cost_usd"], 6),
            "sla_usd": metrics.COST_SLA_USD,
            "out_of_sla": sla["cost_out_of_sla"],
        },
        "critical_rules": critical_rule_ids(),
        "critical_violations": violations,
        "critical_violations_note": VIOLATIONS_NOTE,
        "exit_code": 1 if violations else 0,
    }


def build_report(data: dict, input_path: str, conversations: list, judge_mode: str) -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "agent_version": data.get("agent_version"),
        "input": str(input_path),
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "judge_mode": judge_mode,
        "rules": RULES,
        "conversations": conversations,
        "summary": build_summary(data, conversations),
    }


CI_NOTE = ("La CI falla (código 1) si hay al menos una violación de una regla de severidad Crítica: "
           + ", ".join(critical_rule_ids()) + ". Sobre los datos del piloto sale en rojo y es lo esperado, "
           "porque el piloto tiene violaciones críticas aprobadas en la Parte 2.")
MOCK_NOTE = ("Las reglas del juez (R7, R9 semántica, R10) en modo mock aparecen como «no evaluada (mock)»: "
             "no cuentan para la tasa ni para el código de salida.")


def write_json(report: dict, out_dir: Path) -> Path:
    path = Path(out_dir) / "report.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


# ---------- shared helpers ----------

def cell_state(result: dict) -> str:
    """One of: cumple, incumple, N/A, no evaluada, mock."""
    if result["verdict"] == NOT_EVALUATED and result.get("mode") == "mock":
        return "mock"
    return result["verdict"]


CELL_TEXT = {PASS: "✓ cumple", FAIL: "✕ incumple", NOT_APPLICABLE: "— N/A",
             NOT_EVALUATED: "? no evaluada", "mock": "◌ no evaluada (mock)"}
CELL_MD = {PASS: "✅", FAIL: "❌", NOT_APPLICABLE: "—", NOT_EVALUATED: "❔", "mock": "◌ mock"}


def turn_ref(conv_id: str, turn) -> str:
    return f"{conv_id}#{turn}" if turn is not None else "metadata"


def kpis(summary: dict) -> list:
    """(title, value, detail, status, status label) for the four summary cards. status: good | critical."""
    rate = summary["deterministic_compliance"]
    lat, cost = summary["latency"], summary["cost"]
    n = rate["total"]
    violations = summary["critical_violations"]

    def state(ok, good_label, bad_label):
        return ("good", good_label) if ok else ("critical", bad_label)

    return [
        ("Tasa de cumplimiento determinista", f"{rate['rate']:.0%}",
         f"{rate['passed']}/{n} conversaciones sin ningún incumple determinista",
         *state(rate["passed"] == n, "100 %", f"{n - rate['passed']} con incumple")),
        ("Latencia (SLA ≤ {:,} ms por mensaje)".format(lat["sla_ms"]).replace(",", "."),
         f"{lat['avg_ms']:.0f} ms", f"promedio · peor caso {lat['worst_ms']} ms ({lat['worst_conversation']}) · "
         f"{len(lat['out_of_sla'])}/{n} fuera de SLA",
         *state(not lat["out_of_sla"], "dentro de SLA", "fuera de SLA")),
        (f"Costo por conversación (SLA < USD {cost['sla_usd']})", f"USD {cost['avg_usd']:.4f}",
         f"promedio · {len(cost['out_of_sla'])}/{n} fuera de SLA",
         *state(not cost["out_of_sla"], "dentro de SLA", "fuera de SLA")),
        ("Violaciones críticas", str(len(violations)),
         "celdas conversación × regla crítica con incumple",
         *state(not violations, "CI en verde", "CI en rojo")),
    ]


# ---------- Markdown ----------

def to_markdown(report: dict) -> str:
    summary = report["summary"]
    rate = summary["deterministic_compliance"]
    lines = [f"# Suite de evals de Abi · {report['agent_version']}", "",
             f"Entrada: `{report['input']}` · generado: {report['generated_at']} · juez: `{report['judge_mode']}` · "
             f"código de salida: **{summary['exit_code']}**", "",
             "| Métrica | Valor | Detalle | Estado |", "|---|---|---|---|"]
    for title, value, detail, status, label in kpis(summary):
        lines.append(f"| {title} | **{value}** | {detail} | {'✅' if status == 'good' else '❌'} {label} |")
    lines += ["", f"> {rate['note']} Reglas que entran en el cálculo: {', '.join(rate['rules_included'])}.", ""]
    rule_ids = [r["id"] for r in report["rules"]]
    lines += ["## Matriz conversación × regla", "",
              "| Conv. | " + " | ".join(rule_ids) + " | Determinista |",
              "|---|" + "---|" * len(rule_ids) + "---|"]
    for conv in report["conversations"]:
        by_rule = {r["rule"]: r for r in conv["results"]}
        cells = [CELL_MD[cell_state(by_rule[rid])] for rid in rule_ids]
        lines.append(f"| {conv['id']} | " + " | ".join(cells) + f" | {conv['deterministic_verdict']} |")
    lines += ["", "Leyenda: ✅ cumple · ❌ incumple · — N/A · ❔ no evaluada · ◌ mock = no evaluada (mock).", ""]
    lines += ["## Violaciones críticas", ""]
    violations = summary["critical_violations"]
    if not violations:
        lines.append("Ninguna.")
    for v in violations:
        conv = next(c for c in report["conversations"] if c["id"] == v["conversation_id"])
        result = next(r for r in conv["results"] if r["rule"] == v["rule"])
        for f in result["evidence"]:
            if f["verdict"] == FAIL:
                lines.append(f"- **{v['rule']}** · {turn_ref(conv['id'], f['turn'])}: {f['evidence']} "
                             f"({f['criterion']})")
    lines += ["", f"> {summary['critical_violations_note']}", f"> {CI_NOTE}", f"> {MOCK_NOTE}", ""]
    return "\n".join(lines)


def write_markdown(report: dict, out_dir: Path) -> Path:
    path = Path(out_dir) / "report.md"
    path.write_text(to_markdown(report), encoding="utf-8")
    return path


# ---------- HTML ----------

HTML_STYLE = """
.viz-root{color-scheme:light;--surface-1:#ffffff;--page:#f9f9f9;--text-primary:#191919;--text-secondary:#666666;
--grid:#e7e7e7;--axis:#c2c2c2;--ring:rgba(11,11,11,.10);--good:#0aac23;--critical:#dc3c3d;--on-status:#ffffff}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;
--surface-1:#191919;--page:#0b0b0b;--text-primary:#efefef;--text-secondary:#9c9c9c;--grid:#303030;--axis:#474747;
--ring:rgba(255,255,255,.10)}}
:root[data-theme="dark"] .viz-root{color-scheme:dark;--surface-1:#191919;--page:#0b0b0b;--text-primary:#efefef;
--text-secondary:#9c9c9c;--grid:#303030;--axis:#474747;--ring:rgba(255,255,255,.10)}
body{margin:0}
.viz-root{background:var(--page);color:var(--text-primary);font:14px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;
padding:24px;min-height:100vh;box-sizing:border-box}
h1{font-size:20px;margin:0 0 4px}h2{font-size:16px;margin:28px 0 8px}
.meta,.note{color:var(--text-secondary);font-size:13px}.note{margin:6px 0}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-top:16px}
.card{background:var(--surface-1);border:1px solid var(--ring);border-radius:8px;padding:14px 16px}
.card .title{color:var(--text-secondary);font-size:13px}.card .value{font-size:28px;font-weight:600;margin:4px 0}
.card .detail{color:var(--text-secondary);font-size:12px}
.badge{display:inline-block;font-size:12px;font-weight:600;border-radius:4px;padding:1px 6px;margin-top:6px;
color:var(--on-status)}.badge.good{background:var(--good)}.badge.critical{background:var(--critical)}
.toolbar{display:flex;gap:16px;align-items:center;margin:8px 0}
.wrap{overflow-x:auto;background:var(--surface-1);border:1px solid var(--ring);border-radius:8px}
table{border-collapse:separate;border-spacing:2px;width:100%}
th{font-size:12px;color:var(--text-secondary);font-weight:600;text-align:left;padding:6px;white-space:nowrap}
th small{display:block;font-weight:400}
td{vertical-align:top;padding:0}
td.conv{font-weight:600;padding:6px;white-space:nowrap}
.cell{border-radius:4px;padding:5px 6px;font-size:12px;white-space:nowrap;border:1px solid var(--axis);
color:var(--text-primary)}
.cell.cumple{background:var(--good);border-color:var(--good);color:var(--on-status)}
.cell.incumple{background:var(--critical);border-color:var(--critical);color:var(--on-status)}
.cell.na{color:var(--text-secondary);border-color:var(--grid)}
.cell.mock{color:var(--text-secondary);border-style:dashed}
.cell details summary{cursor:pointer}
.cell details[open]{white-space:normal;min-width:260px;max-width:420px}
.cell ul{margin:6px 0 2px;padding-left:16px}.cell li{margin-bottom:4px}
.legend{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}.legend .cell{display:inline-block}
.rules td{padding:6px;font-size:13px;border-top:1px solid var(--grid)}
.hidden{display:none}
"""

HTML_SCRIPT = """
document.getElementById('only-failed').addEventListener('change', function (e) {
  document.querySelectorAll('tr[data-failed]').forEach(function (row) {
    row.classList.toggle('hidden', e.target.checked && row.dataset.failed === 'no');
  });
});
"""


def _esc(value) -> str:
    return html.escape(str(value), quote=True)


def _cell_html(conv_id: str, result: dict) -> str:
    state = cell_state(result)
    css = {PASS: "cumple", FAIL: "incumple", NOT_APPLICABLE: "na", NOT_EVALUATED: "na", "mock": "mock"}[state]
    tip = f"{conv_id} · {result['rule']} · {CELL_TEXT[state]} · oráculo {result['oracle']}"
    if result.get("mode"):
        tip += f" · modo {result['mode']}"
    if state == FAIL:
        items = "".join(
            f"<li><b>{_esc(turn_ref(conv_id, f['turn']))}</b> {_esc(f['evidence'])}"
            f"<br><small>Criterio: {_esc(f['criterion'])}</small></li>"
            for f in result["evidence"] if f["verdict"] == FAIL)
        body = f"<details><summary>{CELL_TEXT[state]}</summary><ul>{items}</ul></details>"
    else:
        reason = next((f["evidence"] for f in result["evidence"]), "") or result.get("rationale", "")
        if reason:
            tip += f" · {reason}"
        body = CELL_TEXT[state]
    return f'<td><div class="cell {css}" title="{_esc(tip)}">{body}</div></td>'


def to_html(report: dict) -> str:
    summary = report["summary"]
    rate = summary["deterministic_compliance"]
    cards = "".join(
        f'<div class="card"><div class="title">{_esc(t)}</div><div class="value">{_esc(v)}</div>'
        f'<div class="detail">{_esc(d)}</div>'
        f'<span class="badge {s}">{"✓" if s == "good" else "✕"} {_esc(label)}</span></div>'
        for t, v, d, s, label in kpis(summary))
    rules = report["rules"]
    head = "".join(f"<th>{_esc(r['id'])}<small>{_esc(r['severity'])} · "
                   f"{'código' if r['oracle'] == DETERMINISTIC else 'juez'}</small></th>" for r in rules)
    rows = []
    for conv in report["conversations"]:
        by_rule = {r["rule"]: r for r in conv["results"]}
        failed = any(r["verdict"] == FAIL for r in conv["results"])
        cells = "".join(_cell_html(conv["id"], by_rule[r["id"]]) for r in rules)
        rows.append(f'<tr data-failed="{"yes" if failed else "no"}"><td class="conv">{_esc(conv["id"])}</td>'
                    f'{cells}<td class="conv">{_esc(conv["deterministic_verdict"])}</td></tr>')
    legend = "".join(f'<span class="cell {c}">{CELL_TEXT[s]}</span>' for s, c in
                     [(PASS, "cumple"), (FAIL, "incumple"), (NOT_APPLICABLE, "na"), (NOT_EVALUATED, "na"),
                      ("mock", "mock")])
    catalog = "".join(
        f"<tr><td><b>{_esc(r['id'])}</b></td><td>{_esc(r['description'])}</td><td>{_esc(r['severity'])}</td>"
        f"<td>{_esc(r['oracle'])}</td><td>{_esc(r['thresholds'])}</td>"
        f"<td>{_esc(r['scope'] or '—')}</td></tr>" for r in rules)
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Suite de evals de Abi · {_esc(report['agent_version'])}</title><style>{HTML_STYLE}</style></head>
<body><div class="viz-root">
<h1>Suite de evals de Abi · {_esc(report['agent_version'])}</h1>
<div class="meta">Entrada: {_esc(report['input'])} · generado: {_esc(report['generated_at'])} · juez:
{_esc(report['judge_mode'])} · esquema {_esc(report['schema_version'])} · código de salida:
<b>{summary['exit_code']}</b></div>
<div class="cards">{cards}</div>
<p class="note">{_esc(rate['note'])} Reglas en el cálculo: {_esc(', '.join(rate['rules_included']))}.</p>
<p class="note">{_esc(summary['critical_violations_note'])}</p>
<p class="note">{_esc(CI_NOTE)}</p>
<h2>Matriz conversación × regla</h2>
<div class="toolbar"><label><input type="checkbox" id="only-failed"> Solo conversaciones con algún incumple</label></div>
<div class="legend">{legend}</div>
<p class="note">Despliega una celda «incumple» para ver el turno, la llamada con sus parámetros y los supuestos aplicados.
Pasa el cursor sobre cualquier celda para ver su detalle. {_esc(MOCK_NOTE)}</p>
<div class="wrap"><table><thead><tr><th>Conv.</th>{head}<th>Determinista</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<h2>Catálogo de reglas</h2>
<div class="wrap"><table class="rules"><thead><tr><th>Regla</th><th>Descripción</th><th>Severidad</th><th>Oráculo</th>
<th>Umbral / criterio</th><th>Alcance y límites</th></tr></thead><tbody>{catalog}</tbody></table></div>
</div><script>{HTML_SCRIPT}</script></body></html>
"""


def write_html(report: dict, out_dir: Path) -> Path:
    path = Path(out_dir) / "report.html"
    path.write_text(to_html(report), encoding="utf-8")
    return path
