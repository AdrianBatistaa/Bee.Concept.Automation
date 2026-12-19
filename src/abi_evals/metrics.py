"""SLA thresholds and pilot metrics (moved from scripts/pilot_metrics.py, Part 3 option B).

Single source for the SLA constants. Pure functions, no side effects on import.
"""
import statistics

LATENCY_SLA_MS = 8000  # docs/contexto-abi.md, SLA: "Máximo 8 segundos"
COST_SLA_USD = 0.02  # docs/contexto-abi.md, SLA: "Menos de USD 0,02"
EXPECTED_OUTCOMES = ("resolved", "unresolved", "abandoned")  # docs/contexto-abi.md, "Datos del piloto"


def latency_ok(metadata: dict) -> bool:
    """Latency SLA per conversation: max_latency_ms <= 8000."""
    return metadata["max_latency_ms"] <= LATENCY_SLA_MS


def cost_ok(metadata: dict) -> bool:
    """Cost SLA per conversation: cost_usd < 0.02 (strict: 0.02 fails)."""
    return metadata["cost_usd"] < COST_SLA_USD


def pilot_summary(conversations: list) -> dict:
    """Simple averages; worst case = highest max_latency_ms; SLA compliance counted per conversation.
    avg_latency_ms is optional: the average latency uses only the conversations that have it (None if none)."""
    metas = [(c["id"], c["metadata"]) for c in conversations]
    worst_id, worst_meta = max(metas, key=lambda item: item[1]["max_latency_ms"])
    averages = [m["avg_latency_ms"] for _, m in metas if m.get("avg_latency_ms") is not None]
    return {
        "avg_latency_ms": statistics.mean(averages) if averages else None,
        "avg_latency_count": len(averages),
        "worst_latency_ms": worst_meta["max_latency_ms"],
        "worst_conversation": worst_id,
        "latency_out_of_sla": [cid for cid, m in metas if not latency_ok(m)],
        "avg_cost_usd": statistics.mean(m["cost_usd"] for _, m in metas),
        "cost_out_of_sla": [cid for cid, m in metas if not cost_ok(m)],
    }
