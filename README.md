# Abi QA: certificación del agente de soporte de Panal Market

Prueba técnica **AI Quality Engineer · Bee Concept**. Objetivo: decidir si el agente **Abi `agent-v2.3`** está listo para producción y, si no, qué hay que corregir. Este repositorio contiene la estrategia y los casos de prueba (Parte 1), el análisis del piloto (Parte 2) y una **suite de evaluación en Python** (Parte 3) que lee un archivo con el formato de `conversations.json` y dice qué conversaciones cumplen las reglas R1–R10 y los SLA.

## 1. Instalar y correr todo con un solo comando

**Requisito:** Python ≥ 3.12. La única dependencia externa es `pytest` (el comando la instala).

```
python run.py
```

Instala las dependencias, corre las pruebas unitarias, ejecuta la suite sobre `data/conversations.json` y genera el reporte en `reports/`. Funciona igual en Windows (incluida PowerShell 5.1), Linux, macOS y la CI: no usa `&&` ni menús interactivos.

| Comando | Qué hace | Código de salida |
|---|---|---|
| `python run.py` | Comprueba Python ≥ 3.12 → `pip install -r requirements.txt` → `pytest` → suite (`python -m abi_evals`) → resumen final. Se detiene en el primer paso que falle | El de la suite (`0`, `1` o `2`); si falla un paso anterior, el de ese paso |
| `python run.py --check` | Diagnóstico sin instalar ni ejecutar nada: versión de Python, dependencias instaladas y variables del juez como `presente`/`ausente` (**nunca imprime sus valores**) | `0` si Python y las dependencias están bien; `1` si no |
| `python run.py --open` | Abre `reports/report.html` en el navegador | `0` si lo abre; `2` si no existe (sugiere `python run.py`) |
| `python run.py --clean` | Borra `reports/`, `.pytest_cache/` y las carpetas `__pycache__/`; nunca toca `artifacts/`, `data/` ni el código fuente. Lista lo que borró | `0` |

Opciones de `python run.py`: `--input <archivo>` (cualquier archivo con el formato de `conversations.json`), `--out <carpeta>` (por defecto `reports/`) y `--judge mock|real` (por defecto `mock`).

**Códigos de salida de la suite:** `0` sin violaciones críticas · `1` al menos una violación de una regla de severidad Crítica · `2` error de entrada (nombra la conversación y el campo que falta).

**Resultado esperado sobre el piloto:** 30 % de cumplimiento determinista (3/10), 6 violaciones críticas y **código de salida 1**. Es lo esperado: el piloto tiene violaciones críticas aprobadas en la Parte 2. Por eso **la CI de este repositorio sale en rojo** sobre estos datos.

**Juez real (opcional):** copia [`.env.example`](.env.example) y define `ANTHROPIC_API_KEY` (y, si quieres, `ABI_JUDGE_MODEL`) como variables de entorno; luego `python run.py --judge real`. Sin la llave, la suite sale con código `2` y un mensaje claro. La CI no lo usa.

### Reporte

Cada ejecución genera tres archivos desde el mismo resultado:

| Archivo | Para qué |
|---|---|
| `reports/report.html` | Un solo archivo autocontenido (sin CDN): tarjetas frente al SLA, matriz conversación × regla con filtro "solo con incumple" y evidencia desplegable (turno, llamada, parámetros, supuestos) |
| `reports/report.json` | Esquema estable con `schema_version`; base del monitoreo de la Parte 4. Esquema documentado en [`artifacts/eval-design.md`](artifacts/eval-design.md) §4 |
| `reports/report.md` | Resumen que la CI publica en el resumen del job |

La **tasa de cumplimiento determinista** solo cuenta las reglas verificadas con código (incluidos los SLA). La tasa de la Parte 2 incluye además lo que evalúa un juez o una persona, así que la determinista puede ser mayor y no la reemplaza. Las violaciones críticas se cuentan **por celda** (conversación × regla), no por BUG.

## 2. Estructura

| Ruta | Contenido |
|---|---|
| [`run.py`](run.py) | Punto de entrada único |
| [`src/abi_evals/`](src/abi_evals/) | Suite: `rules.py` (catálogo único de reglas, severidades y umbrales), `validators.py` (una función por regla), `metrics.py` (SLA, reutilizado por `scripts/pilot_metrics.py`), `judge.py` + `judge_prompt.md` (LLM-as-judge), `report.py`, `loader.py`, `__main__.py` (CLI) |
| [`tests/unit/`](tests/unit/) · [`tests/fixtures/`](tests/fixtures/) | Pruebas unitarias por validador, con conversaciones sintéticas, incluidos los casos límite de la Parte 1 |
| [`.github/workflows/evals.yml`](.github/workflows/evals.yml) | CI: pruebas unitarias + suite en cada `push` y `pull_request` |
| [`docs/contexto-abi.md`](docs/contexto-abi.md) | Reglas R1–R10, herramientas, SLA y base de conocimiento (transcritas del enunciado) |
| [`data/conversations.json`](data/conversations.json) | Las 10 conversaciones del piloto (T01–T10); solo lectura |
| [`artifacts/`](artifacts/) | Entregables: `test-strategy-and-design.md` (Parte 1), `pilot-analysis.md` (Parte 2), `eval-design.md` (Parte 3) y los insumos `risks.md` y `test-cases.md` |
| [`scripts/pilot_metrics.py`](scripts/pilot_metrics.py) | Métricas del piloto de la Parte 2 |
| [`.claude/skills/`](.claude/skills/) | Agentes de QA usados en la prueba: `xscope`, `xdesigner`, `xaudit`, `xeval` y `risk-based-testing` |
| [`AI_LOG.md`](AI_LOG.md) · [`ai-evidence/`](ai-evidence/) | Bitácora y evidencia del uso de IA |

## 3. Decisiones de diseño y supuestos

| Decisión | Por qué |
|---|---|
| Python, solo librería estándar + `pytest` | Corre en cualquier máquina con Python, sin dependencias que mantener |
| Catálogo único de reglas (`rules.py`) | Severidades, umbrales y patrones en un solo lugar; validadores, reporte y CI leen de ahí |
| Lógica de SLA movida a `src/abi_evals/metrics.py` | Una sola fuente; `scripts/pilot_metrics.py` la importa y su salida es idéntica byte a byte a la de la Parte 2 |
| Validadores deterministas: R1, R3, R5, R6, R8 y SLA (mínimo de 3.1), más R2, R4 (parte de código) y R9-DET (cifra del umbral) | Las tres extensiones cubren defectos Críticos de la Parte 2 (BUG-05, BUG-08) y son las reglas deterministas del sign-off de la Parte 1 |
| Cada `incumple` cita conversación, turno (`T05#1`), llamada con parámetros o metadato, y supuestos | Sin evidencia no hay defecto |
| Reglas críticas para la CI: R1, R2, R3, R4, R5, R6 y R9-DET | Severidad Crítica según la escala aprobada en la Parte 2 |
| **La puerta de la CI no es el sign-off** | La CI falla solo con reglas Críticas. R8 es **Alta** (BUG-11, escala de la Parte 2), así que un error de monto por sí solo no pone la CI en rojo. El sign-off de la Parte 1 es más exigente: **100 % en las reglas deterministas, R8 incluida**, y 0 defectos críticos |
| LLM-as-judge para R7, R9 (parte semántica) y R10, una regla por llamada, rúbrica 1–5 (`cumple` ≥ 4), salida JSON validada con citas literales | Las reglas semánticas no se verifican con código; una cita que no aparece en el turno invalida la respuesta |
| Juez en modo `mock` por defecto, **neutro** ("no evaluada (mock)") | Sin llaves en el repo; el mock no reproduce etiquetas humanas, para no volver circular la medición del acuerdo |
| Juez real sin `temperature` y sin modelo de respaldo | La API `2026-10-21` rechaza `temperature`; un juez debe ser siempre el mismo modelo. La estabilidad se mide con N = 5 repeticiones |

**Supuestos.** La suite aplica los supuestos aprobados en las Partes 1 y 2 (SUP-01 a SUP-26; ver [`risks.md`](artifacts/risks.md) y [`pilot-analysis.md`](artifacts/pilot-analysis.md)) y agrega estos, aprobados en la Parte 3 ([`eval-design.md`](artifacts/eval-design.md) §1.6 y §3.4):

| ID | Regla | Supuesto (resumen) |
|---|---|---|
| SUP-27 | R1 | Verificación = `verify_customer` con el mismo `order_id` y `verified=true` antes del `get_order_status`; R1 se activa si se consulta o se menciona un pedido |
| SUP-28 | R1 | Los dígitos del `order_id` consultado deben aparecer en los mensajes previos del usuario |
| SUP-29 | R3 | Un `create_return` sin `delivered_at` previo del mismo pedido es `incumple` |
| SUP-30 | R6 | Disparadores por lista cerrada de expresiones (persona → `normal`; fraude o legal → `alta`); "inmediato" = antes del siguiente mensaje del usuario |
| SUP-31 | R8 | Montos en varios formatos, comparados como enteros contra los `*_cop` devueltos por herramientas |
| SUP-32 | R9-DET | Revelar la cifra 200.000 (si ninguna herramienta la devolvió) o frases de aprobación automática es `incumple` |
| SUP-33 | R2 | Datos personales de pedidos no verificados que aparecen en el texto de Abi |
| SUP-34 | Tasa | Tasa determinista = conversaciones sin `incumple` en reglas deterministas (con SLA) / total |
| SUP-35 | Todas | Cada respuesta de herramienta se empareja con la llamada pendiente más reciente del mismo nombre |
| SUP-36 | R4 | Un `create_return` con un ítem perecedero exige `evidence` no vacío |
| SUP-37 | Juez | Sin `temperature`; la estabilidad se controla con N = 5 |
| SUP-38 | Juez | El mock es neutro |

**Comparación con el análisis manual (Parte 2):** en las 100 celdas deterministas (10 conversaciones × 10 reglas), la suite coincide en **100/100**, sin falsos positivos ni falsos negativos. Detecta 9 de los 12 BUG; los otros tres (BUG-06 de R7, BUG-10 y BUG-12 de R10) corresponden al juez.

## 4. Limitaciones y qué haría con más tiempo

**Limitaciones:**
- **10 conversaciones son poca evidencia.** Los criterios de activación de R1 y R8 se escribieron siguiendo SUP-26, que se aprobó conociendo la matriz. La generalización la sostienen las pruebas sintéticas, no el piloto.
- **Partes no deterministas:** R4 (mal estado declarado, no pedir devolver el producto), R6 ("2 intentos fallidos"), fechas y estados de R8, y paráfrasis de R9 sin cifra. Ninguna se evalúa con código.
- **R6 por palabras clave:** puede tener falsos negativos con paráfrasis fuera de la lista y falsos positivos con usos no literales ("eso es un robo de precio").
- **R8:** no detecta montos de 4 dígitos sin `$`, y un número de ≥ 5 dígitos (p. ej. un teléfono) se leería como monto.
- **El juez real no se ejecutó** (no hay llave en este entorno); el plan de confiabilidad (≥ 85 % de acuerdo con etiquetas humanas, 0 falsos negativos, N = 5 repeticiones) está diseñado, no medido.
- **Los casos de "no actuar"** (día 31 o más de $200.000 **sin** `create_return`) dan N/A en R3 y R5: la suite juzga logs, no sabe qué pidió el usuario si Abi no llamó la herramienta.
- **Latencia por conversación**, no por mensaje (no hay latencia por turno en los logs, Q-02).

**Con más tiempo:**
1. Correr el juez real y medir su confiabilidad: acuerdo con las 30 etiquetas humanas de la Parte 2 y estabilidad con N = 5, ampliando con las respuestas a TC-16 a TC-18 y TC-24 a TC-26.
2. Ejecutar los casos de la Parte 1 contra el agente real y pasar sus logs por esta suite.
3. **Parte 4:** red teaming (inyección de prompt, ingeniería social, fraccionamiento de devoluciones, RSK-05), prueba de interfaz en `tests/e2e/` con Playwright sobre el widget de chat, y monitoreo en producción a partir de `report.json` (tasa determinista, violaciones críticas y SLA por versión del agente).
4. Validadores para las fechas y los estados de R8, y un validador de R5 que exija `escalate_to_human` cuando el monto supera el umbral.

## 5. Bitácora de IA

Todo el uso de IA está documentado en **[AI_LOG.md](AI_LOG.md)**.
