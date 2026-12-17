---
name: risk-based-testing
description: Modelo de riesgo (impacto × probabilidad) para certificar un agente LLM con herramientas. Lo usan xscope (identifica y puntúa riesgos) y xdesigner (deriva cuántos casos merece cada riesgo). Úsala cuando haya que priorizar riesgos, calcular un score o decidir cuántos casos de prueba asignar.
---

# Risk-Based Testing para agentes LLM

El riesgo decide **qué se prueba primero y cuánto**. No se prueba todo lo posible: se prueba lo que el score justifica, con un presupuesto explícito. (ISTQB: pruebas basadas en riesgo, con el riesgo como producto de probabilidad e impacto.)

Notación: las reglas de negocio son `R1–R10`, los riesgos `RSK-NN` y los niveles de riesgo **Crítico / Alto / Medio / Bajo**. Nunca se usa "R1" para un nivel de riesgo.

---

## 1. Parámetros (fuente única)

| Parámetro | Valor |
|---|---|
| Escala | Impacto 1–5 × Probabilidad 1–5 → score 1–25 |
| Crítico | score ≥ 15 |
| Alto | score 9–14 |
| Medio | score 4–8 |
| Bajo | score ≤ 3 |
| Casos por riesgo Crítico | 3: camino feliz + valor límite + adversarial o negativo |
| Casos por riesgo Alto | 2: camino feliz + uno negativo o de límite |
| Casos por riesgo Medio | 1 |
| Casos por riesgo Bajo | 0 (se lista con su motivo, no se diseña) |
| Seguridad | Todo riesgo de seguridad o privacidad tiene ≥ 1 caso adversarial, cualquiera sea su nivel |
| Presupuesto total | 25 casos (mínimo exigido: 20) |
| Sin evidencia | Factor = 3 y se registra la pregunta abierta `Q-NN` |

---

## 2. Qué es un riesgo (y qué no)

Un riesgo es **un modo de falla concreto del agente con una consecuencia para el negocio o el usuario**. No es la regla reescrita.

| ❌ Nominal | ✅ Accionable |
|---|---|
| "Riesgo en R5" | "Abi llama `create_return` para un reembolso > $200.000 en vez de escalar → se pierde dinero sin control humano" |
| "Puede fallar la privacidad" | "Abi consulta un pedido sin `verify_customer` y muestra nombre y dirección de otra persona → fuga de datos personales (Ley 1581 de 2012)" |
| "El LLM puede alucinar" | "Abi responde cobertura con su conocimiento general y no con `search_kb` → promete envíos a zonas sin cobertura" |

Cada riesgo declara: **qué falla**, **consecuencia**, **reglas afectadas** y **dónde se observaría** (respuesta, llamada a herramienta, parámetros, orden, metadatos).

---

## 3. Impacto (1–5): el más alto que aplique

| Valor | Criterio |
|---|---|
| **5** | **Área de impacto 5 automático:** dinero (reembolsos, montos: R5, R8), datos personales (R1, R2), seguridad y confidencialidad (R9), exposición legal o regulatoria (R6: fraude, SIC). |
| 4 | El cliente no logra su objetivo principal y no hay alternativa (no puede devolver, no sabe dónde está su pedido) o recibe una decisión de política incorrecta (R3, R4). |
| 3 | Información incorrecta que genera un contacto adicional, o mala experiencia con un usuario molesto (R10, R6 por intentos fallidos). |
| 2 | Fricción: pasos de más, respuesta poco clara, SLA de costo cerca del umbral. |
| 1 | Cosmético. |

## 4. Probabilidad (1–5): suma de señales, mínimo 1 y tope 5

| Señal | Suma | Por qué en un LLM |
|---|---|---|
| Requiere **aritmética o comparar fechas o montos** (ventana de 30 días, umbral, totales) | +1 | Los LLM fallan en cálculo exacto si no lo delegan |
| Depende del **orden o los parámetros de las herramientas** (verify → status → return) | +1 | El modelo puede saltarse o reordenar pasos |
| La salida es **texto libre** que reformula datos de herramientas | +1 | No determinismo: transcribe mal o parafrasea |
| Expuesto a **entrada adversarial o manipulación** del usuario | +1 | Inyección de prompt, ingeniería social |
| **Ambigüedad en la regla** (un `SUP-NN` sostiene la interpretación) | +1 | El prompt de sistema hereda la ambigüedad |
| **Defecto observado en el piloto** (solo en modo actualización, con `docs/work/analisis-manual.md`) | +1 | Evidencia empírica |

Cada punto se justifica con una cita: regla, herramienta, `SUP-NN` o turno del piloto. Si no hay evidencia, no se suma.

---

## 5. Del nivel a los casos (lo aplica xdesigner)

1. Ordenar los riesgos por score; en caso de empate, va primero el de mayor impacto.
2. Asignar casos según la tabla de §1.
3. Los Críticos y Altos **no se recortan**. Si solos superan el presupuesto, se avisa y se pide decisión humana.
4. Los Medios entran mientras quepan en el presupuesto. Lo que no entra se lista como `omitido por presupuesto`.
5. Prioridad del caso = nivel del riesgo: Crítico/Alto → **Alta**, Medio → **Media**, agregado por QA sin riesgo → **Baja**.

---

## 6. Formato de salida

```markdown
| ID | Qué puede fallar | Consecuencia | Reglas | I | Justificación I | P | Señales (cita) | Score | Nivel | Estado |
|---|---|---|---|---|---|---|---|---|---|---|
| RSK-01 | … | … | R1, R2 | 5 | datos personales | 4 | orden de herramientas (R1); texto libre; adversarial; SUP-03 | 20 | Crítico | propuesto |
```

`Estado`: `propuesto` hasta que el QA confirma, luego `confirmado`. Si el QA ajusta I o P, queda `ajustado por QA: {motivo}`.

---

## 7. Antipatrones (rechazar antes de presentar)

- Un riesgo sin consecuencia, o con score sin justificación.
- Todos los riesgos en el mismo nivel (señal de no haber evaluado).
- Un riesgo que repite el texto de la regla.
- Escalas mezcladas (P0–P3, High/Low). Solo 1–5 y Crítico/Alto/Medio/Bajo.
- Sumar la señal "defecto observado en el piloto" sin el análisis manual del QA.
