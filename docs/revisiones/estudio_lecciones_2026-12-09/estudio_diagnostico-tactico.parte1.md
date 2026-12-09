# DTP v1.10 · lecciones pendientes del 24 al 27/11/2026 (tramo 1)

**Insumo:** 160 lecciones de 38 partidos (49 del 24/11, 62 del 25/11, 23 del 26/11 y 26 del 27/11). Todas son posteriores a la subida de la v1.10 (24/11) y ninguna está en cuarentena. **3 lecciones de 1 partido son de copa** (Real Potosí–Always Ready 1650231, Copa de la División Profesional): enseñan, pero no acreditan. Quedan **157 acreditables de 37 partidos**. La clasificación por lección está en `clasif_diagnostico-tactico.1.json`, en el orden de la entrada.

## 1. Conteo

| Clase | Todas (160) | Sin copa (157) | Copa (3) |
|---|---|---|---|
| regla_sostuvo | 89 | 88 | 1 |
| mal_aplicada | 42 | 40 | 2 |
| regla_fallo | 21 | 21 | 0 |
| insumo | 4 | 4 | 0 |
| imprevisto | 0 | 0 | 0 |
| otro_skill | 0 | 0 | 0 |
| no_dice | 4 | 4 | 0 |

Por veredicto del lado: acierto 89 (58 sostuvo), parcial 14 (6), fallo 57 (25 sostuvo, 20 mal aplicadas, 9 fallaron, 3 insumo).

La proporción mejora un poco frente al 24/11: 56 % de lecciones sostuvo (antes 55 %), y **2 mal aplicadas por cada regla que falla** (42 contra 21; antes 1,9). Lo que domina sigue siendo no cumplir lo escrito.

## 2. Por regla normalizada × clase

| Regla | n | partidos | sostuvo | mal aplic. | falló | insumo | no dice |
|---|---|---|---|---|---|---|---|
| M5 · veredicto contra lo concedido | 44 | 30 | 27 | 2 | 13 | 2 | 0 |
| M2 · banco ofensivo (renglón 9) | 11 | 11 | **11** | 0 | 0 | 0 | 0 |
| Checklist del bloque · pregunta 6 / vida útil | 11 | 10 | 9 | 1 | 0 | 0 | 1 |
| MECANISMO-ABIERTO | 10 | 10 | **10** | 0 | 0 | 0 | 0 |
| M2 · ejecutor de penales | 10 | 9 | 8 | 2 | 0 | 0 | 0 |
| M3 · rearme (línea, doble pivote, contenedor) | 9 | 8 | 2 | **5** | 0 | 0 | 2 |
| M2 · condición escribe su contrario | 8 | 7 | 1 | 4 | 3 | 0 | 0 |
| M2 · pelota parada (materia, el que cede) | 7 | 6 | 4 | 2 | 1 | 0 | 0 |
| viasGol · renglón 6 (figurar en otro renglón) | 6 | 6 | 0 | **6** | 0 | 0 | 0 |
| viasGol · lista de salida (otros renglones) | 6 | 5 | 6 | 0 | 0 | 0 | 0 |
| M2 · vía de expulsión con toda la línea | 6 | 6 | 1 | 4 (1 copa) | 1 | 0 | 0 |
| M2 · la vía sobrevive a los cambios | 4 | 4 | 2 | 1 | 1 | 0 | 0 |
| M2 · ramas por número | 4 | 3 | 1 | 2 | 0 | 0 | 1 |
| viasGol · renglón 7 media distancia | 3 | 3 | 0 | 3 (1 copa) | 0 | 0 | 0 |
| Resto (16 reglas con 1-2 lecciones) | 21 | — | 7 | 10 | 3 | 2 | 0 |

**Lo que funciona:** el banco de `bancoProbable` sostuvo **11 de 11** en 11 partidos: ninguna lección cobra el minuto fijo ni el «solo persiguiendo». También se sostienen enteros MECANISMO-ABIERTO (10 de 10) y la pregunta 6 con `sostuvoArquero` (Porto, Liverpool, Cruzeiro, Willem II, Brest y Always Ready, este de copa). Los penales sostuvieron 8 de 10, incluido el tercer nombre «si entra» en PSG, Roma y Barcelona SC.

## 3. Lo nuevo de la v1.10: ¿se cumplió?, ¿funcionó?

1. **El veredicto apoyado en el nivel o la contra dice cuánto concede mientras espera.** Se cumplió y sostuvo en City 1635692:a:5 y Fenerbahçe 1635724:b:2. No se cumplió en PSG 1635703:a, donde la superioridad en el medio contra la marca individual no dijo cuánto robaba Roma, y se perdió la rama: 1,81 contra 2,71. En São Paulo 1492478:a:4 la razón decía «Remo cede y concede volumen», que es justo la señal que la v1.6 descarta. **Primer caso de lo que la tumbaría:** Porto 1635663:b:3 escribió cuánto concedía y aun así el FAVORABLE fue NEUTRO por volumen. Un caso de tres.
2. **Renglón 6: figurar en otro renglón no saca a nadie de este.** No se cumple: **6 mal aplicadas en 6 partidos**, todas después de la v1.10. Dortmund 1635611:b: el central de la línea de tres que sale conduciendo. Como 1635649:a:2: el pivote seguro, nombrado solo en la segunda jugada. Napoli 1635692:b:6: Lang, nombrado en la transición. Roma 1635703:b:2: Hermoso, nombrado solo en la pelota parada. Boca 1649565:a:5: el lateral del otro carril. Brest 1552830:a:2: Zogbe, centrador, que es el caso literal de la regla. En los seis marcó o asistió el que había quedado fuera. **La regla describe lo que pasa; la frase no cambió la conducta.**
3. **La pregunta 5 con el DT de hoy:** ninguna lección la toca. No se puede juzgar.
4. **El rearme del doble pivote o del contenedor (regla nueva).** La regla describió lo que pasó: hubo concesión poco después del rearme en Villa 1635667:a:6 (3'), Stuttgart 1635673:b:3 (3', declarado), Levante 1570468:a:3 (16'), Gladbach 1575237:b:3 (1' y 8') y Brujas 1635642:a:4. Madrid 1635715:a:6 rearmó sin costo, lo que confirma que es vía y no certeza. Pero el análisis **no la cumple**: 5 mal aplicadas en 5 partidos (Villa, Madrid, Levante, Gladbach y Bremen 1575237:a:2) no escribieron quién queda de seguro, o la ataron a la ventana del 65 al 80' que la regla quitó. Shakhtar 1635724:a:5 y Medellín 1650516:b:4 no la ponen a prueba.
5. **Candidatos:**
   - «Con la condición sostenida por el propio parte, manda la condición»: **llega a 3** con Fluminense 1492475:a:3, donde el TDE de Cruzeiro escribía su ventaja «en su plan», sin correr. Antes eran Köln y Excelsior.
   - «El seguro "sin" impide un FAVORABLE persiguiendo»: un caso a favor, Viking 1635625:b:2, y otro en contra, Groningen 1552238:a, con 2,57 contra 0,55 persiguiendo. Atlas 1651505:b, NEUTRO con el seguro «sin» que fue DESFAVORABLE, va a favor con reserva.
   - «El segundo de la lista de penales recibe la falta»: en Toluca 1651505:a:4 pateó el segundo y la falta fue sobre el tercero. No lo apoya.

## 4. Patrones con material (≥ 3 partidos)

### Para la app

- **Cruce de la lista de salida contra el once (renglones 6 y 7).** Son 6 partidos del renglón 6 (§3.2) más 3 del renglón 7, la media distancia con todos sus rematadores: Arsenal 1635611:a:4 (Gyökeres), Toluca 1651505:a:3 (Helinho, extremo a pie cambiado) y Real Potosí 1650231:a:4 (copa). En total, **9 partidos donde marcó o pateó alguien del once que estaba en otro renglón o en ninguno**. Propuesta para el recibo: un aviso cuando un titular de banda, de segunda línea o del doble pivote no figura en el 6, y cuando un titular con remates de afuera en la temporada no figura en el 7.
- **`m3.quedaAtras` por rama, con el rearme del medio.** Hay 5 mal aplicadas en 5 partidos (§3.4), y era la misma petición del 24/11, que sigue sin campo.
- **La línea contraria como campo, y que el recibo frene.** El veredicto con condición del rival no publicó la línea menos favorable en **4 partidos**: Dortmund 1635611:b:2, donde la razón decía «manda la menos favorable» y se publicó NEUTRO; Stuttgart 1635673:b:2; Shakhtar 1635724:a:3; y Bremen 1575237:a. En los cuatro se jugó la línea menos favorable. Sigue pendiente desde el 24/11.
- **Las piezas de cada línea con amarillas, en los insumos del DTP, y la rama con uno menos o uno más.** La vía de expulsión nombró al que estaba al borde del ciclo y no a la línea en Stuttgart 1635673:b:4, Villarreal 1635728:b:4, Man United 1635735:b:4 (Tielemans, del doble pivote) y Real Potosí 1650231:a:5 (copa). Además, con la vía de expulsión nombrada y cumplida, la rama no escribió su línea con número distinto en Cruzeiro 1492475:b:3 (uno menos) ni en América 1651503:b:3 (uno más, con la expulsión rival nombrada en el M2 del propio parte). Son 6 partidos.
- **El grid corregido después del pitazo** sigue siendo el insumo dominante, en 6 partidos (Chapecoense 1492472, PSG–Roma 1635703:a:3, Sporting 1635735:a:4, Santa Fe 1650515:b:3, São Paulo–Remo 1492478). Las lecciones lo cobran bien como apertura caída.

### Para el texto del skill

- **M5: el NEUTRO-refugio sigue, pero el volumen de fallos baja.** Hay 13 `regla_fallo` en 44 lecciones del M5 (30 %, contra 42 % el 24/11). Nueve son NEUTRO que el volumen resolvió:
  - hacia FAVORABLE: Arsenal 1635611:a:3, Slavia 1635728:a:4, Groningen 1552238:a y Roma 1635703:b;
  - hacia DESFAVORABLE: LASK 1635641:b, Palmeiras 1492472:b:4, Villarreal 1635728:b:3, Cruzeiro 1492475:b:4 y Atlas 1651505:b.

  Los otros son dos FAVORABLE de más (Porto, Bologna 1550216:b) y dos DESFAVORABLE de más (Feyenoord 1635663:a:2, Barcelona SC 1639789:a:2). Es la banda de «parejo» y va a medición (§5). Una aclaración sin número que sale de LASK y de Atlas: **un NEUTRO que se apoya solo en una vía condicional o en el remate de afuera contra un bloque que no cede es una rama sin vía**, y la v1.7 ya dice que esa rama es DESFAVORABLE.
- **La línea menos favorable, partida otra vez.** Acertó en los 4 partidos donde no se cumplió (arriba) y dejó corta la rama en 4: Roma 1635703:b, Santa Fe 1650515:a:3, Forest 1557485:a:4 y Fluminense 1492475:a:3. En los cuatro, la condición del rival se dio o el parte la sostenía. Con Fluminense, el candidato de la condición sostenida por el propio parte llega a 3. **Propuesta:** subirlo a regla en la próxima revisión, acotado a una condición sostenida por un hecho nombrado en el parte (el TDE del rival, la conducta repetida del DT). Santa Fe y Forest no lo cumplen: la condición se dio, pero el parte no la sostenía.
- **La vía que depende de una pieza escribe su heredero también igualado.** La v1.8 lo pide solo persiguiendo:
  - Bologna 1550216:b y :b:3: la pelota parada de Bernardeschi se fue con él al 56', con el partido igualado;
  - Kortrijk 1558692:b: la transición de Ambrose desapareció cuando salió al descanso, y decidieron los renglones secundarios;
  - Bayern–Köln 1575221:a:5, del estudio anterior.

  Son 3 partidos, y en persiguiendo se cumplió (Shakhtar 1635724:a:4) o no (Villa 1635667:a:5). **Propuesta de aclaración:** «en todas las ramas», sin minuto.

## 5. Candidatos a medir y casos sueltos

**A medir (números, sin backtest no entran):**
- **La banda de «parejo» del M5**: 13 `regla_fallo` y 2 de insumo en esta ventana. Ya tiene su plan en DTP_v1.10_propuesta §6, que sigue sin correrse.
- **Lectura (d) del mismo plan**, que separa los veredictos apoyados en el nivel o la contra: Porto es el primer FAVORABLE que escribió cuánto concedía y falló por volumen.
- **La vida útil de 55-65 minutos del improvisado**: Willem II 1552238:b:2 sostuvo del 38' al 90+3', pero con `sostuvoArquero` (8 atajadas). No la refuta.

**Casos sueltos que merecen seguirse (menos de 3 partidos):**
- El carril «parejo» con un extremo ofensivo cubriendo a un lateral que llega es un segundo mismatch (Sabah 1635718:a:4).
- El renglón 4 no se apaga porque el rival no presione: el saque de puerta y la salida larga del arquero son la vuelta (Groningen 1552238:a:2).
- La marca individual alta que roba en la salida rival: la rama del que cede es FAVORABLE por volumen. Son 3 lecciones, pero de un solo partido (PSG–Roma).
- Un hecho del propio parte sobre un titular (la provocación citada en el bloque D del EFE) como materia de la vía de expulsión (IdV 1639789:b:2, roja directa).
- Pelota parada del que cede con materia del cruce: Santa Fe 1650515:a:5 sacó 7 córners con el 41 % de la pelota y marcó dos. Es un contraejemplo al condicional por defecto.
- Penales mal aplicados, cada uno con su regla escrita: quién patea tras un errado (Sporting 1635735:a:5) y todos los de la base que están en el once, también el que erró (Gladbach 1575237:b).

## 6. Incidencias de la app

1. **Jev volvió a etiquetar.** Etiquetó `lectura` en 13 de los 19 lados de orden 1 con fallo o parcial, cuando el 24/11 estaba caído. En 11 coincide con una mal aplicada o con una regla que falló. En Always Ready 1650231:b (copa) la regla se sostuvo: lo sostuvo el arquero.
2. **Lecciones del lado `a` que hablan del rival:** Galatasaray 1635667:a:5 y :a:6 juzgan la rama y el M3 del Aston Villa.: cuentan como lecciones del foco.
3. **Lille–Bayern 1635682:a:** la pregunta 6 del bloque rival se respondió con un caso de otra pareja central (Upamecano–Tah contra Upamecano–Kim). La app podría marcar `casoBloque` con la línea del caso y compararla contra el once oficial.
4. No se ven errores de identidad ni lecciones sin parte en este tramo.
