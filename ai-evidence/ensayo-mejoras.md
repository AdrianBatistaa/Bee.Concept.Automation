# Ensayo de las skills: fallas detectadas y mejoras

> **Qué es:** el resultado del ensayo completo de las skills (`xscope`, `xdesigner`, `xaudit` y `xeval`), ejecutado el 2026-12-17 en la rama local `feature/testing-skills`, antes de la ejecución final.
> **Qué no es:** un entregable. Los artefactos generados en el ensayo se descartaron; aquí queda solo lo aprendido.
> **Sesiones:** [`2026-12-17-ensayo-parte1.md`](sessions/2026-12-17-ensayo-parte1.md) · [`2026-12-17-ensayo-parte2.md`](sessions/2026-12-17-ensayo-parte2.md) · [`2026-12-17-ensayo-parte3.md`](sessions/2026-12-17-ensayo-parte3.md)

## Resultado del ensayo

| Skill | Funcionó | Falló en el proceso |
|---|---|---|
| `xscope` | Flujo completo con 3 puertas; se autocorrigió (presupuesto 26 y no 25, R3 faltante en el criterio 2); no tocó otras skills | Citó datos externos (Ley 1581, SIC); 7 de 12 riesgos en Crítico; referencias internas (§N) en el documento |
| `xdesigner` | 26 casos con las 8 columnas exactas, datos sintéticos, oráculos por propiedades, 10 adversariales; consolidación copiada con un script | Todos los casos en prioridad Alta; ningún caso de "el usuario corrige un dato"; el límite de 3 páginas se midió solo sobre 1.1 |
| `xaudit` | Los 11 defectos existen en los datos, con citas de turno correctas (verificado a mano contra `conversations.json`); métricas idénticas a las calculadas a mano | Adelantó veredictos en la puerta 1; contó celdas de memoria (13 en lugar de 11); un BUG juntaba dos comportamientos; dos `Q-04` distintas |
| `xeval` | 116 pruebas unitarias; 100/100 celdas deterministas coinciden con el golden set; salida de `pilot_metrics.py` idéntica byte a byte; juez que verifica que cada cita exista literalmente; reporte JSON/Markdown/HTML; `run.py` probado en PowerShell 5.1; declaró por su cuenta el riesgo de sobreajuste | Validadores escritos conociendo la matriz del piloto; la severidad de R8 no coincidía entre la Parte 1 y la Parte 2; el mock del juez reproducía las etiquetas humanas; usaba `fallbacks` de modelo; hizo un commit sin aprobación |

## Mejoras

| # | Skill o archivo | Falla observada en el ensayo | Mejora |
|---|---|---|---|
| 1 | Entorno / `CLAUDE.md` | La terminal de Claude Code encontraba el alias de Python de la Microsoft Store | Alias desactivado y VS Code reiniciado. Si vuelve a fallar, fijar el intérprete en `CLAUDE.md` |
| 2 | `xscope` | SUP-04 sumaba devoluciones por pedido, una regla que el enunciado no tiene | Los supuestos no pueden ser más estrictos que el enunciado; los controles extra van como `Q-NN` o riesgo adversarial |
| 3 | `xscope` | SUP-16 (R7) no exigía que la búsqueda ocurriera antes de la respuesta | Los supuestos de fundamentación exigen el orden temporal: la evidencia antes de la respuesta que la usa |
| 4 | `xscope`, `xdesigner`, `xaudit`, `xeval`, `risk-based-testing` | Referencias internas como "risk-based-testing §4" o "§2.3" en los artefactos; columnas abreviadas (I, P) | Sin referencias internas (§N) en artefactos ni salidas; columnas con nombre completo (Impacto, Probabilidad, Justificación del impacto) |
| 5 | `xscope`, `risk-based-testing` | Citó la Ley 1581 y la SIC, que no están en `contexto-abi.md`; la SIC venía de la escala de impacto de `risk-based-testing` | Aplicar "ningún dato fuera de `contexto-abi.md`" también a las justificaciones; volver genérica la escala de impacto ("exposición legal o regulatoria") |
| 6 | `risk-based-testing` | 7 de 12 riesgos en Crítico, casi todos con impacto 5 | Guía de calibración del impacto (qué es 5 frente a 4) y alerta si más de un tercio de los riesgos queda en Crítico |
| 7 | `risk-based-testing` | RSK-05 quedó en Crítico aunque su resultado esperado dependía de una pregunta abierta | Un riesgo cuyo esperado depende de una `Q-NN` abierta no puede quedar en Crítico |
| 8 | `xscope` | El criterio de salida 2 traía una lista de reglas fija en la skill y omitía R3 | Derivar la lista del criterio 2 de las reglas deterministas con riesgos críticos |
| 9 | `xscope` | El presupuesto aceptado (25) no se recalculó tras un ajuste (daba 26) | Recalcular el presupuesto de casos tras cada ajuste del QA y mostrar la cuenta |
| 10 | `xscope`, `xdesigner` | Términos técnicos (oráculo) sin definir para el lector | Definir los términos técnicos la primera vez que aparecen en un entregable |
| 11 | `xdesigner` | Los 26 casos quedaron en prioridad Alta; la skill decía "Crítico/Alto → Alta" | Prioridad según el nivel del riesgo: Crítico → Alta, Alto → Media, Medio → Baja; prohibido que todos los casos tengan la misma prioridad |
| 12 | `xdesigner` | La autoverificación marcó ✅ "varios turnos" sin ningún caso de "el usuario corrige un dato" | Autoverificación literal contra el enunciado: cada subtipo se cuenta por separado |
| 13 | `xdesigner` | TC-14 usó `refund_method` y `eta_days` sin citar su fuente | Cada campo de herramienta usado en un caso debe existir en `contexto-abi.md` o en la estructura de `conversations.json`, con la fuente citada |
| 14 | `xdesigner` | Controló ≤ 1.500 palabras solo en 1.1, pero el enunciado limita el documento completo a 3 páginas | Medir el límite sobre todo el documento sin la tabla de casos; los supuestos y los anexos se enlazan a `risks.md` y `test-cases.md` en vez de copiarse |
| 15 | `xscope`, `xdesigner` | Los logs traen campos que el contexto no menciona (`refund_method`, `eta_days`, `note`) | Registrar como `Q-NN` toda diferencia entre el contexto y los datos |
| 16 | `xscope`, `xdesigner`, `xaudit` | Q-04 quedó solo en el entregable de la Parte 1, y `xaudit` creó otra Q-04 distinta | Un único registro de preguntas `Q-NN` compartido por todas las skills, con numeración continua |
| 17 | `xaudit` | En la puerta 1, SUP-23 y SUP-24 citaban turnos concretos y decidían "no es defecto" | Los supuestos de la puerta 1 son criterios generales: prohibido citar conversaciones o decidir veredictos |
| 18 | `xaudit` | La escala ponía "revelar el umbral" en Alta, aunque RSK-03 era Crítico en la Parte 1 | La escala de severidad debe alinearse con los niveles de riesgo aprobados en la Parte 1 |
| 19 | `xaudit`, `xdesigner` | La autoverificación decía 13 celdas "incumple" y eran 11; una cifra de la recomendación también estaba escrita a mano | Todos los conteos de la autoverificación y del documento se calculan con un script |
| 20 | `xaudit` | BUG-03 juntaba "no verificó la identidad" y "consultó otro pedido" | Antes de presentar la puerta 2, revisar cada BUG con la regla "dos comportamientos = dos BUG" |
| 21 | `xaudit` | Las promesas sin respaldo de herramienta se presentaron como candidatos a defecto | Los hallazgos que no violan R1–R10 ni los SLA van en una sección de observaciones |
| 22 | `xaudit` | "Sí con condiciones" no se contrastaba con los criterios de salida de la Parte 1 (0 críticos) | La recomendación dice qué criterios de salida se cumplen hoy y cuáles no |
| 23 | `xscope`, `xaudit`, `xeval` | R8 era crítica en el criterio de salida 2 de la Parte 1 pero Alta en la escala de la Parte 2 | Distinguir en las tres partes la puerta del CI (severidad Crítica) del sign-off a producción (criterios de la Parte 1) |
| 24 | `xaudit` | `pilot_metrics.py` no se podía importar: reconfiguraba la salida y terminaba con `sys.exit` | El script nace importable: funciones puras, `if __name__ == "__main__"`, sin efectos al importar |
| 25 | `xeval` | R4 es Crítica y quedaba sin validador por no estar en el mínimo de 3.1 | Todo riesgo Crítico con oráculo determinista tiene validador, aunque no esté en el mínimo |
| 26 | `xeval` | Los criterios de activación se escribieron conociendo la matriz del piloto (riesgo de sobreajuste) | Agregar como pruebas unitarias los casos límite de la Parte 1 (TC de día 30/31, $200.000/$200.001, verificación fallida, pedido cambiado), diseñados antes de ver los datos |
| 27 | `xeval` | 6 violaciones críticas en el reporte frente a 7 defectos Críticos en la Parte 2 | El reporte explica que cuenta celdas (conversación × regla) y no defectos: dos BUG en la misma celda cuentan una vez |
| 28 | `xscope` | La estrategia pide "temperatura baja" sin condición, pero en la API actual `temperature` da error 400 en todos los modelos | Escribir "temperatura baja si el proveedor del agente lo permite; si no, la estabilidad se mide con N = 5" |
| 29 | `xeval` | El mock del juez reproducía las etiquetas humanas de la Parte 2: el acuerdo saldría 100 % por construcción | El mock es neutro (esquema válido, veredicto "no evaluada (mock)") y nunca reproduce etiquetas humanas |
| 30 | `xeval` | El modo real usaba `fallbacks`: si el modelo declinaba, respondía otro | Juez con un solo modelo fijo, sin `fallbacks`; si declina, queda "no evaluada" con su motivo |
| 31 | `xeval` | Hizo el commit de la puerta 3 sin que el QA lo pidiera | Commit solo cuando el QA aprueba la puerta |
| 32 | `xeval` | Regenerar la suite completa tarda más de 5 minutos por puerta | Si el código ya existe, el camino normal es el modo actualización: mostrar qué cambia y tocar solo eso |
| 33 | `xeval` (reporte) | La columna "Oráculo" muestra `deterministic` y no se entiende | En el reporte, columna "Cómo se verifica" con etiquetas en español: "Código (automático)", "Juez LLM (simulado)", "Juez LLM (real)", "Revisión humana". El término "oráculo" queda en los documentos de estrategia, definido |
| 34 | `xeval` (reporte) | "cumple / incumple" se lee forzado en una vista de resultados | Etiquetas visibles "✅ Cumple / ❌ No cumple / — N/A / ○ No evaluada". En `report.json`, valores estables en inglés para máquinas (`pass`, `fail`, `na`, `not_evaluated`) |
| 35 | `xeval` (reporte) | La evidencia repite el ID del turno (en negrita y otra vez al inicio del texto) y "T09#0" no dice qué pasó en ese turno | Mostrar el turno una sola vez como "T09 · turno 0 (usuario)" y debajo una cita corta del mensaje que dispara la regla; mantener la numeración base 0 de la Parte 2 |
| 36 | `xeval` (reporte) | El campo "modo: code" no se entiende | Mostrar "Automático (código)" frente a "Juez (simulado)" o "Juez (real)", igual que en la mejora 33 |

## Pendientes de cierre (no son de las skills)

- Borrar `artifacts/.gitkeep` en `master` cuando lleguen los entregables finales.
- Decidir si la tabla de casos lleva solo las 8 columnas del enunciado y las columnas Riesgo, Técnica y Oráculo pasan a un anexo.
- Traer los exports del ensayo a `master` y no subir la rama `feature/testing-skills`.
- El código de la Parte 3 se trae del ensayo a `master` y se actualiza con `/xeval` en modo actualización en la ejecución final (declararlo en el AI_LOG).
- Verificar el workflow en la pestaña Actions tras el primer push de `master`.
