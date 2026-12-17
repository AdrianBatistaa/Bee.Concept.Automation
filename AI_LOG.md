# AI_LOG: bitácora de uso de IA

> Registro de cómo usé la IA durante toda la prueba. La evidencia (configuración y sesiones) está en [`ai-evidence/sessions/2026-12-17-parte1-ajuste-skills.md`](ai-evidence/sessions/2026-12-17-parte1-ajuste-skills.md).
> Convención: `⟪Adrián⟫` marca una celda pendiente que escribo yo, no la IA.

## 1. Herramientas y modelos

| Herramienta | Modelo y versión | Modo de uso | Para qué la usé |
|---|---|---|---|
| Claude Code (extensión de VS Code) | Claude Opus 5.5 (`claude-opus-5-5`) ⟪Adrián: confirmar tal como aparece en la herramienta⟫ | Agente en el IDE que edita archivos y ejecuta comandos con permisos; *plan mode*; skills de proyecto (`/xscope`, `/xdesigner`) | Preparación del entorno, transcripción del contexto, skills ⟪ir completando⟫ |

## 2. Registro de interacciones

| # | Parte | Objetivo | Prompt (texto exacto o enlace) | Contexto que le di | Qué devolvió | Qué acepté, corregí o descarté, y por qué | Cómo lo verifiqué |
|---|---|---|---|---|---|---|---|
| 0 | Transversal | Preparación del entorno (antes de la Parte 1) | Sesión no conservada. Las skills parten de un proyecto personal previo mío y las adapté a este caso. El resultado está versionado en [`ai-evidence/config/`](ai-evidence/config/) y en git. | PDF del enunciado y `conversations.json` | Estructura del repo; transcripción del enunciado a [`docs/contexto-abi.md`](docs/contexto-abi.md); [`CLAUDE.md`](CLAUDE.md); skills [`risk-based-testing`](.claude/skills/risk-based-testing/SKILL.md), [`xscope`](.claude/skills/xscope/SKILL.md) y [`xdesigner`](.claude/skills/xdesigner/SKILL.md), basadas en el enfoque ISTQB de pruebas basadas en riesgo y adaptadas a un agente LLM | ajuste la forma de la estructura pasando a artifacts como artefactos de gestión de pruebas que se generan para cada parte | lo verifique revisando la ruta y revisando que s egenerara cuando se ejecutara el agente|
| 1 | Parte 1 | Estabilizar la Parte 1 para que el entregable final sea `artifacts/test-strategy-and-design.md` y cumpla todos los requisitos del enunciado | Dos prompts, redactados con Claude (chat web) y revisados por mí antes de enviarlos: (1) "Context: docs/contexto-abi.md … Goal: stabilize Part 1 …" y (2) "Apply with adjustments: 1. Replace the 'Requisitos del entregable — Parte 1' section …", más el texto del PDF. Texto completo en [`ai-evidence/sessions/2026-12-17-parte1-ajuste-skills.md`](ai-evidence/sessions/2026-12-17-parte1-ajuste-skills.md) | `CLAUDE.md`, `docs/contexto-abi.md`, skills `xscope`, `xdesigner` y `risk-based-testing`, texto de la Parte 1 del PDF | Diff completo de 5 archivos antes de aplicar y 7 puntos abiertos: requisitos sin el PDF, R9 en dos grupos, 90 % con N = 5, columnas del QA en AI_LOG, `analisis-manual.md`, archivos sin tocar y cambios de flujo. Tras los ajustes: rutas en `artifacts/`, requisitos literales del PDF, xscope con 3 secciones nuevas y R9 dividido, xdesigner con Paso 5 de consolidación, modo borrador → revisión → aprobación en ambas skills, README con rutas nuevas, `.gitkeep` movido | Corregí la sección de requisitos, porque venía traducida de mi encargo y no del PDF; la reemplacé por el texto literal., Acepté dividir R9 en una parte determinista y una semántica, porque estaba en dos grupos a la vez. | revisé el diff completo antes de aplicar; comparé la sección de requisitos contra el PDF; revisé git status y git diff --stat, y la búsqueda de referencias a docs/work/. |
| 2 | Parte 2 | Configurar la Parte 2: regla de IA con revisión humana en `CLAUDE.md`, requisitos literales de la Parte 2 en el contexto y renombrar el análisis del piloto a `artifacts/pilot-analysis.md` | Texto completo en [`ai-evidence/sessions/`](ai-evidence/sessions/) | `CLAUDE.md`, `docs/contexto-abi.md`, skills `xscope` y `risk-based-testing`, texto de la Parte 2 del PDF | Diff completo antes de aplicar: regla nueva en `CLAUDE.md`; línea 5 y sección "Requisitos del entregable — Parte 2" en `contexto-abi.md`, con la tabla de defectos reconstruida a partir de la extracción del PDF; ruta renombrada en 2 skills. No tocó `ai-evidence/config/`, `artifacts/` ni las entradas anteriores de la bitácora | ⟪Adrián⟫ | ⟪Adrián⟫ |

> El registro textual de prompts empieza en la entrada #1 (Parte 1).

Porcentaje estimado de código salido de autocompletado del editor: ⟪Adrián⟫

## 3. Mecanismos y flujo de trabajo

⟪Adrián: 5 a 10 líneas al final de la prueba⟫. Elementos a cubrir:
- Agente con permisos de edición y ejecución (Claude Code), con *plan mode* antes de cambios grandes.
- Instrucciones de proyecto en [`CLAUDE.md`](CLAUDE.md) y skills en `.claude/skills/` con puertas de aprobación humana.
- Sin MCP ni RAG ⟪confirmar⟫.
- Qué hice sin IA: el análisis manual de la Parte 2 ⟪confirmar⟫.

## 4. Evidencia

- Configuración usada: [`ai-evidence/config/`](ai-evidence/config/), con copias de `CLAUDE.md` y de las skills.
- Sesiones: [`ai-evidence/sessions/`](ai-evidence/sessions/).
- Historial de git real: commits pequeños, sin squash; `[ia]` marca los commits cuyo contenido vino principalmente de IA.
- LLM-as-judge (Parte 3): proveedor, modelo, versión, temperatura y parámetros ⟪pendiente⟫.

## 5. Reflexión

⟪Adrián, máximo media página: dónde ayudó más la IA, dónde se equivocó (con al menos un error concreto detectado) y qué haría distinto⟫

---

Declaro que esta bitácora refleja todo el uso de IA que hice en la prueba y que puedo explicar y reproducir cualquier parte de mi entrega.
