# TDE v0.1.28 · tramo 5: 150 lecciones de 45 partidos (01 al 03/12/2026)

Insumo: `chunks/teorema-del-echado.5.json`. Fechas: 15 lecciones del 01/12, 108 del 02/12 y 27 del 03/12. Todas son posteriores a la subida de la v0.1.28 (24/11).
- **Copa nacional:** 65 lecciones de 21 partidos (17 de Copa del Rey y 4 de DFB Pokal). Cuentan para la rúbrica y no para las métricas.
- **Sin copa:** 85 lecciones de 24 partidos (Premier, LaLiga, Brasileirão, Colombia, Bolivia y Paraguay).

Clasifiqué cada lección por su prosa, sin mirar el veredicto ni `modoFallo`. El detalle está en `clasif_teorema-del-echado.5.json`.

## Conteo

| clase | total | sin copa | copa |
|---|---:|---:|---:|
| regla_sostuvo | 112 (75 %) | 64 | 48 |
| mal_aplicada | 20 | 9 | 11 |
| regla_fallo | 10 | 5 | 5 |
| no_dice | 6 | 5 | 1 |
| insumo | 2 | 2 | 0 |
| imprevisto / otro_skill | 0 | 0 | 0 |

El veredicto del lado no mide la regla. Hay 41 `regla_sostuvo` en lados que fallaron y 11 `mal_aplicada` en lados que acertaron.

**Por regla × clase** (lecciones / partidos):

| regla | n | part. | sostuvo | mal_apl. | fallo | otras |
|---|---:|---:|---:|---:|---:|---|
| 66 · ventaja, vía del empate, banco | 29 | 20 | 24 | 4 | – | 1 insumo |
| 61 · salidas, otra vía, doble golpe | 25 | 23 | 23 | – | 1 | 1 no_dice |
| 63 · pieza del seguro y su relevo | 23 | 21 | 16 | 1 | 6 | – |
| 44 (b) · tipología de la rama de ventaja | 21 | 21 | 18 | 2 | 1 | – |
| 65 · desenlace y el hecho | 14 | 14 | 5 | 9 | – | – |
| 16 · expulsión | 8 | 5 | 6 | – | 2 | – |
| 44 (f) · siIguala | 6 | 6 | 5 | 1 | – | – |
| 18 · SOB1 y tipología de la base | 3 | 2 | – | 3 | – | – |
| 43 · configuración dual | 3 | 3 | 2 | – | – | 1 no_dice |
| 17, C3, ventana del reloj | 4 | 4 | – | – | – | 4 no_dice |
| 23, 24, 44 (a), 50, 56, 57, 51, 14, S1 | 13 | 12 | 13 | – | – | – |
| qué mide (bloque de plan) | 1 | 1 | – | – | – | 1 insumo |

## Lo nuevo de la v0.1.28

**1. La vía del empate se copia del DTP del rival, renglón por renglón (66). Se cumple y sirve.**
- Hay 19 lecciones sobre el punto: 15 sostuvo, 3 mal aplicadas y 1 insumo.
- Donde se copió entero, el cierre pudo nombrar el renglón del empate. Ejemplos:
  - Girona 1651669:b, con dos empates de intérpretes de renglones;
  - The Strongest 1645562:a: un resumen «banco + pelota parada» habría perdido el 1-1;
  - Leverkusen 1648351:a:3, Newcastle 1557495:a:3, Once Caldas 1651157:a:3 y Cruzeiro 1492483:a:2.
- **Lo que tumbaría la regla no apareció:** ningún empate llegó por una vía ausente del DTP rival.
- **La falla que queda es la copia parcial.** En tres casos se omitió un intérprete o el juego abierto del renglón, y el empate fue justo de lo omitido:
  - Liverpool 1557493:a:2 omitió Hume→Isidor;
  - Portugalete 1651674:a:3 copió solo el centro de Angeliño, no su llegada (copa);
  - Mallorca 1651675:b:2 omitió a Óscar Mesa (copa).
- Ojo con la lectura, como avisaba la propuesta: una lista larga siempre contiene la vía. Esto confirma que la copia es útil para el cierre, no que acierte.

**2. El relevo de la pieza (63). Se aplica casi siempre; aparecieron huecos del texto.**
- **Relevo del mismo rol, seguro intacto (11):** Hull, Liverpool, City, Newcastle, Bochum, Millonarios, Leganés, Depor, Athletico-PR, Flamengo y Cruzeiro.
- **Seguro roto bien leído (8):** Leeds 1557494:b:3, Medellín 1651157:b:3, Rayo Majadahonda, Internacional, Grêmio, Botafogo, Chelsea y Eldense.
- **Lo que tumbaría la regla:** que con el relevo del mismo rol la rama conceda igual que sin él.
  - Con relevo, concedieron 3 de 11: Arsenal 1557489:b, Leganés 1651671:b:2 y Cruzeiro 1492483:a:2, este por el remate de un extremo fresco.
  - Sin `piezaSeguro` en la app no hay denominador sin relevo.
- **regla_fallo (6), en dos frentes:**
  - **El seguro es más que el pivote.** Hay rearme de la zaga por cambios o un central que sale por un 9: Manchester United 1557495:b, Eibar 1651679:b y Huesca 1651669:a (esta clasificada en la 65). Leeds 1557494:b:3 lo leyó por su cuenta.
  - **El relevo no es solo pivote por pivote.** Hay casos sueltos:
    - un central que entra para cerrar y compensa (Aston Villa 1557487:a:2, Barcelona 1570555:a:4);
    - el relevo nombrado ya gastado en otro puesto (Athletic 1651672:b:2);
    - el seguro roto por la cuenta de jugadores tras una roja, aunque la pieza siga en cancha (Celta 1651660:b:4).

**3. RELEVANCIA BAJA dice «lean las ramas» (50). Sostuvo 2 de 2.**
- Rayo Majadahonda–Mallorca 1651675:a:2 llegó 0-0 al 92'.
- Remo 1492487:a:5 llegó 0-0 al 68'.
- En los dos, la lectura útil fue la rama del primer gol, como dice la aclaración.

**4. Lo de versiones anteriores sigue sólido:**
- la 61, 23 de 23 con tramo;
- la 44 (b), 18 de 21, con el defecto «sigue atacando» comprobado por la amenaza y no por la pelota (Newcastle 40 %, Frankfurt 42 %, Bragantino 48 %, Santos 48 %);
- la 16, superioridad «no administra»: Andorra, Luqueño y Tenerife;
- el `abierto` de la 65 que no se cobra;
- el `bancoProbable` copiado entero.

## Patrones con material (≥ 3 partidos)

### Para la app

**A. El hecho del desenlace estaba en el parte y la rama quedó `abierto` (65): 9 `mal_aplicada` en 9 partidos, 4 de copa.**
Es el patrón más grande del tramo y es el A4 de la propuesta v0.1.28, que sigue sin hacerse.
- **Banco propio condicionado («si recibe antes del 75 con cambios por hacer») para `rescata` (5 partidos):**
  - Brentford 1557489:a;
  - Chelsea 1557490:a;
  - Liverpool 1557493:a:4, en siLeEmpatan;
  - Once Caldas 1651157:a, en siLeEmpatan;
  - Cádiz 1651665:b (copa).
- **Hecho del DTP o del once para `se_rompe` (4 partidos):**
  - Numancia 1651672:a: DTP persiguiendo DESFAVORABLE y seguro «sin»;
  - Cultural Leonesa 1651666:a: EJE-DEBUTANTE;
  - Sabadell 1651678:a: zaga y arquero rotados contra el banco rival;
  - Botafogo 1492488:b: bloque improvisado y pareja central nueva.
- **La app sugiere el condicional** con `bancoProbable`, el minuto y los cambios disponibles junto a `porqueDesenlace`. La lista de hechos de la 65 (DTP persiguiendo desfavorable, bloque improvisado, EJE-DEBUTANTE) también es estructurada y se puede sugerir igual.
- **Reserva de selección:** las 9 lecciones se escribieron porque el desenlace fue el del hecho. Mirandés 1651671:a:3 muestra el otro lado: se rompió y después rescató, y `abierto` era lo correcto. No forzar la salida de `abierto` sin medir (ver candidatos).

**B. La copia de las `viasGol` del rival es manual y se recorta (66): 4 `mal_aplicada` y 1 insumo en 5 partidos, 3 de copa.**
- Las tres copias parciales del punto 1.
- Kaiserslautern 1648357:a no nombró el banco rival en siIguala.
- El rehacer no recopió las vías rehechas del rival en siMarcaPrimero (Luqueño 1632078:b:2).
- **Propuesta:** la copia es mecánica, así que la app la deposita estructurada en la rama (los renglones del DTP rival con sus intérpretes y el banco de la hoja) y la recopia al rehacer. Es mejor que el aviso opcional A6.

### Para el texto del skill

**C. La 63 no cubre la línea de fondo (3 partidos, más Leeds a favor).**
- Casos: Manchester United 1557495:b, Eibar 1651679:b y Huesca 1651669:a.
- **Aclaración:** el cierre anota también el rearme de la zaga por cambios (un central que sale por un atacante, o dos defensores cambiados en minutos) y lee el tramo con la línea rearmada.
- No cambia el `sob2` ni el cobro, igual que el resto de la 63.
- No hace falta una tabla de roles: basta con decir que un central que sale por un no defensor también rompe el seguro.

No hay otro patrón de texto con ≥ 3 partidos. La 18 (SOB1 condicionado), que en el tramo anterior tenía 6 partidos, aquí aparece en 2: Grêmio–Mirassol 1492485, con base y tipología, y Coritiba 1492486:b.

## Candidatos a medir (sin tocar números)

- **El banco condicionado como hecho de `rescata`** (patrón A). Con los tramos del veredicto, comparar la tasa de `rescata` del que recibe antes del 75 con cambios por hacer contra el resto, con n ≥ 30 por lado. Es lo que haría de A una regla y no un relato.
- **El relevo del rol (63):** concesión con relevo del mismo rol contra sin relevo. Necesita `piezaSeguro` (A4 de la v0.1.27).
- **«Doble golpe» (C9):** suma Leverkusen 1648351:a:2, con el 1-2 a los 2' del empate. A 5 minutos, fuera del corte, quedan Almería 1651657:a:2 (once rotado), Mirandés 1651671:a:3 y Remo 1492487:a.
- **GK-FALLA-ACTIVA (57):** segundo caso. Hull 1557492:a:2: Tzolakis, con dos errores con gol en 5 partidos, cometió el tercero en el 0-1. Hay que anotar la condición de activación y el umbral, sin peso.

## Casos sueltos que merecen seguirse (< 3 partidos)

- **Posible contraejemplo de la 43 (dual), Crystal Palace 1557490:b:2.** Con IE 6,67 e ISE 6,67 replegó con la ventaja: 26 % de la pelota, 24 remates en contra, cambios defensivos y 8 atajadas. Concedió en el 90+4 y el 90+6. La regla cae con un solo caso: **conseguir la crónica** y decidir si fue echada o bloque de plan sostenido por el arquero.
- **16 en copa, Arosa–Celta 1651660 (dos lecciones):**
  - el inferior de dos categorías, con uno más, siguió en su plan de bloque y contra en vez de «empujar»;
  - el favorito obligado, con diez y 0-0, no se echó, siguió cargando y concedió en el 90+4.
  - Del otro lado, la ECHADA-NUM larga sí se cumplió en Ponferradina 1651673 y Ceuta 1651665: aguantó los 90 y se rompió en la prórroga (91' y 119').
- **44 (b), el obligado al que la ventaja ya le sirve:** Internacional 1492483:b retrocedió con 1-0. Es contraejemplo del defecto «sigue atacando» del obligado. Sumarlo a la medición del favorito que se aparta del defecto.
- **61, autogol que nace del renglón escrito:** Athletico-PR 1492480:a:3. Leerlo como la vía, igual que la pelota parada que ES la vía.
- **Tipología de la base por «el empate le sirve»:** Mirassol 1492485:b:4. Es la 18 y la 44 (f) aplicadas a la base: dicen la necesidad, no el régimen.
- **23, prórroga:** Valladolid 1651682:b:3 pide una ventana 90-105. El skill decidió no abrir una séptima ventana, así que no entra.

## Incidencias de la app

1. **No hay campo para la vía de cada gol** (61, pendiente desde la v0.1.25). Racing 1651677:b, con un córner, queda «concedió» en la app. Athletico-PR 1492480:a:3 muestra el caso inverso: un autogol que nace de la vía queda en `otra_via`.
2. **El rehacer no recopia las vías del empate del rival** en la rama de ventaja (Luqueño 1632078:b:2). Ver el patrón B.
3. **Insumo de once:** Chapecoense 1492484:b:3. La hoja traía un 4-2-3-1 y el DT jugó con línea de cinco, así que la ECHADA-SUP se escribió sobre un plan que la hoja no mostraba.
4. **Ficha incompleta:** Mirassol 1492485:b:5 no trae eventos después del 68'. La salida «sin régimen» se lee con reserva.
5. **Jev vuelve a etiquetar, pero mal.** Puso `lectura` en 13 de 61 lecciones de lado `fallo`, y en las demás no etiquetó. De esas 13, 6 son `regla_sostuvo`. La etiqueta sigue sin servir para cruzar.
6. **No testeados (17):** Bournemouth–Brighton 1557488 terminó 0-0 sin ramas. Va bien marcado como no testeado.
