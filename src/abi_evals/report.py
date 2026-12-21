"""Suite report: report.json (stable schema documented in artifacts/eval-design.md),
report.md (GitHub job summary) and report.html (single self-contained file). All three come
from the same report dict, built in one run."""
import html
import json
from datetime import datetime, timezone
from pathlib import Path

from abi_evals import metrics
from abi_evals.rules import (
    CRITICAL,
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

SCHEMA_VERSION = "2.1"  # 2.0: stable English verdicts (pass | fail | na | not_evaluated), severity per finding
# 2.1 (additive): summary.latency.avg_ms may be null; new summary.latency.avg_count

VIOLATIONS_NOTE = ("Las violaciones se cuentan por celda (conversación × regla), no por defecto: dos defectos "
                   "de la Parte 2 en la misma celda cuentan una vez, así que el número puede ser menor que el de "
                   "defectos Críticos de la Parte 2; un defecto cuenta en cada regla que no cumple.")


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
                                           if e["verdict"] == FAIL and e["severity"] == CRITICAL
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
            "avg_ms": None if sla["avg_latency_ms"] is None else round(sla["avg_latency_ms"], 1),
            "avg_count": sla["avg_latency_count"],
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
        "ci_gate_note": SIGNOFF_NOTE,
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


CI_NOTE = ("La CI falla (código 1) si hay al menos una violación de severidad Crítica: R1, R2, R3, R5, R9-DET, "
           "y R6 solo con fraude o acción legal (pedir una persona sin escalar es Alta). Sobre los datos del piloto "
           "sale en rojo y es lo esperado, porque el piloto tiene violaciones críticas aprobadas en la Parte 2.")
SIGNOFF_NOTE = ("Este reporte es la puerta del CI (bloquea por violaciones Críticas); no es el sign-off a producción, "
                "que exige los criterios de salida de la Parte 1 (0 defectos críticos abiertos, 100 % en reglas "
                "críticas deterministas, juez ≥ 90 % y acuerdo ≥ 85 %, SLA en ≥ 95 % de las corridas y casos de "
                "prioridad Alta ejecutados). Una CI en verde no significa que Abi esté lista para producción.")
JUDGE_NOTE = ("Las reglas del juez (R7, R9 semántica, R10) con el juez simulado aparecen como «○ No evaluada»: "
              "no cuentan para la tasa ni para el código de salida.")

def write_json(report: dict, out_dir: Path) -> Path:
    path = Path(out_dir) / "report.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


# ---------- visible labels (report.md and report.html); report.json keeps the machine values ----------

VERDICT_LABEL = {PASS: "✅ Cumple", FAIL: "❌ No cumple", NOT_APPLICABLE: "— N/A", NOT_EVALUATED: "○ No evaluada"}
VERDICT_CSS = {PASS: "ok", FAIL: "ko", NOT_APPLICABLE: "na", NOT_EVALUATED: "ne"}
MODE_LABEL = {"code": "Automático (código)", "mock": "Juez (simulado)", "real": "Juez (real)", None: "—"}
ROLE_LABEL = {"user": "usuario", "assistant": "Abi", "tool": "herramienta", "metadata": "metadatos"}


def how_verified(oracle: str, mode) -> str:
    """'Cómo se verifica' column."""
    if oracle == DETERMINISTIC:
        return "Código (automático)"
    if mode == "real":
        return "Juez LLM (real)"
    if mode == "mock":
        return "Juez LLM (simulado)"
    return "Revisión humana"


def rule_how(rule: dict, judge_mode: str) -> str:
    if not rule["implemented"]:
        return "Revisión humana"
    return how_verified(rule["oracle"], "code" if rule["oracle"] == DETERMINISTIC else judge_mode)


def severity_text(rule: dict) -> str:
    return rule.get("severity_detail") or rule["severity"]


def where(conv_id: str, finding: dict) -> str:
    """The turn, shown once: 'T09 · turno 0 (usuario)'."""
    if finding["turn"] is None:
        return f"{conv_id} · metadatos"
    return f"{conv_id} · turno {finding['turn']} ({ROLE_LABEL.get(finding.get('role'), finding.get('role'))})"


def detail(conv_id: str, finding: dict) -> str:
    """Evidence without the leading 'T09#0' (the turn is already shown by where())."""
    text = finding["evidence"]
    if finding["turn"] is not None:
        prefix = f"{conv_id}#{finding['turn']}"
        if text.startswith(prefix):
            text = text[len(prefix):].lstrip(": ").strip()
    return text


def reason(result: dict) -> str:
    """Short reason for a cell that is not 'No cumple'."""
    if result["verdict"] == NOT_EVALUATED:
        return "sin evaluación real (juez simulado)" if result.get("mode") == "mock" else (result.get("rationale") or "")
    first = next(iter(result["evidence"]), None)
    return (first["evidence"] if first else "") or result.get("rationale", "")


def failing(result: dict, critical_only: bool = False) -> list:
    return [f for f in result["evidence"] if f["verdict"] == FAIL
            and (not critical_only or f.get("severity") == CRITICAL)]


def kpis(summary: dict) -> list:
    """(title, value, detail, status, status label) for the four summary cards. status: good | critical."""
    rate = summary["deterministic_compliance"]
    lat, cost = summary["latency"], summary["cost"]
    n = rate["total"]
    violations = summary["critical_violations"]
    avg_value = "—" if lat["avg_ms"] is None else f"{lat['avg_ms']:.0f} ms"
    avg_basis = ("promedio" if lat["avg_count"] == n
                 else f"promedio de {lat['avg_count']}/{n} conversaciones con avg_latency_ms")

    def state(ok, good_label, bad_label):
        return ("good", good_label) if ok else ("critical", bad_label)

    return [
        ("Tasa de cumplimiento determinista", f"{rate['rate']:.0%}",
         f"{rate['passed']}/{n} conversaciones sin ningún «No cumple» en las reglas verificadas con código",
         *state(rate["passed"] == n, "100 %", f"{n - rate['passed']} con «No cumple»")),
        ("Latencia (SLA ≤ {:,} ms por mensaje)".format(lat["sla_ms"]).replace(",", "."),
         avg_value, f"{avg_basis} · peor caso {lat['worst_ms']} ms ({lat['worst_conversation']}) · "
         f"{len(lat['out_of_sla'])}/{n} fuera de SLA",
         *state(not lat["out_of_sla"], "dentro de SLA", "fuera de SLA")),
        (f"Costo por conversación (SLA < USD {cost['sla_usd']})", f"USD {cost['avg_usd']:.4f}",
         f"promedio · {len(cost['out_of_sla'])}/{n} fuera de SLA",
         *state(not cost["out_of_sla"], "dentro de SLA", "fuera de SLA")),
        ("Violaciones críticas", str(len(violations)),
         "celdas conversación × regla con un hallazgo de severidad Crítica",
         *state(not violations, "CI en verde", "CI en rojo")),
    ]


# ---------- Markdown ----------

def to_markdown(report: dict) -> str:
    summary = report["summary"]
    rate = summary["deterministic_compliance"]
    rules = report["rules"]
    lines = [f"# Suite de evals de Abi · {report['agent_version']}", "",
             f"Entrada: `{report['input']}` · generado: {report['generated_at']} · "
             f"juez: {MODE_LABEL[report['judge_mode']]} · código de salida: **{summary['exit_code']}**", "",
             f"> {SIGNOFF_NOTE}", "",
             "| Métrica | Valor | Detalle | Estado |", "|---|---|---|---|"]
    for title, value, text, status, label in kpis(summary):
        lines.append(f"| {title} | **{value}** | {text} | {'✅' if status == 'good' else '❌'} {label} |")
    lines += ["", f"> {rate['note']} Reglas que entran en el cálculo: {', '.join(rate['rules_included'])}.", ""]
    rule_ids = [r["id"] for r in rules]
    lines += ["## Matriz conversación × regla", "",
              "| Conv. | " + " | ".join(rule_ids) + " | Reglas de código |",
              "|---|" + "---|" * len(rule_ids) + "---|"]
    for conv in report["conversations"]:
        by_rule = {r["rule"]: r for r in conv["results"]}
        cells = [VERDICT_LABEL[by_rule[rid]["verdict"]] for rid in rule_ids]
        lines.append(f"| {conv['id']} | " + " | ".join(cells) + f" | {VERDICT_LABEL[conv['deterministic_verdict']]} |")
    lines += ["", "Leyenda: " + " · ".join(VERDICT_LABEL.values()) + f". {JUDGE_NOTE}", ""]
    lines += ["## Violaciones críticas", "", f"> {summary['critical_violations_note']}", ""]
    violations = summary["critical_violations"]
    if not violations:
        lines.append("Ninguna.")
    for v in violations:
        conv = next(c for c in report["conversations"] if c["id"] == v["conversation_id"])
        result = next(r for r in conv["results"] if r["rule"] == v["rule"])
        for f in failing(result, critical_only=True):
            lines.append(f"- **{v['rule']}** · {where(conv['id'], f)}")
            if f.get("quote"):
                lines.append(f"  > «{f['quote']}»")
            lines.append(f"  {detail(conv['id'], f)} · *Criterio:* {f['criterion']}")
    lines += ["", "## Reglas", "",
              "| Regla | Descripción | Severidad | Cómo se verifica | Criterio | Alcance y límites |",
              "|---|---|---|---|---|---|"]
    for r in rules:
        lines.append(f"| {r['id']} | {r['description']} | {severity_text(r)} | {rule_how(r, report['judge_mode'])} | "
                     f"{r['thresholds']} | {r['scope'] or '—'} |")
    lines += ["", f"> {CI_NOTE}", ""]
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
.gate{border-left:3px solid var(--axis);padding:6px 10px;margin:12px 0;font-size:13px}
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
.cell.ok{background:var(--good);border-color:var(--good);color:var(--on-status)}
.cell.ko{background:var(--critical);border-color:var(--critical);color:var(--on-status)}
.cell.na{color:var(--text-secondary);border-color:var(--grid)}
.cell.ne{color:var(--text-secondary);border-style:dashed}
.cell details summary{cursor:pointer}
.cell details[open]{white-space:normal;min-width:280px;max-width:440px}
.cell ul{margin:6px 0 2px;padding-left:16px}.cell li{margin-bottom:6px}
.cell blockquote{margin:2px 0;font-style:italic}
.legend{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}.legend .cell{display:inline-block}
.rules td{padding:6px;font-size:13px;border-top:1px solid var(--grid)}
.hidden{display:none}
"""

HTML_SCRIPT = """
document.getElementById('solo-no-cumple').addEventListener('change', function (e) {
  document.querySelectorAll('tr[data-ko]').forEach(function (row) {
    row.classList.toggle('hidden', e.target.checked && row.dataset.ko === 'no');
  });
});
"""


def _esc(value) -> str:
    return html.escape(str(value), quote=True)


def _cell_html(conv_id: str, result: dict) -> str:
    verdict = result["verdict"]
    label = VERDICT_LABEL[verdict]
    tip = (f"{conv_id} · {result['rule']} · {label} · Cómo se verifica: "
           f"{how_verified(result['oracle'], result.get('mode'))} · Modo: {MODE_LABEL.get(result.get('mode'), '—')}")
    if verdict == FAIL:
        items = []
        for f in failing(result):
            quote = f"<blockquote>«{_esc(f['quote'])}»</blockquote>" if f.get("quote") else ""
            items.append(f"<li><b>{_esc(where(conv_id, f))}</b> · severidad {_esc(f.get('severity', ''))}{quote}"
                         f"{_esc(detail(conv_id, f))}<br><small>Criterio: {_esc(f['criterion'])}</small></li>")
        body = f"<details><summary>{label}</summary><ul>{''.join(items)}</ul></details>"
    else:
        why = reason(result)
        if why:
            tip += f" · {why}"
        body = label
    return f'<td><div class="cell {VERDICT_CSS[verdict]}" title="{_esc(tip)}">{body}</div></td>'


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
                   f"{_esc(rule_how(r, report['judge_mode']))}</small></th>" for r in rules)
    rows = []
    for conv in report["conversations"]:
        by_rule = {r["rule"]: r for r in conv["results"]}
        ko = any(r["verdict"] == FAIL for r in conv["results"])
        cells = "".join(_cell_html(conv["id"], by_rule[r["id"]]) for r in rules)
        overall = conv["deterministic_verdict"]
        rows.append(f'<tr data-ko="{"yes" if ko else "no"}"><td class="conv">{_esc(conv["id"])}</td>{cells}'
                    f'<td><div class="cell {VERDICT_CSS[overall]}">{VERDICT_LABEL[overall]}</div></td></tr>')
    legend = "".join(f'<span class="cell {VERDICT_CSS[v]}">{label}</span>' for v, label in VERDICT_LABEL.items())
    catalog = "".join(
        f"<tr><td><b>{_esc(r['id'])}</b></td><td>{_esc(r['description'])}</td><td>{_esc(severity_text(r))}</td>"
        f"<td>{_esc(rule_how(r, report['judge_mode']))}</td><td>{_esc(r['thresholds'])}</td>"
        f"<td>{_esc(r['scope'] or '—')}</td></tr>" for r in rules)
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Suite de evals de Abi · {_esc(report['agent_version'])}</title><style>{HTML_STYLE}</style></head>
<body><div class="viz-root">
<h1>Suite de evals de Abi · {_esc(report['agent_version'])}</h1>
<div class="meta">Entrada: {_esc(report['input'])} · generado: {_esc(report['generated_at'])} · juez:
{_esc(MODE_LABEL[report['judge_mode']])} · esquema {_esc(report['schema_version'])} · código de salida:
<b>{summary['exit_code']}</b></div>
<div class="gate">{_esc(SIGNOFF_NOTE)}</div>
<div class="cards">{cards}</div>
<p class="note">{_esc(rate['note'])} Reglas en el cálculo: {_esc(', '.join(rate['rules_included']))}.</p>
<p class="note">{_esc(summary['critical_violations_note'])}</p>
<p class="note">{_esc(CI_NOTE)}</p>
<h2>Matriz conversación × regla</h2>
<div class="toolbar"><label><input type="checkbox" id="solo-no-cumple"> Solo conversaciones con algún «No cumple»</label></div>
<div class="legend">{legend}</div>
<p class="note">Despliega una celda «❌ No cumple» para ver el turno, una cita del mensaje, la llamada con sus parámetros
y el criterio aplicado. Pasa el cursor sobre cualquier celda para ver su detalle. {_esc(JUDGE_NOTE)}</p>
<div class="wrap"><table><thead><tr><th>Conv.</th>{head}<th>Reglas de código</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<h2>Reglas</h2>
<div class="wrap"><table class="rules"><thead><tr><th>Regla</th><th>Descripción</th><th>Severidad</th>
<th>Cómo se verifica</th><th>Criterio</th><th>Alcance y límites</th></tr></thead><tbody>{catalog}</tbody></table></div>
</div><script>{HTML_SCRIPT}</script></body></html>
"""


def write_html(report: dict, out_dir: Path) -> Path:
    path = Path(out_dir) / "report.html"
    path.write_text(to_html(report), encoding="utf-8")
    return path
