# DTP v1.10 · lecciones pendientes, tramo 4 (29/11/2026)

**Insumo:** 160 lecciones de 38 partidos, todas del 29/11 y posteriores a la subida de la v1.10 (24/11). Ligas: Eredivisie, Ligue 1, Premier, Bélgica, LaLiga, Bundesliga, Portugal, Turquía, Grecia, Bolivia, Colombia y Liga MX (Atlas–Toluca es llave de liguilla, no copa nacional). **Ninguna es de copa**: el campo `copa` viene vacío en las 160, así que los conteos «sin copa» son iguales a los totales. `cuarentena` vacía. Jev etiquetó 8 de 160 (las 8 con `lectura`). La clasificación por lección está en `clasif_diagnostico-tactico.4.json`, en el orden de la entrada.

## 1. Conteo

| Clase | Total (160) | Sin copa (160) | Copa |
|---|---:|---:|---:|
| regla_sostuvo | 94 | 94 | 0 |
| mal_aplicada | 39 | 39 | 0 |
| regla_fallo | 25 | 25 | 0 |
| insumo | 1 | 1 | 0 |
| imprevisto | 0 | 0 | 0 |
| otro_skill | 0 | 0 | 0 |
| no_dice | 1 | 1 | 0 |

Por veredicto del lado: acierto 54 sostuvo / 20 mal aplicada / 12 falló; fallo 33 / 14 / 11 (+1 insumo); parcial 7 / 5 / 2. Como en los estudios anteriores, el veredicto del lado no dice si la regla funcionó: en los lados fallados, 33 lecciones son de reglas que se sostuvieron. Proporción mal aplicada : regla falló = **1,6** (39 : 25), algo menos que el 2,4 del 24/11. Sostuvo sube al 59 % (55 % en la v1.9).

### Por regla normalizada

| Regla | n | partidos | sostuvo | mal aplic. | falló | otras |
|---|---:|---:|---:|---:|---:|---|
| M5 · veredicto contra lo concedido | 41 | 30 | 23 | 1 | 17 | — |
| M2 · banco ofensivo (lista, ramas, sin minuto) | 13 | 13 | 10 | 3 | 0 | — |
| M2 · ejecutor de penales | 13 | 10 | 8 | 3 | 2 | — |
| Checklist del bloque · pregunta 6 y vida útil | 13 | 13 | 10 | 1 | 1 | 1 no dice |
| MECANISMO-ABIERTO | 11 | 11 | 11 | 0 | 0 | — |
| M1/M2 · grid, rehacer, roles, vulnerabilidad, capas | 11 | 10 | 7 | 3 | 0 | 1 insumo |
| M2 · veredicto de rama (vía entera, sin vía, zona, mismatch) | 9 | 9 | 5 | 3 | 1 | — |
| M3 · costo de rearmar la línea / carril, quién queda atrás | 7 | 7 | 5 | 2 | 0 | — |
| M2 · pelota parada con materia | 6 | 6 | 4 | 1 | 1 | — |
| M2 · cuánto concede mientras espera (v1.10) | 5 | 5 | 1 | 3 | 1 | — |
| M3 · rearme del doble pivote o contenedor (v1.10) | 5 | 5 | 0 | **5** | 0 | — |
| M1 · vía de expulsión con toda la línea | 5 | 5 | 2 | 3 | 0 | — |
| M2 · viasGol renglón 6 (llegada) | 5 | 5 | 2 | 3 | 0 | — |
| M2 · viasGol (otros renglones: 1, 8, media distancia) | 4 | 3 | 1 | 2 | 1 | — |
| M2 · ramas por número | 4 | 3 | 4 | 0 | 0 | — |
| M2 · posesión por rama / no sostiene veredicto | 4 | 4 | 1 | 3 | 0 | — |
| M2 · veredicto con condición: manda la menos favorable | 2 | 2 | 0 | 2 | 0 | — |
| M1 · el reconvertido también ataca | 1 | 1 | 0 | 1 | 0 | — |
| M3 · plan de cambios con el DT ausente | 1 | 1 | 0 | 0 | 1 | — |

**Lo que se sostiene entero:** MECANISMO-ABIERTO (11 de 11, también con mecánica y con reserva: Dortmund 1575230:a:2, Hoffenheim 1575232:a:2), ramas por número (4 de 4: Auxerre 1552829:a:5, Sunderland 1557486:a:6 y b:3, Augsburg 1575232:b:3), el banco ofensivo en todas las ramas (10 de 10 donde se copió: Bournemouth 1557481:b:4, Sevilla 1570471:b:2, Valencia 1570472:a:4, Gil Vicente 1575550:a:3, Başakşehir 1584478:b:2, Fenerbahçe 1584479:a:3, Blooming 1645557:a:2, Medellín 1651154:a:3, Toluca 1651506:b:3) y la reserva `sostuvoArquero` de la pregunta 6 (Newcastle 1557478:a:2, Standard 1558695:a:4, Sevilla 1570471:a:4).

## 2. Lo nuevo de la v1.10: ¿se cumplió? ¿funcionó?

- **El rearme del doble pivote o del contenedor (M3): no se cumplió, 5 de 5 mal aplicadas, en 5 partidos.** Fortuna 1552241:a:4, Osasuna 1570472:b:3, Atromitos 1593368:a:3, The Strongest 1645555:b:4 y Once Caldas 1651154:b:5. En los cinco hubo un gol en contra entre 3 y 11 minutos después del rearme. La forma dominante: el M3 escribe el rearme **solo en la rama de ventaja**, o nombra quién entra a cerrar sin decir **quién queda de seguro**. Se suma Estoril 1575550:b:2: dejó «atrás» al central amonestado, que fue el primer cambio. La regla describe lo que pasó; falta que se aplique.
- **«Dice cuánto concede mientras espera» (M2): se cumplió poco y, cuando se cumplió, no movió la etiqueta.** De 5 lecciones directas: 3 mal aplicadas (Ajax 1552237:b, Dortmund 1575230:a, Medellín 1651154:a:2), 1 falló (Hull 1557479:b: escribió que el que cedía concedería más y fue al revés) y 1 sostuvo (The Strongest 1645555:b:5). En el M5 aparece otra cosa: Standard 1558695:a:3 y Toulouse 1552836:a:3 **escribieron** cuánto concedían y aun así publicaron NEUTRO donde el volumen dio DESFAVORABLE o FAVORABLE. Escribirlo no basta si la etiqueta no lo lee.
- **Renglón 6: figurar en otro renglón no saca a nadie de este.** El caso literal falló en City 1557477:b:2 (Gvardiol, nombrado en el duelo, hizo la jugada del 0-1). Se sostuvo en Porto 1575549:a:5 y Sevilla 1570471:b. Hay una forma nueva: **los dos del doble pivote** como llegada (Brugge 1558695:b:4: Potts; Genk 1558696:b:5: Tahirović). Son 2 partidos.
- **La pregunta 5 con el DT de hoy:** ninguna lección la toca. No se puede juzgar.

## 3. Patrones con material (≥ 3 partidos)

### Para la app

1. **El rearme del medio entra a los insumos y al recibo** (5 partidos, §2). Ya está pendiente la lista de rearmes de la línea en el cierre (v1.7). Hace falta extenderla al doble pivote y al contenedor, y que el recibo avise cuando el M3 de la rama igualado no nombra quién queda de seguro.
2. **Vía de expulsión con toda la línea y sus amarillas: 3 mal aplicadas, en 3 partidos.** Ajax 1552237:b:3 (Bissouma, del seguro, amonestado y sacado al 70'), Auxerre 1552829:a (roja directa a Tuanzebe, central con 0 amarillas) y Sunderland 1557486:a:3 (la vio Meunier, no los tres nombrados). Es el patrón A3 del 24/11, que sigue. El dato por pieza de la línea (amarillas, roja reciente) en los insumos del DTP sigue pendiente.
3. **El rehacer no llega a todo lo que nombra piezas: 3 partidos.** Twente 1552239:b:3 (Storm, fuera de la hoja, siguió en el duelo y en el checklist del lado rival), Fenerbahçe 1584479:a:5 (rehízo el M1, el M2 siguió con el reconvertido que no jugó) y Always Ready 1645556:b:2 (rehecho en 4-3-3 con la hoja en 4-2-3-1). FUERA-EN-LA-HOJA ya mira el banco; falta que mire `m2.piezas`, los duelos y la línea del checklist, y el aviso de sistema contra el grid oficial.
4. **Perfil de posesión del rival: 3 mal aplicadas, en 3 partidos.** Bolívar 1645556:a:2 (FAVORABLE por «más pelota» ante un campeón que no cedió), Medellín 1651154:a (una tasa de resultados como perfil) y Toluca 1651506:b:2 (dirección importada de la ida, en la otra sede). El perfil por sede, DT y `n` en los insumos sigue pendiente desde la v1.7. Es el mismo caso que en el 24/11: el texto ya lo dice.
5. **El banco con minuto fijo y la lista recortada: 3 partidos.** Anderlecht 1558689:b:3 («desde el 60'», entró al 42'), Aurora 1645555:a:2 («desde el 65'», entró al 45') y Union 1558694:a:4 (recortó `bancoProbable` y marcó Schoofs, el no nombrado). Baja contra el 24/11 (13 en 13 partidos). El aviso del recibo por «desde el NN'» sigue pendiente.

### Para el texto del skill

1. **M5: la regla que falla en volumen sigue siendo el veredicto de la rama.** Son 17 `regla_fallo` en 16 partidos, sobre 41 lecciones (23 sostuvo):
   - 9 NEUTRO que se quedaron cortos: Feyenoord 1552237:a:2, Toulouse 1552836:a:3, Brighton 1557478:a:3, Porto 1575549:a:3, PAOK 1593366:b:4, OFI 1593371:a:4, Aurora 1645555:a:3, Santa Fe 1651153:a:4 y Once Caldas 1651154:b:3;
   - 4 NEUTRO que eran DESFAVORABLE: Rennes 1552836:b:2, Palace 1557479:a:4, Standard 1558695:a:3 y Villarreal 1570464:b:4;
   - 2 FAVORABLE que fueron NEUTRO por volumen: Twente 1552239:b y Olympiakos 1593367:b:2, los dos acertados por conversión;
   - 2 DESFAVORABLE que fueron parejos: NEC 1552239:a:4 y Atlas 1651506:a:4.

   El NEUTRO es el refugio, como el 24/11. La banda de «parejo» se mide (§4), no se escribe.
2. **La vulnerabilidad que escribe el M1 tiene que entrar en la razón de la rama como lo que concede: 3 partidos.** Lyon 1552833:a:3 (línea de tres sin rodaje: dos errores de central), Ajax 1552237:b (el medio sin Mokio: el 1-1 nació de la pérdida en la salida) y Arsenal 1557477:a:2 (doble pivote nuevo: el 1-2). Es la v1.10 («cuánto concede») atada al M1. **Aclaración propuesta:** la vulnerabilidad del M1 es el primer renglón de lo que la rama concede. En el espejo, Monaco 1552833:b tenía nombrada la presión sobre esa salida y no subió la rama, cuando la v1.8 dice que con la vía nombrada el mismatch contra una línea nueva la sube.
3. **Veredicto con condición: la regla quedó partida, sin material para cambiarla.** En Fortuna 1552241:a:5 y Fulham 1557481:a:3 se publicó la línea favorable con la contraria escrita, y se jugó la contraria (mal aplicadas). En Porto 1575549:a:3 se publicó la menos favorable, la condición se cumplió y la rama era FAVORABLE. En Once Caldas 1651154:b:3 la rama fue FAVORABLE pero no por la condición. Esto suma al candidato «con la condición sostenida, manda la condición».

## 4. Candidatos a medir y casos sueltos

**Números (sin backtest no entran):**
- **La banda de «parejo» del M5**: 17 casos nuevos, sobre todo NEUTRO cortos.
- **Cuando el xG y los remates en el área divergen**, qué decide el veredicto. Arsenal 1557477:a:3 tuvo remates parejos con el doble de xG (segundo partido seguido); en Aurora 1645555:a:3 y The Strongest 1645555:b:5 fue al revés, 11 contra 3 en el área con el xG parejo. La regla dice «dentro del área primero», pero no si se cuenta en remates o en xG.

**Casos sueltos que merecen seguirse:**
- **Penales con la base corta.** El que pateó estaba fuera de la lista: Paixão, extremo titular (Marseille 1552829:b), y Eggestein, pivote goleador de la temporada (Freiburg 1575233:a:4). Son 2 casos, quizá 3 con Bolívar 1645556:a:3, donde no consta la base. Candidato: sumar al goleador de la temporada que esté en el once. Mal aplicadas de orden: Fulham 1557481:a:5 (el primero estaba en el banco) y Leipzig 1575233:b:4 (orden no fijado escrito como condicional).
- **El de la lista que recibe la falta no patea**: Villarreal 1570464:b:5, un caso más para el candidato abierto.
- **«Un 1-0 no prueba una ventaja amplia» (pregunta 6)**: Freiburg 1575233:b:6, probado por un 1-0 ampliado, no sostuvo un 2-0 de 50 minutos. Es el segundo caso (el primero fue Instituto).
- **El seguro «sin» impide un FAVORABLE persiguiendo**: Atlas 1651506:a:4 va en contra (con el seguro «sin», persiguió parejo, 2,12 contra 2,08).
- **Fatiga sin dato de rotación**: bajó un veredicto en STVV 1558696:a:5 y en Always Ready 1645556:b:3, y en los dos falló. Son 2 partidos.
- **Renglón 6 con el doble pivote** (Brugge y Genk) y **renglón 8 con todos los que llegan al rebote** (Standard 1558695:a:5).
- **El plan de cambios con el DT suspendido**, en dos variantes como la caja del EFE: AEK 1593366:a:6.
- **El 9 rival en el córner** (quién lo marca): Palace 1557479:a. En la pelota parada, la referencia de área y no solo los centrales: Leverkusen 1575230:b:4.
- **Referencia de volumen de un solo antecedente**: Deportivo 1570465:a:4 cita «el 0,27 del antecedente 1570453». La rama se sostuvo, pero la referencia no viaja (M5).

## 5. Incidencias de la app

- **Jev etiquetó 8 de 160 lecciones** (todas `lectura`). Vuelve a etiquetar algo desde la caída del 21/11, pero poco. De las 8, 2 son lecciones donde la regla se sostuvo (Palace 1557479:a, Sevilla 1570471:b) y 1 donde la regla falló sin error de lectura (Hull 1557479:b).
- **El once tardío y el grid corregido después del pitazo**, en 4 partidos: Olympiakos 1593367:b:3 y Nacional 1651153:b:3 (la API corrigió el grid tras el pitazo; 1651153:b:3 se clasificó `insumo`), Gent 1558694:b:2 (DTP-REHACER tardío) y Eyüpspor 1584478:a:4 (el sistema real no era el de la apertura). En los cuatro, el cierre distinguió bien la capa de nombres caída de la estructural (Santa Fe 1651153:a:3).
- **No hay lecciones sin parte ni casos de identidad** en este tramo.
