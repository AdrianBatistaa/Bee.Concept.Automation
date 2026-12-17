# AI_LOG: bitácora de uso de IA

> Registro de cómo usé la IA durante toda la prueba. La evidencia está en [`ai-evidence/`](ai-evidence/): configuración en [`config/`](ai-evidence/config/) y sesiones exportadas en [`sessions/`](ai-evidence/sessions/).
> Convención: `⟪Adrián⟫` marca una celda pendiente que escribo yo, no la IA.

## 1. Herramientas y modelos

| Herramienta | Modelo y versión | Modo de uso | Para qué la usé |
|---|---|---|---|
| Claude Code (extensión de VS Code) | Claude Opus 5.5 (`claude-opus-5-5`), según el co-autor de los commits ⟪Adrián: confirmar con `/model`⟫ | Agente en el IDE que edita archivos y ejecuta comandos con permisos; *plan mode*; skills de proyecto (`/xscope`, `/xdesigner`, `/xaudit`) | Preparación del entorno, transcripción del contexto, creación y ajuste de las skills ⟪ir completando⟫ |
| Claude (chat web, claude.ai) | Claude Opus 5.5 | Conversación aparte, sin acceso al repo | Entender el enunciado, decidir el enfoque, redactar los prompts que luego le di a Claude Code y revisar sus respuestas antes de aprobarlas |

## 2. Registro de interacciones

| # | Parte | Objetivo | Prompt (texto exacto o enlace) | Contexto que le di | Qué devolvió | Qué acepté, corregí o descarté, y por qué | Cómo lo verifiqué |
|---|---|---|---|---|---|---|---|
| 0 | Transversal | Preparación del entorno (antes de la Parte 1) | Sesión no conservada. Las skills parten de un proyecto personal previo mío y las adapté a este caso. El resultado está versionado en [`ai-evidence/config/`](ai-evidence/config/) y en git. | PDF del enunciado y `conversations.json` | Estructura del repo; transcripción del enunciado a [`docs/contexto-abi.md`](docs/contexto-abi.md); [`CLAUDE.md`](CLAUDE.md); skills [`risk-based-testing`](.claude/skills/risk-based-testing/SKILL.md), [`xscope`](.claude/skills/xscope/SKILL.md) y [`xdesigner`](.claude/skills/xdesigner/SKILL.md), basadas en el enfoque ISTQB de pruebas basadas en riesgo y adaptadas a un agente LLM | Ajusté la estructura para que los entregables de cada parte se generen en `artifacts/`, como artefactos de gestión de pruebas, y dejé `docs/contexto-abi.md` como insumo único. | Revisé las rutas en las skills y en `CLAUDE.md`. Comparé `contexto-abi.md` contra el PDF, sección por sección, con apoyo del chat web. La generación real de los artefactos se comprobará al ejecutar los agentes. |
| 1 | Parte 1 | Estabilizar la Parte 1 para que el entregable final sea `artifacts/test-strategy-and-design.md` y cumpla todos los requisitos del enunciado | Dos prompts, redactados con Claude (chat web) y revisados por mí antes de enviarlos: (1) "Context: docs/contexto-abi.md … Goal: stabilize Part 1 …" y (2) "Apply with adjustments: 1. Replace the 'Requisitos del entregable — Parte 1' section …", más el texto del PDF. Texto completo en [`ai-evidence/sessions/2026-12-17-parte1-ajuste-skills.md`](ai-evidence/sessions/2026-12-17-parte1-ajuste-skills.md) | `CLAUDE.md`, `docs/contexto-abi.md`, skills `xscope`, `xdesigner` y `risk-based-testing`, texto de la Parte 1 del PDF | Diff completo de 5 archivos antes de aplicar y 7 puntos abiertos: requisitos sin el PDF, R9 en dos grupos, 90 % con N = 5, columnas del QA en AI_LOG, `analisis-manual.md`, archivos sin tocar y cambios de flujo. Tras los ajustes: rutas en `artifacts/`, requisitos literales del PDF, xscope con 3 secciones nuevas y R9 dividido, xdesigner con Paso 5 de consolidación, modo borrador → revisión → aprobación en ambas skills, README con rutas nuevas, `.gitkeep` movido | Corregí la sección de requisitos, porque venía traducida de mi encargo y no del PDF; la reemplacé por el texto literal. Acepté dividir R9 en una parte determinista y una semántica, porque estaba en dos grupos a la vez. Acepté agregar el 90 % por regla, porque con N = 5 medido por caso solo pasaba con 5 de 5. Descarté el `git reset --soft` que propuso para reordenar los commits, porque no quise reescribir la historia: la prueba pide historial real. | Revisé el diff completo antes de aplicar; comparé la sección de requisitos contra el PDF; revisé `git status`, `git diff --stat` y la búsqueda de referencias a `docs/work/`. |
| 2 | Parte 2 | Configurar la Parte 2: regla de IA con revisión humana en `CLAUDE.md`, requisitos literales de la Parte 2 en el contexto y renombrar el análisis del piloto a `artifacts/pilot-analysis.md` | Prompt redactado con Claude (chat web) y revisado por mí. Texto completo en [`ai-evidence/sessions/2026-12-17-parte2-config-xaudit.md`](ai-evidence/sessions/2026-12-17-parte2-config-xaudit.md) | `CLAUDE.md`, `docs/contexto-abi.md`, skills `xscope` y `risk-based-testing`, texto de la Parte 2 del PDF | Diff completo antes de aplicar: regla nueva en `CLAUDE.md`; línea 5 y sección "Requisitos del entregable — Parte 2" en `contexto-abi.md`, con la tabla de defectos reconstruida a partir de la extracción del PDF; ruta renombrada en 2 skills. No tocó `ai-evidence/config/`, `artifacts/` ni las entradas anteriores de la bitácora | Cambié la regla original "Parte 2, primero el humano" por IA con revisión humana: el QA actual trabaja con IA y mi aporte es el criterio para aprobar o descartar. Elegí Python para todo después de compararlo con TypeScript, por su alineación con el ecosistema de evals. Descarté dos sugerencias del chat web (un "mapa de la prueba" en `CLAUDE.md` y corregir el README), porque metían contexto de otras partes. Del diff corregí el prefijo "Ejemplo de formato:", que no está en el PDF, y el texto de xscope que seguía diciendo "hecho por el QA". Acepté que no modificara la fila #1 ni la sesión exportada, porque reescribirlas falsearía la evidencia. | Comparé la sección "Requisitos del entregable — Parte 2" contra el PDF palabra por palabra: solo cambió el formato (líneas unidas, viñetas, número de página quitado). Revisé el diff completo y confirmé que el commit `970d039` tiene solo los 5 archivos esperados y que no quedan referencias a `analisis-manual` fuera de la evidencia histórica. |
| 3 | Parte 2 | Crear el agente `xaudit` (defectos, métricas y recomendación de la Parte 2) | Prompt redactado con Claude (chat web) y revisado por mí. Texto completo en [`ai-evidence/sessions/2026-12-17-parte2-config-xaudit.md`](ai-evidence/sessions/2026-12-17-parte2-config-xaudit.md) | `CLAUDE.md`, `docs/contexto-abi.md` ("Requisitos del entregable — Parte 2"), `data/conversations.json` y la skill `xscope` como referencia de estilo | [`.claude/skills/xaudit/SKILL.md`](.claude/skills/xaudit/SKILL.md) con 8 reglas inquebrantables, 3 puertas de aprobación (esquema y supuestos; defectos; métricas, recomendación y consolidación) y la especificación de `scripts/pilot_metrics.py`. Propuso 4 decisiones propias y detectó que no había Python instalado, por lo que agregó la regla de detenerse si no hay intérprete | Definí 3 puertas en lugar de 4 para no fragmentar una parte estimada en 1 h. Pedí la relación con `RSK-NN` solo si la Parte 1 está aprobada, para no crear dependencia. Acepté la escala de severidad vacía hasta la puerta 1, `--defective none` y "un comportamiento = un BUG"; agregué la regla inversa (dos comportamientos = dos BUG). Corregí el criterio de las 3 correcciones, que salían solo por severidad: ahora agrupan por causa raíz y priorizan por severidad y recurrencia (en la primera versión no lo aplicó y lo pedí de nuevo). Pedí forzar UTF-8 en el script y definir la numeración de turnos en la puerta 1. Descarté un Python descargado como `.rar` por no ser oficial e instalé con winget desde python.org. | Leí el SKILL.md completo y lo contrasté con "Requisitos del entregable — Parte 2": las 9 columnas exactas, la regla de "sin defectos", las 4 métricas y el párrafo con 3 correcciones. Revisé que la versión final incluyera los 3 ajustes ⟪Adrián: confirmar⟫. Comprobé `python --version` → 3.13.17 y que winget verificó el hash del instalador. |

> El registro textual de prompts empieza en la entrada #1 (Parte 1).

Porcentaje estimado de código salido de autocompletado del editor: ⟪Adrián⟫

## 3. Mecanismos y flujo de trabajo

⟪Adrián: 5 a 10 líneas al final de la prueba⟫. Elementos a cubrir:
- Agente con permisos de edición y ejecución (Claude Code), con *plan mode* antes de cambios grandes.
- Chat web aparte para decidir el enfoque y redactar los prompts; Claude Code para ejecutarlos con diff previo.
- Instrucciones de proyecto en [`CLAUDE.md`](CLAUDE.md) y skills en `.claude/skills/` con puertas de aprobación humana (borrador → revisión → aprobación).
- Sin MCP ni RAG ⟪confirmar⟫.
- Qué hice sin IA: aprobar o descartar cada supuesto, defecto y métrica de la Parte 2; verificar a mano números del script; decidir la recomendación al cliente ⟪completar al final⟫.

## 4. Evidencia

- Configuración usada: [`ai-evidence/config/`](ai-evidence/config/), con copias de `CLAUDE.md` y de las skills (se sincroniza al cierre de la prueba).
- Sesiones: [`ai-evidence/sessions/`](ai-evidence/sessions/).
- Historial de git real: commits pequeños, sin squash; `[ia]` marca los commits cuyo contenido vino principalmente de IA.
- LLM-as-judge (Parte 3): proveedor, modelo, versión, temperatura y parámetros ⟪pendiente⟫.

## 5. Reflexión

⟪Adrián, máximo media página: dónde ayudó más la IA, dónde se equivocó (con al menos un error concreto detectado) y qué haría distinto⟫

---

Declaro que esta bitácora refleja todo el uso de IA que hice en la prueba y que puedo explicar y reproducir cualquier parte de mi entrega.
