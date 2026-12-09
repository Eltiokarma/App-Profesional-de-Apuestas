# TDE v0.1.28 · tramo 6 (partidos del 03 al 05/12/2026)

151 lecciones de 46 partidos, escritas con la v0.1.28 (subida el 24/11). 19 son de copa nacional: 6 partidos de la Copa del Rey (1651658, 1651661, 1651662, 1651670, 1651676, 1651683). Cuentan para la rúbrica, no para las métricas. Clasifiqué cada lección por su prosa, no por el veredicto ni por `modoFallo`. La clasificación por lección está en `clasif_teorema-del-echado.6.json`.

## Conteo

| clase | total | sin copa | copa |
|---|---:|---:|---:|
| regla_sostuvo | 109 (72 %) | 97 | 12 |
| mal_aplicada | 17 | 16 | 1 |
| regla_fallo | 14 | 10 | 4 |
| no_dice | 11 | 9 | 2 |
| insumo, imprevisto, otro_skill | 0 | 0 | 0 |

El veredicto del lado no mide la regla. De las 65 lecciones de lados que fallaron, 43 son `regla_sostuvo`. De las 70 de lados que acertaron, 7 son `mal_aplicada` y otras 7 `regla_fallo`.

| familia de reglas | n | sostuvo | mal aplicada | falló | no dice |
|---|---:|---:|---:|---:|---:|
| 63 pieza del seguro y su relevo (v0.1.28) | 24 | 18 | 1 | 1 | 4 |
| 66 vía del empate copiada del DTP (v0.1.28) | 20 | 19 | 1 | – | – |
| 65 hecho y desenlace | 22 | 10 | 7 | 4 | 1 |
| 61 salida de la rama, otra vía y 62 | 18 | 17 | – | 1 | – |
| 44 (b) «sigue atacando» por defecto | 12 | 8 | – | 4 | – |
| 44 (b) motivo, antecedente, «en su plan» | 11 | 7 | 2 | 1 | 1 |
| 44 (a) y (f): siLeEmpatan y siIguala | 11 | 10 | – | 1 | – |
| 16 siExpulsion, S1 y superioridad | 15 | 10 | 3 | 1 | 1 |
| 50 RELEVANCIA BAJA (v0.1.28) | 3 | 3 | – | – | – |
| 18 SOB1 condicionado | 2 | 1 | 1 | – | – |
| 66 banco en las ramas | 2 | – | 2 | – | – |
| 17, S2 y ventanas | 5 | – | – | 1 | 4 |
| otras (14, 24, 43, 46, C1, ventaja temprana) | 6 | 6 | – | – | – |

## Lo nuevo de la v0.1.28: se cumplió y funcionó

- **La vía del empate copiada del DTP, renglón por renglón (66): 19 de 20 sostuvo.** El cierre ya dice por qué renglón llegó el empate, en Fulham 1557496:b:3, Cerro 1632079:b:3, Santa Fe 1651158:b, Alavés 1570473:a, Guaraní 1632076:a:2, Frosinone 1550220:a:2, Palace 1557497:b, City 1557499:b y Leeds 1557502:a:3. City lo dice así: «un resumen "banco + pelota parada" no lo habría cubierto».
  - La única `mal_aplicada` es Bolívar 1645563:b. Resumió el renglón y dejó fuera a Lovera, que estaba en el DTP y marcó.
  - Hay dos matices:
    - el renglón acierta y el intérprete no: Huachipato 1505580:a:2;
    - los intérpretes aciertan y la categoría no: Liverpool M. 1653400:a:2. Este es del DTP.
  - **El riesgo de no poder refutar la nota ya asoma.** Sporting 1575562:a:4 copió once renglones. Que siga sin cobro.
  - **El renglón del banco rival (el 9) fue la vía del empate en 8 partidos:** Fulham, Groningen 1552250, Galatasaray 1584488, Guaraní, San Lorenzo 1632077, Frosinone, Palace y Leeds.
- **El relevo de la pieza del seguro (63): 18 sostuvo, 1 falló, 1 mal aplicada y 4 no dice.**
  - **Con el relevo del rol, el seguro aguantó** en 8 partidos: Bulo Bulo 1645564, Málaga 1651662 (copa), Getafe 1651676 (copa), Espanyol 1570473, Roma 1550218, City, Ipswich 1557502 y Lens 1552837.
  - **Sin relevo, concedió en 5:** Guaraní 1632076, Frosinone 1550220, San Lorenzo 1632077, Aurora 1645565 y Concepción 1505582.
  - **Sin relevo, no concedió en 4:** Como 1550224, Napoli 1550225, Feyenoord 1552251 y Everton 1505584.
  - **Falló en Galatasaray 1584488:a:3:** tenía el relevo y concedió por el banco fresco del rival.
  - **Mal aplicada en Palestino 1505584:a:5:** no nombró relevo para el doble pivote.
  - **Juicio:** la lectura por rol sirve para fechar el minuto en que se rompe el seguro (Aurora). Que anuncie la concesión no está probado (5 contra 4): lo mide A4, `piezaSeguro`.
- **RELEVANCIA BAJA (50): 3 de 3.** Son Rubio Ñu 1632079, Sparta 1552249 y Monterrey–Chivas 1653453. El último terminó 0-0 y se lee bien con el texto nuevo. Con el viejo habría contado como fallo.
- **Sigue en pie lo que ya se sostenía:**
  - la 61, 17 de 18;
  - siIguala, 7 de 7;
  - `ECHADA-NUM` y el ISE agravado, 7 de 7;
  - el `abierto` por defecto cuando no hay hecho: Coria, Roma, Paderborn, Lille y Nublense.

## Patrones con material (≥ 3 partidos)

### Para la app

1. **`abierto` con el banco condicionado escrito en la nota (65).**
   - Lo que pasó: la condición «si recibe antes del 75 con cambios» se cumplió y rescató ese mismo banco.
     - Tottenham 1557496:a:3, Telstar 1552250:a:2 y Leeds 1557502:a:2, las tres `mal_aplicada`.
     - Rizespor 1584488:b:2: el banco marcó.
   - Donde se escribió `rescata` condicionado, se cumplió: Brentford 1557499:a y Olimpia 1632077:a.
   - En contra: Roma 1550218:b:4 y Burgos 1651683:b (copa, rotó).
   - **App:** avisar si `porqueDesenlace` lleva la condición y el desenlace es `abierto`. Mejor aún, que el cierre evalúe la condición (minuto del gol y cambios disponibles).
   - **Texto:** una línea en la 65 que diga que el banco condicionado *es* el hecho del `rescata` condicionado.
2. **Un hecho del desenlace estaba y no se usó, o se usó uno que no vale (65). 4 `mal_aplicada`.**
   - Estaba y no se usó:
     - Paso 1651661:a:2 (copa): DTP DESFAVORABLE y seguro «sin»;
     - Strasbourg 1552843:a:3: zaga rearmada y `C1` = 1, improvisado según el DTP.
   - Se usó uno que no vale:
     - Feyenoord 1552251:b: bloque «no probado», tercer arquero, desgaste;
     - Liverpool 1557500:b: «favorito por nivel».
   - **App:** que `tde/{id}` ofrezca como hechos candidatos el estado del bloque que trae el DTP (`C1`, improvisado, vida útil), y que avise si el hecho es «favorito», identidad o racha.
3. **El arquero sostuvo la ventaja o el punto con mucho xG en contra. 6 partidos.**
   - Los casos:
     - Bologna 1550218:a, con 2,9 de xG en contra;
     - Lorient 1552843:b: Mvogo, otra vez;
     - Auxerre 1552838:b:3;
     - La Serena 1505581:a:4;
     - Willem II 1552251:a:2;
     - Valencia 1651670:b:2 (copa).
   - Hoy queda solo como reserva en la prosa.
   - **App:** las atajadas y el xG en contra por tramo, en la ficha, para que A5 (el `fixtureId` del antecedente) lo muestre.
4. **«Sin crónica, la vía queda la escrita» (61). 9 lecciones**, por ejemplo Vitória 1492489:b, Toulouse 1552844:a, Concepción 1505582:b y Sparta 1552249:a:5.
   - **App:** el tipo de jugada de cada gol, con su fuente, en la ficha del veredicto.

### Para el texto del skill

5. **«Sigue atacando» por defecto, sin la amenaza (44 (b)). 4 `regla_fallo`.**
   - Los cuatro casos:
     - Valencia 1651670:b:2 (copa): administró con la pelota;
     - PSV 1552244:b:2: perdió a Mijnans al 17';
     - Independiente Petrolero 1645565:b:4: obligado; metió un defensor al 85' y concedió al minuto, como Chivas–León;
     - Le Havre 1552837:b: obligado de tabla, de visita, con ventaja temprana.
   - Sostuvieron 8, todos favoritos por μ: Vasco, Sevilla, Málaga, Zaragoza, Toluca, Bayern, PSG y Olimpia.
   - **Lectura:** 2 de los 4 fallos son **obligados de tabla**, que el defecto mete en la misma bolsa que al favorito. No hay base para cambiar el texto: va a medir.
6. **El rescate llegó con titulares, antes del banco que nombraba el hecho (65). 4 partidos.**
   - Los casos:
     - Sporting 1575562:a: la vida útil del bloque improvisado del rival;
     - Monaco 1552840:a:2 (`regla_fallo`): 0,67 de xG contra 2,35 previstos;
     - Nublense 1505580:b: pelota parada, antes de los cambios;
     - Peñarol 1653400:b (`regla_fallo`): recibió sobre el pitazo y corrigió en el descanso.
   - Brentford 1557499:a: el hecho vale por la clase, no por el nombre.
   - **Aclarar en el skill:**
     - el banco es *una* vía del `rescata`, no la única;
     - con un hecho doble (bloque rival improvisado más banco) se escriben los dos;
     - si el gol en contra llega cerca del descanso, la rama dice qué cambia el DT en el entretiempo.
7. **Copa con dos categorías de diferencia (65 y 61). 4 partidos, con lecciones que se contradicen.**
   - Amorebieta 1651658 (2 `regla_fallo`): se rompió por la superioridad del rival, no por la sobreexposición, y pide `se_rompe` por la categoría.
   - Coria 1651662:a:2: la misma situación, y dice que `abierto` era lo correcto.
   - Paso 1651661: los hechos estaban.
   - Burgos 1651683:b (`regla_fallo`): por la rotación, el banco de titulares no entró. Pide condicionarlo también al marcador.
   - **Aclarar en el skill:** si la distancia de categoría en copa es «hecho de hoy». Hoy no lo es, y «favorito por nivel» no vale. Además, medir.

## Candidatos a medir (sin backtest no entran)

- **«Sigue atacando» cumplido por amenaza,** partido por tipo: favorito por μ, obligado de tabla y superioridad, con n ≥ 30 (patrón 5).
- **Concesión con el seguro roto contra el relevo del rol** (A4): 5 contra 4, y Galatasaray concedió con el relevo.
- **C4, la ventana +15 desde el cambio que saca el seguro:** Bournemouth 1557498:a:2 concedió a los 4' de sacar entero el doble pivote. Es el segundo caso de C6 (doble pivote fuera a la vez), después de Marseille.
- **C7:** AZ 1552244:a:2 rescató contra un rival que «sigue atacando». Va a la medición del 57 % de la 65.
- **C3, roja propia ganando:** 3 sostuvieron más (PSG 1552844, Sporting 1575562 y Limache 1505582).
- **C2, superioridad ganando:** cargaron Everton 1505584 y Chelsea 1557500. Audax 1505581 cerró con P1b, y lo clasifiqué `mal_aplicada` porque el motivo era nombrable y la nota no lo nombró.
- **`se_rompe` en copa por la distancia de categoría** (patrón 7).

## Casos sueltos (1-2 partidos)

- **Dos de ventaja tardía y el equipo se echa sin decidirlo:** Frosinone 1550220:a:4 (`regla_fallo`) y Palace 1557497:b, que fue de 3-0 a 3-3.
- **siLeEmpatan «vuelve a empujar con el banco ofensivo» y el DT metió un defensor:** Alavés 1570473:a:4. Pregunta: ¿manda también ahí el plan del DTP?
- **Reglas escritas que no se cumplieron (`mal_aplicada`):**
  - antecedente con la pieza ausente: Monza 1550224:a:3 y NEC 1552249:b (van a A5);
  - siLeEmpatan sin el banco propio: Cerro 1632079:b:4;
  - banco rival sin la duda: Angers 1552840:b:4;
  - sin la línea `rival` de `siExpulsion`: Nacional 1651158:a:4;
  - S1 sin los centrales: La Serena 1505581:a:2 (va a A2);
  - SOB1 sin condicionar con línea de cinco: Sparta 1552249:a:5 (va a A1).
- **Huecos de la plantilla:**
  - el arquero expulsado sin cambios no tiene línea en `siExpulsion`: Santa Fe 1651158:b:4;
  - `siExpulsion.rival` con un bloque improvisado no dice cuándo vence su vida útil: Marítimo 1575562:b:2.
- **La amarilla de la pieza adelanta el rearme:** Fortuna 1552248:a:3.
- **El patrón S2 del DT:** Ipswich 1557502:b:3, primer dato.
- **Doble golpe (C9):** Rizespor 1584488:b:3 y Frosinone.

## Incidencias de la app

1. **Cuarentena.** Están marcadas «DT del parte distinto» las 6 lecciones de Paso–Sevilla 1651661 y Ávila–Getafe 1651676 (copa). Las clasifiqué igual, pero Ávila 1651676:a:3 se apoya en el plan del DT de la p5 del DTP: su `regla_sostuvo` va con reserva.
2. **Jev.** Marcó `lectura` en 6 de 151 lecciones, todas del lado de orden 1. Dos de ellas son `regla_sostuvo`: Trinidense 1632076:b y Nublense 1505580:b. Vuelve a etiquetar, pero poco y sin fiabilidad para el TDE.
3. **Once tardío.** En Rubio Ñu 1632079:a:3 la pieza nombrada quedó en el banco por un DTP-REHACER tardío.
4. **`porOtraVia` sigue pendiente en la app.** Hoy se hace a mano: Olimpia 1632077, Lille 1552838, Espanyol 1570473, Sporting 1575562 y AZ 1552244.
5. **Sin hallazgos** de lecciones sin parte, homónimos ni duplicados.
