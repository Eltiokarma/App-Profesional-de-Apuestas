# Estudio de lecciones · diagnostico-tactico · tramo 2 (27 y 28/11/2026)

Base: 159 lecciones de 38 partidos (55 del 27/11 y 104 del 28/11), todas con la **v1.10** vigente (subió el 24/11). **Ninguna es de copa nacional** (`copa` vacío en las 159), así que todo lo que sigue cuenta igual sin copa. Cada lección se clasificó por lo que dice su prosa, no por el veredicto del lado (97 aciertos, 49 fallos y 13 parciales) ni por `modoFallo`. La clasificación está en `clasif_diagnostico-tactico.2.json`.

## 1. Conteo

| Clase | Lecciones (total = sin copa) | Copa | Partidos distintos |
|---|---|---|---|
| regla_sostuvo | 87 | 0 | 36 |
| mal_aplicada | 46 | 0 | 29 |
| regla_fallo | 17 | 0 | 13 |
| insumo | 4 | 0 | 4 |
| no_dice | 4 | 0 | 4 |
| imprevisto | 1 | 0 | 1 |
| otro_skill | 0 | 0 | 0 |
| **Total** | **159** | **0** | 38 |

Hay 2,7 mal aplicadas por cada regla que falló (46 contra 17); en la ventana del 17 al 23/11 eran 1,8. Lo que falla sigue siendo sobre todo el M5, y lo que se repite es incumplir reglas que ya están escritas.

**Por regla normalizada × clase** (familias agrupadas):

| Regla | Sostuvo | Mal apl. | Falló | Otras |
|---|---|---|---|---|
| M5 · veredicto contra lo concedido (y conversión o penales aparte) | 28 | 1 (la referencia no viaja) | 14 | — |
| M2 · que el foco ceda no es señal en contra | — | 2 | — | — |
| M2 · banco ofensivo (todas las ramas, por rol, sin minuto) | 10 | 4 | — | 1 no_dice |
| M2 · viasGol renglón 6 (lado débil y segunda línea) | 4 | 7 | — | — |
| M2 · otras vías por renglón, intérprete y quinta línea | 6 | — | 1 | — |
| M3 · rearme de la línea o del contenedor, quién queda atrás | — | 8 | — | 2 no_dice |
| M2 · pelota parada, materia del cruce por rama | 2 | 5 | — | — |
| M2 · lista de penales | 2 | 2 | 2 | — |
| M2 · cuánto concede mientras espera (v1.10) | 1 | 3 | — | — |
| M2 · posesión: perfil en la condición de hoy o con el DT nuevo | — | 3 | — | — |
| M2 · veredicto con condición, línea menos favorable, rama sin vía, vía persiguiendo | 4 | 4 | — | — |
| M2 · duelos por carril y mismatch con su vuelta | 4 | 1 | — | — |
| M2 · vía de expulsión | 2 | — | — | 1 insumo, 1 imprevisto |
| M2 · ramas por número | 2 | — | — | — |
| M1 o rehacer · copiar la hoja o el grid (sistema, roles, variantes, matriz) | — | 4 | — | — |
| Dos capas, once tardío, clase sobre un dibujo corregido | — | — | — | 3 insumo |
| Checklist · pregunta 6, vida útil, «mide sostener» | 9 | 1 | — | 1 no_dice |
| MECANISMO-ABIERTO (con y sin mecánica, reserva) | 9 | — | — | — |
| M4 · autopsia, sin fuente | 3 | — | — | — |

## 2. Lo nuevo de la v1.10: ¿se cumplió? ¿funcionó?

- **Renglón 6: «figurar en otro renglón no saca a nadie de este».** Se cumplió en Independiente Petrolero (1645551:a:5: el lateral escrito como llegada asistió el 1-0). Se incumplió en dos partidos, y uno repite el caso que dio origen a la regla: **Kostić** volvió a figurar solo como centrador y lanzador, y marcó el 1-0 (PSV–GAE, 1552240:a:4). El otro es Limache (1505573:b:3: el interior que marcó no aparecía como llegada). La regla funciona donde se aplica, pero escribirla no cambió la conducta. Ver §3: es el patrón más repetido del tramo.
- **«Dice cuánto concede mientras espera».** Una sola vez se escribió bien: Cambuur (1552234:a:3) escribió como costo la transición rival y fue exactamente lo que concedió. En tres partidos se escribió mal o no se escribió: ABB (1645550:a:3, «volumen bajo», y el rival remató 19), Coquimbo (1505573:a:5, «solo tiene la contra», y concedió 13 remates) y Atlético (1570466:b:3, «concede poco», escrito con la pareja de los casos y no con el doble pivote rotado de hoy). En los tres **el lado acertó y el FAVORABLE se sostuvo por volumen**: lo que falla es la lectura del costo, no la etiqueta. Se clasificaron `mal_aplicada`, porque la regla pide la dirección y la razón la dio al revés. Va al patrón de abajo: el obligado que sigue atacando concede volumen.
- **Pregunta 5 con el DT de hoy.** Ninguna lección la pone a prueba.
- **Rearme del contenedor (M3).** Las dos lecciones confirman la vía: Racing Montevideo (1651250:a:2) sacó al contenedor y al central aéreo al 83'-84' y recibió el 2-2 de cabeza en el 90+7; Kasımpaşa (1584482:b) llevaba a Demirbay como seguro cuando ya había salido al 61', y recibió dos goles tras el rearme. En los dos casos el M3 **dio como seguro a quien después salió**: regla correcta, aplicada mal.
- **Candidatos del bloque.** Hay un apoyo débil a «el seguro "sin" impide un FAVORABLE persiguiendo» (Tomayapo 1645550:b:3: NEUTRO con el seguro «sin», 1,21 contra 2,24). No hay casos nuevos de «el segundo de la lista recibe la falta» ni de «manda la condición del propio parte». Lo de Colo Colo (1505572:a: pateó el lateral que provocó la mano, fuera de la lista) no es de ese candidato.

## 3. Patrones con material (≥ 3 partidos)

### Para el texto del skill

1. **M5: el NEUTRO y el FAVORABLE de más (14 `regla_fallo`, 13 partidos).** Siete NEUTRO que el volumen resolvió: Rizespor 1584482:a:2, Tomayapo 1645550:b:3, Cali 1651151:a:2, Bucaramanga 1651151:b:2, La Serena 1505572:b:5, Excelsior 1552236:a:2 e Ipswich 1557482:a:2. Seis FAVORABLE de más: Kasımpaşa 1584482:b:2, PSV 1552240:a:3, Lille 1552832:b, Brentford 1557484:b:2, Charleroi 1558691:a y Betis 1570463:a:2. Hay un DESFAVORABLE de más, GAE 1552240:b:3. Mismo cuadro que el 24/11: el cierre aplica bien la vara y lo que falla es la apertura, que depende de un número (§4).
2. **Renglón 6: la llegada que no está en la lista (7 `mal_aplicada`, 7 partidos).** El que marcó o asistió no estaba como llegada: el reconvertido (Nacional 1575551:b:3 y Cali 1651151:a, este en el córner), el **pivote o volante que se suma** (Vila Nova 1650250:a:3 en la transición, Strasbourg 1552831:b:3 con el pivote del seguro, Villa 1557482:b:4 en la segunda jugada del córner), el interior (Limache 1505573:b:3) y el lateral (PSV 1552240:a:4). El texto ya lo cubre: l. 97 (2), l. 128 y la v1.10. La aclaración que falta, si se quiere una, es que **el pivote del seguro y el reconvertido también llegan**, en juego abierto y en la pelota parada. Lo demás va a la app.
3. **M3: el rearme escrito mal o sin escribir (8 `mal_aplicada`, 8 partidos).** Toma tres formas. (a) No se escribió: Parma 1550210:b:2 y Mechelen 1558690:b:3. (b) Se escribió como riesgo de pelota parada y pagó en juego abierto o por el carril: Colo Colo 1505572:a:2 (dos laterales cambiados y un volante de lateral) y Sparta 1552234:b. (c) Se dio como seguro a quien el DT sacó: Kasımpaşa 1584482:b, Racing Montevideo 1651250:a:2, Angers 1552828:a:6 (salió el central, no el volante) y Lommel 1558693:a:2 (sacó a los tres, sin costo). La (b) pide aclarar que **el costo del rearme es la vía del rival en ese tramo por cualquier vía, y la pelota parada inmediata es una más, no la única**. La (c) es dato (§3, app). En contra, sin restar: Frosinone 1550210:a:4 y Excelsior 1552236:a:4 rearmaron sin conceder.
4. **Cuánto concede mientras espera (3 partidos, §2).** Si se toca el texto: un rival obligado o que sigue atacando concede volumen aunque «solo tenga la contra», y el costo se escribe con la pareja que juega hoy.

### Para la app

1. **Cruzar el renglón 6 con el grid.** Aviso si un titular de banda o de segunda línea (lateral, carrilero, interior, pivote, reconvertido) no figura como llegada en el renglón 6. Son los 7 partidos del patrón 2, y la v1.10 sola no lo cortó (otra vez Kostić).
2. **La materia de la pelota parada sale del promedio propio (5 lecciones, 4 partidos).** Genoa 1550211:b:3 y Troyes 1552834:b:5 no la releyeron en la rama persiguiendo (7 córners cada uno con poca pelota). Excelsior y Telstar 1552236:a:3/b:2 usaron el promedio propio (sacaron 12 y 4). Lommel 1558693:a:5 la dejó «condicional, sin el número» y sacó 11. Sigue pendiente de la app traer **los córners concedidos por el rival en su condición** a los insumos.
3. **Posesión con un perfil que no es perfil (3 partidos).** Alanyaspor 1584475:a:5 (n=1, «de visita cede»), Excelsior 1552236:a (el 37 % propio de todas las sedes, y de local tuvo 53 %) y Charleroi 1558691:a:2 (el DT anterior del rival, cuando el parte sabía que el interino no tenía partidos). La referencia por condición, con sede, DT y `n`, sigue pendiente.
4. **No se copia la hoja ni el grid (4 partidos).** Olimpia 1632072:b leyó los roles por el orden de la lista. Liverpool M. 1651250:a:5 leyó una sola variante sin grid. GAE 1552240:b:2 tenía el once con grid capturado a las 17:18, depositó a las 17:25 y siguió con el dibujo viejo. PSG 1552835:a:5 rehízo y la matriz siguió con dos titulares como banco. Hace falta un aviso del recibo cuando el once con grid es anterior al depósito y el `sistema` o `m2.piezas` no coinciden.
5. **Quién queda atrás tras los cambios (4 partidos del patrón 3c).** Sigue pendiente el **minuto y la pieza que el DT de hoy suele cambiar primero**: sin ese dato el M3 adivina.

## 4. Candidatos a medir y casos sueltos

**A medir (números, sin backtest no entran):**
- **Banda de «parejo» del M5**: los 14 `regla_fallo` de §3.1 se suman a los 50 del 24/11. El plan de DTP_v1.10 §6 (Δ de xG por lado, lecturas a–d) sigue sin correrse.
- **Vida útil 55-65 del improvisado como techo**: Zulte 1558693:a:4 sostuvo el 0-1 desde el 48' (con 5 atajadas, sobre una clase mal armada por la formación corregida) y Vila Nova 1650250:b:3 («estructural no probado») sostuvo los 90'. Nada nuevo para el número.

**Casos sueltos (< 3 partidos) que vale la pena seguir:**
- **Error en la salida: el rol entero (centrales y arquero), no la pieza** (Alavés–Real Madrid 1570470:b:2; con Newcastle–Arsenal 1557475 del 24/11 ya son 2 partidos). Uno más y sube.
- **El duelo de carril se ata al carril y al atacante, no al lateral que arranca** (Betis 1570463:a:3; Athletic 1570469:b:2, con el grid corregido). Son 2.
- **Ceder no es señal en contra** (Orense 1639839:b:2, La Louvière 1558697:b): 2 incumplimientos de la v1.8.
- **Banco con minuto fijo en el M3** («desde el 65'»: Nacional 1632070:a:4 e Independiente Petrolero 1645551:a:4): 2 incumplimientos. El M3 y la matriz no deberían atar el banco a un minuto.
- Penales: dos 9 en el banco con base corta, y pateó el no nombrado (Lorient 1552835:b); el lateral que provoca la mano (Colo Colo 1505572:a); «ninguno en el once» (Coquimbo 1505573:a, incumple «nunca vacía»); el 9 del día sin el habitual (Olimpia 1632072:b:2).
- Lommel (11 córners teniendo la pelota contra un bloque que cede de visita) contra la l. 111 («condicional también para el que tiene la pelota contra un bloque que cierra», Luxemburgo): **ceder no es cerrar**. Es 1 caso, a vigilar.
- El 9 que vuelve de una suspensión falta en el banco (La Serena 1505572:b:3). Hay que revisar si `bancoProbable` lo incluye.
- Una referencia «sin vía persiguiendo» sacada de un solo antecedente (Málaga 1570469:a:2: 3 goles y 2,04 de xG).

## 5. Incidencias de la app

- **Cuarentena por el DT (1651250, 6 lecciones).** «DT del parte distinto del que dirigió»: el lado a lleva en el parte a Chambian y el banco dice J. Fossati, y el lado b, al revés. Parece un **DT cruzado entre los lados** en el parte o en la ficha, no un cambio real de DT. Las lecciones no dependen del DT y se clasificaron igual. Hay que revisar si el cruce viene del parte o del cálculo del banco (`identidad`/`dt`).
- **Once o formación corregidos por la API después del pitazo (4 partidos, `insumo`).** Rubio Ñu 1632070:b:2, Real Oruro 1645551:b:6 (la roja fue de un defensor del once tardío), Zulte 1558693:a:4 (la clase se armó sobre una línea de cinco que no existía) y La Louvière 1558697:b:3. Las lecciones lo leen bien, como apertura caída.
- **Jev.** `modoFallo` aparece en 8 de 159 lecciones, siempre en la primera de cada lado. En Manta 1639840:b marca «imprevisto», pero la prosa dice que la vía de expulsión estaba declarada y se cumplió. Jev sigue sin servir para esta revisión.
- No hay lecciones de partes sin DTP ni con homónimos.
