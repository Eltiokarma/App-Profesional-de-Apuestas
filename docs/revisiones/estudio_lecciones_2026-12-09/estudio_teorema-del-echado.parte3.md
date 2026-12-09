# TDE v0.1.28 · tramo 3: 153 lecciones de 45 partidos (28 y 29/11/2026)

Insumo: `chunks/teorema-del-echado.3.json`, con 21 lecciones del 28/11 (Bolivia, Libertadores, Colombia, Liga Profesional) y 132 del 29/11 (Brasil, Chile, Serie A, Eredivisie, Ligue 1, Premier, Bélgica, LaLiga). **Ninguna es de copa nacional**: la final de la Libertadores (Palmeiras–Estudiantes) no es copa nacional y cuenta. Tres lecciones (ADO–Utrecht, 1552235) están en cuarentena porque el DT del parte no fue el que dirigió. Se clasificaron igual y se marcan abajo.
Cada lección se clasificó por su prosa, sin mirar el veredicto ni `modoFallo`. La clasificación por lección está en `clasif_teorema-del-echado.3.json`.

## Conteo

| clase | total | sin copa | copa |
|---|---:|---:|---:|
| regla_sostuvo | 119 (78 %) | 119 | 0 |
| mal_aplicada | 22 | 22 | 0 |
| no_dice | 6 | 6 | 0 |
| regla_fallo | 4 | 4 | 0 |
| otro_skill | 1 (DTP) | 1 | 0 |
| imprevisto | 1 | 1 | 0 |
| insumo | 0 | 0 | 0 |

| regla normalizada | n | partidos | sostuvo | mal apl. | falló | otras |
|---|---:|---:|---:|---:|---:|---|
| 61 · salidas y régimen de la rama que persigue | 29 | 27 | 29 | – | – | – |
| 63 · pieza del seguro y su relevo (v0.1.28) | 21 | 18 | 18 | 2 | 1 | – |
| 44 (b) · tipología de la rama de ventaja | 19 | 19 | 14 | 1 | 2 | 2 no_dice |
| 66 · vía del empate copiada del DTP rival (v0.1.28) | 16 | 16 | 13 | 2 | – | 1 otro_skill |
| 65 · desenlace y el hecho | 12 | 11 | 5 | 7 | – | – |
| 16 · expulsión | 11 | 6 | 9 | 1 | – | 1 no_dice |
| 66 · banco del rival en todas las ramas | 7 | 6 | 3 | 4 | – | – |
| 66 · referencias de minuto y fuerza, ventaja temprana | 7 | 6 | 7 | – | – | – |
| 44 (f) · siIguala | 6 | 6 | 5 | 1 | – | – |
| S1 · la línea entera del choque | 5 | 4 | 1 | 3 | – | 1 imprevisto |
| 50 · RELEVANCIA BAJA (v0.1.28) | 5 | 5 | 4 | – | – | 1 no_dice |
| 43 · dual / 24 · ventana y rama / 23 · añadido / 3 · roto | 9 | 9 | 8 | – | – | 1 no_dice |
| 18 · SOB1 condicionado | 2 | 2 | 1 | 1 | – | – |
| 20 · falsador del IE · 44 (a) · candidatos 65 y doble golpe | 4 | 4 | 2 | – | 1 | 1 no_dice |

Contra el 24/11 (v0.1.27, 75 % sostuvo) la proporción sube a 78 %. Lo que más se repite sigue siendo **no cumplir una regla ya escrita**: hay 22 lecciones `mal_aplicada` por 4 `regla_fallo`. De esas 22, 14 se concentran en tres puntos: el hecho de la 65, el banco rival en todas las ramas y la línea de S1.

## Lo nuevo de la v0.1.28: ¿se cumplió? ¿funcionó?

**La vía del empate copiada del DTP rival, renglón por renglón (66). Se cumplió y funciona.** Hay 16 lecciones. En 13 la nota copió los renglones y el cierre pudo decir por cuál llegó el empate:
- Real Potosí, `1645552:b`: el centro de Araújo y Calero;
- Coritiba–Flamengo, `1492474:b:3`;
- Audax, `1505571:b:4`;
- O'Higgins, `1505575:b`: dos ventajas perdidas por renglones copiados;
- Ajax, `1552237:b:2`: el renglón 4, error en la salida;
- City, `1557477:b`: el aéreo de titulares y el córner del banco;
- Bournemouth, `1557481:b:3`;
- Union SG, `1558694:a:2`;
- STVV, `1558696:a`;
- Villarreal, `1570464:b`: titulares en juego abierto;
- Sevilla, `1570471:b:4`;
- Osasuna, `1570472:b`: el banco de la hoja, no Sadiq ni la pelota parada;
- Independiente, `1651632:b:4`.

La lectura que pedía la propuesta («para que el cierre diga por cuál renglón llegó») se da casi siempre. El riesgo declarado sigue en pie: una lista larga contiene la vía que pasó, así que esto no se lee como acierto.

Hubo dos incumplimientos:
- Utrecht `1552235:b`, en cuarentena: solo «pelota parada», y los tres goles salieron de renglones del DTP rival;
- Lyon `1552833:a`: copió nueve renglones y salteó el 4, por donde llegó el empate.

Un caso es de otro skill: La Calera `1505578:a:5`. El empate fue del lateral que llega, y ningún renglón del DTP rival lo tenía. Es lo que la propuesta llamaba «la falla sería del DTP».

**El relevo de la pieza del seguro (63). Se cumplió y funciona.** Hay 21 lecciones en 18 partidos.

Con relevo del rol nombrado y cumplido, no concedió en 8 lecciones:
- Corinthians `1492473:a`, Inter `1492476:a:2`, Como `1550209:a:2`, NEC `1552239:a:2`;
- Bournemouth `1557481:b:2`, Tottenham `1557486:b:2`, Genk `1558696:b:2`, Palmeiras `1647178:a:3`.

Genk es un caso aparte: entró otro del rol, no el relevo nombrado, y la regla del rol lo leyó bien.

Con seguro roto por rol, concedieron:
- Atlético-MG `1492470:a`: Castaño por un volante que llega, contra al 80';
- Juventus `1550209:b:2`;
- Real Sociedad `1570471:a:3`: Soler por un mediapunta, goles al 84' y en el 90+6.

Con el seguro roto no lo castigaron en Feyenoord `1552237:a`, La Calera `1505578:a:4`, Valencia `1570472:a:3` y Bragantino `1492476:b:2`.

La pieza que ya había salido cuando se abrió la rama se leyó bien (Fortuna `1552241:a:2`), y también las amarillas del doble pivote (Villarreal `1570464:b:2`).

Hay un `regla_fallo`: Palace `1557479:a:3`. El seguro siguió en su rol (Lerma por Timber) y concedió por dentro, con una combinación frontal, después de un triple cambio ofensivo. El seguro describe la transición, no toda la concesión del equipo volcado. Es un caso solo.

Hay dos `mal_aplicada` por no nombrar la pieza: Bragantino `1492476:b:2` y Huachipato `1505577:b:2`. En Huachipato hay además una reserva de insumo, porque la API corrigió tarde la posición.

**RELEVANCIA BAJA lee por ramas (50). Se cumplió.** Hay 5 lecciones:
- Mirassol `1492477:a:2`, Concepción `1505574:a:2` y Standard `1558695:a:2`: el primer gol ordenó el partido;
- Millonarios–América `1651152:b:3` terminó 0-0 y lo ordenaron las rojas;
- Sassuolo–Napoli `1550213:b:4` terminó 0-0 sin abrir ninguna rama (`no_dice`).

Dos de cinco llegaron 0-0 al final. Es material para C8, la premisa, no para el texto.

**El D3 (`C3` no elige la tipología) no entró al texto.** En este tramo ninguna lección lo pone a prueba.

## Patrones con material (≥ 3 partidos)

### Para la app

1. **El banco rival no llega a `siIguala` ni a `siLeEmpatan` (4 partidos, 4 `mal_aplicada`).** Casos:
   - Villarroel `1645552:a:2`: el 2-3 fue de S. Plaza, con el equipo en siIguala;
   - La Calera–UdeC `1505578:b:3`: siIguala solo con su propio banco;
   - Fulham `1557481:a`: lo mismo;
   - U. Católica `1505577:a:2`: copió una selección, faltó Altez y Altez asistió.

   La regla ya lo dice desde la v0.1.25 y no se cumple. Que el depósito rellene `bancoProbable` del rival en cada rama donde puede entrar, o que el recibo avise si siIguala o siLeEmpatan no lo traen. Es el mismo camino que bajó los errores de banco el 17/11.
2. **S1 nombra candidatos y no la línea del choque (3 partidos).** Casos: Millonarios `1651152:a`, el 9 Contreras con 3 amarillas en F1; Audax `1505571:a:4`, el punta; Sunderland `1557486:a:2`, el lateral del duelo. El 24/11 eran 7 partidos y el texto no cambió la conducta. Sigue pendiente la A2: la línea del choque con sus amarillas, calculada desde el once y `f1/{id}`.
3. **«Sigue atacando» o «no administra» no se puede comprobar sin remates por tramo (4 partidos).** Casos: Audax `1505571:a`, Twente `1552239:b:2`, Marseille `1552829:b:4` y Anderlecht `1558689:b`. Las estadísticas son del partido entero. La regla pide comprobar la amenaza y el insumo no lo permite: hacen falta remates y remates en el área por tramo en el veredicto.
4. **El gol de error individual con fuente se cobra «concedió» (4 partidos).** Casos: Palace `1557479:a:2`, ADO `1552235:a:4`, Lyon `1552833:a` y Ajax `1552237:b:2`. El cierre lo corrige en la prosa, pero falta el campo de vía por gol que la 61 tiene «pendiente de la app».

### Para el texto del skill

5. **El hecho de la 65 estaba y se dejó «abierto» (7 partidos, 7 `mal_aplicada`).**

   Con el banco propio condicionado y cambios por hacer:
   - Bahia `1492471:b`;
   - Everton de Viña `1505575:a`;
   - Bournemouth `1557481:b`;
   - Valencia `1570472:a:2`: el hecho estaba escrito en la nota.

   Con el estado del bloque propio según el DTP o el grid:
   - Oriente `1645554:b`;
   - Grêmio `1492473:b`: línea de tres nueva.

   Con la racha usada como hecho: Guabirá `1645553:a`.

   **Cuidado con la retrospectiva.** Estas lecciones citan el hecho cuando el desenlace le dio la razón. En el mismo tramo, «abierto» fue lo correcto pese al banco escrito en Antwerp `1558689:a:2`, Vélez `1651632:a:5` y Arsenal `1557477:a`, donde el empate rápido lo dieron los titulares.

   La 65 dice «se_rompe y rescata se escriben solo con un hecho» (permite) y a la vez «el que está, se usa en todas las ramas» (obliga). Conviene aclarar si un hecho escrito **obliga** a salir de `abierto` o solo lo permite. Sin medir cuánto rescata «banco condicionado» contra «abierto», no se cambia ningún defecto (va a candidatos).
6. **«En su plan» para el no favorito (44 (b), 6 partidos).**
   - Se cumplió en Mirassol `1492477:a:3`, U. de Chile `1505574:b:4`, Newcastle `1557478:b`, Standard `1558695:a` y Sevilla `1570471:b:3`.
   - Falló en Hull `1557479:b:2`: la base ECHADA-VOL siguió llegando.
   - Se incumplió en Zwolle `1552242:a`, con «no administra» siendo no favorito.

   No hay patrón de falla: la regla se sostiene.

## Candidatos a medir y casos sueltos

- **C7, el defecto por quien persigue.** Tres casos más del no favorito que persigue y se rompe: Monza `1550207:b`, Deportivo `1570465:a`, que igualó y se rompió en el +15, y Brujas `1558695:b:2`. La lección de Brujas lo llama «contraejemplo» porque mira el elegido del 1X2, pero por `μ` (margen 0,23) no era favorito con margen. Con el criterio del candidato es un caso **a favor**. Es una advertencia de método: el veredicto mezcla 1X2 y `μ`.
- **Hecho del banco condicionado contra `abierto`** (punto 5): se mide con los tramos, separando el empate antes y después del 75'.
- **C9, el doble golpe:** STVV `1558696:a:2`, con el 1-2 a los 2' del empate.
- **Roja propia empatando antes del descanso:** dos casos más que concedieron dentro del régimen y fuera del +15, Juventus `1550209:b` y Sunderland `1557486:a`. Es referencia, no número nuevo.
- **Antecedente sostenido por el arquero:** Vinto `1645553:b` (6 atajadas) y Newcastle `1557478:b` (8). Son 2 partidos. Hay que anotarlos para que no sirvan luego como antecedente de «administra»; es el `fixtureId` del antecedente, pendiente desde la v0.1.25.
- **Casos sueltos de `regla_fallo`:**
  - Palmeiras `1647178:a:2`: final de partido único, donde la ventaja es el objetivo cumplido. ¿Es motivo nombrable para «en su plan»?
  - Liverpool `1557480:b:3`: el favorito empatado, con la Champions a 3 días, cambió pieza por pieza y no se expuso. Contradice que el calendario no sea motivo.
  - Palace, punto 63 de arriba.
- **Casos sueltos de `mal_aplicada`:**
  - Everton `1557480:a:2`: siIguala «sigue empujando» para el local de bloque ante el favorito. Conviene aclarar que «el local que necesita ganar» se lee por la tabla, no por la localía.
  - Nublense `1505576:a`: la línea «ganando» de siExpulsion.propia sin la vía propia.
  - Sassuolo `1550213:a:3`: la SOB1 sin condicionar a quién tiene la pelota. Es C1 de la v0.1.27, que esta semana tiene 1 caso.
- **IE alto sin echada:** Udinese `1550215:a:2`, con IE 7,01, suma a la sobreestimación ya declarada (disciplina 20).

## Incidencias de la app

1. **Cuarentena por DT:** las tres lecciones de ADO–Utrecht (`1552235`) tienen el parte con «Anthony Correia» y el banco con el interino «Mark Otten». La lección de la vía (`1552235:b`) es válida porque no depende del DT. Hay que verificar por qué el parte no tomó el cambio de DT: identidad o fuente del DT, según la regla «Lo que sale de la base».
2. **Grid corregido tarde:** Huachipato `1505577:b:2` (Torrejon, de pivote a delantero). Es insumo que el veredicto debería distinguir; es la incidencia 3.2 del 24/11.
3. **Vía por gol:** el cobro automático marca «concedió» en goles de error individual con fuente (punto 4 de arriba).
4. **Lección mal etiquetada contra el candidato:** Brujas `1558695:b:2`. El cierre tendría que leer `μ_partido`, no el 1X2, cuando cita C7.
5. **Jev:** no se usó. No se revisó `modoFallo`.
