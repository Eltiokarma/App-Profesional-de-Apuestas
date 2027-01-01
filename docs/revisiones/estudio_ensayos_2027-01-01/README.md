# ¿El partido se dio por la razón que contó el ensayo? — 01/01/2027

> **Estado: DIAGNÓSTICO.** No se cambió ningún skill, regla, encargo ni número, y
> no se depositó nada en la app. Son 30 partidos: no prueban ninguna regla. Todo
> lo que sigue es candidato. Se juzga por acierto.

## 1. Resumen

**La razón del ensayo se cumplió en 13 de los 30 partidos, casi igual en los
acertados que en los fallados.**

| | Se cumplió la razón | No se cumplió | Sin datos |
|---|---:|---:|---:|
| 15 acertados | 7 | 8 (de suerte) | 0 |
| 15 fallados | 6 (el resultado no acompañó) | 8 | 1 |

- **Acertar la conclusión no dice que el ensayo leyó bien.** En ocho de los
  quince aciertos el partido fue por otro lado. De los siete que se dieron por
  su razón, tres fueron a medias (Union–Brujas, Casa Pia–Famalicão,
  Athletic–Betis).
- **Lo que separa es de qué está hecha la razón, pero separa si se cumple, no si
  se acierta.** El cruce concreto (quién ataca a quién y por dónde) se cumplió en
  7 de 10. Las bajas o la línea sin rodaje del rival, en 4 de 12. El historial
  («no gana fuera», «no marca en casa»), en 2 de 8. Los tres tipos quedaron
  mitad aciertos y mitad fallos.
- **Qué skill aporta.** El DTP pone los cruces, que son las razones que más se
  cumplen. Las que menos se cumplen son las del EFE cuando van sin un cruce:
  rachas de sede, ventajas sostenidas, calendario. El TDE no dio la razón
  principal de ningún ensayo.
- **El ensayo no contradice a su DTP; a veces va más allá.** En ninguno de los
  58 elegibles el DTP estaba en contra del lado de la conclusión. En 10 de los 30
  era neutro para los dos equipos y la conclusión salió de otra parte: 5
  acertaron y 5 fallaron, y la razón se cumplió en 3.
- **La única señal de los 58 que llama la atención** es la conclusión contra el
  propio número: acertó 1 de 5, contra 41 de 53 en el resto. Son cinco casos y
  sale de mirar casi treinta señales; puede ser azar.
- **En los 15 fallos el freno ya estaba escrito**: el parte traía un dato en
  contra que pesó de menos. Pero los acertados también
  traían el suyo: escribir el freno no separa, habría que responderlo.

**Cinco candidatos** (§6): declarar la razón y cómo se vería cumplida; pedir un
hecho de hoy a la conclusión contra el número; no apoyarse solo en el historial;
cruzar la línea nueva del rival con la propia; responder el freno antes de decir
«gana X».

**Autopsia nocturna** (§7): sumar una sola pregunta, «¿se dio por la razón del
ensayo?», con pocas fichas de sad-analysis y sin cargar su `reglas.yaml`.

## 2. La muestra

La regla se fijó antes de leer ningún ensayo.

- **Universo**: partidos finalizados con pitazo desde el 20/12/2026 (05:00 UTC),
  parte creado antes del pitazo y conclusión escrita por el analista.
- **Sorteo**: 15 al azar entre los acertados y 15 entre los fallados, con semilla
  20270101 sobre los ids ordenados. El orden de lectura se barajó con la misma
  semilla.

| | Partidos |
|---|---:|
| Partes desde el 20/12 | 93 |
| Sin jugar todavía | 1 |
| Sin conclusión del analista | 28 |
| De esos, con una reconstruida después (fuera) | 22 |
| Con conclusión del analista | 64 |
| «No ir» (fuera) | 2 |
| Copa nacional, fuera de toda métrica (2 aciertos y 2 fallos) | 4 |
| **Elegibles** | **58: 42 acertados (72 %) y 16 fallados** |

Los fallados de la muestra son 15 de los 16 que había.

**La muestra está mitad y mitad a propósito: sus porcentajes de acierto no dicen
cuánto acierta la app.** Para eso están los 58:

| Conclusión | Acertó | Lo que esperaba su propio número |
|---|---:|---:|
| «X no gana» | 32 de 41 (78 %) | 29,6 |
| «Gana X» | 10 de 17 (59 %) | 11,6 |
| Total | 42 de 58 | 41,2 |

«X no gana» acierta más porque cubre dos resultados. En total la conclusión
acierta lo que ya esperaba el número del parte. «Con todo» no se usó ninguna vez,
así que lo que pide el punto 52 de la deuda (si acierta más que «gana») todavía
no se puede medir.

## 3. Los 30 partidos

- **Cruce**: una vía concreta de un equipo contra un punto del otro.
- **Línea o bajas**: la razón es lo que le falta o estrena el rival, o su cansancio.
- **Historial**: la razón es un registro (sede, racha, ventajas).
- † la ficha no estaba entre las selladas de ese parte; la asigné por el texto.
- ‡ el resultado se filtró antes de la nota (ver §8).

### Los 15 acertados

| Partido (id) | Conclusión | Final | Razón principal y datos (antes del resultado) | Tipo · fichas | Clasificación y cómo se dio |
|---|---|---|---|---|---|
| Estoril–Alverca (1575583) | Estoril no gana | 1-1 | La línea de tres nueva del Estoril (sin Ferro) no sale ante la presión de Alverca. *Datos:* trío sin partidos; 9 goles en 15; perdió 4 de 6 | línea o bajas · EFE-AL-EJE-anuncia, DTP-M2-viasGol-renglon4, SAD-1.6-p1-tarjeta-fuerte | **acertó de suerte.** La línea nueva no se rompió; Estoril iba ganando al 57' |
| Getafe–Levante (1570498) | Levante no gana | 1-0 | Levante no gana de visita ni sostiene ventajas; Getafe cerrado con cinco. *Datos:* 0 de 8 salidas; 3-0 perdido; sin Requena | historial · EFE-E-sin-ganar, EFE-D3-niveles | **acertó por su razón.** Levante: 5 remates y 0,22 de xG |
| Santa Clara–Vitória (1575579) | Vitória no gana | 1-1 | Vitória no gana fuera y estrena DT de visita, con una sola vía. *Datos:* 0 victorias de visita; DT de 11 días | historial · EFE-E-sin-ganar†, EFE-AL-T54 | **acertó de suerte.** Vitória ganó del 63' al 96' con más xG (2,65 a 2,04); empate de penal |
| Tottenham–Brighton (1557546) | Tottenham no gana | 1-1 | Tottenham rota cinco con un medio nuevo contra un Brighton entero y mejor. *Datos:* 5 cambios; Maddison y Solanke al banco; 4-0 y 4-0 | línea o bajas · SAD-1.6-espina-hecho-rotacion-descanso, DTP-M2-viasGol-renglon6 | **acertó de suerte.** El medio rotado marcó al 4' y el Tottenham tuvo más xG (2,24 a 1,30) |
| Union SG–Brujas (1558712)‡ | Brujas no gana | 2-2 | La Union corre a la espalda de los laterales altos del Brujas, y no pierde en casa. *Datos:* 32 de local sin perder; goles en Sclessin y Liverpool | cruce · DTP-M2-viasGol-renglon3, SAD-1.7h-riesgo-bajo | **acertó por su razón.** A medias: 23 remates a 6, pero los goles fueron de media distancia |
| Olympiakos–AEK (1593376) | AEK no gana | 1-1 | Olympiakos con su once de gala y fresco; AEK, tercer partido en ocho días. *Datos:* 9 de 10 ganados; calendario AEK | línea o bajas · EFE-E-calendario, DTP-M6-fatiga | **acertó de suerte.** El AEK «cansado» tuvo 54 % de la pelota y empató al 90+7 |
| Casa Pia–Famalicão (1575582) | Casa Pia no gana | 2-2 | Casa Pia, mismo ataque que no ganó en casa. *Datos:* 1 de 21 pts de local; 9 titular sin goles | historial · EFE-E-sin-ganar | **acertó por su razón.** A medias: 21 remates y poca conversión; marcaron los dos rivales nombrados |
| Marítimo–Braga (1575586) | Marítimo no gana | 0-2 | Horta y Pau Victor entre líneas contra un doble pivote rearmado. *Datos:* sin ganar en liga desde la 2.ª; 0,74 de nivel | cruce · DTP-M2-viasGol-renglon6, SAD-1.6-espina-hecho-nivel-a-favor | **acertó de suerte.** Ganó Braga, pero a la contra y desde el banco, ya sin Horta |
| Atalanta–Napoli (1550239) | Napoli no gana (contra el número) | 2-2 | Napoli sin sus dos centrales ni De Bruyne contra el juego interior de Atalanta. *Datos:* línea con 1 partido junta; ocho bajas; Atalanta 9 sin perder | línea o bajas · EFE-AL-EJE-anuncia, EFE-F3-anuncia-zona, DTP-M2-viasGol-renglon1 | **acertó de suerte.** El Napoli «improvisado» estuvo arriba dos veces, con 15 remates en el área |
| Leuven–Westerlo (1558722) | Westerlo no gana | 0-0 | Westerlo repite una línea con un partido junta contra Balikwisha y Addai. *Datos:* 4 derrotas de visita; 23 remates concedidos ante Gent | línea o bajas · EFE-AL-EJE-anuncia, DTP-M2-viasGol-renglon3, SAD-6B-dc-alineados | **acertó de suerte.** La vía de Balikwisha y Addai no dio nada; las claras fueron de Westerlo |
| Newcastle–Forest (1557545) | Forest no gana | 2-2 | Forest no gana fuera ni sostiene ventajas ni descuenta. *Datos:* 1 de 9; 7 sin ganar; 3 ventajas perdidas | historial · EFE-E-sin-ganar†, EFE-D3-niveles | **acertó de suerte.** El Forest «que no descuenta fuera» remontó un 0-2 con 22 remates |
| Athletic–Betis (1570494) | Betis no gana | 2-1 | Betis sin cinco hombres del medio contra el once entero del Athletic. *Datos:* Antony, Fornals, Ceballos, Lo Celso, V. Gómez | línea o bajas · EFE-F3-anuncia-zona, DTP-M2-viasGol-renglon3 | **acertó por su razón.** A medias: remontó con diez desde el 44', con gol de Nico Williams |
| Benfica–Sporting CP (1575581) | Sporting CP no gana | 3-1 | Un medio de central (Felicíssimo) ante Pavlidis y los laterales altos del Sporting. *Datos:* línea sin partidos juntos; banco largo | cruce · DTP-M2-mismatch-reconvertido, DTP-M2-viasGol-renglon3 | **acertó por su razón.** Pavlidis, Prestianni y el banco; 12 remates en el área a 6 |
| Sporting CP–Estoril (1575580) | gana Sporting CP | 3-1 | Sporting encierra a un bloque de cinco sin rodaje del colista. *Datos:* 0 de 6 fuera; línea con 1 partido; 8 goles en 13 | cruce · DTP-CHK-improvisado-no-atacado, EFE-E-sin-ganar† | **acertó por su razón.** 19 remates y 2,23 de xG, aunque recibió primero |
| Coventry–Brentford (1557538) | Coventry no gana | 1-3 | Con el Coventry de cuatro el partido se abre para Anthony, Schade y Thiago en el área. *Datos:* 37 goles recibidos en 17; 9 reconvertido; sin Yirenkyi | cruce · DTP-M2-viasGol-renglon3, DTP-M2-viasGol-renglon1 | **acertó por su razón.** Anthony y Thiago, los nombrados; 2,72 de xG |

### Los 15 fallados

| Partido (id) | Conclusión | Final | Razón principal y datos (antes del resultado) | Tipo · fichas | Clasificación y cómo se dio |
|---|---|---|---|---|---|
| Brujas–Charleroi (1558717) | gana Brujas | 2-2 | Brujas remata centros (Seys, Forbs) y córners en la zona donde Charleroi recibió ante Genk. *Datos:* 2 de 12 pts; 2 goles sin marca en Genk; Tresoldi 17 goles | cruce · DTP-M2-viasGol-renglon1, DTP-M2-viasGol-renglon6 | **razón cumplida, resultado no.** Se puso 2-0 por la vía escrita (Seys y un penal); Charleroi remató 20 veces y empató a la contra |
| Crystal Palace–Arsenal (1557529) | gana Arsenal | 1-1 | Arsenal hiere de pelota parada a un Palace que recibió así dos goles y va sin Mateta. *Datos:* 2 goles en Sunderland; baja de Mateta y Chilwell | cruce · DTP-M2-viasGol-renglon2-origen, EFE-F3-anuncia-zona† | **sin datos para saberlo.** Sin crónica no se sabe por qué vía llegó el gol del 71'; Palace empató al 80' |
| Newcastle–Man City (1557535) | Man City no gana (contra el número) | 1-2 | Barnes a la espalda de los laterales del City, que pierde la ventaja de visita. *Datos:* Barnes 4 partidos marcando; 3 de 3 ventajas perdidas | cruce · DTP-M2-viasGol-renglon3, EFE-D3-niveles | **falló la razón.** Barnes no marcó; el City perdió la ventaja y la recuperó en tres minutos |
| Schalke–Gladbach (1575263) | Schalke no gana (contra el número) | 2-1 | Schalke no marca en casa y Gladbach marca en todas sus salidas. *Datos:* 0 goles en 6 de local; Gladbach 7 salidas marcando | historial · EFE-E-sin-ganar, SAD-1.7i-separacion | **falló la razón.** Schalke «no marca en casa» y marcó dos (30' y 90+4); Gladbach, 22 remates |
| Anderlecht–STVV (1558716) | gana Anderlecht | 2-2 | Anderlecht llega en forma y sostiene ventajas; STVV no. *Datos:* 4 sin perder; 3 ventajas sostenidas; STVV perdió 2 | historial · EFE-D3-niveles, SAD-1.7h-riesgo-bajo | **falló la razón.** Anderlecht «sostiene ventajas» y perdió dos; empató un suplente de córner |
| Chelsea–Aston Villa (1557521)‡ | Aston Villa no gana | 0-2 | Villa sin Lindelöf ni Goretzka: pareja central nueva contra los centros de Neto. *Datos:* dos bajas del eje; no gana 56 % de visita | línea o bajas · EFE-F3-anuncia-zona†, EFE-AL-EJE-anuncia, DTP-M2-viasGol-renglon1 | **falló la razón.** La zaga nueva del Villa aguantó 19 remates y ganó por la banda de Gusto |
| Genk–Lommel (1558718) | gana Genk | 0-1 | Genk centra al segundo palo contra un Lommel que concede mucho y rearma la defensa. *Datos:* más de 2 xG en contra por partido en 10; zaga nueva | cruce · DTP-M2-viasGol-renglon6, EFE-AL-EJE-anuncia | **razón cumplida, resultado no.** Genk: 22 remates, 16 en el área, tres goles anulados; perdió por un penal |
| Mechelen–Zulte Waregem (1558721) | Mechelen no gana | 2-1 | Mechelen sale con carrileros que no defienden contra la transición de Hedl y Aké. *Datos:* línea improvisada; 12 goles de Zulte en 5; 1 de 15 pts | línea o bajas · DTP-M2-viasGol-renglon3, EFE-F3-anuncia-zona† | **falló la razón.** Los carrileros «que no defienden» dieron gol y asistencia |
| Ipswich–Brentford (1557533) | gana Brentford | 0-0 | Ipswich con interino debutante y sin su contenedor contra la transición de Brentford. *Datos:* 10 sin ganar; 11 goles en los primeros 15'; 4 derrotas | línea o bajas · EFE-AL-T54, DTP-M2-viasGol-renglon3, SAD-1.7h-riesgo-bajo | **falló la razón.** Brentford, un remate al arco; Ipswich tuvo más xG (1,42 a 1,01) |
| Westerlo–Gent (1558715)‡ | Westerlo no gana | 3-2 | Westerlo, seis derrotas, con una línea nueva contra la transición del Gent. *Datos:* línea rehecha; 5 desventajas sin recuperar; 22 cruces | línea o bajas · EFE-AL-EJE-anuncia, DTP-M2-viasGol-renglon3, SAD-1.6-p1-tarjeta-fuerte | **razón cumplida, resultado no.** Gent: 23 remates, 18 en el área, 3,31 de xG; nueve atajadas del arquero |
| Genoa–Udinese (1550242) | Udinese no gana | 0-2 | Udinese no gana fuera y Genoa casi no pierde en casa. *Datos:* 7 visitas sin ganar; local no pierde 70 % | historial · SAD-6B-dc-alineados, EFE-E-sin-ganar | **falló la razón.** Genoa, 0,35 de xG; los goles, por el carril de Ehizibue y desde el banco |
| Man United–Forest (1557534)‡ | Man United no gana (contra el número) | 2-0 | El Forest cede la pelota y sale a la espalda de los laterales y de una pareja central improvisada. *Datos:* Shaw de central; así ganó a City, Chelsea y Everton | cruce · DTP-M2-viasGol-renglon3, EFE-AL-EJE-anuncia | **razón cumplida, resultado no.** A medias: Forest con más xG (1,08 a 0,66) y nueve remates en el área sin gol |
| Aston Villa–Liverpool (1557537) | Liverpool no gana | 2-5 | Liverpool sin Kerkez, Van Dijk ni Gakpo contra la contra de Manzambi. *Datos:* 3 visitas sin ganar; 2 ventajas perdidas | línea o bajas · EFE-F3-anuncia-zona, DTP-M2-viasGol-renglon3 | **razón cumplida, resultado no.** Iba 2-0 por la vía escrita hasta la roja de Mings al 40' |
| Everton–Sunderland (1557530) | gana Everton | 0-2 | Sunderland sin delanteros: Everton tendrá la pelota y los centros a Barry. *Datos:* Brobbey, Xhaka, Talbi, Le Fée fuera | línea o bajas · EFE-F3-anuncia-zona, DTP-M2-viasGol-renglon1 | **razón cumplida, resultado no.** A medias: 18 remates y solo 2 al arco; el rival «sin delanteros» marcó dos |
| Trabzonspor–Kocaelispor (1584510) | gana Trabzonspor | 0-1 | Trabzonspor en casa, con Salah de titular y banco de área. *Datos:* 3 en casa ganados sin recibir; Salah 14 goles | historial · DTP-M2-viasGol-renglon1, SAD-1.6-p3-debil-skills | **falló la razón.** Menos xG que el rival (1,02 a 1,21) y gol al 90+5 |

## 4. Los fallos: qué pesó mal

| Partido | Pesó de más | Pesó de menos, y ya estaba en el parte | No se podía saber |
|---|---|---|---|
| Brujas–Charleroi | la zona débil de Charleroi | Brujas recibe gol hace 11 partidos y Potts queda solo | la entrada tardía de Lee y Virgili |
| Crystal Palace–Arsenal | no se sabe (falta la crónica) | cuatro ventajas ya perdidas por el Arsenal | por dónde vino el empate |
| Newcastle–Man City | tres ventajas perdidas de tres | Haaland en el área; Newcastle recibió en 12 de 12 en casa | los dos goles seguidos del 41' al 44' |
| Schalke–Gladbach | la racha récord de Schalke sin marcar en casa | Gladbach recibe tarde y no sostiene ventajas | el gol del 90+4 |
| Anderlecht–STVV | tres ventajas sostenidas | no gana el 44 % en casa; el banco del STVV marca | el córner del empate |
| Chelsea–Aston Villa | las bajas de Lindelöf y Goretzka | Villa, 11 fechas sin perder y 6-0 previo | — |
| Genk–Lommel | nada claro: la vía se dio | Lommel perdió 1 de 7 de visita | el penal por mano y los tres anulados |
| Mechelen–Zulte Waregem | la línea improvisada de Mechelen | la pareja central de Zulte, también nueva, y sus regalos en la salida | — |
| Ipswich–Brentford | números de Ipswich con el DT anterior | el aviso del propio parte: el debut de un interino no se lee | cómo saldría el interino |
| Westerlo–Gent | seis derrotas, varias con un DT que ya no estaba | Gent con dos días de descanso; Westerlo, 17 goles en 7 de local | las nueve atajadas |
| Genoa–Udinese | siete visitas sin ganar de Udinese | Genoa, 4 sin ganar; Ehizibue de central ante Kamara | — |
| Man United–Forest | la pareja central improvisada del United | Forest, 0 de 6 de visita | cómo fueron los goles (sin fuente) |
| Aston Villa–Liverpool | las bajas del Liverpool | Wirtz entre líneas contra un pivote nuevo | la roja de Mings |
| Everton–Sunderland | las bajas de ataque del Sunderland | Everton, seis sin ganar y con pivote nuevo | — |
| Trabzonspor–Kocaelispor | la localía y Salah, que volvía de lesión | tercer partido en ocho días; rival, 9 sin perder y 8 días de descanso | el gol del 90+5 |

- **Cuatro veces** el ensayo leyó la línea rota del rival y pasó por encima de la
  propia, o de otra rota del mismo partido: Chelsea–Villa, Mechelen–Zulte,
  Villa–Liverpool y Everton–Sunderland.
- **Dos veces** usó números de un técnico que ya no estaba: Ipswich–Brentford y
  Westerlo–Gent (el parte puntuó a Charaï y dirigía Buyens).
- **Imprevistos claros**: la roja de Mings y las nueve atajadas en Westerlo. El
  penal del Genk también, aunque el cero a cero con 22 remates ya venía de antes.

## 5. Acertados contra fallados

Una señal que aparece igual en los dos grupos no explica nada.

### La razón del ensayo (los 30)

| Razón principal | Acertados | Fallados | Se cumplió |
|---|---:|---:|---:|
| Cruce | 5 | 5 | 7 de 10 |
| Línea o bajas del rival | 6 | 6 | 4 de 12 |
| Historial | 4 | 4 | 2 de 8 |
| Con alguna ficha del DTP | 11 | 12 | 11 de 23 |
| Sin ninguna ficha del DTP | 4 | 3 | 2 de 7 |
| El EFE no favorece al lado de la conclusión | 4 | 4 | 2 de 8 |

Sin los cuatro partidos donde se filtró el resultado, la razón se cumplió en 10
de 26.

### Señales contadas por código

| Señal | 15 acertados | 15 fallados | 42 acertados | 16 fallados |
|---|---:|---:|---:|---:|
| DTP a favor del lado de la conclusión | 10 | 9 | 29 | 9 |
| DTP neutro para los dos | 5 | 5 | 11 | 6 |
| Espina a favor de uno y en contra del otro | 13 | 11 | 38 | 11 |
| Alguna espina en cero | 1 | 3 | 3 | 4 |
| EFE más alto en el lado de la conclusión | 11 | 11 | 32 | 11 |
| Alerta de eje debutante | 15 | 13 | 41 | 13 |
| Alerta de técnico nuevo (T.54) | 10 | 11 | 30 | 12 |
| Empate técnico del EFE | 10 | 10 | 30 | 11 |
| Familia en récord | 7 | 8 | 20 | 9 |
| Reventón «muy alto» en alguno | 8 | 6 | 15 | 6 |
| «Entraría» | 5 | 3 | 16 | 3 |
| Once incierto al decidir | 2 | 5 | 7 | 5 |
| **Conclusión contra el número** | 1 | 3 | **1** | **4** |

- **No separan**: el veredicto del DTP, el EFE, el eje debutante, el técnico
  nuevo, el empate técnico y la familia en récord. El eje debutante suena en 54
  de los 58: así no distingue partidos.
- **A vigilar, sin más**: contra el número (acertó 1 de 5), alguna espina en cero
  (3 de 7), once incierto (7 de 12) y «entraría» (16 de 19). Las dos primeras se
  pisan: tres partidos están en ambas.
- **El final también pesa**: tres aciertos llegaron con un empate después del 90
  (Santa Clara, Olympiakos, Casa Pia) y dos fallos con un gol después del 90
  (Schalke, Trabzonspor).

### Contra lo que ya se sabía

El estudio del 09/12 y los puntos 50 a 53 de la deuda ya decían que se falla más
por no cumplir reglas escritas que por falta de reglas, y que en la espina falla
el hecho y no la regla. Estos 30 van en la misma línea: lo que pesó de menos casi
siempre estaba en el parte. Lo nuevo es que **nadie anota si la razón se
cumplió**, y que los aciertos lo esconden.

## 6. Cinco candidatos para el ensayo

Ninguno está probado. En todos, el criterio se fija antes de mirar y se aplica
solo a partidos nuevos. «A favor» es un partido donde el cambio habría ayudado;
«en contra», uno donde habría estorbado.

### 1. Declarar la razón principal y cómo se vería si se cumple

Una línea al final del ensayo: la razón, la ficha de donde sale y qué se vería en
la cancha («Barnes remata a la espalda del lateral»). No cambia la conclusión;
hace posible medir los otros cuatro.

- **A favor (9)**: los ocho aciertos de suerte, que hoy cuentan como lectura buena
  (Estoril, Santa Clara, Tottenham, Olympiakos, Marítimo, Atalanta, Leuven,
  Newcastle–Forest), y Palace–Arsenal, que no se pudo clasificar.
- **En contra (0)**, porque no toca la conclusión. Su riesgo es que se escriba
  algo tan amplio que siempre se cumpla.
- **Prueba**: 40 partidos nuevos y dos lectores que clasifican por separado.
  Sirve si coinciden en al menos 32. Si no, la línea no está bien definida.

### 2. Si la conclusión va contra el número, pedir un hecho de hoy; si no, «no ir»

SAD-6G-contra-numero ya pide nombrar el hecho que la separa. Lo nuevo sería que
ese hecho sea de este partido y no un registro, y que sin él se diga «no ir».

- **A favor (1 claro, 3 con la versión dura)**: Schalke–Gladbach, donde el hecho
  era un registro. Si contra el número fuera siempre «no ir», también
  Newcastle–City y Man United–Forest, y fuera de la muestra La Louvière–Beveren.
- **En contra (1, solo con la versión dura)**: Atalanta–Napoli, que acertó de suerte.
- **Prueba**: la app ya mide `contraNumero`. Esperar 20 casos nuevos (al ritmo
  actual, unas siete semanas). Sigue en pie si aciertan al menos 15 puntos menos
  que el resto; si no, se descarta.

### 3. El historial acompaña, pero no es la razón principal

Una racha de sede necesita al lado el cruce o el hecho de hoy por el que
seguiría. Si no lo hay, el ensayo lo dice.

- **A favor (6)**: fallos en Schalke–Gladbach, Anderlecht–STVV, Genoa–Udinese y
  Trabzonspor–Kocaelispor; aciertos de suerte en Santa Clara–Vitória y
  Newcastle–Forest.
- **En contra (2)**: Getafe–Levante y Casa Pia–Famalicão, donde el historial se
  cumplió. Como filtro de la conclusión no serviría: acertó 4 de 8.
- **Prueba**: con la razón ya declarada (candidato 1), juntar 20 de historial y 20
  de cruce. Sigue si el cruce se cumple al menos 20 puntos más.

### 4. La línea nueva del rival se escribe junto con la propia

Quién la ataca, y si el que ataca también llega con algo roto. En 8 de las 12
razones de este tipo el propio parte nombraba un problema serio del lado elegido.

- **A favor (5)**: fallos en Chelsea–Villa, Mechelen–Zulte, Ipswich–Brentford,
  Villa–Liverpool y Everton–Sunderland. Westerlo–Gent queda aparte: lo del Gent
  era cansancio, no una línea rota.
- **En contra (3)**: Estoril–Alverca, Atalanta–Napoli y Leuven–Westerlo: había
  problema propio y la conclusión acertó, aunque de suerte.
- **Lo que se ve**: con problema propio, 3 aciertos y 5 fallos; sin él, 3 y 1.
  El corte lo hice yo después de ver los resultados.
- **Prueba**: marcar «problema propio: sí o no» antes del pitazo en 30 partidos
  nuevos de este tipo. Sigue si con problema propio se acierta al menos 15 puntos
  menos.

### 5. «Gana X» solo si el ensayo responde el freno que él mismo nombra

Si escribe «recibe gol hace once partidos» o «pierde ventajas», dice por qué hoy
no. Si no puede, baja a «el rival no gana».

- **A favor (4)**: Brujas–Charleroi, Palace–Arsenal, Anderlecht–STVV e
  Ipswich–Brentford: empataron, y «el rival no gana» habría acertado.
- **No ayuda (3)**: Genk–Lommel, Everton–Sunderland y Trabzonspor–Kocaelispor,
  que perdieron.
- **En contra (1)**: Sporting CP–Estoril ganó, y se habría dicho menos de lo que
  se sabía.
- **Cuidado**: decir menos siempre acierta más. En los 58, las 17 de «gana X»
  habrían acertado 14 veces dichas como «el rival no gana», contra 10.
- **Prueba**: no bajar nada; solo marcar «freno respondido: sí o no» en 30 «gana
  X» nuevos. Sigue si los respondidos ganan al menos 15 puntos más que los otros.

**Por dónde empezar**: el 1, porque sin él no se miden el 3, el 4 ni el 5. El 2 se
puede seguir ya, sin cambiar nada.

## 7. Propuesta para la autopsia nocturna (sin hacer)

Hoy `encargo-veredicto.md` carga TDE, EFE, DTP y veredicto-sad. El parte sella
unas 150 fichas de sad-analysis y nadie las revisa de forma sistemática. Un
veredicto de la muestra lo anotó él mismo: «Lección de sad-analysis no escrita».

1. **Una sola pregunta**: ¿el partido se dio por la razón del ensayo? Con cinco
   respuestas: por su razón, de suerte, falló la razón, se cumplió y el resultado
   no, no se sabe. En los fallos, además, qué pesó de más, qué de menos y qué no
   se podía saber.
2. **En dos pasos y en este orden**: el subagente escribe la razón principal con
   solo el parte a la vista, y después abre `objetivo`. Para que la ceguera sea
   real hay que partir la lectura, porque hoy el expediente trae las dos cosas en
   el mismo volcado. Con el candidato 1, la razón ya vendría escrita.
3. **Pocas fichas**: CW-5-ensayo, las SAD-6F y SAD-6G, y las de espina y reventón
   que el ensayo cite. El `SKILL.md` de sad-analysis pesa 8 KB y su `reglas.yaml`,
   163 KB: el segundo no se carga.
4. **Un sitio propio**: un campo nuevo del veredicto, por ejemplo
   `razonDelEnsayo {razon, ficha, clase, deMas, deMenos, noSePodiaSaber}`. Pide
   cambio de contrato (`docs/openapi.yaml` primero) y no mueve ninguna métrica.
   Solo es lección, con `reglaId`, si toca una ficha de sad-analysis.
5. **El cierre**: la línea pasaría a `skills: TDE, EFE, DTP, VER, SAD` y el
   «sin los cuatro skills no hay POST», a cinco.
6. **Costo**: unos 0,05 USD más por veredicto, **estimado y sin medir**. Antes de
   dejarlo fijo: una noche con 5 partidos, comparando el costo y si las respuestas
   coinciden con las de otro lector.

**Alternativa más barata**: hacerlo una vez por semana sobre 15 partidos al azar.
Recomiendo la nocturna si la prueba confirma el costo, porque el expediente ya
está abierto.

## 8. Límites

- **Un solo lector.** Clasifiqué yo los 30, con el resultado a la vista; otro
  lector podría mover los cinco casos «a medias» que hay entre las trece razones
  cumplidas. Sin ellos serían ocho.
- **Ceguera rota en 4**: Union–Brujas, Chelsea–Villa, Westerlo–Gent y Man
  United–Forest. El ensayo de otro partido contaba su marcador. El resto de las
  notas se escribió y selló antes de abrir los resultados.
- **Última versión del parte.** La app guarda solo la última y no deja marca si
  se volvió a depositar entera después del pitazo. Varios ensayos no se
  actualizaron con el once, aunque la conclusión sí.
- **Seis citas de ficha** son mías y no estaban selladas en el parte (†).
- **Varias crónicas faltan**: en esos partidos la vía del gol sale de los remates
  y los eventos, no de un relato.
- **Se miraron unas treinta señales.** Con tantas, que alguna separe por azar es
  lo esperable.

Datos por partido: `clasificacion.json`, en esta carpeta (los 58 elegibles y los
30 clasificados).
