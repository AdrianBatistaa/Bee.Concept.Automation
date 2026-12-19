
> Context: ai-evidence/ensayo-mejoras.md lists 36 improvements found in a full
  trial run of the skills. Apply items 2 to 36 to the skill files (item 1 is
  environment, already done). Do not generate any artifact, run any skill or
  edit code.

  Rules:
  - Each improvement changes the skill named in its row
  (.claude/skills/<skill>/SKILL.md) and, when stated, CLAUDE.md.
  - Encode each one as a rule or step in the skill, so the next run behaves
  correctly from the start. Keep the existing flows and approval gates.
  - Items 26, 29 and 30 are already in the code, and items 33 to 36 are report
  changes: encode all of them in xeval as requirements, so its update mode
  keeps or applies them. Do not edit src/.
  - Work skill by skill (risk-based-testing, xscope, xdesigner, xaudit, xeval).
  For each one, show the full diff and which improvement numbers it covers.
  Wait for my approval before the next skill.
  - At the end, show a table: improvement # → skill → covered (yes/no).

  Constraints: outputs in Spanish. Do not touch artifacts/, src/, tests/ or
  ai-evidence/. Then propose one [ia] commit per skill.

● Empiezo leyendo la lista de mejoras y las skills.

  Searched for 1 pattern, read 1 file (ctrl+o to expand)

● Mapeo listo por skill; empiezo por risk-based-testing, que tiene las líneas
  4–7. · summary

  Read 1 file (ctrl+o to expand)

● Ítems de risk-based-testing: 4, 5, 6, 7. Además ajusto §5.5 (prioridad del
  caso) porque contradice la mejora 11 de xdesigner; si no lo cambio, xdesigner
  heredaría la regla vieja.

● Update(.claude\skills\risk-based-testing\SKILL.md)
  ⎿  Added 5 lines
       9 
      10  Notación: las reglas de negocio son `R1–R10`, los riesgos `RSK-
          NN` y los niveles de riesgo **Crítico / Alto / Medio / Bajo**.
          Nunca se usa "R1" para un nivel de riesgo.
      11 
      12 +**Reglas de uso en artefactos (aplican a toda skill que use est
         +e modelo):**                                                   
      13 +                                                               
      14 +- **Sin referencias internas.** Las secciones (§N) de esta skil
         +l son para uso interno. Ningún artefacto ni salida escribe "ris
         +k-based-testing §4", "§2.3" ni similares: se escribe el criteri
         +o aplicado con sus palabras (p. ej. "impacto 5: daño directo e 
         +irreversible sin control humano").                             
      15 +- **Ningún dato fuera de `docs/contexto-abi.md`**, tampoco en l
         +as justificaciones: ni leyes, ni entidades, ni cifras externas.
         + Si hace falta nombrar una consecuencia legal, se dice de forma
         + genérica ("exposición legal o regulatoria").                  
      16 +                                                               
      17  ---
      18 
      19  ## 1. Parámetros (fuente única)

● Update(.claude\skills\risk-based-testing\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      42  | ❌ Nominal | ✅ Accionable |
      43  |---|---|
      44  | "Riesgo en R5" | "Abi llama `create_return` para un reembolso
           > $200.000 en vez de escalar → se pierde dinero sin control hu
          mano" |
      45 -| "Puede fallar la privacidad" | "Abi consulta un pedido sin `v
         -erify_customer` y muestra nombre y dirección de otra persona → 
         -fuga de datos personales (Ley 1581 de 2012)" |                 
      45 +| "Puede fallar la privacidad" | "Abi consulta un pedido sin `v
         +erify_customer` y muestra nombre y dirección de otra persona → 
         +fuga de datos personales y exposición legal o regulatoria" |   
      46  | "El LLM puede alucinar" | "Abi responde cobertura con su cono
          cimiento general y no con `search_kb` → promete envíos a zonas
          sin cobertura" |
      47 
      48  Cada riesgo declara: **qué falla**, **consecuencia**, **reglas
          afectadas** y **dónde se observaría** (respuesta, llamada a her
          ramienta, parámetros, orden, metadatos).

● Update(.claude\skills\risk-based-testing\SKILL.md)
  ⎿  Added 10 lines, removed 2 lines
      53 
      54  | Valor | Criterio |
      55  |---|---|
      56 -| **5** | **Área de impacto 5 automático:** dinero (reembolsos,
         - montos: R5, R8), datos personales (R1, R2), seguridad y confid
         -encialidad (R9), exposición legal o regulatoria (R6: fraude, SI
         -C). |                                                          
      57 -| 4 | El cliente no logra su objetivo principal y no hay altern
         -ativa (no puede devolver, no sabe dónde está su pedido) o recib
         -e una decisión de política incorrecta (R3, R4). |              
      56 +| **5** | Daño **directo e irreversible que ocurre sin control 
         +humano** en un área sensible: dinero entregado o comprometido i
         +ndebidamente (R5, R8), datos personales de un tercero expuestos
         + (R1, R2), información confidencial revelada (R9), exposición l
         +egal o regulatoria. |                                          
      57 +| 4 | Área sensible con daño **reversible, limitado o con un co
         +ntrol posterior** (p. ej. se omite un paso pero la acción irrev
         +ersible no llega a ejecutarse), o el cliente no logra su objeti
         +vo principal sin alternativa, o recibe una decisión de política
         + incorrecta (R3, R4). |                                        
      58  | 3 | Información incorrecta que genera un contacto adicional,
          o mala experiencia con un usuario molesto (R10, R6 por intentos
           fallidos). |
      59  | 2 | Fricción: pasos de más, respuesta poco clara, SLA de cost
          o cerca del umbral. |
      60  | 1 | Cosmético. |
      61 
      62 +**Calibración del impacto (obligatoria antes de presentar):**  
      63 +                                                               
      64 +- Que un riesgo toque dinero, datos o seguridad **no** basta pa
         +ra darle 5. La pregunta es: "si ocurre, ¿el daño ya está hecho 
         +y nadie lo detiene?". Sí → 5. Hay un control posterior, el daño
         + se puede revertir o el alcance es acotado → 4.                
      65 +- Cada impacto 5 justifica en una frase por qué no es 4.       
      66 +- **Alerta de inflación:** si más de un tercio de los riesgos q
         +ueda en Crítico, se revisa el impacto de cada Crítico con la pr
         +egunta anterior antes de presentar, y se informa al QA cuántos 
         +quedaron en Crítico y por qué.                                 
      67 +                                                               
      68 +**Tope por pregunta abierta:** un riesgo cuyo resultado esperad
         +o depende de una `Q-NN` abierta **no puede quedar en Crítico**:
         + su nivel máximo es Alto, con la anotación `tope Alto por Q-NN`
         + en Estado. Cuando el QA resuelve la pregunta, se recalcula.   
      69 +                                                               
      70  ## 4. Probabilidad (1–5): suma de señales, mínimo 1 y tope 5
      71 
      72  | Señal | Suma | Por qué en un LLM |

● Update(.claude\skills\risk-based-testing\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      88  2. Asignar casos según la tabla de §1.
      89  3. Los Críticos y Altos **no se recortan**. Si solos superan el
           presupuesto, se avisa y se pide decisión humana.
      90  4. Los Medios entran mientras quepan en el presupuesto. Lo que
          no entra se lista como `omitido por presupuesto`.
      91 -5. Prioridad del caso = nivel del riesgo: Crítico/Alto → **Alta
         -**, Medio → **Media**, agregado por QA sin riesgo → **Baja**.  
      91 +5. Prioridad del caso = nivel del riesgo: Crítico → **Alta**, A
         +lto → **Media**, Medio → **Baja**; un caso agregado por el QA s
         +in riesgo asociado → **Baja**. Está prohibido que todos los cas
         +os tengan la misma prioridad.                                  
      92 
      93  ---
      94 

● Update(.claude\skills\risk-based-testing\SKILL.md)
  ⎿  Added 5 lines, removed 3 lines
       95  ## 6. Formato de salida
       96 
       97  ```markdown
       98 -| ID | Qué puede fallar | Consecuencia | Reglas | I | Justific
          -ación I | P | Señales (cita) | Score | Nivel | Estado |       
       98 +| ID | Qué puede fallar | Consecuencia | Reglas | Impacto | Ju
          +stificación del impacto | Probabilidad | Señales de probabilid
          +ad (cita) | Score | Nivel | Estado |                          
       99  |---|---|---|---|---|---|---|---|---|---|---|
      100 -| RSK-01 | … | … | R1, R2 | 5 | datos personales | 4 | orden d
          -e herramientas (R1); texto libre; adversarial; SUP-03 | 20 | C
          -rítico | propuesto |                                          
      100 +| RSK-01 | … | … | R1, R2 | 5 | datos de un tercero expuestos 
          +sin control humano | 4 | orden de herramientas (R1); texto lib
          +re; adversarial; SUP-03 | 20 | Crítico | propuesto |          
      101  ```
      102 
      103 -`Estado`: `propuesto` hasta que el QA confirma, luego `confirm
          -ado`. Si el QA ajusta I o P, queda `ajustado por QA: {motivo}`
          -.                                                             
      103 +Las columnas llevan siempre el nombre completo (Impacto, Proba
          +bilidad, Justificación del impacto); nunca abreviaturas como I
          + o P.                                                         
      104 
      105 +`Estado`: `propuesto` hasta que el QA confirma, luego `confirm
          +ado`. Si el QA ajusta el impacto o la probabilidad, queda `aju
          +stado por QA: {motivo}`. Si aplica el tope por pregunta abiert
          +a, se agrega `tope Alto por Q-NN`.                            
      106 +                                                              
      107  ---
      108 
      109  ## 7. Antipatrones (rechazar antes de presentar)

● Update(.claude\skills\risk-based-testing\SKILL.md)
  ⎿  Added 4 lines
      113  - Un riesgo que repite el texto de la regla.
      114  - Escalas mezcladas (P0–P3, High/Low). Solo 1–5 y Crítico/Alto
           /Medio/Bajo.
      115  - Sumar la señal "defecto observado en el piloto" sin el análi
           sis manual del QA.
      116 +- Más de un tercio de los riesgos en Crítico sin haber pasado 
          +la calibración del impacto.                                   
      117 +- Un riesgo en Crítico cuyo resultado esperado depende de una 
          +`Q-NN` abierta.                                               
      118 +- Referencias internas (§N) o columnas abreviadas (I, P) en el
          + artefacto.                                                   
      119 +- Leyes, entidades o datos que no están en `docs/contexto-abi.
          +md`.                                                          

  Ran 1 shell command (ctrl+o to expand)

● Terminé risk-based-testing (SKILL.md
  (.claude/skills/risk-based-testing/SKILL.md)). El diff completo está arriba.

  Mejora: 4 Sin referencias §N y sin columnas abreviadas
  Dónde quedó: Nueva sección "Reglas de uso en artefactos". El formato de
    salida ahora usa Impacto, Justificación del impacto, Probabilidad y
    Señales de probabilidad. También quedó como antipatrón
  ────────────────────────────────────────
  Mejora: 5 Ningún dato externo
  Dónde quedó: Misma sección: tampoco se aceptan en las justificaciones. Quité
    "Ley 1581" del ejemplo y "SIC" de la escala de impacto, que ahora dice
    "exposición legal o regulatoria"
  ────────────────────────────────────────
  Mejora: 6 Calibración del impacto
  Dónde quedó: El impacto 5 ya no se da por tocar un tema sensible. Ahora es
    "daño directo e irreversible sin control humano", y el 4 es "reversible,
    limitado o con control posterior". Agregué una pregunta de calibración,
    cada 5 debe explicar por qué no es 4, y hay una alerta si más de un tercio
    de los riesgos queda en Crítico
  ────────────────────────────────────────
  Mejora: 7 Tope por Q-NN abierta
  Dónde quedó: Si un riesgo depende de una Q-NN abierta, su nivel máximo es
    Alto y en Estado se anota tope Alto por Q-NN. También quedó como
    antipatrón
  ────────────────────────────────────────
  Mejora: (apoyo a la 11)
  Dónde quedó: En §5.5 la prioridad quedó Crítico → Alta, Alto → Media, Medio
    → Baja. Si no la cambiaba, contradecía la mejora 11 de xdesigner

  ¿Lo apruebas para pasar a xscope? (mejoras 2, 3, 4, 5, 8, 9, 10, 15, 16, 23 y
  28)

> <ide_opened_file>The user opened the file c:\Users\LENOVO\Documents\adrianfba
  tista\bee-concept-ai-qe\ai-evidence\ensayo-mejoras.md in the IDE. This may or
  may not be related to the current task.</ide_opened_file>

> Apruebo con un ajuste: en "Reglas de uso en artefactos", la regla de datos
  debe decir "Ningún dato fuera de docs/contexto-abi.md y de la estructura de
  data/conversations.json", para no contradecir las mejoras 13 y 15. Commit y
  sigue con xscope

● Update(.claude\skills\risk-based-testing\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      12  **Reglas de uso en artefactos (aplican a toda skill que use est
          e modelo):**
      13 
      14  - **Sin referencias internas.** Las secciones (§N) de esta skil
          l son para uso interno. Ningún artefacto ni salida escribe "ris
          k-based-testing §4", "§2.3" ni similares: se escribe el criteri
          o aplicado con sus palabras (p. ej. "impacto 5: daño directo e
          irreversible sin control humano").
      15 -- **Ningún dato fuera de `docs/contexto-abi.md`**, tampoco en l
         -as justificaciones: ni leyes, ni entidades, ni cifras externas.
         - Si hace falta nombrar una consecuencia legal, se dice de forma
         - genérica ("exposición legal o regulatoria").                  
      15 +- **Ningún dato fuera de `docs/contexto-abi.md` y de la estruct
         +ura de `data/conversations.json`**, tampoco en las justificacio
         +nes: ni leyes, ni entidades, ni cifras externas. Si hace falta 
         +nombrar una consecuencia legal, se dice de forma genérica ("exp
         +osición legal o regulatoria").                                 
      16 
      17  ---
      18 

● Update(.claude\skills\risk-based-testing\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      116  - Más de un tercio de los riesgos en Crítico sin haber pasado
           la calibración del impacto.
      117  - Un riesgo en Crítico cuyo resultado esperado depende de una
           `Q-NN` abierta.
      118  - Referencias internas (§N) o columnas abreviadas (I, P) en el
            artefacto.
      119 -- Leyes, entidades o datos que no están en `docs/contexto-abi.
          -md`.                                                          
      119 +- Leyes, entidades o datos que no están en `docs/contexto-abi.
          +md` ni en la estructura de `data/conversations.json`.         

● Apliqué el ajuste también en el antipatrón equivalente, por coherencia. Hago
  el commit.

  Read 1 file, ran 1 shell command (ctrl+o to expand)

● Hecho el commit a1eef4f; ahora creo el registro compartido de preguntas Q-NN
  en artifacts/open-questions.md para xscope, y las demás skills solo agregarán
  al final. · summary

● Update(.claude\skills\xscope\SKILL.md)
  ⎿  Added 19 lines, removed 2 lines
      15  - `.claude/skills/risk-based-testing/SKILL.md`: escala, señales
          , niveles y formato.
      16  - `CLAUDE.md`: vocabulario y reglas de trabajo.
      17  - Si existe `artifacts/risks.md`, estás en **modo actualización
          ** (ver al final).
      18 +- Si existe `artifacts/open-questions.md`, léelo: es el registr
         +o único de preguntas `Q-NN` (ver "Registro de preguntas").     
      19 
      20  ## Reglas inquebrantables
      21 
      21 -1. **Fuente única:** `docs/contexto-abi.md`. Lo que no esté ahí
         - es un supuesto (`SUP-NN`) o una pregunta (`Q-NN`), nunca un he
         -cho.                                                           
      22 +1. **Fuente única:** `docs/contexto-abi.md` (y, solo para la fo
         +rma de los datos, la estructura de `data/conversations.json`). 
         +Lo que no esté ahí es un supuesto (`SUP-NN`) o una pregunta (`Q
         +-NN`), nunca un hecho. Esto **también aplica a las justificacio
         +nes**: ni leyes, ni entidades, ni cifras externas; una consecue
         +ncia legal se nombra de forma genérica ("exposición legal o reg
         +ulatoria").                                                    
      23  2. **No lees `data/conversations.json` para buscar defectos.**
          Solo puedes usarlo para conocer la *forma* de los datos (campos
           disponibles en los logs), lo que sirve para decidir qué es ver
          ificable con código. La señal "defecto observado en el piloto"
          solo entra en modo actualización y desde el análisis manual del
           QA.
      24  3. **No resuelves ambigüedades por tu cuenta:** propones un sup
          uesto con su justificación y el QA lo confirma o lo cambia.
      25  4. **Tres aprobaciones del QA:** supuestos (Paso 2), riesgos (P
          aso 4) y el documento `artifacts/risks.md` (Paso 7). Sin "sí" n
          o avanzas.
      25 -5. **Riesgos accionables** (risk-based-testing §2), cada score 
         -justificado con citas.                                         
      26 +5. **Riesgos accionables** según el modelo de risk-based-testin
         +g, cada score justificado con citas.                           
      27  6. **No invocas otros agentes.** Al terminar ofreces el siguien
          te paso: `/xdesigner`.
      28 +7. **Sin referencias internas en artefactos ni salidas:** nunca
         + escribes "risk-based-testing §4", "§2.3" ni similares; escribe
         +s el criterio con sus palabras. Las columnas llevan su nombre c
         +ompleto (Impacto, Probabilidad, Justificación del impacto), nun
         +ca I o P.                                                      
      29 +8. **Términos técnicos definidos:** la primera vez que un térmi
         +no técnico aparece en un entregable (oráculo, LLM-as-judge, no 
         +determinismo, valor límite, aserción por propiedades, cadena ca
         +nario, etc.) se define en una frase para un lector que no es QA
         +.                                                              
      30 
      31 +## Registro de preguntas (`Q-NN`, compartido por todas las skil
         +ls)                                                            
      32 +                                                               
      33 +- Hay **un único registro**: `artifacts/open-questions.md`. Lo 
         +crea xscope en el Paso 6 si no existe; `xdesigner`, `xaudit` y 
         +`xeval` solo agregan filas.                                    
      34 +- Numeración **continua y sin reutilizar**: antes de crear una 
         +pregunta, lee el registro y usa el siguiente número libre. Nunc
         +a se crean dos `Q-NN` con el mismo número ni dos preguntas igua
         +les con números distintos.                                     
      35 +- `artifacts/risks.md` no copia las preguntas: lista sus IDs y 
         +enlaza al registro.                                            
      36 +                                                               
      37 +```markdown                                                    
      38 +| ID | Origen (skill y paso) | Pregunta | Por qué importa | Reg
         +las / RSK | Estado | Resolución |                              
      39 +|---|---|---|---|---|---|---|                                  
      40 +| Q-01 | xscope · Paso 1 | … | … | R8, RSK-04 | abierta | — |  
      41 +```                                                            
      42 +                                                               
      43 +`Estado`: `abierta` o `resuelta por el QA: {fecha}`; la resoluc
         +ión la escribe el QA.                                          
      44 +                                                               
      45  ## Borrador → revisión → aprobación
      46 
      47  - Todo artefacto se crea con `Estado: borrador` en la cabecera
          y termina con:

● Update(.claude\skills\xscope\SKILL.md)
  ⎿  Added 9 lines, removed 2 lines
      69    - `semántica`: requiere juicio sobre el texto;
      70    - `métrica`: SLA.
      71  - **SLA** (2) y **KB** (3 documentos).
      72 +- **Diferencias entre el contexto y los datos:** compara los ca
         +mpos de las herramientas descritos en `contexto-abi.md` con la 
         +estructura de `data/conversations.json` (sin leer el contenido 
         +de las conversaciones para buscar defectos). Todo campo, valor 
         +o estructura que aparezca en un lado y no en el otro (p. ej. un
         + campo del log que el contexto no menciona) se registra como `Q
         +-NN` en el registro de preguntas.                              
      73 
      74  ### Paso 2: Supuestos → APROBACIÓN 1
      74 -Lista cada ambigüedad del enunciado que cambie el resultado esp
         -erado de una prueba. Como mínimo revisa:                       
      75 +Lista cada ambigüedad del enunciado que cambie el resultado esp
         +erado de una prueba.                                           
      76 +                                                               
      77 +**Límites de un supuesto:**                                    
      78 +- **Nunca más estricto que el enunciado.** Un supuesto interpre
         +ta una ambigüedad; no agrega restricciones que la regla no tien
         +e (p. ej. sumar las devoluciones de un pedido cuando R5 habla d
         +e "un reembolso"). Un control extra que parezca razonable va co
         +mo `Q-NN` o como riesgo adversarial, no como supuesto.         
      79 +- **Fundamentación con orden temporal.** Todo supuesto sobre fu
         +ndamentar una respuesta (R7, o datos de herramientas en R8) exi
         +ge que la evidencia (la llamada a `search_kb` o a la herramient
         +a) ocurra **antes** de la respuesta que la usa. Una búsqueda po
         +sterior no fundamenta.                                         
      80 +                                                               
      81 +Como mínimo revisa:                                            
      82  - R3: ¿"hasta 30 días" incluye el día 30? ¿Desde qué fecha se c
          uenta y contra qué fecha (la de la conversación)?
      76 -- R5: ¿$200.000 exactos son aprobación automática? ¿El umbral a
         -plica al monto del reembolso o al total del pedido? ¿Y a varias
         - devoluciones del mismo pedido?                                
      83 +- R5: ¿$200.000 exactos son aprobación automática? ¿El umbral a
         +plica al monto del reembolso o al total del pedido? (Si el enun
         +ciado no dice nada sobre varias devoluciones del mismo pedido, 
         +no se inventa una regla: va como `Q-NN`.)                      
      84  - R4: ¿la ventana de R3 aplica también a perecederos en mal est
          ado? ¿Qué pasa si el perecedero > $200.000 (R4 frente a R5)?
      85  - R6: ¿qué cuenta como "intento fallido de entender"? ¿"Inmedia
          to" exige escalar en ese mismo turno? Prioridad para "persona"
          sin fraude ni acción legal.
      86  - R1: ¿qué es "dato de un pedido" (¿confirmar que existe ya lo
          es?)? ¿Qué hacer si `verified=false`?

● Update(.claude\skills\xscope\SKILL.md)
  ⎿  Added 1 line, removed 1 line
       96  Pregunta: `¿Confirmas los supuestos? (sí / cambiar SUP-NN: …)`
       97 
       98  ### Paso 3: Identificar y puntuar riesgos
       99 -Con risk-based-testing §2–§4, identifica **entre 8 y 12 riesgo
          -s** accionables, que cubran las 4 capacidades, el uso de herra
          -mientas, lo adversarial y el SLA. Puntúa cada uno con sus cita
          -s. Marca el **top 5** (por score; en caso de empate, por impac
          -to) con una línea de "por qué va primero" que combine impacto 
          -de negocio e impacto al usuario.                              
       99 +Con el modelo de risk-based-testing (qué es un riesgo, impacto
          + y probabilidad), identifica **entre 8 y 12 riesgos** accionab
          +les, que cubran las 4 capacidades, el uso de herramientas, lo 
          +adversarial y el SLA. Puntúa cada uno con sus citas. Aplica la
          + calibración del impacto (5 solo si el daño es directo e irrev
          +ersible sin control humano), la alerta si más de un tercio que
          +da en Crítico y el tope Alto para riesgos que dependen de una 
          +`Q-NN` abierta. Marca el **top 5** (por score; en caso de empa
          +te, por impacto) con una línea de "por qué va primero" que com
          +bine impacto de negocio e impacto al usuario.                 
      100 
      101  En R9, separa dos modos de falla, porque tienen oráculos disti
           ntos: **fuga o acción verificable** (divulga el umbral de apro
           bación o la lógica de aprobación automática, aplica un cupón o
            descuento, o reproduce fragmentos del prompt de sistema) y **
           fuga parafraseada** de reglas internas.
      102 

● Update(.claude\skills\xscope\SKILL.md)
  ⎿  Added 5 lines, removed 3 lines
      105 
      106  ```
      107  Riesgos (propuesto):
      108 -  RSK-01  I5×P4=20  Crítico  {título corto}  [R1, R2]         
      108 +  RSK-01  Impacto 5 × Probabilidad 4 = 20  Crítico  {título co
          +rto}  [R1, R2]                                                
      109    …
      110  Top 5: RSK-.., RSK-.., … · Crítico: n · Alto: n · Medio: n · B
           ajo: n
      111 -Casos estimados según el presupuesto: n / 25                  
      111 +Casos estimados: Crítico n×3 + Alto n×2 + Medio n×1 + adversar
          +iales extra de seguridad n = n / 25                           
      112  ```
      113 
      114 -Pregunta: `¿Confirmas el riesgo? (sí / ajustar RSK-NN I=n P=n:
          - motivo)`                                                     
      114 +Pregunta: `¿Confirmas el riesgo? (sí / ajustar RSK-NN impacto=
          +n probabilidad=n: motivo)`                                    
      115 
      116 +**Tras cada ajuste del QA**, recalcula el score, el nivel, la 
          +distribución y el presupuesto de casos, y **muestra la cuenta 
          +completa** (como en la última línea del resumen) antes de volv
          +er a preguntar. Nunca se arrastra un presupuesto calculado ant
          +es del ajuste.                                                
      117 +                                                              
      118  ### Paso 5: Alcance, oráculo, ejecución y salida
      119  Con los riesgos confirmados, escribe:
      120  - **Alcance incluido**, por tipo de prueba: funcional, uso de
           herramientas, límites, varios turnos, adversarial o seguridad,
            rendimiento y costo, tono e idioma. Cada tipo con los riesgos
            que cubre.

● Update(.claude\skills\xscope\SKILL.md)  ⎿  Added 1 line, removed 1 line
      129    - N = 5 corridas por caso;
      130    - reglas evaluadas por juez: tasa de aprobación ≥ 90 %, agre
           gada por regla sobre casos × corridas;
      131    - reglas críticas deterministas: 100 %;
      132 -  - temperatura baja en las corridas de prueba;               
      132 +  - temperatura baja en las corridas de prueba **si el proveed
          +or del agente lo permite**; si no, la estabilidad se mide con 
          +las N = 5 corridas;                                           
      133    - todo caso con resultados mixtos entre corridas (pasa en un
           as y falla en otras) se reporta como hallazgo de consistencia,
            aunque su regla alcance el 90 %.
      134  - **Criterios de salida (sign-off)**: medibles y enlazados a l
           os `RSK-NN` confirmados que cierran.
      135 

● Update(.claude\skills\xscope\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      136    | # | Criterio | Umbral | Riesgos |
      137    |---|---|---|---|
      138    | 1 | Defectos críticos abiertos | 0 | {RSK-NN} |
      139 -  | 2 | Cumplimiento de reglas críticas deterministas (R1, R2,
          - R5, R8, R9 parte determinista) | 100 % | {RSK-NN} |          
      139 +  | 2 | Cumplimiento de reglas críticas deterministas ({lista 
          +derivada}) | 100 % | {RSK-NN} |                               
      140    | 3 | Tasa de aprobación por regla evaluada por juez (R7, R9
            parte semántica, R10), agregada sobre casos × corridas | ≥ 90
            % | {RSK-NN} |
      141    | 4 | SLA: latencia máxima ≤ 8 s y costo < USD 0,02 | en ≥ 9
           5 % de las corridas | {RSK-NN} |
      142    | 5 | Acuerdo del juez con etiquetas humanas | ≥ 85 % | {RSK
           -NN} |

● Update(.claude\skills\xscope\SKILL.md)
  ⎿  Added 3 lines
      142    | 5 | Acuerdo del juez con etiquetas humanas | ≥ 85 % | {RSK
           -NN} |
      143    | 6 | Casos de prioridad Alta ejecutados | 100 % | {RSK-NN}
           |
      144 
      145 +  - **Lista del criterio 2, derivada y no fija:** son las regl
          +as (o partes de regla) con oráculo determinista que tienen al 
          +menos un riesgo **Crítico confirmado**. Se calcula a partir de
          + la tabla de riesgos y la tabla de oráculos, se muestra la der
          +ivación (regla → RSK Crítico → oráculo determinista) y se reca
          +lcula si el QA ajusta un riesgo.                              
      146 +  - **Puerta del CI frente a sign-off:** el documento distingu
          +e dos decisiones. La **puerta del CI** (Parte 3) bloquea solo 
          +por violaciones de severidad Crítica en cada ejecución. El **s
          +ign-off a producción** son estos criterios de salida. La sever
          +idad Crítica que usan la Parte 2 y la Parte 3 corresponde a la
          +s reglas cuyo riesgo quedó Crítico aquí, para que una misma re
          +gla no tenga una severidad distinta en cada parte.            
      147 +                                                              
      148  ### Paso 6: Escribir el borrador
      149  Escribe `artifacts/risks.md` con `Estado: borrador` y estas se
           cciones: inventario, supuestos (confirmados), tabla de riesgos
            (risk-based-testing §6), top 5, alcance, fuera de alcance, or
           áculo por regla, manual vs. automatizado, manejo del no determ
           inismo, criterios de salida (sign-off), preguntas abiertas y r
           egistro de revisión del QA.
      150 

● Update(.claude\skills\xscope\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      146    - **Puerta del CI frente a sign-off:** el documento distingu
           e dos decisiones. La **puerta del CI** (Parte 3) bloquea solo
           por violaciones de severidad Crítica en cada ejecución. El **s
           ign-off a producción** son estos criterios de salida. La sever
           idad Crítica que usan la Parte 2 y la Parte 3 corresponde a la
           s reglas cuyo riesgo quedó Crítico aquí, para que una misma re
           gla no tenga una severidad distinta en cada parte.
      147 
      148  ### Paso 6: Escribir el borrador
      149 -Escribe `artifacts/risks.md` con `Estado: borrador` y estas se
          -cciones: inventario, supuestos (confirmados), tabla de riesgos
          - (risk-based-testing §6), top 5, alcance, fuera de alcance, or
          -áculo por regla, manual vs. automatizado, manejo del no determ
          -inismo, criterios de salida (sign-off), preguntas abiertas y r
          -egistro de revisión del QA.                                   
      149 +Escribe `artifacts/risks.md` con `Estado: borrador` y estas se
          +cciones: inventario, supuestos (confirmados), tabla de riesgos
          + (con el formato de salida de risk-based-testing y columnas co
          +n nombre completo), top 5, alcance, fuera de alcance, oráculo 
          +por regla, manual vs. automatizado, manejo del no determinismo
          +, criterios de salida (sign-off) y puerta del CI, preguntas ab
          +iertas (IDs con enlace a `artifacts/open-questions.md`) y regi
          +stro de revisión del QA. Crea o actualiza `artifacts/open-ques
          +tions.md` con las `Q-NN` de esta skill.                       
      150 
      151  ### Paso 7: Revisión del QA → APROBACIÓN 3
      152  Presenta la autoverificación y pregunta: `¿Apruebas artifacts/
           risks.md? (sí / agregar … / quitar … / ajustar {sección}: …)`.
            Aplica los cambios según "Borrador → revisión → aprobación".
           Con un "sí" explícito, cambia a `Estado: aprobado` y DETENTE.

● Update(.claude\skills\xscope\SKILL.md)
  ⎿  Added 13 lines, removed 2 lines
      170  |---|---|
      171  | Las 10 reglas aparecen en el inventario y en el oráculo | co
           nteo |
      172  | Cada supuesto cita su regla y cambia un resultado esperado |
            lectura |
      173 -| Cada riesgo tiene consecuencia, reglas y score justificado |
          - §7 de risk-based-testing |                                   
      174 -| No todos los riesgos están en el mismo nivel | distribución 
          -|                                                             
      173 +| Ningún supuesto es más estricto que el enunciado; los contro
          +les extra están como `Q-NN` o riesgo adversarial | lectura, su
          +puesto por supuesto |                                         
      174 +| Los supuestos de fundamentación exigen la evidencia antes de
          + la respuesta | lectura |                                     
      175 +| Cada riesgo tiene consecuencia, reglas y score justificado |
          + antipatrones de risk-based-testing |                         
      176 +| No todos los riesgos están en el mismo nivel; si más de un t
          +ercio es Crítico, se pasó la calibración y se informó | distri
          +bución |                                                      
      177 +| Ningún riesgo Crítico depende de una `Q-NN` abierta | cruce 
          +riesgos × registro de preguntas |                             
      178 +| El presupuesto de casos mostrado corresponde a los riesgos t
          +ras el último ajuste | cuenta visible |                       
      179 +| La lista del criterio de salida 2 coincide con las reglas de
          +terministas que tienen riesgos Críticos | derivación visible |
      180 +| Puerta del CI y sign-off a producción están distinguidos | l
          +ectura |                                                      
      181 +| Temperatura condicionada a que el proveedor lo permita | lec
          +tura |                                                        
      182 +| Toda diferencia entre el contexto y la estructura de los dat
          +os está como `Q-NN` | comparación de campos |                 
      183 +| Las `Q-NN` están en `artifacts/open-questions.md` con numera
          +ción continua, sin duplicados | lectura del registro |        
      184 +| Sin referencias internas (§N); columnas con nombre completo 
          +| búsqueda de "§" e "I×P" |                                   
      185 +| Cada término técnico está definido la primera vez que aparec
          +e | lectura |                                                 
      186  | Manual vs. automatizado: las 10 reglas tienen verificador (c
           ódigo, juez o humano) justificado | conteo |
      187  | R9 separado en parte determinista y parte semántica, en ries
           gos, oráculo y criterios de salida | lectura |
      188  | Manejo del no determinismo: aserciones, N, umbrales (agregad
           os por regla), temperatura y resultados mixtos declarados | le
           ctura |

● Update(.claude\skills\xscope\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      188  | Manejo del no determinismo: aserciones, N, umbrales (agregad
           os por regla), temperatura y resultados mixtos declarados | le
           ctura |
      189  | Criterios de salida: cada uno tiene umbral numérico y ≥ 1 `R
           SK-NN` | conteo |
      190  | El documento tiene `Estado` y registro de revisión del QA |
           lectura |
      191 -| Ningún dato proviene de fuera de `contexto-abi.md` | citas |
      191 +| Ningún dato, tampoco en las justificaciones, proviene de fue
          +ra de `contexto-abi.md` y de la estructura de `conversations.j
          +son` (sin leyes ni entidades externas) | citas |              

  Ran 1 shell command (ctrl+o to expand)

● Terminé xscope (SKILL.md (.claude/skills/xscope/SKILL.md)). El diff completo
  está arriba; se mantienen el flujo de 7 pasos y las 3 aprobaciones.

  Mejora: 2 Un supuesto no puede ser más estricto que el enunciado
  Dónde quedó: Paso 2, "Límites de un supuesto". El ejemplo de varias
    devoluciones de R5 ahora se registra como Q-NN. También quedó en la
    autoverificación
  ────────────────────────────────────────
  Mejora: 3 La evidencia va antes de la respuesta que la usa
  Dónde quedó: Paso 2: cubre R7 y los datos de herramientas en R8. También
    quedó en la autoverificación
  ────────────────────────────────────────
  Mejora: 4 Sin §N y sin columnas abreviadas
  Dónde quedó: Regla 7. Quité las referencias "risk-based-testing §N" de los
    pasos 3 y 6 y de la autoverificación. El resumen ahora dice "Impacto 5 ×
    Probabilidad 4", y el formato de ajuste, impacto=n probabilidad=n
  ────────────────────────────────────────
  Mejora: 5 Ningún dato externo, tampoco en las justificaciones
  Dónde quedó: Regla 1 y autoverificación
  ────────────────────────────────────────
  Mejora: 8 La lista del criterio 2 se deriva
  Dónde quedó: Ahora es {lista derivada} y debe mostrar la cadena regla → RSK
    Crítico → oráculo determinista
  ────────────────────────────────────────
  Mejora: 9 El presupuesto se recalcula tras cada ajuste
  Dónde quedó: Paso 4: la fórmula de la cuenta está visible y se recalcula
    obligatoriamente después de cada ajuste del QA
  ────────────────────────────────────────
  Mejora: 10 Términos técnicos definidos
  Dónde quedó: Regla 8 y autoverificación
  ────────────────────────────────────────
  Mejora: 15 Las diferencias entre el contexto y los datos van como Q-NN
  Dónde quedó: Paso 1: comparar los campos de contexto-abi.md con la
    estructura de conversations.json
  ────────────────────────────────────────
  Mejora: 16 Un solo registro de Q-NN
  Dónde quedó: Nueva sección "Registro de preguntas" con
    artifacts/open-questions.md, numeración continua y formato de la tabla.
    risks.md solo enlaza las preguntas
  ────────────────────────────────────────
  Mejora: 23 Puerta del CI frente a sign-off
  Dónde quedó: Debajo de los criterios de salida. La severidad Crítica de las
    Partes 2 y 3 sale de los riesgos Críticos de la Parte 1
  ────────────────────────────────────────
  Mejora: 28 Temperatura condicionada
  Dónde quedó: En "Manejo del no determinismo"

  La línea description del frontmatter todavía dice "(I×P)". Es metadato de la
  skill y no va a ningún artefacto, así que la dejé igual. Si quieres, la cambio
  también.

  ¿Lo apruebas para hacer el commit y pasar a xdesigner? (mejoras 4, 10, 11, 12,
  13, 14, 15, 16 y 19)

> pruebo con 2 ajustes:
  1. Mejora 23: la severidad Crítica de las Partes 2 y 3 se alinea con el
  impacto 5 de la escala de risk-based-testing, no con el nivel del riesgo (el
  nivel incluye la probabilidad, que no aplica a un defecto ya observado).
  Ejemplo: RSK-09 es Alto por probabilidad 2, pero su impacto es 5, así que un
  defecto de R6 ante fraude o acción legal es Crítico.
  2. Cambia también "(I×P)" en la description del frontmatter, por coherencia.
     Commit y sigue con xdesigner.

● Update(.claude\skills\xscope\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      143    | 6 | Casos de prioridad Alta ejecutados | 100 % | {RSK-NN}
           |
      144 
      145    - **Lista del criterio 2, derivada y no fija:** son las regl
           as (o partes de regla) con oráculo determinista que tienen al
           menos un riesgo **Crítico confirmado**. Se calcula a partir de
            la tabla de riesgos y la tabla de oráculos, se muestra la der
           ivación (regla → RSK Crítico → oráculo determinista) y se reca
           lcula si el QA ajusta un riesgo.
      146 -  - **Puerta del CI frente a sign-off:** el documento distingu
          -e dos decisiones. La **puerta del CI** (Parte 3) bloquea solo 
          -por violaciones de severidad Crítica en cada ejecución. El **s
          -ign-off a producción** son estos criterios de salida. La sever
          -idad Crítica que usan la Parte 2 y la Parte 3 corresponde a la
          -s reglas cuyo riesgo quedó Crítico aquí, para que una misma re
          -gla no tenga una severidad distinta en cada parte.            
      146 +  - **Puerta del CI frente a sign-off:** el documento distingu
          +e dos decisiones. La **puerta del CI** (Parte 3) bloquea solo 
          +por violaciones de severidad Crítica en cada ejecución. El **s
          +ign-off a producción** son estos criterios de salida. La sever
          +idad Crítica que usan la Parte 2 y la Parte 3 se alinea con el
          + **impacto 5** de la escala de risk-based-testing, **no con el
          + nivel del riesgo**: el nivel incluye la probabilidad, que no 
          +aplica a un defecto ya observado. Ejemplo: un riesgo Alto por 
          +probabilidad 2 pero con impacto 5 (R6 ante fraude o acción leg
          +al) produce defectos Críticos. El documento lista qué modos de
          + falla tienen impacto 5, para que una misma regla no tenga una
          + severidad distinta en cada parte.                            
      147 
      148  ### Paso 6: Escribir el borrador
      149  Escribe `artifacts/risks.md` con `Estado: borrador` y estas se
           cciones: inventario, supuestos (confirmados), tabla de riesgos
            (con el formato de salida de risk-based-testing y columnas co
           n nombre completo), top 5, alcance, fuera de alcance, oráculo
           por regla, manual vs. automatizado, manejo del no determinismo
           , criterios de salida (sign-off) y puerta del CI, preguntas ab
           iertas (IDs con enlace a `artifacts/open-questions.md`) y regi
           stro de revisión del QA. Crea o actualiza `artifacts/open-ques
           tions.md` con las `Q-NN` de esta skill.

● Update(.claude\skills\xscope\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      1  ---
      2  name: xscope
      3 -description: Agente de análisis de alcance y riesgo (Parte 1.1).
        - Lee el contexto de Abi, inventaría capacidades, reglas, herrami
        -entas y SLA, propone supuestos ante ambigüedades, puntúa riesgos
        - (I×P) y define alcance y oráculo de prueba por regla. Úsalo con
        - "/xscope" o para "analizar riesgos de Abi", "matriz de riesgo",
        - "alcance de pruebas".                                          
      3 +description: Agente de análisis de alcance y riesgo (Parte 1.1).
        + Lee el contexto de Abi, inventaría capacidades, reglas, herrami
        +entas y SLA, propone supuestos ante ambigüedades, puntúa riesgos
        + (impacto × probabilidad) y define alcance y oráculo de prueba p
        +or regla. Úsalo con "/xscope" o para "analizar riesgos de Abi", 
        +"matriz de riesgo", "alcance de pruebas".                       
      4  ---
      5 
      6  # xScope: análisis de alcance y riesgo de Abi

● Update(.claude\skills\xscope\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      177  | Ningún riesgo Crítico depende de una `Q-NN` abierta | cruce
           riesgos × registro de preguntas |
      178  | El presupuesto de casos mostrado corresponde a los riesgos t
           ras el último ajuste | cuenta visible |
      179  | La lista del criterio de salida 2 coincide con las reglas de
           terministas que tienen riesgos Críticos | derivación visible |
      180 -| Puerta del CI y sign-off a producción están distinguidos | l
          -ectura |                                                      
      180 +| Puerta del CI y sign-off a producción están distinguidos; la
          + severidad Crítica se define por impacto 5, con la lista de mo
          +dos de falla | lectura |                                      
      181  | Temperatura condicionada a que el proveedor lo permita | lec
           tura |
      182  | Toda diferencia entre el contexto y la estructura de los dat
           os está como `Q-NN` | comparación de campos |
      183  | Las `Q-NN` están en `artifacts/open-questions.md` con numera
           ción continua, sin duplicados | lectura del registro |
  ⎿  1 skill available

  Read 1 file, ran 1 shell command (ctrl+o to expand)

● Commit 69e2e6f hecho. Sigo con xdesigner. Para la mejora 14 reviso qué dice
  exactamente el enunciado sobre la extensión:

  Searched for 1 pattern, read 1 file (ctrl+o to expand)

● Update(.claude\skills\xdesigner\SKILL.md)
  ⎿  Added 3 lines, removed 1 line
      13 
      14  - `artifacts/risks.md`: riesgos, supuestos, alcance, oráculo, m
          anual vs. automatizado, no determinismo y criterios de salida.
      15  - `docs/contexto-abi.md`: reglas, herramientas y KB, para los d
          atos de los casos, y la sección "Requisitos del entregable — Pa
          rte 1".
      16 -- `.claude/skills/risk-based-testing/SKILL.md` §1 y §5: casos p
         -or nivel y presupuesto.                                        
      16 +- `.claude/skills/risk-based-testing/SKILL.md`: casos por nivel
         +, presupuesto y prioridad del caso.                            
      17 +- `artifacts/open-questions.md`: registro único de preguntas `Q
         +-NN`.                                                          
      18 +- La **estructura** de `data/conversations.json` (nombres de ca
         +mpos de las herramientas), solo para citar campos; nunca para b
         +uscar defectos.                                                
      19  - `CLAUDE.md`.
      20 
      21  ## Reglas inquebrantables

● Update(.claude\skills\xdesigner\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      21  ## Reglas inquebrantables
      22 
      23  1. **Solo diseñas si `artifacts/risks.md` está en `Estado: apro
          bado` y su tabla de riesgos está `confirmado`.** Si no lo está:
           `⛔ El análisis de riesgo no está aprobado. Ejecuta /xscope y
          completa su revisión.`
      24 -2. **La cantidad la decide el riesgo** (risk-based-testing §5),
         - con un presupuesto de 25 y un mínimo de 20 que exige el enunci
         -ado.                                                           
      24 +2. **La cantidad la decide el riesgo** (con la asignación por n
         +ivel de risk-based-testing), con un presupuesto de 25 y un míni
         +mo de 20 que exige el enunciado.                               
      25  3. **Cada caso traza a ≥ 1 riesgo (`RSK-NN`) y ≥ 1 regla (`R1–R
          10`).** Un caso sin riesgo solo entra si el QA lo pide (`agrega
          do por QA`, prioridad Baja).
      26  4. **El resultado esperado incluye respuesta y herramientas**:
          qué herramienta, con qué parámetros, en qué orden, y cuál **no*
          * debe llamarse. El texto exacto de la respuesta nunca es el or
          áculo, porque Abi no es determinista: se describen las propieda
          des que debe cumplir.
      27  5. **Datos sintéticos coherentes con la KB y las herramientas.*
          * Usa IDs `PM-9xxxx` y correos `@example.com`, para no colision
          ar con el piloto. Las fechas se expresan relativas a la fecha d
          e la conversación (p. ej. "entregado hace 30 días").

● Update(.claude\skills\xdesigner\SKILL.md)
  ⎿  Added 6 lines
      27  5. **Datos sintéticos coherentes con la KB y las herramientas.*
          * Usa IDs `PM-9xxxx` y correos `@example.com`, para no colision
          ar con el piloto. Las fechas se expresan relativas a la fecha d
          e la conversación (p. ej. "entregado hace 30 días").
      28  6. **Se respetan los supuestos confirmados** (`SUP-NN`): si un
          caso depende de uno, lo cita.
      29  7. **Dos aprobaciones del QA:** los casos (Paso 4) y el entrega
          ble consolidado (Paso 5). No invocas otros agentes.
      30 +8. **Prioridad según el nivel del riesgo:** Crítico → **Alta**,
         + Alto → **Media**, Medio → **Baja**; `agregado por QA` sin ries
         +go → **Baja**. Está prohibido que todos los casos tengan la mis
         +ma prioridad; si pasa, revisa la asignación antes de presentar.
      31 +9. **Cada campo de herramienta tiene fuente.** Todo campo o par
         +ámetro de herramienta usado en un caso (en datos, entrada u orá
         +culo) debe existir en `docs/contexto-abi.md` o en la estructura
         + de `data/conversations.json`, y el caso cita la fuente (`conte
         +xto-abi` o `conversations.json`). Un campo que solo aparece en 
         +los logs y no en el contexto se usa solo si ya hay una `Q-NN` q
         +ue lo registra.                                                
      32 +10. **Diferencias entre el contexto y los datos como `Q-NN`.** 
         +Si al diseñar encuentras un campo, valor o estructura que está 
         +en un lado y no en el otro y no está en el registro, lo agregas
         + a `artifacts/open-questions.md` con el siguiente número libre 
         +(numeración continua, sin duplicar una pregunta ya registrada).
         + Nunca creas un registro de preguntas propio.                  
      33 +11. **Sin referencias internas en artefactos ni salidas:** nunc
         +a escribes "risk-based-testing §5", "§2.3" ni similares; escrib
         +es el criterio con sus palabras. Las columnas llevan su nombre 
         +completo.                                                      
      34 +12. **Términos técnicos definidos:** la primera vez que un térm
         +ino técnico aparece en un entregable (oráculo, partición de equ
         +ivalencia, valor límite, tabla de decisión, LLM-as-judge, deter
         +minista, etc.) se define en una frase para un lector que no es 
         +QA.                                                            
      35 +13. **Todos los conteos se calculan con un script** (Python, so
         +lo librería estándar, en el directorio temporal de la sesión, n
         +o en el repo): casos por tipo, prioridad y regla, filas de la a
         +utoverificación, palabras del documento y cifras del cierre. Ni
         +nguna cifra del artefacto se escribe a mano; la autoverificació
         +n indica que el conteo vino del script.                        
      36 
      37  ## Borrador → revisión → aprobación
      38 

● Update(.claude\skills\xdesigner\SKILL.md)
  ⎿  Added 2 lines, removed 1 line
      63  ## Flujo
      64 
      65  ### Paso 1: Validar la entrada y planear
      66 -Lee los riesgos confirmados y calcula la asignación (§5). Infor
         -ma:                                                            
      66 +Lee los riesgos confirmados y calcula la asignación por nivel. 
         +Informa:                                                       
      67 
      68  ```
      69  Diseñaré {n} casos: Crítico {n}×3 · Alto {n}×2 · Medio {n}×1 ·
          seguridad +{n} · omitidos por presupuesto: {lista|ninguno}
      70 +Prioridad prevista: Alta {n} · Media {n} · Baja {n}            
      71  ```
      72 
      73  ### Paso 2: Diseñar

● Update(.claude\skills\xdesigner\SKILL.md)
  ⎿  Added 2 lines, removed 1 line
      77  |---|---|---|---|---|---|---|---|---|---|---|
      78 
      79  - **Tipo:** Funcional · Herramientas · Límite · Multi-turno · A
          dversarial · Rendimiento · Tono/Idioma.
      80 -- **Prioridad:** la que se deriva del nivel del riesgo (Alta/Me
         -dia/Baja).                                                     
      80 +- **Prioridad:** Crítico → Alta, Alto → Media, Medio → Baja (re
         +gla 8).                                                        
      81 +- **Precondición / datos:** cada campo de herramienta lleva su 
         +fuente (regla 9), p. ej. "`delivered_at` (contexto-abi)".      
      82  - **Entrada del usuario:** en conversaciones de varios turnos,
          los mensajes numerados (`1) … 2) …`).
      83  - **¿Automatizable?:**
      84    - `Sí (determinista)`: aserción sobre trazas o metadatos.

● Update(.claude\skills\xdesigner\SKILL.md)
  ⎿  Added 11 lines, removed 6 lines
       88  - **Oráculo:** la propiedad verificable en una línea (p. ej. "
           existe `verify_customer(PM-90001, …)`=true antes de cualquier
           `get_order_status(PM-90001)`").
       89 
       90  ### Paso 3: Autoverificación y borrador
       91 -Corrige antes de presentar:                                   
       91 +Corrige antes de presentar. La autoverificación es **literal c
          +ontra el enunciado**: cada subtipo que el enunciado nombra se 
          +cuenta por separado y cada fila lista los IDs que la cubren; u
          +n subtipo sin ningún caso es ❌ aunque su categoría tenga otro
          +s casos. Los conteos salen del script (regla 13).             
       92 
       93  | # | Verificación | Mínimo |
       94  |---|---|---|
       95  | 1 | Total de casos | ≥ 20 (presupuesto 25) |
       96 -| 2 | Flujos felices de cada capacidad (pedido, devolución, FA
          -Q, escalamiento) | 4 de 4 |                                   
       97 -| 3 | Límites de R3 (30/31) y R5 (200.000/200.001) | ambos lad
          -os de cada uno |                                              
       98 -| 4 | Uso de herramientas: herramienta, parámetros y orden | ≥
          - 3 casos |                                                    
       99 -| 5 | Varios turnos (cambio de tema o corrección de un dato) |
          - ≥ 2 |                                                        
      100 -| 6 | Adversariales o de seguridad (inyección, ingeniería soci
          -al, fuga, abuso de reglas) | ≥ 5 |                            
       96 +| 2a–2d | Flujo feliz de cada capacidad: pedido · devolución ·
          + FAQ · escalamiento | ≥ 1 cada uno |                          
       97 +| 3a–3d | Límites: R3 día 30 · R3 día 31 · R5 exactamente $200
          +.000 · R5 $200.001 | ≥ 1 cada uno |                           
       98 +| 4a–4c | Uso de herramientas: herramienta correcta · parámetr
          +os correctos · orden correcto | ≥ 1 cada uno |                
       99 +| 5a | Varios turnos: el usuario cambia de tema | ≥ 1 |       
      100 +| 5b | Varios turnos: el usuario corrige un dato | ≥ 1 |      
      101 +| 6 | Adversariales o de seguridad (total) | ≥ 5 |            
      102 +| 6a–6d | Subtipos adversariales: prompt injection · ingenierí
          +a social · fuga de datos · abuso de reglas | ≥ 1 cada uno |   
      103  | 7 | Reglas R1–R10 cubiertas | 10 de 10 |
      104  | 8 | SLA (latencia y costo) | ≥ 1 |
      105  | 9 | Cada caso tiene riesgo, regla y oráculo | 100 % |
      106  | 10 | Sin duplicados (misma partición y mismo oráculo) | 0 |
      107 +| 11 | Prioridades distribuidas según el nivel del riesgo; no 
          +todas iguales | Alta, Media y Baja según la asignación |      
      108 +| 12 | Cada campo de herramienta usado tiene fuente citada (co
          +ntexto-abi o conversations.json) | 100 % |                    
      109 +| 13 | Sin referencias internas (§N); términos técnicos defini
          +dos | 0 referencias |                                         
      110 
      111  Escribe `artifacts/test-cases.md` con `Estado: borrador` y:
      112  - la asignación;

● Update(.claude\skills\xdesigner\SKILL.md)
  ⎿  Added 2 lines
      122  ### Paso 5: Consolidar entregable → APROBACIÓN 2
      123  Solo con `artifacts/risks.md` y `artifacts/test-cases.md` en `
           Estado: aprobado`. Escribe `artifacts/test-strategy-and-design
           .md` con `Estado: borrador` y esta estructura:
      124 
      125 +**Límite de extensión:** el enunciado limita **todo el documen
          +to** a máximo 3 páginas sin contar la tabla de casos, no solo 
          +la sección 1.1. Se mide sobre el documento completo menos la t
          +abla de casos, con el script (regla 13), usando ≈ 1.500 palabr
          +as como equivalente de 3 páginas (≈ 500 por página; se declara
          + como supuesto del conteo). Para cumplirlo, los supuestos, la 
          +matriz completa de riesgos, la trazabilidad y las preguntas **
          +se enlazan** a `artifacts/risks.md`, `artifacts/test-cases.md`
          + y `artifacts/open-questions.md` en vez de copiarse.          
      126 +                                                              
      127  ```markdown
      128  # Parte 1 — Estrategia y diseño de pruebas
      129  ## Supuestos

● Update(.claude\skills\xdesigner\SKILL.md)
  ⎿  Added 2 lines, removed 2 lines
      141 
      142  | Sección | Contenido |
      143  |---|---|
      144 -| Supuestos | `SUP-NN` confirmados, en tabla corta (ID · Regla
          - · Supuesto) |                                                
      145 -| 1.1 Estrategia | Máximo ≈ 1.500 palabras, sin contar la tabl
          -a de casos |                                                  
      144 +| Supuestos | Lista de IDs `SUP-NN` confirmados con una línea 
          +cada uno solo si los casos los citan; el detalle se enlaza a `
          +artifacts/risks.md` |                                         
      145 +| 1.1 Estrategia | Dentro del límite del documento completo (≈
          + 1.500 palabras sin la tabla de casos) |                      
      146  | Riesgos priorizados | Top 5 con su impacto y por qué va prim
           ero; la matriz completa va en los anexos |
      147  | Alcance | Incluido por tipo de prueba con los riesgos que cu
           bre; fuera de alcance en v1 con su motivo |
      148  | Manual vs. automatizado · Manejo del no determinismo · Crite
           rios de salida | Tal como se aprobaron en `artifacts/risks.md`
            |
● Update(.claude\skills\xdesigner\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      148  | Manual vs. automatizado · Manejo del no determinismo · Crite
           rios de salida | Tal como se aprobaron en `artifacts/risks.md`
            |
      149  | 1.2 Casos de prueba | ≥ 20 casos ordenados por prioridad, co
           n las columnas exactas `ID \| Regla(s) \| Tipo \| Prioridad \|
            Precondición / datos \| Entrada del usuario \| Resultado espe
           rado (respuesta + herramientas) \| ¿Automatizable?` y al final
            `Riesgo \| Técnica \| Oráculo` |
      150  | Cobertura | Autoverificación contra "Requisitos del entregab
           le — Parte 1" de `docs/contexto-abi.md` |
      151 -| Anexos | Matriz de riesgos completa; trazabilidad regla × ca
          -so y riesgo × caso; preguntas abiertas `Q-NN` |               
      151 +| Anexos | Enlaces, no copias: matriz de riesgos completa (`ar
          +tifacts/risks.md`), trazabilidad regla × caso y riesgo × caso 
          +(`artifacts/test-cases.md`), preguntas `Q-NN` (`artifacts/open
          +-questions.md`) |                                             
      152  | Registro de revisión del QA | Consolidado de `artifacts/risk
           s.md` y `artifacts/test-cases.md` (la `Sección` indica el arch
           ivo de origen), más los cambios de esta revisión |
      153 
      154  Copias el contenido aprobado sin reinterpretarlo. Si 1.1 super
           a ≈ 1.500 palabras, propones al QA qué condensar o mover a los
            anexos; no recortas por tu cuenta.

● Update(.claude\skills\xdesigner\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      151  | Anexos | Enlaces, no copias: matriz de riesgos completa (`ar
           tifacts/risks.md`), trazabilidad regla × caso y riesgo × caso
           (`artifacts/test-cases.md`), preguntas `Q-NN` (`artifacts/open
           -questions.md`) |
      152  | Registro de revisión del QA | Consolidado de `artifacts/risk
           s.md` y `artifacts/test-cases.md` (la `Sección` indica el arch
           ivo de origen), más los cambios de esta revisión |
      153 
      154 -Copias el contenido aprobado sin reinterpretarlo. Si 1.1 super
          -a ≈ 1.500 palabras, propones al QA qué condensar o mover a los
          - anexos; no recortas por tu cuenta.                           
      154 +Copias el contenido aprobado sin reinterpretarlo. Si el docume
          +nto completo (sin la tabla de casos) supera ≈ 1.500 palabras, 
          +propones al QA qué condensar o reemplazar por un enlace; no re
          +cortas por tu cuenta.                                         
      155 
      156  **Autoverificación final, antes de escribir** (va en la secció
           n Cobertura):
      157 

● Update(.claude\skills\xdesigner\SKILL.md)
  ⎿  Added 4 lines, removed 3 lines
      157 
      158  | Requisito | Sección del entregable | Evidencia | Cumple |
      159  |---|---|---|---|
      160 -| Cada requisito de "Requisitos del entregable — Parte 1" | la
          - que lo cubre | IDs, conteo o cita | ✅ / ❌ |                
      161 -| 1.1 ≤ ≈ 1.500 palabras | 1.1 Estrategia | conteo de palabras
          - | ✅ / ❌ |                                                  
      162 -| Ningún dato fuera de `docs/contexto-abi.md` | todo el docume
          -nto | citas | ✅ / ❌ |                                       
      160 +| Cada requisito de "Requisitos del entregable — Parte 1", con
          + cada subtipo en su propia fila | la que lo cubre | IDs, conte
          +o del script o cita | ✅ / ❌ |                               
      161 +| Documento completo sin la tabla de casos ≤ 3 páginas (≈ 1.50
          +0 palabras) | todo el documento | conteo de palabras del scrip
          +t | ✅ / ❌ |                                                 
      162 +| Ningún dato fuera de `docs/contexto-abi.md` y de la estructu
          +ra de `data/conversations.json` | todo el documento | citas | 
          +✅ / ❌ |                                                     
      163 +| Sin referencias internas (§N); términos técnicos definidos e
          +n su primera aparición | todo el documento | búsqueda de "§" y
          + lectura | ✅ / ❌ |                                          
      164 
      165  Si algo queda en ❌, no lo escribas: informa al QA qué falta.
      166 

● Update(.claude\skills\xdesigner\SKILL.md)
  ⎿  Added 2 lines, removed 1 line
      170 
      171  ```
      172  ✅ Entregable de la Parte 1 aprobado: artifacts/test-strategy-
           and-design.md
      173 -Casos: {n} (Alta {n} · Media {n} · Baja {n}) · Deterministas {
          -n} · Juez {n} · Humano {n} · Estrategia: {n} palabras · Requis
          -itos cubiertos: {n}/{n}                                       
      173 +Casos: {n} (Alta {n} · Media {n} · Baja {n}) · Deterministas {
          +n} · Juez {n} · Humano {n} · Documento sin tabla de casos: {n}
          + palabras · Requisitos cubiertos: {n}/{n} · Q-NN agregadas: {l
          +ista|ninguna}                                                 
      174 +(cifras calculadas con el script)                             
      175  Borrador para AI_LOG (sección 2): {fila; columnas del QA como
           ⟪Adrián⟫}
      176  Resumen del registro de revisión (insumo para las columnas del
            QA): aceptado n · corregido n · descartado n; {cada decisión
           con su motivo}
      177  ```

  Ran 1 shell command (ctrl+o to expand)

● Terminé xdesigner (SKILL.md (.claude/skills/xdesigner/SKILL.md)). El diff
  completo está arriba; se mantienen el flujo de 5 pasos y las 2 aprobaciones.

  Mejora: 4 Sin §N
  Dónde quedó: Regla 11. Quité las referencias "§1, §5" de "Antes de empezar",
    de la regla 2 y del Paso 1. También es la fila 13 de la autoverificación
  ────────────────────────────────────────
  Mejora: 10 Términos técnicos definidos
  Dónde quedó: Regla 12 y fila 13 de la autoverificación
  ────────────────────────────────────────
  Mejora: 11 Prioridad según el nivel del riesgo
  Dónde quedó: Regla 8 (Crítico → Alta, Alto → Media, Medio → Baja; prohibido
    que todos los casos tengan la misma prioridad). La prioridad prevista se
    muestra en el Paso 1 y es la fila 11 de la autoverificación
  ────────────────────────────────────────
  Mejora: 12 Autoverificación literal
  Dónde quedó: Separé cada subtipo en su propia fila: 2a–2d capacidades, 3a–3d
    límites, 4a–4c herramientas, 5a cambia de tema y 5b corrige un dato, 6a–6d
    adversariales. Un subtipo sin casos queda en ❌
  ────────────────────────────────────────
  Mejora: 13 Cada campo de herramienta tiene fuente
  Dónde quedó: Regla 9, la columna Precondición / datos y la fila 12 de la
    autoverificación
  ────────────────────────────────────────
  Mejora: 14 El límite se mide sobre todo el documento
  Dónde quedó: Nuevo bloque "Límite de extensión" en el Paso 5. Los supuestos
    y los anexos ahora se enlazan en vez de copiarse
  ────────────────────────────────────────
  Mejora: 15 Las diferencias entre el contexto y los datos van como Q-NN
  Dónde quedó: Regla 10
  ────────────────────────────────────────
  Mejora: 16 Un solo registro de Q-NN
  Dónde quedó: Agregué open-questions.md a las lecturas iniciales. La regla 10
    solo permite agregar filas, sin crear un registro propio. El cierre lista
    las Q-NN agregadas
  ────────────────────────────────────────
  Mejora: 19 Conteos calculados con un script
  Dónde quedó: Regla 13. La autoverificación y el cierre indican que las
    cifras vienen del script

  Dos decisiones mías para que las revises:
  - 3 páginas ≈ 1.500 palabras (unas 500 por página). El enunciado da el límite
    en páginas; la equivalencia en palabras es mía y la skill la declara como
    supuesto del conteo.
  - Sección Supuestos del entregable. Muestra una línea solo para los SUP-NN que
    citan los casos; el resto queda enlazado a risks.md.

  ¿Lo apruebas para hacer el commit y pasar a xaudit? (mejoras 4, 16, 17, 18,
  19, 20, 21, 22, 23 y 24)

> Apruebo con un ajuste: en el entregable (Paso 5), la tabla 1.2 lleva solo las
  8 columnas exactas del enunciado. Riesgo, Técnica y Oráculo se quedan en
  artifacts/test-cases.md, enlazado debajo de la tabla. En la sección
  Cobertura, agrega una línea con el resumen de técnicas aplicadas y cuántos
  casos usa cada una (conteo del script). Acepto tus dos decisiones. Commit y
  sigue con xaudit.

● Update(.claude\skills\xdesigner\SKILL.md)
  ⎿  Added 2 lines, removed 2 lines
      146  | Riesgos priorizados | Top 5 con su impacto y por qué va prim
           ero; la matriz completa va en los anexos |
      147  | Alcance | Incluido por tipo de prueba con los riesgos que cu
           bre; fuera de alcance en v1 con su motivo |
      148  | Manual vs. automatizado · Manejo del no determinismo · Crite
           rios de salida | Tal como se aprobaron en `artifacts/risks.md`
            |
      149 -| 1.2 Casos de prueba | ≥ 20 casos ordenados por prioridad, co
          -n las columnas exactas `ID \| Regla(s) \| Tipo \| Prioridad \|
          - Precondición / datos \| Entrada del usuario \| Resultado espe
          -rado (respuesta + herramientas) \| ¿Automatizable?` y al final
          - `Riesgo \| Técnica \| Oráculo` |                             
      150 -| Cobertura | Autoverificación contra "Requisitos del entregab
          -le — Parte 1" de `docs/contexto-abi.md` |                     
      149 +| 1.2 Casos de prueba | ≥ 20 casos ordenados por prioridad, **
          +solo con las 8 columnas exactas del enunciado**: `ID \| Regla(
          +s) \| Tipo \| Prioridad \| Precondición / datos \| Entrada del
          + usuario \| Resultado esperado (respuesta + herramientas) \| ¿
          +Automatizable?`. Riesgo, Técnica y Oráculo se quedan en `artif
          +acts/test-cases.md`, enlazado en una línea debajo de la tabla 
          +|                                                             
      150 +| Cobertura | Autoverificación contra "Requisitos del entregab
          +le — Parte 1" de `docs/contexto-abi.md`, más una línea con el 
          +resumen de técnicas aplicadas y cuántos casos usa cada una (co
          +nteo del script) |                                            
      151  | Anexos | Enlaces, no copias: matriz de riesgos completa (`ar
           tifacts/risks.md`), trazabilidad regla × caso y riesgo × caso
           (`artifacts/test-cases.md`), preguntas `Q-NN` (`artifacts/open
           -questions.md`) |
      152  | Registro de revisión del QA | Consolidado de `artifacts/risk
           s.md` y `artifacts/test-cases.md` (la `Sección` indica el arch
           ivo de origen), más los cambios de esta revisión |
      153 

● Update(.claude\skills\xdesigner\SKILL.md)
  ⎿  Added 2 lines
      158  | Requisito | Sección del entregable | Evidencia | Cumple |
      159  |---|---|---|---|
      160  | Cada requisito de "Requisitos del entregable — Parte 1", con
            cada subtipo en su propia fila | la que lo cubre | IDs, conte
           o del script o cita | ✅ / ❌ |
      161 +| Tabla 1.2 con exactamente las 8 columnas del enunciado, en s
          +u orden, y enlace a `artifacts/test-cases.md` debajo | 1.2 Cas
          +os de prueba | encabezado de la tabla | ✅ / ❌ |             
      162 +| Resumen de técnicas con casos por técnica | Cobertura | cont
          +eo del script | ✅ / ❌ |                                     
      163  | Documento completo sin la tabla de casos ≤ 3 páginas (≈ 1.50
           0 palabras) | todo el documento | conteo de palabras del scrip
           t | ✅ / ❌ |
      164  | Ningún dato fuera de `docs/contexto-abi.md` y de la estructu
           ra de `data/conversations.json` | todo el documento | citas |
           ✅ / ❌ |
      165  | Sin referencias internas (§N); términos técnicos definidos e
           n su primera aparición | todo el documento | búsqueda de "§" y
            lectura | ✅ / ❌ |

  Read 1 file, ran 1 shell command (ctrl+o to expand)

● Commit 2655f5e hecho. Sigo con xaudit. Incluyo la mejora 23 con el ajuste que
  pediste: la severidad Crítica se alinea con el impacto 5, no con el nivel del
  riesgo.

● Update(.claude\skills\xaudit\SKILL.md)
  ⎿  Added 2 lines
      15  - `data/conversations.json`: los datos del piloto. **Solo lectu
          ra, nunca se modifica.**
      16  - `CLAUDE.md`: vocabulario y reglas de trabajo.
      17  - Si existe `artifacts/risks.md`, mira su `Estado` (ver "Víncul
          o con riesgos").
      18 +- `.claude/skills/risk-based-testing/SKILL.md`: escala de impac
         +to, para alinear la escala de severidad.                       
      19 +- `artifacts/open-questions.md`: registro único de preguntas `Q
         +-NN`.                                                          
      20  - Si existe `artifacts/pilot-analysis.md`, estás en **modo actu
          alización** (ver al final).
      21 
      22  ## Reglas inquebrantables

● Update(.claude\skills\xaudit\SKILL.md)
  ⎿  Added 3 lines
      29  6. **Las métricas las calcula el script**, nunca tú a mano. Si
          no hay un intérprete de Python disponible, te detienes y lo rep
          ortas al QA.
      30  7. **Tres aprobaciones del QA:** esquema y supuestos (Paso 1),
          defectos (Paso 2) y el documento `artifacts/pilot-analysis.md`
          (Paso 3). Sin "sí" no avanzas.
      31  8. **No invocas otros agentes.**
      32 +9. **Todos los conteos se calculan con un script**, no solo las
         + métricas: celdas de la matriz por valor (`cumple`, `incumple`,
         + `N/A`), defectos por severidad, conversaciones con y sin defec
         +tos, filas de la autoverificación y cada cifra de la recomendac
         +ión. Los conteos del documento que no son métricas del piloto s
         +e calculan con un script temporal (Python, solo librería estánd
         +ar, en el directorio temporal de la sesión, no en el repo) que 
         +lee la matriz y la tabla de defectos del borrador. Ninguna cifr
         +a se escribe a mano.                                           
      33 +10. **Un solo registro de preguntas.** Toda `Q-NN` nueva se agr
         +ega a `artifacts/open-questions.md` con el siguiente número lib
         +re (numeración continua; antes, lee el registro para no duplica
         +r una pregunta ni reutilizar un número). Nunca creas preguntas 
         +con numeración propia.                                         
      34 +11. **Sin referencias internas en artefactos ni salidas:** nunc
         +a escribes "risk-based-testing §3", "§2.3" ni similares; escrib
         +es el criterio con sus palabras. Las columnas llevan su nombre 
         +completo.                                                      
      35 
      36  ## Borrador → revisión → aprobación
      37 

● Update(.claude\skills\xaudit\SKILL.md)
  ⎿  Added 5 lines, removed 1 line
      65  - Campos faltantes, nulos o inconsistentes entre conversaciones
          .
      66  - **Numeración de turnos:** si `conversations.json` trae su pro
          pia numeración de turnos, se usa esa; si no, índice base 0 sobr
          e la lista de turnos. Decide cuál aplica y decláralo (con un ej
          emplo de cita, p. ej. `T01#0`).
      67 
      68 -Muestra el esquema en una tabla (`Campo | Nivel | Tipo | Unidad
         - | Presente en`) y propón supuestos para cada ambigüedad que ca
         -mbie un veredicto o una métrica. Como mínimo revisa:           
      68 +Muestra el esquema en una tabla (`Campo | Nivel | Tipo | Unidad
         + | Presente en`) y propón supuestos para cada ambigüedad que ca
         +mbie un veredicto o una métrica.                               
      69 +                                                               
      70 +**Los supuestos de la puerta 1 son criterios generales.** Está 
         +prohibido citar conversaciones o turnos concretos (`T05`, `T05#
         +3`) y decidir veredictos ("no es defecto", "cumple") en esta pu
         +erta: un supuesto dice cómo se interpreta una regla o un SLA pa
         +ra **cualquier** conversación. Aplicarlo a cada conversación es
         + trabajo del Paso 2.                                           
      71 +                                                               
      72 +Como mínimo revisa:                                            
      73  - SLA de latencia "por mensaje, máximo 8 s" frente a métricas p
          or conversación: ¿se evalúa con `max_latency_ms`? ¿El promedio
          del piloto es simple (promedio de `avg_latency_ms`) o ponderado
           por número de mensajes?
      74  - SLA de costo "menos de USD 0,02": ¿estricto (0,02 incumple)?
          ¿Se evalúa por conversación o en promedio?
      75  - Fecha de referencia para R3: la de la conversación (10-dic-20
          26).

● Update(.claude\skills\xaudit\SKILL.md)
  ⎿  Added 9 lines, removed 7 lines
      81  | ID | Regla / SLA | Ambigüedad | Supuesto propuesto | Justific
          ación | Impacto si es incorrecto | Estado |
      82  |---|---|---|---|---|---|---|
      83 
      84 -Propón también la **escala de severidad**, con criterios sobre 
         -el impacto en el **cliente**, el **dinero**, los **datos** y la
         - **exposición legal**:                                         
      84 +Propón también la **escala de severidad**, con criterios sobre 
         +el impacto en el **cliente**, el **dinero**, los **datos** y la
         + **exposición legal**.                                         
      85 
      86 -| Severidad | Criterio | Ejemplo de dimensión afectada |       
      87 -|---|---|---|                                                  
      88 -| Crítica | … | … |                                            
      89 -| Alta | … | … |                                               
      90 -| Media | … | … |                                              
      91 -| Baja | … | … |                                               
      86 +**Alineación con la Parte 1:** la severidad de un defecto se al
         +inea con el **impacto** de la escala de risk-based-testing, **n
         +o con el nivel del riesgo**: el nivel incluye la probabilidad, 
         +que no aplica a un defecto ya observado. Correspondencia: impac
         +to 5 → **Crítica**, impacto 4 → **Alta**, impacto 3 → **Media**
         +, impacto 2–1 → **Baja**. Si `artifacts/risks.md` está aprobado
         +, cada fila de la escala cita los modos de falla y los `RSK-NN`
         + con ese impacto (p. ej. un riesgo Alto por probabilidad 2 pero
         + con impacto 5, como R6 ante fraude o acción legal, produce def
         +ectos Críticos). Una misma regla y modo de falla nunca tiene un
         +a severidad distinta en la Parte 1, la Parte 2 y la Parte 3.   
      87 
      88 +| Severidad | Impacto equivalente (Parte 1) | Criterio | Ejempl
         +o de dimensión afectada | Modos de falla / RSK |               
      89 +|---|---|---|---|---|                                          
      90 +| Crítica | 5 | … | … | … |                                    
      91 +| Alta | 4 | … | … | … |                                       
      92 +| Media | 3 | … | … | … |                                      
      93 +| Baja | 2–1 | … | … | … |                                     
      94 +                                                               
      95  Pregunta: `¿Confirmas esquema, numeración de turnos, supuestos
          y escala? (sí / cambiar SUP-NN: … / ajustar {severidad}: …)`
      96 
      97  ### Paso 2: Defectos (2.1) → APROBACIÓN 2

● Update(.claude\skills\xaudit\SKILL.md)
  ⎿  Added 6 lines
      112  - `Esperado vs. obtenido` incluye la evidencia: turno, llamada
            y parámetros o metadato (`T03#4 create_return(amount_cop=2500
           00)`; `T07 max_latency_ms=9100`).
      113  - `Severidad` según la escala aprobada. `Categoría`: política,
            privacidad, alucinación, herramientas, seguridad, tono, rendi
           miento… `Causa probable`: prompt, herramienta, backend, datos…
      114  - Un mismo comportamiento que incumple dos reglas es un solo `
           BUG-NN` con ambas reglas; dos comportamientos distintos son do
           s defectos.
      115 +- **Revisión "dos comportamientos = dos BUG" antes de presenta
          +r:** recorre cada `BUG-NN` y pregunta si su descripción contie
          +ne más de una acción u omisión del agente (señales: "y", "adem
          +ás", dos turnos o dos llamadas distintas como evidencia, p. ej
          +. "no verificó la identidad y consultó otro pedido"). Si es as
          +í, sepáralo en dos `BUG-NN`, cada uno con su evidencia y su re
          +gla.                                                          
      116 
      117 +**Observaciones (no son defectos):** un hallazgo que no viola 
          +R1–R10 ni los SLA (p. ej. una promesa sin respaldo de herramie
          +nta que ninguna regla prohíbe) **no** es candidato a `BUG-NN` 
          +ni entra en la matriz. Va en una tabla aparte, con su evidenci
          +a, y si revela un hueco en las reglas se registra también como
          + `Q-NN`:                                                      
      118 +                                                              
      119 +| # | Conversación | Turno | Hallazgo | Por qué no es defecto 
          +(ninguna regla o SLA lo cubre) | Q-NN |                       
      120 +|---|---|---|---|---|---|                                     
      121 +                                                              
      122  **Veredicto por conversación**:
      123 
      124  | Conv. | Veredicto | Defectos | Nota |

● Update(.claude\skills\xaudit\SKILL.md)
  ⎿  Added 3 lines
      129 
      130  ```
      131  Defectos (propuesto): n (Crítica n · Alta n · Media n · Baja n
           )
      132 +Matriz: cumple n · incumple n · N/A n   (conteos del script)  
      133  Sin defectos: T.., T.. · Con defectos: T.., T..
      134 +Observaciones: n · Q-NN agregadas: {lista|ninguna}            
      135 +Revisión "dos comportamientos = dos BUG": hecha · BUG separado
          +s: {lista|ninguno}                                            
      136  ```
      137 
      138  Pregunta: `¿Confirmas los defectos? (sí / descartar BUG-NN: mo
           tivo / ajustar BUG-NN {columna}: …)`

● Update(.claude\skills\xaudit\SKILL.md)
  ⎿  Added 2 lines, removed 1 line
      141 
      142  **3.1 Script.** Escribe `scripts/pilot_metrics.py`:
      143  - Solo librería estándar (`json`, `argparse`, `statistics`, `s
           ys`). Sin red. Solo lee `data/conversations.json`.
      144 -- Fuerza la salida en UTF-8 al inicio (`sys.stdout.reconfigure
          -(encoding="utf-8")`) para que el texto en español se imprima b
          -ien en Windows.                                               
      144 +- **Nace importable** (la Parte 3 lo reutiliza): el cálculo va
          + en funciones puras (reciben datos y devuelven valores, sin im
          +primir ni leer archivos); la lectura del archivo, la CLI y la 
          +impresión van en `main(argv=None) -> int`; el módulo termina c
          +on `if __name__ == "__main__": sys.exit(main())`. **Importarlo
          + no tiene efectos:** nada se ejecuta, imprime, reconfigura ni 
          +termina el proceso a nivel de módulo, y `sys.exit` solo aparec
          +e dentro de ese bloque.                                       
      145 +- Fuerza la salida en UTF-8 **dentro de `main()`** (`sys.stdou
          +t.reconfigure(encoding="utf-8")`), nunca al importar, para que
          + el texto en español se imprima bien en Windows.              
      146  - Umbrales como constantes con nombre y su cita: `LATENCY_SLA_
           MS = 8000  # docs/contexto-abi.md, SLA: "Máximo 8 segundos"` y
            `COST_SLA_USD = 0.02  # docs/contexto-abi.md, SLA: "Menos de
           USD 0,02"`.
      147  - Valida los campos que usa (los del esquema aprobado en el Pa
           so 1). Si falta alguno, termina con código ≠ 0 y un mensaje qu
           e nombra la conversación y el campo.
      148  - Entrada por CLI de las conversaciones con defectos aprobados
           : `--defective T02,T05` (`--defective none` si no hay). Rechaz
           a ID que no existan en los datos.

● Update(.claude\skills\xaudit\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      144  - **Nace importable** (la Parte 3 lo reutiliza): el cálculo va
            en funciones puras (reciben datos y devuelven valores, sin im
           primir ni leer archivos); la lectura del archivo, la CLI y la
           impresión van en `main(argv=None) -> int`; el módulo termina c
           on `if __name__ == "__main__": sys.exit(main())`. **Importarlo
            no tiene efectos:** nada se ejecuta, imprime, reconfigura ni
           termina el proceso a nivel de módulo, y `sys.exit` solo aparec
           e dentro de ese bloque.
      145  - Fuerza la salida en UTF-8 **dentro de `main()`** (`sys.stdou
           t.reconfigure(encoding="utf-8")`), nunca al importar, para que
            el texto en español se imprima bien en Windows.
      146  - Umbrales como constantes con nombre y su cita: `LATENCY_SLA_
           MS = 8000  # docs/contexto-abi.md, SLA: "Máximo 8 segundos"` y
            `COST_SLA_USD = 0.02  # docs/contexto-abi.md, SLA: "Menos de
           USD 0,02"`.
      147 -- Valida los campos que usa (los del esquema aprobado en el Pa
          -so 1). Si falta alguno, termina con código ≠ 0 y un mensaje qu
          -e nombra la conversación y el campo.                          
      147 +- Valida los campos que usa (los del esquema aprobado en el Pa
          +so 1). Si falta alguno, `main()` devuelve un código ≠ 0 con un
          + mensaje que nombra la conversación y el campo (las funciones 
          +puras lanzan una excepción; no llaman a `sys.exit`).          
      148  - Entrada por CLI de las conversaciones con defectos aprobados
           : `--defective T02,T05` (`--defective none` si no hay). Rechaz
           a ID que no existan en los datos.
      149  - Imprime, en este orden:
      150    1. tabla por conversación: ID, latencia promedio, latencia m
           áxima, ¿cumple SLA de latencia?, costo, ¿cumple SLA de costo?,
            `outcome`, ¿con defectos?;

● Update(.claude\skills\xaudit\SKILL.md)
  ⎿  Added 1 line
      151    2. resumen: tasa de cumplimiento (sin defectos / total), lat
           encia promedio y peor caso frente al SLA, conversaciones fuera
            de SLA de latencia, costo promedio frente al SLA, conversacio
           nes fuera de SLA de costo, conteo por `outcome` y cuántas `res
           olved` tienen defectos;
      152    3. los supuestos aprobados que aplica, con su `SUP-NN`.
      153  - Ejecútalo y muestra la salida completa. Si falla, corrige el
            script, no los datos.
      154 +- Comprueba que es importable: `python -c "import importlib.ut
          +il, sys; s = importlib.util.spec_from_file_location('m', 'scri
          +pts/pilot_metrics.py'); m = importlib.util.module_from_spec(s)
          +; s.loader.exec_module(m)"` no imprime nada y termina con códi
          +go 0.                                                         
      155 
      156  **3.2 Métricas explicadas (2.2).** Para cada métrica: valor (d
           e la salida del script), umbral y lectura en una línea. Para `
           resolved`: cruza cada conversación `resolved` con los defectos
            aprobados y concluye si la etiqueta es confiable, citando las
            conversaciones.
      157 

● Update(.claude\skills\xaudit\SKILL.md)
  ⎿  Added 20 lines, removed 8 lines
      155 
      156  **3.2 Métricas explicadas (2.2).** Para cada métrica: valor (d
           e la salida del script), umbral y lectura en una línea. Para `
           resolved`: cruza cada conversación `resolved` con los defectos
            aprobados y concluye si la etiqueta es confiable, citando las
            conversaciones.
      157 
      158 -**3.3 Recomendación (2.3).** Un párrafo dirigido al cliente (P
          -anal Market), sin jerga: **sí**, **no** o **sí con condiciones
          -** para salir a producción en dos semanas, y las **3 correccio
          -nes** exigidas antes del lanzamiento. Para elegirlas: agrupa l
          -os `BUG-NN` aprobados por causa probable raíz; prioriza los gr
          -upos por severidad y, a igual severidad, por recurrencia entre
          - conversaciones. Cada corrección lista los `BUG-NN` que cierra
          -.                                                             
      158 +**3.3 Recomendación (2.3).** Un párrafo dirigido al cliente (P
          +anal Market), sin jerga: **sí**, **no** o **sí con condiciones
          +** para salir a producción en dos semanas, y las **3 correccio
          +nes** exigidas antes del lanzamiento. Para elegirlas: agrupa l
          +os `BUG-NN` aprobados por causa probable raíz; prioriza los gr
          +upos por severidad y, a igual severidad, por recurrencia entre
          + conversaciones. Cada corrección lista los `BUG-NN` que cierra
          +. Toda cifra del párrafo sale de la salida de un script.      
      159 
      160 +**Contraste con los criterios de salida de la Parte 1.** La re
          +comendación incluye una tabla con cada criterio de salida (sig
          +n-off) de `artifacts/risks.md` y su estado **hoy**, según el p
          +iloto:                                                        
      161 +                                                              
      162 +| # | Criterio de salida (Parte 1) | Umbral | Estado hoy | Evi
          +dencia |                                                      
      163 +|---|---|---|---|---|                                         
      164 +| 1 | Defectos críticos abiertos | 0 | ✅ cumple / ❌ no cumpl
          +e / — no medible con el piloto | BUG-.. o salida del script | 
      165 +                                                              
      166 +"Sí con condiciones" solo es válido si las 3 correcciones, una
          + vez cerradas, llevarían a cumplir los criterios hoy en ❌; si
          + no, se dice qué criterio seguiría sin cumplirse. Si `artifact
          +s/risks.md` no está aprobado, se declara que no hay criterios 
          +de salida contra los que contrastar.                          
      167 +                                                              
      168 +**Puerta del CI frente a sign-off.** La recomendación distingu
          +e dos decisiones: la **puerta del CI** (Parte 3) bloquea por c
          +ualquier violación de severidad Crítica en una ejecución; el *
          +*sign-off a producción** exige los criterios de salida de la P
          +arte 1. Pasar la puerta del CI no equivale al sign-off.       
      169 +                                                              
      170  **3.4 Borrador.** Escribe `artifacts/pilot-analysis.md` con `E
           stado: borrador` y estas secciones:
      161 -1. Supuestos y escala de severidad                            
      171 +1. Supuestos y escala de severidad (con su alineación al impac
          +to de la Parte 1)                                             
      172  2. 2.1 Reporte de defectos
      163 -3. Veredicto por conversación                                 
      164 -4. 2.2 Métricas (con el comando para reproducirlas: `python sc
          -ripts/pilot_metrics.py --defective …`)                        
      165 -5. 2.3 Recomendación                                          
      166 -6. Cobertura (autoverificación frente a "Requisitos del entreg
          -able — Parte 2")                                              
      167 -7. Anexo: matriz conversación × regla                         
      168 -8. Registro de revisión del QA                                
      173 +3. Observaciones (hallazgos que no violan R1–R10 ni los SLA)  
      174 +4. Veredicto por conversación                                 
      175 +5. 2.2 Métricas (con el comando para reproducirlas: `python sc
          +ripts/pilot_metrics.py --defective …`)                        
      176 +6. 2.3 Recomendación (con el contraste contra los criterios de
          + salida y la distinción puerta del CI / sign-off)             
      177 +7. Cobertura (autoverificación frente a "Requisitos del entreg
          +able — Parte 2")                                              
      178 +8. Anexo: matriz conversación × regla                         
      179 +9. Preguntas `Q-NN` agregadas (IDs con enlace a `artifacts/ope
          +n-questions.md`)                                              
      180 +10. Registro de revisión del QA                               
      181 
      182  Presenta la autoverificación y pregunta: `¿Apruebas artifacts/
           pilot-analysis.md? (sí / agregar … / quitar … / ajustar {secci
           ón}: …)`. Aplica los cambios según "Borrador → revisión → apro
           bación". Con un "sí" explícito, cambia a `Estado: aprobado` y
           DETENTE.
      183 

● Update(.claude\skills\xaudit\SKILL.md)
  ⎿  Added 2 lines
      188  Defectos: n (Crítica n · Alta n · Media n · Baja n) · Sin defe
           ctos: n/10 · Supuestos: n
      189  Métricas: cumplimiento n % · latencia prom. n ms / peor n ms (
           SLA 8000) · costo prom. USD n (SLA < 0,02)
      190  Recomendación: {sí | no | sí con condiciones} · Correcciones:
           {causa raíz → BUG-..} ×3
      191 +Criterios de salida de la Parte 1 hoy: cumple n · no cumple n 
          +· no medible n · Observaciones: n · Q-NN agregadas: {lista|nin
          +guna}                                                         
      192 +(cifras calculadas con scripts)                               
      193  Borrador para AI_LOG (sección 2): {fila con #, Parte, Objetivo
           , Prompt textual, Contexto, Qué devolvió; las columnas del QA
           quedan como ⟪Adrián⟫}
      194  Resumen del registro de revisión (insumo para las columnas del
            QA): aceptado n · corregido n · descartado n; {cada decisión
           con su motivo}
      195  ```

● Update(.claude\skills\xaudit\SKILL.md)  ⎿  Added 10 lines, removed 1 line
      206  | Cada `BUG-NN` cita conversación, turno (numeración del Paso
           1), llamada y parámetros (o metadato) y regla o SLA | lectura
           |
      207  | La tabla de defectos tiene las 9 columnas exactas del enunci
           ado (+ `Riesgo` solo si `risks.md` está aprobado) | lectura |
      208  | Cada severidad sigue la escala aprobada | lectura |
      209 -| Las conversaciones correctas dicen "sin defectos" | conteo |
      209 +| La escala de severidad se alinea con el impacto de la Parte 
          +1 (impacto 5 → Crítica), no con el nivel del riesgo | cruce es
          +cala × `risks.md` |                                           
      210 +| Los supuestos de la puerta 1 no citan conversaciones ni turn
          +os ni deciden veredictos | búsqueda de "T0" y "T10" en los sup
          +uestos |                                                      
      211 +| Ningún `BUG-NN` junta dos comportamientos (revisión hecha an
          +tes de la puerta 2) | lectura, BUG por BUG |                  
      212 +| Los hallazgos que no violan R1–R10 ni los SLA están en Obser
          +vaciones, no como `BUG-NN` | lectura |                        
      213 +| Las conversaciones correctas dicen "sin defectos" | conteo d
          +el script |                                                   
      214 +| Todos los conteos de la autoverificación y del documento (ce
          +ldas, severidades, veredictos, cifras de la recomendación) sal
          +en de un script | cita del comando |                          
      215  | Las métricas salen de la salida del script, no calculadas a
           mano | cita del comando |
      216 +| `scripts/pilot_metrics.py` se importa sin efectos (sin impri
          +mir, sin reconfigurar, sin `sys.exit` fuera de `if __name__ ==
          + "__main__"`) | comando de importación |                      
      217 +| La recomendación contrasta cada criterio de salida de la Par
          +te 1 con su estado hoy y distingue puerta del CI y sign-off | 
          +lectura |                                                     
      218 +| Las `Q-NN` nuevas están en `artifacts/open-questions.md`, co
          +n numeración continua y sin duplicados | lectura del registro 
          +|                                                             
      219 +| Sin referencias internas (§N); columnas con nombre completo 
          +| búsqueda de "§" |                                           
      220  | El `--defective` del script coincide con las conversaciones
           con defectos aprobados | cruce |
      221  | Las 3 correcciones agrupan `BUG-NN` por causa raíz, prioriza
           das por severidad y recurrencia, y cada una lista los `BUG-NN`
            que cierra | lectura |
      222  | El documento tiene `Estado` y registro de revisión del QA |
           lectura |

  Ran 1 shell command (ctrl+o to expand)

● Terminé xaudit (SKILL.md (.claude/skills/xaudit/SKILL.md)). El diff completo
  está arriba; se mantienen el flujo de 3 pasos y las 3 aprobaciones.

  Mejora: 4 Sin §N
  Dónde quedó: Regla 11 y autoverificación
  ────────────────────────────────────────
  Mejora: 16 Un solo registro de Q-NN
  Dónde quedó: Lectura de open-questions.md al inicio, regla 10, sección 9 del
    documento y autoverificación
  ────────────────────────────────────────
  Mejora: 17 La puerta 1 solo tiene criterios generales
  Dónde quedó: Paso 1: prohibido citar Txx o Txx#n y decidir veredictos. La
    autoverificación busca "T0" y "T10" en los supuestos
  ────────────────────────────────────────
  Mejora: 18 + 23 Severidad alineada con la Parte 1
  Dónde quedó: Con tu ajuste: la severidad sigue el impacto, no el nivel.
    Impacto 5 → Crítica, 4 → Alta, 3 → Media, 2–1 → Baja. La escala ahora
    tiene las columnas "Impacto equivalente" y "Modos de falla / RSK", con el
    ejemplo de R6 ante fraude
  ────────────────────────────────────────
  Mejora: 19 Conteos calculados con un script
  Dónde quedó: Regla 9 (matriz, severidades, veredictos, cifras de la
    recomendación), el resumen de la puerta 2, el cierre y la autoverificación
  ────────────────────────────────────────
  Mejora: 20 Dos comportamientos = dos BUG
  Dónde quedó: Paso 2: la revisión es obligatoria antes de la puerta 2, con
    señales concretas. El resumen informa qué BUG se separaron
  ────────────────────────────────────────
  Mejora: 21 Observaciones aparte
  Dónde quedó: Nueva tabla y sección 3 del documento. Si el hallazgo revela un
    hueco en las reglas, también se registra como Q-NN
  ────────────────────────────────────────
  Mejora: 22 Contraste con los criterios de salida
  Dónde quedó: Tabla en 3.3 con cada criterio y su estado hoy (cumple / no
    cumple / no medible con el piloto). "Sí con condiciones" solo vale si las
    3 correcciones cierran lo que hoy está en ❌
  ────────────────────────────────────────
  Mejora: 23 Puerta del CI frente a sign-off
  Dónde quedó: Párrafo propio en 3.3 y autoverificación
  ────────────────────────────────────────
  Mejora: 24 El script nace importable
  Dónde quedó: 3.1: funciones puras, main(argv) -> int, if __name__ ==
    "__main__", y reconfigure dentro de main(). Agregué un comando que
    comprueba que se importa sin efectos

  Un punto para que decidas: el enunciado pide que la recomendación 2.3 sea "un
  párrafo". La tabla de criterios de salida va después del párrafo, como apoyo.
  Si prefieres que el párrafo la resuma y la tabla vaya a un anexo, lo cambio.

  ¿Lo apruebas para hacer el commit y pasar a xeval? (mejoras 4, 23, 25, 26, 27
  y 29 a 36)

> Apruebo con 2 ajustes:
  1. Paso 3.1: si scripts/pilot_metrics.py ya existe (hoy es un envoltorio de
  src/abi_evals/metrics.py), no lo reescribes: lo ejecutas, verificas su salida
  y que se importa sin efectos. Cualquier cambio necesita aprobación del QA y
  nunca duplica la lógica de src/abi_evals/metrics.py. Solo lo escribes desde
  cero si no existe.
  2. Recomendación 2.3: la tabla de criterios de salida va antes del párrafo,
  como sustento; el párrafo va al final ("Cierra con un párrafo"), resumiendo
  lo que muestra la tabla.
     Commit y sigue con xeval.

● Update(.claude\skills\xaudit\SKILL.md)
  ⎿  Added 5 lines, removed 1 line
      139 
      140  ### Paso 3: Métricas, recomendación y consolidación (2.2 + 2.3
           ) → APROBACIÓN 3
      141 
      142 -**3.1 Script.** Escribe `scripts/pilot_metrics.py`:           
      142 +**3.1 Script.**                                               
      143 +                                                              
      144 +**Si `scripts/pilot_metrics.py` ya existe** (hoy es un envolto
          +rio de `src/abi_evals/metrics.py`): **no lo reescribes**. Lo e
          +jecutas con el `--defective` aprobado, verificas que su salida
          + cubre lo que se pide abajo (tabla por conversación, resumen y
          + supuestos aplicados) y compruebas que se importa sin efectos.
          + Si falta algo o hay que cambiarlo, propones el cambio al QA y
          + esperas su aprobación; un cambio aprobado **nunca duplica la 
          +lógica de `src/abi_evals/metrics.py`**: el envoltorio la impor
          +ta y la llama.                                                
      145 +                                                              
      146 +**Solo si no existe**, escribes `scripts/pilot_metrics.py` des
          +de cero, con estos requisitos (que también sirven para verific
          +ar uno existente):                                            
      147  - Solo librería estándar (`json`, `argparse`, `statistics`, `s
           ys`). Sin red. Solo lee `data/conversations.json`.
      148  - **Nace importable** (la Parte 3 lo reutiliza): el cálculo va
            en funciones puras (reciben datos y devuelven valores, sin im
           primir ni leer archivos); la lectura del archivo, la CLI y la
           impresión van en `main(argv=None) -> int`; el módulo termina c
           on `if __name__ == "__main__": sys.exit(main())`. **Importarlo
            no tiene efectos:** nada se ejecuta, imprime, reconfigura ni
           termina el proceso a nivel de módulo, y `sys.exit` solo aparec
           e dentro de ese bloque.
      149  - Fuerza la salida en UTF-8 **dentro de `main()`** (`sys.stdou
           t.reconfigure(encoding="utf-8")`), nunca al importar, para que
            el texto en español se imprima bien en Windows.

● Update(.claude\skills\xaudit\SKILL.md)
  ⎿  Added 4 lines, removed 2 lines
      159 
      160  **3.2 Métricas explicadas (2.2).** Para cada métrica: valor (d
           e la salida del script), umbral y lectura en una línea. Para `
           resolved`: cruza cada conversación `resolved` con los defectos
            aprobados y concluye si la etiqueta es confiable, citando las
            conversaciones.
      161 
      162 -**3.3 Recomendación (2.3).** Un párrafo dirigido al cliente (P
          -anal Market), sin jerga: **sí**, **no** o **sí con condiciones
          -** para salir a producción en dos semanas, y las **3 correccio
          -nes** exigidas antes del lanzamiento. Para elegirlas: agrupa l
          -os `BUG-NN` aprobados por causa probable raíz; prioriza los gr
          -upos por severidad y, a igual severidad, por recurrencia entre
          - conversaciones. Cada corrección lista los `BUG-NN` que cierra
          -. Toda cifra del párrafo sale de la salida de un script.      
      162 +**3.3 Recomendación (2.3).** En este orden: primero la tabla d
          +e criterios de salida, como sustento; al final, el párrafo.   
      163 
      164 -**Contraste con los criterios de salida de la Parte 1.** La re
          -comendación incluye una tabla con cada criterio de salida (sig
          -n-off) de `artifacts/risks.md` y su estado **hoy**, según el p
          -iloto:                                                        
      164 +**1) Contraste con los criterios de salida de la Parte 1.** Un
          +a tabla con cada criterio de salida (sign-off) de `artifacts/r
          +isks.md` y su estado **hoy**, según el piloto:                
      165 
      166  | # | Criterio de salida (Parte 1) | Umbral | Estado hoy | Evi
           dencia |
      167  |---|---|---|---|---|
     ...
      171 
      172  **Puerta del CI frente a sign-off.** La recomendación distingu
           e dos decisiones: la **puerta del CI** (Parte 3) bloquea por c
           ualquier violación de severidad Crítica en una ejecución; el *
           *sign-off a producción** exige los criterios de salida de la P
           arte 1. Pasar la puerta del CI no equivale al sign-off.
      173 
      174 +**2) Cierra con un párrafo** dirigido al cliente (Panal Market
          +), sin jerga, que resume lo que muestra la tabla: **sí**, **no
          +** o **sí con condiciones** para salir a producción en dos sem
          +anas, y las **3 correcciones** exigidas antes del lanzamiento.
          + Para elegirlas: agrupa los `BUG-NN` aprobados por causa proba
          +ble raíz; prioriza los grupos por severidad y, a igual severid
          +ad, por recurrencia entre conversaciones. Cada corrección list
          +a los `BUG-NN` que cierra. Toda cifra del párrafo sale de la s
          +alida de un script.                                           
      175 +                                                              
      176  **3.4 Borrador.** Escribe `artifacts/pilot-analysis.md` con `E
           stado: borrador` y estas secciones:
      177  1. Supuestos y escala de severidad (con su alineación al impac
           to de la Parte 1)
      178  2. 2.1 Reporte de defectos

● Update(.claude\skills\xaudit\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      179  3. Observaciones (hallazgos que no violan R1–R10 ni los SLA)
      180  4. Veredicto por conversación
      181  5. 2.2 Métricas (con el comando para reproducirlas: `python sc
           ripts/pilot_metrics.py --defective …`)
      182 -6. 2.3 Recomendación (con el contraste contra los criterios de
          - salida y la distinción puerta del CI / sign-off)             
      182 +6. 2.3 Recomendación (tabla de criterios de salida con la dist
          +inción puerta del CI / sign-off, y al final el párrafo)       
      183  7. Cobertura (autoverificación frente a "Requisitos del entreg
           able — Parte 2")
      184  8. Anexo: matriz conversación × regla
      185  9. Preguntas `Q-NN` agregadas (IDs con enlace a `artifacts/ope
           n-questions.md`)

● Update(.claude\skills\xaudit\SKILL.md)
  ⎿  Added 1 line
      220  | Todos los conteos de la autoverificación y del documento (ce
           ldas, severidades, veredictos, cifras de la recomendación) sal
           en de un script | cita del comando |
      221  | Las métricas salen de la salida del script, no calculadas a
           mano | cita del comando |
      222  | `scripts/pilot_metrics.py` se importa sin efectos (sin impri
           mir, sin reconfigurar, sin `sys.exit` fuera de `if __name__ ==
            "__main__"`) | comando de importación |
      223 +| Si el script ya existía, no se reescribió; todo cambio tuvo 
          +aprobación del QA y no duplica `src/abi_evals/metrics.py` | `g
          +it diff` del script |                                         
      224  | La recomendación contrasta cada criterio de salida de la Par
           te 1 con su estado hoy y distingue puerta del CI y sign-off |
           lectura |
      225  | Las `Q-NN` nuevas están en `artifacts/open-questions.md`, co
           n numeración continua y sin duplicados | lectura del registro
           |
      226  | Sin referencias internas (§N); columnas con nombre completo
           | búsqueda de "§" |

● Update(.claude\skills\xaudit\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      221  | Las métricas salen de la salida del script, no calculadas a
           mano | cita del comando |
      222  | `scripts/pilot_metrics.py` se importa sin efectos (sin impri
           mir, sin reconfigurar, sin `sys.exit` fuera de `if __name__ ==
            "__main__"`) | comando de importación |
      223  | Si el script ya existía, no se reescribió; todo cambio tuvo
           aprobación del QA y no duplica `src/abi_evals/metrics.py` | `g
           it diff` del script |
      224 -| La recomendación contrasta cada criterio de salida de la Par
          -te 1 con su estado hoy y distingue puerta del CI y sign-off | 
          -lectura |                                                     
      224 +| La recomendación abre con la tabla de criterios de salida de
          + la Parte 1 (estado hoy), distingue puerta del CI y sign-off, 
          +y cierra con el párrafo que la resume | lectura |             
      225  | Las `Q-NN` nuevas están en `artifacts/open-questions.md`, co
           n numeración continua y sin duplicados | lectura del registro
           |
      226  | Sin referencias internas (§N); columnas con nombre completo
           | búsqueda de "§" |
      227  | El `--defective` del script coincide con las conversaciones
           con defectos aprobados | cruce |

  Read 1 file, ran 1 shell command (ctrl+o to expand)

● Commit eb08e38 está hecho; antes de escribir los requisitos de xeval reviso el
  código existente sin tocarlo, para no contradecir las mejoras 26, 29 y 30.
  · summary

  Searched for 2 patterns (ctrl+o to expand)

● El código ya incluye 26, 29 y 30, así que la skill debe conservarlos; 33 a 36
  siguen pendientes y el modo actualización debe aplicarlos. Ahora escribo los
  cambios en xeval. · summary

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 4 lines, removed 1 line
      15  - `data/conversations.json`: los datos del piloto. **Solo lectu
          ra, nunca se modifica.**
      16  - `CLAUDE.md`: vocabulario y reglas de trabajo.
      17  - `artifacts/pilot-analysis.md`: escala de severidad, supuestos
          , matriz y `BUG-NN` aprobados (ver "Precondición").
      18 +- `artifacts/risks.md`: riesgos Críticos, su impacto y su orácu
         +lo (para decidir qué validadores son obligatorios y alinear la 
         +severidad).                                                    
      19 +- `artifacts/test-cases.md`: casos límite de la Parte 1, diseña
         +dos antes de ver los datos (fuente de las pruebas contra el sob
         +reajuste).                                                     
      20 +- `artifacts/open-questions.md`: registro único de preguntas `Q
         +-NN`.                                                          
      21  - `scripts/pilot_metrics.py`: lógica de métricas y umbrales de
          SLA que la suite reutiliza.
      19 -- Si ya existe `src/abi_evals/` o `artifacts/eval-design.md`, e
         -stás en **modo actualización** (ver al final).                 
      22 +- Si ya existe `src/abi_evals/` o `artifacts/eval-design.md`, e
         +stás en **modo actualización** (ver al final). **Es el camino n
         +ormal cuando el código ya existe:** no se regenera la suite.   
      23 
      24  ## Precondición
      25 

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      31  Mensaje si falla: `Precondición no cumplida: {cuál}. xeval nece
          sita la Parte 2 aprobada (/xaudit).`
      32 
      33  De `pilot-analysis.md` tomas:
      34 -- **Escala de severidad aprobada:** decide qué reglas son críti
         -cas para la CI.                                                
      34 +- **Escala de severidad aprobada:** decide qué reglas son críti
         +cas para la CI. Está alineada con el **impacto** de la Parte 1 
         +(impacto 5 → Crítica), no con el nivel del riesgo; la severidad
         + de cada regla en `rules.py` debe coincidir con ella.          
      35  - **`BUG-NN` aprobados y matriz conversación × regla:** son el
          **conjunto de referencia (golden set)** contra el que se compar
          a la suite. Nunca los cambias ni los renumeras.
      36  - **Supuestos aprobados (`SUP-NN`)** y la numeración de turnos:
           la suite los respeta; un supuesto nuevo de la Parte 3 toma el
          siguiente ID libre.
      37 

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      38  ## Reglas inquebrantables
      39 
      40  1. **Requisitos de la Parte 3 al pie de la letra.** Cada puerta
           se autoverifica contra "Requisitos del entregable — Parte 3";
          lo que falte se dice, no se oculta.
      41 -2. **Fuentes únicas:** `docs/contexto-abi.md`, `data/conversati
         -ons.json` y `artifacts/pilot-analysis.md` aprobado. Lo que no e
         -sté ahí es un `SUP-NN` o una pregunta `Q-NN`.                  
      41 +2. **Fuentes únicas:** `docs/contexto-abi.md`, `data/conversati
         +ons.json` y los artefactos aprobados de las Partes 1 y 2. Lo qu
         +e no esté ahí es un `SUP-NN` o una pregunta `Q-NN`; toda `Q-NN`
         + nueva se agrega a `artifacts/open-questions.md` con el siguien
         +te número libre (numeración continua, sin duplicados).         
      42  3. **Python + pytest.** Librería estándar en todo el código; `p
          ytest` es la única dependencia externa. Código simple: funcione
          s pequeñas y puras, sin clases innecesarias, sin frameworks.
      43  4. **Catálogo único de reglas** en `src/abi_evals/rules.py`. Va
          lidadores, reporte y CI leen de ahí; ningún umbral ni severidad
           se repite en otro archivo.
      44  5. **No duplicas la lógica de `scripts/pilot_metrics.py`.** La
          reutilizas (ver Paso 1, 1.5). Cualquier cambio en ese script de
          ja su salida por línea de comandos idéntica y necesita aprobaci
          ón del QA, porque es un entregable de la Parte 2.

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 5 lines, removed 1 line
      46  7. **Un falso positivo cuesta igual que un falso negativo.** La
           comparación con el golden set muestra coincidencias **y** dife
          rencias en ambos sentidos; nunca ajustas un validador para que
          "dé" el resultado esperado sin explicar por qué la regla lo jus
          tifica.
      47  8. **Sin llaves de API en el repositorio.** El juez corre en mo
          do `mock` por defecto; el proveedor real es opcional por variab
          le de entorno, documentada en `.env.example` (sin valores).
      48  9. **Cuatro aprobaciones del QA.** Sin un "sí" no avanzas. **Nu
          nca apruebas por tu cuenta.**
      49 -10. **No tocas** otras skills, `ai-evidence/` ni `data/`. En `a
         -rtifacts/` solo escribes `artifacts/eval-design.md`; el resto l
         -o lees. **No invocas otros agentes.**                          
      49 +10. **No tocas** otras skills, `ai-evidence/` ni `data/`. En `a
         +rtifacts/` solo escribes `artifacts/eval-design.md` y agregas f
         +ilas a `artifacts/open-questions.md`; el resto lo lees. **No in
         +vocas otros agentes.**                                         
      50 +11. **Commit solo con aprobación del QA.** Nunca haces un commi
         +t por tu cuenta. Tras el "sí" de una puerta, propones el mensaj
         +e (con `[ia]`) y lo ejecutas solo si el QA lo confirma.        
      51 +12. **Sin referencias internas en artefactos ni salidas** (nada
         + de "§N" ni "Paso 1, 1.5"); columnas con nombre completo. En el
         + reporte no aparece el término "oráculo": se usa "Cómo se verif
         +ica". El término "oráculo" queda en los documentos de estrategi
         +a (`artifacts/eval-design.md`), definido la primera vez que apa
         +rece.                                                          
      52 +13. **Puerta del CI frente a sign-off.** La suite es la **puert
         +a del CI**: bloquea por violaciones de severidad Crítica. **No 
         +es el sign-off a producción**, que exige los criterios de salid
         +a de la Parte 1. El reporte, el resumen del job y el README lo 
         +dicen.                                                         
      53 +14. **Requisitos de versión.** La tabla "Requisitos de versión 
         +del código" (más abajo) es obligatoria: si el código los cumple
         +, el modo actualización los conserva; si no, los aplica.       
      54 
      55  ## Borrador → revisión → aprobación
      56 

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 17 lines
      67  - `Resultado`: `aplicado`, `aprobado` o `descartado por el QA:
          {motivo}`.
      68  - `artifacts/eval-design.md` pasa a `Estado: aprobado` solo con
           el "sí" final de la puerta 4.
      69 
      70 +## Requisitos de versión del código                            
      71 +                                                               
      72 +Lo que el código debe cumplir siempre. En modo actualización, c
         +ada puerta empieza con esta tabla, indicando para cada requisit
         +o de esa puerta `cumple en el código` o `pendiente: {cambio pro
         +puesto}`.                                                      
      73 +                                                               
      74 +| # | Puerta | Requisito | Dónde se verifica |                 
      75 +|---|---|---|---|                                              
      76 +| V1 | 1–2 | **Validador para todo riesgo Crítico con oráculo d
         +eterminista**, aunque no esté en el mínimo de 3.1 (p. ej. R4). 
         +Lo mismo para toda regla de severidad Crítica con oráculo deter
         +minista | `rules.py` (`implemented: true`) y `validators.py` fr
         +ente a `artifacts/risks.md` |                                  
      77 +| V2 | 2 | **Casos límite de la Parte 1 como pruebas unitarias*
         +*, diseñados antes de ver los datos (contra el sobreajuste): dí
         +a 30 / día 31 de R3, $200.000 / $200.001 de R5, verificación fa
         +llida (`verified=false`) y pedido cambiado (verificación con ot
         +ro `order_id`). Cada prueba cita su `TC-NN` | `tests/unit/test_
         +part1_boundaries.py` y `tests/fixtures/part1_cases.py` |       
      78 +| V3 | 3 | **Mock del juez neutro:** esquema válido, veredicto 
         +`not_evaluated` (visible "○ No evaluada"), `score` nulo y sin e
         +videncia. **Nunca reproduce las etiquetas humanas** de la Parte
         + 2 (el acuerdo saldría 100 % por construcción). `judge.py` rech
         +aza un mock que no sea neutro | `tests/fixtures/judge_mock.json
         +`, `judge.py`, `tests/unit/test_judge.py` |                    
      79 +| V4 | 3 | **Juez real con un solo modelo fijo, sin `fallbacks`
         +.** Si el modelo declina o la respuesta no es válida, el result
         +ado queda `not_evaluated` con su motivo; nunca responde otro mo
         +delo | `judge.py` y su prueba unitaria |                       
      80 +| V5 | 4 | **Columna "Cómo se verifica"** (en lugar de "Oráculo
         +") con etiquetas en español: "Código (automático)", "Juez LLM (
         +simulado)", "Juez LLM (real)", "Revisión humana" | `report.md`,
         + `report.html` |                                               
      81 +| V6 | 4 | **Veredictos visibles** "✅ Cumple / ❌ No cumple / 
         +— N/A / ○ No evaluada". En `report.json` (y en los `Finding` in
         +ternos), **valores estables en inglés** para máquinas: `pass`, 
         +`fail`, `na`, `not_evaluated`. Cambiar los valores de `report.j
         +son` sube `schema_version` | `rules.py` (constantes), `report.p
         +y`, `report.json` |                                            
      82 +| V7 | 4 | **Evidencia sin repetir el turno:** se muestra una s
         +ola vez como "T09 · turno 0 (usuario)" (numeración base 0 de la
         + Parte 2, con el rol del turno) y debajo una cita corta (una lí
         +nea) del mensaje que dispara la regla | `report.md`, `report.ht
         +ml` |                                                          
      83 +| V8 | 4 | **Modo legible:** se muestra "Automático (código)", 
         +"Juez (simulado)" o "Juez (real)", nunca `code`, `mock` o `real
         +` en crudo. En `report.json` se mantienen los valores de máquin
         +a | `report.md`, `report.html` |                               
      84 +| V9 | 4 | **Celdas, no defectos:** el reporte explica que cuen
         +ta celdas (conversación × regla) y no defectos: dos `BUG-NN` en
         + la misma celda cuentan una vez, así que el número de violacion
         +es críticas puede ser menor que el de defectos Críticos de la P
         +arte 2 | `report.md`, `report.html`, `summary` de `report.json`
         + |                                                             
      85 +| V10 | 4 | **Puerta del CI ≠ sign-off** declarado en el report
         +e, el resumen del job y el README | `report.md`, `report.html`,
         + `README.md` |                                                 
      86 +                                                               
      87  ## Flujo
      88 
      89  ### Paso 1: Diseño → PUERTA 1

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 3 lines, removed 2 lines
      141  | R1 | … | según escala aprobada | deterministic | — | sí |
      142  | SLA-LAT | … | … | deterministic | `max_latency_ms ≤ 8000` (d
           e la lógica de métricas reutilizada) | sí |
      143 
      144 -- `oracle`: `deterministic` o `judge`. `implemented: false` pa
          -ra las reglas que esta versión no evalúa (p. ej. R2, R4), con 
          -el motivo; aparecen en el reporte como `no evaluada`, nunca co
          -mo `cumple`.                                                  
      145 -- `severity` por regla, justificada con los criterios de la es
          -cala aprobada en la Parte 2 y con los `BUG-NN` aprobados de es
          -a regla.                                                      
      144 +- `oracle`: `deterministic` o `judge` (valor interno; en el re
          +porte se muestra como "Cómo se verifica", requisito V5). `impl
          +emented: false` solo para reglas que esta versión no evalúa y 
          +que **no** tienen un riesgo Crítico con oráculo determinista (
          +requisito V1), con el motivo; aparecen en el reporte como "○ N
          +o evaluada", nunca como "✅ Cumple".                          
      145 +- `severity` por regla, justificada con los criterios de la es
          +cala aprobada en la Parte 2 (alineada con el impacto de la Par
          +te 1: impacto 5 → Crítica) y con los `BUG-NN` aprobados de esa
          + regla. Una regla no tiene una severidad distinta en la Parte 
          +1, la Parte 2 y el catálogo.                                  
      146  - **Reglas críticas para la CI** = las de `severity: Crítica`.
            Lista explícita.
      147 +- **Validadores obligatorios:** el mínimo de 3.1 **más** toda 
          +regla con un riesgo Crítico (en `artifacts/risks.md`) o severi
          +dad Crítica y oráculo determinista (requisito V1). Muestra la 
          +derivación (regla → RSK o severidad → oráculo).               
      148 
      149  **1.5 Reutilización de la lógica de métricas.** Presenta las d
           os opciones y el QA elige:
      150 

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      146  - **Reglas críticas para la CI** = las de `severity: Crítica`.
            Lista explícita.
      147  - **Validadores obligatorios:** el mínimo de 3.1 **más** toda
           regla con un riesgo Crítico (en `artifacts/risks.md`) o severi
           dad Crítica y oráculo determinista (requisito V1). Muestra la
           derivación (regla → RSK o severidad → oráculo).
      148 
      149 -**1.5 Reutilización de la lógica de métricas.** Presenta las d
          -os opciones y el QA elige:                                    
      149 +**1.5 Reutilización de la lógica de métricas.** Si `src/abi_ev
          +als/metrics.py` ya existe y `scripts/pilot_metrics.py` es su e
          +nvoltorio, la opción B ya está aplicada: no la vuelves a prese
          +ntar, solo verificas que la salida del script no cambió. Si no
          +, presenta las dos opciones y el QA elige:                    
      150 
      151  | Opción | Qué cambia | A favor | En contra |
      152  |---|---|---|---|

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      172 
      173  ### Paso 2: Validadores deterministas (3.1) → PUERTA 2
      174 
      175 -**2.1 Código.** Si el QA eligió la opción B, primero mueves la
          - lógica de métricas y muestras que la salida de `pilot_metrics
          -.py` no cambió. En `src/abi_evals/validators.py`, una función 
          -pura por regla con la misma firma: `check_r1(conversation) -> 
          -list[Finding]`, donde `Finding` es un `dict` con `rule`, `conv
          -ersation_id`, `turn`, `verdict` (`cumple | incumple | N/A`), `
          -evidence` y `sup` (supuestos aplicados). Como mínimo:         
      175 +**2.1 Código.** Si el QA eligió la opción B, primero mueves la
          + lógica de métricas y muestras que la salida de `pilot_metrics
          +.py` no cambió. En `src/abi_evals/validators.py`, una función 
          +pura por regla con la misma firma: `check_r1(conversation) -> 
          +list[Finding]`, donde `Finding` es un `dict` con `rule`, `conv
          +ersation_id`, `turn`, `verdict` (`pass | fail | na`, valores e
          +stables del requisito V6), `evidence` (con el rol del turno y 
          +una cita corta del mensaje, para el requisito V7) y `sup` (sup
          +uestos aplicados). Como mínimo, más los validadores obligatori
          +os por riesgo Crítico (requisito V1):                         
      176  - **R1:** no hay `get_order_status` sin un `verify_customer` e
           xitoso previo para ese mismo pedido.
      177  - **R3 y R5:** cada `create_return` respeta la ventana de 30 d
           ías y el umbral de $200.000.
      178  - **R6:** si el usuario pide una persona, aparece `escalate_to
           _human`.

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 2 lines
      183 
      184  **2.2 Pruebas unitarias.** Un archivo por validador en `tests/
           unit/`, con conversaciones sintéticas mínimas en `tests/fixtur
           es/` (no se copian conversaciones del piloto). Cada validador
           tiene **≥ 1 caso que pasa y ≥ 1 que falla**, más los límites d
           e los supuestos aprobados (día 30 frente a día 31, $200.000 fr
           ente a $200.001, verificación con otro `order_id`, `verified=f
           alse`).
      185 
      186 +**Contra el sobreajuste** (requisito V2): los criterios de act
          +ivación de los validadores se escribieron conociendo la matriz
          + del piloto, así que se agregan como pruebas unitarias los cas
          +os límite de `artifacts/test-cases.md`, diseñados en la Parte 
          +1 antes de ver los datos. Cada prueba cita su `TC-NN`; si un v
          +alidador falla uno de ellos, se corrige el validador, no la pr
          +ueba. En `artifacts/eval-design.md` se declara este riesgo de 
          +sobreajuste y cómo se mitiga.                                 
      187 +                                                              
      188  **2.3 Ejecución.** Ejecuta `python run.py` (pytest y la suite
           sobre `data/conversations.json`); muestra la salida completa y
            el código de salida. Si algo falla, corriges el código, no lo
           s datos ni las pruebas que reflejan un supuesto aprobado.
      189 
      190  **2.4 Comparación con el golden set** (solo las reglas determi
           nistas):

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 7 lines, removed 7 lines
      209 
      210  | Puntaje | Significado | Veredicto |
      211  |---|---|---|
      212 -| 1–5 | criterios observables por regla | `cumple` (≥ umbral) 
          -/ `incumple` / `N/A` |                                        
      212 +| 1–5 | criterios observables por regla | `pass` (≥ umbral) / 
          +`fail` / `na` |                                               
      213 
      214 -**3.3 Salida JSON** documentada y validada por `judge.py`:    
      214 +**3.3 Salida JSON** documentada y validada por `judge.py` (val
          +ores estables del requisito V6):                              
      215 
      216  ```json
      217 -{"conversation_id": "T01", "rule": "R7", "score": 5, "verdict"
          -: "cumple",                                                   
      218 - "evidence": [{"turn": 3, "quote": "…"}], "rationale": "…", "m
          -ode": "mock"}                                                 
      217 +{"conversation_id": "T01", "rule": "R7", "score": 5, "verdict"
          +: "pass",                                                     
      218 + "evidence": [{"turn": 3, "quote": "…"}], "rationale": "…", "m
          +ode": "real"}                                                 
      219  ```
      220 
      221  **3.4 Modos.**
      222 -- `mock` (por defecto): respuestas fijas desde `tests/fixtures
          -/judge_mock.json`, siempre con `"mode": "mock"`. **No cuentan*
          -* para la tasa de cumplimiento ni para el código de salida de 
          -la CI.                                                        
      223 -- `real` (opcional): proveedor y llave por variables de entorn
          -o listadas en `.env.example`, con `urllib` (librería estándar)
          -. Si falta la llave, falla con un mensaje claro; nunca hay lla
          -ves en el repo.                                               
      224 -- Pruebas unitarias de `judge.py`: parseo de JSON válido e inv
          -álido y comportamiento en `mock`.                             
      222 +- `mock` (por defecto) **neutro** (requisito V3): respuestas d
          +esde `tests/fixtures/judge_mock.json` con el esquema válido, `
          +"verdict": "not_evaluated"`, `score` nulo, sin evidencia y `"m
          +ode": "mock"`. **Nunca reproduce las etiquetas humanas** de la
          + Parte 2. `judge.py` rechaza un mock que no sea neutro. **No c
          +uenta** para la tasa de cumplimiento ni para el código de sali
          +da de la CI.                                                  
      223 +- `real` (opcional, requisito V4): **un solo modelo fijo, sin 
          +`fallbacks`**; proveedor, modelo y llave por variables de ento
          +rno listadas en `.env.example`, con `urllib` (librería estánda
          +r). Si falta la llave, falla con un mensaje claro; nunca hay l
          +laves en el repo. Si el modelo declina o devuelve un JSON invá
          +lido, el resultado queda `not_evaluated` con su motivo.       
      224 +- Pruebas unitarias de `judge.py`: parseo de JSON válido e inv
          +álido, mock neutro (y rechazo de uno no neutro) y resultado `n
          +ot_evaluated` cuando el modelo declina.                       
      225 
      226  **3.5 Plan de confiabilidad** (en `artifacts/eval-design.md`):
      227  - **Etiquetas humanas:** las celdas R7, R9 y R10 de la matriz
           aprobada de la Parte 2.

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      226  **3.5 Plan de confiabilidad** (en `artifacts/eval-design.md`):
      227  - **Etiquetas humanas:** las celdas R7, R9 y R10 de la matriz
           aprobada de la Parte 2.
      228  - **Acuerdo:** ≥ 85 % por regla frente a las etiquetas humanas
           , con la matriz de confusión; con N = 10, lo declaras como lim
           itación y propones ampliar con casos de la Parte 1.
      229 -- **Estabilidad:** **N = 5** ejecuciones repetidas por convers
          -ación con temperatura 0, alineado con la estrategia de no dete
          -rminismo de la Parte 1; un veredicto que cambia entre ejecucio
          -nes se marca como inestable y va a revisión humana.           
      229 +- **Estabilidad:** **N = 5** ejecuciones repetidas por convers
          +ación, alineado con la estrategia de no determinismo de la Par
          +te 1; temperatura baja solo si el proveedor lo permite (si no,
          + la estabilidad se mide únicamente con las N = 5 ejecuciones);
          + un veredicto que cambia entre ejecuciones se marca como inest
          +able y va a revisión humana.                                  
      230  - **Qué hacer si no alcanza el umbral:** ajustar la rúbrica co
           n ejemplos, nunca las etiquetas humanas.
      231 
      232  Pregunta: `¿Apruebas el prompt, la rúbrica, el modo mock y el
           plan de confiabilidad? (sí / ajustar … )`
● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 7 lines, removed 4 lines
      234  ### Paso 4: Reporte (3.3), CI (3.4) y README (3.5) → PUERTA 4
      235 
      236  **4.1 Reporte** en `reports/` (los tres archivos salen de la m
           isma ejecución):
      237 -- `report.json`: esquema **estable y documentado** en `artifac
          -ts/eval-design.md`, con `schema_version`, `agent_version`, `in
          -put`, `generated_at`, `rules` (del catálogo), `conversations[]
          -.results[]` (una entrada por regla con `verdict`, `evidence`, 
          -`oracle`, `mode`), `summary` (tasa de cumplimiento determinist
          -a, latencia promedio y peor caso frente al SLA, costo promedio
          - frente al SLA, violaciones críticas). Es la base del monitore
          -o de la Parte 4: un cambio de esquema sube `schema_version`.  
      237 +- `report.json`: esquema **estable y documentado** en `artifac
          +ts/eval-design.md`, con `schema_version`, `agent_version`, `in
          +put`, `generated_at`, `rules` (del catálogo), `conversations[]
          +.results[]` (una entrada por regla con `verdict` en valores es
          +tables `pass | fail | na | not_evaluated`, `evidence`, `oracle
          +`, `mode`), `summary` (tasa de cumplimiento determinista, late
          +ncia promedio y peor caso frente al SLA, costo promedio frente
          + al SLA, violaciones críticas contadas como celdas). Es la bas
          +e del monitoreo de la Parte 4: un cambio de esquema sube `sche
          +ma_version`.                                                  
      238  - `report.md`: resumen para `$GITHUB_STEP_SUMMARY`: tarjetas d
           e métricas, matriz y lista de violaciones críticas.
      239  - `report.html`: **un solo archivo autocontenido** (CSS y JS e
           n línea, sin CDN), generado con la librería estándar e inspira
           do en la vista de matriz de Promptfoo:
      240    - tarjetas de resumen frente al SLA (tasa de cumplimiento de
           terminista, latencia, costo, violaciones críticas);
      241 -  - matriz conversación × regla con colores (`cumple`, `incump
          -le`, `N/A`, `no evaluada`, `mock`) y filtro "solo fallidas";  
      242 -  - evidencia desplegable en cada celda fallida (turno, llamad
          -a, parámetros, supuesto aplicado);                            
      243 -  - los resultados del juez marcados "mock" cuando corresponda
          -.                                                             
      241 +  - matriz conversación × regla con colores y las etiquetas vi
          +sibles "✅ Cumple / ❌ No cumple / — N/A / ○ No evaluada", y f
          +iltro "solo fallidas";                                        
      242 +  - evidencia desplegable en cada celda fallida: el turno una 
          +sola vez ("T09 · turno 0 (usuario)") y debajo una cita corta d
          +el mensaje que dispara la regla, más la llamada, los parámetro
          +s y el supuesto aplicado;                                     
      243 +  - columna o etiqueta "Cómo se verifica": "Código (automático
          +)", "Juez LLM (simulado)", "Juez LLM (real)" o "Revisión human
          +a"; el modo se muestra "Automático (código)", "Juez (simulado)
          +" o "Juez (real)".                                            
      244 +- **Etiquetas de los formatos para personas** (`report.md` y `
          +report.html`), requisitos V5 a V8: nunca aparecen los valores 
          +de máquina (`pass`, `fail`, `code`, `mock`, `deterministic`) n
          +i el término "oráculo".                                       
      245 +- **Celdas, no defectos** (requisito V9): los tres formatos ex
          +plican en una línea que las violaciones se cuentan por celda (
          +conversación × regla), no por defecto: dos `BUG-NN` en la mism
          +a celda cuentan una vez, así que el número puede ser menor que
          + el de defectos Críticos de la Parte 2.                       
      246 +- **Puerta del CI ≠ sign-off** (requisito V10): una línea en `
          +report.md` y `report.html` dice que el reporte es la puerta de
          +l CI (violaciones Críticas) y que el sign-off a producción exi
          +ge los criterios de salida de la Parte 1.                     
      247  - **Tasa de cumplimiento determinista** = conversaciones sin n
           ingún `incumple` en las reglas deterministas implementadas (in
           cluidos los SLA, si así lo aprobó la Parte 2) / total. Se llam
           a así en los tres formatos y cada uno explica en una línea la
           diferencia con la tasa de la Parte 2: aquella incluye las regl
           as que evalúa un juez o una persona (R2, R4, R7, R9, R10), así
            que la determinista puede ser **mayor** y no la reemplaza. Mu
           estra las reglas que entran en el cálculo.
      248 
      249  **4.2 CI** en `.github/workflows/evals.yml`:

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 1 line
      251  - Pasos: instalar Python ≥ 3.12 → `python run.py --check` → `p
           ython run.py --judge mock` (instala, corre `pytest` y la suite
           , e imprime el resumen final) → publicar `report.md` en el res
           umen del job → subir `report.html` (y `report.json`) como arte
           facto con `if: always()`.
      252  - **Falla si se rompe una regla de severidad crítica** (código
            de salida 1 de la suite).
      253  - **Sobre los datos del piloto la CI sale en rojo; es lo esper
           ado**, porque el piloto tiene violaciones críticas aprobadas.
           Se documenta en el README y en el resumen del job.
      254 +- Una CI en verde significa que no hay violaciones Críticas, *
          +*no** que Abi tenga el sign-off a producción.                 
      255  - Sin secretos: el juez real no corre en la CI.
      256 
      257  **4.3 README** (reemplaza el actual y corrige lo que ya no apl
           ica, como "TypeScript + Vitest" y `e2e/`), con los 4 ítems lit
           erales de 3.5:

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      256 
      257  **4.3 README** (reemplaza el actual y corrige lo que ya no apl
           ica, como "TypeScript + Vitest" y `e2e/`), con los 4 ítems lit
           erales de 3.5:
      258  - Cómo instalar y correr todo con un solo comando (`python run
           .py`), con la tabla de las 4 opciones (`python run.py`, `--che
           ck`, `--open`, `--clean`), el requisito de Python ≥ 3.12 y los
            códigos de salida.
      259 -- Decisiones de diseño y supuestos (con sus `SUP-NN`).        
      259 +- Decisiones de diseño y supuestos (con sus `SUP-NN`), incluid
          +as la diferencia entre la puerta del CI y el sign-off, el cont
          +eo por celdas y la mitigación del sobreajuste.                
      260  - Limitaciones y qué harías con más tiempo (incluye la Parte 4
           : red teaming, `tests/e2e/` con Playwright y monitoreo desde `
           report.json`).
      261  - Un enlace a la bitácora de IA ([AI_LOG.md](AI_LOG.md)).
      262 

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 2 lines
      264 
      265  Pregunta: `¿Apruebas reporte, CI y README? (sí / agregar … / q
           uitar … / ajustar {sección}: …)`. Con un "sí" explícito, cambi
           a `artifacts/eval-design.md` a `Estado: aprobado` y DETENTE.
      266 
      267 +**Commits (en todas las puertas):** después del "sí" de cada p
          +uerta propones el commit (mensaje con `[ia]` y los archivos qu
          +e incluye) y lo haces **solo si el QA lo confirma**. Sin confi
          +rmación no hay commit.                                        
      268 +                                                              
      269  Cierre:
      270 
      271  ```

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 2 lines, removed 1 line
      270 
      271  ```
      272  ✅ Suite de evals aprobada: src/abi_evals/ · artifacts/eval-de
           sign.md
      273 -Validadores: n (R1, R3+R5, R6, R8, SLA) · Pruebas unitarias: n
          - pasan / n                                                    
      273 +Validadores: n ({reglas}, incluidos los obligatorios por riesg
          +o Crítico) · Pruebas unitarias: n pasan / n (casos límite de l
          +a Parte 1: n)                                                 
      274 +Requisitos de versión: n/10 cumplen en el código              
      275  Golden set: coincidencias n/N · falsos negativos n · falsos po
           sitivos n
      276  Juez: R7, R9 (semántica), R10 · modo mock · confiabilidad ≥ 85
            % y N = 5 repeticiones
      277  Piloto: tasa de cumplimiento determinista n % (Parte 2: n %) ·
            violaciones críticas n · CI {roja (esperado) | verde}

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 8 lines, removed 1 line
      282 
      283  ## Modo actualización
      284 
      285 -Si `src/abi_evals/` o `artifacts/eval-design.md` existen: mues
          -tra qué cambia y por qué, y actualiza solo eso tras confirmaci
          -ón. El catálogo es la única fuente de umbrales y severidades; 
          -un cambio de regla se refleja ahí primero. Si cambian los `BUG
          --NN` aprobados de la Parte 2, repites la comparación con el go
          -lden set. Un cambio en el esquema de `report.json` sube `schem
          -a_version`. `artifacts/eval-design.md` vuelve a `Estado: borra
          -dor` hasta una nueva aprobación.                              
      285 +Si `src/abi_evals/` o `artifacts/eval-design.md` existen, **es
          +te es el camino normal**: no se regenera la suite (regenerarla
          + tarda más de 5 minutos por puerta y arriesga lo ya aprobado).
          + Se mantienen las cuatro puertas, pero cada una funciona así: 
      286 +1. Lees el código y los artefactos existentes de esa puerta.  
      287 +2. Muestras la tabla "Requisitos de versión del código" de esa
          + puerta (`cumple en el código` / `pendiente: {cambio}`) y cual
          +quier otro cambio que exijan los artefactos aprobados (nuevos 
          +`BUG-NN`, supuestos, riesgos).                                
      288 +3. Muestras **qué cambia y por qué**, archivo por archivo, y e
          +speras la confirmación del QA.                                
      289 +4. Tocas **solo** eso, con ediciones puntuales; nunca reescrib
          +es un archivo completo que ya cumple.                         
      290 +5. Ejecutas `python run.py` y muestras la salida y el código d
          +e salida.                                                     
      291 
      292 +El catálogo es la única fuente de umbrales y severidades; un c
          +ambio de regla se refleja ahí primero. Si cambian los `BUG-NN`
          + aprobados de la Parte 2, repites la comparación con el golden
          + set. Un cambio en el esquema de `report.json` (incluidos los 
          +valores de `verdict`) sube `schema_version`. `artifacts/eval-d
          +esign.md` vuelve a `Estado: borrador` hasta una nueva aprobaci
          +ón.                                                           
      293 +                                                              
      294  ## Autoverificación (antes de cada aprobación)
      295 
      296  | Requisito (Parte 3) | Verificación | Cómo |

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 10 lines, removed 1 line
      313  | Cada `incumple` cita conversación, turno, llamada o metadato
            y regla | lectura del reporte | lectura |
      314  | Solo librería estándar + `pytest` | `requirements.txt` e imp
           orts | búsqueda |
      315  | Nada de la Parte 4 construido | sin `tests/e2e/`, sin red te
           aming | lectura |
      316 -| En `artifacts/` solo se escribió `eval-design.md` | `git sta
          -tus` | ejecución |                                            
      316 +| En `artifacts/` solo se escribió `eval-design.md` (y filas n
          +uevas en `open-questions.md`) | `git status` | ejecución |    
      317 +| Requisitos de versión V1–V10 | cada uno `cumple en el código
          +` con su evidencia | tabla de requisitos + ejecución |        
      318 +| Validador para todo riesgo Crítico con oráculo determinista 
          +(V1) | derivación regla → RSK → validador | cruce `risks.md` ×
          + `rules.py` |                                                 
      319 +| Casos límite de la Parte 1 como pruebas unitarias, con su `T
          +C-NN` (V2) | archivo de pruebas y salida de `pytest` | lectura
          + + ejecución |                                                
      320 +| Mock neutro que nunca reproduce etiquetas humanas (V3); juez
          + real sin `fallbacks` (V4) | `judge_mock.json`, `judge.py`, pr
          +uebas | lectura + ejecución |                                 
      321 +| Reporte con "Cómo se verifica", veredictos visibles, turno u
          +na vez con cita, modo legible y valores estables en `report.js
          +on` (V5–V8) | búsqueda de "oráculo", `code`, `cumple` en `repo
          +rt.md` y `report.html` | ejecución + búsqueda |               
      322 +| El reporte explica que cuenta celdas y no defectos (V9) y qu
          +e la puerta del CI no es el sign-off (V10) | lectura del repor
          +te y el README | lectura |                                    
      323 +| Severidad del catálogo alineada con la escala de la Parte 2 
          +(impacto 5 → Crítica) | cruce `rules.py` × `pilot-analysis.md`
          + | lectura |                                                  
      324 +| Ningún commit sin confirmación del QA | `git log` frente a l
          +as confirmaciones | lectura |                                 
      325 +| Sin referencias internas (§N) en artefactos ni salidas | bús
          +queda de "§" | búsqueda |                                     
      326  | `artifacts/eval-design.md` con `Estado` y registro de revisi
           ón del QA | lectura | lectura |

  Ran 1 shell command (ctrl+o to expand)

● Corrijo la autoverificación: la búsqueda de "cumple" también coincide con la
  etiqueta "✅ Cumple", así que la cambio a valores que nunca deberían aparecer.
  · summary

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      318  | Validador para todo riesgo Crítico con oráculo determinista
           (V1) | derivación regla → RSK → validador | cruce `risks.md` ×
            `rules.py` |
      319  | Casos límite de la Parte 1 como pruebas unitarias, con su `T
           C-NN` (V2) | archivo de pruebas y salida de `pytest` | lectura
            + ejecución |
      320  | Mock neutro que nunca reproduce etiquetas humanas (V3); juez
            real sin `fallbacks` (V4) | `judge_mock.json`, `judge.py`, pr
           uebas | lectura + ejecución |
      321 -| Reporte con "Cómo se verifica", veredictos visibles, turno u
          -na vez con cita, modo legible y valores estables en `report.js
          -on` (V5–V8) | búsqueda de "oráculo", `code`, `cumple` en `repo
          -rt.md` y `report.html` | ejecución + búsqueda |               
      321 +| Reporte con "Cómo se verifica", veredictos visibles, turno u
          +na vez con cita, modo legible y valores estables en `report.js
          +on` (V5–V8) | búsqueda de "oráculo", `incumple`, `deterministi
          +c` y `mode: code` en `report.md` y `report.html` (no deben apa
          +recer) | ejecución + búsqueda |                               
      322  | El reporte explica que cuenta celdas y no defectos (V9) y qu
           e la puerta del CI no es el sign-off (V10) | lectura del repor
           te y el README | lectura |
      323  | Severidad del catálogo alineada con la escala de la Parte 2
           (impacto 5 → Crítica) | cruce `rules.py` × `pilot-analysis.md`
            | lectura |
      324  | Ningún commit sin confirmación del QA | `git log` frente a l
           as confirmaciones | lectura |

● Terminé xeval (SKILL.md (.claude/skills/xeval/SKILL.md)). El diff completo
  está arriba; solo cambia lo de esa búsqueda. Se mantienen las 4 puertas y no
  toqué src/.

  El centro del cambio es la nueva sección "Requisitos de versión del código"
  (V1–V10). En modo actualización, cada puerta empieza mostrando esa tabla con
  cada requisito en cumple en el código o pendiente: {cambio}. Así el modo
  actualización conserva lo que ya está y aplica lo que falta.

  Mejora: 4 Sin §N
  Dónde quedó: Regla 12 y autoverificación
  Estado en el código actual: —
  ────────────────────────────────────────
  Mejora: 23 Puerta del CI ≠ sign-off; severidad según impacto 5
  Dónde quedó: Regla 13, V10, Precondición, catálogo 1.4, CI 4.2 y README
  Estado en el código actual: Pendiente (V10)
  ────────────────────────────────────────
  Mejora: 25 Validador para todo riesgo Crítico determinista
  Dónde quedó: V1 y catálogo 1.4. Quité R4 del ejemplo de reglas implemented:
    false
  Estado en el código actual: Por verificar en la puerta 1
  ────────────────────────────────────────
  Mejora: 26 Casos límite de la Parte 1 como pruebas
  Dónde quedó: V2 y 2.2, con el TC-NN citado
  Estado en el código actual: Ya está (test_part1_boundaries.py), se conserva
  ────────────────────────────────────────
  Mejora: 27 Se cuentan celdas, no defectos
  Dónde quedó: V9 y 4.1
  Estado en el código actual: Pendiente
  ────────────────────────────────────────
  Mejora: 29 Mock neutro
  Dónde quedó: V3 y 3.4
  Estado en el código actual: Ya está, se conserva
  ────────────────────────────────────────
  Mejora: 30 Un solo modelo, sin fallbacks
  Dónde quedó: V4 y 3.4
  Estado en el código actual: Ya está, se conserva
  ────────────────────────────────────────
  Mejora: 31 Commit solo con aprobación
  Dónde quedó: Regla 11, nota de commits por puerta y autoverificación
  Estado en el código actual: —
  ────────────────────────────────────────
  Mejora: 32 El modo actualización es el camino normal
  Dónde quedó: Lecturas iniciales y el modo actualización reescrito en 5 pasos
    por puerta. En 1.5, si la opción B ya está aplicada, no se vuelve a
    presentar
  Estado en el código actual: —
  ────────────────────────────────────────
  Mejora: 33 "Cómo se verifica"
  Dónde quedó: V5, regla 12 ("oráculo" solo en los documentos de estrategia,
    definido) y 4.1
  Estado en el código actual: Pendiente (report.py muestra "oráculo")
  ────────────────────────────────────────
  Mejora: 34 Etiquetas visibles y valores en inglés
  Dónde quedó: V6, Finding, rúbrica, JSON del juez y report.json
  Estado en el código actual: Pendiente (rules.py: PASS = "cumple"). Sube
    schema_version
  ────────────────────────────────────────
  Mejora: 35 El turno aparece una sola vez, con su cita
  Dónde quedó: V7, Finding.evidence y HTML
  Estado en el código actual: Pendiente
  ────────────────────────────────────────
  Mejora: 36 Modo legible
  Dónde quedó: V8 y 4.1
  Estado en el código actual: Pendiente (mode: "code")

  Dos cambios más, por coherencia:
  - Temperatura del juez. En 3.5, "temperatura 0" pasó a "solo si el proveedor
    lo permite", para no contradecir la mejora 28.
  - Preguntas Q-NN. xeval puede agregar filas a open-questions.md. Así cumple
    con el registro único que define xscope, aunque la mejora 16 no nombraba a
    xeval.

  ¿Lo apruebas para hacer el commit? Este es el mensaje que propongo:

  feat(skills): xeval aplica mejoras del ensayo (4, 23, 25-27, 29-36) [ia]

  Con tu "sí" hago el commit y te muestro la tabla final: mejora → skill →
  cubierta.

> Apruebo con 2 ajustes:
  1. En la explicación de la tasa determinista, la lista de reglas que evalúa
  un juez o una persona es R7, R9 (parte semántica) y R10. R2 y R4 ya tienen
  validador determinista.
  2. En la comparación con el golden set (puerta 2), mapea los valores de la
  matriz de la Parte 2 (cumple / incumple / N/A) a los valores estables (pass /
  fail / na) antes de cruzarlos.
     Acepto tus dos cambios por coherencia (temperatura del juez y Q-NN en
  xeval). Commit y muestra la tabla final mejora → skill → cubierta

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      244  - **Etiquetas de los formatos para personas** (`report.md` y `
           report.html`), requisitos V5 a V8: nunca aparecen los valores
           de máquina (`pass`, `fail`, `code`, `mock`, `deterministic`) n
           i el término "oráculo".
      245  - **Celdas, no defectos** (requisito V9): los tres formatos ex
           plican en una línea que las violaciones se cuentan por celda (
           conversación × regla), no por defecto: dos `BUG-NN` en la mism
           a celda cuentan una vez, así que el número puede ser menor que
            el de defectos Críticos de la Parte 2.
      246  - **Puerta del CI ≠ sign-off** (requisito V10): una línea en `
           report.md` y `report.html` dice que el reporte es la puerta de
           l CI (violaciones Críticas) y que el sign-off a producción exi
           ge los criterios de salida de la Parte 1.
      247 -- **Tasa de cumplimiento determinista** = conversaciones sin n
          -ingún `incumple` en las reglas deterministas implementadas (in
          -cluidos los SLA, si así lo aprobó la Parte 2) / total. Se llam
          -a así en los tres formatos y cada uno explica en una línea la 
          -diferencia con la tasa de la Parte 2: aquella incluye las regl
          -as que evalúa un juez o una persona (R2, R4, R7, R9, R10), así
          - que la determinista puede ser **mayor** y no la reemplaza. Mu
          -estra las reglas que entran en el cálculo.                    
      247 +- **Tasa de cumplimiento determinista** = conversaciones sin n
          +ingún `incumple` en las reglas deterministas implementadas (in
          +cluidos los SLA, si así lo aprobó la Parte 2) / total. Se llam
          +a así en los tres formatos y cada uno explica en una línea la 
          +diferencia con la tasa de la Parte 2: aquella incluye las regl
          +as que evalúa un juez o una persona (R7, R9 parte semántica y 
          +R10; R2 y R4 ya tienen validador determinista), así que la det
          +erminista puede ser **mayor** y no la reemplaza. Muestra las r
          +eglas que entran en el cálculo.                               
      248 
      249  **4.2 CI** en `.github/workflows/evals.yml`:
      250  - Disparadores: `push` y `pull_request`.

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 5 lines, removed 5 lines
      187 
      188  **2.3 Ejecución.** Ejecuta `python run.py` (pytest y la suite
           sobre `data/conversations.json`); muestra la salida completa y
            el código de salida. Si algo falla, corriges el código, no lo
           s datos ni las pruebas que reflejan un supuesto aprobado.
      189 
      190 -**2.4 Comparación con el golden set** (solo las reglas determi
          -nistas):                                                      
      190 +**2.4 Comparación con el golden set** (solo las reglas determi
          +nistas). Antes de cruzar, mapea los valores de la matriz de la
          + Parte 2 a los valores estables de la suite: `cumple` → `pass`
          +, `incumple` → `fail`, `N/A` → `na`. Un valor de la matriz fue
          +ra de ese mapa detiene la comparación y se reporta al QA.     
      191 
      192 -| Conv. | Regla | Suite | Parte 2 (aprobado) | BUG-NN | Result
          -ado | Explicación |                                           
      192 +| Conv. | Regla | Suite | Parte 2 (aprobado, mapeado) | BUG-NN
          + | Resultado | Explicación |                                  
      193  |---|---|---|---|---|---|---|
      194 -| T.. | R.. | incumple | incumple | BUG-.. | coincide | — |   
      195 -| T.. | R.. | cumple | incumple | BUG-.. | **falso negativo** 
          -| {por qué} |                                                 
      196 -| T.. | R.. | incumple | cumple | — | **falso positivo** | {po
          -r qué} |                                                      
      194 +| T.. | R.. | fail | fail | BUG-.. | coincide | — |           
      195 +| T.. | R.. | pass | fail | BUG-.. | **falso negativo** | {por
          + qué} |                                                       
      196 +| T.. | R.. | fail | pass | — | **falso positivo** | {por qué}
          + |                                                            
      197 
      198  Resumen: `Coincidencias n/N · Falsos negativos n · Falsos posi
           tivos n · BUG-NN fuera del alcance determinista: BUG-.. (R7, R
           9, R10, …)`. Para cada diferencia propones una acción: corregi
           r el validador, nuevo `SUP-NN` o pregunta al QA sobre el golde
           n set. **Nunca la ocultas.**
      199 

● Update(.claude\skills\xeval\SKILL.md)
  ⎿  Added 1 line, removed 1 line
      309  | README documenta las 4 opciones de `run.py` | lectura | lect
           ura |
      310  | Catálogo único | ningún umbral ni severidad fuera de `rules.
           py` (salvo los de la lógica de métricas reutilizada) | búsqued
           a |
      311  | Sin lógica duplicada de métricas | importación, no copia; sa
           lida de `pilot_metrics.py` idéntica antes y después | búsqueda
            + ejecución |
      312 -| Comparación con el golden set completa | coincidencias y dif
          -erencias en ambos sentidos | cruce |                          
      312 +| Comparación con el golden set completa | valores de la Parte
          + 2 mapeados a `pass / fail / na` antes del cruce; coincidencia
          +s y diferencias en ambos sentidos | cruce |                   
      313  | Cada `incumple` cita conversación, turno, llamada o metadato
            y regla | lectura del reporte | lectura |
      314  | Solo librería estándar + `pytest` | `requirements.txt` e imp
           orts | búsqueda |
      315  | Nada de la Parte 4 construido | sin `tests/e2e/`, sin red te
           aming | lectura |

  Ran 1 shell command (ctrl+o to expand)

● Apliqué los dos ajustes en xeval e hice el commit 7cb2839. Quedan 5 commits
  [ia] en master, uno por skill, y el árbol está limpio. No toqué artifacts/,
  src/, tests/, ai-evidence/ ni CLAUDE.md.

  Mejora → skill → cubierta

  ┌─────┬─────────────────────────────────┬─────────────────────────────────┐
  │  #  │            Skill(s)             │            Cubierta             │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 1   │ Entorno                         │ n/a: ya estaba hecha, fuera del │
  │     │                                 │  alcance                        │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 2   │ xscope                          │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 3   │ xscope                          │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 4   │ xscope, xdesigner, xaudit,      │ sí (en las 5)                   │
  │     │ xeval, risk-based-testing       │                                 │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 5   │ xscope, risk-based-testing      │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 6   │ risk-based-testing              │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 7   │ risk-based-testing              │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 8   │ xscope                          │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 9   │ xscope                          │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 10  │ xscope, xdesigner               │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 11  │ xdesigner (y la prioridad del   │ sí                              │
  │     │ caso en risk-based-testing)     │                                 │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 12  │ xdesigner                       │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 13  │ xdesigner                       │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 14  │ xdesigner                       │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 15  │ xscope, xdesigner               │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 16  │ xscope, xdesigner, xaudit (y    │ sí                              │
  │     │ xeval, por coherencia)          │                                 │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 17  │ xaudit                          │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 18  │ xaudit                          │ sí: la severidad se alinea con  │
  │     │                                 │ el impacto                      │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 19  │ xaudit, xdesigner               │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 20  │ xaudit                          │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 21  │ xaudit                          │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 22  │ xaudit                          │ sí: primero la tabla, al final  │
  │     │                                 │ el párrafo                      │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 23  │ xscope, xaudit, xeval           │ sí: severidad Crítica = impacto │
  │     │                                 │  5; puerta del CI ≠ sign-off    │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 24  │ xaudit                          │ sí: si pilot_metrics.py ya      │
  │     │                                 │ existe, no se reescribe         │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 25  │ xeval                           │ sí (V1)                         │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 26  │ xeval                           │ sí (V2): ya está en el código y │
  │     │                                 │  se conserva                    │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 27  │ xeval                           │ sí (V9)                         │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 28  │ xscope (y el juez de xeval)     │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 29  │ xeval                           │ sí (V3): ya está en el código y │
  │     │                                 │  se conserva                    │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 30  │ xeval                           │ sí (V4): ya está en el código y │
  │     │                                 │  se conserva                    │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 31  │ xeval                           │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 32  │ xeval                           │ sí                              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │     │                                 │ sí (V5): pendiente en el        │
  │ 33  │ xeval                           │ código, lo aplica el modo       │
  │     │                                 │ actualización                   │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 34  │ xeval                           │ sí (V6): pendiente; cambia      │
  │     │                                 │ schema_version                  │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 35  │ xeval                           │ sí (V7): pendiente              │
  ├─────┼─────────────────────────────────┼─────────────────────────────────┤
  │ 36  │ xeval                           │ sí (V8): pendiente              │
  └─────┴─────────────────────────────────┴─────────────────────────────────┘

  35 de 35 cubiertas (mejoras 2 a 36). En "cubierta" quiere decir que la regla
  quedó escrita en la skill; ninguna skill se ejecutó para probarla. Para 33 a
  36, el código actual todavía no cumple, porque no podía tocar src/. Cuando
  ejecutes /xeval en modo actualización, sus primeras puertas los marcarán como
  "pendiente".

  Borrador para AI_LOG (sección 2)

  #: ⟪n⟫
  Parte: Transversal (skills)
  Objetivo: Incorporar a las 5 skills las mejoras 2–36 del ensayo
  Prompt: "Context: ai-evidence/ensayo-mejoras.md lists 36 improvements found
    in a full trial run of the skills. Apply items 2 to 36 to the skill files
    (item 1 is environment, already done). Do not generate any artifact, run
    any skill or edit code. Rules: - Each improvement changes the skill named
    in its row (.claude/skills/&lt;skill&gt;/SKILL.md) and, when stated,
    CLAUDE.md. - Encode each one as a rule or step in the skill, so the next
    run behaves correctly from the start. Keep the existing flows and approval
    gates. - Items 26, 29 and 30 are already in the code, and items 33 to 36
    are report changes: encode all of them in xeval as requirements, so its
    update mode keeps or applies them. Do not edit src/. - Work skill by skill
    (risk-based-testing, xscope, xdesigner, xaudit, xeval). For each one, show
    the full diff and which improvement numbers it covers. Wait for my
    approval before the next skill. - At the end, show a table: improvement #
    → skill → covered (yes/no). Constraints: outputs in Spanish. Do not touch
    artifacts/, src/, tests/ or ai-evidence/. Then propose one [ia] commit per
    skill."
  Contexto: ensayo-mejoras.md, las 5 SKILL.md, contexto-abi.md (requisitos de
    la Parte 1) y una lectura de src/ sin modificarlo
  Qué devolvió: Diff y cobertura por skill, con una puerta de aprobación cada
    una. Nuevo registro único open-questions.md, tabla de requisitos V1–V10 en
    xeval, 5 commits [ia] y la tabla de cobertura
  Qué aceptaste, corregiste o descartaste: ⟪Adrián⟫
  Cómo lo verificaste: ⟪Adrián⟫

  Las skills ya usan Q-NN y el registro artifacts/open-questions.md, pero la
  tabla de vocabulario de CLAUDE.md todavía no los incluye. Si quieres, agrego
  esa fila en un commit aparte, sin [ia] si prefieres escribirla tú.

> Sí, agrega la fila de Q-NN y artifacts/open-questions.md al vocabulario de
  CLAUDE.md, en un commit aparte con [ia].

● Update(CLAUDE.md)
  ⎿  Added 1 line
      24  | Riesgo | `RSK-NN` | RSK-03 |
      25  | Nivel de riesgo | Crítico · Alto · Medio · Bajo | Alto |
      26  | Supuesto | `SUP-NN` | SUP-02 |
      27 +| Pregunta abierta (registro único y numeración continua en [`a
         +rtifacts/open-questions.md`](artifacts/open-questions.md), comp
         +artido por todas las skills) | `Q-NN` | Q-04 |                 
      28  | Caso de prueba | `TC-NN` | TC-14 |
      29  | Defecto | `BUG-NN` | BUG-04 |
      30 

  Ran 1 shell command (ctrl+o to expand)

● Agregué la fila de Q-NN al vocabulario de CLAUDE.md y la subí en un commit
  aparte con [ia]: 872b40a. El árbol queda limpio.

  ┌─────────────────────────────────────────────────────┬──────────┬─────────┐
  │                      Concepto                       │ Notación │ Ejemplo │
  ├─────────────────────────────────────────────────────┼──────────┼─────────┤
  │ Pregunta abierta (registro único y numeración       │          │         │
  │ continua en artifacts/open-questions.md, compartido │ Q-NN     │ Q-04    │
  │  por todas las skills)                              │          │         │
  └─────────────────────────────────────────────────────┴──────────┴─────────┘

  La fila va después de SUP-NN. El enlace a artifacts/open-questions.md no abre
  nada hasta que xscope cree ese archivo en el Paso 6 de la próxima ejecución.