# El método de apuesta (03/11/2026)

Pedido del usuario: «investiguemos el método definitivo, ese pondremos en la
simulación del sistema». Antes, ese mismo día, el usuario fijó el criterio:

> No le ganamos en probabilidades a la casa: la cuota la deciden ellos con
> miles de variables. No hay que romperse la cabeza esperando que Kelly sea
> positivo; con que no baje mucho alcanza. Lo nuestro es el **win rate** y
> **saber dónde poner la plata**, aunque la cuota sea 1.02.

Con eso, el método **apuesta siempre a nuestro elegido** (no busca valor
contra el mercado) y la única pregunta es **cuánto** y **en qué tramo**.

## El método: proporcional con freno por tramo

- **Monto**: el 1 % de la banca ya cobrada (`PROPORCION`) a nuestro elegido.
  Crece cuando la banca crece y se achica sola cuando cae; no quiebra.
- **Freno**: por tramo de confianza del elegido (`<40 · 40-49 · 50-59 · 60+`,
  los de `lecciones.TRAMOS_CONFIANZA`). Se miran los últimos
  `FRENO_VENTANA` = 50 partidos cerrados del tramo y se compara cuánto acertó
  con lo que pedía la cuota (media de 1/cuota). Con al menos
  `FRENO_MINIMO` = 15 partidos y más de `FRENO_Z` = 0,5 errores estándar por
  debajo, el tramo se **pausa**.
- En pausa el tramo **sigue anotando** (los partidos sin apuesta cuentan), así
  que vuelve solo cuando se recupera. La ventana móvil hace que una versión
  vieja mala del skill (v4.0) no castigue para siempre a la nueva.

Código: `backend/analisis/simulacion.py` (`proporcional`, `freno_tramo`),
serie `proporcional` de `GET /analisis/simulacion`, tarjeta «Proporcional con
freno · el método» en la sección Simulación con el estado de cada tramo.

## La investigación

Datos: 374 partes con 1X2, cuota prepartido y resultado, del 15/09 al
01/11/2026 (sin copas nacionales, sin cuarentena, depositados antes del
pitazo). Bajados por la API con el token de Cowork (el `/analisis/simulacion`
no está abierto a ese token) y pasados por la misma cuenta. Win rate 55,6 %
contra 54,8 % que pedían las cuotas; antes del 28/10, 51,2 % contra 54,3 %;
desde el 28/10, 61,3 % contra 55,6 %.

Cada método decide **solo con lo ya jugado**. Tres pruebas:

1. la secuencia real (todo, antes y desde el 28/10);
2. **remuestreo por días** (2.000 réplicas: se sortean días enteros con
   reemplazo, para que los días malos queden juntos);
3. **sin ventaja**: el mismo remuestreo, pero cada resultado se sortea con la
   probabilidad del mercado sin margen. Es lo que pasa si nuestro win rate
   vuelve a ser el de la casa: el método tiene que sobrevivir a eso.

| Método | Real (todo) | Remuestreo p05 · mediana · caída p95 | Sin ventaja: mediana · caída p95 · P(banca < 50) |
|---|---|---|---|
| Plana 1 u | 109,4 | 72 · 110 · 38 % | 75 · 63 % · 11,5 % |
| Proporcional 1 % | 107,9 | 74 · 109 · 35 % | 77 · 49 % · 2,0 % |
| **Proporcional 1 % + freno (ventana 50, z 0,5)** | **111,0** | **88 · 115 · 22 %** | **85 · 33 % · 0 %** |
| Kelly del tramo ½ | 134,2 | 53 · 137 · 62 % | 67 · 71 % · 21 % |
| Fibonacci | 148,5 | 97 · 151 · 43 % | 60 · 100 % · 48 % |
| D'Alembert | quiebra | 0 · 123 · 100 % | 0 · 100 % · 76 % |
| Martingala | 255,2 | 161 · 259 · 48 % | 0 · 100 % · 68 % |

Lectura:

- **Las progresiones (martingala, Fibonacci, D'Alembert) no agregan ventaja.**
  Lo que ganan lo pone el win rate. Ellas solo deciden cuánto se arriesga
  cuando viene una racha mala. En los datos reales no hubo la racha larga que
  las rompe; sin ventaja quiebran la mitad de las veces o más.
- **Kelly del tramo** (Kelly sobre el win rate real del tramo, no sobre la
  probabilidad del skill) gana más cuando la ventaja existe, pero con caídas
  del 60 % en el peor 5 % de los casos. Depende de que la ventaja se sostenga.
- **El freno** es lo que más protege y lo que menos cuesta: la peor caída
  baja de 35 % a 22 % y, sin ventaja, la banca no pasa de 50 en ninguna
  réplica. En el tramo bueno (desde el 28/10) casi no frena: 120 contra 122
  del proporcional sin freno.
- Las variantes del freno (ventana 30 o 50, z 0 · 0,5 · 1, tres tramos o
  cuatro, acelerador al doble con un tramo muy bueno, 1,5 %) dieron todas
  parecido, dentro del ruido. Se eligió la más simple con fundamento (ventana
  de 50, la mitad de la tolerancia, los tramos que ya usa Aprendizaje) y no
  la que mejor salió por casualidad.

Sobre la simulación del sistema (desde el 28/10, con el tiempo real de la
pantalla), el método queda en 125,59 con una caída máxima de 7,6 % y una sola
pausa en 165 partidos.

## El criterio de contacto (04/11/2026)

El usuario: «me sigue sorprendiendo cómo crece la martingala en la
simulación… las gráficas son muy reveladoras». Medido ese día:

- En nuestros 374 partes (15/09-01/11), después de varios fallos seguidos del
  elegido se acertó MÁS: tras 2 fallos 58,9 % (73 casos), tras 3 66,7 % (30) y
  tras 4 80,0 % (10), contra un promedio de 55,6 %. Eso es lo que la martingala
  cobra: ahí ganó +16,9 % por unidad apostada contra +2,5 % de la plana.
- En los 2.638 partidos de liga de la base, con el favorito de la casa en
  orden de fecha, NO aparece: tras 3 fallos 51,0 % (251 casos), tras 4 47,2 %
  (123); la racha más larga fue de 10 y la martingala pura quiebra.
- Los mismos 374 partes en otro orden (2.000 órdenes al azar): la martingala
  termina bajo 50 o quiebra el 41 % de las veces.
- 20 de 30 y 8 de 10, con un acierto de 55,6 %, salen por azar ~1 vez en 10.

No se descarta ni se cree: **se mide con una regla fijada antes de mirar los
datos nuevos**, que no se mueve para que se cumpla. **Contacto** = 100+ casos
tras 3 fallos seguidos, acierto de 65 %+ y el intervalo de confianza (Wilson
95 %) entero por encima del promedio. La cuenta es `simulacion.tras_fallos`
sobre las apuestas cerradas de la simulación (desde el 28/10, en orden de
pitazo), viaja en `trasFallos` de `GET /analisis/simulacion` y la sección
Simulación la muestra en la tabla «Criterio de contacto».

**Se mide cada fin de semana**: la rutina «SAD · criterio de contacto
(semanal, v2)» (`trig_01FPQZSDDb1GsMtYdbKAAFYu` desde el 09/11, en su propia
sesión; la v1 `trig_011ha3sLwm2qqjCpfpHLmFYx` quedó desactivada; lunes 07:43 de Lima, para que
entren los partidos del domingo por la noche) corre `python -m backend.contacto`,
que rearma las mismas apuestas desde la API con el token de Cowork (la
simulación no está abierta a ese token) y reporta la tabla y el estado. El
primer conteo, el 04/11: 9 casos tras 3 fallos desde el 28/10 (6 aciertos), a
~9 por semana: el criterio se puede decidir hacia febrero de 2027.

## El semáforo del elegido, por las espinas (13/11/2026; antes 11/11/2026)

El usuario: «me apoyaré de ese semáforo». No lee la prosa del parte: mira la
etiqueta del elegido, y esa etiqueta lleva un color CALCULADO
(`backend/analisis/semaforo.py`; el parte no declara nada de esto). Desde el
13/11/2026 el color dice **dónde NO meter plata**, no si hay value en la
cuota (usuario, tras Italia 3-1 Francia en verde: «no encontramos value a la
cuota; el semáforo dice: por más que la casa diga esto, estas otras cosas
hacen que mejor no apostemos»). Sale de las **espinas** del parte
(`lecturaSad.espina.{a,b}.lectura`, la lectura de las K que escribe el
analista):

- 🟢 **confirma**: la espina del elegido lo acompaña (positiva) y la del
  rival no dice que siga (negativa o neutra).
- 🟡 **duda**: la espina del elegido dice cero (empate), o la del rival dice
  positiva o cero; `motivos` dice cuál (`ESPINA-ELEGIDO-EMPATA` ·
  `ESPINA-RIVAL-SIGUE`).
- 🔴 **noApostar**: la espina del elegido dice negativa
  (`ESPINA-CONTRA-EL-ELEGIDO`): el analista leyó que su elegido pierde y lo
  eligió igual.
- ⚪ **sin dato**: sin el 1X2 o sin la espina del elegido (falta o es neutra).
- El elegido **empate**: verde con las dos espinas en cero; si no, amarillo.

La distancia a la casa y el signo del marcador viajan como información: no
deciden.

Medido el 13/11 sobre 721 partes acreditables (14/09-12/11, sin copas
nacionales), en la conversación que lo pidió:

- Con la espina del elegido positiva el elegido ganó **59 %** (n 601); con
  cero, **44 %** (34); con negativa, **26 %** (19). Con la espina a favor el
  elegido le sacaba ~7 pts al mercado; con la espina en contra quedaba ~5
  pts por debajo.
- Verde contra amarillo (la regla de arriba): **59 %** contra **43 %** (75
  amarillos), +16 pts en los partidos hasta el 01/11 (donde se eligió) y +17
  en los del 02/11 al 12/11 (donde se comprobó).
- Lo que NO separa, medido el mismo día: la burbuja del elegido (de un
  partido, riesgo alto o en récord: en récord gana MÁS) y la rotación del
  once (no revienta burbujas más que su riesgo).

La regla del 11/11 (≤ 2 pts de la casa en los tres resultados y el marcador
con el elegido) quedó atrás: medía cercanía a la cuota, no desconfianza, y
pintaba verde casi todo (verde 66 % contra amarillo 50 %, con el 57 % de los
partidos en amarillo).

Se encontró mirando esos mismos datos, así que **se mide hacia adelante con
una regla fija** (como el criterio de contacto, no se mueve): cuenta desde
los partidos del **13/11/2026** (00:00 de Lima, `semaforo.DESDE`).

### El criterio por escalones de no-verdes (13/11/2026)

Lo que se juzga es si la desconfianza acierta: el elegido en amarillo o rojo
tiene que ganar MENOS que en verde. Los no-verdes son los raros (~10 % de los
partes), así que los escalones se cuentan con ellos
(`simulacion.criterio_semaforo`). Con *n* amarillos + rojos nuevos cerrados e
IC = el intervalo de Wilson al 95 % de su acierto:

| escalón | estado |
|---|---|
| antes de 30 | `en_observacion` (con `faltan` hasta el 30), pase lo que pase |
| cualquiera | `no_se_sostiene` si los no-verdes aciertan lo mismo o más que los verdes |
| **30** | `prometedor` si el verde acierta **10+ pts** más; si no, `en_observacion` |
| **60** | `confirmado` con 10+ pts y el límite **superior** del IC de los no-verdes por debajo del acierto del verde; si no, `sin_contacto` |

Solo `confirmado` es tomarlo en serio. La cuota va al lado como información
(«pedía» y la plana a 1 u por color), nunca como criterio.

El estado viaja con `escalon` (0 · 30 · 60), `proximoEscalon`, `faltan`,
`verdes`, `noVerdes` (con su IC), `separacion` y un `texto` en español. La
cuenta es `simulacion.resumen_semaforo` (campo `semaforo` de
`GET /analisis/simulacion`, tabla «Semáforo del elegido · por las espinas»
en la pantalla, con verde, amarillo, rojo y sin dato), con la serie en papel
**`metodoVerde`**: el método (1 % de la banca y el mismo freno por tramo)
apostando SOLO en verde. La rutina de los lunes la reporta en la sección
«Semáforo» de `python -m backend.contacto`.

**REGLA ANTI-GOODHART**: el semáforo NO se le muestra a Cowork ni al
analista —ni en el recibo del depósito, ni en el prompt, ni en ningún
endpoint que lea su token—. Si lo viera, aprendería a «pintarse de verde»
escribiendo la espina a favor de su elegido y la señal moriría. Viaja solo en `/analisis/simulacion`
y en `/analisis/semaforo` (el chip de la web), que el token de Cowork no abre;
`backend/test_semaforo.py` lo verifica.

## El marcador más probable con el elegido (13/11/2026)

El usuario: «si el marcador más probable se alinea con lo que dice el parte…
lo más probable es que gane»; y después: «la filosofía no era medir contra la
cuota, era medir si nuestro win rate mejoraba». Es el marcador más probable
del **modelo de goles** (`goles.acotar_fixture`, `masProbables[0]`, el de la
lista de Partidos), no el que declara el analista (decisión del usuario el
13/11: «el calculado»). Sale de la historia ANTERIOR al partido, así que al
minuto 0 es el mismo que en cualquier lectura. **Alineado** = su signo es el
elegido (1-0 o 2-1 con el local elegido, 0-1 con la visita).

Medido el 13/11 sobre 748 partes con veredicto (14/09-13/11, sin copas
nacionales, elegido local o visita):

- win rate **66,7 %** con el marcador alineado (n 210) contra **52,3 %** con
  1-1/0-0 (n 533); 67 % contra 51 % hasta el 31/10 y 66 % contra 56 % desde
  el 01/11. Los tres más probables con el elegido: **83 %** (n 53).
- Dentro del verde del semáforo separa otros 10 pts: verde y alineado 66 %
  (n 187), verde con 1-1 56 % (n 392), no-verde con 1-1 38 % (n 65).
- Contra la cuota no separa (el alineado aparece con favoritos claros: la
  casa pedía 60 % contra 48 %), y apostar solo a los alineados dio ROI plano
  +3,8 % contra +5,2 % de todos. Se juzga el win rate; la banca de las series
  dice lo otro.

Se encontró en esos datos: **se mide hacia adelante** desde los partidos del
**14/11/2026** (00:00 de Lima, `simulacion.MARCADOR_DESDE`) con un criterio
fijo por escalones de **alineados** nuevos cerrados
(`simulacion.criterio_marcador`):

| escalón | estado |
|---|---|
| antes de 30 | `en_observacion` |
| cualquiera | `no_se_sostiene` si los alineados no ganan más que el resto |
| **30** | `prometedor` con **10+ pts** de win rate sobre el resto |
| **60** | `confirmado` con 10+ pts y el límite **inferior** del IC de los alineados por encima del resto; si no, `sin_contacto` |

Se mide en la tabla «Marcador más probable · con el elegido» de
`GET /analisis/simulacion`. Tuvo tres series en papel (`metodoMarcador`,
`metodoVerdeMarcador` y una martingala 🟢⚽) que el usuario quitó el mismo 13/11:
ver «Las puntas contra el medio». Queda **`martingala60Ajustada`**, la martingala
de 60 %+ AJUSTADA A LA CUOTA: tras perder apuesta
**1 + lo perdido en la línea / (cuota − 1)** (la clásica duplica y solo recupera
con cuota 2,00+). La rutina de los lunes lo reporta en la sección
«Marcador» de `python -m backend.contacto`. Este marcador lo ve también el
analista (va en `golesAcotados` del parte): no es una señal que él pueda
pintar, porque sale de la base.

## Las puntas contra el medio (13/11/2026)

El usuario: «siento que hay una forma correcta de apostar… por un lado un gran
win rate, por otro buena ganancia con un bajo win rate». Las dos cosas son la
misma: la plata sale de la **ventaja** (acierto − lo que pide la cuota), y la
ventaja está en las dos PUNTAS de lo que la casa (sin margen) le da al elegido.
Medido sobre 748 partes (14/09-13/11, elegido local o visita, 1 u plana):

| la casa le daba | n | acierta | pedía | ventaja | plana |
|---|---|---|---|---|---|
| < 40 % | 156 | 43 % | 35 % | +8,4 | +21,1 % |
| 40-50 % | 231 | 49 % | 45 % | +4,7 | +3,1 % |
| 50-60 % | 176 | 53 % | 55 % | −1,5 | −8,6 % |
| 60-70 % | 97 | 75 % | 64 % | +11,3 | +10,1 % |
| 70 %+ | 88 | 85 % | 76 % | +9,0 | +5,0 % |

Sin el medio (45-60 %): +11,5 % (n 465; +12,3 % hasta el 31/10 y +9,9 %
después) contra +5,2 % de todos y −5,0 % del medio solo (n 283; −4,8 % y
−5,4 %). El marcador alineado era la punta de los favoritos; por eso subía el
win rate y no la plata. Pistas más débiles, sin serie: con la visita elegida
+14,6 % (n 231) contra +1,0 % con el local.

Los cortes (45 y 60) salieron de esos datos: **se mide hacia adelante** desde
el 14/11/2026 (`simulacion.MEDIO_DESDE`) con la serie en papel
**`metodoFueraMedio`** (el método sin apostar en el medio) y un criterio fijo
por escalones de partidos nuevos del MEDIO (`simulacion.criterio_medio`). Acá
el criterio SÍ mira la cuota, porque el hallazgo es ese:

| escalón | estado |
|---|---|
| antes de 30 | `en_observacion` |
| cualquiera | `no_se_sostiene` si la ventaja del medio no es menor que la de las puntas |
| **30** | `prometedor` si las puntas le sacan **5+ pts** de ventaja al medio |
| **60** | `confirmado` con 5+ pts y la plana de las puntas en positivo y sobre la del medio; si no, `sin_contacto` |

Con las mismas puntas corrían dos martingalas AJUSTADAS A LA CUOTA (pedido del
usuario, 13/11): `martingalaFueraMedio`, que en cada apuesta buscaba TODA la
deuda de la línea, y la misma con un tope del 25 % de la banca.

### Cómo se pone la plata fuera del medio (14/11/2026)

El usuario: «viendo que el control seguía creciendo, es evidente que estamos
poniendo mal la plata». La ajustada cayó de 117,66 a 92,18 en UN partido
(2 de Mayo – Sportivo Trinidense, 03/11) con el control subiendo. No era un
error de cuenta: la línea 9 venía de cinco derrotas (Feyenoord a 1,15,
Peñarol, Caracas, Huachipato, Elche: deuda 1 → 29 u), repartidas entre ~70
partidos que las otras líneas ganaban; la sexta fue de 25,49 u (deuda 54 u) y
se rescató con 90 u a cuota 1,35 y 104 u a cuota 1,23. Una martingala no
sigue al control: en el mismo partido ganan o pierden juntas, pero ella pone
20-30 veces más cuando su línea arrastra deuda.

Backtest sobre los mismos 240 partidos fuera del medio de producción
(28/10-13/11, 100 u, cuota = media de las casas; la reconstrucción da las
bancas de producción al centavo). «Cae con el control subiendo» = la peor
caída entre dos momentos en que la plana fuera del medio no bajó:

| cómo se pone | banca | caída máx | apuesta máx | cae con el control subiendo |
|---|---|---|---|---|
| plana 1 u (control) | 126,1 | 6,7 % | 1,0 | — |
| ajustada, toda la deuda (la de antes) | 207,3 | 27,2 % | 104,0 | **27,2 %** |
| ajustada, deuda solo con las sorpresas (cuota ≥ 1,6) | 184,5 | 14,6 % | 10,1 | 7,9 % |
| ajustada, recupera ½ | 160,1 | 8,4 % | 28,1 | 4,3 % |
| **ajustada, recupera ⅓** | **150,0** | **7,9 %** | **16,3** | **2,2 %** |
| ajustada, recupera ¼ | 144,6 | 7,5 % | 11,8 | 1,8 % |
| proporcional 2 % | 161,5 | 16,7 % | 3,6 | 0,9 % |
| **proporcional 3 %** | **199,1** | **24,4 %** | **7,0** | **2,1 %** |

Lo de «solo con las sorpresas» es frágil: con el corte en 2,2 la caída sube a
49,9 %. **`martingalaFueraMedio`** pasa a buscar un TERCIO de la deuda por
apuesta (1 + (lo perdido en la línea / 3) / (cuota − 1); el acierto descuenta
lo que gana; `simulacion.RECUPERA_FUERA_MEDIO`). La del tope salió: recortaba
la apuesta y la línea seguía cargada.

### El orden de las apuestas: la mixta (14/11/2026)

El usuario: «el nuevo método tiene que ver con tener cuidado con el orden de
las apuestas». Con los mismos 240 partidos, barajando 1000 veces qué partido
cae en qué horario (aciertos y cuotas reales; solo cambia dónde caen las
rachas):

| cómo se pone | banca típica | 10 % peor | caída típica | caída 10 % peor | caída 1 % peor | termina bajo 100 u | quiebra |
|---|---|---|---|---|---|---|---|
| ajustada, toda la deuda (la de antes) | 201 | 5 | 24 % | 99 % | 100 % | 14 % | **10,7 %** |
| martingala ⅓, 1 u | 149 | 137 | 11,8 % | 23,4 % | 53,4 % | 0,9 % | 0,1 % |
| martingala ⅓, 2 u | 199 | 171 | 20,3 % | 40,4 % | 92,2 % | 1,5 % | 0,5 % |
| mixta 2 % | 150 | 148 | 13,5 % | 19,2 % | 25,6 % | 0 % | 0 % |
| **mixta 3 %** | **179** | **176** | **19,8 %** | **27,8 %** | **36,4 %** | **0 %** | **0 %** |
| mixta 4 % | 212 | 205 | 25,8 % | 35,8 % | 46,8 % | 0 % | 0 % |
| proporcional 3 % | 198 | 191 | 25,8 % | 34,7 % | 46,8 % | 0 % | 0 % |
| plana 1 u (control) | 126 | 126 | 8,1 % | 11,5 % | 16,6 % | 0 % | 0 % |

Las 207 u de la ajustada de antes fueron suerte del orden; toda martingala
tiene esa cola. La **MIXTA** pone en el favorito (cuota hasta 2) el X % de la
banca y en la sorpresa lo que GANA ese X %: X % / (cuota − 1). No mira lo que
pasó antes, así que no depende del orden y sigue al control; a igual
ganancia cae menos que la martingala ⅓ (2 %) y a igual caída gana más que la
proporcional (4 % contra 3 %). La ganancia y la caída suben juntas con el
porcentaje: elegirlo es elegir cuánto se aguanta. Decisión del usuario
(14/11): **`mixtaFueraMedio` al 3 %** (`simulacion.MIXTA_FUERA_MEDIO`; en el
orden real, 180,5 u con apuesta máxima de 5,9 u), al lado de la martingala ⅓
para ver en vivo cuál aguanta las rachas. Se miden hacia adelante: 240
partidos en 17 días es poco para dar el 3 % por bueno.

Tabla «Las puntas contra el medio» en la pantalla y sección «Fuera del medio»
del informe de los lunes. El mismo 13/11 el usuario quitó de la Simulación las
series del marcador (`metodoMarcador`, `metodoVerdeMarcador` y la martingala
🟢⚽ ajustada, que con 100 u quebró en una racha: con cuotas de 1,45 la apuesta
crece ×3,2 por derrota). La tabla de win rate del marcador y su criterio siguen.

## La martingala cuidada y «ganar fijo» (18/11/2026)

El usuario: «veo a martingala hasta el culo… es como que no supiera en qué
partido duplicar». Sobre los 447 partidos cerrados de producción (28/10-17/11;
la reconstrucción da las bancas de la pantalla al centavo), la clásica cayó de
211 u a 5,50 u: duplicaba a ciegas y sus apuestas de 64 u y 86 u fueron en el
medio, donde no hay ventaja.

**`martingalaCuidada`**: sin medio, la unidad de cada ciclo es el 1 % de la
banca cobrada y tras 3 derrotas seguidas la línea acepta la pérdida (1 · 2 · 4
y corta). Orden real 169,7 u (caída 14 %, apuesta máxima 6,7 u); barajada 1000
veces no quiebra; sin ventaja termina bajo 50 u el 13 % (la clásica quiebra el
60 %). Sin el corte («cuidada sin límite», pedida por el usuario para mirarla,
no se agregó): 134,3 u, caída 44 %, quiebra el 7 % de los órdenes y el 39 % sin
ventaja. Cortar a 4 quiebra el 10 % sin ventaja; a 2 es casi la plana.

**`ganarFijo`** salió de buscar algo mejor que la mixta 3 %. Lo que deja la
plana por unidad, según lo que la casa le da al elegido:

| franja | n | acierta | la cuota pide | plana |
|---|---|---|---|---|
| < 40 % | 81 | 44,4 % | 39,7 % | +12,0 % |
| 40-45 % | 72 | 50,0 % | 45,4 % | +10,0 % |
| medio 45-60 % | 177 | 54,8 % | 55,4 % | −0,3 % |
| 60-70 % | 60 | 75,0 % | 68,7 % | +10,0 % |
| 70 %+ | 57 | 93,0 % | 82,0 % | +13,6 % |

Con el mismo rendimiento en todas las puntas, conviene poner más donde menos
se falla. La regla (`simulacion.GANAR_FIJO`, `TOPE_GANAR_FIJO`):

- cada apuesta busca GANAR el 2,5 % de la banca cobrada: 2,5 % / (cuota − 1),
  sin pasar del doble (5 % de la banca; el tope pega con cuota bajo 1,50);
- no apuesta en el medio;
- no apuesta con el semáforo fuera de verde;
- no apuesta cuando le damos al elegido más de 2 puntos sobre la casa
  (`ALERTA_SOBRE_CASA`: 46 partidos a −14 % ± 17 por unidad contra +9 % de los
  otros 401);
- freno por franja con la regla del método (ventana 50, mínimo 15, z 0,5):
  sorpresas (casa bajo 45 %) y favoritos (60 %+) se pausan por separado.

| | orden real | caída real | barajado: típica · 10 % peor | caída 10 % peor | le gana a la mixta (remuestreo por días) | sin ventaja: bajo 50 u |
|---|---|---|---|---|---|---|
| mixta 3 % | 207,4 | 15,6 % | 205 · 201 | 27,8 % | — | 32,8 % |
| **ganar fijo 2,5 %** | 204,3 | 17,1 % | 253 · 229 | 24,2 % | 78,4 % | **4,6 %** |

Sin el freno y sin exigir verde gana más (a igual riesgo, 280 u en el orden real) pero sin
ventaja termina bajo 50 u el 46 % de las veces: mueve más plata. En el orden
real el freno pausó a destiempo en la primera mitad (126 · 162 por mitades
contra 151 · 138 de la mixta); la mejora está en los remuestreos y en la
protección. Es la misma muestra donde salieron el medio y la alerta: se mide
hacia adelante, al lado de la mixta 3 %.

Lo que se miró y NO separa (mismos 447): el marcador alineado (+5 % contra +7 %), cubrir el empate y apostar
contra el descarte (−2 %: se paga el margen dos veces) y local contra visitante
(+2 % contra +16 %, dentro del error).

**Cuándo no apostar** (usuario, 18/11: «lo que buscamos es aumentar el win
rate y saber cuándo no apostar»). Es lo propio del sistema que separa:

| | n | acierta | la cuota pide | plana |
|---|---|---|---|---|
| todos | 447 | 59,7 % | 56,1 % | +6,7 % |
| apostables (semáforo verde y sin pasarnos de la casa) | 365 | 64,7 % | 58,3 % | +12,0 % ± 4,7 |
| no apostar (no verde o nos pasamos) | 82 | 37,8 % | 46,6 % | −16,6 % ± 12,2 |

La diferencia es de 2,2 errores, algo inflada: las dos reglas se fijaron con
datos que se pisan con estos. El semáforo solo (37 no verdes, −15 % ± 19) casi
no mueve el total; junto con «nos pasamos» sí.

**El control del favorito (18/11).** El elegido coincide con el favorito de la
casa en 428 de 447 y rinde igual (+6,7 % contra +6,8 %). Apostando siempre al
favorito de la casa, por unidad: partidos con parte +6,6 % ± 4,4 (441); mismas
semanas, sin parte, en otras ligas −7,1 % ± 3,0 (862); nuestras 23 ligas antes
(01/08-27/10) −3,5 % ± 2,7 (1.271). No fue una racha general de favoritos ni
algo permanente de esas ligas, y no elegimos partidos dentro de la liga (449 de
497 con parte). La ventaja de base no se puede atribuir al elegido: lo que el
sistema aporta de forma medible es el «no apostar». Toda serie de la
Simulación reparte esa ventaja; si se corta, vuelven a perder el margen (7,6 %).

**La liga, como medición (decisión del usuario, 18/11).** Perú (281), Uruguay
(268), Venezuela (299), Bolivia (344) y Ecuador (242) sumaron 81 partidos a
−32 % ± 10 por unidad contra +15 % del resto, pero se agruparon DESPUÉS de ver
el resultado, y un freno por liga que aprende sobre la marcha no lo captura
(194-212 u contra 207; con las ligas repartidas al azar da lo mismo: cada liga
tiene 13-28 partidos). Los partes de antes cambiaron con las versiones y no
sirven para sostenerlo. Queda como hipótesis con el grupo FIJO (esas cinco
ligas) y cuenta desde los partidos del 18/11/2026: no cambia ninguna apuesta.
Todavía no tiene tabla en la pantalla.

## El equipo contra sí mismo, contra la cuota (21/11/2026)

El usuario, tras Bayern 1-1 Köln: «si sabés que Bayern pierde 1 de cada 8,
en esos 8 decime cuál es el más bajo: el equipo puede compararse contra sí»,
y «no se consideraba que fuese a responder el equipo rival». Bayern venía
ganando 6 de sus últimos 10 oficiales y la casa le daba 87 %; Köln venía
marcando en 8 de 10.

`backend/backtest_forma_cuota.py` (test: `backend/test_backtest_forma_cuota.py`)
lo mide contra la CUOTA, no contra el motor: para el favorito de la casa
(≥ 50 % sin margen), su forma de los últimos 10 oficiales y la del rival,
solo con partidos anteriores, y el residuo ganó − probabilidad de la casa, con
intervalo por bootstrap de equipos y la plana a la cuota media. Señales: la
forma del favorito 20+ pts debajo de lo que le da la casa (o arriba), el
favorito que viene recibiendo, el rival que no pierde o que marca seguido, y
las dos a la vez. Una señal cuenta como firme solo si separa en todo el
período y también en cada mitad, en el mismo sentido. Sin copas nacionales.

**Primera mirada (21/11, 385 partes acreditables, dos meses):** el favorito
con la forma 14+ pts debajo de la casa ganó el 69,5 % contra el 57,6 % que
decía la casa (n 128; la diferencia contra el grupo de forma arriba, IC −0,2
a +21). Al revés de la intuición: la casa mira la calidad, no solo los últimos
resultados (los empates de Bayern venían con xG de 2,5 a 5,1). El rival que no
pierde o que marca no separó (IC −12 a +7). Sin probar en ningún sentido.

**Corrida del padrón (21/11/2026, servidor):** 1.249 favoritos de la casa con
cuota, del 23/08 al 20/11/2026 (las cuotas guardadas no dan para más). Los
favoritos ganaron el 65,8 % contra el 62,6 % que decía la casa, y la plana
dio −2,4 % por el margen. **Ninguna señal separa y se repite.**

| Señal | n | Diferencia contra el resto | IC 95 % |
|---|---|---|---|
| favorito con la forma 20+ pts debajo de la casa (Bayern) | 411 | −1,9 pts | −7,5 a +3,6 |
| favorito con la forma arriba de la casa | 316 | +0,9 | −5,3 a +6,2 |
| favorito que recibió en 7+ de 10 | 697 | −2,6 | −7,9 a +2,3 |
| **rival que no perdió 6+ de 10** | 682 | **−5,2** | **−10,4 a +0,1** |
| rival que marcó en 8+ de 10 | 498 | −2,7 | −7,8 a +2,7 |
| las dos (favorito 20+ debajo y rival que no pierde) | 181 | −4,6 | −11,9 a +3,0 |

- **El favorito contra sí mismo no avisa nada.** Lo de los 385 partes (+12
  pts, «al revés») era ruido.
- **El rival que no pierde** es lo único que se acerca, en la dirección del
  usuario, pero no se repite: −1,8 pts antes del 18/10 (IC −9,7 a +5,4) y
  −8,4 desde el 18/10 (IC −15,1 a −1,1). Donde pesa es en el favorito MEDIO:
  con la casa entre 50 y 70 %, contra un rival que no pierde el favorito ganó
  lo que decía la casa (58,1 contra 58,0 %, n 539, plana −7,0 %); sin ese
  rival le sacó 6 pts a la casa (64,4 contra 58,4 %, n 421, plana +1,9 %).
  Con la casa en 70 %+ casi no cambia (+4,0 contra +6,5 pts). Es una de
  seis señales y el tramo se miró después: un candidato, no una regla.

**Candidato fijado hoy para medir hacia adelante** (como el semáforo: la
regla no se mueve): *favorito de la casa entre 50 y 70 % contra un rival que
no perdió 6+ de sus últimos 10 oficiales* → no apostar. Cuenta desde el
22/11/2026; se re-corre el script con `--json` al juntar unos 300 casos
nuevos de ese grupo y se decide con eso. Hasta entonces no entra al semáforo.

**Validación del candidato** (pedido del usuario, 21/11/2026: «¿no hay forma
de confirmar eso por liga? ¿validar con burbujas?»):
`backend/backtest_rival_resiste.py` (test: `backend/test_backtest_rival_resiste.py`)
no cambia la regla: la pone a prueba (1) contra el NIVEL en los años que la
regla no vio (2019 → agosto 2026, sin cuotas; favorito = 0,5+ de nivel previo,
lo esperado sale de los casos sin la señal del mismo tramo y condición), (2)
contra la casa con el tramo 50-70 % aparte, y (3) liga por liga, con la prueba
del signo. La resistencia del rival se mide de cuatro maneras: la regla
(no perdió 6+ de 10), su racha sin perder de la condición de 3+, esa racha en
su récord y su perfil de doble oportunidad (no pierde el 60 %+ en la
condición). Sobre 73 equipos bajados (sin cuotas), ninguna de las cuatro
separa contra el nivel (la regla: +0,1 pts, IC −4,4 a +5,5, n 1.089) y las
ligas no se inclinan.

**Corrida del padrón (21/11/2026, servidor):** 43.160 favoritos por nivel
(2019-01 a 2026-11, 8.954 partidos de copa nacional fuera) y 1.253 por casa.
Residuo > 0 = con ese rival el favorito no gana MÁS de lo esperado.

| Resistencia del rival | Contra el nivel (años sin cuota) | Épocas | Ligas en el sentido | Contra la casa |
|---|---|---|---|---|
| no perdió 6+ de 10 (la regla) | **+2,6 pts** (IC +1,4 a +3,8, n 18.317) | +1,9 y +3,2, las dos separan | **45 de 64** (p 0,002) | −1,0 (IC −4,2 a +2,7, n 681) |
| racha sin perder de la condición 3+ | +0,7 (IC −0,6 a +2,3) | no | 26 de 48 | −0,7 |
| esa racha en su récord | −1,5 (IC −4,3 a +1,2) | no | 9 de 19 | +3,7 (n 40) |
| no pierde el 60 %+ en la condición (perfil DC) | **+8,5 pts** (IC +7,3 a +9,7, n 21.687) | +9,2 y +7,6 | **64 de 73** | −2,2 (IC −5,7 a +1,3, n 633) |

Lectura:

- **El rival que resiste es real en el fútbol**: contra lo que dice el nivel,
  el favorito gana menos contra un rival que viene sin perder y, mucho más,
  contra uno que históricamente no pierde en esa condición. Siete años, dos
  épocas, la mayoría de las ligas. Es lo mismo que el §15.1 de REVENTON ya
  había medido sobre el motor (el perfil DC lo mejora).
- **La casa ya lo cobra.** Contra la cuota los dos dan cero (−1,0 y −2,2 pts):
  el favorito contra ese rival gana lo que la casa dice. No hay valor en
  dejar de apostarle ni en apostarle en contra; la plana pierde el margen
  igual que en cualquier favorito.
- **Las burbujas no lo ven**: la racha sin perder abierta (3+ o en récord) no
  separa ni contra el nivel. La resistencia está en el perfil largo y en la
  forma, no en la racha.
- **Reserva**: lo esperado se estandariza con dos tramos de ventaja (0,5-1,0 y
  1,0+). Dentro de cada tramo, un rival que no pierde puede estar algo más
  cerca en nivel, y eso infla el «contra el nivel». Contra la casa no hay ese
  problema.

**El candidato** (favorito de la casa 50-70 % contra un rival que no perdió
6+ de 10 → no apostar) **no tiene base contra la casa**: en ese tramo, −0,2
pts (IC −4,6 a +4,3, n 538). Sigue anotado con su fecha, pero sin esperar
que separe. Para el análisis, sirve como LECTURA: cuando el motor se aparta
de la casa (o no hay cuota), el perfil DC del rival es lo que el nivel no ve.

**Leído como lo usa el método (el usuario, 21/11/2026: «nos guiamos del win
rate y de en qué partido no se puede confiar; no buscamos ventaja sobre la
casa»).** La pregunta entonces no es si la casa lo cobra sino si el ACIERTO
baja con la señal. Baja en todos los cortes, siempre en el mismo sentido:

| Grupo | Rival que no perdió 6+ de 10 | Rival que viene perdiendo |
|---|---|---|
| nuestros elegidos, todos (385 partes) | 54,8 % (n 217) | 60,2 % (n 171) |
| semáforo verde | 57,1 % (n 189) | 62,0 % (n 158) |
| semáforo verde y le dimos 60 %+ | 76,6 % (n 47) | 92,6 % (n 54) |
| padrón, favorito de la casa 50-70 % | 58,1 % (n 539) | 64,4 % (n 421) |
| padrón, favorito de la casa 70 %+ | 81,1 % (n 143) | 83,6 % (n 146) |

Siete años contra el nivel dan lo mismo en chico (+2,6 pts de «no gana»). El
tamaño honesto es de 2 a 6 puntos de acierto; el salto del verde 60 %+ (16
pts) sale de 101 partes y casi seguro está inflado. Y la señal es común: más
de la mitad de los elegidos tienen un rival que resiste, así que como «rojo»
dejaría fuera la mitad de las apuestas.

**Candidato para el semáforo, a medir hacia adelante desde el 22/11/2026**
(regla congelada; no cambia el semáforo hasta medirlo): *verde con un rival
que no perdió 6+ de sus últimos 10 oficiales → amarillo*. Se compara el
acierto del verde puro contra el verde con rival que resiste en los partes
desde esa fecha; la forma del rival se calcula después con
`/constantes/{id}?antesDe=` (no tiene fuga), así que no hace falta tocar la
app para medirlo.

**Por segmento** (usuario, 21/11/2026: «segmentar para equipos fuertes como
Bayern o Arsenal, donde la cuota está desbalanceada, para ampliar lo que
cazamos»). `backtest_rival_resiste` mide ahora, dentro de cada segmento
(favorito, muy favorito, gigante —nivel 3,5+ y 1,0+ de ventaja—, gigante con
1,5+, gigante de local, casa 70 %+ y 80 %+), cuánto falla el favorito con la
señal y sin ella, qué parte de los tropiezos caza, y la diferencia contra los
sin señal del MISMO tramo de 0,1 de ventaja (para no confundir la señal con
un rival más cercano en nivel), por época. **Primera mirada, 73 equipos sin
cuota:** en el total de favoritos la señal no pesa (−1,7 pts); en los
gigantes falla 43 % con el rival que no perdió 6+ de 10 contra 30 % sin él,
caza 2 de cada 3 tropiezos, y contra el mismo tramo de ventaja queda en +8
a +12 pts, con intervalos todavía anchos.

**Corrida del padrón (21/11/2026, servidor, 43.167 favoritos por nivel
2019-2026; «diferencia» = contra el mismo tramo de 0,1 de ventaja):**

| Segmento | Rival que no perdió 6+ de 10 | Rival que no pierde el 60 %+ en la condición (perfil) |
|---|---|---|
| favorito (0,5+) | falla 51 / 46 % · +1,2 (no separa) | falla 55 / 41 % · **+7,4** · caza 60 % · se repite |
| muy favorito (1,0+) | +1,0 (no separa) | falla 51 / 35 % · **+9,4** · caza 57 % · se repite |
| gigante (nivel 3,5+, 1,0+) | +2,1 (justo en el borde) | falla 45 / 30 % · **+8,2** · caza 67 % |
| gigante con 1,5+ | +3,8 (separa, no se repite) | falla 40 / 26 % · **+9,6** · caza 62 % |
| gigante de local | +1,8 (no separa) | falla 35 / 28 % · +3,3 |
| casa 70 %+ (n 291) | falla 19 / 17 % | falla 19 / 17 % |
| casa 80 %+ (n 75) | falla 14 / 8 % | falla 13 / 9 % |

- **La señal que sirve no es la forma reciente sino el PERFIL**: el rival que
  históricamente no pierde en esa condición. Con el control fino de ventaja,
  la forma queda en 1-4 pts (lo de los 73 equipos se achicó); el perfil queda
  en 7-10 pts en todos los segmentos de favoritos, en las dos épocas. Lo que
  la burbuja abierta no ve (§15.1 de REVENTON lo había medido sobre el motor).
- **Es un punto ciego del NIVEL, no de la casa**: con la cuota de 70 %+ el
  favorito falla casi igual con y sin el perfil (19 contra 17 %, 291 casos,
  pocos para cerrar). Donde nuestro número sale del motor (o no hay cuota en
  la app), el perfil del rival es lo que falta.

**Segundo candidato del semáforo, congelado el 22/11/2026** (se mide hacia
adelante junto al primero, sin tocar la app): *verde cuyo rival no pierde el
60 %+ de su historia en la condición de hoy (perfil DC de la tarjeta) →
amarillo*. Si los dos se sostienen, manda el de mayor diferencia de acierto.

## Las burbujas: cuándo no apostar (21/11/2026)

El usuario, tras Sportivo Ameliano 1-0 Sportivo Luqueño (1632063): «las
burbujas no tienen que decir quién gana, solamente cuándo no apostar» y «no
nos importa si la casa ya cobra». `backend/backtest_semaforo_burbujas.py`
(REVENTON §19) pinta el semáforo con la **tarjeta** de cada lado (la espina
que da la historia sola, `espinaTarjeta`) en lugar de la espina del
analista, y mira cuánto más pierde o empata el elegido con cada señal.
Corrida del padrón (21/11/2026; 71.781 favoritos por nivel 2019-2026, 2.648
favoritos de la casa desde agosto). Falla = el elegido no gana:

| tramo de la casa | marca no verde | falla con / sin | caza |
|---|---|---|---|
| todos | 35,5 % | 50,0 / 42,4 | 39 % |
| 45-60 % | 32,7 % | 50,3 / 45,1 | 35 % |
| 60 %+ | 23,8 % | 29,6 / 21,5 | 30 % |
| 70 %+ | 18,9 % | 18,2 / 17,8 | — |

Por nivel, 2019-2026: no verde 60,7 contra 50,3 % (rojo 61,6 contra 51,0),
en las dos épocas y en 41 de 55 ligas. En 70 %+ el semáforo de las tarjetas
no avisa; ahí avisa otra cosa: **el favorito que viene de empatar** (su K
total en 0, sin burbuja abierta) no ganó el 35,4 % contra 14,4 % (n 48; en
60 %+, 32,2 contra 21,5). No avisan (el elegido falla igual o menos): su
racha + en el extremo, que venga de perder, el rival que viene ganando y el
cruce de las dos burbujas.

Son ~100 combinaciones de señal y tramo con 2.648 favoritos de la casa: se
congela y se mide hacia adelante, sin tocar la app ni el semáforo.

**Tercer candidato del semáforo, congelado el 22/11/2026**: *elegido de la
casa por debajo de 70 % con el semáforo de las tarjetas en amarillo o rojo →
no apostar*. Amarillo o rojo con la misma regla de `analisis/semaforo.py`,
pero con la tarjeta de cada lado (`reventonCalculado.*.espinaTarjeta` del
parte, de la K total): rojo = la tarjeta del elegido dice que pierde;
amarillo = dice empate, o la del rival dice que gana o empata.

**Cuarto candidato del semáforo, congelado el 22/11/2026**: *elegido de la
casa de 70 %+ que viene de empatar (K total en 0 antes del partido) → no
apostar*.

**Cómo se miden** (los cuatro candidatos, juntos): en los partes desde el
22/11/2026 (00:00 de Lima), sin copas nacionales, el acierto del elegido con
la señal contra sin ella en su tramo, con los escalones de no-verdes del
semáforo (30 para mirar, 60 para decidir). Se juzga por acierto: cuánto más
pierde el elegido con la señal y qué parte de los tropiezos caza; nunca
contra la casa. La tarjeta y la K salen del parte y de
`/constantes/{id}?antesDe=` (sin fuga): no hace falta tocar la app para
medirlos.

**Quinto candidato del semáforo: el juicio del analista** (21/11/2026,
sad-analysis v4.8, 6-F; usuario: «sería bueno que también el analista diga: en
este partido creo que no entro»). El analista escribe en el parte
`pronostico.entrar` (entraria · dudo · noEntraria, con motivo de una lista
cerrada). *Elegido con «dudo» o «noEntraria» → no apostar.* La lista de
Partidos lo pinta (✋), así que el usuario lo ve; el analista sigue sin ver el
semáforo. Se mide desde la hora de subida de la v4.8 (`SUBIDA_VERSION`) con
los mismos escalones, por acierto: cuánto más pierde el elegido con su «no
entraría» que con su «entraría». **Desde el 22/12/2026 la duda por el once se
decide de nuevo con los dos onces oficiales** (ENTRAR-SIN-REVISAR): la decisión
que queda es la última antes del pitazo, así que habrá menos «dudo» por el once
que antes; al leer la serie, separar antes y después de esa fecha.

**Primera mirada hacia atrás** (21/11/2026, a pedido del usuario; no decide
nada): los candidatos 3 y 4 salieron del padrón histórico, así que los partes
del 13 al 21/11 (99 sin copas nacionales) son datos que no vieron. Elegido de
la casa bajo 70 % (87): con las tarjetas en amarillo o rojo ganó **14 de 22
(64 %)**, en verde **18 de 39 (46 %)** y sin dato 11 de 26: **al revés** de lo
que dice el candidato 3, con un margen de error de ±20 pts. Elegido de 70 %+
que venía de empatar: 2 de 2 ganados (Lituania, Alemania en Serbia). Muestra
mínima: la regla queda congelada y se decide con los 60 marcados desde el
22/11; si en 30 sigue al revés, el escalón la da por `no_se_sostiene`.

## Verde sin alertas (24/11/2026)

El usuario: «agrega las dos series a la simulación; también Martingala Cuidada y
Ganar Fijo adaptadas al verde sin alertas fuera del medio». Cuatro series
nuevas en `simulacion.ESTRATEGIAS`, cada una con su gráfica:

| serie | la que adapta | además no apuesta si… |
|---|---|---|
| `metodoVerdeSinAlertas` | `metodoVerde` (1 % y freno por tramo) | DESCONFIAR sobre el elegido o su burbuja en riesgo **alto** |
| `metodoVerdeSinAlertasFueraMedio` | lo anterior | y la casa le da al elegido 45-60 % |
| `martingalaCuidadaSinAlertas` | `martingalaCuidada` (ya sin el medio) | fuera del verde, DESCONFIAR o riesgo alto |
| `ganarFijoSinAlertas` | `ganarFijo` (ya en verde y sin el medio) | DESCONFIAR o riesgo alto |

La regla (`simulacion.bloqueo_sin_alertas`) mira DESCONFIAR en toda la
historia (la sellada manda; si no, `alerta_confianza`), no desde el 10/11, y
el riesgo de la burbuja total del elegido. El «muy alto» no entra: su elegido
ganó 66 % (32) en las dos semanas, contra 41 % del alto (63).

**Lo medido el día en que se armó** (partes cerrados bajados con el token de
Cowork, 1 u plana, mismas apuestas): 28/10-09/11 (167), verde 59,1 % (+6,5 u),
sin alertas 62,5 % (+9,1 u), sin alertas y fuera del medio 70,7 % (+12,3 u, 58
apuestas); 10/11-24/11 (227), verde 56,2 % (−14,7 u), sin alertas 62,9 % (+3,4
u), sin alertas y fuera del medio 69,9 % (+9,1 u, 93 apuestas). Por separado,
el semáforo no verde y DESCONFIAR separan en los dos periodos (el elegido gana
31-44 % con ellos contra 55-60 % sin ellos); el riesgo alto solo en el segundo.

**Se armó mirando esos partidos**: vale lo que pase desde el **25/11/2026**
(`SIN_ALERTAS_DESDE`). La rutina de los lunes lo informa en la sección «Verde
sin alertas» de `python -m backend.contacto`, contando solo desde esa fecha.

## El 1X2 ciego: nuestra lectura sin la casa (22/11/2026)

El usuario, al ver la banca caer 15 días seguidos: «no tenemos porcentaje
propio anotado y calibrándose. El analista se manda sus páginas de análisis,
se mete sus horas de feedback, para seguir a la casa… Tenemos como prioridad
mejorar el acierto, NO SACARLE MARGEN A LOS NÚMEROS DE LA CASA».

**Lo medido ese día** (393 partes 28/10-22/11 bajados con el token de Cowork y
pasados por `simulacion.simular`; la pantalla tenía 539):

| | partidos | acierto | la cuota pedía | plana | siempre al favorito de la casa |
|---|---|---|---|---|---|
| 28/10-07/11 | 150 | 61,3 % | 51,5 % | +11,4 % | +16,0 % |
| 08/11-22/11 | 243 | 53,1 % | 53,6 % | −9,2 % | −7,2 % |

- El elegido fue el favorito de la casa en el **97,5 %** de los partidos y
  quedó en promedio a **1 punto** de su probabilidad. La curva de la banca fue
  la curva de los favoritos: subieron de más hasta el 07/11 (no ganaron 37 de
  cada 100) y después se cayeron (no ganaron 46 de cada 100).
- Las reglas de anclaje del sad-analysis (v4.1 «el empate parte del mercado»,
  «el favorito no se recorta»; v4.5 «no restan bajo el mercado») corrigen el
  número HACIA la casa después de leerla, y la lectura propia no quedaba
  guardada: **no se podía saber si leemos bien o mal**. Los 10 partidos en que
  el elegido no fue el favorito (acertó 2) son los pocos donde la lectura
  sobrevivió a esas reglas, no una medición de la lectura.
- Lo que sí separó en los 15 días malos: el semáforo en duda o no apostar (28
  partidos, 32 % contra 56 % en «confirma») y el tramo de 60 %+ de la casa
  (+7 % y +8,5 % por unidad, las dos mitades).

**El ciego** (`backend/analisis/ciego.py`): el 1X2 del analista ANTES de ver
la cuota, sellado con `POST /analisis/cowork/{id}/ciego` (`{local, empate,
visita, porque}`), una vez, antes del parte y del pitazo (un parte de otra
fecha, el aplazado de `aRehacer`, no cuenta: `parte.existe_vigente`, 1491; tampoco el ciego
sellado para la fecha vieja: no abre la casa y el sello nuevo lo reemplaza, guardado en
`parte_ciego_anterior`, `ciego.vigente`, 1563). Con el token de
Cowork, las cuotas de un partido por jugarse dan 409 hasta el sello y la
`ventajaPorFuerza` del TDE viaja tapada (sale de la cuota). El maestro y la web
leen todo como siempre. La prensa puede traer cuotas: el prompt pide no
buscarlas, y eso no se puede verificar.

**Cómo se mide** (`ciego.resumen`, campo `ciego` de `GET /analisis/simulacion`,
tabla «Nuestro 1X2 ciego» arriba en Simulación, sección «1X2 ciego» de
`python -m backend.contacto` los lunes): desde los partidos del **23/11/2026**,
en las cerradas con ciego, el acierto del elegido del ciego, del publicado y
del favorito de la casa **en los mismos partidos**, con su IC; el desacuerdo
(el ciego no eligió al favorito: quién acertó); y la calibración del ciego por
tramo (lo que dijo contra lo que pasó). El Brier y la distancia a la casa van
como información. Con menos de 60 partidos es observación.

**Lo medido en los primeros 31** (todos del domingo 22/11, bajados el 24/11
con el token de Cowork; con el `DESDE` en el 23/11 la tabla de la app los
dejaba fuera y desde ese día cuenta desde el 22/11): ciego, publicado y
favorito de la casa acertaron los TRES 21 de 31; el Brier del ciego fue 0,519
contra 0,475 del publicado y 0,471 de la casa. El ciego le dio a su elegido 9
puntos menos que la casa en promedio y comprimió todo hacia el medio: dijo
45 % y ganó 36 % (14), dijo 53 % y ganó 100 % (10), dijo 63 % y ganó 80 %
(5); al empate le dio 26,5 % y hubo 3 empates (10 %). El publicado quedó a 1,1
puntos de la casa: las reglas de anclaje lo devuelven a la cuota (DEUDA 42).
Observación de un día, no conclusión.

**El espejo** (24/11/2026, usuario: «feedback inmediato y empezar a calibrar
esos porcentajes»): `GET /analisis/cowork/ciego/espejo` (`ciego.espejo`) es
esa misma calibración propia SIN la casa, para que el analista la lea ANTES
de sellar: por tramo, lo que le dio al elegido contra lo que ganó (`lectura`
corto / largo desde 5 partidos y 10 puntos de desvío) y el empate dicho contra
el que hubo. Se recalcula en cada llamada (cada veredicto cerrado ya entra:
ese es el feedback inmediato) y la corrida de partes lo pide una vez y lo pasa
a cada subagente. No corrige el número solo: el analista dice en el `porque`
si lo usó. La rutina de los lunes («contacto y semáforo») lo informa con la
sección «1X2 ciego». Recalibrar el 1X2 del motor con eso (de donde sale lo
plano) pide 60 cerrados y el backtest a la vista, en los dos lados.

**Las dos lecturas** (24/11/2026, usuario: «o gana el local o no gana, y el
que no gane involucra empate y derrota… cuando se cruzan con el otro, los dos
tienen un evento en común»; y «si suman más de 100, hacer que calce»): desde
ese día el ciego no reparte un 1X2 sino dos preguntas de sí o no, una por
equipo (`{ganaLocal, ganaVisita, porque}`). El empate es lo que comparten los
dos «no gana»: P(empate) = P(no gana local ∩ no gana visita) = 100 −
ganaLocal − ganaVisita. Si las dos suman más de 100 se cruzan: el empate lo
pone el motor (`unXDos`, del nivel, no de la cuota) y local y visita se
reparten el resto en su proporción (`ciego.calzar`, marcado `cruzadas`). Lo
escrito queda guardado tal cual y el espejo calibra cada lectura contra si
ese equipo ganó: dos datos por partido, la calibración más rápida. Un partido
con las lecturas cruzadas es un partido que no leímos claro: se cuenta aparte
(`cruzadas` del espejo) para ver si avisa cuándo no apostar.

**La calibración de las dos lecturas contra los resultados** (24/11/2026,
usuario: «se tiene que salir de lo que dice el analista y calibrar con los
resultados; incluso podemos tomar más resultados pasados»):
`backend/analisis/calibracion_lecturas.py`, una curva por lado,
logit(calibrada) = a + b·logit(dicha), con un previo en la identidad. Medido
ese día con `python -m backend.backtest_calibracion_lecturas` sobre 394 partes
cerrados desde el 28/10 (las lecturas son el 1X2 publicado, casi la casa) y
28 ciegos:

- **Lo dicho comprime hacia el medio**, en los dos lados y en la muestra
  entera: el local que dijimos 68 ganó 78 (69), el de 84 ganó 93 (15); la
  visita que dijimos 48 ganó 58 (66) y la de 67 ganó 78 (32). La curva sale
  con b ≈ 1,46 (local) y 1,35 (visita).
- **Fuera de la muestra no se sostiene.** Corte 80/20 (aprende de 315, mide
  en 79 desde el 21/11): logLoss local 0,5832 → 0,5814 y visita 0,5628 →
  0,5621, una mejora que no se distingue de cero, con cualquier previo (0,25
  a 2). **Semana a semana** —lo que haría la rutina de los lunes—, en 228
  partidos: local 0,5717 → 0,5718 y visita 0,5414 → **0,5509 (peor)**. La
  curva aprendió de las semanas en que los favoritos ganaron de más (b ≈ 1,6
  hasta el 08/11) y la aplicó a la semana en que se cayeron.
- Es la misma falla de la temperatura del 25/10 (sad-analysis v4.1, 6-B,
  «Calibración de la cohorte»): lo que aprende la curva es la racha de los
  favoritos de esas semanas, no un error estable del analista.
- **En el ciego** (28), la curva del publicado mejora un poco (local 0,6272
  → 0,6202; visita 0,5990 → 0,5979); la propia del ciego tiene 28 partidos.

**Con la ventana de dos semanas** (el mismo día, usuario: «solo usa los partes
más recientes, las dos últimas semanas es suficiente; las muy antiguas fueron
leídas con una versión muy antigua de skills»; `VENTANA_DIAS = 14`, la curva y
el backtest solo leen esos días): 227 partes desde el 09/11. Lo publicado
reciente está **casi calibrado** (local que dijimos 68 ganó 73, n 45; visita
de 48 ganó 53, n 34; b ≈ 1,24 y 1,11) y la curva **empeora fuera de la
muestra en los dos lados**: corte 80/20 local 0,6025 → 0,6237 y visita 0,5242
→ 0,5299; semana a semana local 0,5819 → 0,5907 y visita 0,5521 → 0,5562. La
compresión fuerte de arriba venía de las semanas viejas.

**Decisión de ese día**: la curva **no entra al número publicado**. Vive en
el espejo (`curvas`) como información para el analista, y se vuelve a medir
con el backtest semana a semana cuando el ciego llegue a 60 cerrados y con
más semanas: entra solo si la prueba semana a semana mejora en los dos lados.

**Lo que decide**: si el ciego acierta más que la casa en algún grupo de
partidos (sobre todo donde no coinciden), ahí se apuesta a nuestro lado
aunque la casa diga otra cosa. Si no, sabremos que leemos mal y qué arreglar
en la lectura. Y se revisan con eso las reglas de anclaje v4.1-v4.5 (DEUDA
42), que se justificaron por el error de los números, no por el acierto.


**La tabla con el ciego, primera mirada (25/11/2026, 40 partes cerrados sin
copas; se revisa al llegar a 60, junto con la regla 6-B, DEUDA 42).** En los
mismos partidos, el elegido del ciego acertó 27 de 40 (68 %) y el del
publicado 26 de 40 (65 %); los dos eligen igual en 37. El ciego dice 51 % en
promedio y su elegido gana el 68 %: se queda corto (en su tramo 55-65 % ganó
10 de 12), y sus porcentajes calibran peor (Brier 0,518 contra 0,492).
Cuando el ciego le dio a su elegido 10+ puntos menos que el publicado (17
partidos, como el City–Napoli: 57 contra 73), el elegido ganó 13. Con el City:
sin la 6-B, el City–Napoli quedaba en 57 % y no se apostaba con un umbral de
60 %; pero calibrar ese 57 contra los resultados lo sube a 75-80 %, porque el
ciego se queda corto en general. La pregunta para los 60: ¿la lectura sin el
ancla acierta MÁS que la casa en algún grupo de partidos?

## El favorito que viene fallando (25/11/2026)

El caso: Manchester City ganó 1 de 7 (24/10 → 24/11) con la casa dándole
entre 55 y 75 % en cada uno, y el sistema no marcó nada. La alerta
DESCONFIAR no podía encenderse: SOBRE-LA-CASA pide nuestro número 2+ puntos
sobre la casa y 6-B lo pega a ella; BURBUJA-DE-UN-PARTIDO pide una racha +.
Lo demás empujaba al rebote: la regresión al nivel decía «gap fuerte ·
mejora» (+0,88 ante Fulham, +0,70 ante Napoli) y la burbuja «−» con riesgo
alto decía que la racha de no ganar se cortaba.

Lo que se descartó antes, sobre los 410 partes cerrados desde el 28/10 (160
favoritos de la casa con 50 %+, sin copas):

| Señal | n con | Gana con | Casa decía | Lectura |
|---|---|---|---|---|
| motor 15+ pts bajo la casa | 80 | 80,0 % | 69,6 % | al revés: gana MÁS |
| ciego 10+ pts bajo la casa | 17 | 82,4 % | 67,8 % | al revés |
| el analista «dudo» | 43 | 69,8 % | 65,0 % | no separa (−4,4, IC −20 a +10) |

**La señal, fijada antes de mirar**: el residuo de los últimos 5 partidos
oficiales del favorito (victorias − victorias esperadas) en −1,5 o menos.

- **Contra la cuota de cada previo** (1.890 favoritos con cuota, agosto →
  24/11): ganó el 51 % contra el 61 % que decía la casa, n 49, −14 pts con
  IC −28,6 a 0,0. En el City habría marcado Fulham y Napoli. Pista, no
  prueba: tres meses de cuotas, con el hueco del 18/09 al 11/10.
- **Contra el nivel, 5 años** (pedido del usuario;
  `backend/backtest_favorito_falla.py --desde-dir`, 1.595 equipos de las
  ligas con cuota bajados por la API, 38.054 favoritos por nivel del
  25/11/2021 al 24/11/2026, 10.850 partidos de copa nacional fuera): **no
  separa**.

| Variante (contra el nivel) | Marca | Falla con / sin | Diferencia (IC 95 %) |
|---|---|---|---|
| 5 en −1,5 (la fijada) | 2,9 % | 51,1 / 50,0 % | −1,3 (−4,5 a +1,6) |
| 3 en −1,0 | 8,0 % | 52,0 / 49,9 % | +0,3 (−1,5 a +1,8) |
| 5 en −1,0 | 8,1 % | 51,3 / 49,9 % | −0,8 (−2,4 a +1,1) |
| espejo: 5 en +1,5 | 16,2 % | 47,5 / 50,5 % | −0,1 (−1,8 a +1,6) |

Diferencia = cuánto más NO gana el favorito con la señal que los sin señal
de su mismo tramo fino de ventaja y condición. Ninguna variante separa ni
se repite por época; las ligas no se inclinan (la de 3: 20 en el sentido,
19 al revés). El test planta una crisis y la detecta, así que con este
tamaño un efecto de 5 puntos se habría visto. Lo único que asoma es el
gigante (nivel 3,5+ y 1,0+ de ventaja): +8,0 pts con la de 5 en −1,0 (IC
−0,8 a +17,3, unos 120 casos); se miró después y no es una regla.

**Solo grandes en temporada internacional** (pedido del usuario el mismo
día; `--grandes 3.0 --temporada-internacional`). Grande = liga principal en
la lista `LIGAS_GRANDES` (las cinco grandes de Europa, Portugal, Países
Bajos, Brasil y Argentina) **y** nivel mediano de los 5 años ≥ 3,0. Sin la
liga, el corte de nivel metía a La Fiorita, Kauno Žalgiris o Lincoln Red
Imps (el nivel es relativo a cada liga). Quedan 28 equipos: City, Bayern,
Real Madrid, Barcelona, PSG, Liverpool, Arsenal, Inter, Juventus, Napoli,
Atlético, Leverkusen, Dortmund, Leipzig, Benfica, Porto, Sporting, Braga,
Ajax, PSV, Feyenoord, AZ, Twente, Lens, Flamengo, Palmeiras, River y Boca.
Se evalúan sus partidos oficiales de cada temporada en que jugaron un torneo
internacional de clubes: 3.574 favoritos por nivel.

| Variante (contra el nivel) | Marca | Falla con / sin | Diferencia (IC 95 %) | Por época |
|---|---|---|---|---|
| 5 en −1,5 (la fijada) | 0,8 % (30) | 40,0 / 34,1 % | +2,3 (−14,9 a +17,3) | sin muestra |
| 3 en −1,0 | 3,5 % | 35,4 / 34,1 % | −1,9 (−9,5 a +5,2) | −11,3 y +8,7 (al revés) |
| 5 en −1,0 | 3,1 % | 38,4 / 34,0 % | +0,8 (−9,1 a +9,5) | −3,4 y +5,9 |

En un grande la mala racha contra su nivel casi no pasa (30 casos en cinco
años) y, cuando pasa, no separa. **El City no es un caso de esta señal**: su
nivel bajó de 4,08 (14/10) a 3,11 (04/11) y ante Fulham y Napoli ya no era
favorito por nivel (menos de 0,5 de ventaja). El nivel y el motor (49 %) lo
bajaron; la casa lo sostuvo en 69 y 75 %, y el número publicado siguió a la
casa (6-B).

**Lectura**: el que viene fallándole a su nivel gana lo que dice su nivel
(el nivel ya baja con la mala racha). Contra la casa queda la pista de tres
meses, sin muestra para decidir. No entra al semáforo ni a la alerta. Se
re-corre contra la casa (`--padron` en el servidor, que tiene todas las
cuotas) cuando haya seis meses de cuotas sin hueco.

## Las alertas del parte, calibradas (25/11/2026)

El usuario, tras el City: «veamos las señales que decían que no debíamos
apostar y calibremos». En los partes del City saltaron T.54-B sobre el City
(Maresca, que hereda el ciclo de Guardiola) en todos, EFE-EMPATE-TECNICO en
todos y DIV-MOTOR-MERCADO en cuatro; ninguna entra a DESCONFIAR. Sobre 370
partes cerrados desde el 28/10 con el elegido local o visita (sin copas;
el elegido no ganó el 44,6 %), cada alerta según caiga sobre el ELEGIDO,
el RIVAL o el partido. Diferencia = cuánto más no gana el elegido con la
alerta que sin ella, en el mismo tramo de 10 puntos de la casa; mitades
cortadas el 15/11. Con ~40 señales, 2 «separan» por azar.

| Señal | n | No gana con / sin | Diferencia (IC 95 %) | Mitades | Lectura |
|---|---|---|---|---|---|
| FUERA-EN-LA-HOJA sobre el elegido | 135 | 52,6 / 40,0 % | +9,3 (−1,6 a +19,2) | +13,7 y +7,6 | candidata |
| T.54-B sobre el elegido | 17 | 52,9 / 44,2 % | +17,4 (−7,4 a +40,0) | +16 y +15 | sin el City (3 casos): 6 de 14, la casa decía 40 % |
| FACTOR-X sobre el elegido | 20 | 55,0 / 44,0 % | +16,3 (−1,8 a +34,7) | +26 y +5 | poca muestra |
| EJE-DEBUTANTE sobre el elegido | 83 | 51,8 / 42,5 % | +6,5 (−4,4 a +17,6) | +8 y +5 | poca muestra |
| DESCONFIAR | 48 | 54,2 / 43,2 % | +3,9 (−10,3 a +17,2) | +2 y +9 | no separa |
| el analista «dudo» | 82 | 46,3 / 44,1 % | +2,1 | — | no separa |
| EFE-EMPATE-TECNICO | 247 | 42,1 / 49,6 % | −4,5 | −8 y −2 | no avisa |
| FAMILIA-RECORD sobre el elegido | 102 | 36,3 / 47,8 % | −13,2 (−23,9 a −2,4) | −9 y −16 | al revés: gana MÁS |
| DIV-MOTOR-MERCADO sobre el elegido | 36 | 11,1 / 48,2 % | −14,2 (−26,5 a −2,2) | −15 y −13 | al revés: gana MÁS |
| motor 15+ pts bajo la casa | 73 | 21,9 / 50,2 % | −4,8 | −14 y +7 | no avisa |

**Lectura**: ninguna alerta del parte marca con muestra dónde no apostar.
La que más se acerca es **FUERA-EN-LA-HOJA sobre el elegido**: el análisis
contaba de banco a alguien que salió titular, o sea que se leyó otro once.
Es una falla del proceso y suena con la hoja publicada, antes del pitazo.
FAMILIA-RECORD y DIV-MOTOR-MERCADO sobre el elegido van al revés: con ellas
el elegido gana más. Ninguna mueve el semáforo ni la alerta; FUERA-EN-LA-HOJA
queda como candidata para medir hacia adelante con 300 partes más. El
análisis se corrió suelto (scratchpad), no hay script en el repo.

## El número, no el color (25/11/2026)

El usuario, tras ver el semáforo por razones: «no usemos semáforo, usemos algo
más continuo». Medido hacia atrás sobre los mismos 1.018 partes (14/09 →
25/11/2026, sin copas nacionales, elegido local o visita).

**Para decir qué elegido va a perder, el número que publicamos sabe más que
cualquier semáforo.** AUC en los 425 partes desde el 04/11 (0,5 = moneda): el
porcentaje publicado solo 0,706; el semáforo calibrado por razones 0,581; el
de las espinas 0,534. Sumarle razones al número (del parte, de las burbujas
completas con `antesDe`, del nivel largo, de la forma o de la cuota) lo
empeoró: entre 0,61 y 0,69. Recalibrar el número con una curva aprendida en
lo viejo tampoco mejoró lo nuevo (log-loss 0,6195 contra 0,6207).

**El winrate según lo que decimos del elegido** (cada fila es solo ese tramo):

| Decimos | Partidos | Ganó | Hasta 04/11 | Desde 04/11 |
|---|---|---|---|---|
| menos de 40 % | 173 | 39 % | 45 % | 30 % |
| 40-45 % | 205 | 49 % | 48 % | 50 % |
| 45-50 % | 167 | 46 % | 47 % | 44 % |
| 50-55 % | 123 | 55 % | 59 % | 49 % |
| 55-60 % | 117 | 64 % | 67 % | 59 % |
| 60-65 % | 84 | 73 % | 79 % | 66 % |
| 65-70 % | 58 | 79 % | 77 % | 81 % |
| 70 % o más | 91 | 88 % | 83 % | 91 % |

Apostando solo desde un umbral, el elegido ganó (hasta 04/11 · desde 04/11):
55 %+ 74,6 · 75,1 % (el 34 % de los partidos, evita el 80 % de las
derrotas); 60 %+ 80,2 · 80,3 % (23 %, evita el 90 %).

**Qué es ese número**: casi todo es el método anterior (1.006 de 1.018
partes), con el número a 2,4 puntos de la casa por la regla 6-B. Mientras el
número siga al mercado, la tabla mide el número de la casa; si se saca la 6-B
o las dos lecturas lo alejan, la tabla se rehace con los partes nuevos.

**En la simulación** (las series por color no se tocan: son la medición fija
desde el 13/11): la serie **«Método 55 %+»** (`metodo55`,
`simulacion.UMBRAL_METODO`) es el método (1 % de la banca y el mismo freno
por tramo) apostando solo con el elegido a 55 % o más, sin mirar el color.
Sobre las 368 apuestas cerradas desde el 28/10 (contacto.armar, los mismos
partes): 124 apuestas, banca 104,7 y caída máxima 5,4 %, contra el método en
verde 230 apuestas, 82,7 y 18,8 %, y el método verde sin alertas 158, 102,1 y
7,6 %. El umbral de 55 % salió de esta misma tabla: es un punto elegido
mirando el pasado.

**«Método 55 %+ sin alertas»** (`metodo55SinAlertas`, usuario el mismo día):
el 55 %+ sin DESCONFIAR sobre el elegido ni su burbuja en riesgo alto, las
dos alertas del «verde sin alertas» sin el color. En los 1.018 partes, el
elegido ganó 80,5 % hasta el 04/11 y 78,0 % después (245 partidos), contra
74,9 % del 55 %+ solo; dentro del 55 %+, con DESCONFIAR ganó 62 % (sin, 77 %)
y con riesgo alto 67 % (sin, 77 %). Exigir además el verde no suma (78,4 %).
En la simulación desde el 28/10: 92 apuestas, 75 ganadas, banca 109,0 y caída
máxima 3,0 %. Las dos alertas se eligieron el 24/11 con esos mismos partidos.

**El City** con el número: Villa 44 % (no se apuesta; perdió), Brighton 56 %
y Forest 55 % (se apuestan; perdieron), Fulham 69 % y Napoli 73 % (se
apuestan; empataron). Con 64, 64, 79 y 88 de cada 100 en esos tramos, perder
así es raro pero pasa: ninguna medida que tengamos lo anticipa.

## El semáforo calibrado por razones (25/11/2026)

> **Retirado del chip el mismo 25/11/2026** (usuario, «sí, hazlo así»): contra
> el número publicado pierde (AUC 0,581 contra 0,706; «El número, no el
> color», arriba) y dejaba dos colores para un mismo partido. El chip volvió
> al color de las espinas, que sigue como dato hasta completar su criterio
> por escalones (60 no-verdes), y lo que decide cuándo apostar es el número
> (la serie «Método 55 %+», la primera de la Simulación). El backtest, la
> tabla de pesos y esta medición quedan por si se retoma con partes nuevos.

El usuario, tras Manchester City (seis partidos seguidos en verde, uno
ganado): «el analista dice semáforo en amarillo por tal razón, en rojo por tal
razón, en verde por tal razón… viendo cuál razón se repite más y dándole más
peso, a eso me refiero con calibrar. Eso incluye hacer que el verde no diga
verde cuando perdimos». Y: «nada se mide hacia adelante esta vez, solo hacia
atrás». Después: «usa los otros dos semáforos, la razón de amarillo y las
razones de rojo que confirmen o no».

**Cómo se calibró** (`backend/backtest_semaforo_razones.py`, test
`backend/test_backtest_semaforo_razones.py`). Sobre 1.018 partes cerrados
(14/09 → 25/11/2026, sin copas nacionales, elegido local o visita) se juntaron
las RAZONES previas de cada parte (`semaforo.razones`): alertas por lado,
burbujas y tarjetas calculadas, EFE, TDE, DTP, motor, ciego, DESCONFIAR, el
empate y el marcador declarados, y lo que el analista escribió al justificar
cada espina. El `veredicto` no se lee. El peso de una razón es log(su
frecuencia en los verdes que perdimos / en los que ganamos); el puntaje de un
partido es la suma; el corte deja en amarillo el cuarto de los verdes con más
peso en contra.

**Las razones que más se repiten en los verdes perdidos**: le dimos al empate
27 % o más (60 % de los verdes perdidos contra 36 % de los ganados), el DTP no
ve ventaja (41 contra 25), DESCONFIAR (25 contra 15), 1X2-CARGA-CONTRA-RIESGO
(19 contra 12), el elegido viene de no ganar con riesgo alto (22 contra 14), la
espina del elegido se apoya en «una racha de un partido» (23 contra 15). A
favor: el motor 20+ puntos bajo lo publicado (los favoritos claros),
DIV-MOTOR-MERCADO y G-SORPRESA sobre el elegido.

**La regla, con todas las combinaciones** (`semaforo.calibrar`; el usuario: «¿y
le bajaste el peso a los amarillos que eran rojo? o a los verdes que eran
amarillo?… toda esa combinación de colores»). Dos cortes sobre el puntaje de
los verdes: `CORTE` (el cuarto con más razones en contra) y `CORTE_ROJO` (el
10 % con más).

- verde con puntaje ≥ `CORTE_ROJO` → **rojo**; ≥ `CORTE` → **amarillo**;
- amarillo con puntaje ≥ `CORTE` → **rojo** (las razones lo confirman); por
  debajo → **verde** (no lo confirman);
- rojo → rojo; `confirmado` dice si las razones lo acompañan. Por tramo hay
  de 2 a 13 rojos y se contradicen: no hay con qué moverlo.

**Cada combinación** (color de las espinas × tramo de razones en contra; pesos
aprendidos con los verdes hasta el 04/11):

| Combinación | Aprendizaje | Comprobación | Decíamos |
|---|---|---|---|
| verde · sin razones en contra | 78,9 % (161) | 70,3 % (185) | 57-61 % |
| verde · bajo el corte | 56,2 % (146) | 47,6 % (126) | 49 % |
| verde · sobre el corte | 43,5 % (62) | 47,9 % (48) | 45-46 % |
| verde · muy alto | **14,6 %** (41) | **27,8 %** (18) | 42 % |
| amarillo · bajo el corte | 56,0 % (25) | 50,0 % (10) | 39-47 % |
| amarillo · sobre el corte | **33,3 %** (12) | **36,4 %** (11) | 40-42 % |
| sin dato (partes viejos sin espina) · de menos a más | 65,5 · 55,4 · 47,1 · 28,6 % | — | 53 → 42 % |

Los partes «sin dato» no se usaron para pesar y repiten la misma escalera.

**Comprobación** (los 425 partes desde el 04/11, que no se usaron):

| Color | Hoy (espinas) | Calibrado |
|---|---|---|
| 🟢 verde | 218/377 = 57,8 % | 197/323 = **61,0 %** |
| 🟡 amarillo | 11/23 = 47,8 % · marca 5 % · 6 % de las derrotas | 23/48 = **47,9 %** · marca 11 % · 13 % de las derrotas |
| 🔴 rojo | 9/25 = 36,0 % · marca 6 % · 9 % de las derrotas | 18/54 = **33,3 %** · marca 13 % · **19 %** de las derrotas |

Los amarillos de las espinas, que los pesos no vieron: con razones ganó el
40,6 % (13 de 32) y sin ellas el 55,0 % (22 de 40), y en los dos grupos
decíamos lo mismo (41-42 %).

**Reserva**: descontado lo que decíamos, la ventaja del amarillo calibrado es
de unos 8 puntos y su intervalo cruza el cero en los verdes; la del amarillo
sobre los amarillos no vistos es la más firme. El City no se caza: sus verdes
perdidos suman entre −2,9 y +1,5 contra un corte de 2,26 (el del rojo es
4,16), y el calibrado habría pasado a amarillo el 5-1 al AEK.

**Dónde vivía** (hasta su retiro): `/analisis/semaforo` (el chip de la web) calibraba con el parte
enriquecido (`parte.dto`) y traía `estadoBase` (el de las espinas) y
`calibrado` {puntaje, corte, corteRojo, cambio, confirmado, contra, aFavor}; el parte
muestra las razones escritas bajo el chip. La serie fija de la simulación
(`metodoVerde`, el criterio por escalones desde el 13/11) sigue con el color
de las espinas. Recalibrar = bajar los partes y correr
`python -m backend.backtest_semaforo_razones --desde-json … --tabla`, y pegar
la salida en `semaforo.py`. La regla anti-Goodhart no cambia: el analista no
ve ni el color ni las razones.

## Más de 2,5 goles: la primera serie de goles (25/11/2026)

El estudio de goles (`docs/revisiones/ESTUDIO_GOLES_CUOTA_2026-11.md`) dejó
una sola idea con algo de pie: la casa sabe cuántos goles va a haber mejor que
cualquier cosa nuestra, pero no conviene seguirla en todos los partidos. Hay
dos lugares donde su «más de 2,5» falla más de lo que paga. El primero es el
partido parejo, en el que ningún lado llega al 50 % del 1X2. El segundo, que
salió después al cruzar con el nivel, es el partido entre equipos flojos.

La regla, tal como entró a la simulación (`golesMas25`, «Más de 2,5 goles»):
se apuesta el 1 % de la banca a más de 2,5 goles cuando la casa le da 60 % o
más, salvo que el partido sea parejo y salvo que la suma del nivel de 3 años
de los dos equipos quede bajo 5,18. No mira nuestro 1X2 ni el semáforo, y por
ahora no tiene freno.

Las piezas se calculan así:

- **Lo que dice la casa**: la media de las casas a más de 2,5 contra la media
  a menos de 2,5, sin margen (`lecciones.cuotas_goles`). Se cobra a la media
  de más de 2,5, con su margen, como el 1X2.
- **El partido parejo**: en la casa, ni el local ni la visita pasan del 50 %.
- **El nivel de 3 años** de un equipo: la media de su nivel en los 1.095 días
  anteriores al partido, sin el del propio partido y con 10 niveles por lo
  menos (`simulacion.nivel_largo`, la misma «D media3a» de
  `backend/backtest_nivel_largo.py`). Se suman los dos equipos. Si alguno no
  llega a 10 niveles, la serie no apuesta y lo dice. Este nivel decide solo
  esta serie: el motor no lo usa (DEUDA 44).
- **Los goles**: los de los 90 minutos, igual que el 1X2.

Hacia atrás, en el padrón (4.236 partidos con cuota de goles, del 15/08 al
24/11), la regla apostó 407 veces y acertó el 74,2 %, cuando la cuota pedía el
72 %. Con apuesta plana ganó el 3,0 %: 3,7 % en la primera mitad y 2,3 % en la
segunda. Sin el corte de los flojos perdía el 2,1 %, y con el nivel de 20
partidos en lugar del de 3 años ganaba el 2,2 %.

**Reserva**: el corte de 5,18 salió de esos mismos partidos y la ventaja sobre
la cuota es de unos dos puntos, de modo que lo de hacia atrás sale favorecido.
Lo que cuenta es lo que pase desde el 25/11. Por la API (`backend.contacto`)
no llega el nivel de 3 años, así que ahí la serie no apuesta; el contacto
mira el 1X2. Las líneas de 1,5 y 3,5 no se capturan por ahora (decisión del
usuario, 25/11).

## ¿La caída del control es estacional? El cierre del torneo (01/12/2026)

El usuario, con la curva de control cayendo desde el 08/11 y otro escalón el
21/11: «puede ser estacional… se están cerrando muchos torneos y muchos eventos
imprevistos suceden», y «lo que tenemos que fijarnos es cuándo no apostar».

**Qué es el control.** 1 unidad a nuestro elegido en cada partido; como el
elegido es el favorito de la casa en el 97,5 % de los partidos (medido el
22/11), es «siempre al favorito». Ningún cambio de noviembre (skills, semáforo,
alertas, medio, ciego) mueve a quién le apuesta: solo deciden las otras series.

**Lo medido** (`backend/backtest_cierre_torneo.py --api`, 47.897 partidos de
las 25 ligas nacionales de clubes del padrón, 21.740 con favorito por nivel
previo de 0,5+, 01/12/2021 → 30/11/2026, 553 equipos; el favorito no gana el
49,8 %). Con la señal contra sin ella en el mismo tramo de ventaja y condición,
IC por bootstrap de equipos. Las señales se escribieron antes de correr.

| señal | marca | falla con / sin | diferencia (IC 95 %) | caza | ¿se repite? |
|---|---|---|---|---|---|
| últimas 4 fechas del favorito (la fijada) | 12,2 % | 50,5 / 49,6 % | +0,7 (−1,4 a +3,0) | 12,4 % | no separa; por año +0,0 · +4,5 · −1,5 · −4,6 · +6,5 |
| últimas 2 fechas | 5,9 % | 50,5 / 49,7 % | +0,8 (−2,4 a +3,6) | 6,0 % | no separa |
| últimas 8 fechas | 24,5 % | 49,5 / 49,8 % | −0,2 (−2,0 a +1,5) | 24,4 % | no separa |
| últimas 4 fechas del rival | 13,7 % | 49,3 / 49,8 % | −0,2 (−2,2 a +1,6) | 13,6 % | no separa |
| entre el 08/11 y el 01/12 | 6,0 % | 48,0 / 49,9 % | −1,9 (−4,6 a +1,0) | 5,8 % | no separa |
| **primeras 4 fechas del favorito** | 11,0 % | 53,5 / 49,3 % | **+3,7 (+1,1 a +6,3)** | 11,9 % | **sí**: +4,1 y +3,6 en las dos mitades; 2022-2026 todos en el sentido; 18 de 25 ligas (p 0,04) |
| vuelta de un hueco de 12+ días en la liga | 7,7 % | 44,6 / 50,1 % | −4,8 (−7,8 a −1,5) | 6,9 % | al revés: el favorito gana MÁS (todos los años) |

- **El cierre del torneo no avisa cuándo no apostar.** Ni en las últimas 2, 4 u
  8 fechas, ni mirando al rival, ni en Europa (+1,6, IC −1,5 a +4,9) ni en
  Sudamérica (−1,4, IC −4,6 a +1,7). Cambia de signo de un año a otro. México
  sí separa (+11,5, IC +2,7 a +21,5) pero son 66 partidos de liguilla de una
  liga, entre 21 cortes por región: observación.
- **La ventana del 08/11 al 01/12 tampoco**: en 5 años el favorito por nivel
  falló ahí un poco MENOS, y en 2026 también (43,3 % contra 50,3 %, −6,9). En
  las ligas nacionales los favoritos por nivel no se cayeron en noviembre de
  2026: la caída del control no es un fenómeno general del calendario. Queda
  por mirar en los partes (pendiente, DEUDA 46) si viene de lo que el control
  apuesta y esto no mide: selecciones (fecha FIFA de noviembre), torneos
  internacionales, y el favorito de la casa donde no coincide con el del nivel.
- **Lo estacional que sí hay es el ARRANQUE.** En sus primeras 4 fechas el
  favorito no gana 53,5 % contra 49,3 %; el muy favorito (1,0+ de ventaja),
  50,2 % contra 43,2 % (+6,9, IC +3,5 a +10,0). Está en Sudamérica (+4,4, IC
  +2,0 a +7,3; enero, febrero y marzo separan los tres: +9,9 · +4,8 · +5,0) y
  no en Europa (+1,1, IC −2,9 a +6,0). La lectura probable: el nivel viene de
  la temporada anterior y el plantel cambió. Marca 1 de cada 9 favoritos y caza
  1 de cada 8 tropiezos: es un aviso chico, no un filtro.
- **Tras un parón el favorito gana más**, no menos: no es motivo para no entrar.

### Segunda tanda: quién no se juega nada, el Apertura y los torneos internacionales

El usuario, el mismo día: «mide los que ya no se juegan nada, los cierres de
apertura… también la ocurrencia de torneos internacionales». Mismos partidos,
definiciones escritas antes de correr (en el encabezado del script): la fase de
cada partido sale de `/ligas/{id}` y `/standings?fase=`; «nada» es matemático,
con la tabla de antes del partido, en las ligas de tabla única (ya campeón, ya
descendido, o sin alcanzar el último cupo ni ser alcanzado por los tres
últimos); y el torneo internacional (Champions, Europa League, Conference,
Libertadores, Sudamericana; 7.698 partidos) a 4 días o menos, contra los
partidos de liga de esos mismos equipos sin uno cerca.

| señal | con la señal | falla con / sin | diferencia (IC 95 %) | ¿se repite? |
|---|---|---|---|---|
| últimas 4 fechas del Apertura | 752 (12,0 %) | 53,3 / 53,3 % | +0,0 (−3,3 a +3,5) | no separa |
| últimas 4 de cualquier fase larga | 1.523 (22,1 %) | 51,9 / 53,4 % | −1,4 (−4,3 a +1,4) | no separa |
| el favorito ya no se juega nada | 159 (2,0 %) | 56,0 / 50,1 % | +5,8 (−1,6 a +13,5) | no separa; Europa +10,5 (+0,5 a +19,3, 100) |
| **el favorito nada y el rival sí** | 95 (1,2 %) | 62,1 / 50,1 % | **+12,5 (+3,6 a +21,8)** | separa; mitades +17,0 y +8,0 (la segunda no separa); Europa +19,9 (55), Sudamérica +2,6 (40) |
| el rival ya no se juega nada | 317 (4,0 %) | 38,2 / 50,8 % | −11,8 (−18,0 a −6,5) | al revés y se repite: el favorito gana MÁS |
| el favorito juega internacional en 4 días | 1.956 (15,2 %) | 38,7 / 44,3 % | −4,7 (−7,6 a −1,7) | al revés (Europa −5,9); Sudamérica +3,9 (−0,7 a +8,5), no separa |
| el favorito jugó internacional hace 4 días | 2.376 (18,5 %) | 42,0 / 43,8 % | −1,1 (−3,8 a +1,5) | no separa |
| el rival tiene internacional cerca | 1.120 (19,9 %) | 57,1 / 56,8 % | −0,0 (−3,3 a +3,1) | no separa |

- **El cierre del Apertura no avisa**, igual que el cierre del año.
- **El favorito que ya no se juega nada contra uno que sí** es el único aviso
  de cuándo no apostar que salió de las dos tandas: no gana 62 % contra 50 %.
  Son 95 partidos en 5 años (1 de cada 80 favoritos, caza el 1,5 % de los
  tropiezos), casi todo en Europa, y la segunda mitad sola no separa: es una
  pista para mirar a mano en las últimas fechas, no una regla.
- **El rival que ya no se juega nada** hace ganar más al favorito (62 % contra
  49 %), en las dos mitades y en las dos regiones.
- **Los torneos internacionales no le bajan la victoria al favorito** en su
  liga: en Europa gana más antes de jugar uno; en Sudamérica hay un indicio al
  revés (+3,9) que no llega a separar.

### Entonces, ¿por qué cae la curva? El favorito de la casa en todo el padrón

El usuario: «si no es por fecha, es sorprendente que lo veamos gráficamente…
no es una caída de nuestro modelo, es una caída de la gráfica en general».
Para verlo sin los partes (el usuario pidió no bajarlos todavía): 1 unidad al
favorito de la casa en TODOS los partidos del padrón con cuota 1X2 guardada
(2.104 partidos, 02/09 → 30/11/2026: ligas nacionales, torneos internacionales
de clubes y selecciones; corrida suelta, no está en el repo).

| período | partidos | gana el favorito | empata | plana |
|---|---|---|---|---|
| 02/09-27/10 | 1.167 | 55,2 % | 22,5 % | −9,6 u |
| **28/10-07/11** | 387 | **59,9 %** | 19,1 % | **+34,5 u** |
| 08/11-20/11 | 204 | 56,4 % | 27,9 % | −4,5 u |
| 21/11-30/11 | 346 | 55,2 % | 22,0 % | −14,3 u |

- **Lo raro fueron los 11 días del arranque, no la caída.** El favorito de la
  casa gana el 55-56 % en todos los tramos desde septiembre menos uno: del
  28/10 al 07/11 ganó el 60 %. La Simulación cuenta desde el 28/10: empezó
  justo en la mejor racha del favorito en tres meses, en todo el padrón y no
  solo en lo que analizamos. Con el favorito por nivel sale lo mismo (55,5 % en
  esos días de 2026, contra 46-55 % en los mismos días de 2022-2025).
- **Desde el 08/11 el favorito gana lo de siempre** (55-56 %). Con eso, 1
  unidad plana pierde de a poco —la cuota trae un margen medio del 7 %—: la
  curva baja sin que el favorito esté fallando más que en septiembre y octubre.
- **Dónde bajó más**: Sudamérica del 08/11 al 20/11 (el favorito ganó 47,4 % y
  empató 34,7 %, 95 partidos; del 21/11 al 30/11, 51,4 %) y México (14 de 20
  sin ganar, muy pocos). En Europa siguió ganando (62,7 % y 56,2 %). El
  favorito LOCAL bajó (55,0 % y 53,7 %, contra 60,1 % en la racha) y el
  visitante no (58,7 % y 58,1 %). El tramo de 60 %+ de la casa aguantó hasta el
  20/11 (81,0 %) y aflojó después (71,3 %).
- **El noviembre flojo de Sudamérica no es costumbre**: en los mismos días de
  2022-2025 el favorito por nivel ganó ahí 50,0 · 39,7 · 50,0 · 46,5 %, y en
  2026, 44,8 %. Está dentro de lo que ya pasaba.
- Lo que queda sin explicar es por qué lo que analizamos cayó más que el
  padrón (del 08/11 al 22/11 nuestro elegido ganó 53,1 % contra 56 % de todo el
  padrón): eso es la mezcla de partidos de la agenda y pide los partes (DEUDA
  46).

### Tercera tanda: el cierre de 2026 con el favorito de la casa, por país

El usuario, el mismo día: «del 8 al 20 de noviembre se están cerrando los
torneos de la región, ¿por qué no lo asociaste?», «copa internacional, ¿solo 4
días? pueden ser hasta 7», «no sé si consideraste copas grandes locales» y
«agrupa por país». Tenía razón en lo primero: las temporadas de 2026 seguían
abiertas y la primera tanda las dejaba fuera del cierre, así que el cierre de
este año no se había mirado. Ahora lo que falta jugar sale de los partidos
programados (`programados.json`; la liguilla sin fecha no cuenta).

**2026, favorito de la casa, Sudamérica sin Brasil** (725 partidos con cuota,
02/09 → 30/11; cierre = al favorito le quedan 3 partidos o menos):

| | partidos | la casa le daba | ganó | empató |
|---|---|---|---|---|
| en el cierre | 240 | 49,2 % | **45,8 %** | 27,1 % |
| fuera del cierre | 485 | 50,2 % | **56,3 %** | 23,9 % |

- La casa los veía igual de fuertes y en el cierre ganaron 10 puntos menos, en
  los tres tramos (bajo 45 %: 37 contra 46 %; 45-60 %: 47 contra 56 %; 60 %+:
  64 contra 78 %). Marca 1 de cada 3 partidos y caza el 38 % de los tropiezos.
- Del 08/11 al 20/11: 17 de 48 en el cierre (35 %, con 21 empates) contra 13 de
  23 fuera. El escalón de la curva en Sudamérica ES el cierre. En México, 7 de
  26 en el cierre (27 %) contra 37 de 66 fuera (56 %).
- Por país, antes del 08/11 → del 08/11 al 30/11: Perú 45/69 → 4/14 (9
  empates), Uruguay 19/47 → 4/16, Ecuador 23/54 → 6/19, México 37/72 → 7/20,
  Brasil 55/82 → 14/31, Paraguay 32/52 → 8/16; no bajaron Chile (22/40 → 15/22),
  Colombia (41/86 → 16/27) ni Argentina (60/111 → 7/13). En Europa: Inglaterra
  29/66 → 12/25, España 40/77 → 12/25, Italia 48/78 → 17/25, Alemania 33/60 →
  12/21, Francia 36/58 → 11/24 (ninguna está en cierre).

**¿Pasa todos los años?** Hacia atrás no hay cuota: con el favorito por nivel,
Sudamérica sin Brasil, del 01/09 al 30/11, cierre contra no cierre: 2022, 47
contra 50 %; 2023, 38 contra 46 %; 2024, 51 contra 48 %; 2025, 45 contra 49 %;
2026, 45 contra 55 %. Cuatro años de cinco en el sentido, 45,2 % (672) contra
49,9 % (1.743). **Ese corte se eligió después de ver 2026**, así que vale como
indicio y no como prueba; la prueba fijada antes (últimas 4 fechas de toda
liga, todo el año) no separa porque junta cierres que van al revés (Chile
−13,2, Bolivia −9,8, Brasil B −9,3) con los que van en el sentido (Venezuela
+12,6, México +12,0, Uruguay +4,4, Paraguay +3,5). País por país, 5 años, las
últimas 4 fechas (falla con / sin): Inglaterra 39,5 / 45,3; España 51,7 / 48,3;
Italia 48,5 / 43,5; Alemania 50,4 / 45,9; Francia 49,1 / 47,8; Argentina 60,6 /
59,2; Colombia 57,0 / 56,4; Perú 49,6 / 48,9; Chile 41,9 / 56,2; Ecuador 52,9 /
51,0. Ningún país separa solo, salvo Chile al revés.

**Torneo internacional a 7 días** (antes 4): el favorito que juega uno en los
7 días siguientes falla 40,2 % contra 44,4 % (−3,7, IC −5,9 a −1,2): gana más,
por Europa (−4,9); Sudamérica +0,8, no separa. Si lo jugó en los 7 anteriores,
−1,1 (no separa). Con 4 días daba lo mismo. **Copa nacional a 7 días** (FA Cup,
Copa del Rey, Coppa, Pokal, Coupe, Copa Argentina, Colombia, Chile, Ecuador, do
Brasil y otras; 16.727 partidos): antes −0,7 (IC −3,4 a +2,2), después −0,9:
no avisa. Los partidos de copa en sí no entran (están fuera de la Simulación).

**Qué queda**: el cierre de año en Sudamérica y México es candidato a aviso de
«cuándo no apostar», por 2026 y por el indicio de los años anteriores. No entra
todavía a ningún skill ni serie: se vuelve a medir con el cierre de 2026
terminado y con la cuota guardada, y ahí lo decide el usuario (DEUDA 46).

### Cuarta tanda: la fecha FIFA, el arranque de cada fase y el mercado de pases

El usuario, el mismo día: «habría que considerar cuando se convocan jugadores
titulares a la selección», «tanto en el inicio y cierre hay variabilidad,
¿tanto en clausura como apertura? yo diría que se puede asociar a cuando hay
mercado de traspasos», «la gráfica de ganar local no es constante» y
«deberíamos ajustar nuestro skill a regiones… analizar burbujas de todos los
tipos para cada uno». Definiciones escritas antes de correr: fecha FIFA = hay
partido de las selecciones de la región (2.465 partidos de eliminatorias,
copas continentales, Nations League y Mundial) entre 4 días después y 1 día
antes del partido de liga; arranque = primeras 4 fechas de la fase; mercado de
Europa = del 01/01 al 02/02 y del 01/07 al 02/09 (de memoria, aproximado).

| señal | con la señal | gana con / sin | diferencia en «no gana» (IC 95 %) | ¿se repite? |
|---|---|---|---|---|
| **primeras 4 fechas del Apertura** | 760 | 40,0 / 47,6 % | **+8,0 (+4,3 a +12,0)** | **sí**: los 5 años, 9 ligas de 9; muy favorito +10,1 |
| primeras 4 fechas del Clausura | 694 | 47,8 / 47,2 % | −0,6 (−4,0 a +2,8) | no separa |
| últimas 4 fechas del Apertura | 773 | 46,2 / 46,7 % | +0,6 (−2,9 a +3,9) | no separa |
| liga en fecha FIFA | 1.390 | 47,3 / 50,4 % | +2,2 (−0,4 a +5,0) | no separa; **muy favorito +4,9 (+1,1 a +8,9)**, 50,9 contra 56,2 %, con más empates (28,3 contra 22,7 %) |
| Europa con el mercado abierto | 2.139 | 54,3 / 54,8 % | +0,6 (−2,2 a +3,8) | no separa |

- **El arranque que pesa es el del año, no el de cada torneo.** En el Apertura
  el favorito gana 40 % contra 48 %; en el Clausura, lo mismo que siempre. Va
  con la idea del mercado de pases grande (el de comienzo de año, tras el
  receso largo), no con el de mitad de año; y en Europa el mercado abierto no
  mueve nada. Por país: Colombia +12,3, Ecuador +10,7, Perú +8,1, Paraguay
  +6,0, Uruguay +5,0, Argentina +3,8, México +3,8.
- **La fecha FIFA le baja la victoria al muy favorito** (el que más convocados
  pierde): gana 5 puntos menos y empata más. En el favorito común no separa.
  Es por fechas, no por convocados contados: quién falta de verdad está en el
  parte (bloque F), no acá.
- **El favorito no gana siempre lo mismo.** Mes a mes, en 5 años, la victoria
  del favorito por nivel varía 1,5 veces lo que daría la suerte sola (p 0,005;
  Europa 2,1 y Sudamérica 2,4), y parte de eso es la mezcla de ligas de cada
  mes. Con el favorito local solo no se distingue de la suerte (1,14; p 0,23).
- **Burbujas por región**: hoy solo el reventón total corta por liga
  (`backtest_burbuja` y `separacionLiga`); las otras familias (doble
  oportunidad, márgenes, goles) y el reventón cruzado no. Queda como pendiente
  con su plan (DEUDA 46).

### Quinta tanda: burbujas por liga y el favorito por equipo, en 10 ligas

El usuario (01/12/2026): «arranca con las burbujas por región… mi hipótesis es
que viendo esto por equipo vamos a encontrar algo; analiza 4 ligas grandes, la
liga turca, 4 de Sudamérica y México», cuidando los tokens. El backtest del
servidor (`/analisis/burbujas/backtest`) da 403 con el token de Cowork, a
propósito, así que se corrió acá con lo ya bajado (corrida suelta, sin script
en el repo): Inglaterra, España, Italia, Alemania, Turquía, Argentina,
Colombia, Perú, Chile y México; las historias son liga, copa nacional y torneo
internacional, **sin amistosos**; las burbujas con `backtest_familias`.

**Burbujas por liga.** Residuo de «la burbuja sigue» contra la frecuencia
propia del equipo, ámbito total, 5 años (negativo = se corta más de lo
esperado):

| | gana, racha 4+ | no pierde, racha 6+ | no gana, racha 4+ | pierde, racha 3+ |
|---|---|---|---|---|
| Europa y Turquía | +2,7 (−1 a +7) | −0,2 (−2 a +2) | **+2,3 (+1 a +4)** | +0,9 (−3 a +5) |
| América | +4,5 (−1 a +9) | +0,9 (−1 a +3) | −1,0 (−3 a +1) | +0,3 (−2 a +3) |

- Ninguna racha larga «revienta» más de lo que ya dice la frecuencia del
  equipo, en ningún grupo. Lo poco que separa es inercia: en Europa el que
  lleva 4+ sin ganar sigue sin ganar algo más (+2,3), y en Turquía el que
  lleva 3+ derrotas sigue perdiendo (+11,4, IC +1 a +20, 263 casos).
- Liga por liga hay celdas sueltas (España, no pierde 6+: −4,0; Italia, pierde
  3+: −6,1), pero son 60 celdas miradas y ninguna se repite entre ligas
  vecinas. De las 54 combinaciones familia × ámbito, la burbuja mejora la
  predicción en 0 (Europa y Turquía) y en 1 (América). **Las burbujas no
  piden un skill por región.**

**El favorito por equipo.** 10.653 favoritos por nivel de esas ligas, con lo
esperado por su ventaja y condición en su grupo, corregido por liga:

- Los equipos no son iguales: la dispersión entre 137 equipos es 2,56 veces la
  de la suerte (p < 0,001) y **se repite**: lo que un equipo hizo antes del
  18/05/2024 anticipa lo que hizo después (r +0,46, 103 equipos).
- Fuera de muestra, por tercios de lo hecho antes: el tercio que menos cumplía
  ganó después 45,1 % (esperado 48,6 %; en Europa y Turquía 45,1 contra 51,3
  %; en América, igual a lo esperado); el del medio, 50,0 contra 49,6 %; el
  que más cumplía, 60,8 contra 51,8 %.
- **Es, sobre todo, el tamaño del club**: el nivel medio del equipo explica el
  residuo (r +0,66) y, quitándolo, la repetición baja a r +0,14. El favorito
  habitual (110+ veces en 5 años) gana 70,0 % donde el nivel esperaba 55,7 %;
  el **favorito ocasional** (menos de 30 veces) gana 33,2 % donde esperaba
  47,1 % (1.565 partidos). Es el caso City al revés y lo mismo que midió el
  nivel largo (DEUDA 44): el nivel de 20 partidos le cree de más al club chico
  en racha y de menos al grande. Extremos: Galatasaray +22, Barcelona +21,
  Alianza Lima +18, Real Madrid +17; Mallorca −22, O'Higgins −18, Alanyaspor
  −16, Köln −16.
- **Como rival no hay «matagigantes» que se repita** (dispersión 1,20; r −0,08).
- Con el favorito de la CASA (2026, 898 partidos de esas ligas) y en el mismo
  tramo, el ocasional ganó lo mismo que el habitual: la señal sirve donde
  leemos por el nivel (motor, ciego, burbujas), no cambia al elegido de la
  Simulación.
- Por liga, el favorito por nivel gana: Inglaterra 55 %, España 51 %, Italia
  56 %, Alemania 53 %, Turquía 54 %, Argentina 41 %, Colombia 44 %, Perú 51 %,
  Chile 46 %, México 50 %.

### Sexta tanda: la marca «favorito ocasional», medida (01/12/2026)

El usuario: «habría que medir esto de favorito ocasional, ¿cuánto sirve si lo
marcamos?». La marca, escrita antes de correr y contada SOLO con lo anterior:
de los últimos 40 partidos de liga del equipo antes de este (20 como mínimo),
fue favorito por nivel en menos del 20 %. Está en
`backend/backtest_cierre_torneo.py` (`ocasional20`, con `ocasional10`,
`ocasional30` y el contraste `habitual60`), con su test. Las 25 ligas, 5 años,
21.035 favoritos por nivel con historia:

| marca | marca a | gana con / sin | diferencia en «no gana», mismo tramo (IC 95 %) | caza | ¿se repite? |
|---|---|---|---|---|---|
| **ocasional, menos del 20 % (la fijada)** | 16,6 % | **39,7 / 53,0 %** | **+10,0 (+8,5 a +11,5)** | 20,3 % | **sí**: mitades +10,5 y +9,6; 2022-2026 entre +8,2 y +12,2; 25 ligas de 25 |
| menos del 10 % | 4,5 % | 37,8 / 51,4 % | +10,3 (+7,4 a +13,2) | 5,7 % | sí; 16 ligas de 16 |
| menos del 30 % | 32,8 % | 40,8 / 55,7 % | +11,6 (+10,5 a +12,7) | 39,5 % | sí; 24 ligas de 25 |
| habitual, 60 % o más (contraste) | 24,2 % | 64,1 / 46,6 % | −14,2 (−16,5 a −11,5) | 17,7 % | sí, al revés; 24 ligas de 25 |

- Es la señal más fuerte y más estable de todas las medidas hoy: marca 1 de
  cada 6 favoritos por nivel y caza 1 de cada 5 tropiezos, con el favorito
  ganando 40 % en vez de 53 %. En Europa +12,8 (40,8 contra 57,9 %); en
  Sudamérica +7,3 (38,7 contra 48,1 %); en México +7,4. En el muy favorito
  (1,0+ de ventaja), +12,8: 42,6 contra 58,3 %.
- **Con el favorito de la CASA** (2026, 1.749 partidos de las 25 ligas con
  cuota, la misma marca): el ocasional ganó 46 % (347), el del medio 53 %
  (1.079) y el habitual 70 % (323). En el mismo tramo de la casa la diferencia
  es más chica y está en el medio (casa 45-60 %): ocasional 48 % (138), medio
  52 % (459), habitual 61 % (96). Bajo 45 %: 41, 45 y 44 %. Sobre 60 %: 82 %
  (solo 22), 72 % y 83 %. Son tres meses: indicio, no prueba. (La tanda
  anterior decía «ganó lo mismo» con 10 ligas y la cuenta de 5 años enteros;
  esta cuenta, hecha solo con lo anterior y en las 25 ligas, la corrige.)

### La señal: la costumbre de ser favorito, como número (01/12/2026)

El usuario: «vamos con 1 [que el backend la calcule]. Sobre 2 [mostrársela al
analista], el analista siempre se va a pegar a la casa: esto tendría que ser
una señal, como el semáforo, y algo en la simulación para aprender a confiar
en esa señal… tal vez no categórico, algo más continuo, con números».

**El número** (`backend/analisis/costumbre.py`, calculado de la base, sin IA):
de los 40 partidos de liga anteriores del equipo (20 como mínimo), la parte en
que fue favorito por nivel. La escalera medida en 5 años y 25 ligas (21.035
favoritos por nivel; igual en las dos mitades):

| costumbre | 0-10 % | 10-20 | 20-30 | 30-40 | 40-50 | 50-60 | 60-75 | 75-100 |
|---|---|---|---|---|---|---|---|---|
| gana el favorito | 37,8 % | 40,4 | 42,0 | 46,4 | 50,7 | 56,9 | 60,9 | 69,5 |
| lo que su ventaja de nivel esperaba | 47,6 % | 48,0 | 48,9 | 50,0 | 51,0 | 52,0 | 53,3 | 55,0 |

Con el favorito de la casa (2026, 1.654 partidos con el número): 51,1 % (94)
bajo 10; 46,5 % (230) de 10 a 20; 50,8 % (587) de 20 a 40; 56,2 % (436) de 40
a 60; 68,7 % (307) desde 60, donde la casa le daba 60,5 %.

**En la Simulación** (no entra al parte ni a ningún skill, y el analista no lo
ve): cada apuesta lleva `costumbre` (el % del elegido, el del rival y su
banda); la tabla «Costumbre de ser favorito» cuenta por banda cuántos partidos
y cuántos acertó el elegido, en todo lo simulado y desde el 02/12/2026; y dos
series PLANAS se leen contra el control: «Plana sin favorito ocasional» (no
apuesta bajo 20 %) y «Plana solo favorito habitual» (apuesta desde 50 %). Los
dos cortes salieron de los 5 años: vale lo que pase desde el 02/12. Con el
empate elegido o sin 20 partidos previos no hay número y esas series no
apuestan. Es guía de cuánto confiar, no probabilidad.

### La fusión con el verde sin alertas: probada y retirada (02/12/2026)

Se probaron dos series que le sumaban la costumbre de favorito al «Método verde
sin alertas» (368 apuestas, 64,9 % de acierto). Sin el favorito ocasional: 297
apuestas, 65,3 %; las 71 que sacó habían ganado 45 (63 %), casi lo mismo que
las que dejó. Solo el habitual: 177 apuestas, 68,4 %. La costumbre no avisa
nada encima del semáforo y las alertas, y las dos series se retiraron el mismo
día. La causa: la Simulación apuesta al favorito de la CASA, y la costumbre
corrige a nuestro nivel, no a la casa.

**La lección, dicha por el usuario** («otra vez nos fuimos por el lado de
querer encontrar al ganador y ver el value, y no cuándo no apostar»): la
costumbre nació como aviso de cuándo no apostar al favorito POR NIVEL, una
apuesta que no hacemos; al llevarla a la Simulación se volvió un filtro de
favoritos («el habitual gana más») y se la juzgó por ROI y contra lo que la
casa le daba. Una señal de no apostar se mide sobre NUESTRO elegido: cuánto más
pierde o empata con ella que sin ella, qué parte marca, qué parte de los
tropiezos caza y si se repite.

### Cuándo no apostar, medido sobre NUESTRO elegido (02/12/2026)

Con permiso del usuario se bajó UN grupo de partes («solo un grupo, para
cuidar el consumo de tokens»): los 400 con veredicto de partidos desde el
08/11, 372 apuestas cerradas del 13/11 al 30/11 (corrida suelta con
`contacto.armar`). El elegido no ganó el 45 % (167); en el verde sin alertas,
el 40 % (90 de 225); y fuera del medio, el 35 % (50 de 143). Cada señal, con
ella contra sin ella, y en las dos mitades (13-20/11 · 21-30/11):

| señal de no apostar | dónde | no gana con / sin | marca | caza | mitades (con vs sin) |
|---|---|---|---|---|---|
| **Sudamérica o México** (en esos días, el 89 % en cierre de torneo) | la mejor serie | **50 % (48) / 27 % (95)** | 34 % | 48 % | 50 vs 17 · 50 vs 30 |
| lo mismo | verde sin alertas | 49 % (83) / 35 % (142) | 37 % | 46 % | 56 vs 30 · 47 vs 36 |
| lo mismo | todos | 52 % (150) / 40 % (222) | 40 % | 47 % | 57 vs 35 · 50 vs 41 |
| partido parejo (casa 45-60 %) | verde sin alertas | 49 % (82) / 35 % (143) | 36 % | 44 % | 57 vs 32 · 46 vs 36 |
| burbuja del elegido en riesgo alto | todos | 52 % (112) / 42 % (260) | 30 % | 35 % | 50 vs 45 · 52 vs 41 |
| semáforo fuera de verde | todos | 46 % (68) / 45 % (304) | 18 % | 19 % | 50 vs 46 · 44 vs 44 |
| DESCONFIAR activo | todos | 51 % (35) / 44 % (337) | 9 % | 11 % | 29 vs 48 · 57 vs 43 |
| elegido local en partido parejo | todos | 49 % (96) / 44 % (48) | — | — | 44 vs 67 · 51 vs 36: se da vuelta |

- **El aviso más fuerte de estos días es el cierre de torneo americano**:
  dentro de la mejor serie el elegido no gana 1 de cada 2 ahí y 1 de cada 4
  afuera, en las dos mitades. En el grupo casi todo partido de Sudamérica y
  México estaba en cierre (134 de 150), así que acá no se separa «cierre» de
  «región»; con el favorito de la casa en septiembre-octubre, fuera del cierre,
  esas ligas ganaban 56 %.
- **El medio y la burbuja en riesgo alto se sostienen** como avisos. **El
  semáforo solo no separó** en estos 18 días, y DESCONFIAR tampoco de forma
  estable.
- **El favorito local del partido parejo no se confirma** sobre nuestros
  elegidos (se da vuelta entre mitades): se descarta.
- De las alertas del parte dentro del verde sin alertas, solo dos se apartan y
  con pocos casos: FACTOR-X (no gana 12 de 21) y COLAPSO-EN-CASCADA (2 de 21).
- Son 18 días y el cierre se había visto antes en esos mismos días con todo el
  padrón: no es una muestra aparte. Vale lo que pase en adelante.

### Por qué cayó la serie nueva, y el cambio (02/12/2026)

La serie «verde sin alertas fuera del medio, sin cierre americano» bajó de 130
a 120 al final. Sus candidatas en el grupo de partes: del 13 al 20/11 el
elegido no ganó 5 de 25; del 21 al 25/11, 14 de 52; del 26 al 30/11, 11 de 28,
todas en Europa (el 29/11, 7 de 13). De esas 11, 6 eran elegidos a los que la
casa les daba menos de 45 % y 5 favoritos de 60 %+ (Real Madrid–Alavés con
83 %, Hamburgo–Bayern con 72 %). El tramo plano del final es el freno, que
pausó los dos tramos en que la serie apuesta.

En todo el grupo, sin el cierre americano: con la casa en 60 %+ el elegido no
ganó 16 de 70 (23 %); con la casa bajo 45 %, 14 de 35 (40 %). La punta baja
entró a «fuera del medio» porque paga, no porque acierte. Decisión del usuario
(«vamos 1»): **priorizar el acierto**. La serie pasa a apostar solo con la casa
en 60 %+ y se llama «Método verde sin alertas, casa 60 %+, sin cierre
americano» (misma clave). «Método verde sin alertas fuera del medio» queda como
estaba, para comparar.

### Los casos: cómo viene el equipo y cómo viene el rival (02/12/2026)

Idea del usuario: mirar cada partido como un caso —el equipo con su burbuja,
el rival con su nivel «medio categorizado» y con su propia burbuja— y ver en
cuáles el equipo no gana más de lo normal. Primera medición con el LARGO de la
racha en vez de la K (corrida suelta, con lo ya bajado; rachas con liga, copa
nacional y torneo internacional, sin amistosos). Definiciones fijadas antes:
tipo del equipo por su costumbre de favorito (grande 60 %+, chico bajo 20 %);
el equipo gana hace rato (3+ victorias), hace poco (1-2), sin racha (viene de
empatar) o viene perdiendo; el rival más débil, parecido o más fuerte (0,5 de
nivel); el rival ganando o perdiendo con 2+ seguidos. «Lo normal» es lo que no
gana ese tipo de equipo ante un rival de esa fuerza y en esa condición.

70.390 casos de equipo-partido en 5 años y 25 ligas; 66 celdas con 150+ casos.

- **Cómo viene el EQUIPO casi no cambia nada** una vez contados su tipo, la
  fuerza del rival y la localía: entre −2,0 y +1,1 puntos en los tres tipos.
- **Cómo viene el RIVAL sí**: con el rival perdiendo 2+ seguidos el equipo
  falla menos (grande −5,8 puntos, chico −3,1, mediano −0,9; las dos mitades);
  con el rival ganando 2+ falla algo más (+2,2 · +2,3 · +1,5; las dos mitades).
- El ejemplo del usuario (grande que gana hace rato contra rival más débil sin
  racha): 880 casos, no gana 35 % contra 36 % normal. No avisa.
- Celdas que avisan (5+ puntos y 3+ en las dos mitades): 3 de 66, lo que da la
  casualidad con tantas celdas. Las 6 que van al revés tienen todas al rival
  perdiendo: eso sí es un patrón.

**Sobre nuestros elegidos** (el grupo de partes, 330 con historia del rival):
el elegido no gana 59 % (24 de 41) con el rival ganando 2+, 48 % (105 de 219)
sin racha y 34 % (24 de 70) con el rival perdiendo 2+. Dentro del verde sin
alertas: 59 % (27) · 42 % (127) · 32 % (44). Marca el 12 % y caza el 16 % de
los tropiezos. En la primera mitad casi no separó (58 contra 54 %) y en la
segunda sí (59 contra 40 %): son 41 casos, indicio. No está estandarizado por
la fuerza del elegido.

**Decisión del usuario (02/12/2026)**: queda como aprendizaje. Aporta poco (unos
3 fallos menos de cada 100 apuestas) y no se lleva a la Simulación ni se sigue
midiendo.

### El experto por equipo: la comprobación previa (02/12/2026)

Idea del usuario: un especialista por equipo (el del Barcelona, el de Alianza
Lima) que lee lo que dicen los skills, recuerda la historia del equipo y da el
veredicto final de «hoy no apostar», sin porcentaje. Antes de armarlo, la
pregunta previa: ¿cada equipo falla por razones PROPIAS que se repiten?

- **Con las lecciones que ya hay** (`/analisis/cowork/lecciones`, una consulta:
  4.408 lecciones de 450 partidos y 444 equipos): no se puede responder. El
  equipo con más partidos analizados tiene 7 y 353 equipos tienen 1 o 2; y la
  etiqueta del modo de fallo dice «lectura» en 206 de 223: no distingue razones.
- **Con 5 años de resultados** (21.740 favoritos por nivel; el efecto propio de
  cada equipo en la primera mitad contra la segunda): cuánto falla un equipo en
  general se repite (r +0,63, 213 equipos); cuánto peor le va de visita que al
  resto, apenas (r +0,16, 181 equipos, en el borde); con poca ventaja (r +0,11)
  y con torneo internacional cerca (r −0,11 y −0,08), no. Cierre, arranque,
  copa, fecha FIFA y parón no dan casos suficientes por equipo para medirlo.

**Lectura**: de los resultados solos un experto puede aprender cuánto falla su
equipo y poco más; el «cuándo y por qué» propio de cada equipo no se repite en
las estadísticas, o no hay partidos para verlo. Lo que el experto sepa de más
tiene que salir de lo cualitativo (plantel, DT, bajas, contexto), que es lo que
ya escriben los skills, y de una memoria por equipo que hoy es muy corta.

**Lo que no midió**: el reglamento fino de cada liga (cupos por copa,
promedios, liguillas); el que «ya no pelea» sin estar cerrado en la tabla; la
cuota hacia atrás; y las 20 temporadas abiertas de 2026 (su cierre se mide
cuando terminen). No entra a ningún skill ni a ninguna serie: el arranque se
vuelve a mirar en febrero de 2027, con el torneo empezando, y ahí se decide si
va de alerta por fecha.

### La caída del favorito de 60 %+ desde el 27/11 (09/12/2026)

El usuario, con «Plana solo 60 %+» bajando a 92 mientras «Método verde sin
alertas, casa 60 %+, sin cierre americano» quedaba en 114: «esas derrotas, en
un método que normalmente ganaba por su seguridad, son muy sospechosas». Se
buscó cuándo NO apostar, no cuándo se acierta. Corridas sueltas sobre
`/analisis/simulacion` (875 apuestas) y los partes de los 248 partidos con la
casa en 60 %+; el backtest con `casos()` y `separa()` de
`backend/backtest_cierre_torneo.py`.

- **Lo que pasó.** Con la casa en 60 %+, el elegido no ganó 35 de 182 hasta el
  26/11 y 29 de 66 desde el 27/11; 17 de esas 29 fueron empates (el empate
  pasó de 13 % a 26 %, la derrota de 7 % a 18 %). Cayeron en jornadas: el
  sábado 05/12, 11 de 19; el 28-29/11, 9 de 24.
- **El rebote de las curvas verdes (30/11-03/12) salió del tramo medio**, que
  acertó 68 % (15 de 22) con verde o sin él; el tramo 60+ estaba en pausa. Del
  04 al 09/12 el medio bajó a 38 %: una regla que esperara el rebote habría
  entrado tarde. No se aprovecha.
- **Lo que salvó a las otras series fue el freno**, no una lectura del parte:
  pausó 19 de las 29 derrotas (y 18 de las 37 victorias). Del 04 al 09/12
  dejó fuera 22 favoritos que acertaron 11.
- **Lo que no separó** en los partes: el semáforo (las 29 en verde), la
  espina, DESCONFIAR, la burbuja en riesgo alto, el cierre de torneo (8 y 8),
  el marcador más probable en empate, el T.54 del elegido, el EFE del elegido
  y la distancia de EFE.
- **El rival con el IP del EFE en rojo** (más de 7) apareció en 6 de las 8
  derrotas del 05/12, siempre con el favorito dominando sin convertir; en los
  248 no se sostiene: antes del 27/11 era ventaja, como lee el parte (16 %
  contra 21 %), y desde el 27/11, 48 % contra 41 %.
- **La caída es general**: de 19 % a 44 % en todos los grupos, Europa (17 →
  40 %) y América (26 → 50 %), casa 60-70 (27 → 52 %) y 70+ (9 → 31 %).
- **El europeo en los 1-4 días siguientes**, en el backtest desde el formato
  nuevo de la Champions (01/09/2024, ligas de Europa, 3100 partidos de
  favoritos por nivel que juegan copa europea): el favorito gana MÁS (no gana
  34,8 % contra 41,4 %, −5,7, IC −9,4 a −1,6), sobre todo en septiembre y
  octubre. Desde diciembre esa ventaja desaparece (41 % contra 40 %), pero
  diciembre de 2025 fue malo (12 de 21) y diciembre de 2024 no (7 de 27).
- **Diciembre no es peor en Europa** (el favorito por nivel no ganó 44 % en
  2024 y 45 % en 2025, como en octubre y noviembre); diciembre de 2026 sí
  (52 % en sus primeros 61 partidos).

**Conclusión del usuario (09/12/2026): fue algo de esta temporada.** Ninguna
señal del parte ni del calendario explica la caída ni se repite en los años
anteriores, así que no se convierte en regla. Para el redactor queda como
contexto: desde diciembre, el partido europeo deja de proteger al favorito.
Lo que sí funcionó es el freno por tramo.

### La conclusión del parte, desde el 20/12/2026

El usuario, el 20/12: el porcentaje del parte se acomoda a la cuota (por regla:
el número del favorito sigue al mercado), y lo que hacía falta era que el parte
dijera en claro a dónde ir. Desde sad-analysis v5.1 el parte cierra con
`pronostico.conclusion`: gana X (con todo o no), X no gana, o no ir. No es una
señal calculada: es la lectura del analista, sin porcentaje.

- **La tabla** (Simulación, «La conclusión del parte»): por valor, cuántos y
  cuántos acertó; «con todo» contra «gana» a secas; en «no ir», cuántas veces
  tropezó el elegido del número, contra donde sí se fue; y, cuando la
  conclusión apunta a otro lado que el número, quién acertó.
- **La serie** «Plana por la conclusión»: «gana X» 1 u a X, «con todo» 2 u,
  «X no gana» 1 u a la doble oportunidad contraria (1X o X2, a la media de las
  casas, solo si se capturó), «no ir» no apuesta.
- **Cuenta desde el 20/12/2026, sin partes de antes** (`CONCLUSION_DESDE`): un
  parte viejo re-depositado con conclusión tampoco entra. Se juzga por
  acierto: 30 partidos cerrados para mirar, 60 para decidir.
- **La reconstruida a ciegas, aparte** (20/12/2026, pedido del usuario): los
  partes del skill nuevo (desde el 15/12) que salieron sin conclusión la
  recibieron después, escrita leyendo solo el parte de antes del pitazo
  (`backend/analisis/reconstruida.py`). Tiene su tabla («La conclusión
  reconstruida a ciegas», con cuántas se sellaron con el partido ya jugado) y
  su serie («Plana por la conclusión reconstruida»). No se suma a la del
  analista: es otra lectura, escrita con el partido a veces ya jugado, y se
  mira con esa cautela.

## Qué falta

- Volver a medirlo con un mes de datos y sin huecos (se perdieron los datos
  del domingo 01/11 desde las 17:00 hasta el lunes 02/11 a las 12:00).
- La investigación vive en una corrida suelta, no en un script del repo:
  bajar los partes de nuevo y correr el remuestreo cuando se quiera repetir.
- No es una recomendación de apuesta.
