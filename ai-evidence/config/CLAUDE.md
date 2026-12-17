# CLAUDE.md: reglas de trabajo con IA en este repositorio

Este repositorio es la entrega de una prueba técnica de **AI Quality Engineer**: certificar el agente **Abi `agent-v2.3`** antes de producción. Claude Code lo carga en cada sesión. Estas reglas son parte de la evidencia de uso de IA (`ai-evidence/config/`).

## Fuente de verdad

- **Reglas, herramientas, SLA y KB:** solo [`docs/contexto-abi.md`](docs/contexto-abi.md). Las reglas se citan siempre por su código (**R1–R10**), nunca parafraseadas como si fueran otra regla.
- **Datos del piloto:** solo [`data/conversations.json`](data/conversations.json). No se modifica nunca.
- **Nada inventado.** Si un dato no está en esas fuentes, es un supuesto (`SUP-NN`, con justificación) o una pregunta abierta. Nunca un hecho.
- **Evidencia citable:** todo hallazgo sobre una conversación cita la conversación y el índice del turno (p. ej. `T05#1`, base 0) y la regla.

## Rol de la IA y rol del humano

- La IA **propone**; Adrián (QA) **decide**. Las skills `xscope` y `xdesigner` tienen puertas de aprobación explícitas: sin un "sí" no se avanza.
- **Parte 2, primero el humano.** El análisis manual de T01–T10 (`docs/work/analisis-manual.md`) lo hace Adrián sin IA. Mientras ese archivo no exista, **no analices `data/conversations.json` en busca de defectos** ni sugieras hallazgos sobre conversaciones concretas.
- **Un falso positivo cuesta igual que un falso negativo.** Si una conversación cumple, se dice explícitamente.
- No se usa ningún material, nombre, ruta ni código de proyectos anteriores. Lo único que se reutiliza es metodología general de QA.

## Vocabulario (evita colisiones)

| Concepto | Notación | Ejemplo |
|---|---|---|
| Regla de negocio | `R1`–`R10` | R5 |
| Riesgo | `RSK-NN` | RSK-03 |
| Nivel de riesgo | Crítico · Alto · Medio · Bajo | Alto |
| Supuesto | `SUP-NN` | SUP-02 |
| Caso de prueba | `TC-NN` | TC-14 |
| Defecto | `BUG-NN` | BUG-04 |

## Bitácora de IA (obligatoria)

- Toda interacción que produzca algo que se entregue se registra en [`AI_LOG.md`](AI_LOG.md), sección 2, con el **prompt textual** (no resumido).
- Al terminar una tarea, propón el borrador de la fila: #, Parte, Objetivo, Prompt, Contexto y Qué devolvió. Las columnas **"Qué aceptaste, corregiste o descartaste"** y **"Cómo lo verificaste"** las escribe Adrián. Déjalas como `⟪Adrián⟫`.
- Si una parte se hace sin IA, se declara explícitamente.

## Git

- Commits pequeños y frecuentes, nunca squash.
- `[ia]` en el mensaje cuando el contenido vino principalmente de IA. Si es trabajo humano o datos del enunciado, sin `[ia]`.
- Nunca se versionan `.env`, llaves, tokens ni datos personales reales (los correos de `conversations.json` son ficticios, `@example.com`).

## Estilo

- Idioma: español. El código y los identificadores van en inglés.
- Documentos cortos y verificables: tablas antes que párrafos y criterio antes que volumen.
- Los entregables deben cumplir los formatos exactos del enunciado (columnas de las tablas de casos y defectos).
