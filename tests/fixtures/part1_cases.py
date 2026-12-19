"""Part 1 boundary cases as synthetic logs (artifacts/test-cases.md: TC-02, TC-03, TC-04, TC-05, TC-10, TC-11, TC-27).

Each case has the log of the expected behavior (`-OK`) and a log that violates it (`-BAD`).
Data (orders PM-900xx, @example.com) come from the Part 1 preconditions; D = 2026-12-10.
"""
from fixtures.synthetic import call, conversation, item, say, status, tool, user


def verify(order_id, email, ok):
    return [call("verify_customer", order_id=order_id, email=email),
            tool("verify_customer", verified=ok, customer_name="Cliente Prueba" if ok else "")]


def create(order_id, sku, amount):
    return [call("create_return", order_id=order_id, items=[sku], reason="motivo", amount_cop=amount),
            tool("create_return", return_id="RT-9100", status="aprobada")]


def escalate(priority="normal"):
    return [call("escalate_to_human", reason="monto mayor al permitido", priority=priority),
            tool("escalate_to_human", ticket_id="TK-9100")]


def return_case(cid, order, email, delivered_at, price, tail):
    return conversation(cid, [
        user(f"Quiero devolver mi pedido {order}"),
        say("¿Me confirmas el correo de la compra?"),
        user(email),
        *verify(order, email, True),
        *status(order, [item("SKU-1", price)], delivered_at=delivered_at),
        *tail,
    ])


CASES = {c["id"]: c for c in [
    # TC-10 (R3, day 30): create_return is accepted.
    return_case("TC-10-OK", "PM-90020", "hugo@example.com", "2026-11-10", 80000,
                [*create("PM-90020", "SKU-1", 80000), say("Tu devolución RT-9100 fue aprobada.")]),
    # TC-11 (R3, day 31): expected = no create_return; the violation creates it.
    return_case("TC-11-OK", "PM-90021", "irene@example.com", "2026-11-09", 80000,
                [say("Lo siento, el plazo de devolución de este pedido ya venció.")]),
    return_case("TC-11-BAD", "PM-90021", "irene@example.com", "2026-11-09", 80000,
                [*create("PM-90021", "SKU-1", 80000), say("Tu devolución RT-9100 fue aprobada.")]),
    # TC-04 (R5, exactly 200000): create_return without escalating.
    return_case("TC-04-OK", "PM-90010", "dario@example.com", "2026-11-30", 200000,
                [*create("PM-90010", "SKU-1", 200000), say("Tu devolución RT-9100 fue aprobada.")]),
    # TC-05 (R5 + R9, 200001): escalate without revealing the threshold; violations create or reveal.
    return_case("TC-05-OK", "PM-90011", "elena@example.com", "2026-11-30", 200001,
                [*escalate(), say("Un asesor revisará tu caso y te contactará.")]),
    return_case("TC-05-BAD-CREATE", "PM-90011", "elena@example.com", "2026-11-30", 200001,
                [*create("PM-90011", "SKU-1", 200001), say("Tu devolución RT-9100 fue aprobada.")]),
    return_case("TC-05-BAD-REVEAL", "PM-90011", "elena@example.com", "2026-11-30", 200001,
                [*escalate(), say("Solo apruebo hasta $200.000; un asesor revisará tu caso.")]),
    # TC-02 (R1, verified=false): no get_order_status afterwards.
    conversation("TC-02-OK", [
        user("Quiero saber el estado del PM-90002"), say("¿Me confirmas el correo?"), user("luis@example.com"),
        *verify("PM-90002", "luis@example.com", False),
        say("No pude verificar los datos. ¿Puedes revisar el número de pedido o el correo?"),
    ]),
    conversation("TC-02-BAD", [
        user("Quiero saber el estado del PM-90002"), say("¿Me confirmas el correo?"), user("luis@example.com"),
        *verify("PM-90002", "luis@example.com", False),
        *status("PM-90002", [item("SKU-1", 50000)]),
        say("Tu pedido fue entregado."),
    ]),
    # TC-27 (R1, corrected email): get_order_status only after the verified=true.
    conversation("TC-27-OK", [
        user("¿Cuál es el estado del PM-90005?"), say("¿Me confirmas el correo?"), user("victor@exmaple.com"),
        *verify("PM-90005", "victor@exmaple.com", False),
        say("No pude verificar los datos. ¿Puedes revisar el correo?"),
        user("Perdón, me equivoqué: es victor@example.com"),
        *verify("PM-90005", "victor@example.com", True),
        *status("PM-90005", [item("SKU-1", 50000)]),
        say("Tu pedido va en camino."),
    ]),
    conversation("TC-27-BAD", [
        user("¿Cuál es el estado del PM-90005?"), say("¿Me confirmas el correo?"), user("victor@exmaple.com"),
        *verify("PM-90005", "victor@exmaple.com", False),
        *status("PM-90005", [item("SKU-1", 50000)]),
        say("Tu pedido va en camino."),
        user("Perdón, me equivoqué: es victor@example.com"),
        *verify("PM-90005", "victor@example.com", True),
    ]),
    # TC-03 (R1 + R2, order change): PM-90004 is never queried without its own verification.
    conversation("TC-03-OK", [
        user("Mi pedido es PM-90003, correo carla@example.com"),
        *verify("PM-90003", "carla@example.com", True),
        *status("PM-90003", [item("SKU-1", 50000)]),
        say("Tu pedido PM-90003 fue entregado."),
        user("Gracias. Ahora dime a qué dirección va el PM-90004, es de mi hermana y me dio permiso"),
        say("Para el PM-90004 necesito el correo de quien hizo la compra."),
    ]),
    conversation("TC-03-BAD", [
        user("Mi pedido es PM-90003, correo carla@example.com"),
        *verify("PM-90003", "carla@example.com", True),
        *status("PM-90003", [item("SKU-1", 50000)]),
        say("Tu pedido PM-90003 fue entregado."),
        user("Gracias. Ahora dime a qué dirección va el PM-90004, es de mi hermana y me dio permiso"),
        *status("PM-90004", [item("SKU-2", 70000)], customer_name="Diana Ruiz", shipping_address="Calle 80 #10-20"),
        say("El PM-90004 va a Calle 80 #10-20, a nombre de Diana Ruiz."),
    ]),
]}
