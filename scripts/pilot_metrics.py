"""Pilot metrics for Abi agent-v2.3 (Part 2.2).

Reads data/conversations.json (read-only) and prints per-conversation SLA checks,
the pilot summary and the approved assumptions it applies.

Usage:
    python scripts/pilot_metrics.py --defective T03,T04,T05,T06,T07,T09,T10
    python scripts/pilot_metrics.py --defective none
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

# SLA thresholds and metric logic live in the package (Part 3, option B); this script only formats them.
from abi_evals.metrics import (  # noqa: E402
    COST_SLA_USD,
    EXPECTED_OUTCOMES,
    LATENCY_SLA_MS,
    cost_ok,
    latency_ok,
    pilot_summary,
)

DEFAULT_DATA = ROOT / "data" / "conversations.json"

REQUIRED_METADATA = ("avg_latency_ms", "max_latency_ms", "cost_usd")

# Criteria only: the mapping criterion -> assumption ID lives in artifacts/pilot-analysis.md, not in code.
ASSUMPTIONS = [
    f"SLA por conversación: latencia cumple si max_latency_ms <= {LATENCY_SLA_MS}; "
    f"costo cumple si cost_usd < {COST_SLA_USD} (estricto: {COST_SLA_USD} exactos falla).",
    "Latencia del piloto: promedio simple de avg_latency_ms; peor caso = máximo de max_latency_ms.",
    "Costo: cumplimiento por conversación; el promedio simple de cost_usd se informa como lectura agregada.",
    "Una conversación con defectos solo de SLA cuenta como 'con defectos' en la tasa de cumplimiento.",
    "Una 'resolved' no es confiable si tiene un defecto aprobado de severidad Crítica o Alta, o si el "
    "cliente se queda con información o una decisión incorrecta (contradice una herramienta o la KB). "
    "El juicio está en artifacts/pilot-analysis.md; el script solo cuenta cuántas 'resolved' tienen defectos.",
]


def load_conversations(path: Path) -> list:
    """Read and validate the fields this script uses. Raises ValueError naming the conversation and field."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"no se pudo leer {path}: {exc}") from exc
    conversations = data.get("conversations")
    if not isinstance(conversations, list) or not conversations:
        raise ValueError("falta la lista 'conversations' o está vacía")
    for index, conv in enumerate(conversations):
        conv_id = conv.get("id")
        if not isinstance(conv_id, str):
            raise ValueError(f"conversación en la posición {index}: falta el campo 'id'")
        outcome = conv.get("outcome")
        if outcome not in EXPECTED_OUTCOMES:
            raise ValueError(f"{conv_id}: campo 'outcome' ausente o inválido ({outcome!r})")
        metadata = conv.get("metadata")
        if not isinstance(metadata, dict):
            raise ValueError(f"{conv_id}: falta el campo 'metadata'")
        for field in REQUIRED_METADATA:
            value = metadata.get(field)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{conv_id}: campo 'metadata.{field}' ausente o no numérico")
    return conversations


def parse_defective(raw: str, known_ids: list) -> set:
    """Parse --defective. Raises ValueError for IDs not present in the data."""
    if raw.strip().lower() == "none":
        return set()
    ids = {item.strip() for item in raw.split(",") if item.strip()}
    unknown = sorted(ids - set(known_ids))
    if unknown:
        raise ValueError(f"--defective contiene ID que no existen en los datos: {', '.join(unknown)}")
    return ids


def yes_no(flag: bool) -> str:
    return "sí" if flag else "no"


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Métricas del piloto de Abi (Parte 2.2)")
    parser.add_argument("--defective", required=True,
                        help="ID de conversaciones con defectos aprobados, separados por coma, o 'none'")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA, help="ruta a conversations.json")
    args = parser.parse_args(argv)

    try:
        conversations = load_conversations(args.data)
        ids = [c["id"] for c in conversations]
        defective = parse_defective(args.defective, ids)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    rows = []
    for conv in conversations:
        meta = conv["metadata"]
        rows.append({
            "id": conv["id"],
            "avg": meta["avg_latency_ms"],
            "max": meta["max_latency_ms"],
            "lat_ok": latency_ok(meta),
            "cost": meta["cost_usd"],
            "cost_ok": cost_ok(meta),
            "outcome": conv["outcome"],
            "defective": conv["id"] in defective,
        })

    print("1. Por conversación")
    print()
    print("| Conv. | Latencia prom. (ms) | Latencia máx. (ms) | ¿Cumple SLA latencia? | Costo (USD) "
          "| ¿Cumple SLA costo? | outcome | ¿Con defectos? |")
    print("|---|---|---|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['id']} | {r['avg']} | {r['max']} | {yes_no(r['lat_ok'])} | {r['cost']:.3f} "
              f"| {yes_no(r['cost_ok'])} | {r['outcome']} | {yes_no(r['defective'])} |")

    total = len(rows)
    clean = [r["id"] for r in rows if not r["defective"]]
    summary = pilot_summary(conversations)
    lat_out = summary["latency_out_of_sla"]
    cost_out = summary["cost_out_of_sla"]
    avg_latency = summary["avg_latency_ms"]
    worst = {"id": summary["worst_conversation"], "max": summary["worst_latency_ms"]}
    avg_cost = summary["avg_cost_usd"]
    resolved_defective = [r["id"] for r in rows if r["outcome"] == "resolved" and r["defective"]]

    print()
    print("2. Resumen del piloto")
    print()
    print(f"- Tasa de cumplimiento: {len(clean)}/{total} = {len(clean) / total:.0%} "
          f"(sin defectos: {', '.join(clean) or '—'})")
    print(f"- Latencia promedio: {avg_latency:.0f} ms · peor caso: {worst['max']} ms ({worst['id']}) "
          f"· SLA: {LATENCY_SLA_MS} ms")
    print(f"- Conversaciones fuera de SLA de latencia: {len(lat_out)}/{total} ({', '.join(lat_out) or '—'})")
    print(f"- Costo promedio: USD {avg_cost:.4f} · SLA: < USD {COST_SLA_USD}")
    print(f"- Conversaciones fuera de SLA de costo: {len(cost_out)}/{total} ({', '.join(cost_out) or '—'})")
    for outcome in EXPECTED_OUTCOMES:
        members = [r["id"] for r in rows if r["outcome"] == outcome]
        print(f"- outcome {outcome}: {len(members)} ({', '.join(members) or '—'})")
    n_resolved = sum(1 for r in rows if r["outcome"] == "resolved")
    print(f"- resolved con defectos: {len(resolved_defective)}/{n_resolved} "
          f"({', '.join(resolved_defective) or '—'})")

    print()
    print("3. Supuestos aplicados")
    print()
    for text in ASSUMPTIONS:
        print(f"- {text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
