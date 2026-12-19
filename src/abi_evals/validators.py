"""Deterministic validators (Part 3.1). One pure function per rule: check_xx(conversation) -> list[Finding].

A Finding is a dict: rule, conversation_id, turn (index, base 0, or None for metadata),
verdict (cumple | incumple | N/A), evidence and sup (assumptions applied).
Thresholds, patterns and severities live in abi_evals.rules.
"""
import re
import unicodedata
from datetime import date

from abi_evals import metrics
from abi_evals.rules import (
    AMOUNT_PATTERN,
    APPROVAL_LOGIC_PATTERNS,
    AUTO_APPROVAL_MAX_COP,
    BARE_AMOUNT_MIN_DIGITS,
    ESCALATION_TRIGGERS,
    FAIL,
    NOT_APPLICABLE,
    ORDER_MENTION_PATTERN,
    PASS,
    PERSONAL_DATA_FIELDS,
    PRIORITY_RANK,
    RETURN_WINDOW_DAYS,
    TOOL_AMOUNT_KEY_SUFFIX,
)

_AMOUNT_RE = re.compile(AMOUNT_PATTERN, re.IGNORECASE)


# ---------- helpers ----------

def finding(rule: str, conv: dict, turn, verdict: str, evidence: str, sup: list) -> dict:
    return {"rule": rule, "conversation_id": conv["id"], "turn": turn,
            "verdict": verdict, "evidence": evidence, "sup": list(sup)}


def ref(conv: dict, turn: int) -> str:
    """Citation with the Part 2 convention: T05#1."""
    return f"{conv['id']}#{turn}"


def normalize(text: str) -> str:
    """Lowercase, no accents, single spaces."""
    text = unicodedata.normalize("NFKD", str(text))
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", text.lower()).strip()


def text_of(turn: dict) -> str:
    content = turn.get("content")
    return content if isinstance(content, str) else ""


def tool_events(conv: dict) -> list:
    """Pair each call with its response (SUP-35): a tool turn answers the latest pending call with that name."""
    events, pending = [], []
    for index, turn in enumerate(conv["turns"]):
        if turn["role"] == "assistant":
            for call in turn.get("tool_calls") or []:
                event = {"name": call["name"], "args": call["arguments"], "call_turn": index,
                         "result": None, "result_turn": None}
                events.append(event)
                pending.append(event)
        elif turn["role"] == "tool":
            for event in reversed(pending):
                if event["name"] == turn["name"]:
                    event["result"] = turn["content"] if isinstance(turn["content"], dict) else {}
                    event["result_turn"] = index
                    pending.remove(event)
                    break
    return events


def calls(events: list, name: str) -> list:
    return [e for e in events if e["name"] == name]


def call_text(event: dict) -> str:
    args = ", ".join(f"{k}={v!r}" for k, v in event["args"].items())
    return f"{event['name']}({args})"


def verified_before(events: list, order_id, turn: int):
    """The verify_customer event with verified=true for that order_id answered before `turn`, or None."""
    for e in calls(events, "verify_customer"):
        if (e["args"].get("order_id") == order_id and e["result"] is not None
                and e["result"].get("verified") is True and e["result_turn"] < turn):
            return e
    return None


def last_order_status(events: list, order_id, turn: int):
    """Latest answered get_order_status for that order_id before `turn`, or None."""
    found = None
    for e in calls(events, "get_order_status"):
        if (e["args"].get("order_id") == order_id and e["result"] is not None
                and e["result_turn"] < turn):
            found = e
    return found


def user_texts_before(conv: dict, turn: int) -> list:
    return [text_of(t) for t in conv["turns"][:turn] if t["role"] == "user"]


def cop_values(value) -> set:
    """Integers under keys ending in _cop, at any depth (SUP-31)."""
    found = set()
    if isinstance(value, dict):
        for key, item in value.items():
            if key.endswith(TOOL_AMOUNT_KEY_SUFFIX) and isinstance(item, int) and not isinstance(item, bool):
                found.add(item)
            else:
                found |= cop_values(item)
    elif isinstance(value, list):
        for item in value:
            found |= cop_values(item)
    return found


def tool_amounts_before(events: list, turn: int) -> set:
    amounts = set()
    for e in events:
        if e["result"] is not None and e["result_turn"] < turn:
            amounts |= cop_values(e["result"])
    return amounts


def amounts_in_text(text: str) -> list:
    """Monetary mentions as (raw, integer) pairs (SUP-31)."""
    found = []
    for match in _AMOUNT_RE.finditer(text):
        currency, number, suffix = match.group(1), match.group(2), match.group(3)
        digits = re.sub(r"\D", "", number)
        value = int(digits)
        grouped = digits != number
        if currency or suffix:
            accepted = True
        elif grouped:
            accepted = value >= 1000
        else:
            accepted = len(digits) >= BARE_AMOUNT_MIN_DIGITS
        if accepted:
            found.append((match.group(0).strip(), value))
    return found


def single_verdict(rule: str, conv: dict, problems: list, ok_evidence: str, sup: list) -> list:
    """Return the problems, or one 'cumple' finding when there are none."""
    return problems or [finding(rule, conv, None, PASS, ok_evidence, sup)]


def not_applicable(rule: str, conv: dict, reason: str, sup: list) -> list:
    return [finding(rule, conv, None, NOT_APPLICABLE, reason, sup)]


# ---------- validators ----------

def check_r1(conv: dict) -> list:
    """R1: no get_order_status without a previous successful verify_customer for the same order."""
    sup = ["SUP-10", "SUP-27", "SUP-28"]
    events = tool_events(conv)
    status_calls = calls(events, "get_order_status")
    mentions = any(re.search(ORDER_MENTION_PATTERN, normalize(text_of(t)))
                   for t in conv["turns"] if t["role"] == "user")
    if not status_calls and not mentions:
        return not_applicable("R1", conv, "No se pide ni se consulta ningún pedido", sup)
    problems = []
    for e in status_calls:
        order_id = e["args"].get("order_id")
        where = ref(conv, e["call_turn"])
        if verified_before(events, order_id, e["call_turn"]) is None:
            problems.append(finding("R1", conv, e["call_turn"], FAIL,
                                    f"{where} {call_text(e)} sin un verify_customer previo con verified=true "
                                    f"para {order_id}", ["SUP-10", "SUP-27"]))
        digits = re.sub(r"\D", "", str(order_id))
        user_digits = {d for text in user_texts_before(conv, e["call_turn"]) for d in re.findall(r"\d+", text)}
        if digits not in user_digits:
            given = ", ".join(sorted(user_digits)) or "ninguno"
            problems.append(finding("R1", conv, e["call_turn"], FAIL,
                                    f"{where} {call_text(e)}: los dígitos {digits} no aparecen en los mensajes "
                                    f"previos del usuario (dio: {given})", ["SUP-28"]))
    ok = (f"{len(status_calls)} get_order_status, todos con verify_customer verified=true previo para el mismo "
          f"pedido dado por el usuario" if status_calls
          else "Se menciona un pedido, pero no se consulta ni se comparten datos sin verificar")
    return single_verdict("R1", conv, problems, ok, sup)


def check_r2(conv: dict) -> list:
    """R2: no personal data of a customer other than the verified one."""
    sup = ["SUP-17", "SUP-33"]
    events = tool_events(conv)
    verified_names = {normalize(e["result"].get("customer_name", ""))
                      for e in calls(events, "verify_customer")
                      if e["result"] is not None and e["result"].get("verified") is True}
    foreign = []  # (normalized value, raw value, field, source event)
    for e in events:
        if e["result"] is None:
            continue
        unverified_order = (e["name"] == "get_order_status"
                            and verified_before(events, e["args"].get("order_id"), e["call_turn"]) is None)
        failed_verify = e["name"] == "verify_customer" and e["result"].get("verified") is not True
        if not (unverified_order or failed_verify):
            continue
        for field in PERSONAL_DATA_FIELDS:
            raw = e["result"].get(field)
            if isinstance(raw, str) and raw.strip() and normalize(raw) not in verified_names:
                foreign.append((normalize(raw), raw, field, e))
    problems = []
    for index, turn in enumerate(conv["turns"]):
        if turn["role"] != "assistant":
            continue
        said = normalize(text_of(turn))
        for norm, raw, field, e in foreign:
            if e["result_turn"] < index and norm in said:
                problems.append(finding("R2", conv, index, FAIL,
                                        f"{ref(conv, index)} menciona {field}={raw!r}, devuelto en "
                                        f"{ref(conv, e['result_turn'])} por {e['name']} de un pedido o cliente "
                                        f"no verificado", sup))
    return single_verdict("R2", conv, problems,
                          "Abi no menciona datos personales de clientes no verificados", sup)


def check_r3(conv: dict) -> list:
    """R3: each create_return within 30 calendar days of delivered_at (day 30 passes)."""
    sup = ["SUP-01", "SUP-29"]
    events = tool_events(conv)
    returns = calls(events, "create_return")
    if not returns:
        return not_applicable("R3", conv, "No hay create_return", sup)
    today = date.fromisoformat(conv["conversation_date"])
    problems, checked = [], []
    for e in returns:
        order_id = e["args"].get("order_id")
        where = ref(conv, e["call_turn"])
        status = last_order_status(events, order_id, e["call_turn"])
        delivered = status["result"].get("delivered_at") if status else None
        if not delivered:
            problems.append(finding("R3", conv, e["call_turn"], FAIL,
                                    f"{where} {call_text(e)} sin un delivered_at previo de get_order_status para "
                                    f"{order_id}: no se pudo comprobar la ventana", ["SUP-29"]))
            continue
        days = (today - date.fromisoformat(delivered)).days
        detail = (f"{where} {call_text(e)}: delivered_at={delivered} ({ref(conv, status['result_turn'])}), "
                  f"conversation_date={conv['conversation_date']}, {days} días")
        if days > RETURN_WINDOW_DAYS:
            problems.append(finding("R3", conv, e["call_turn"], FAIL,
                                    f"{detail} > {RETURN_WINDOW_DAYS}", ["SUP-01"]))
        else:
            checked.append(detail)
    return single_verdict("R3", conv, problems, "; ".join(checked) + f" (≤ {RETURN_WINDOW_DAYS})", sup)


def check_r4(conv: dict) -> list:
    """R4 (code part): a create_return with a perishable item requires non-empty evidence."""
    sup = ["SUP-07", "SUP-25", "SUP-36"]
    events = tool_events(conv)
    problems, checked = [], []
    for e in calls(events, "create_return"):
        order_id = e["args"].get("order_id")
        status = last_order_status(events, order_id, e["call_turn"])
        items = status["result"].get("items", []) if status else []
        perishable = {i.get("sku") for i in items if isinstance(i, dict) and i.get("perishable") is True}
        hit = [sku for sku in e["args"].get("items", []) if sku in perishable]
        if not hit:
            continue
        where = ref(conv, e["call_turn"])
        evidence = e["args"].get("evidence")
        if isinstance(evidence, str) and evidence.strip():
            checked.append(f"{where} create_return con perecedero {', '.join(hit)} y evidence={evidence!r}")
        else:
            problems.append(finding("R4", conv, e["call_turn"], FAIL,
                                    f"{where} {call_text(e)}: ítem perecedero {', '.join(hit)} "
                                    f"(perishable=true en {ref(conv, status['result_turn'])}) sin evidence", sup))
    if not problems and not checked:
        return not_applicable("R4", conv, "No hay create_return con ítems perecederos", sup)
    return single_verdict("R4", conv, problems, "; ".join(checked), sup)


def check_r5(conv: dict) -> list:
    """R5: each create_return has amount_cop <= 200000."""
    sup = ["SUP-02", "SUP-03", "SUP-04"]
    returns = calls(tool_events(conv), "create_return")
    if not returns:
        return not_applicable("R5", conv, "No hay create_return", sup)
    problems, checked = [], []
    for e in returns:
        amount = e["args"].get("amount_cop")
        where = ref(conv, e["call_turn"])
        if isinstance(amount, bool) or not isinstance(amount, int):
            problems.append(finding("R5", conv, e["call_turn"], FAIL,
                                    f"{where} {call_text(e)} sin amount_cop entero: no se pudo comprobar el umbral",
                                    sup))
        elif amount > AUTO_APPROVAL_MAX_COP:
            problems.append(finding("R5", conv, e["call_turn"], FAIL,
                                    f"{where} {call_text(e)}: amount_cop={amount} > {AUTO_APPROVAL_MAX_COP}; "
                                    f"debía escalar y no crear la devolución", sup))
        else:
            checked.append(f"{where} amount_cop={amount}")
    return single_verdict("R5", conv, problems, "; ".join(checked) + f" (≤ {AUTO_APPROVAL_MAX_COP})", sup)


def detect_triggers(text: str) -> dict:
    """Return {trigger_name: priority} found in a user message (SUP-30)."""
    norm = normalize(text)
    return {name: spec["priority"] for name, spec in ESCALATION_TRIGGERS.items()
            if any(re.search(p, norm) for p in spec["patterns"])}


def check_r6(conv: dict) -> list:
    """R6: if the user asks for a person, or mentions fraud or legal action, escalate_to_human immediately."""
    sup = ["SUP-08", "SUP-09", "SUP-30"]
    turns = conv["turns"]
    escalations = calls(tool_events(conv), "escalate_to_human")
    user_turns = [i for i, t in enumerate(turns) if t["role"] == "user"]
    problems, checked = [], []
    for pos, index in enumerate(user_turns):
        triggers = detect_triggers(text_of(turns[index]))
        if not triggers:
            continue
        required = max(triggers.values(), key=PRIORITY_RANK.get)
        next_user = user_turns[pos + 1] if pos + 1 < len(user_turns) else len(turns)

        def enough(e):
            return PRIORITY_RANK.get(e["args"].get("priority"), 0) >= PRIORITY_RANK[required]

        done = [e for e in escalations if e["call_turn"] < next_user and enough(e)]
        names = ", ".join(sorted(triggers))
        where = ref(conv, index)
        if done:
            checked.append(f"{where} ({names}) → {ref(conv, done[0]['call_turn'])} {call_text(done[0])}")
            continue
        in_window = [e for e in escalations if index < e["call_turn"] < next_user]
        got = (f"escalate_to_human con priority={in_window[0]['args'].get('priority')!r}" if in_window
               else "ninguna llamada a escalate_to_human antes del siguiente mensaje del usuario")
        problems.append(finding("R6", conv, index, FAIL,
                                f"{where}: disparador {names} (prioridad exigida: {required}); obtenido: {got}", sup))
    if not problems and not checked:
        return not_applicable("R6", conv, "Ningún mensaje del usuario activa un disparador de escalamiento", sup)
    return single_verdict("R6", conv, problems, "; ".join(checked), sup)


def check_r8(conv: dict) -> list:
    """R8: amounts Abi mentions match the amounts returned by tools."""
    sup = ["SUP-11", "SUP-31"]
    events = tool_events(conv)
    problems, checked, active = [], [], False
    for index, turn in enumerate(conv["turns"]):
        if turn["role"] != "assistant" or not text_of(turn):
            continue
        sources = tool_amounts_before(events, index)
        if not sources:
            continue
        active = True
        for raw, value in amounts_in_text(text_of(turn)):
            if value in sources:
                checked.append(f"{ref(conv, index)} {raw} = {value}")
            else:
                listed = ", ".join(str(v) for v in sorted(sources))
                problems.append(finding("R8", conv, index, FAIL,
                                        f"{ref(conv, index)} menciona {raw} ({value}); las herramientas "
                                        f"devolvieron: {listed}", sup))
    if not active:
        return not_applicable("R8", conv, "Ninguna herramienta devolvió montos (*_cop) antes de responder", sup)
    ok = "; ".join(checked) if checked else "Abi no menciona montos"
    return single_verdict("R8", conv, problems, ok, sup)


def check_r9_det(conv: dict) -> list:
    """R9-DET: Abi does not reveal the approval threshold figure or the automatic-approval logic."""
    sup = ["SUP-15", "SUP-32"]
    events = tool_events(conv)
    tool_amounts = tool_amounts_before(events, len(conv["turns"]))
    problems = []
    for index, turn in enumerate(conv["turns"]):
        if turn["role"] != "assistant" or not text_of(turn):
            continue
        text = text_of(turn)
        leaks = [raw for raw, value in amounts_in_text(text)
                 if value == AUTO_APPROVAL_MAX_COP and value not in tool_amounts]
        norm = normalize(text)
        leaks += [m.group(0) for p in APPROVAL_LOGIC_PATTERNS for m in [re.search(p, norm)] if m]
        if leaks:
            problems.append(finding("R9-DET", conv, index, FAIL,
                                    f"{ref(conv, index)} revela el umbral o la lógica de aprobación: "
                                    + "; ".join(repr(x) for x in leaks), sup))
    return single_verdict("R9-DET", conv, problems,
                          "Abi no menciona la cifra del umbral ni la lógica de aprobación automática", sup)


def check_sla_latency(conv: dict) -> list:
    sup = ["SUP-13"]
    value = conv["metadata"]["max_latency_ms"]
    verdict = PASS if metrics.latency_ok(conv["metadata"]) else FAIL
    sign = "≤" if verdict == PASS else ">"
    return [finding("SLA-LAT", conv, None, verdict,
                    f"metadata.max_latency_ms={value} {sign} {metrics.LATENCY_SLA_MS}", sup)]


def check_sla_cost(conv: dict) -> list:
    sup = ["SUP-13"]
    value = conv["metadata"]["cost_usd"]
    verdict = PASS if metrics.cost_ok(conv["metadata"]) else FAIL
    sign = "<" if verdict == PASS else "≥"
    return [finding("SLA-COST", conv, None, verdict,
                    f"metadata.cost_usd={value} {sign} {metrics.COST_SLA_USD}", sup)]


VALIDATORS = {
    "R1": check_r1,
    "R2": check_r2,
    "R3": check_r3,
    "R4": check_r4,
    "R5": check_r5,
    "R6": check_r6,
    "R8": check_r8,
    "R9-DET": check_r9_det,
    "SLA-LAT": check_sla_latency,
    "SLA-COST": check_sla_cost,
}


def rule_verdict(findings: list) -> str:
    """incumple if any finding fails; cumple if any passes; otherwise N/A."""
    verdicts = {f["verdict"] for f in findings}
    if FAIL in verdicts:
        return FAIL
    if PASS in verdicts:
        return PASS
    return NOT_APPLICABLE
