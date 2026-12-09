# Estudio de lecciones · sad-analysis v4.8 · tramo 2

186 lecciones, 135 partidos (28/11-08/12/2026), primeros con v4.7 y v4.8. Copa nacional: 23 lecciones, 17 partidos. Veredicto del lado: 100 fallos, 70 aciertos, 16 parciales. Clasificación por la prosa en `clasif_sad-analysis.2.json`.

## 1. Conteo

| clase | total | sin copa | copa |
|---|---:|---:|---:|
| regla_sostuvo | 101 | 87 | 14 |
| regla_fallo | 50 | 45 | 5 |
| mal_aplicada | 25 | 22 | 3 |
| imprevisto | 7 | 7 | 0 |
| insumo | 1 | 1 | 0 |
| otro_skill | 1 (TDE) | 0 | 1 |
| no_dice | 1 | 1 | 0 |

| regla normalizada | n | sostuvo | falló | mal apl. | otra |
|---|---:|---:|---:|---:|---|
| espina · sin hecho contra riesgo alto o extremo → corte (1.6 g/i) | 24 | 16 | 6 | – | 2 imprevisto |
| DESCONFIAR · BURBUJA-DE-UN-PARTIDO (1.7 g) | 22 | 17 | 5 | – | – |
| K-EXTREMO / K-CERCA-EXTREMO (1.7 e) | 21 | 12 | 5 | 3 | 1 insumo |
| espina · «sigue» con hecho contra el riesgo o la tarjeta | 17 | 5 | **10** | 2 | – |
| entrar (6-F) | 16 | 15 | – | – | 1 no_dice |
| FAMILIA-RECORD (1.7 d, j) | 11 | 9 | – | – | 2 imprevisto |
| descarte (6-B) | 10 | – | – | **9** | 1 otro_skill |
| espina · contra la tarjeta débil (paso 3) | 8 | 7 | 1 | – | – |
| copa (6-E) | 8 | 6 | 1 | 1 | – |
| 1X2 · número del mercado o del ciego | 7 | 1 | 4 | 2 | – |
| espina · cero por los dos perfiles DC | 7 | 1 | **5** | 1 | – |
| falsador (6-C) | 6 | 4 | – | 2 | – |
| espina · dos lecturas al otro signo que se excluyen | 5 | – | **5** | – | – |
| espina · tarjeta fuerte (paso 1) | 5 | – | 4 | – | 1 imprevisto |
| resto (marcador, riesgo alto, partido único, DIV, guía 1.6 e) | 19 | 8 | 4 | 5 | 2 imprevisto |

## 2. Lo nuevo de la v4.7 y la v4.8: ¿se cumple y funciona?

**`entrar` (v4.8, 6-F): se cumple y es lo más prometedor de la versión.** El campo se llena y se rehace con la hoja. Hubo «dudo» o «noEntraria» con el elegido sin ganar en 22 partidos (13 con lección propia, p. ej. Celta 1570464, Cruz Azul 1651508, Flamengo 1492484, Napoli 1550225, Leipzig 1575240; 9 citados en otras, p. ej. Real Potosí 1645560, Strasbourg 1552843).

En contra, dos casos: Bayern–Hertha 1648352 (dudo por el volumen de dos partidos) y Man United–Coventry 1557503 (noEntraria por un nivel contaminado de R-KT.2; ganó el favorito). Los dos motivos ya están fuera de la regla (volumen; R-KT.2 lo calcula la app). Mal usado: NADA-EN-JUEGO como hecho del descarte (Recoleta 1632073); motivo disuelto con la hoja y no rehecho (Amed 1584484:a:7). **Reserva:** las lecciones salen sobre todo de fallos; la tasa es el quinto candidato del semáforo (`METODO_APUESTA`), por acierto.

**DESCONFIAR · BURBUJA-DE-UN-PARTIDO (v4.6, reforzada por la (k) de la v4.8): se cumple y funciona.** En 25 lados con la alerta sobre el elegido, el elegido no ganó en 18: 14 de 21 sin copa y 4 de 4 en copa. Ganó en Marseille 1552829, Porto 1575549, Aurora 1645555, Newcastle 1557495, Santos, Frankfurt y LDU. Aparte, con 1X2-CARGA-CONTRA-RIESGO, Gladbach 1648353 subió al lado de la racha sobre la casa (62 contra 60,4: mal aplicada).

La restringida «el otro no gana» falló en Hoffenheim 1575232 (zaga propia rota), Real Potosí 1645560 y Eldense 1651667 (las dos espinas contra el elegido).

**Espina en el extremo y contra el riesgo (v4.4 a v4.6): la regla se aplica; el hecho de la lista es lo que falla.**
- **El corte por defecto (sin hecho) funcionó 16 a 6.** Acierta cuando el rival es muy fuerte (Amed, Monza, NEC, Fortuna, Leeds, Chape, Rizespor). Falla cuando el nivel está a favor de la racha: Erzurumspor 1584479, Brugge 1635699, Trabzonspor 1584481 y Frankfurt.
- **«Sigue» con un hecho de la lista funcionó 5 a 10.** Funcionó con una reserva, una rotación o una baja de nivel A confirmadas: Nacional Potosí 1645554, River 1651630, Oruro 1652888 y Bucaramanga 1653635. Falló con nivel de 0,6 a 0,9 o bajas genéricas, casi siempre a cero: Espanyol 1570467, Alavés 1570473 (tercera vez), Lens 1552837, Vinto 1652889, Bournemouth 1557488, Beşiktaş 1584476. En el extremo, con 1,1 de nivel o más, «sigue» funcionó: Gaziantep 1584480, Eyüpspor 1584478, Barcelona y Benfica 1575547.

**El descarte (v4.6): se escribe, y es lo que peor funciona.** De 10 lecciones, 9 son mal aplicadas (detalle en 3.2).

**El falsador (v4.4 a v4.6): se sostiene.** Sonó tal cual estaba escrito en Bahia 1492471 (gol del suplente), Leverkusen 1575230, Huachipato 1505580, La Serena 1505581, Lille 1552838 y Aston Villa 1557497. Falló dos veces por la redacción: Paris FC 1552841 (el 0-0 por conversión y arquero sin cubrir) y Augsburg 1575244 (cláusula «(1X2)» con autores propios, saltó con dos autogoles).

**v4.7.**
- *(h) riesgo bajo*: el texto ya dice «la racha suele seguir» (Rayo 1651664). Reventaron 3 de las burbujas en riesgo bajo (Macará 1639810, Liverpool 1557480 y Monza 1550224), en línea con «una de cada tres».
- *Prohibiciones*: Liverpool 1557500 pide F3 como hecho (medido 22 de 25: no se toma); Feyenoord 1552251, favorito de 78 % con DIV que perdió, va a la serie (29 de 30); Vinto 1645553:b y Oriente 1652889:b usan la frecuencia propia, que (a) y (c) excluyen.
- *Margen apretado, Sudamérica, perfil DC del rival y las dos mitades*: ninguna lección los pone a prueba (Universitario 1651629, 3-1 con dos penales, es varianza).

**v4.8 (i)-(k).** `separacionLiga`: ninguna lección la cita. (j): los récords de otras familias se sostienen (Bolívar 1645556, Brighton 1557505, Tomayapo 1652888). (k): ver DESCONFIAR.

## 3. Patrones (3+ partidos)

### Para el texto del skill

1. **Dos espinas al otro signo que se excluyen (5 de 5 fallaron, 4 con un empate).** Casos: Kifisia 1593370, Volos 1593372, Mushuc 1639841, Atlético-PR 1492480 y Paris FC 1552841. La (g) y la (i) aplicadas a cada lado por separado dan «gana cada uno». La 1.7 (a) v4.5 ya prohíbe «sigue» en los dos lados a la vez sin un hecho.
   - *Aclarar*: tampoco el corte al otro signo en los dos lados cuando se excluyen. Uno lee `cero`, o la contradicción se declara en la lectura.
   - No mueve números («más empate» ya medido, REVENTON §19.1).
2. **El descarte del empate, con razones que no son hechos (8 partidos).** Casos: Feyenoord 1552237, St. Truiden 1558696, Atlas 1651506, Real Tomayapo 1645559, Palmeiras–Coritiba 1492486, Huachipato 1505580, Fortuna 1552248 y Başakşehir 1584485.
   - Razones: la tabla o «el obligado» (contexto, 6-D); una tendencia («no sostienen ventajas», «los dos reciben»); «no hay hecho que lo empuje» (sirve para no moverlo, no para excluirlo). En Atlas y Başakşehir el parte nombraba el empate como salida de las dos burbujas.
   - *Aclarar en 6-B*: el descarte se sostiene con la misma lista de hechos de 1.6 (a), (c) e (i). Si nada lo excluye, se escribe «descarte débil: ningún hecho lo excluye», sin inventar la razón. Y el empate que la lectura nombra como salida no puede ir de descarte sin declarar la contradicción.
3. **«Sigue» contra el riesgo alto con un hecho genérico (10 de 15 fallaron).** Palace 1557479 (la baja no tocaba las vías del rival), Hoffenheim 1575232 (zaga propia rota), Monaco 1552833 (había 9 de recambio) y los de la sección 2.
   - *Aclarar en (i)*: la baja del rival vale cuando toca la vía de gol del rival o su zaga y la confirma el once, y se pesa contra las bajas propias. El umbral del nivel va a medir (sección 4).
4. **Burbuja en su récord: la (g) la lleva al corte y la (d) dice que se sostiene.** Casos: Rubio Ñu 1632079, Gualberto Villarroel 1645564 y Feyenoord 1552251 (la espina leyó el corte); el 1X2 de Valencia 1570472. El récord se sostuvo en 9 de 11 FAMILIA-RECORD; los dos cortes fueron por dos rojas y por un penal al 90+8.
   - *Aclarar*: con FAMILIA-RECORD en la burbuja que guía, la regla «sin hecho, va con la tarjeta si la tarjeta lee el corte» no rige. La espina no lee el corte sin un hecho.
5. **Los dos perfiles DC alineados como hecho para `cero` contra la tarjeta (5 fallos, 1 acierto).** Fallos: Atlético-MG–Vasco 1492470, Botafogo–Bahia 1492471, Audax–Palestino 1505571, Blooming 1645557 y Remo–Corinthians 1492487 (este, en el marcador). Acierto: Millonarios–América 1651152. Además, Independiente 1651632 tenía los dos perfiles y no los usó (mal aplicada). Los perfiles ya son hecho en (a) y en 6-B, así que esto va a medir.
6. **El hecho que depende del once no se rehízo con la hoja**: Udinese 1550215, Santa Fe–Nacional 1651153, Amed 1584484. Regla escrita (g, i, 6-F): cumplimiento.
7. **Copa con el favorito rotado.** Antequera–Levante 1651659, Reddis–Racing 1651677 y Almería 1651657 tropezaron; Mirandés 1651671 empató con los dos equipos rotados. Fuera de copa, Leipzig 1575240 perdió con siete u ocho rotados.
   - *Aclarar en 6-E 3*: con once de suplentes, la categoría no es hecho para «sigue».

### Para la app

- **Alerta de espinas excluyentes** (patrón 1): se calcula con las dos lecturas y los dos signos. Que el recibo la pida declarada.
- **Descarte débil** (patrón 2): que la app marque `descarte.debil` cuando el menos probable está a pocos puntos del siguiente. El empate en un partido parejo casi siempre lo está. El umbral se fija con backtest.
- **Rotación en la hoja**: titulares de referencia fuera, como dato del parte (Levante, Racing, Leipzig, Mirandés).
- **Recibo que coteje el reventón con la tarjeta** (Rayo 1651664: «riesgo bajo, sigue» con la tarjeta en alto y cambio).

## 4. Candidatos a medir (números: solo con backtest)

- **La diferencia de nivel como hecho en (g) e (i).** «Sigue» funcionó con 1,1 o más y falló con 0,6-0,9. Hay que medir el acierto de «sigue» por tramo de `rival.aFavor`.
- **Corte a cero contra el otro signo** en las rachas de un partido y con las dos burbujas en riesgo. Muchos cortes fueron a cero: Independiente, Espanyol, Getafe, Beşiktaş, Vinto–Oriente, Guaraní, Chivas, City y Forest. Es el mismo candidato del 17/11, todavía abierto.
- **Los perfiles DC alineados contra una racha de un partido en riesgo muy alto** (patrón 5; 3 de los 5 fallos son de Brasil).
- **La tarjeta fuerte sobre una racha de un partido**: Macará 1639810, Monza 1550224 y Liverpool 1557500. Es el paso 1 contra la (k).
- **El partido único con prórroga como hecho para `cero`**: falló en Bochum 1648354 (dos lados) y Almería 1651657, y se cumplió en Zamora 1651682. El empate con 4 puntos más de Leverkusen 1648351 se cumplió.
- **El ciego contra el publicado**: a favor del ciego Liverpool 1557480, Rosario 1651631, Levante, Napoli y otros; en contra Barcelona 1570465, Bayern–Hertha, Táchira 1653792. DEUDA 42, por acierto.
- **DIV-MOTOR-MERCADO como aviso de tropiezo** (Feyenoord 1552251); acierto del descarte, empate contra lado.

## 5. Casos sueltos que vale seguir

Suplente con «gol o asistencia» en el falsador (Leverkusen 1575230); rama de goleada frenada por un expulsado (Toulouse–PSG 1552844); rama SOB del TDE rival no nombrada (Villarreal 1570482:a:5); descarte que niega una vía del DTP (Millonarios 1651156); «delta sin noticia» sin cruzar las dudas propias (Macará 1639810); banco del favorito según el marcador (Cartagena–Elche 1651668, TDE); debut de DT como hecho (Union 1575245, ya en 1.6 c). Espina contra el elegido: 7 aciertos y 7 fallos, no separa.

## 6. Incidencias de la app

1. **Cuarentena automática por el DT**: Utrecht 1552235:b (un interino en su primer partido; la lección es insumo) y Atlético Paso 1651661:a.
2. **K-CERCA-EXTREMO sobre una base mínima** (Antequera 1651659:a:4: burbuja de un partido, base de 14 con 10 amistosos, liga fuera del padrón): pedir historia mínima.
3. **El veredicto cuenta la restringida de DESCONFIAR como cumplida cuando gana el elegido** (Santos 1492488, LDU 1639814, Frankfurt 1575243). La alerta se mide por el resultado del elegido.
4. **Jev** etiquetó 7 de 186 (sigue la incidencia del 24/11).
5. **Vocabulario viejo**: Udinese 1550215 pide `neutra` (prohibida desde v4.4); NEC 1552239 cita una lección (1552229:a:7) como regla.
6. **Sin `reglaTocada`** (5): 1651668:b:7, 1557489:b:5, 1651156:b, 1552844:a:6, 1570482:a:5.
7. **Insumo**: el once de la API (Boca 1652887) no mostró la línea de cinco rival.
