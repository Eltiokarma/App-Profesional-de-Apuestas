---
name: veredicto-sad
description: Disciplina con la que se cierra un partido jugado del sistema SAD y se escribe la lección. Se usa en el modo veredictos de la corrida, junto con los skills del parte, para juzgar cada ficha que disparó con lo que el parte dijo antes del pitazo.
---

# Veredicto SAD

## Qué es

El veredicto cierra el caso de un partido jugado: compara lo que el parte dijo
antes del pitazo con lo que pasó, declara la población del caso y escribe las
lecciones que después revisan cada skill. Es el eslabón que más aprendizajes
falsos puede fabricar, porque juzga con el resultado a la vista. Por eso este
skill no analiza el partido: fija el orden de lectura, la clase de cada lección
y el id de la ficha que se juzga. Lo objetivo (marcador, 1X2, Brier, ventana,
reventón) lo calcula la app y está en `calculos.md`.

## Principios

- `VER-P-antes`: se juzga solo lo escrito antes del pitazo, leído antes de mirar el resultado.
- `VER-P-regla-no-lado`: la lección juzga una regla, no el veredicto del lado.
- `VER-P-lista-cerrada`: cada lección cita el id de una ficha disparada, o «nueva».
- `VER-P-poblacion`: solo el caso ciego y PRE acredita, y la población se declara tal como fue.
- `VER-P-revision`: «mal aplicada» no cambia el texto; solo «regla falló», medida entera, abre una revisión.
- `VER-P-calcula-app`: lo objetivo lo calcula la app y el veredicto escribe el juicio.
- `VER-P-acierto`: apostamos por acierto; ninguna lección habla de valor ni de ganarle a la casa.

El texto entero de cada principio y de cada ficha está en `reglas.yaml`.

## El método

1. **Leer antes de juzgar.** Se abre el expediente del partido y se lee el
   parte entero junto con la lista de fichas que dispararon en él, antes de
   mirar el objetivo (`VER-leer-antes`). Se cargan los skills del parte, porque
   la autopsia es por skill y sin ellos no hay POST (`ENC-V-por-skill`). Si el
   parte citó antecedentes o lecciones abiertas, se comprueba cómo los usó
   (`CW-5-antecedentes`). El skill que tenga `candidatos.yaml` lo lee en este
   paso: los candidatos suman casos en cada cierre, pero no son regla.

2. **Leer lo calculado.** Del objetivo salen el marcador, el acierto del 1X2,
   el Brier, la ventana del TDE con su clase, el reventón y el respeto del
   riesgo (`calculos.md`). Nada de eso se escribe ni se discute: una ventana
   `roto` o `rama_abandonada` ya no se cobra.

3. **Declarar la población.** La selección dice cuánto se sabía del resultado
   (`CW-VAL-seleccion`), el modo dice contra qué marcador se puntuó
   (`CW-VAL-modo`) y la mancha deja a la vista la salvedad de un caso ciego
   (`CW-VAL-mancha`). Lo que cada lección puede mover lo decide la población
   (`VER-poblacion`).

4. **Juzgar cada ficha disparada.** Por cada ficha, se compara lo que el parte
   escribió antes del partido con lo que pasó (`VER-antes-del-partido`). Una
   regla que el parte no podía conocer no se cobra (`ENC-V-no-hacia-atras`).
   Las fichas que el cierre de otro skill trae para el veredicto, como el
   escenario de la matriz, las otras burbujas cortadas o el banco del DT, se
   cierran con su skill y su id.

5. **Elegir la clase.** Cada lección declara una clase de siete (`VER-clase`):
   `VER-C-regla-sostuvo`, `VER-C-mal-aplicada`, `VER-C-regla-fallo`,
   `VER-C-insumo`, `VER-C-imprevisto`, `VER-C-otro-skill` o `VER-C-no-dice`. La
   clase sale de la regla y de la jugada, no del 1X2 del lado.

6. **Citar el id.** La lección nombra el id exacto de la ficha, o escribe
   «nueva» con su texto propuesto (`VER-id-exacto`). Es una frase accionable
   sobre el mecanismo, con su skill (`CW-VAL-leccion`). Una confirmación también
   se escribe (`VER-confirmacion`), salvo el empate técnico de formación
   declarado y cumplido (`ENC-V-empate-tecnico`).

7. **La razón del parte.** Si el parte declaró en qué se apoyaba, se dice si se
   vio en la cancha, con su prueba y sin mirar si la conclusión acertó
   (`VER-razon`).

8. **La prensa, solo si el encargo la marca.** Con «prensa: sí», el reporte va
   en notas con sus fuentes, y los números de la ficha mandan
   (`ENC-V-prensa`).

9. **Depositar y leer el recibo.** Se hace el POST del veredicto y se leen
   `rechazos` y `sinPronosticoPrevio`. Un lado sin pronóstico previo no se
   arregla re-depositando el parte (`VER-antes-del-partido`).

10. **Después, en la revisión del skill.** Las lecciones de una ficha se juntan
   por id. Las mal aplicadas piden un campo, un dato o un chequeo del recibo, y
   solo las regla_fallo, medidas sobre todos los partidos ciegos PRE donde la
   ficha disparó, abren la revisión de su texto (`VER-abre-revision`).
