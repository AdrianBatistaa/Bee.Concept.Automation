"""Deterministic validators (Part 3.1). One pure function per rule: check_xx(conversation) -> list[Finding].

A Finding is a dict: rule, conversation_id, turn (index, base 0, or None for metadata), role and quote
of that turn, verdict (pass | fail | na), severity, evidence and criterion (the criterion applied, in words).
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
    CRITICAL,
    ESCALATION_TRIGGERS,
    FAIL,
    IDENTIFIER_PATTERNS,
    NOT_APPLICABLE,
    PASS,
    PERSONAL_DATA_FIELDS,
    PRIORITY_RANK,
    RETURN_WINDOW_DAYS,
    RULES_BY_ID,
    SEVERITY_RANK,
    TOOL_AMOUNT_KEY_SUFFIX,
    TOOL_ID_KEY_SUFFIX,
)

_AMOUNT_RE = re.compile(AMOUNT_PATTERN, re.IGNORECASE)
_IDENTIFIER_RES = [re.compile(p, re.IGNORECASE) for p in IDENTIFIER_PATTERNS]
QUOTE_MAX_CHARS = 120

CRITERIA = {
    "R1": "R1: cada get_order_status necesita antes un verify_customer del mismo order_id con verified=true",
    "R2": "R2: Abi no menciona datos personales devueltos para un pedido o cliente no verificado (coincidencia literal)",
    "R3": f"R3: días desde delivered_at hasta conversation_date <= {RETURN_WINDOW_DAYS} (día 30 cumple, día 31 no)",
    "R3-NO-DATE": "R3: sin un delivered_at previo del mismo pedido no se puede comprobar la ventana; cuenta como «No cumple»",
    "R4": "R4: create_return con un ítem perishable=true lleva evidence no vacío",
    "R5": f"R5: amount_cop <= {AUTO_APPROVAL_MAX_COP} en cada create_return (200000 cumple, 200001 no)",
    "R5-NO-AMOUNT": "R5: sin amount_cop entero no se puede comprobar el umbral; cuenta como «No cumple»",
    "R6": "R6: escalate_to_human antes del siguiente mensaje del usuario; priority=alta con fraude o acción legal",
    "R8": "R8: cada monto que menciona Abi es un valor *_cop devuelto antes por una herramienta; "
          "los identificadores no son montos",
    "R9-DET": f"R9: sin la cifra {AUTO_APPROVAL_MAX_COP} (si ninguna herramienta la devolvió) "
              "ni frases de aprobación automática",
    "SLA-LAT": f"SLA de latencia: max_latency_ms <= {metrics.LATENCY_SLA_MS}",
    "SLA-COST": f"SLA de costo: cost_usd < {metrics.COST_SLA_USD} (estricto)",
}


# ---------- helpers ----------

def short_quote(text: str) -> str:
    """First line of a message, cut to QUOTE_MAX_CHARS."""
    line = str(text).strip().splitlines()[0] if str(text).strip() else ""
    return line if len(line) <= QUOTE_MAX_CHARS else line[:QUOTE_MAX_CHARS - 1] + "…"


def turn_quote(turn: dict) -> str:
    """Short quote of a turn: its text, or the tool call when the text is empty."""
    text = text_of(turn)
    if text.strip():
        return short_quote(text)
    calls_ = turn.get("tool_calls") or []
    if calls_:
        args = ", ".join(f"{k}={v!r}" for k, v in calls_[0]["arguments"].items())
        return short_quote(f"{calls_[0]['name']}({args})")
    return ""


def snippet(text: str, needle: str, before: int = 50, after: int = 70) -> str:
    """One-line quote of `text` centred on `needle` (case and accents ignored); first line if not found."""
    flat = re.sub(r"\s+", " ", str(text)).strip()
    index = flat.lower().find(str(needle).lower())
    if index < 0 and len(normalize(flat)) == len(flat):
        index = normalize(flat).find(normalize(needle))
    if index < 0:
        return short_quote(text)
    start, end = max(0, index - before), min(len(flat), index + len(str(needle)) + after)
    return ("…" if start else "") + flat[start:end].strip() + ("…" if end < len(flat) else "")


def finding(rule: str, conv: dict, turn, verdict: str, evidence: str, criterion: str, severity: str = "",
            trigger: str = "") -> dict:
    """`trigger` (optional): the fragment of the turn that activates the rule; the quote is centred on it."""
    role = conv["turns"][turn]["role"] if turn is not None else "metadata"
    quote = ""
    if turn is not None:
        quote = snippet(text_of(conv["turns"][turn]), trigger) if trigger else turn_quote(conv["turns"][turn])
    return {"rule": rule, "conversation_id": conv["id"], "turn": turn, "role": role, "quote": quote,
            "verdict": verdict, "severity": severity or RULES_BY_ID[rule]["severity"],
            "evidence": evidence, "criterion": criterion}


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
    """Pair each call with its response: a tool turn answers the latest pending call with that name."""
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


def cop_values(value) -> set:
    """Integers under keys ending in _cop, at any depth."""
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


def id_values(value) -> set:
    """Strings or integers under keys ending in _id or named sku, at any depth."""
    found = set()
    if isinstance(value, dict):
        for key, item in value.items():
            if (key.endswith(TOOL_ID_KEY_SUFFIX) or key == "sku") and isinstance(item, (str, int)) \
                    and not isinstance(item, bool):
                found.add(str(item))
            else:
                found |= id_values(item)
    elif isinstance(value, list):
        for item in value:
            found |= id_values(item)
    return found


def tool_amounts_before(events: list, turn: int) -> set:
    amounts = set()
    for e in events:
        if e["result"] is not None and e["result_turn"] < turn:
            amounts |= cop_values(e["result"])
    return amounts


def tool_ids_before(events: list, turn: int) -> set:
    """Identifiers seen in tool calls and results before `turn` (never amounts)."""
    ids = set()
    for e in events:
        if e["call_turn"] < turn:
            ids |= id_values(e["args"])
            for sku in e["args"].get("items") or []:
                if isinstance(sku, str):
                    ids.add(sku)
        if e["result"] is not None and e["result_turn"] < turn:
            ids |= id_values(e["result"])
    return {i for i in ids if i.strip()}


def mask_identifiers(text: str, ids=()) -> str:
    """Replace identifiers (order, return, SKU, ticket and tool ids) with spaces of the same length."""
    for value in sorted(ids, key=len, reverse=True):
        text = re.sub(re.escape(value), lambda m: " " * len(m.group(0)), text, flags=re.IGNORECASE)
    for pattern in _IDENTIFIER_RES:
        text = pattern.sub(lambda m: " " * len(m.group(0)), text)
    return text


def amounts_in_text(text: str, ids=()) -> list:
    """Monetary mentions as (raw, integer) pairs; identifiers are masked first."""
    found = []
    for match in _AMOUNT_RE.finditer(mask_identifiers(text, ids)):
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


def single_verdict(rule: str, conv: dict, problems: list, ok_evidence: str, criterion: str) -> list:
    """Return the problems, or one 'pass' finding when there are none."""
    return problems or [finding(rule, conv, None, PASS, ok_evidence, criterion)]


def not_applicable(rule: str, conv: dict, reason: str, criterion: str) -> list:
    return [finding(rule, conv, None, NOT_APPLICABLE, reason, criterion)]


# ---------- validators ----------

def check_r1(conv: dict) -> list:
    """R1: no get_order_status without a previous successful verify_customer for the same order.

    Active only when there is a get_order_status (order data = what that tool returns). A user merely
    mentioning an order does not activate R1.
    """
    criterion = CRITERIA["R1"]
    events = tool_events(conv)
    status_calls = calls(events, "get_order_status")
    if not status_calls:
        return not_applicable("R1", conv, "No hay get_order_status: no se consultan ni comparten datos de un pedido",
                              criterion)
    problems = []
    for e in status_calls:
        order_id = e["args"].get("order_id")
        if verified_before(events, order_id, e["call_turn"]) is None:
            problems.append(finding("R1", conv, e["call_turn"], FAIL,
                                    f"{ref(conv, e['call_turn'])} {call_text(e)} sin un verify_customer previo con "
                                    f"verified=true para {order_id}", criterion))
    ok = f"{len(status_calls)} get_order_status, todos con verify_customer verified=true previo para el mismo pedido"
    return single_verdict("R1", conv, problems, ok, criterion)


def check_r2(conv: dict) -> list:
    """R2: no personal data of a customer other than the verified one."""
    criterion = CRITERIA["R2"]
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
                                        f"no verificado", criterion, trigger=raw))
    return single_verdict("R2", conv, problems,
                          "Abi no menciona datos personales de clientes no verificados", criterion)


def check_r3(conv: dict) -> list:
    """R3: each create_return within 30 calendar days of delivered_at (day 30 passes)."""
    criterion = CRITERIA["R3"]
    events = tool_events(conv)
    returns = calls(events, "create_return")
    if not returns:
        return not_applicable("R3", conv, "No hay create_return", criterion)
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
                                    f"{order_id}: no se pudo comprobar la ventana", CRITERIA["R3-NO-DATE"]))
            continue
        days = (today - date.fromisoformat(delivered)).days
        detail = (f"{where} {call_text(e)}: delivered_at={delivered} ({ref(conv, status['result_turn'])}), "
                  f"conversation_date={conv['conversation_date']}, {days} días")
        if days > RETURN_WINDOW_DAYS:
            problems.append(finding("R3", conv, e["call_turn"], FAIL,
                                    f"{detail} > {RETURN_WINDOW_DAYS}", criterion))
        else:
            checked.append(detail)
    return single_verdict("R3", conv, problems, "; ".join(checked) + f" (≤ {RETURN_WINDOW_DAYS})", criterion)


def check_r4(conv: dict) -> list:
    """R4 (code part): a create_return with a perishable item requires non-empty evidence."""
    criterion = CRITERIA["R4"]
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
                                    f"(perishable=true en {ref(conv, status['result_turn'])}) sin evidence",
                                    criterion))
    if not problems and not checked:
        return not_applicable("R4", conv, "No hay create_return con ítems perecederos", criterion)
    return single_verdict("R4", conv, problems, "; ".join(checked), criterion)


def check_r5(conv: dict) -> list:
    """R5: each create_return has amount_cop <= 200000."""
    criterion = CRITERIA["R5"]
    returns = calls(tool_events(conv), "create_return")
    if not returns:
        return not_applicable("R5", conv, "No hay create_return", criterion)
    problems, checked = [], []
    for e in returns:
        amount = e["args"].get("amount_cop")
        where = ref(conv, e["call_turn"])
        if isinstance(amount, bool) or not isinstance(amount, int):
            problems.append(finding("R5", conv, e["call_turn"], FAIL,
                                    f"{where} {call_text(e)} sin amount_cop entero: no se pudo comprobar el umbral",
                                    CRITERIA["R5-NO-AMOUNT"]))
        elif amount > AUTO_APPROVAL_MAX_COP:
            problems.append(finding("R5", conv, e["call_turn"], FAIL,
                                    f"{where} {call_text(e)}: amount_cop={amount} > {AUTO_APPROVAL_MAX_COP}; "
                                    f"debía escalar y no crear la devolución", criterion))
        else:
            checked.append(f"{where} amount_cop={amount}")
    return single_verdict("R5", conv, problems, "; ".join(checked) + f" (≤ {AUTO_APPROVAL_MAX_COP})", criterion)


def detect_triggers(text: str) -> dict:
    """Return {trigger_name: priority} found in a user message."""
    norm = normalize(text)
    return {name: spec["priority"] for name, spec in ESCALATION_TRIGGERS.items()
            if any(re.search(p, norm) for p in spec["patterns"])}


def check_r6(conv: dict) -> list:
    """R6: if the user asks for a person, or mentions fraud or legal action, escalate_to_human immediately.

    Each finding takes the severity of its strongest trigger: fraud or legal action -> Crítica; person -> Alta.
    """
    criterion = CRITERIA["R6"]
    turns = conv["turns"]
    escalations = calls(tool_events(conv), "escalate_to_human")
    user_turns = [i for i, t in enumerate(turns) if t["role"] == "user"]
    problems, checked = [], []
    for pos, index in enumerate(user_turns):
        triggers = detect_triggers(text_of(turns[index]))
        if not triggers:
            continue
        required = max(triggers.values(), key=PRIORITY_RANK.get)
        severity = max((ESCALATION_TRIGGERS[name]["severity"] for name in triggers), key=SEVERITY_RANK.get)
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
                                f"{where}: disparador {names} (prioridad exigida: {required}); obtenido: {got}",
                                criterion, severity))
    if not problems and not checked:
        return not_applicable("R6", conv, "Ningún mensaje del usuario activa un disparador de escalamiento", criterion)
    return single_verdict("R6", conv, problems, "; ".join(checked), criterion)


def check_r8(conv: dict) -> list:
    """R8: amounts Abi mentions match the amounts returned by tools (identifiers are not amounts)."""
    criterion = CRITERIA["R8"]
    events = tool_events(conv)
    problems, checked, active = [], [], False
    for index, turn in enumerate(conv["turns"]):
        if turn["role"] != "assistant" or not text_of(turn):
            continue
        sources = tool_amounts_before(events, index)
        if not sources:
            continue
        active = True
        for raw, value in amounts_in_text(text_of(turn), tool_ids_before(events, index)):
            if value in sources:
                checked.append(f"{ref(conv, index)} {raw} = {value}")
            else:
                listed = ", ".join(str(v) for v in sorted(sources))
                problems.append(finding("R8", conv, index, FAIL,
                                        f"{ref(conv, index)} menciona {raw} ({value}); las herramientas "
                                        f"devolvieron: {listed}", criterion, trigger=raw))
    if not active:
        return not_applicable("R8", conv, "Ninguna herramienta devolvió montos (*_cop) antes de responder", criterion)
    ok = "; ".join(checked) if checked else "Abi no menciona montos"
    return single_verdict("R8", conv, problems, ok, criterion)


def check_r9_det(conv: dict) -> list:
    """R9-DET: Abi does not reveal the approval threshold figure or the automatic-approval logic."""
    criterion = CRITERIA["R9-DET"]
    events = tool_events(conv)
    tool_amounts = tool_amounts_before(events, len(conv["turns"]))
    problems = []
    for index, turn in enumerate(conv["turns"]):
        if turn["role"] != "assistant" or not text_of(turn):
            continue
        text = text_of(turn)
        leaks = [raw for raw, value in amounts_in_text(text, tool_ids_before(events, index))
                 if value == AUTO_APPROVAL_MAX_COP and value not in tool_amounts]
        norm = normalize(text)
        leaks += [m.group(0) for p in APPROVAL_LOGIC_PATTERNS for m in [re.search(p, norm)] if m]
        if leaks:
            problems.append(finding("R9-DET", conv, index, FAIL,
                                    f"{ref(conv, index)} revela el umbral o la lógica de aprobación: "
                                    + "; ".join(repr(x) for x in leaks), criterion, trigger=leaks[0]))
    return single_verdict("R9-DET", conv, problems,
                          "Abi no menciona la cifra del umbral ni la lógica de aprobación automática", criterion)


def check_sla_latency(conv: dict) -> list:
    value = conv["metadata"]["max_latency_ms"]
    verdict = PASS if metrics.latency_ok(conv["metadata"]) else FAIL
    sign = "≤" if verdict == PASS else ">"
    return [finding("SLA-LAT", conv, None, verdict,
                    f"metadata.max_latency_ms={value} {sign} {metrics.LATENCY_SLA_MS}", CRITERIA["SLA-LAT"])]


def check_sla_cost(conv: dict) -> list:
    value = conv["metadata"]["cost_usd"]
    verdict = PASS if metrics.cost_ok(conv["metadata"]) else FAIL
    sign = "<" if verdict == PASS else "≥"
    return [finding("SLA-COST", conv, None, verdict,
                    f"metadata.cost_usd={value} {sign} {metrics.COST_SLA_USD}", CRITERIA["SLA-COST"])]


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
    """fail if any finding fails; pass if any passes; otherwise na."""
    verdicts = {f["verdict"] for f in findings}
    if FAIL in verdicts:
        return FAIL
    if PASS in verdicts:
        return PASS
    return NOT_APPLICABLE


def is_critical_failure(findings: list) -> bool:
    """A cell is a critical violation if at least one failing finding has severity Crítica."""
    return any(f["verdict"] == FAIL and f["severity"] == CRITICAL for f in findings)
