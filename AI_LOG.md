# AI_LOG: bitácora de uso de IA

> Registro de cómo usé la IA durante toda la prueba. La evidencia (configuración y sesiones) está en [`ai-evidence/`](ai-evidence/).
> Convención: `⟪Adrián⟫` marca una celda pendiente que escribo yo, no la IA.

## 1. Herramientas y modelos

| Herramienta | Modelo y versión | Modo de uso | Para qué la usé |
|---|---|---|---|
| Claude Code (extensión de VS Code) | Claude Opus 5.5 (`claude-opus-5-5`) ⟪Adrián: confirmar tal como aparece en la herramienta⟫ | Agente en el IDE que edita archivos y ejecuta comandos con permisos; *plan mode*; skills de proyecto (`/xscope`, `/xdesigner`) | Preparación del entorno, transcripción del contexto, skills ⟪ir completando⟫ |

## 2. Registro de interacciones

| # | Parte | Objetivo | Prompt (texto exacto o enlace) | Contexto que le di | Qué devolvió | Qué acepté, corregí o descarté, y por qué | Cómo lo verifiqué |
|---|---|---|---|---|---|---|---|
| 0 | Transversal | Preparación del entorno (antes de la Parte 1) | Sesión de preparación; se publica el resultado, no la conversación. Los artefactos están versionados en [`ai-evidence/config/`](ai-evidence/config/) y en git. | PDF del enunciado y `conversations.json` | Estructura del repo; transcripción del enunciado a [`docs/contexto-abi.md`](docs/contexto-abi.md); [`CLAUDE.md`](CLAUDE.md); skills [`risk-based-testing`](.claude/skills/risk-based-testing/SKILL.md), [`xscope`](.claude/skills/xscope/SKILL.md) y [`xdesigner`](.claude/skills/xdesigner/SKILL.md), basadas en el enfoque ISTQB de pruebas basadas en riesgo y adaptadas a un agente LLM | ⟪Adrián⟫ | ⟪Adrián: p. ej. comparé R1–R10, herramientas, SLA y KB de `contexto-abi.md` contra el PDF⟫ |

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
