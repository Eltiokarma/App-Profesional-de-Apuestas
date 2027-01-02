# Lecciones del 9 de diciembre al 2 de enero

> **Estado: PUBLICADO el 02/01/2027.** Usuario: «Lee lecciones, tope $14» y,
> con los dos cambios y tres avisos a la vista, «Publica y programa». Ningún
> número se mueve.

## Qué se leyó

2.068 lecciones pendientes desde el 09/12 (bajadas el 02/01). Se leyeron las 750
que no salieron bien, más una muestra de las 1.318 que se cumplieron: las 84 de
la síntesis enteras y unas 110 de las fichas que más se repiten.

| Clase | Ligas | Copa nacional o cuarentena | Total |
|---|---:|---:|---:|
| la regla se cumplió | 957 | 361 | 1.318 |
| la regla estaba y se aplicó mal | 179 | 80 | 259 |
| faltó un dato | 101 | 73 | 174 |
| el partido no la puso a prueba | 127 | 42 | 169 |
| la regla falló | 36 | 13 | 49 |
| imprevisto | 25 | 2 | 27 |
| sin clase | 72 | 0 | 72 |

El problema principal no son reglas malas: por cada lección en que la regla
falló hay cinco en que estaba escrita y no se siguió. Eso se arregla con avisos,
no con más texto (`VER-abre-revision`).

## Burbujas

Base: los 300 partes con resultado (29/11 al 02/01), 483 lados con burbuja y
lectura. «Siguió» es que la racha continuó en ese partido.

| Riesgo de que se corte | El ensayo leyó | Lados | Siguió | Empató | Se dio vuelta |
|---|---|---:|---:|---:|---:|
| bajo o medio | sigue | 189 | 57 % | 31 % | 12 % |
| alto o muy alto | sigue | 55 | 38 % | 42 % | 20 % |
| alto o muy alto | se da vuelta | 198 | 25 % | 31 % | 44 % |

El mismo elegido, con racha positiva y riesgo alto o muy alto:

| El ensayo | Partidos | Ganó | Empató | Perdió | Según nuestro número |
|---|---:|---:|---:|---:|---|
| dijo «sigue» | 36 | 12 | 15 | 9 | 18 · 9 · 9 |
| no dijo «sigue» | 29 | 17 | 9 | 3 | 14 · 8 · 8 |

- **Ningún hecho rescata el «sigue».** Nombrando el nivel a favor siguió 14 de
  36; nombrando una baja, 11 de 30; con los dos, 6 de 17; sin ninguno, 2 de 6.
- **El nivel se cuenta dos veces**: `burbuja.py` ya lo resta de los puntos del
  riesgo. Si el riesgo queda alto, es alto con esa ventaja adentro.
- **No pierde más de lo previsto: empata más.** Por eso se baja «gana» a «el
  rival no gana» y no se agrega un freno (`prueba_frenos_2027-01-02`).
- **Lo que hace bien**: no carga a favor ni en contra de una racha por estar en
  su récord (10 de 11 lecciones) y no se apoya en rachas de un solo partido.

Límites: se miró después de conocer los resultados. Las dos mitades del periodo
van igual (6 ganados de 18 contra 8,7 y 9,3 previstos), pero son 36 partidos, y
una medición anterior (`SAD-1.7a-medido`, 169 lados) daba 49 % a la racha que
sigue. El cambio es de prudencia, no de número. De los 36, solo 9 tienen la
conclusión nueva: 7 acertaron y los dos fallos son 1557537 y 1558718 (el único
que decía «gana»).

## Doble personalidad: de local una cosa, de visita otra

Usuario, 02/01/2027: «Recuerda que tienes que analizar burbujas de doble
personalidad también por si acaso. Cuando es local y cuando es visitante.» El
repo no usa ese nombre, pero lo tiene: cada tarjeta trae la burbuja total y la de
la condición de hoy (`reventonCalculado.condicion`). Perder se cuenta como en la
doble oportunidad; lo esperado es el de la cuota.

En los 300 partes, el elegido:

| Burbuja total y la de hoy | Partidos | Perdió | Esperado |
|---|---:|---:|---:|
| se contradicen | 52 | 9 | 12,2 |
| total buena, la de hoy mala | 23 | 2 | 5,8 |
| total mala, la de hoy buena | 29 | 7 | 6,4 |
| todos los demás | 249 | 45 | 56,7 |

- **Cuál guió**: con contradicción (106 lados, 98 partidos) el ensayo siguió la
  total en 101 y la de la condición en 5. La lectura acertó 46 de 106 (43 %),
  contra 49 % en el resto.
- **Ninguna de las dos avisa mejor**: salió lo que decía la total en 34, lo que
  decía la de hoy en 35, y empate en 37.
- **En partidos viejos** (1.590 con cuota y 23.039 sin cuota, estos contra
  parejos en nivel y sede) el elegido que llega por su lado malo pierde 23,6 %
  con 24,2 % esperado, y 28,9 % con 28,8 %. Por su lado bueno, 18,7 % con 22,3 %
  y 21,5 % con 22,9 %. Ninguna diferencia se distingue del azar, tampoco con dos
  o más partidos seguidos por lado ni mirando al rival.

**Qué dicen los skills**: que la guía puede ser la total o la de la condición, y
cuándo no usar la segunda (DT nuevo, otra categoría). No dicen cuál manda si se
contradicen. **No se propone cambio**: elegir cualquiera de las dos no mejora el
acierto, y una regla nueva daría seguridad que el dato no da. Jugar de local o de
visita sí pesa, pero ya está en lo esperado.

## Cambios de texto

1. **Burbuja con riesgo alto** (`SAD-1.6i-riesgo-sigue-hecho` y
   `SAD-1.6-espina-hecho-nivel-a-favor`). Si el elegido viene en racha positiva
   de riesgo alto y el ensayo dice que sigue, la conclusión llega hasta «el rival
   no gana»; y el nivel a favor no la hace más probable. Base: los 36 partidos de
   arriba, listados en `salida.txt`. Lecciones: 1593376, 1570502, 1557518,
   1557532, 1557521.
2. **Copa nacional: siempre se escribe el once alternativo de los dos**
   (`EFE-F4-rama-dos-lados-copa`, `EFE-F4-rama-calendario`, `DTP-M6-rotacion`).
   La regla solo lo pedía con calendario apretado, y con la liga parada rotaron
   igual. 9 partidos: 1653679, 1653649, 1653653, 1653655, 1653665, 1653673,
   1653674, más 1653658 y 1653656 (en cuarentena). Todos de copa: fijan el texto
   y no entran en ninguna métrica. No se contó en cuántas copas con calendario
   libre **no** rotaron. 1653678 no rotó, y su caja ya traía esa posibilidad.

## Avisos de la app

Cada uno es una regla que ya existe y se olvida. «Sonaría» es en cuántos de los
132 partes desde el 09/12 lo habría marcado una búsqueda de palabras: es
aproximado. Los tres que se programaron se volvieron a medir con la regla final.

| Aviso | Lecciones que lo piden | Sonaría |
|---|---:|---:|
| La táctica de una rama se apoya en una racha y no en una vía de juego | 14 | 46 |
| Hay jugador en riesgo de roja y no se escribe qué pasa con diez | 10 | 76 |
| «Se cierra porque el empate le sirve», motivo que la regla prohíbe | 8 | 18 |
| La línea de defensa nueva puesta como la jugada del gol | 10 | 14 |
| El goleador queda en el banco y no sale la alerta | 4 | 27 |

**Programados** (`backend/analisis/recibo_reglas.py`), medidos sobre esos 132
partes y leídos uno por uno:

| Aviso | Partidos en que suena | Qué no ve |
|---|---:|---|
| EMPATE-LE-SIRVE | 27 | suena solo si la rama se cierra del todo (SOB1 0 o echada); con SOB1 0,5 habría sonado en 46. En las copas casi nunca: ahí el parte duda |
| LINEA-NUEVA-DE-GATILLO | 15 | mira solo el gatillo de perder: cubre 4 de las 10 lecciones; las otras lo escribieron en otro lugar |
| GOLEADOR-SIN-DECLARAR | 27 | sale recién con la hoja oficial, en el rehacer y en el recibo. Contado con los goles de hoy, no con los del día del partido |

**No aprobados**: la racha como táctica y qué pasa con diez.

- Racha: 1557544, 1575582, 1575588 (los dos lados), 1558722, 1557536, 1557535,
  1558715, 1557517, 1593393, 1570502, 1558707, 1552268, 1651283.
- Con diez: 1653655, 1550240, 1653677, 1575258, 1570495, 1557519, 1654374, y en el
  tramo final 1550240, 1570499, 1557519. La roja llegó en casi todos.
- Empate le sirve: 1593389, 1653655, 1653650, 1653667, 1653666, 1653662, 1654373,
  1654363.
- Línea nueva: 1557540, 1558722, 1557527, 1575575, 1570496, 1552261, 1584505,
  1575259, 1552262, 1654375.
- Goleador: 1557540, 1575588, 1653668, 1654364.

## Lo que no se cambia

- **Once o dibujo que llega tarde**: 87 lecciones. Es la hora del dato, muchas
  veces corregido después del pitazo; ningún texto lo arregla.
- **Segundo gol a los pocos minutos**, antes de que el equipo se abra: 1570500,
  1552268, 1584504, 1593384, 1584498. Cinco casos; se sigue contando.
- **Eliminatoria como motivo de empate**: falló en 1653655 y 1653680, se cumplió
  en otros dos. Muy pocos.
- **El bloque débil que aguanta más de 65 minutos**: 2 fallos contra 14 que se
  cumplieron.

## Archivos

`burbujas.py`, `burbujas_elegido.py`, `avisos.py` y `doble_cara_partes.py` sacan las cuentas desde la
carpeta de partes bajados (se pasa como argumento); `doble_cara.py` usa
el código y las historias de `prueba_frenos_2027-01-02`, que está en la rama del estudio. `salida.txt` es lo que dieron.
