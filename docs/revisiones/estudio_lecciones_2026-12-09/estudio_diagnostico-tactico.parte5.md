# DTP v1.10 · tramo 5 (29/11 al 02/12/2026) · 158 lecciones, 41 partidos

Hay **58 lecciones de copa** (14 partidos: DFB
Pokal 16483xx y Copa del Rey 16516xx) que se cuentan aparte. Quedan **100
acreditables de 27 partidos**. Todas son de la v1.10, que subió el 24/11.

## 1. Conteo

| | total | sin copa | copa |
|---|---:|---:|---:|
| regla_sostuvo | 94 | 60 | 34 |
| mal_aplicada | 40 | 19 | 21 |
| regla_fallo | 22 | 19 | 3 |
| insumo | 2 | 2 | 0 |
| imprevisto · otro_skill · no_dice | 0 | 0 | 0 |

Sin copa, la proporción es 1 mal aplicada por cada regla que falla (19 contra
19). En el estudio del 24/11 era 1,8. La copa invierte la cuenta: 21 mal
aplicadas contra 3 fallos, en 14 partidos. Las corridas de copa incumplen
reglas escritas el doble que las de liga (36 % de sus lecciones contra 19 %).
El veredicto del lado no dice si la regla funcionó: 37 lecciones con la regla
sostenida son de lados fallados.

**Por regla × clase** (las de ≥ 3 lecciones; el resto, en el JSON):

| Regla normalizada | sostuvo | mal apl. | falló | insumo |
|---|---:|---:|---:|---:|
| M5 · veredicto contra lo concedido | 14 | 1 | 19 | |
| viasGol · banco (renglón 9) | 11 | | | |
| MECANISMO-ABIERTO | 9 | | | |
| M2 · ejecutor de penales | 7 | 1 | 1 | |
| viasGol · pelota parada (origen y materia) | 5 | 2 | 1 | |
| M3 · costo de rearmar / quién queda atrás | 2 | 5 | | |
| M2 · veredicto por rama (todas sus variantes) | 7 | 3 | | |
| viasGol · aérea (renglón 1) | 4 | 1 | | |
| M3 · rearme del doble pivote (v1.10) | 3 | 1 | | |
| M2 · ramas por número | 4 | | | |
| M2 · duelos por carril (vuelta) | 4 | | | |
| M5 · volumen y conversión aparte | 4 | | | |
| checklist · pregunta 6 (casoBloque) | 4 | | | |
| M2 · condición y su contrario (línea menos favorable) | | 3 | | |
| M1 · forma en dos variantes (excepción b) | | 3 | | |
| M2 · dos capas / rotación (M6) | | 3 | | |
| M5 · referencia de volumen no viaja | | 3 | | |
| estado de marcador · perfil del rival | | 3 | | |
| viasGol · vía de expulsión (renglón 11) | | 2 | 1 | |
| viasGol · media distancia (sumando 1651630:b:2) | 2 | 2 | | |
| viasGol · renglón 6 / segunda línea | 3 | 1 | | |

**Se sostienen enteros:** el banco por rol en todas las ramas (11 de 11; dio goles en 7 partidos), el
MECANISMO-ABIERTO con su reserva (9 de 9), las ramas por número (4 de 4, con la
línea con uno menos jugada en Oruro 1645558:a:2), el caso de la 6 con
`sostuvoArquero` (4 de 4) y la lista de penales (7 de 9).

## 2. Lo nuevo de la v1.10: ¿se cumplió? ¿funcionó?

- **El rearme del doble pivote o del contenedor (M3).** Se escribió y se
  cumplió en dos partidos acreditables: en América 1651507:a:2 el pivote salió
  al 64' y el penal del que entró llegó al 70'; en Ipswich 1557491:b se cambió
  el doble pivote al 85'-86' y el gol llegó al 88'. Hay un contraejemplo sin
  conceder, Guabirá 1645559:b:2, que rearmó dos veces. Es el segundo después
  de Bahía y la regla ya dice «vía, no certeza». En copa se incumplió una vez
  (Rayo 1651664:b:2: sacó al pivote del seguro al 60' y concedió tres). **Funciona.**
- **«Dice cuánto concede mientras espera» (M2).** Se escribió y se cumplió en
  Milan 1550208:b:2 y en Stuttgart 1648358:a:4 (copa). Tiene dos matices: en
  Everton 1557487:b la concesión escrita no se dio (14 remates cada uno), y
  en Liverpool 1557493:a:5 la razón nombró una vuelta y el gol entró por la
  otra, que el propio M2 tenía escrita. Ninguna lección muestra un FAVORABLE
  que escriba lo que concede y falle igual por volumen. Eso tumbaría la regla,
  y no apareció. **Se cumple, con poca muestra.**
- **Renglón 6, «figurar en otro renglón no saca a nadie de este».** Funcionó
  en Stuttgart 1648358:a:3 (copa): Führich y Vagnoman figuraban como llegada,
  no solo como centradores, y dieron los dos goles. Se incumplió en Gimnasia
  1652887:b:5 (un solo carrilero en el renglón 6). La lección más útil es la
  **inversa**: el que figura en el renglón 6 tampoco entra en los otros. En
  River 1651630:b:2, Montiel, lateral listado solo en el lado débil, empujó el
  rebote, y el remate de afuera fue del ancla, que no estaba en la media
  distancia. Ver el patrón 3.b.
- **Pregunta 5 con el DT de hoy.** Ninguna lección la pone a prueba.

## 3. Patrones con material (≥ 3 partidos)

### a) Para la app

1. **El M3 escribe el rearme para una sola rama.** En 6 partidos el rearme
   llegó en otra rama o con otro cambio que el que el M3 nombraba: Instituto
   1651630:a:3 (persiguiendo, penal a los 3'), Trabzonspor 1584481:b:4 (cierre
   con defensores frescos) y, en copa, Levante 1651659:b:4, Elche 1651668:b:6
   (tres penales de los que entraron), Huesca 1651669:a y Rayo 1651664:b:2. La
   regla (v1.7-v1.8) ya pide escribirlo en todas las ramas y para cualquier
   cambio de la línea. Lo que falta es el dato: la lista de rearmes en los
   insumos del cierre y un aviso cuando `m3` nombra el rearme en una sola
   rama. Las dos cosas siguen **pendientes de la app**.
2. **La referencia de posesión o de volumen importada.** Pasó en 7 partidos:
   el xG de temporada (Espanyol 1570467:a), un solo partido de visita (Real
   Potosí 1645560:a:3), la posesión media propia para decidir la pelota parada
   (Göztepe 1584481:a:3), rivales de otro perfil (Forest 1557492:b) y, en
   copa, una racha corta (Bayern 1648352:a y :a:3), una frase del DT
   (Gladbach 1648353:a:3) y la categoría del rival rotado (Reus 1651677:a). La
   regla está escrita desde la v1.7. Hacen falta la referencia por condición en los insumos
   (sede, DT, `n`) y un aviso cuando la razón cita un número sin ella.
3. **Con la condición en manos del rival, no se baja a la línea menos
   favorable.** Pasó en 3 partidos acreditables: América 1651507:a:4,
   Galatasaray 1584476:b:3 y Bournemouth 1557488:a. En los tres se jugó la
   línea contraria. El campo de la línea contraria en el parte sigue
   pendiente.
4. **El once y la rotación en una sola versión.** Pasó en 6 partidos. Con la
   otra línea en la caja del EFE, el M1 dejó una sola forma (Carabobo
   1651538:b:3, Pachuca 1651509:b:2 y Numancia 1651672:a en copa). Con la
   rotación anunciada, la capa de nombres fue en una versión (Real Potosí
   1645560:a:4 y Alavés 1651681:b:2 en copa). En Torrelavega 1651681:a:2
   (copa), el M6 dijo «rotación improbable» con la liga a ≤ 6 días. Hace falta
   un aviso cuando la caja de sensibilidad del EFE o el M6 traen otra variante
   y el M1/M2 depositan una sola.
5. **DTP-REHACER tardío.** Pasó en 4 partidos: Instituto 1651630:a:2, Cruz
   Azul 1651508:a:3 y :a:4, Chivas 1651509:a:3 y Brentford 1557489:b:4. La
   capa estructural se sostuvo en los cuatro, y las lecciones cobran bien la
   apertura caída. Esto confirma que la regla de las dos capas funciona. La
   API sigue corrigiendo el once después del pitazo.

### b) Para el texto del skill

1. **El M5 falla por volumen en 15 partidos (13 acreditables, 19
   lecciones).** El error va en las dos direcciones. Hubo 11 subestimaciones:
   NEUTRO o DESFAVORABLE que generaron más de lo que concedieron (River
   1651630:b, Göztepe 1584481:a:2, Tomayapo 1645559:a, Arsenal 1557489:b:3,
   Braga 1575548:b:2, Coventry 1557491:a:5, Lecce 1550212:a:4, Monterrey
   1651507:b:2, Vinto 1645560:b:2; en copa, Kiel 1648356:a:3 y Elche
   1651668:b:4). Hubo 8 de más: FAVORABLE o NEUTRO que generaron menos
   (Atalanta 1550212:b:3, Trabzonspor 1584481:b, Bucaramanga 1651155:a,
   Barracas 1651631:b:4, Mushuc Runa 1639841:a:5, Guabirá 1645559:b, Forest
   1557492:b:2; en copa, Köln 1648356:b:6). Muchas acertaron el lado por
   conversión o por el arquero (Onana, Sportiello, Araúz, Jhafets), y el M5 las
   anota bien aparte. Dos razones se repiten en estos fallos. Una se apoya en
   **la clase del bloque rival** cuando el foco puede ponerse arriba temprano y
   ese bloque termina persiguiendo (River). La otra se apoya en **las bajas de los
   goleadores** (Monterrey: 3,28 de xG sin ellos). Las dos son aclaraciones
   posibles. La banda de «parejo» es un número y va a medición (§4).
2. **La línea menos favorable baja de más cuando el propio parte sostiene la
   condición.** Pasó en Coventry 1557491:a:5 (NEUTRO por si el lateral rival
   sube; 2,11 contra 1,21) y en Kiel 1648356:a:3 (copa; NEUTRO por si Köln
   no se abría; 2,03 contra 1,38). Son casos nuevos para el candidato «con la
   condición sostenida por el propio parte, manda la condición». Junto con el
   patrón 3.a.3, la regla falla cuando se aplica (2) y falla cuando no se
   aplica (3). Hace falta escribir **qué hace que una condición esté
   sostenida por el parte**.
3. **Generalizar «figurar en otro renglón no saca a nadie de este» a todos
   los renglones.** Pasó en 5 partidos: River 1651630:b:2 (el ancla en la
   media distancia y el lateral en la pelota sucia), Darmstadt 1648353:b
   (copa; el 9 desde 18 m, fuera de la media distancia), Europa 1651664:a:4
   (copa; el 9 fuera del renglón aéreo), Hull 1557492:a (el volante que llega
   al rebote del arquero en falla) y Carabobo 1651538:b:2 (el ejecutor de
   córner del banco). La v1.10 lo dice solo para el renglón 6. Se propone que
   la frase valga para los renglones 1, 7 y 8, con el 9 y el pivote incluidos.
4. **Vía de expulsión.** Hay 3 partidos y dos lecturas distintas. En Braga
   1575548:b y Albacete 1651656:a:2 (copa) se incumplió la regla escrita: el
   reasignado o el lateral del duelo de vuelta no figuraban con sus
   amarillas. En Sport Huancayo 1651628:a:3 la regla falló: en una ida de llave
   áspera, las tres rojas fueron de atacantes y de un suplente que entró en
   frío. Esto último es un caso suelto para el texto.

## 4. Candidatos a medir y casos sueltos

- **A medir.** La banda de «parejo» del M5, ahora con 13 partidos
  acreditables más (§3.b.1).
- **Candidato abierto.** «Con la condición sostenida por el propio parte,
  manda la condición»: suma Coventry 1557491:a:5 y Kiel 1648356:a:3 (copa).
- **Candidato abierto.** El rearme del doble pivote sin conceder suma un
  segundo contraejemplo, Guabirá 1645559:b:2. No mueve la regla.
- **Casos sueltos a seguir:**
  - Lista de penales con el primero de la base al 50 %. En Monterrey
    1651507:b:3 pateó el 10 titular, que no estaba nombrado.
  - La pieza del seguro que es a la vez vía de expulsión nombra su relevo
    (Ponferradina 1651673:a:3, copa).
  - El rehacer no recorta la lista de once renglones (Rayo 1651664:b:3,
    copa; el rehacer que no reescribe la razón, en Beşiktaş 1584476:a:4).
  - El ejecutor de córner del banco cuando el titular sale (Carabobo
    1651538:b:2).
  - MECANISMO-ABIERTO entre partidos. Táchira 1651538:a:2 recibió dos
    descuentos seguidos de pelota parada tardía con 2-0; a verificar en su
    próximo parte.
  - «El banco es la vía» no sostiene un NEUTRO persiguiendo si el juego
    abierto no llega al arco (Ipswich 1557491:b:2). Ya está escrito en la v1.7
    (Emelec).

## 5. Incidencias de la app

1. **Jev volvió a etiquetar**: 9 `lectura`, todas en lados con fallo. Siete
   son mal aplicadas, una es regla que falló (Tomayapo 1645559:a) y una es
   regla sostenida (Getafe 1570467:b: el DESFAVORABLE se cumplió por volumen y
   el punto fue conversión rival). Esa última no corresponde a la etiqueta.
  
2. **Once tardío o corregido después del pitazo** en 4 partidos (§3.a.5).
   Hay además un `xiReferencia` sacado de un grid de 26 días antes (Táchira 1651538:a:3). Falta la «antigüedad del último once» en los
   insumos, con un aviso.
3. **Fichas de copa sin stats** (Albacete–Las Palmas 1651656): la rama queda
   no evaluable por volumen, y la lección lo dice bien. Hace falta la marca de
   «sin stats», pendiente desde la v1.7.
4. **Copa: 21 mal aplicadas (17 de la Copa del Rey en 8 partidos, 4 de la DFB Pokal en 2).** Las corridas de copa
   incumplen más (rotación, rearme, lista vacía de penales en Huesca
   1651669:a:3, banco «desde el 60'» en Athletic 1651672:b:3). Conviene mirar
   si la corrida de copa recibe los mismos insumos (`bancoProbable`, caja del
   EFE) que la de liga.
5. Sin lecciones sin parte, de identidad o de otro skill.
