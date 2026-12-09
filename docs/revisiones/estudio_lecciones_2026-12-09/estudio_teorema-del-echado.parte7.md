# TDE v0.1.28: lecciones pendientes, tramo 7 (partidos del 05 al 08/12/2026)

Este tramo tiene 131 lecciones de 34 partidos: 96 lecciones del 05/12, 13 del 06/12 y 22 del 08/12. Ninguna es de copa nacional ni está en cuarentena; las del 08/12 son de copas europeas de clubes. Las clasifiqué leyendo la prosa entera, sin mirar el veredicto del lado ni `modoFallo`. Todas se escribieron con la v0.1.28, que subió el 24/11. La clasificación de cada lección está en `clasif_teorema-del-echado.7.json`.

## Conteo

| clase | total | sin copa | copa |
|---|---:|---:|---:|
| regla_sostuvo | 105 (80 %) | 105 | 0 |
| mal_aplicada | 19 | 19 | 0 |
| regla_fallo | 4 | 4 | 0 |
| no_dice | 3 | 3 | 0 |
| insumo · imprevisto · otro_skill | 0 | 0 | 0 |

**Por regla y clase:**

| regla | n | sostuvo | mal aplicada | falló | no dice |
|---|---:|---:|---:|---:|---:|
| 61 (salidas, otra vía, doble golpe) | 25 | 25 | – | – | – |
| 44 (b) (tipología de ventaja, antecedente, rama contra DTP) | 21 | 14 | 6 | 1 | – |
| 66 (vía del empate renglón por renglón, banco, ventaja) | 20 | 18 | 2 | – | – |
| 65 (desenlace, hecho, candidato, porOtraVia) | 14 | 8 | 6 | – | – |
| 63 (relevo de la pieza) | 13 | 11 | 2 | – | – |
| 16 (superioridad, roja propia, lesión) | 9 | 7 | 1 | 1 | – |
| 44 (f) siIguala | 5 | 4 | – | 1 | – |
| 44 (a) siLeEmpatan | 3 | 3 | – | – | – |
| S1 | 3 | 2 | 1 | – | – |
| 65/66 (banco en todas las ramas) | 2 | 1 | – | 1 | – |
| 20, 50, 43, 64/24 | 8 | 7 | – | – | 1 |
| 14, 18, 23, 24, 56, 62, 17, bloque F | 8 | 5 | 1 | – | 2 |

**El veredicto no mide la regla.** De las 56 lecciones de lados con fallo o parcial, 38 dicen que la regla se sostuvo. Además, 7 de las 19 `mal_aplicada` son de lados que acertaron.

## Lo nuevo de la v0.1.28: ¿se cumplió? ¿funcionó?

- **66: la vía del empate se copia renglón por renglón.** Se cumplió y funcionó. En unos 15 partidos la copia nombró al autor del empate o del descuento:
  - Rayo 1570480:a:2, Mainz 1575240:b:4, Gladbach 1575241:b:2 y Porto 1575561:b;
  - Alanyaspor 1584484:b:4, Başakşehir 1584485:a, Nacional Asunción 1632074:b, IdV 1639814:b y Universitario 1651629:a;
  - Deportivo Cali 1653636:a, Galatasaray 1635608:b, Napoli 1635699:a y Viking 1635744:a:2.

  Muchas veces fue el banco de la hoja, que ahora es un renglón más. El desenlace lo siguieron poniendo `ventajaPorFuerza` y `ventajaPorMinuto`, y se cumplieron. Hay 1 `mal_aplicada`: AEK 1635608:a:2 copió los renglones sin uno de sus intérpretes, Torreira, que marcó. El riesgo que la propuesta anotaba (que la lista sea irrefutable) no apareció como problema, porque las lecciones usan la copia para nombrar la vía y no para cobrar.
- **63: el relevo de la pieza.** Se cumplió en 11 de 13 lecciones. El cierre leyó el seguro como mantenido cuando entró uno del rol y como roto cuando no:
  - mantenido: Racing 1570479:a:3, Villarreal 1570482:a:3, Leipzig 1575240:a:3, Benfica 1575559:b:2, Alanyaspor 1584484:b:5, Bucaramanga y Millonarios 1653635;
  - roto: Real Sociedad 1570482:b:2, Nacional 1575559:a y City 1635626:b:2.

  Hay 2 `mal_aplicada`, que son incumplimientos de la regla nueva:
  - Union Berlin 1575245:a escribió el relevo «del banco de la hoja» sin nombre;
  - Amed 1584484:a:3 nombró la pieza sin amarillas ni relevo.

  Un matiz que conviene seguir: en AEK 1635608:a el relevo del rol se hizo y la rama concedió dos veces con cuatro atacantes en cancha. Es un caso suelto.
- **50: RELEVANCIA BAJA dice «lean las ramas».** Se sostuvo 2 de 2: Forest–Brighton 1557505:a:2 y Aucas–U. Católica 1639812:a:4, los dos 0-0 al 90. La aclaración evitó cobrarlo como fallo.
- **44 (b) sin C3 en el texto (D3, la decisión fue la app):** ninguna lección usó C3 como motivo. Los motivos malos de esta semana son otros (ver abajo).

## Patrones con material (≥ 3 partidos)

### Para la app

**A. El hecho del desenlace estaba escrito y la rama se quedó en `abierto` (65; 6 `mal_aplicada` en 6 partidos).**
- **Casos:** Mainz 1575240:b:5, Amed 1584484:a:2, 2 de Mayo 1632074:a, LDU 1639814:a, Manta 1639843:a:4 y Villarreal 1635749:a:2.
- **Qué pasó:** en cinco, la rama nombraba el banco ofensivo propio con el gol en contra antes del 75' y cambios por hacer. En Amed era el volumen previsto por el motor. En los seis se observó `rescata`.
- **El contraste:** City 1635626:b escribió `rescata` condicionado al banco y se cumplió.
- **La regla está clara:** es el punto «el banco ofensivo como hecho» de la 65. Que suba la clase no cambia ninguna métrica, porque `abierto` no se cobra, pero se pierde la lectura que pide la síntesis.
- **Propuesta:** un aviso en el recibo, `DESENLACE-CON-HECHO`, cuando la rama que persigue nombra el banco propio con cambios por hacer y deja `abierto`. Volver a escribirlo en el texto no movió esto la semana pasada.

**B. La rama y el M3 del DTP del mismo equipo se contradicen y la nota no dice cuál manda (44 (b) v0.1.26; 3 `mal_aplicada` en 3 partidos).**
- Augsburg 1575244:a:2.
- Real Tomayapo 1652888:b:2: ganó el plan del M3, con un defensor al 72'.
- Barcelona 1635626:a: el M3 cerraba con ventaja, entró Bernal al 70' y concedió al 73'.

En los tres pasó lo que decía el M3, que es lo que la regla manda cuando la nota calla. **Propuesta:** el recibo puede detectar `siMarcaPrimero` «sigue atacando» contra un M3 que dice «si va arriba, defensor más o cierra» y pedir la línea de cuál manda.

**C. La amenaza por tramo no se puede comprobar (44 (b) y 16; 3 partidos).**
- Augsburg 1575244:a:2.
- Real Tomayapo 1652888:b:2.
- U. Católica 1639812:b:3: «no administra» con uno más se juzgó por los cambios.

La regla pide la amenaza (remates y llegadas), y el veredicto solo tiene totales del partido. **Para la app:** remates por tramo de 15' en la ficha del veredicto, si la API los da. Si no, que el cierre lo declare como `sin dato`.

**D. La vía del gol sin crónica queda en la vía escrita (61; 8 o más partidos).**
- **Casos:** Racing 1570479, Rayo/Levante 1570480, Villarreal 1570482, Nacional 1575559, Toluca 1653455, AEK 1635608, City 1635626 y Villarreal–Sabah 1635749:a:4.
- **El fallo del cobro:** en Manta 1639843:a:3 la vía tenía fuente (un rebote no despejado, así que `otra_via`) y la app lo cobra igual como «concedió». Es el pendiente de la app de la 61 (v0.1.25): un campo de vía por gol en el cierre.

### Para el texto del skill

**E. El antecedente que no coincide sigue sosteniendo la tipología de ventaja (44 (b); 3 `mal_aplicada` en 3 partidos).**

| equipo | fixtureId | por qué no valía el antecedente |
|---|---|---|
| HSV | 1575245:b | de otra sede y con otro medio, ya reservado en el propio parte |
| Mushuc Runa | 1639843:b:4 | una ventaja de dos al descanso, con otra línea |
| Carabobo | 1653792:b:2 | un 0-0 para cuidar un 1-0, sostenido por el arquero |

A favor de la regla: Gladbach 1575241:b:3 lo dice bien para el futuro. Es la tercera semana con este incumplimiento, y la regla de las cinco coincidencias ya está escrita. **Nada nuevo en el texto.** Sirve el `motivoTipologia` de lista cerrada que ya se pidió para la app (A5 de la v0.1.28), con el `fixtureId` del antecedente para que el recibo muestre marcador, sede, atajadas y xG en contra.

**F. La copia de vías y de banco se pide también fuera de la rama de ventaja (66 y 44 (f); 3 partidos: 1 `mal_aplicada` y 2 `regla_fallo`).**
- Gladbach 1575241:b (`mal_aplicada`): el banco rival no estaba nombrado en `siLeEmpatan`, y la regla ya lo pide.
- Huancayo 1651629:b (`regla_fallo`): `siIguala` nombró solo el banco de la U, y el 2-1 fue de dos titulares.
- HSV 1575245:b:2 (`regla_fallo`): `siLeEmpatan` buscaba el gol y no nombró el banco propio, que fue el que lo rompió.

A favor: Sabah 1635749:b (`siIguala` con Mikautadze) y Mushuc 1639843:b:5 (`siLeEmpatan` con el banco rival). La v0.1.28 decidió no extender la copia renglón por renglón a `siLeEmpatan` y `siIguala` porque no había lecciones que la pidieran. Ahora hay una para los titulares de `siIguala` y una para el banco propio. **Aclaración posible, sin número:** «en `siIguala` y `siLeEmpatan` la línea del rival se copia como en la de ventaja». Con 2 casos se deja a seguir. Solo entra si se repite.

### Lo que se sostiene entero

- **La 61:** 25 de 25, con las cuatro salidas bien usadas y `otra_via` por penal, autogol, pelota parada o error del arquero.
- **El `abierto` de la 65 cuando no había hecho:** 8 de 8.
- **La superioridad «no administra»:** 4 de 4 (Arouca, Mushuc, Deportivo Cali y U. Católica).
- **El defecto «sigue atacando» del favorito o el obligado:** unas 12 lecciones, todas sostenidas, comprobadas por la amenaza y no por la pelota (Viking 1635744:a, con el 42 %).
- **La ventaja temprana juega la línea del empate (66):** se cumplió en Racing, Freiburg, Braga, Universitario, Napoli y Villarreal.

## Candidatos a medir (sin tocar números)

- **El defecto por quien persigue (65):** 4 a favor y 0 en contra.
  - El no favorito persigue y se rompe: Celta 1570476, Levante 1570480 y Real Sociedad 1570482.
  - El favorito persigue y rescata: Amed 1584484.
  - Otros que se rompieron sin citarlo: Nacional 1575559, Toluca 1653455 y Feyenoord 1635744.

  Sigue la condición de la 65: `μ_partido`, n ≥ 30 por lado.
- **El doble golpe (61):** Coventry 1557503 (2'), Manta 1639843 (4') y Sabah 1635749 (2'). Junto con los 4 del 24/11 ya son 7 partidos. Es urgente medirlo con los minutos de los tramos.
- **Roja propia ganando:**
  - sostuvieron Braga 1575555 (61') y Villarreal 1635749 (87');
  - concedió Manta 1639843 (83', con el banco fresco del rival).

  Sigue contradictorio. Lo de Manta también es plantilla incompleta (`mal_aplicada`).
- **La banda 5-7 del IE sin gol en la ventana:** Forest 1557505 y Deportivo 1570479:b:3. Es la disciplina 20 confirmada y no pide cambio.
- **`F2` = 1 sin echada:** U. de Vinto 1652889 (sin nada que proteger) y Villarreal 1635749:a:4 (triple cambio ofensivo en la ventana). Con Real Potosí y La Guaira del 24/11 son 4. Candidato: ECHADA-FIS por `F2` describe piernas, no conducta.

## Casos sueltos que merecen seguirse

- **Inferioridad por lesión sin cambios** (Porto 1575561:b:2, `regla_fallo`): la 16 dice «primero la cuenta de jugadores» solo con la roja.
- **La tipología cambia con ventaja de dos** (Porto 1575561:b:3, `regla_fallo`): pasó de «en su plan» a un 5-4-1 de repliegue y concedió el 2-2.
- **El relevo por rol:** que salga de la lista entera y no de dos nombres (Bucaramanga 1653635:a:3).
- **`S1` incluye al volante de banda que va al choque** (Oriente/Real Oruro 1652888:a:2). Con once rotado, recalcular `S1` sobre el once oficial (Manta 1639843:a:2, `mal_aplicada`).
- **La 18:** solo 1 `mal_aplicada` esta semana (Bucaramanga 1653635:a:2), contra 6 el 24/11. Puede ser que pocas lecciones la citen; no lo tomaría como mejora.
- **El rehacer:**
  - la premisa «línea de cinco improvisada» cayó con el 4-4-2 de la hoja (Deportivo 1570479:b:3);
  - la pieza del seguro nombrada arrancó en el banco (Deportivo Cali 1653636:a:2).

  Es el patrón J del 24/11, ahora con 2 casos.

## Incidencias de la app

1. **Jev volvió a etiquetar, pero poco y mal dirigido.** De 15 lados de orden 1 con fallo o parcial, 7 tienen `lectura` y 8 tienen null (3 fallo y 3 parcial del 05/12; 2 fallo del 08/12). De las 7 `lectura`, 5 son lecciones donde la regla se sostuvo (Coventry, Freiburg, Hoffenheim, Başakşehir y Ameliano). Las 116 lecciones de orden ≥ 2 tienen null, que es lo esperado.
2. **La vía del gol con fuente no cambia la salida calculada** (Manta 1639843:a:3). Sigue pendiente el campo de vía por gol (61, v0.1.25).
3. **No hay stats por tramo** para comprobar la amenaza (patrón C).
4. **Sin señales de identidad, homónimo, lección sin parte ni insumo roto** en este tramo. No hay claves duplicadas: son 131 claves únicas.
