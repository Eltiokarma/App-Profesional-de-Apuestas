# TDE v0.1.28 · tramo 4 (155 lecciones, 47 partidos, 29/11 al 01/12/2026)

Cada lección se leyó entera y se clasificó por su prosa, no por el veredicto del lado ni por `modoFallo`. Detalle por lección en `clasif_teorema-del-echado.4.json`. Copa nacional: 32 lecciones de 9 partidos (DFB Pokal y Copa del Rey), contadas aparte.

## 1. Conteo

| | total | sin copa | copa |
|---|---:|---:|---:|
| regla_sostuvo | 127 (82 %) | 104 | 23 |
| mal_aplicada | 15 | 9 | 6 |
| regla_fallo | 9 | 7 | 2 |
| no_dice | 2 | 1 | 1 |
| insumo | 1 | 1 | 0 |
| otro_skill | 1 (DTP) | 1 | 0 |
| imprevisto | 0 | 0 | 0 |
| **total** | **155** | **123** | **32** |

Por regla normalizada × clase (S sostuvo · M mal aplicada · F falló · N no dice · I insumo · O otro skill):

| regla | n | S | M | F | otras |
|---|---:|---:|---:|---:|---|
| 44 (b) tipología de la rama de ventaja | 25 | 22 | 1 | 2 | |
| 63 relevo de la pieza del seguro (v0.1.28) | 21 | 17 | 2 | 1 | I 1 |
| 61 salidas de la rama que persigue | 20 | 20 | | | |
| 66 vía del empate por renglón (v0.1.28) | 15 | 14 | 1 | | |
| 18 SOB1 necesidad, no régimen | 12 | 10 | 2 | | |
| 16 superioridad no administra | 6 | 5 | | 1 | |
| 44 (f) siIguala | 6 | 4 | 2 | | |
| 16 siExpulsion.propia | 5 | 4 | | 1 | |
| 65 desenlace y su hecho | 5 | 3 | 2 | | |
| 61 vía del gol en el cierre | 4 | 4 | | | |
| 65 banco ofensivo como hecho | 4 | 3 | 1 | | |
| 3/17/29 rama abandonada o no testeada | 4 | 4 | | | |
| 16 S1 línea del choque | 4 | 1 | 2 | | N 1 |
| 24 ventana del reloj separa la vía | 3 | 3 | | | |
| SOB1 0,5 en la rama que persigue | 3 | 1 | | 2 | |
| 44 cada rama en su campo / reasignación | 3 | 1 | 1 | 1 | |
| ventana +15 de rama o base | 2 | | | 1 | N 1 |
| 66 bancoProbable en la rama | 2 | 1 | 1 | | |
| 66 referencias de ventaja · 43 dual · 61 doble golpe | 2 c/u | 2 c/u | | | |
| 20 · 50 · 16 paridad · SOB2 al perseguir | 1 c/u | 1 c/u | | | |
| vida útil del bloque improvisado | 1 | | | | O 1 |

Contra el estudio del 24/11 (75 % sostuvo con la v0.1.27), este tramo sube a 82 %. La mal aplicada se concentra en copa (6 de 32 contra 9 de 123).

## 2. Lo nuevo de la v0.1.28

**66 · la vía del empate se copia del DTP rival renglón por renglón: se cumplió y sirve.** Se cita en 15 partidos y en 14 la nota copió las vías con intérprete. Gracias a eso, el cierre pudo decir por cuál renglón llegó el empate. Los casos más claros:

- Por titulares de la vía principal, justo el hueco que cerró la v0.1.28: AEK 1593366:a (Živković y Ndiaye, renglones 1 y 3), The Strongest 1645555:b (Viviani–Ramallo), Atlético Nacional 1651153:b (renglón 3), Galatasaray 1584476:b:2 (Vlahović, renglón 1), Darmstadt 1648353:b:2 (copa) y Betis 1651663:b:2 (copa, renglón 1).
- Por el banco o la pelota parada copiados: Freiburg 1575233:a, Casa Pia 1575548:a, Rosario Central 1651631:a (media distancia, renglón 7) y Elche 1651668:b:2 (copa).

Hubo un solo incumplimiento: Rayo 1651664:b (copa) se salteó el renglón 1, los centros de Cano, y por ahí llegó el empate. Nadie escribió «administra, así que no se lo empatan»: el desenlace lo puso la fuerza (Barracas 1651631:b:2, Trabzonspor 1584481:b:3).

**63 · el relevo de la pieza del seguro: se cumple y el cierre lo lee bien.** Va en 21 lecciones de 19 partidos.

- El relevo del rol sostuvo el seguro en Porto 1575549:a:2, OFI 1593371:a:2, Medellín 1651154:a:5, Coventry 1557491:a:2, Vinto 1645560:b, Cali 1651155:b:2, Casa Pia 1575548:a:4 y Fenerbahçe 1584479:a:4.
- El cambio fuera del rol rompió el seguro y lo pagó en Atromitos 1593368:a, Cruz Azul 1651508:a:2, Köln 1648356:b (copa) y Extremadura 1651663:a (copa).

Quedan cuatro matices:

- **Mal aplicada, 2 casos.** The Strongest 1645555:b:2 no nombró la pieza en `siLeEmpatan`. Bucaramanga 1651155:a:3 nombró como relevo a un atacante, con un pivote en la hoja.
- **Falla, 1 caso.** En Ipswich 1557491:b:3 entró un pivote por otro, pero en el mismo minuto salió un lateral por un 9, y el gol llegó a los 3 minutos. El cierre tiene que leer la línea entera del cambio, no solo la pieza.
- **El relevo ya gastado antes en otra línea.** PAOK 1593366:b:2 y Cagliari 1550208:a:2: la rama necesita un segundo relevo o escribir «sin relevo». Son 2 partidos.
- **El relevo de rol que comete los penales.** América 1651507:a: su riesgo de tarjeta o falta se nombra igual que el de la pieza. Es 1 caso.

**50 · RELEVANCIA BAJA dice «lean las ramas»: se cumplió en el único caso** (Beşiktaş 1584476:a:2). No alcanza para juzgar la premisa (C8).

## 3. Patrones con material (≥ 3 partidos)

### Para la app

1. **Eliminatorias: la rama no sabe qué significa cada marcador en la llave (5 partidos).** El marcador del partido no dice si el equipo necesita o protege. Lo dice el global y el desempate.
   - Atlas 1651506:a: el 2-0 empató el global y la rama «necesita otro» se leyó sobre un equipo que ya protegía.
   - Toluca 1651506:b: la rama del marcador que da vuelta la llave iba dentro de otra nota.
   - Monterrey 1651507:b: `SOB1` = 1 por la llave y no se expuso.
   - Universitario 1651628:b: con uno más en una ida donde el empate le servía, administró.
   - Europa 1651664:a y Cartagena 1651668:a:3 (copa): «sostiene el punto» por la prórroga.
   - Para la app: `tde/{id}` debería traer el estado de la llave (global de la ida y regla de desempate, de `backend/eliminatoria.py`). Con eso, la rama que cambia el global va en su campo.
   - Para el texto: aclarar que en una llave, la necesidad de cada rama se lee contra el global.
2. **El hecho del desenlace estaba y no se usó (3 partidos, 2 de copa).**
   - Estoril 1575550:b: el seguro «sin» del DTP.
   - Hertha 1648352:b:2: el DTP DESFAVORABLE persiguiendo.
   - Europa 1651664:a:3: el banco que entra antes del 75 con cambios por hacer.
   - Es el A4 de la v0.1.28, que sigue sin hacer.
3. **El rehacer no reescribe lo que la rama nombra del once.**
   - Cartagena 1651668:a:2 (copa): banco con titulares y sin los cuatro que entraron y provocaron tres penales y el córner del 3-3.
   - Mushuc Runa 1639841:a:2: la pieza del seguro arrancó en el banco con un once tardío.
   - Freiburg 1575233:a:3: el relevo nombrado no estaba en la hoja.
   - Es la familia del A3 de la v0.1.28: avisar con banco ausente o pieza fuera del once.

### Para el texto del skill

4. **Concedió sin que el gatillo del régimen se disparara (3 partidos).** La nota de la 18 condicionó bien la exposición, el gatillo no llegó y el equipo concedió igual, por superioridad del rival o porque el bloque ya se partía.
   - Eyüpspor 1584478:a: línea de cinco y primer cambio al 73'.
   - Erzurumspor 1584479:b: el 9 extra nunca entró.
   - Levante 1651659:b:2 (copa): «siguió espeso».

   Hoy la 61 cobra eso como «concedió», contra la rama. Las lecciones piden leerlo con reserva. Aclaración sin número: si el gatillo escrito no se disparó, la salida es «sin régimen» y no prueba la sobreexposición. La 61 ya dice que la ausencia de régimen cuenta contra la rama, así que conviene separar «sin régimen y sin conceder» de «sin régimen y concedió».
5. **`sob1` 0,5 («persigue a medias», «sin urgencia») subestimó al que persigue con el banco ofensivo (3 partidos).**
   - The Strongest 1645555:b:3.
   - Always Ready 1645556:b: rescató con el banco aun con el objetivo cobrado.
   - Carabobo 1651538:b: metió tres ofensivos y se rompió.

   En los tres, el régimen lo encendió el cambio del DT y no la tabla. Es la otra cara de la 18: la necesidad baja tampoco dice el régimen. Aclaración: la rama `sob1` 0,5 escribe el gatillo de banco, igual que la 18 con `SOB1` = 1.
6. **La ventaja de dos se perdió (3 partidos).**
   - Freiburg 1575233:a:2: 2-0 al 43', 2-2.
   - AEK 1593366:a: 2-0 al 62', 2-2 en 4 minutos.
   - Elche 1651668:b (copa): 3-1 → 3-3, con línea de cinco del DT.

   `ventajaPorFuerza` ya da la columna «con dos» y se cumplió como tasa. Lo que falta es texto: `siLeEmpatan` va con su número también con dos de ventaja, y la rama dice qué hace el DT para cuidar la de dos (44 (b) ya pide el antecedente con el mismo marcador).

### Se sostienen enteras

- 61, con sus cuatro salidas: 20 de 20, más 4 de 4 en la vía del gol en el cierre.
- 44 (b) «sigue atacando» del favorito: 15 de 16 cumplidas por la amenaza, con 1 en contra.
- Superioridad que no administra: 5 de 6.
- 24 y 64: el gol en la ventana con otra rama no se cobra (3 de 3).
- 18, el régimen condicionado al gatillo: 8 casos donde el gatillo escrito describió lo que pasó.

## 4. Candidatos a medir (números) y casos sueltos

**Candidatos a medir:**
- **C9 · doble golpe:** Lecce 1550212:a (1'), Köln 1648356:b:2 (2', copa) y cerca del corte Sporting 1575549:b (4').
- **C7 · defecto por quien persigue:** lo citan Sporting 1575549:b:3, Estoril 1575550:b, Hertha 1648352:b:2 (copa) y Cali 1651155:b, todos del lado que se rompe. Es cita, no medición.
- **C4 · ventana desde el cambio ofensivo:** Extremadura 1651663:a:2 (copa) concedió al 78', fuera de la ventana anclada al empate y a 15 minutos del cambio que la nota ponía como disparador. Va con The Strongest 1645555:b:3.
- **C2 / C3 · superioridad y roja propia por marcador:**
  - Universitario 1651628:b, empatando en una ida: administró.
  - Huancayo 1651628:a, roja propia empatando al 21': no concedió en 64 minutos. Es contraejemplo de «11 de 12», sostenido por el arquero.
  - León 1651508:b (ganando, concedió dos en el régimen) y Albacete 1651656:a (copa, ganando, concedió uno y sostuvo).
- **Favorito que no sigue atacando con la ventaja desde el 80':** Medellín 1651154:a:4. Es 1 caso, va al candidato del favorito que se aparta con motivo.

**Casos sueltos:**
- siExpulsion.propia perdiendo podría nombrar la pelota parada rival que el DTP da como vía principal (Hoffenheim 1575232:a:3).
- El seguro con ventaja corta entra con el gol, no tras el empate (Bolívar 1645556:a).
- Roja desde el banquillo sin cambiar la cuenta: hueco declarado de S1, segundo caso (Elche 1651668:b:3, copa).
- La vida útil del bloque improvisado se estiró con los cambios del DT (Bulo Bulo 1645557:b:2). Es del DTP.

**S1 mal aplicada (2 partidos):**
- Huancayo 1651628:a:2: «sin dato» con las amarillas de `f1/{id}` a la vista.
- Casa Pia 1575548:a:2: un candidato en lugar de toda la zaga, y la roja fue del otro central.

Las dos alimentan el A2, la línea del choque en `tde/{id}`, que sigue pendiente.

## 5. Incidencias de la app

- **Jev volvió a etiquetar:** 19 lecciones con `modoFallo: lectura` (en el estudio anterior estaba caído desde el 21/11). Pero 10 de esas 19 son lecciones donde la regla se sostuvo (por ejemplo Freiburg 1575233:a, Beşiktaş 1584476:a, Potosí 1645560:a). La etiqueta sigue sin servir para separar lecturas.
- **Grid corregido después del pitazo** (insumo, no skill): Aurora–The Strongest 1645555, los dos lados, con DTP-REHACER tardío. También once tardío en Freiburg 1575233 y Mushuc Runa 1639841.
- **El rehacer no reescribe `bancoProbable` en la rama:** Cartagena 1651668:a:2 (copa).
- No aparecieron problemas de identidad ni lecciones sin parte en este tramo.
