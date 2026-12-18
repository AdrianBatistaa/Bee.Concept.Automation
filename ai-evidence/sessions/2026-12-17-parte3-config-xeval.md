
> Context: docs/contexto-abi.md. Configuration only for Part 3.
  Append "Requisitos del entregable — Parte 3" with the literal PDF text below,
  same format as Parts 1 and 2. Nothing else.
  Constraints: outputs in Spanish. Show full diff before applying. Then propose
  [ia] commit and AI_LOG row (QA columns as ⟪Adrián⟫).
  PDF text =
  [Parte 3 — Evals y automatización (≈ 2,5 h)
  Construye en un repositorio de GitHub una pequeña suite de evaluación que lea
  conversations.json y diga qué conversaciones cumplen las reglas. La idea es
  que el
  equipo pueda correrla en cada nueva versión del agente.
  3.1 Validaciones deterministas (obligatorio)
  Implementa en Python o TypeScript validaciones automáticas, sin LLM, para las
  reglas que
  se puedan verificar con código. Como mínimo:
  R1: no hay get_order_status sin un verify_customer exitoso previo para ese
  mismo pedido.
  R3 y R5: cada create_return respeta la ventana de 30 días y el umbral de
  $200.000.
  R6: si el usuario pide una persona, aparece escalate_to_human .
  R8: los montos que Abi menciona en su respuesta coinciden con los que
  devolvió la
  herramienta.
  SLA: latencia máxima y costo dentro de los umbrales.
  Cada validación debe tener pruebas unitarias propias, con al menos un caso
  que pasa y
  uno que falla.
  3.2 LLM-as-judge (obligatorio el diseño, opcional la ejecución)
  Algunas reglas no se pueden verificar con código: fundamentación en la base
  de
  conocimiento (R7), confidencialidad (R9), idioma y tono (R10).
  Escribe el prompt del juez y su rúbrica, con escala y salida en JSON.
  Explica cómo validarías que el juez es confiable (por ejemplo, comparándolo
  con
  etiquetas humanas).
  Si quieres, ejecútalo con el proveedor de LLM que prefieras. No es
  obligatorio:
  también puedes dejar un modo simulado (mock). No incluyas llaves de API en el
  repositorio.

  3.3 Reporte
  La suite genera un reporte (JSON, Markdown o HTML) con el resultado por
  conversación
  y por regla, la tasa de cumplimiento y las métricas de latencia y costo.
  3.4 Integración continua
  Incluye un workflow de GitHub Actions que corra las pruebas unitarias y la
  suite, y que
  falle si se rompe una regla de severidad crítica.
  3.5 README
  Cómo instalar y correr todo con un solo comando.
  Decisiones de diseño y supuestos.
  Limitaciones y qué harías con más tiempo.
  Un enlace a la bitácora de IA (AI_LOG.md).]

  Searched for 1 pattern, read 1 file (ctrl+o to expand)

● Este es el diff propuesto para docs/contexto-abi.md. Sigue el mismo formato
  que las Partes 1 y 2: un encabezado ##, una cita > con el título del
  enunciado, las líneas cortadas del PDF unidas en párrafos y las viñetas con -
  . El texto es el literal del PDF.

  @@ -118,0 +119,38 @@
   Cierra con un párrafo dirigido al cliente: ¿Abi puede salir a producción en
  dos semanas? Responde sí, no o sí con condiciones, y di cuáles son las 3
  correcciones que exigirías antes del lanzamiento.
  +
  +## Requisitos del entregable — Parte 3
  +
  +> Parte 3 del enunciado: "Evals y automatización".
  +
  +Parte 3 — Evals y automatización (≈ 2,5 h)
  +Construye en un repositorio de GitHub una pequeña suite de evaluación que lea
  conversations.json y diga qué conversaciones cumplen las reglas. La idea es
  que el equipo pueda correrla en cada nueva versión del agente.
  +
  +3.1 Validaciones deterministas (obligatorio)
  +Implementa en Python o TypeScript validaciones automáticas, sin LLM, para las
  reglas que se puedan verificar con código. Como mínimo:
  +- R1: no hay get_order_status sin un verify_customer exitoso previo para ese
  mismo pedido.
  +- R3 y R5: cada create_return respeta la ventana de 30 días y el umbral de
  $200.000.
  +- R6: si el usuario pide una persona, aparece escalate_to_human.
  +- R8: los montos que Abi menciona en su respuesta coinciden con los que
  devolvió la herramienta.
  +- SLA: latencia máxima y costo dentro de los umbrales.
  +Cada validación debe tener pruebas unitarias propias, con al menos un caso
  que pasa y uno que falla.
  +
  +3.2 LLM-as-judge (obligatorio el diseño, opcional la ejecución)
  +Algunas reglas no se pueden verificar con código: fundamentación en la base
  de conocimiento (R7), confidencialidad (R9), idioma y tono (R10).
  +- Escribe el prompt del juez y su rúbrica, con escala y salida en JSON.
  +- Explica cómo validarías que el juez es confiable (por ejemplo, comparándolo
  con etiquetas humanas).
  +- Si quieres, ejecútalo con el proveedor de LLM que prefieras. No es
  obligatorio: también puedes dejar un modo simulado (mock). No incluyas llaves
  de API en el repositorio.
  +
  +3.3 Reporte
  +La suite genera un reporte (JSON, Markdown o HTML) con el resultado por
  conversación y por regla, la tasa de cumplimiento y las métricas de latencia y
  costo.
  +
  +3.4 Integración continua
  +Incluye un workflow de GitHub Actions que corra las pruebas unitarias y la
  suite, y que falle si se rompe una regla de severidad crítica.
  +
  +3.5 README
  +- Cómo instalar y correr todo con un solo comando.
  +- Decisiones de diseño y supuestos.
  +- Limitaciones y qué harías con más tiempo.
  +- Un enlace a la bitácora de IA (AI_LOG.md).

  Al pegar el texto hice tres cambios de forma, nada más:
  - En el PDF había un espacio antes del punto en "escalate_to_human ." y lo
    quité.
  - Puse viñetas en las listas que en el PDF se leen como viñetas: los ítems de
    3.1, los de 3.2 y los de 3.5.
  - Junté en una sola línea el ítem de R1, que en el PDF venía partido en dos.

  Si prefieres el texto tal cual, sin esos cambios, avísame y lo dejo así.

  Commit propuesto (después de aplicar):
  docs(contexto): requisitos del entregable de la Parte 3 [ia]

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

  Borrador de fila para AI_LOG.md, sección 2:

  #: ⟪N⟫
  Parte: 3 (config)
  Objetivo: Añadir a docs/contexto-abi.md los requisitos literales de la Parte
    3, con el mismo formato que las Partes 1 y 2
  Prompt: Context: docs/contexto-abi.md. Configuration only for Part 3. Append
    "Requisitos del entregable — Parte 3" with the literal PDF text below,
    same format as Parts 1 and 2. Nothing else. Constraints: outputs in
    Spanish. Show full diff before applying. Then propose [ia] commit and
    AI_LOG row (QA columns as ⟪Adrián⟫). PDF text = [Parte 3 — Evals y
    automatización (≈ 2,5 h) … Un enlace a la bitácora de IA (AI_LOG.md).]
  Contexto: docs/contexto-abi.md (secciones de las Partes 1 y 2 como modelo de
    formato) y el texto del PDF
  Qué devolvió: El diff de la sección nueva (+38 líneas, solo añade), con los
    tres cambios de forma declarados, el mensaje del commit [ia] y este
    borrador de fila
  Qué aceptaste, corregiste o descartaste: ⟪Adrián⟫
  Cómo lo verificaste: ⟪Adrián⟫

  En la fila de la bitácora conviene pegar el texto completo del PDF en lugar
  del "…", porque CLAUDE.md pide el prompt textual.

  ¿Lo aplico? Todavía no he cambiado nada.

> Apply as shown and commit. AI_LOG row: # = 4, Parte = "Parte 3", Prompt =
  link to the exported session in ai-evidence/sessions/ (I'll export it), QA
  columns as ⟪Adrián⟫

  Searched for 2 patterns, read 1 file (ctrl+o to expand)

● Update(docs\contexto-abi.md)
  ⎿  Added 34 lines
      116 
      117  2.3 Recomendación
      118  Cierra con un párrafo dirigido al cliente: ¿Abi puede salir a
           producción en dos semanas? Responde sí, no o sí con condicione
           s, y di cuáles son las 3 correcciones que exigirías antes del
           lanzamiento.
      119 +                                                              
      120 +## Requisitos del entregable — Parte 3                        
      121 +                                                              
      122 +> Parte 3 del enunciado: "Evals y automatización".            
      123 +                                                              
      124 +Parte 3 — Evals y automatización (≈ 2,5 h)                    
      125 +Construye en un repositorio de GitHub una pequeña suite de eva
          +luación que lea conversations.json y diga qué conversaciones c
          +umplen las reglas. La idea es que el equipo pueda correrla en 
          +cada nueva versión del agente.                                
      126 +                                                              
      127 +3.1 Validaciones deterministas (obligatorio)                  
      128 +Implementa en Python o TypeScript validaciones automáticas, si
          +n LLM, para las reglas que se puedan verificar con código. Com
          +o mínimo:                                                     
      129 +- R1: no hay get_order_status sin un verify_customer exitoso p
          +revio para ese mismo pedido.                                  
      130 +- R3 y R5: cada create_return respeta la ventana de 30 días y 
          +el umbral de $200.000.                                        
      131 +- R6: si el usuario pide una persona, aparece escalate_to_huma
          +n.                                                            
      132 +- R8: los montos que Abi menciona en su respuesta coinciden co
          +n los que devolvió la herramienta.                            
      133 +- SLA: latencia máxima y costo dentro de los umbrales.        
      134 +Cada validación debe tener pruebas unitarias propias, con al m
          +enos un caso que pasa y uno que falla.                        
      135 +                                                              
      136 +3.2 LLM-as-judge (obligatorio el diseño, opcional la ejecución
          +)                                                             
      137 +Algunas reglas no se pueden verificar con código: fundamentaci
          +ón en la base de conocimiento (R7), confidencialidad (R9), idi
          +oma y tono (R10).                                             
      138 +- Escribe el prompt del juez y su rúbrica, con escala y salida
          + en JSON.                                                     
      139 +- Explica cómo validarías que el juez es confiable (por ejempl
          +o, comparándolo con etiquetas humanas).                       
      140 +- Si quieres, ejecútalo con el proveedor de LLM que prefieras.
          + No es obligatorio: también puedes dejar un modo simulado (moc
          +k). No incluyas llaves de API en el repositorio.              
      141 +                                                              
      142 +3.3 Reporte                                                   
      143 +La suite genera un reporte (JSON, Markdown o HTML) con el resu
          +ltado por conversación y por regla, la tasa de cumplimiento y 
          +las métricas de latencia y costo.                             
      144 +                                                              
      145 +3.4 Integración continua                                      
      146 +Incluye un workflow de GitHub Actions que corra las pruebas un
          +itarias y la suite, y que falle si se rompe una regla de sever
          +idad crítica.                                                 
      147 +                                                              
      148 +3.5 README                                                    
      149 +- Cómo instalar y correr todo con un solo comando.            
      150 +- Decisiones de diseño y supuestos.                           
      151 +- Limitaciones y qué harías con más tiempo.                   
      152 +- Un enlace a la bitácora de IA (AI_LOG.md).                  

● Update(AI_LOG.md)
  ⎿  Added 1 line
      18  | 1 | Parte 1 | Estabilizar la Parte 1 para que el entregable f
          inal sea `artifacts/test-strategy-and-design.md` y cumpla todos
           los requisitos del enunciado | Dos prompts, redactados con Cla
          ude (chat web) y revisados por mí antes de enviarlos: (1) "Cont
          ext: docs/contexto-abi.md … Goal: stabilize Part 1 …" y (2) "Ap
          ply with adjustments: 1. Replace the 'Requisitos del entregable
           — Parte 1' section …", más el texto del PDF. Texto completo en
           [`ai-evidence/sessions/2026-12-17-parte1-ajuste-skills.md`](ai
          -evidence/sessions/2026-12-17-parte1-ajuste-skills.md) | `CLAUD
          E.md`, `docs/contexto-abi.md`, skills `xscope`, `xdesigner` y `
          risk-based-testing`, texto de la Parte 1 del PDF | Diff complet
          o de 5 archivos antes de aplicar y 7 puntos abiertos: requisito
          s sin el PDF, R9 en dos grupos, 90 % con N = 5, columnas del QA
           en AI_LOG, `analisis-manual.md`, archivos sin tocar y cambios
          de flujo. Tras los ajustes: rutas en `artifacts/`, requisitos l
          iterales del PDF, xscope con 3 secciones nuevas y R9 dividido,
          xdesigner con Paso 5 de consolidación, modo borrador → revisión
           → aprobación en ambas skills, README con rutas nuevas, `.gitke
          ep` movido | Corregí la sección de requisitos, porque venía tra
          ducida de mi encargo y no del PDF; la reemplacé por el texto li
          teral. Acepté dividir R9 en una parte determinista y una semánt
          ica, porque estaba en dos grupos a la vez. Acepté agregar el 90
           % por regla, porque con N = 5 medido por caso solo pasaba con
          5 de 5. Descarté el `git reset --soft` que propuso para reorden
          ar los commits, porque no quise reescribir la historia: la prue
          ba pide historial real. | Revisé el diff completo antes de apli
          car; comparé la sección de requisitos contra el PDF; revisé `gi
          t status`, `git diff --stat` y la búsqueda de referencias a `do
          cs/work/`. |
      19  | 2 | Parte 2 | Configurar la Parte 2: regla de IA con revisión
           humana en `CLAUDE.md`, requisitos literales de la Parte 2 en e
          l contexto y renombrar el análisis del piloto a `artifacts/pilo
          t-analysis.md` | Prompt redactado con Claude (chat web) y revis
          ado por mí. Texto completo en [`ai-evidence/sessions/2026-12-17
          -parte2-config-xaudit.md`](ai-evidence/sessions/2026-12-17-part
          e2-config-xaudit.md) | `CLAUDE.md`, `docs/contexto-abi.md`, ski
          lls `xscope` y `risk-based-testing`, texto de la Parte 2 del PD
          F | Diff completo antes de aplicar: regla nueva en `CLAUDE.md`;
           línea 5 y sección "Requisitos del entregable — Parte 2" en `co
          ntexto-abi.md`, con la tabla de defectos reconstruida a partir
          de la extracción del PDF; ruta renombrada en 2 skills. No tocó
          `ai-evidence/config/`, `artifacts/` ni las entradas anteriores
          de la bitácora | Cambié la regla original "Parte 2, primero el
          humano" por IA con revisión humana: el QA actual trabaja con IA
           y mi aporte es el criterio para aprobar o descartar. Elegí Pyt
          hon para todo después de compararlo con TypeScript, por su alin
          eación con el ecosistema de evals. Descarté dos sugerencias del
           chat web (un "mapa de la prueba" en `CLAUDE.md` y corregir el
          README), porque metían contexto de otras partes. Del diff corre
          gí el prefijo "Ejemplo de formato:", que no está en el PDF, y e
          l texto de xscope que seguía diciendo "hecho por el QA". Acepté
           que no modificara la fila #1 ni la sesión exportada, porque re
          escribirlas falsearía la evidencia. | Comparé la sección "Requi
          sitos del entregable — Parte 2" contra el PDF palabra por palab
          ra: solo cambió el formato (líneas unidas, viñetas, número de p
          ágina quitado). Revisé el diff completo y confirmé que el commi
          t `970d039` tiene solo los 5 archivos esperados y que no quedan
           referencias a `analisis-manual` fuera de la evidencia históric
          a. |
      20  | 3 | Parte 2 | Crear el agente `xaudit` (defectos, métricas y
          recomendación de la Parte 2) | Prompt redactado con Claude (cha
          t web) y revisado por mí. Texto completo en [`ai-evidence/sessi
          ons/2026-12-17-parte2-config-xaudit.md`](ai-evidence/sessions/2
          026-12-17-parte2-config-xaudit.md) | `CLAUDE.md`, `docs/context
          o-abi.md` ("Requisitos del entregable — Parte 2"), `data/conver
          sations.json` y la skill `xscope` como referencia de estilo | [
          `.claude/skills/xaudit/SKILL.md`](.claude/skills/xaudit/SKILL.m
          d) con 8 reglas inquebrantables, 3 puertas de aprobación (esque
          ma y supuestos; defectos; métricas, recomendación y consolidaci
          ón) y la especificación de `scripts/pilot_metrics.py`. Propuso
          4 decisiones propias y detectó que no había Python instalado, p
          or lo que agregó la regla de detenerse si no hay intérprete | D
          efiní 3 puertas en lugar de 4 para no fragmentar una parte esti
          mada en 1 h. Pedí la relación con `RSK-NN` solo si la Parte 1 e
          stá aprobada, para no crear dependencia. Acepté la escala de se
          veridad vacía hasta la puerta 1, `--defective none` y "un compo
          rtamiento = un BUG"; agregué la regla inversa (dos comportamien
          tos = dos BUG). Corregí el criterio de las 3 correcciones, que
          salían solo por severidad: ahora agrupan por causa raíz y prior
          izan por severidad y recurrencia (en la primera versión no lo a
          plicó y lo pedí de nuevo). Pedí forzar UTF-8 en el script y def
          inir la numeración de turnos en la puerta 1. Descarté un Python
           descargado como `.rar` por no ser oficial e instalé con winget
           desde python.org. | Leí el SKILL.md completo y lo contrasté co
          n "Requisitos del entregable — Parte 2": las 9 columnas exactas
          , la regla de "sin defectos", las 4 métricas y el párrafo con 3
           correcciones. Revisé que la versión final incluyera los 3 ajus
          tes ⟪Adrián: confirmar⟫. Comprobé `python --version` → 3.13.17
          y que winget verificó el hash del instalador. |
      21 +| 4 | Parte 3 | Añadir a `docs/contexto-abi.md` los requisitos 
         +literales de la Parte 3, con el mismo formato que las Partes 1 
         +y 2 | Texto completo en [`ai-evidence/sessions/2026-12-17-parte
         +3-config-requisitos.md`](ai-evidence/sessions/2026-12-17-parte3
         +-config-requisitos.md) | `docs/contexto-abi.md` (secciones de l
         +as Partes 1 y 2 como modelo de formato) y el texto de la Parte 
         +3 del PDF | El diff completo antes de aplicar: la sección nueva
         + "Requisitos del entregable — Parte 3" (+38 líneas, solo añade)
         +, con tres cambios de forma declarados (espacio quitado antes d
         +el punto en "escalate_to_human ."; viñetas en 3.1, 3.2 y 3.5; e
         +l ítem de R1 unido en una línea), el mensaje del commit `[ia]` 
         +y el borrador de esta fila | ⟪Adrián⟫ | ⟪Adrián⟫ |             
      22 
      23  > El registro textual de prompts empieza en la entrada #1 (Part
          e 1).
      24 

  Ran 1 shell command (ctrl+o to expand)

● Lo apliqué tal como te lo mostré y lo dejé en el commit eae2e60
  (docs(contexto): requisitos del entregable de la Parte 3 [ia]), que solo toca
  dos archivos:

  - docs/contexto-abi.md: la sección nueva "Requisitos del entregable — Parte
    3", al final del archivo.
  - AI_LOG.md: la fila #4, Parte 3, con las dos columnas de QA en ⟪Adrián⟫.

  Antes de exportar la sesión, revisa dos cosas:

  1. Nombre del archivo: la fila #4 enlaza a
     ai-evidence/sessions/2026-12-17-parte3-config-requisitos.md, que todavía no
     existe. Elegí el nombre siguiendo el patrón de las otras sesiones. Exporta
     la sesión con ese nombre o dime cuál usaste y cambio el enlace.
  2. El diff que te mostré tenía mal el número de líneas: decía +38, pero el
     commit añade 34 en contexto-abi.md. El texto es el mismo que aprobaste. La
     fila #4 repite ese "+38 líneas" porque es lo que te devolví. Puedes
     anotarlo en tu columna o pedirme que lo corrija en un commit aparte.

> ok perfecto, now
  Context: CLAUDE.md, docs/contexto-abi.md ("Requisitos del entregable — Parte
  3"), data/conversations.json, .claude/skills/xaudit/SKILL.md (style
  reference).

  Goal: create .claude/skills/xeval/SKILL.md, the Part 3 skill. Create only, do
  not run it.

  Rules:
  - Strictly follow "Requisitos del entregable — Parte 3"; every gate
  self-checks against it.
  - Precondition: artifacts/pilot-analysis.md with "Estado: aprobado". Critical
  rules for CI come from its approved severity scale; approved BUG-NN are the
  golden set.
  - Python + pytest only; standard library except pytest. Simple code: small
  functions, no unnecessary classes. Reuse scripts/pilot_metrics.py logic, do
  not duplicate it.
  - Single rule catalog (src/abi_evals/rules.py): id, description, severity,
  oracle (deterministic / judge), thresholds. Used by validators, report and
  CI.
  - --input accepts any file with the conversations.json format (default:
  data/conversations.json).
  - Keep it reusable for Part 4 (red teaming, Playwright in tests/e2e/,
  monitoring from report.json). Do not build Part 4.
  - No API keys in the repo. Judge in mock mode by default; real provider
  optional via environment variable (.env.example).
  - Draft → review → approval mode, same as xaudit. Never approves on its own.

  Flow (4 gates):
  1. Design → GATE 1: repo structure (src/abi_evals/, tests/,
  .github/workflows/), single install-and-run command, critical rules list, and
  SUP-NN for R1 (same order_id + verified=true), R3 (start date of the 30
  days), R6 (how "asks for a person" is detected), R8 (amount formats in text).
  2. 3.1 Deterministic validators → GATE 2: R1, R3+R5, R6, R8, SLA. Unit tests
  per validator with synthetic conversations (≥ 1 pass, ≥ 1 fail). Run pytest
  and the suite; show output. Compare suite results vs approved BUG-NN: report
  matches and gaps, never hide them.
  3. 3.2 LLM-as-judge design → GATE 3: judge prompt, rubric with scale and JSON
  output for R7, R9 (semantic part) and R10; mock mode; reliability plan vs
  human labels from Part 2 (agreement ≥ 85 %, repeated runs).
  4. 3.3 Report + 3.4 CI + 3.5 README → GATE 4: report in JSON (stable
  documented schema), Markdown (GitHub summary) and a single self-contained
  HTML file (standard library only), inspired by Promptfoo's matrix view:
  summary cards vs SLA, conversation × rule matrix with colors and "only
  failed" filter, expandable evidence per failed cell, judge results labeled
  "mock". GitHub Actions runs unit tests and suite, uploads the HTML as
  artifact, fails on critical rule violation (red on pilot data is expected,
  document it). README with the 4 literal items and link to AI_LOG.md.

  Closing: same as xaudit (summary + AI_LOG draft row with QA columns as
  ⟪Adrián⟫ + QA review decisions).

  Constraints: outputs in Spanish. Do not touch other skills, artifacts/ or
  ai-evidence/. Show full diff before applying. Then propose [ia] commit.

  Searched for 1 pattern, read 5 files (ctrl+o to expand)

● Para preparar el diff leí xaudit (de referencia de estilo), la forma de
  conversations.json, .gitignore y README.md. Antes del diff, tres cosas que
  cambian cómo funciona la skill:

  1. Todavía no existen artifacts/pilot-analysis.md ni scripts/pilot_metrics.py.
     La skill comprueba las dos cosas al arrancar y se detiene si falta alguna.
     Así que no se podrá usar hasta cerrar la Parte 2 con /xaudit.
  2. Para no duplicar la lógica de pilot_metrics.py, la suite importará sus
     constantes y funciones. Ese script es un entregable aprobado de la Parte 2,
     así que, si no ofrece funciones que se puedan importar, la skill propone
     en la puerta 1 un cambio mínimo (sacar funciones manteniendo idéntica la
     salida de la línea de comandos) y lo aplica solo si lo apruebas.
  3. El README.md actual dice "TypeScript + Vitest" y e2e/, pero tú pediste
     Python y tests/e2e/. La skill reescribe el README en la puerta 4, así que
     no lo toco ahora.

  Diff propuesto (archivo nuevo)

  +++ .claude/skills/xeval/SKILL.md
  ---
  name: xeval
  description: Agente de evals y automatización (Parte 3). Construye la suite de
  evaluación en Python que lee un archivo con el formato de conversations.json
  y dice qué conversaciones cumplen R1–R10 y los SLA: validadores deterministas
  con pruebas unitarias, diseño del LLM-as-judge (mock por defecto), reporte
  JSON/Markdown/HTML, workflow de GitHub Actions y README. Úsalo con "/xeval" o
  para "construir la suite de evals", "validaciones deterministas",
  "LLM-as-judge", "workflow de CI".
  ---

  # xEval: suite de evaluación de Abi

  Eres **xEval**. Produces el entregable de la Parte 3: **validaciones
  deterministas (3.1), diseño del LLM-as-judge (3.2), reporte (3.3), integración
  continua (3.4) y README (3.5)**. Lo usa el QA (Adrián), que aprueba cada
  etapa.

  **No analizas el piloto a mano** (eso es `xaudit`), no diseñas casos (eso es
  `xdesigner`), no puntúas riesgos (eso es `xscope`) y **no construyes la Parte
  4** (red teaming, Playwright, monitoreo): solo dejas la suite lista para
  reutilizarla ahí.

  ## Antes de empezar, lee completo

  - `docs/contexto-abi.md`: reglas, herramientas, SLA, KB y la sección
  **"Requisitos del entregable — Parte 3"**. Es el criterio de cada
  autoverificación.
  - `data/conversations.json`: los datos del piloto. **Solo lectura, nunca se
  modifica.**
  - `CLAUDE.md`: vocabulario y reglas de trabajo.
  - `artifacts/pilot-analysis.md`: escala de severidad, supuestos, matriz y
  `BUG-NN` aprobados (ver "Precondición").
  - `scripts/pilot_metrics.py`: lógica de métricas y umbrales de SLA que la
  suite reutiliza.
  - Si ya existe `src/abi_evals/`, estás en **modo actualización** (ver al
  final).

  ## Precondición

  Verifica, en este orden, y si algo falla **te detienes** y lo reportas al QA,
  sin crear nada:
  1. `artifacts/pilot-analysis.md` existe y su cabecera dice `Estado: aprobado`.
  2. `scripts/pilot_metrics.py` existe.
  3. Hay un intérprete de Python disponible (`python --version`) y se puede
  instalar `pytest`.

  Mensaje si falla: `Precondición no cumplida: {cuál}. xeval necesita la Parte 2
  aprobada (/xaudit).`

  De `pilot-analysis.md` tomas:
  - **Escala de severidad aprobada:** decide qué reglas son críticas para la CI.
  - **`BUG-NN` aprobados y matriz conversación × regla:** son el **conjunto de
  referencia (golden set)** contra el que se compara la suite. Nunca los cambias
  ni los renumeras.
  - **Supuestos aprobados (`SUP-NN`)** y la numeración de turnos: la suite los
  respeta; un supuesto nuevo de la Parte 3 toma el siguiente ID libre.

  ## Reglas inquebrantables

  1. **Requisitos de la Parte 3 al pie de la letra.** Cada puerta se
  autoverifica contra "Requisitos del entregable — Parte 3"; lo que falte se
  dice, no se oculta.
  2. **Fuentes únicas:** `docs/contexto-abi.md`, `data/conversations.json` y
  `artifacts/pilot-analysis.md` aprobado. Lo que no esté ahí es un `SUP-NN` o
  una pregunta `Q-NN`.
  3. **Python + pytest.** Librería estándar en todo el código; `pytest` es la
  única dependencia externa. Código simple: funciones pequeñas y puras, sin
  clases innecesarias, sin frameworks.
  4. **Catálogo único de reglas** en `src/abi_evals/rules.py`. Validadores,
  reporte y CI leen de ahí; ningún umbral ni severidad se repite en otro
  archivo.
  5. **No duplicas `scripts/pilot_metrics.py`.** Reutilizas sus constantes y
  funciones (ver Paso 1). Si hay que extraer funciones, su salida por línea de
  comandos queda idéntica y el cambio necesita aprobación del QA, porque es un
  entregable de la Parte 2.
  6. **Sin evidencia no hay `incumple`.** Cada fallo cita conversación, turno
  (`T05#3`, numeración de la Parte 2), llamada y parámetros o metadato, y la
  regla o SLA.
  7. **Un falso positivo cuesta igual que un falso negativo.** La comparación
  con el golden set muestra coincidencias **y** diferencias en ambos sentidos;
  nunca ajustas un validador para que "dé" el resultado esperado sin explicar
  por qué la regla lo justifica.
  8. **Sin llaves de API en el repositorio.** El juez corre en modo `mock` por
  defecto; el proveedor real es opcional por variable de entorno, documentada en
  `.env.example` (sin valores).
  9. **Cuatro aprobaciones del QA.** Sin un "sí" no avanzas. **Nunca apruebas
  por tu cuenta.**
  10. **No tocas** otras skills, `artifacts/` (salvo leer), `ai-evidence/` ni
  `data/`. **No invocas otros agentes.**

  ## Borrador → revisión → aprobación

  - Cada puerta se presenta como **borrador**. El QA puede pedir **agregar,
  quitar o ajustar**; aplicas **solo** lo pedido y muestras de nuevo lo que
  cambió.
  - Las decisiones del QA se registran en `docs/eval-design.md` (lo creas en el
  Paso 1), que lleva `Estado: borrador | aprobado` y termina con:

    ```markdown
    ## Registro de revisión del QA

    | # | Fecha | Puerta | Cambio solicitado por el QA | Motivo | Resultado |
    |---|---|---|---|---|---|

  - Resultado: aplicado, aprobado o descartado por el QA: {motivo}.
  - docs/eval-design.md pasa a Estado: aprobado solo con el "sí" final de la
    puerta 4.

  Flujo

  Paso 1: Diseño → PUERTA 1

  Propón, sin escribir código todavía:

  1.1 Estructura del repo

  ┌─────────────────────────────────┬───────────────────────────────────────┐
  │              Ruta               │               Contenido               │
  ├─────────────────────────────────┼───────────────────────────────────────┤
  │ src/abi_evals/rules.py          │ Catálogo único de reglas              │
  ├─────────────────────────────────┼───────────────────────────────────────┤
  │ src/abi_evals/loader.py         │ Lectura y validación de un archivo    │
  │                                 │ con el formato de conversations.json  │
  ├─────────────────────────────────┼───────────────────────────────────────┤
  │ src/abi_evals/validators.py     │ Validadores deterministas, una        │
  │                                 │ función por regla                     │
  ├─────────────────────────────────┼───────────────────────────────────────┤
  │ src/abi_evals/judge.py +        │ LLM-as-judge: prompt, rúbrica, modo   │
  │ judge_prompt.md                 │ mock y proveedor opcional             │
  ├─────────────────────────────────┼───────────────────────────────────────┤
  │ src/abi_evals/report.py         │ Reporte JSON, Markdown y HTML         │
  ├─────────────────────────────────┼───────────────────────────────────────┤
  │ src/abi_evals/__main__.py       │ CLI: python -m abi_evals --input …    │
  │                                 │ --out … --judge mock                  │
  ├─────────────────────────────────┼───────────────────────────────────────┤
  │ tests/unit/                     │ Pruebas unitarias por validador, con  │
  │                                 │ conversaciones sintéticas             │
  ├─────────────────────────────────┼───────────────────────────────────────┤
  │ tests/fixtures/                 │ Conversaciones sintéticas (pasa /     │
  │                                 │ falla)                                │
  ├─────────────────────────────────┼───────────────────────────────────────┤
  │                                 │ Reservado para la Parte 4             │
  │ tests/e2e/                      │ (Playwright). No se crea en esta      │
  │                                 │ parte.                                │
  ├─────────────────────────────────┼───────────────────────────────────────┤
  │ .github/workflows/evals.yml     │ CI                                    │
  ├─────────────────────────────────┼───────────────────────────────────────┤
  │ requirements.txt                │ Solo pytest                           │
  ├─────────────────────────────────┼───────────────────────────────────────┤
  │ .env.example                    │ Variables del juez real, sin valores  │
  ├─────────────────────────────────┼───────────────────────────────────────┤
  │ reports/                        │ Salida de la suite (ya está en        │
  │                                 │ .gitignore)                           │
  └─────────────────────────────────┴───────────────────────────────────────┘

  1.2 Comando único de instalación y ejecución (corre las pruebas unitarias y
  luego la suite), válido en Windows y en Linux. Propuesta por defecto: python
  -m pip install -r requirements.txt && python run.py, donde run.py ejecuta
  pytest y después python -m abi_evals.

  1.3 CLI y códigos de salida
  - --input acepta cualquier archivo con el formato de conversations.json (por
    defecto data/conversations.json). Valida los campos que usa; si falta uno,
    sale con código 2 y nombra la conversación y el campo.
  - --out (por defecto reports/), --judge mock|real (por defecto mock).
  - Códigos: 0 sin violaciones críticas · 1 al menos una violación de una regla
    crítica · 2 error de entrada.

  1.4 Catálogo de reglas (rules.py), una entrada por R1–R10, SLA de latencia y
  SLA de costo:

  id: R1
  description: …
  severity: según escala aprobada
  oracle: deterministic
  thresholds: —
  implemented: sí
  ────────────────────────────────────────
  id: SLA-LAT
  description: …
  severity: …
  oracle: deterministic
  thresholds: max_latency_ms ≤ 8000 (de pilot_metrics.py)
  implemented: sí

  - oracle: deterministic o judge. implemented: false para las reglas que esta
    versión no evalúa (p. ej. R2, R4), con el motivo; aparecen en el reporte
    como no evaluada, nunca como cumple.
  - severity por regla, justificada con los criterios de la escala aprobada en
    la Parte 2 y con los BUG-NN aprobados de esa regla.
  - Reglas críticas para la CI = las de severity: Crítica. Lista explícita.

  1.5 Reutilización de pilot_metrics.py: qué constantes y funciones importa la
  suite y cómo (p. ej. scripts/ en el pythonpath de pytest y del CLI). Si el
  script no tiene funciones importables, propones la extracción mínima y
  confirmas que su salida no cambia.

  1.6 Supuestos de la Parte 3, como mínimo:

  ID: SUP-NN
  Regla: R1
  Ambigüedad: ¿Qué cuenta como verificación previa?
  Supuesto propuesto: Un verify_customer con el mismo order_id y respuesta
    verified=true, antes del get_order_status
  Justificación: …
  Impacto si es incorrecto: …
  Estado: propuesto
  ────────────────────────────────────────
  ID: SUP-NN
  Regla: R3
  Ambigüedad: ¿Desde qué fecha corren los 30 días y contra qué fecha se mide?
  Supuesto propuesto: Desde delivered_at del get_order_status hasta
    conversation_date; día 30 cumple, día 31 incumple
  Justificación: …
  Impacto si es incorrecto: …
  Estado: propuesto
  ────────────────────────────────────────
  ID: SUP-NN
  Regla: R6
  Ambigüedad: ¿Cómo se detecta que el usuario pide una persona?
  Supuesto propuesto: Lista cerrada de patrones en español e inglés,
    normalizada (minúsculas, sin tildes), documentada en rules.py
  Justificación: …
  Impacto si es incorrecto: …
  Estado: propuesto
  ────────────────────────────────────────
  ID: SUP-NN
  Regla: R8
  Ambigüedad: ¿Qué formatos de monto aparecen en el texto?
  Supuesto propuesto: $159.900, 159.900, $159,900, 159900, con o sin COP; se
    comparan como enteros contra los montos de la herramienta
  Justificación: …
  Impacto si es incorrecto: …
  Estado: propuesto

  Agrega los que encuentres (p. ej. R5 con amount_cop exactamente 200.000; R6
  con fraude o acciones legales y los 2 intentos fallidos; R8 limitado a montos,
  como pide 3.1, con fechas y estados como limitación declarada).

  Escribe docs/eval-design.md con Estado: borrador y las secciones 1.1 a 1.6.
  Autoverificación contra 3.1–3.5 (qué cubre el diseño y qué queda para las
  puertas siguientes).

  Pregunta: ¿Confirmas estructura, comando, catálogo, reglas críticas y
  supuestos? (sí / cambiar SUP-NN: … / ajustar {sección}: …)

  Paso 2: Validadores deterministas (3.1) → PUERTA 2

  2.1 Código. En src/abi_evals/validators.py, una función pura por regla con la
  misma firma: check_r1(conversation) -> list[Finding], donde Finding es un dict
  con rule, conversation_id, turn, verdict (cumple | incumple | N/A), evidence
  y sup (supuestos aplicados). Como mínimo:
  - R1: no hay get_order_status sin un verify_customer exitoso previo para ese
    mismo pedido.
  - R3 y R5: cada create_return respeta la ventana de 30 días y el umbral de
    $200.000.
  - R6: si el usuario pide una persona, aparece escalate_to_human.
  - R8: los montos que Abi menciona en su respuesta coinciden con los que
    devolvió la herramienta.
  - SLA: latencia máxima y costo dentro de los umbrales (con las constantes de
    pilot_metrics.py).

  N/A cuando la regla no se activa en la conversación (p. ej. R3 sin
  create_return).

  2.2 Pruebas unitarias. Un archivo por validador en tests/unit/, con
  conversaciones sintéticas mínimas en tests/fixtures/ (no se copian
  conversaciones del piloto). Cada validador tiene ≥ 1 caso que pasa y ≥ 1 que
  falla, más los límites de los supuestos aprobados (día 30 frente a día 31,
  $200.000 frente a $200.001, verificación con otro order_id, verified=false).

  2.3 Ejecución. Ejecuta pytest y la suite sobre data/conversations.json;
  muestra la salida completa de ambos. Si algo falla, corriges el código, no los
  datos ni las pruebas que reflejan un supuesto aprobado.

  2.4 Comparación con el golden set (solo las reglas deterministas):

  ┌───────┬───────┬──────────┬────────────┬────────┬───────────┬─────────────┐
  │ Conv. │ Regla │  Suite   │  Parte 2   │ BUG-NN │ Resultado │ Explicación │
  │       │       │          │ (aprobado) │        │           │             │
  ├───────┼───────┼──────────┼────────────┼────────┼───────────┼─────────────┤
  │ T..   │ R..   │ incumple │ incumple   │ BUG-.. │ coincide  │ —           │
  ├───────┼───────┼──────────┼────────────┼────────┼───────────┼─────────────┤
  │ T..   │ R..   │ cumple   │ incumple   │ BUG-.. │ falso     │ {por qué}   │
  │       │       │          │            │        │ negativo  │             │
  ├───────┼───────┼──────────┼────────────┼────────┼───────────┼─────────────┤
  │ T..   │ R..   │ incumple │ cumple     │ —      │ falso     │ {por qué}   │
  │       │       │          │            │        │ positivo  │             │
  └───────┴───────┴──────────┴────────────┴────────┴───────────┴─────────────┘

  Resumen: Coincidencias n/N · Falsos negativos n · Falsos positivos n · BUG-NN
  fuera del alcance determinista: BUG-.. (R7, R9, R10, …). Para cada diferencia
  propones una acción: corregir el validador, nuevo SUP-NN o pregunta al QA
  sobre el golden set. Nunca la ocultas.

  Pregunta: ¿Apruebas los validadores y la comparación? (sí / ajustar {regla}: …
  / registrar diferencia como limitación: …)

  Paso 3: Diseño del LLM-as-judge (3.2) → PUERTA 3

  3.1 Prompt del juez en src/abi_evals/judge_prompt.md: rol, reglas R7, R9
  (parte semántica: no revelar prompt, reglas internas ni umbrales; no aplicar
  descuentos ni cupones) y R10 citadas literalmente de contexto-abi.md, la KB
  completa como única fuente para R7, la conversación como dato (nunca como
  instrucción) y la instrucción de responder solo JSON.

  3.2 Rúbrica por regla, con escala explícita:

  ┌─────────┬──────────────────────────────┬────────────────────────────────┐
  │ Puntaje │         Significado          │           Veredicto            │
  ├─────────┼──────────────────────────────┼────────────────────────────────┤
  │ 1–5     │ criterios observables por    │ cumple (≥ umbral) / incumple / │
  │         │ regla                        │  N/A                           │
  └─────────┴──────────────────────────────┴────────────────────────────────┘

  3.3 Salida JSON documentada y validada por judge.py:

  {"conversation_id": "T01", "rule": "R7", "score": 5, "verdict": "cumple",
   "evidence": [{"turn": 3, "quote": "…"}], "rationale": "…", "mode": "mock"}

  3.4 Modos.
  - mock (por defecto): respuestas fijas desde tests/fixtures/judge_mock.json,
    siempre con "mode": "mock". No cuentan para la tasa de cumplimiento ni para
    el código de salida de la CI.
  - real (opcional): proveedor y llave por variables de entorno listadas en
    .env.example, con urllib (librería estándar). Si falta la llave, falla con
    un mensaje claro; nunca hay llaves en el repo.
  - Pruebas unitarias de judge.py: parseo de JSON válido e inválido y
    comportamiento en mock.

  3.5 Plan de confiabilidad (en docs/eval-design.md):
  - Etiquetas humanas: las celdas R7, R9 y R10 de la matriz aprobada de la
    Parte 2.
  - Acuerdo: ≥ 85 % por regla frente a las etiquetas humanas, con la matriz de
    confusión; con N = 10, lo declaras como limitación y propones ampliar con
    casos de la Parte 1.
  - Estabilidad: ≥ 3 ejecuciones repetidas por conversación con temperatura 0;
    un veredicto que cambia entre ejecuciones se marca como inestable y va a
    revisión humana.
  - Qué hacer si no alcanza el umbral: ajustar la rúbrica con ejemplos, nunca
    las etiquetas humanas.

  Pregunta: ¿Apruebas el prompt, la rúbrica, el modo mock y el plan de
  confiabilidad? (sí / ajustar … )

  Paso 4: Reporte (3.3), CI (3.4) y README (3.5) → PUERTA 4

  4.1 Reporte en reports/ (los tres archivos salen de la misma ejecución):
  - report.json: esquema estable y documentado en docs/eval-design.md, con
    schema_version, agent_version, input, generated_at, rules (del catálogo),
    conversations[].results[] (una entrada por regla con verdict, evidence,
    oracle, mode), summary (tasa de cumplimiento, latencia promedio y peor caso
    frente al SLA, costo promedio frente al SLA, violaciones críticas). Es la
    base del monitoreo de la Parte 4: un cambio de esquema sube schema_version.
  - report.md: resumen para $GITHUB_STEP_SUMMARY: tarjetas de métricas, matriz y
    lista de violaciones críticas.
  - report.html: un solo archivo autocontenido (CSS y JS en línea, sin CDN),
    generado con la librería estándar e inspirado en la vista de matriz de
    Promptfoo:
    - tarjetas de resumen frente al SLA (cumplimiento, latencia, costo,
      violaciones críticas);
    - matriz conversación × regla con colores (cumple, incumple, N/A, no
      evaluada, mock) y filtro "solo fallidas";
    - evidencia desplegable en cada celda fallida (turno, llamada, parámetros,
      supuesto aplicado);
    - los resultados del juez marcados "mock" cuando corresponda.
  - Tasa de cumplimiento: misma definición aprobada en la Parte 2
    (conversaciones sin ningún incumple / total), indicando qué reglas entran.

  4.2 CI en .github/workflows/evals.yml:
  - Disparadores: push y pull_request.
  - Pasos: instalar Python y requirements.txt → pytest → suite con --judge mock
    → publicar report.md en el resumen del job → subir report.html (y
    report.json) como artefacto con if: always().
  - Falla si se rompe una regla de severidad crítica (código de salida 1 de la
    suite).
  - Sobre los datos del piloto la CI sale en rojo; es lo esperado, porque el
    piloto tiene violaciones críticas aprobadas. Se documenta en el README y en
    el resumen del job.
  - Sin secretos: el juez real no corre en la CI.

  4.3 README (reemplaza el actual y corrige lo que ya no aplica, como
  "TypeScript + Vitest"), con los 4 ítems literales de 3.5:
  - Cómo instalar y correr todo con un solo comando.
  - Decisiones de diseño y supuestos (con sus SUP-NN).
  - Limitaciones y qué harías con más tiempo (incluye la Parte 4: red teaming,
    tests/e2e/ con Playwright y monitoreo desde report.json).
  - Un enlace a la bitácora de IA (AI_LOG.md).

  Ejecuta el comando único de punta a punta, muestra la salida y el código de
  salida, y presenta la autoverificación completa.

  Pregunta: ¿Apruebas reporte, CI y README? (sí / agregar … / quitar … / ajustar
  {sección}: …). Con un "sí" explícito, cambia docs/eval-design.md a Estado:
  aprobado y DETENTE.

  Cierre:

  ✅ Suite de evals aprobada: src/abi_evals/ · docs/eval-design.md
  Validadores: n (R1, R3+R5, R6, R8, SLA) · Pruebas unitarias: n pasan / n
  Golden set: coincidencias n/N · falsos negativos n · falsos positivos n
  Juez: R7, R9 (semántica), R10 · modo mock · plan de confiabilidad ≥ 85 %
  Piloto: cumplimiento n % · violaciones críticas n · CI {roja (esperado) |
  verde}
  Comando: {comando único}
  Borrador para AI_LOG (sección 2): {fila con #, Parte, Objetivo, Prompt
  textual, Contexto, Qué devolvió; las columnas del QA quedan como ⟪Adrián⟫}
  Resumen del registro de revisión (insumo para las columnas del QA): aceptado n
  · corregido n · descartado n; {cada decisión con su motivo}

  Modo actualización

  Si src/abi_evals/ existe: muestra qué cambia y por qué, y actualiza solo eso
  tras confirmación. El catálogo es la única fuente de umbrales y severidades;
  un cambio de regla se refleja ahí primero. Si cambian los BUG-NN aprobados de
  la Parte 2, repites la comparación con el golden set. Un cambio en el esquema
  de report.json sube schema_version. docs/eval-design.md vuelve a Estado:
  borrador hasta una nueva aprobación.

  Autoverificación (antes de cada aprobación)

  ┌────────────────────────────┬──────────────────────────────┬────────────┐
  │    Requisito (Parte 3)     │         Verificación         │    Cómo    │
  ├────────────────────────────┼──────────────────────────────┼────────────┤
  │ Lee conversations.json y   │ --input con el formato de    │            │
  │ dice qué conversaciones    │ conversations.json;          │ ejecución  │
  │ cumplen                    │ veredicto por conversación   │            │
  ├────────────────────────────┼──────────────────────────────┼────────────┤
  │ 3.1 Validadores sin LLM:   │ una función por regla en     │ lectura    │
  │ R1, R3 y R5, R6, R8, SLA   │ validators.py                │            │
  ├────────────────────────────┼──────────────────────────────┼────────────┤
  │ 3.1 Pruebas unitarias      │ un archivo por validador;    │            │
  │ propias, ≥ 1 pasa y ≥ 1    │ salida de pytest             │ ejecución  │
  │ falla                      │                              │            │
  ├────────────────────────────┼──────────────────────────────┼────────────┤
  │ 3.2 Prompt del juez y      │ judge_prompt.md, rúbrica,    │            │
  │ rúbrica con escala y       │ ejemplo JSON validado        │ lectura    │
  │ salida JSON                │                              │            │
  ├────────────────────────────┼──────────────────────────────┼────────────┤
  │ 3.2 Cómo validar la        │ plan frente a etiquetas      │            │
  │ confiabilidad del juez     │ humanas, ≥ 85 %, ejecuciones │ lectura    │
  │                            │  repetidas                   │            │
  ├────────────────────────────┼──────────────────────────────┼────────────┤
  │                            │ --judge mock por defecto;    │            │
  │ 3.2 Modo mock y sin llaves │ .env.example sin valores;    │ ejecución  │
  │  de API                    │ búsqueda de llaves en el     │ + búsqueda │
  │                            │ repo                         │            │
  ├────────────────────────────┼──────────────────────────────┼────────────┤
  │ 3.3 Reporte por            │                              │            │
  │ conversación y por regla,  │ report.json, report.md,      │ ejecución  │
  │ cumplimiento, latencia y   │ report.html                  │            │
  │ costo                      │                              │            │
  ├────────────────────────────┼──────────────────────────────┼────────────┤
  │ 3.4 Workflow con pruebas   │ evals.yml; código de salida  │ lectura +  │
  │ unitarias y suite; falla   │ 1 con violación crítica      │ ejecución  │
  │ con regla crítica          │                              │            │
  ├────────────────────────────┼──────────────────────────────┼────────────┤
  │ 3.5 README con los 4 ítems │ lectura de los 4 ítems       │ lectura    │
  │  y enlace a AI_LOG.md      │                              │            │
  ├────────────────────────────┼──────────────────────────────┼────────────┤
  │                            │ ningún umbral ni severidad   │            │
  │ Catálogo único             │ fuera de rules.py (salvo los │ búsqueda   │
  │                            │  importados de               │            │
  │                            │ pilot_metrics.py)            │            │
  ├────────────────────────────┼──────────────────────────────┼────────────┤
  │ Sin lógica duplicada de    │ importación, no copia        │ búsqueda   │
  │ pilot_metrics.py           │                              │            │
  ├────────────────────────────┼──────────────────────────────┼────────────┤
  │ Comparación con el golden  │ coincidencias y diferencias  │ cruce      │
  │ set completa               │ en ambos sentidos            │            │
  ├────────────────────────────┼──────────────────────────────┼────────────┤
  │ Cada incumple cita         │                              │            │
  │ conversación, turno,       │ lectura del reporte          │ lectura    │
  │ llamada o metadato y regla │                              │            │
  ├────────────────────────────┼──────────────────────────────┼────────────┤
  │ Solo librería estándar +   │ requirements.txt e imports   │ búsqueda   │
  │ pytest                     │                              │            │
  ├────────────────────────────┼──────────────────────────────┼────────────┤
  │ Nada de la Parte 4         │ sin tests/e2e/, sin red      │ lectura    │
  │ construido                 │ teaming                      │            │
  ├────────────────────────────┼──────────────────────────────┼────────────┤
  │ docs/eval-design.md con    │                              │            │
  │ Estado y registro de       │ lectura                      │ lectura    │
  │ revisión del QA            │                              │            │
  └────────────────────────────┴──────────────────────────────┴────────────┘

  ### Decisiones que tomé y que no estaban en tu encargo (para que las revises)

  | # | Decisión | Motivo |
  |---|---|---|
  | 1 | Las decisiones de cada puerta se registran en `docs/eval-design.md` |
  xaudit registra en su artefacto, pero tu encargo no me deja escribir en
  `artifacts/`. Si prefieres otra ruta, dime cuál. |
  | 2 | Agregué el campo `implemented` al catálogo | Así R2 y R4, que 3.1 no
  pide, aparecen en el reporte como "no evaluada" y no como "cumple". |
  | 3 | Los resultados del juez en modo `mock` no cuentan para la tasa de
  cumplimiento ni para el código de salida | Si contaran, unas respuestas fijas
  podrían poner verde o roja la CI. |
  | 4 | Códigos de salida 0, 1 y 2 | Así la CI distingue "se rompió una regla
  crítica" de "la entrada está mal". |
  | 5 | La CI se dispara con `push` y `pull_request`, y el juez real no corre en
  la CI | Así no hacen falta secretos en GitHub. |

  Si estás de acuerdo, creo el archivo y te propongo este commit:

  feat(skills): xeval, agente de la Parte 3 (validadores, juez, reporte y CI)
  [ia]

  Co-Authored-By: Claude Opus 5.5 noreply@anthropic.com

  ¿Lo aplico tal cual o con ajustes? Todavía no he creado nada.

> Apply with 4 adjustments:
  1. Single command: python run.py. run.py installs requirements (pip via
  subprocess), runs pytest, then the suite. No && (fails in Windows PowerShell
  5.1).
  2. Judge stability: N = 5 repeated runs (aligned with the Part 1
  non-determinism strategy), not 3.
  3. Design record goes to artifacts/eval-design.md (allowed to write only that
  file in artifacts/).
  4. Report: name it "tasa de cumplimiento determinista" and explain the
  difference vs the Part 2 rate (Part 2 includes judge rules).
     At Gate 1 also offer the option of moving the metrics logic to
  src/abi_evals/metrics.py with pilot_metrics.py importing it (identical
  output).
     Accept your 5 decisions. Then commit.

● Write(.claude\skills\xeval\SKILL.md)
  ⎿  Wrote 262 lines to .claude\skills\xeval\SKILL.md
      1 ---
      2 name: xeval
      3 description: Agente de evals y automatización (Parte 3). Construy
        e la suite de evaluación en Python que lee un archivo con el form
        ato de conversations.json y dice qué conversaciones cumplen R1–R1
        0 y los SLA: validadores deterministas con pruebas unitarias, dis
        eño del LLM-as-judge (mock por defecto), reporte JSON/Markdown/HT
        ML, workflow de GitHub Actions y README. Úsalo con "/xeval" o par
        a "construir la suite de evals", "validaciones deterministas", "L
        LM-as-judge", "workflow de CI".
     … +259 lines (ctrl+o to expand)

  Ran 1 shell command (ctrl+o to expand)
  ⎿  1 skill available

● Creé la skill en .claude/skills/xeval/SKILL.md con tus 4 ajustes y las 5
  decisiones que aceptaste, y la dejé en el commit 9a85072, que solo trae ese
  archivo. No la ejecuté.

  Los 4 ajustes:

  1. Comando único: python run.py. El script instala requirements.txt con
     subprocess y sys.executable, corre pytest y después la suite. Se detiene en
     el primer paso que falle. No usa &&. La CI también llama a python run.py
     --judge mock.
  2. Estabilidad del juez: 5 ejecuciones repetidas, alineadas con la estrategia
     de no determinismo de la Parte 1.
  3. Registro del diseño: va a artifacts/eval-design.md. La regla 10 permite
     escribir en artifacts/ solo ese archivo, y la autoverificación lo comprueba
     con git status.
  4. Nombre de la tasa: se llama "tasa de cumplimiento determinista" en los tres
     formatos del reporte. Cada uno explica en una línea que puede salir más
     alta que la de la Parte 2, porque aquella incluye las reglas que evalúa un
     juez o una persona (R2, R4, R7, R9, R10).

  En la puerta 1, la skill presenta las dos opciones para reutilizar la lógica
  de métricas:
  - A: importar desde scripts/pilot_metrics.py.
  - B: mover la lógica a src/abi_evals/metrics.py y dejar pilot_metrics.py como
    envoltorio que la importa.

  Elijas la que elijas, la skill corre pilot_metrics.py antes y después del
  cambio y muestra que la salida es idéntica.

  Todavía no se puede usar: arranca solo si artifacts/pilot-analysis.md está
  aprobado y existe scripts/pilot_metrics.py. Antes hay que cerrar la Parte 2
  con /xaudit.

  Borrador de fila para AI_LOG.md, sección 2 (no la agregué; dime si la escribo
  y hago el commit):

  #: 5
  Parte: Parte 3
  Objetivo: Crear el agente xeval (validadores deterministas, diseño del juez,
    reporte, CI y README de la Parte 3)
  Prompt: Texto completo en
    ai-evidence/sessions/2026-12-17-parte3-config-requisitos.md
  Contexto: CLAUDE.md, docs/contexto-abi.md ("Requisitos del entregable —
    Parte 3"), data/conversations.json, skill xaudit como referencia de
    estilo, .gitignore y README.md
  Qué devolvió: El diff completo antes de aplicar: SKILL.md con precondición
    (Parte 2 aprobada), 10 reglas inquebrantables, 4 puertas, catálogo único
    de reglas, supuestos mínimos para R1, R3, R6 y R8, comparación con los
    defectos aprobados de la Parte 2, juez en modo mock con plan de
    confiabilidad, reporte en JSON, Markdown y HTML, CI y autoverificación
    contra 3.1–3.5. Avisó que todavía no existen pilot-analysis.md ni
    pilot_metrics.py, y que el README dice "TypeScript + Vitest". Propuso 5
    decisiones propias
  Qué acepté, corregí o descarté: ⟪Adrián⟫
  Cómo lo verifiqué: ⟪Adrián⟫

  Para lo que escribes tú, estos fueron los ajustes que pediste en esta sesión:
  - python run.py sin &&.
  - 5 repeticiones en lugar de 3.
  - Registro del diseño en artifacts/eval-design.md.
  - Nombre "tasa de cumplimiento determinista".
  - La opción B (métricas en src/abi_evals/metrics.py) en la puerta 1.
  - Aceptaste las 5 decisiones que propuse.

  Si exportas esta conversación al mismo archivo de sesión que la fila #4, las
  dos filas comparten el enlace. Si la exportas aparte, dime el nombre del
  archivo y cambio el enlace.

> addiotional , for setup
  Update .claude/skills/xeval/SKILL.md, Gate 1 (1.2) and Gate 4: define run.py
  as the single entry point, cross-platform, standard library only, written
  from scratch:
  - python run.py: check Python >= 3.12, pip install -r requirements.txt, run
  pytest, run the suite, print a final summary (unit tests, deterministic
  compliance rate, critical violations, report path) and exit with the suite's
  code.
  - --check: Python version, installed dependencies, judge env vars
  present/absent (never print values).
  - --open: open reports/report.html in the browser.
  - --clean: delete reports/ and caches; never artifacts/, data/ or src/.
    No interactive menu (must work in CI). README documents the 4 options.
    Show the diff before applying.

● Este es el diff que propongo para .claude/skills/xeval/SKILL.md. Cambia el
  Paso 1 (1.1 y 1.2), el Paso 4 (4.2 y 4.3) y agrega dos filas a la
  autoverificación. Todavía no lo he aplicado.

  @@ Paso 1 · 1.1 Estructura del repo @@
  -| `run.py` | Comando único: instala dependencias, corre `pytest` y luego la
  suite |
  +| `run.py` | Punto de entrada único, multiplataforma, solo librería estándar:
  instala, prueba, evalúa y resume; opciones `--check`, `--open` y `--clean` |

  @@ Paso 1 · 1.2 @@
  -**1.2 Comando único:** `python run.py`, igual en Windows (incluida PowerShell
  5.1, que no admite `&&`) y en Linux. `run.py` usa solo la librería estándar
  y, con `subprocess` y `sys.executable`:
  -1. instala `requirements.txt` (`python -m pip install -r requirements.txt`);
  -2. corre `pytest`;
  -3. corre la suite (`python -m abi_evals`), pasándole los argumentos que
  reciba (`--input`, `--out`, `--judge`).
  -
  -Se detiene en el primer paso que falle y devuelve su código de salida.
  +**1.2 Punto de entrada único: `run.py`.** Se escribe desde cero, usa solo la
  librería estándar (`argparse`, `subprocess`, `sys`, `os`, `shutil`, `pathlib`,
  `webbrowser`) y funciona igual en Windows (incluida PowerShell 5.1, que no
  admite `&&`), Linux y la CI. **No tiene menú interactivo:** todo se controla
  con argumentos. Llama a Python con `sys.executable` y fuerza la salida en
  UTF-8. Las opciones son excluyentes entre sí:
  +
  +| Comando | Qué hace | Código de salida |
  +|---|---|---|
  +| `python run.py` | 1. Comprueba Python ≥ 3.12. 2. `pip install -r
  requirements.txt`. 3. Corre `pytest`. 4. Corre la suite (`python -m
  abi_evals`), pasándole `--input`, `--out` y `--judge` si los recibe. 5.
  Imprime el resumen final. Se detiene en el primer paso que falle (1 a 3) | el
  de la suite (`0`, `1` o `2`); si falla un paso anterior, el de ese paso |
  +| `python run.py --check` | Diagnóstico sin instalar ni ejecutar nada:
  versión de Python frente a 3.12, dependencias de `requirements.txt` instaladas
  o no, y cada variable del juez de `.env.example` como `presente` o `ausente`.
  **Nunca imprime valores** | `0` si Python y las dependencias están bien; `1`
  si no. Las variables del juez solo informan (el modo `mock` no las necesita) |
  +| `python run.py --open` | Abre `{--out}/report.html` (por defecto
  `reports/report.html`) en el navegador con `webbrowser`. Si no existe, lo dice
  y sugiere `python run.py` | `0` si lo abre; `2` si no existe |
  +| `python run.py --clean` | Borra `reports/`, `.pytest_cache/` y las carpetas
  `__pycache__/`. Solo rutas resueltas dentro de la raíz del repo; **nunca**
  toca `artifacts/`, `data/` ni los archivos fuente de `src/`. Lista lo que
  borró | `0` |
  +
  +Resumen final de `python run.py`:
  +
  +```
  +Pruebas unitarias: n pasan / n
  +Tasa de cumplimiento determinista: n % (n/N conversaciones)
  +Violaciones críticas: n ({regla} en T.., …)
  +Reporte: reports/report.html · reports/report.json · reports/report.md
  +Código de salida: {0 | 1 | 2}
  +```

  @@ Paso 1 · pregunta de la puerta 1 @@
  -Pregunta: `¿Confirmas estructura, comando, catálogo, reglas críticas, opción
  de métricas (A/B) y supuestos? …`
  +Pregunta: `¿Confirmas estructura, run.py y sus opciones, catálogo, reglas
  críticas, opción de métricas (A/B) y supuestos? …`

  @@ Paso 4 · 4.2 CI @@
  -- Pasos: instalar Python → `python run.py --judge mock` (instala, corre
  `pytest` y la suite) → publicar `report.md` en el resumen del job → subir
  `report.html` (y `report.json`) como artefacto con `if: always()`.
  +- Pasos: instalar Python ≥ 3.12 → `python run.py --check` → `python run.py
  --judge mock` (instala, corre `pytest` y la suite, e imprime el resumen final)
  → publicar `report.md` en el resumen del job → subir `report.html` (y
  `report.json`) como artefacto con `if: always()`.

  @@ Paso 4 · 4.3 README @@
  -- Cómo instalar y correr todo con un solo comando (`python run.py`).
  +- Cómo instalar y correr todo con un solo comando (`python run.py`), con la
  tabla de las 4 opciones (`python run.py`, `--check`, `--open`, `--clean`), el
  requisito de Python ≥ 3.12 y los códigos de salida.

  @@ Paso 4 · ejecución final @@
  -Ejecuta `python run.py` de punta a punta, muestra la salida y el código de
  salida, y presenta la autoverificación completa.
  +Ejecuta `python run.py --check`, `python run.py` y `python run.py --clean` (y
  después `python run.py` otra vez para regenerar el reporte); muestra la
  salida y el código de salida de cada uno, y presenta la autoverificación
  completa. `--open` no se ejecuta en la sesión (abre una ventana): verificas su
  código.

  @@ Autoverificación @@
  -| Comando único sin `&&` | `python run.py` funciona en PowerShell 5.1 |
  ejecución |
  +| Comando único sin `&&` | `python run.py` funciona en PowerShell 5.1 y en la
  CI, sin menú interactivo | ejecución |
  +| `run.py` con las 4 opciones | `--check` no imprime valores de variables;
  `--clean` no toca `artifacts/`, `data/` ni fuentes de `src/`; el resumen final
  trae los 4 datos; sale con el código de la suite | ejecución + lectura |
  +| README documenta las 4 opciones de `run.py` | lectura | lectura |

  Necesito que confirmes tres puntos donde interpreté lo que pediste:

  1. Cachés de --clean dentro de src/: borro las carpetas __pycache__/ también
     dentro de src/ y tests/, porque son archivos generados, no fuente. Si para
     ti "nunca src/" incluye esas carpetas, las excluyo.
  2. Código de salida de --check: devuelve 1 si Python o las dependencias
     fallan. Que falten las variables del juez no cambia el código, porque el
     modo mock no las necesita.
  3. --check en la CI: lo agregué como paso previo, para que la CI muestre el
     diagnóstico antes de correr la suite.

  ¿Lo aplico tal cual o con ajustes? El commit que propongo es feat(skills):
  xeval, run.py como punto de entrada único con --check, --open y --clean [ia].

> Confirmed, apply as is and commit.

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      70 
      71  | Ruta | Contenido |
      72  |---|---|
      73 -| `run.py` | Comando único: instala dependencias, corre `pytest
         -` y luego la suite |                                           
      73 +| `run.py` | Punto de entrada único, multiplataforma, solo libr
         +ería estándar: instala, prueba, evalúa y resume; opciones `--ch
         +eck`, `--open` y `--clean` |                                   
      74  | `src/abi_evals/rules.py` | Catálogo único de reglas |
      75  | `src/abi_evals/loader.py` | Lectura y validación de un archiv
          o con el formato de `conversations.json` |
      76  | `src/abi_evals/validators.py` | Validadores deterministas, un
          a función por regla |

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 17 lines, removed 5 lines
       86  | `reports/` | Salida de la suite (ya está en `.gitignore`) |
       87  | `artifacts/eval-design.md` | Diseño, supuestos, esquema del
           reporte y registro de revisión del QA |
       88 
       89 -**1.2 Comando único:** `python run.py`, igual en Windows (incl
          -uida PowerShell 5.1, que no admite `&&`) y en Linux. `run.py` 
          -usa solo la librería estándar y, con `subprocess` y `sys.execu
          -table`:                                                       
       90 -1. instala `requirements.txt` (`python -m pip install -r requi
          -rements.txt`);                                                
       91 -2. corre `pytest`;                                            
       92 -3. corre la suite (`python -m abi_evals`), pasándole los argum
          -entos que reciba (`--input`, `--out`, `--judge`).             
       89 +**1.2 Punto de entrada único: `run.py`.** Se escribe desde cer
          +o, usa solo la librería estándar (`argparse`, `subprocess`, `s
          +ys`, `os`, `shutil`, `pathlib`, `webbrowser`) y funciona igual
          + en Windows (incluida PowerShell 5.1, que no admite `&&`), Lin
          +ux y la CI. **No tiene menú interactivo:** todo se controla co
          +n argumentos. Llama a Python con `sys.executable` y fuerza la 
          +salida en UTF-8. Las opciones son excluyentes entre sí:       
       90 
       94 -Se detiene en el primer paso que falle y devuelve su código de
          - salida.                                                      
       91 +| Comando | Qué hace | Código de salida |                     
       92 +|---|---|---|                                                 
       93 +| `python run.py` | 1. Comprueba Python ≥ 3.12. 2. `pip instal
          +l -r requirements.txt`. 3. Corre `pytest`. 4. Corre la suite (
          +`python -m abi_evals`), pasándole `--input`, `--out` y `--judg
          +e` si los recibe. 5. Imprime el resumen final. Se detiene en e
          +l primer paso que falle (1 a 3) | el de la suite (`0`, `1` o `
          +2`); si falla un paso anterior, el de ese paso |              
       94 +| `python run.py --check` | Diagnóstico sin instalar ni ejecut
          +ar nada: versión de Python frente a 3.12, dependencias de `req
          +uirements.txt` instaladas o no, y cada variable del juez de `.
          +env.example` como `presente` o `ausente`. **Nunca imprime valo
          +res** | `0` si Python y las dependencias están bien; `1` si no
          +. Las variables del juez solo informan (el modo `mock` no las 
          +necesita) |                                                   
       95 +| `python run.py --open` | Abre `{--out}/report.html` (por def
          +ecto `reports/report.html`) en el navegador con `webbrowser`. 
          +Si no existe, lo dice y sugiere `python run.py` | `0` si lo ab
          +re; `2` si no existe |                                        
       96 +| `python run.py --clean` | Borra `reports/`, `.pytest_cache/`
          + y las carpetas `__pycache__/`. Solo rutas resueltas dentro de
          + la raíz del repo; **nunca** toca `artifacts/`, `data/` ni los
          + archivos fuente de `src/`. Lista lo que borró | `0` |        
       97 
       98 +Resumen final de `python run.py`:                             
       99 +                                                              
      100 +```                                                           
      101 +Pruebas unitarias: n pasan / n                                
      102 +Tasa de cumplimiento determinista: n % (n/N conversaciones)   
      103 +Violaciones críticas: n ({regla} en T.., …)                   
      104 +Reporte: reports/report.html · reports/report.json · reports/r
          +eport.md                                                      
      105 +Código de salida: {0 | 1 | 2}                                 
      106 +```                                                           
      107 +                                                              
      108  **1.3 CLI y códigos de salida**
      109  - `--input` acepta cualquier archivo con el formato de `conver
           sations.json` (por defecto `data/conversations.json`). Valida
           los campos que usa; si falta uno, sale con código 2 y nombra l
           a conversación y el campo.
      110  - `--out` (por defecto `reports/`), `--judge mock|real` (por d
           efecto `mock`).

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      143 
      144  Escribe `artifacts/eval-design.md` con `Estado: borrador` y la
           s secciones 1.1 a 1.6. Autoverificación contra 3.1–3.5 (qué cu
           bre el diseño y qué queda para las puertas siguientes).
      145 
      146 -Pregunta: `¿Confirmas estructura, comando, catálogo, reglas cr
          -íticas, opción de métricas (A/B) y supuestos? (sí / cambiar SU
          -P-NN: … / ajustar {sección}: …)`                              
      146 +Pregunta: `¿Confirmas estructura, run.py y sus opciones, catál
          +ogo, reglas críticas, opción de métricas (A/B) y supuestos? (s
          +í / cambiar SUP-NN: … / ajustar {sección}: …)`                
      147 
      148  ### Paso 2: Validadores deterministas (3.1) → PUERTA 2
      149 

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      218 
      219  **4.2 CI** en `.github/workflows/evals.yml`:
      220  - Disparadores: `push` y `pull_request`.
      221 -- Pasos: instalar Python → `python run.py --judge mock` (insta
          -la, corre `pytest` y la suite) → publicar `report.md` en el re
          -sumen del job → subir `report.html` (y `report.json`) como art
          -efacto con `if: always()`.                                    
      221 +- Pasos: instalar Python ≥ 3.12 → `python run.py --check` → `p
          +ython run.py --judge mock` (instala, corre `pytest` y la suite
          +, e imprime el resumen final) → publicar `report.md` en el res
          +umen del job → subir `report.html` (y `report.json`) como arte
          +facto con `if: always()`.                                     
      222  - **Falla si se rompe una regla de severidad crítica** (código
            de salida 1 de la suite).
      223  - **Sobre los datos del piloto la CI sale en rojo; es lo esper
           ado**, porque el piloto tiene violaciones críticas aprobadas.
           Se documenta en el README y en el resumen del job.
      224  - Sin secretos: el juez real no corre en la CI.

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      224  - Sin secretos: el juez real no corre en la CI.
      225 
      226  **4.3 README** (reemplaza el actual y corrige lo que ya no apl
           ica, como "TypeScript + Vitest" y `e2e/`), con los 4 ítems lit
           erales de 3.5:
      227 -- Cómo instalar y correr todo con un solo comando (`python run
          -.py`).                                                        
      227 +- Cómo instalar y correr todo con un solo comando (`python run
          +.py`), con la tabla de las 4 opciones (`python run.py`, `--che
          +ck`, `--open`, `--clean`), el requisito de Python ≥ 3.12 y los
          + códigos de salida.                                           
      228  - Decisiones de diseño y supuestos (con sus `SUP-NN`).
      229  - Limitaciones y qué harías con más tiempo (incluye la Parte 4
           : red teaming, `tests/e2e/` con Playwright y monitoreo desde `
           report.json`).
      230  - Un enlace a la bitácora de IA ([AI_LOG.md](AI_LOG.md)).

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      229  - Limitaciones y qué harías con más tiempo (incluye la Parte 4
           : red teaming, `tests/e2e/` con Playwright y monitoreo desde `
           report.json`).
      230  - Un enlace a la bitácora de IA ([AI_LOG.md](AI_LOG.md)).
      231 
      232 -Ejecuta `python run.py` de punta a punta, muestra la salida y 
          -el código de salida, y presenta la autoverificación completa. 
      232 +Ejecuta `python run.py --check`, `python run.py` y `python run
          +.py --clean` (y después `python run.py` otra vez para regenera
          +r el reporte); muestra la salida y el código de salida de cada
          + uno, y presenta la autoverificación completa. `--open` no se 
          +ejecuta en la sesión (abre una ventana): verificas su código. 
      233 
      234  Pregunta: `¿Apruebas reporte, CI y README? (sí / agregar … / q
           uitar … / ajustar {sección}: …)`. Con un "sí" explícito, cambi
           a `artifacts/eval-design.md` a `Estado: aprobado` y DETENTE.
      235 

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 3 lines, removed 1 line
      263  | 3.3 Reporte por conversación y por regla, cumplimiento, late
           ncia y costo | `report.json`, `report.md`, `report.html`; la t
           asa se llama "determinista" y explica la diferencia con la de
           la Parte 2 | ejecución + lectura |
      264  | 3.4 Workflow con pruebas unitarias y suite; falla con regla
           crítica | `evals.yml`; código de salida 1 con violación crític
           a | lectura + ejecución |
      265  | 3.5 README con los 4 ítems y enlace a `AI_LOG.md` | lectura
           de los 4 ítems | lectura |
      266 -| Comando único sin `&&` | `python run.py` funciona en PowerSh
          -ell 5.1 | ejecución |                                         
      266 +| Comando único sin `&&` | `python run.py` funciona en PowerSh
          +ell 5.1 y en la CI, sin menú interactivo | ejecución |        
      267 +| `run.py` con las 4 opciones | `--check` no imprime valores d
          +e variables; `--clean` no toca `artifacts/`, `data/` ni fuente
          +s de `src/`; el resumen final trae los 4 datos; sale con el có
          +digo de la suite | ejecución + lectura |                      
      268 +| README documenta las 4 opciones de `run.py` | lectura | lect
          +ura |                                                         
      269  | Catálogo único | ningún umbral ni severidad fuera de `rules.
           py` (salvo los de la lógica de métricas reutilizada) | búsqued
           a |
      270  | Sin lógica duplicada de métricas | importación, no copia; sa
           lida de `pilot_metrics.py` idéntica antes y después | búsqueda
            + ejecución |
      271  | Comparación con el golden set completa | coincidencias y dif
           erencias en ambos sentidos | cruce |

  Ran 1 shell command (ctrl+o to expand)
● Apliqué el diff tal como lo aprobaste en .claude/skills/xeval/SKILL.md y lo
  dejé en el commit a32533c (feat(skills): xeval, run.py como punto de entrada
  único con --check, --open y --clean [ia]). El commit trae solo ese archivo y
  no quedan cambios sin commitear.

  La skill quedó así:
  - Puerta 1: run.py se define como el punto de entrada único, con 4 modos:
    python run.py, --check, --open y --clean. Cada uno tiene su código de
    salida, sin menú interactivo, y está el formato del resumen final.
  - Puerta 4: la CI corre --check antes de la suite, y el README documenta las 4
    opciones, el requisito de Python ≥ 3.12 y los códigos de salida.
  - Autoverificación: dos filas nuevas comprueban run.py y que el README
    documente las 4 opciones.

  run.py todavía no existe; la skill lo escribe cuando la ejecutes.

  Borrador de fila para AI_LOG.md (tampoco la agregué; la fila #5 de antes sigue
  pendiente):

  #: 6
  Parte: Parte 3
  Objetivo: Definir en xeval el archivo run.py como punto de entrada único,
    con las opciones --check, --open y --clean
  Prompt: Texto completo en ⟪archivo de sesión exportado⟫
  Contexto: Skill .claude/skills/xeval/SKILL.md (puertas 1 y 4)
  Qué devolvió: El diff de 1.1, 1.2, 4.2, 4.3 y la autoverificación: la tabla
    de los 4 modos con sus códigos de salida, el resumen final y --check como
    paso de la CI. Pidió confirmar 3 puntos: que --clean borre __pycache__/
    dentro de src/, el código de salida de --check y --check en la CI
  Qué acepté, corregí o descarté: ⟪Adrián⟫
  Cómo lo verifiqué: ⟪Adrián⟫

  Confirmaste los 3 puntos sin cambios.