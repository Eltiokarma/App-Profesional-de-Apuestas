# TDE v0.1.28: lecciones pendientes, tramo 1 (partidos del 24 al 27/11/2026)

Entrada: `chunks/teorema-del-echado.1.json`, con 153 lecciones de 46 partidos: 33 del 24/11, 44 del 25/11, 22 del 26/11 y 54 del 27/11. **Copa nacional:** 2 lecciones de un partido (Real Potosí–Always Ready, 1650231). Cuentan para la rúbrica y no para las métricas.

Clasificadas por la prosa, sin mirar el veredicto ni `modoFallo` (detalle en `clasif_teorema-del-echado.1.json`). Las del 24/11 pueden ser anteriores a la subida de la v0.1.28; ninguna se lee distinto.

## Conteo

| clase | total | sin copa | copa |
|---|---:|---:|---:|
| regla_sostuvo | 126 (82 %) | 124 | 2 |
| mal_aplicada | 15 | 15 | 0 |
| no_dice | 7 | 7 | 0 |
| regla_fallo | 4 | 4 | 0 |
| insumo | 1 | 1 | 0 |
| imprevisto | 0 | 0 | 0 |
| otro_skill | 0 | 0 | 0 |

Cruce con el veredicto: de las 61 lecciones de lados con `fallo`, 53 son `regla_sostuvo`; de las 77 con `acierto`, 9 son `mal_aplicada`. El veredicto no mide la regla.

### Por regla × clase

| regla | lecciones | partidos | sostuvo | mal aplicada | regla falló | otras |
|---|---:|---:|---:|---:|---:|---|
| 61 (salidas, vía del gol, otra vía) | 35 | 33 | 32 | – | 1 | 1 no_dice, 1 insumo |
| 44 (b) (rama de ventaja: defecto, «en su plan», antecedente) | 24 | 24 | 22 | – | 1 | 1 no_dice |
| 66 (renglón por renglón, ventajaPorFuerza, banco) | 23 | 19 | 21 | 2 | – | – |
| 63 (pieza y relevo del seguro) | 21 | 20 | 18 | 3 | – | – |
| 16 (expulsión y `S1`) | 17 | 9 | 13 | 3 (`S1`) | – | 1 no_dice |
| 65 (desenlace y el hecho) | 10 | 10 | 6 | 4 | – | – |
| 23 (añadido) · 24 (ventana y vía) · 17 (no testeado) | 8 | 7 | 4 | – | 1 | 3 no_dice |
| 18 · 56 (SOB1 y régimen) | 4 | 4 | 3 | – | 1 | – |
| 44 (a) · 44 · 44 (f) · 50 · 55 · 64 · 20 · FICHA · ventana · falsador | 11 | 10 | 7 | 3 | – | 1 no_dice |

## Lo nuevo de la v0.1.28: se cumplió y funcionó

**1. La vía del empate se copia renglón por renglón (66). Se cumplió en 19 de 19 partidos y funcionó.**
- En todos los cierres con empate o gol contra el que ganaba, la autopsia nombró renglón e intérprete (1635713:a Udol, 1650513:a:3 Hinestroza, 1635682:b:4 Ueda–Ngoy, 1584475:a Dompé–Muleka).
- **El banco del rival es el renglón que más decide.** Hizo el empate o el gol en contra en 6 partidos: City–Napoli 1635692:b (Doku y Ndiaye), Atlético-MG–Corinthians 1492461:b:2 (Alexsander), PSG–Roma 1635703:a:5 (Dybala y Malen), Forest–Chelsea 1557485:a (Emegha), Rizespor–Kasımpaşa 1584482:b:5 (Bulut y Borrelli) y Luqueño–Olimpia 1632072:b:3 (K. Pereira). El resto llegó por titulares en juego abierto: el banco es un renglón más, no la vía entera.

**2. El relevo de la pieza (63). Se cumplió en 17 de 20 partidos y la lectura por rol funcionó.**
- El cierre separa bien el «seguro roto» del «mantenido». El ejemplo más claro es Werder–Gladbach 1575237:b:2: el relevo del rol al 75' mantuvo el seguro y el 1-3 llegó al 78'. Uno salió al 84' por un central, fuera del rol, y llegaron el 2-3 al 85' y el 3-3 en el 90+2.
- Descriptivo, no tasa: con el seguro mantenido concedieron 2 de unos 17 (Forest 1557485:a:3, Kasımpaşa 1584482:b:4); con el roto, 2 de 10 (Levante 1570468:a:2, Gladbach). No separa.
- **Las 3 mal aplicadas:**
  - City 1635692:a:3: `siIguala` no nombró la pieza;
  - Liverpool 1635642:b: tomó como relevo al mismo titular;
  - Forest 1557485:a:2: la pieza estaba en el banco según la hoja y se corrigió en una sola rama.
  - Dos de las tres son del rehacer (patrón A).

**3. RELEVANCIA BAJA dice «lean las ramas» (50).** Hay un solo caso, Marítimo–Nacional 1575551:a:3: se declaró y se cumplió, y la lectura útil fue la de las ramas. Con un caso no se puede juzgar más.

**Lo que ya venía de versiones anteriores, sin cambios:**
- la 61, que se cobra por la salida y no por el +15 y cierra por otra vía, se sostuvo en 32 de 35 lecciones;
- el defecto «sigue atacando», comprobado por la amenaza, y el «en su plan» de la 44 (b), 22 de 24;
- la superioridad «no administra» de la 16, 5 de 5 cuando hubo tramo para comprobarla;
- el `abierto` por defecto de la 65, 6 de 6.

## Patrones con material (≥ 3 partidos)

### Para la app

**A. El rehacer deja vivo lo que la rama nombró del once probable (5 partidos, 5 mal aplicadas).**

| partido | clave | qué quedó viejo |
|---|---|---|
| Feyenoord–Porto | 1635663:b:2 | el banco rival de `siMarcaPrimero` nombraba titulares y omitía a Ferri, que hizo el empate anulado |
| Brujas–Liverpool | 1635642:b | el relevo del rol era el mismo titular |
| Toluca–Atlas | 1651505:b:4 | `C2` no se repuntuó con la línea oficial (55) |
| Forest–Chelsea | 1557485:a:2 | la pieza del seguro estaba en el banco y se corrigió en `siExpulsionRival` y no en `siMarcaPrimero` |
| São Paulo–Remo | 1492478:a:2 | el empate lo hicieron dos titulares que la nota daba como banco por el once tardío |

Las reglas están escritas (55, 63, 66); es el A3 de la v0.1.28, pendiente. Tres avisos al rehacer:
- un nombre del once oficial citado como banco o como relevo en cualquier rama;
- una pieza del seguro que la hoja manda al banco;
- `C2` y `F1` sin repuntuar con la hoja.

**B. `S1` no nombra a toda la línea del choque (3 partidos, 3 mal aplicadas).**
- Sporting–United 1635735:b:3: la roja fue de Tielemans, pivote del seguro con amarilla.
- Nacional–Medellín 1650516:b:2: la vio Medina, el 9 titular.
- Luqueño–Olimpia 1632072:a:2: roja directa a F. Benítez, pivote del seguro.

La 16 (v0.1.26) ya dice «zaga, pivote, el 9 que pelea». Dos de los tres expulsados eran **la pieza del seguro que la rama nombraba por la 63**, así que la app tiene el nombre a mano. Es el A2 de la v0.1.28 (la línea del choque en `tde/{id}` con sus amarillas), todavía sin hacer. Es barato: la lista de `S1` podría incluir sola la pieza del seguro.

**C. El hecho de la 65 estaba en el parte y el desenlace quedó `abierto` (4 partidos, 4 mal aplicadas).**
- City 1635692:a: el banco de la hoja, condicionado a recibir antes del 75'.
- OH Leuven 1558692:a:3: recibió al 70' con los tres cambios por hacer.
- Rizespor 1584482:a:4: recibió al 47' con cambios.
- Delfín 1639839:a: el DTP del mismo equipo daba DESFAVORABLE persiguiendo con el seguro «sin».

En los tres primeros la nota **escribía la condición** («si recibe antes del 75 con cambios por hacer») y aun así puso `abierto`. Es el A4 de la v0.1.28, que sigue pendiente: la app sugiere el condicional junto a `porqueDesenlace`. Ver también el punto D.

**D. Hay volumen sin partir por tramo, y la comprobación de «sigue atacando» y de «no administra» queda sin dato (3 partidos).**
- Como 1635649:a:3, Corinthians 1492461:b:3 y Toluca 1651505:a: «la ficha no parte remates por minuto».
- Remates y córners con minuto permitirían cerrar estas ramas, hoy `no_dice`.

**E. La salida calculada no lee la vía del gol (4 partidos).**
- City 1635692:a:2 (error individual), Millonarios–Bucaramanga 1650513:b (rebote, media distancia y penal) y Santa Fe–Once Caldas 1650515:b (dos pelotas paradas): la vía se escribe en la lección «con reserva», como manda la 61, porque la app no tiene el campo (pendiente desde la v0.1.25).
- Forest–Chelsea 1557485:b (insumo): la app cerró `siRecibePrimero` como `otra_via` con el penal del 51'. La rama siguió abierta y concedió en juego al 72'. **La salida no debería cortarse en la primera concesión por otra vía mientras el equipo siga perdiendo.**

### Para el texto del skill

**Nada llega a 3 partidos con `regla_fallo`.** La única aclaración con material sale del patrón C: la 65 dice «el banco ofensivo como hecho **se escribe condicionado**», y tres partes lo leyeron como «se escribe el banco con la condición», no como «el desenlace es `rescata` con esa condición». Propuesta de aclaración, sin número: «si la nota trae el banco con su condición, el desenlace se escribe `rescata` condicionado (`rescata si recibe antes del 75 con cambios por hacer`), no `abierto`». Agregar que el veredicto o la DESFAVORABLE persiguiendo del DTP del mismo equipo cuenta como hecho, como ya dice «el estado del bloque según el DTP» (Delfín).

## Candidatos a medir (ningún número se mueve)

| N.º | Qué | esta tanda |
|---|---|---|
| C2 | Superioridad ganando | Corinthians 1492461:b:3 metió un lateral por un extremo con 1-0 y concedió en el 90+2. Nacional 1575551:b:2, con 2-0 y uno más, concedió en el 90+4. Cuenca 1639840:a cargó. Primeros signos en contra del «no administra» ganando |
| C3 | Roja propia ganando | IdV 1639789:b:3 concedió por penal (sin cobro); Cruzeiro 1492475:b:2 sostuvo. Sigue contradictorio |
| C4 | Ventana desde el cambio ofensivo | Brujas 1635642:a (a 4 y 7 minutos del doble cambio del 75'), Levante 1570468:a:2 (a 5 minutos del triple cambio del Racing) y Stuttgart 1635673:b. Sin denominador |
| C7 | Defecto por quién persigue | a favor, Sabah 1635718:a:2; contraejemplo con reserva, Palmeiras 1492472:b:3 (el margen de μ medía al titular y jugó el alternativo: para medir hace falta el `μ_partido` del once que jugó) |
| C9 | «Doble golpe» | Lens 1635713:b (3'), Sporting 1635735:a:2 (2', en `siLeEmpatan`) y Viking 1635625:b (5'). Suma casos, sin denominador |
| — | Roja propia empatando antes del descanso | Medellín 1650516:b concedió, en la dirección de la referencia. Monterrey 1651503:a:3 no concedió en 79' con diez, sostenido por el arquero (8 atajadas) |
| — | Banda IE 5-7 | Chapecoense 1492472:a: IE 5,39 con línea de cinco, sin echada. Uno más para la serie de la 20 |

## Casos sueltos (< 3 partidos) para seguir

- **24, ventana ECHADA-FIS sin base de fatiga** (Aston Villa 1635667:b:3, `regla_fallo`). Hubo gol en la ventana 75-90 con 0-0 y cuatro piernas frescas. Se cobra porque la 24 solo excluye `otra_via`, pero el mecanismo fue el banco rival. Si se repite, la 24 necesita la vía «otro mecanismo».
- **18, conceder antes de exponerse** (Slovan 1635731:a, `regla_fallo`). Con D3 ❌ y un rival dueño de la pelota, el 0-2 llegó con el once inicial. La rama tendría que decir que el segundo gol puede llegar sin régimen.
- **44 (b), la coincidencia de condición** (América de Cali 1650514:a, `regla_fallo`). Descartó el antecedente «nos hundimos» por ser de visita, y se repitió de local. El rasgo era del DT y del equipo, no de la sede. Es un caso solo y el criterio de las cinco coincidencias no se toca.
- **61, gol de centro en ataque posicional** (Deportivo Cali 1650514:b:2, `regla_fallo`). Se cobra como exposición, aunque no fue transición.
- **63, el relevo ya estaba en cancha** cuando salió la pieza (Villarreal 1635728:b:2). El texto no lo cubre y la lectura se hizo con reserva.
- **Las dos referencias se contradicen** (Kasımpaşa 1584482:b:3). Era favorito por μ (0,35) y quedaba en el tramo de fuerza < 35 %: escribió «sigue atacando» y no ganó. Mandó la fuerza, como dice la 66.
- **Mal aplicadas de un caso:** `P1a` bajado a mano (Slavia 1635728:a:2, FICHA MÍNIMA); `siIguala` elegida por la tabla (Remo 1492478:b:2, 44 (f)); `bancoProbable` copiado con 3 de 12 (São Paulo 1492478:a). Las tres ya están prohibidas en el texto.
- **Arquero:** Monterrey, Cruzeiro 1492475:b, Viking 1635625:b y ABB 1645550:a:2 sostuvieron por el arquero; un «sostenido por el arquero» en el recibo evitaría reusarlos como antecedente (44 (b)).

## Incidencias de la app

1. **Rehacer incompleto** (A), **`S1` sin la línea del choque** (B), **hecho sin sugerir** (C), **volumen sin tramo** (D) y **vía por gol sin campo** (E): todo pendiente de la v0.1.28 o de antes.
2. **Salida de `siRecibePrimero` cortada en la primera `otra_via`** (Forest–Chelsea 1557485:b): revisar cómo se cierra el tramo cuando el equipo sigue perdiendo.
3. **Jev:** etiquetó 6 de 153, todas `lectura`: 3 con la regla sostenida (1635735:a, 1575551:a, 1584475:a), 2 mal aplicadas y el insumo. Volvió a etiquetar algo, pero no sirve para cruzar.
4. Sin lecciones sin parte ni problemas de identidad. Grid: Delfín–Orense 1639839:b:4, el rehacer leyó 4-4-2 y la ficha trae 5-4-1 (un caso, del DTP).
