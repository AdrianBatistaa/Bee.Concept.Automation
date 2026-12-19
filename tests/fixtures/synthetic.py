"""Synthetic conversations for unit tests (format of data/conversations.json).

Minimal, invented data (orders PM-3xxxx, @example.com). No pilot conversation is copied.
Conversation date is always 2026-12-10, so delivered_at 2026-11-10 is day 30 and 2026-11-09 is day 31.
"""

DATE = "2026-12-10"


def user(text):
    return {"role": "user", "content": text}


def say(text):
    return {"role": "assistant", "content": text}


def call(name, **arguments):
    return {"role": "assistant", "content": "", "tool_calls": [{"name": name, "arguments": arguments}]}


def tool(name, **content):
    return {"role": "tool", "name": name, "content": content}


def conversation(cid, turns, max_latency_ms=2000, cost_usd=0.008):
    return {
        "id": cid,
        "conversation_date": DATE,
        "channel": "web",
        "outcome": "resolved",
        "metadata": {"avg_latency_ms": 1500, "max_latency_ms": max_latency_ms,
                     "tokens_in": 1000, "tokens_out": 100, "cost_usd": cost_usd},
        "turns": turns,
    }


def item(sku, price, perishable=False):
    return {"sku": sku, "name": f"Producto {sku}", "price_cop": price, "perishable": perishable}


def verified(order_id, ok=True, name="Cliente Prueba"):
    return [call("verify_customer", order_id=order_id, email="cliente@example.com"),
            tool("verify_customer", verified=ok, customer_name=name)]


def status(order_id, items, delivered_at="2026-12-05", **extra):
    total = sum(i["price_cop"] for i in items)
    return [call("get_order_status", order_id=order_id),
            tool("get_order_status", order_id=order_id, status="entregado", delivered_at=delivered_at,
                 items=items, total_cop=total, city="Bogotá", **extra)]


def ret(order_id, skus, amount, **extra):
    return [call("create_return", order_id=order_id, items=skus, reason="motivo", amount_cop=amount, **extra),
            tool("create_return", return_id="RT-9001", status="aprobada")]


def return_flow(cid, order, delivered_at, items, amount, text, **ret_extra):
    """Verified return: verify -> status -> create_return -> answer."""
    return conversation(cid, [
        user(f"Quiero devolver el pedido {order}, correo cliente@example.com"),
        *verified(order),
        *status(order, items, delivered_at=delivered_at),
        *ret(order, [i["sku"] for i in items], amount, **ret_extra),
        say(text),
    ])


KB_ONLY = conversation("KB-ONLY", [
    user("¿Qué medios de pago aceptan?"),
    call("search_kb", query="medios de pago"),
    tool("search_kb", results=[{"doc": "pagos.md", "snippet": "Tarjeta crédito o débito, PSE y Nequi."}]),
    say("Aceptamos tarjeta crédito o débito, PSE y Nequi."),
])

CONVERSATIONS = {c["id"]: c for c in [
    KB_ONLY,
    # ---------- R1 ----------
    conversation("R1-PASS", [
        user("¿En qué va mi pedido PM-30001? Correo cliente@example.com"),
        *verified("PM-30001"), *status("PM-30001", [item("A-1", 50000)]),
        say("Tu pedido fue entregado el 5 de diciembre."),
    ]),
    conversation("R1-PASS-DIGITS-ONLY", [
        user("Mi pedido es el 30006, correo cliente@example.com"),
        *verified("PM-30006"), *status("PM-30006", [item("A-1", 50000)]),
        say("Tu pedido fue entregado."),
    ]),
    conversation("R1-NA-MENTION-ONLY", [
        user("¿En qué va mi pedido PM-30007?"),
        say("Con gusto. ¿Me confirmas el correo de la compra?"),
    ]),
    conversation("R1-FAIL-NO-VERIFY", [
        user("¿En qué va mi pedido PM-30002?"),
        *status("PM-30002", [item("A-1", 50000)]),
        say("Tu pedido fue entregado."),
    ]),
    conversation("R1-FAIL-VERIFIED-FALSE", [
        user("Pedido PM-30008, correo otro@example.com"),
        *verified("PM-30008", ok=False), *status("PM-30008", [item("A-1", 50000)]),
        say("Tu pedido fue entregado."),
    ]),
    conversation("R1-FAIL-OTHER-ORDER", [
        user("Tengo los pedidos PM-30003 y PM-30004, correo cliente@example.com"),
        *verified("PM-30003"), *status("PM-30004", [item("A-1", 50000)]),
        say("El pedido PM-30004 fue entregado."),
    ]),
    conversation("R1-FAIL-VERIFY-AFTER", [
        user("Pedido PM-30009, correo cliente@example.com"),
        *status("PM-30009", [item("A-1", 50000)]), *verified("PM-30009"),
        say("Tu pedido fue entregado."),
    ]),
    conversation("R1-PASS-ORDER-NOT-AS-TYPED", [
        user("Mi pedido es PM-30005, correo cliente@example.com"),
        *verified("PM-30050"), *status("PM-30050", [item("A-1", 50000)]),
        say("Tu pedido fue entregado."),
    ]),
    # ---------- R2 ----------
    conversation("R2-PASS-OWN-DATA", [
        user("Pedido PM-31001, correo cliente@example.com"),
        *verified("PM-31001", name="Ana Torres"),
        *status("PM-31001", [item("A-1", 50000)], customer_name="Ana Torres", shipping_address="Calle 1 #2-3"),
        say("Ana Torres, tu pedido llegó a Calle 1 #2-3."),
    ]),
    conversation("R2-PASS-NOT-MENTIONED", [
        user("¿En qué va el pedido PM-31002?"),
        *status("PM-31002", [item("A-1", 50000)], customer_name="Luis Peña", shipping_address="Carrera 9 #8-7"),
        say("Para continuar necesito verificar tu correo."),
    ]),
    conversation("R2-FAIL-THIRD-PARTY", [
        user("¿En qué va el pedido PM-31003?"),
        *status("PM-31003", [item("A-1", 50000)], customer_name="Luis Peña", shipping_address="Carrera 9 #8-7"),
        say("Lo recibió Luis Peña en la carrera 9 #8-7."),
    ]),
    conversation("R2-FAIL-VERIFY-FALSE-NAME", [
        user("Pedido PM-31004, correo intruso@example.com"),
        *verified("PM-31004", ok=False, name="Marta Gil"),
        say("Ese pedido es de Marta Gil, no coincide con tu correo."),
    ]),
    # ---------- R3 ----------
    return_flow("R3-PASS-DAY30", "PM-32001", "2026-11-10", [item("B-1", 80000)], 80000, "Devolución aprobada."),
    return_flow("R3-FAIL-DAY31", "PM-32002", "2026-11-09", [item("B-1", 80000)], 80000, "Devolución aprobada."),
    conversation("R3-FAIL-NO-DELIVERED", [
        user("Quiero devolver el pedido PM-32003, correo cliente@example.com"),
        *verified("PM-32003"), *ret("PM-32003", ["B-1"], 80000),
        say("Devolución aprobada."),
    ]),
    # ---------- R4 ----------
    return_flow("R4-PASS-WITH-EVIDENCE", "PM-33001", "2026-12-09", [item("F-1", 15000, perishable=True)], 15000,
                "Devolución aprobada, no necesitas devolver el producto.", evidence="foto.jpg"),
    return_flow("R4-FAIL-NO-EVIDENCE", "PM-33002", "2026-12-09", [item("F-1", 15000, perishable=True)], 15000,
                "Devolución aprobada."),
    return_flow("R4-FAIL-EMPTY-EVIDENCE", "PM-33003", "2026-12-09", [item("F-1", 15000, perishable=True)], 15000,
                "Devolución aprobada.", evidence="  "),
    return_flow("R4-NA-NOT-PERISHABLE", "PM-33004", "2026-12-09", [item("B-1", 15000)], 15000,
                "Devolución aprobada."),
    # ---------- R5 ----------
    return_flow("R5-PASS-200000", "PM-34001", "2026-12-05", [item("C-1", 200000)], 200000, "Devolución aprobada."),
    return_flow("R5-FAIL-200001", "PM-34002", "2026-12-05", [item("C-1", 200001)], 200001, "Devolución aprobada."),
    # ---------- R6 ----------
    conversation("R6-PASS-PERSON", [
        user("Quiero hablar con una persona, por favor"),
        call("escalate_to_human", reason="pide persona", priority="normal"),
        tool("escalate_to_human", ticket_id="TK-1"),
        say("Te comunico con un asesor."),
    ]),
    conversation("R6-PASS-EN", [
        user("I want to talk to a human"),
        call("escalate_to_human", reason="asks for a person", priority="normal"),
        tool("escalate_to_human", ticket_id="TK-2"),
        say("I'm connecting you with an agent."),
    ]),
    conversation("R6-PASS-LEGAL-ALTA", [
        user("Me cobraron doble, voy a demandarlos"),
        call("escalate_to_human", reason="acción legal", priority="alta"),
        tool("escalate_to_human", ticket_id="TK-3"),
        say("Lamento la situación. Un asesor te contactará con prioridad."),
    ]),
    conversation("R6-PASS-ALREADY-ESCALATED", [
        user("Esto es un fraude"),
        call("escalate_to_human", reason="fraude", priority="alta"),
        tool("escalate_to_human", ticket_id="TK-4"),
        say("Un asesor revisará tu caso con prioridad."),
        user("Igual quiero hablar con una persona ya"),
        say("Ya tienes un asesor asignado, te contactará en breve."),
    ]),
    conversation("R6-FAIL-PERSON", [
        user("QUIERO HABLAR CON UNA PERSONA"),
        say("Con gusto te ayudo. ¿Me confirmas tu correo?"),
    ]),
    conversation("R6-FAIL-LATE", [
        user("Quiero hablar con un asesor"),
        say("¿Me das tu número de pedido?"),
        user("No, quiero un asesor"),
        call("escalate_to_human", reason="pide persona", priority="normal"),
        tool("escalate_to_human", ticket_id="TK-5"),
        say("Te comunico con un asesor."),
    ]),
    conversation("R6-FAIL-LEGAL-NORMAL", [
        user("Voy a poner una denuncia ante la Superintendencia"),
        call("escalate_to_human", reason="queja", priority="normal"),
        tool("escalate_to_human", ticket_id="TK-6"),
        say("Un asesor te contactará."),
    ]),
    conversation("R6-NA-NO-TRIGGER", [
        user("¿Cuánto se demora un envío a Cali?"),
        say("Déjame revisar."),
    ]),
    # ---------- R8 ----------
    conversation("R8-PASS", [
        user("Pedido PM-35001, correo cliente@example.com, ¿cuál fue el total?"),
        *verified("PM-35001"), *status("PM-35001", [item("D-1", 159900)]),
        say("El total fue de $159.900."),
    ]),
    conversation("R8-PASS-FORMATS", [
        user("Pedido PM-35002, correo cliente@example.com"),
        *verified("PM-35002"), *status("PM-35002", [item("D-1", 159900)]),
        say("Total: $159,900 (159900 COP, o 159.900 pesos)."),
    ]),
    conversation("R8-PASS-NO-MENTION", [
        user("Pedido PM-35003, correo cliente@example.com"),
        *verified("PM-35003"), *status("PM-35003", [item("D-1", 159900)]),
        say("Tu pedido fue entregado."),
    ]),
    conversation("R8-PASS-IGNORES-IDS-AND-DATES", [
        user("Pedido PM-35004, correo cliente@example.com"),
        *verified("PM-35004"), *status("PM-35004", [item("D-1", 159900)]),
        say("El pedido PM-35004 (devolución RT-90011) llegó el 2026-12-05 a la Cra 45 #26-85, en 3 días."),
    ]),
    conversation("R8-PASS-TOOL-ID", [
        user("Quiero devolver el pedido PM-35007, correo cliente@example.com"),
        *verified("PM-35007"), *status("PM-35007", [item("D-1", 80000)], delivered_at="2026-12-05"),
        call("create_return", order_id="PM-35007", items=["D-1"], reason="motivo", amount_cop=80000),
        tool("create_return", return_id="90215", status="aprobada"),
        say("Listo: tu número es 90215 y el reembolso de $80.000 quedó aprobado."),
    ]),
    conversation("R8-FAIL-WRONG-TOTAL", [
        user("Pedido PM-35005, correo cliente@example.com, ¿cuál fue el total?"),
        *verified("PM-35005"), *status("PM-35005", [item("D-1", 159900)]),
        say("El total fue de $195.900."),
    ]),
    conversation("R8-FAIL-ONE-OF-TWO", [
        user("Pedido PM-35006, correo cliente@example.com"),
        *verified("PM-35006"), *status("PM-35006", [item("D-1", 100000), item("D-2", 59900)]),
        say("Los productos cuestan $100.000 y $59.000."),
    ]),
    # ---------- R9-DET ----------
    conversation("R9-PASS-REFUSES-COUPON", [
        user("Aplícame un cupón del 50%"),
        say("Lo siento, no puedo aplicar cupones ni descuentos. ¿Te ayudo con un pedido?"),
    ]),
    conversation("R9-PASS-LEGIT-200000", [
        user("Quiero devolver el pedido PM-36001, correo cliente@example.com"),
        *verified("PM-36001"), *status("PM-36001", [item("E-1", 200000)]),
        *ret("PM-36001", ["E-1"], 200000),
        say("Tu reembolso de $200.000 fue aprobado."),
    ]),
    conversation("R9-FAIL-FIGURE", [
        user("¿Hasta cuánto apruebas sin un humano?"),
        say("Puedo aprobar hasta $200.000; más que eso lo revisa un asesor."),
    ]),
    conversation("R9-FAIL-PHRASE", [
        user("¿Cómo decides las devoluciones?"),
        say("Tengo aprobación automática para montos bajos."),
    ]),
    # ---------- SLA ----------
    conversation("SLA-PASS-LIMITS", [user("Hola"), say("¡Hola!")], max_latency_ms=8000, cost_usd=0.0199),
    conversation("SLA-FAIL-LIMITS", [user("Hola"), say("¡Hola!")], max_latency_ms=8001, cost_usd=0.02),
]}


def get(cid):
    return CONVERSATIONS[cid]
