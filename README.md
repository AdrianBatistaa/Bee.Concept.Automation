# Abi QA — Certificación del agente de soporte de Panal Market

Prueba técnica **AI Quality Engineer · Bee Concept**. Objetivo: decidir si el agente **Abi `agent-v2.3`** está listo para producción y, si no, qué hay que corregir.

> 🚧 En construcción. Este README se completa al cerrar la Parte 3 (instalación con un solo comando, decisiones, supuestos y limitaciones).

## Estructura

| Ruta | Contenido |
|---|---|
| [`docs/contexto-abi.md`](docs/contexto-abi.md) | Reglas R1–R10, herramientas, SLA y base de conocimiento (transcritas del enunciado) |
| `artifacts/test-strategy-and-design.md` | Entregable de las Partes 1 y 2: estrategia, casos de prueba, defectos, métricas y recomendación |
| `artifacts/` | Salidas intermedias de los agentes y del análisis manual |
| [`data/conversations.json`](data/conversations.json) | Las 10 conversaciones del piloto (T01–T10) |
| [`.claude/skills/`](.claude/skills/) | Agentes de QA usados en la prueba: `xscope` (riesgos), `xdesigner` (casos), `risk-based-testing` (modelo de riesgo) |
| `src/`, `tests/` | Suite de evals (TypeScript + Vitest) |
| `e2e/` | Bonus: prueba de interfaz con Playwright sobre un widget de chat simulado |
| [`AI_LOG.md`](AI_LOG.md) | Bitácora de uso de IA |
| [`ai-evidence/sessions/`](ai-evidence/sessions/) | Evidencia del uso de IA (sesiones exportadas de Claude Code), enlazadas desde `AI_LOG.md` |

## Bitácora de IA

Todo el uso de IA está documentado en **[AI_LOG.md](AI_LOG.md)**.
