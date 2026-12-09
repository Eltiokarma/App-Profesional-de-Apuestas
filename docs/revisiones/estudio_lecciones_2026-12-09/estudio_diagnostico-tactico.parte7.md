# Estudio de lecciones · diagnostico-tactico · tramo 7 (n = 159)

Lecciones del 03 al 05/12/2026 (23 + 45 + 91), de **41 partidos**: 37 de liga y
4 de Copa del Rey (1651662, 1651670, 1651676 y 1651683; 14 lecciones, que se
cuentan aparte). Skill vigente: v1.10 (24/11). Seguí el criterio del estudio
del 24/11. Un M5 cuya apertura erró el volumen sin romper ninguna regla escrita
va como `regla_fallo`, porque la banda de «parejo» sigue sin número. Si la
apertura se apoyó en algo que una regla ya prohíbe (referencia de un partido,
perfil sin sede ni `n`, razón que manda la línea menos favorable), va como
`mal_aplicada`.

## 1. Conteo

| clase | total | sin copa | copa |
|---|---|---|---|
| regla_sostuvo | 85 | 80 | 5 |
| mal_aplicada | 43 | 39 | 4 |
| regla_fallo | 28 | 24 | 4 |
| insumo | 2 | 1 | 1 |
| no_dice | 1 | 1 | 0 |
| imprevisto / otro_skill | 0 | 0 | 0 |

Por regla normalizada (el asterisco marca las de copa):

| regla | sostuvo | mal apl. | falló | otras |
|---|---|---|---|---|
| M5 · veredicto contra lo concedido | 14 + 1* | — | 16 + 4* | — |
| M5 · volumen y conversión por separado (incl. penales al lado del xG) | 11 | — | — | — |
| M3 · costo de rearmar la línea | 7 + 1* | 1 | — | 1 no_dice |
| checklist · pregunta 6 (sostuvoArquero) | 10 | — | — | — |
| MECANISMO-ABIERTO | 9 | — | — | — |
| M2 · ejecutor de penales | 6 | — | 3 | — |
| M2 · banco ofensivo (todas las ramas) | 6 | — | — | 1 + 1* insumo |
| M1 · vía de expulsión (toda la línea) | 1 | 4 | 1 | — |
| M5 · la referencia de volumen no viaja | — | 6 | — | — |
| M2 · posesión: perfil con sede, DT y n (+ rama arriba) | — | 5 | — | — |
| M2 · veredicto con condición: línea menos favorable | — | 4 | — | — |
| M2 · veredicto con condición escribe su contrario | 1 | 2 + 1* | — | — |
| M3 · rearme del doble pivote (v1.10) | 2 | 1 + 1* | — | — |
| M3 · quién queda atrás (todas las ramas) | — | 2 | — | — |
| M2 · quinta línea: error en la salida | 1 | 2 | 1 | — |
| M2 · pelota parada: origen y lanzador | 1 | 1 | 1 | — |
| M2 · viasGol (renglones 1, 6, 8, condicional) | 5 + 1* | 1 (v1.10) | — | — |
| M2 · media distancia con todos sus rematadores | — | 2 | — | — |
| M2 · banco sin minuto fijo | — | 2 | — | — |
| M5 · cuánto concede mientras espera (v1.10) | — | — | 1 | — |
| candidato · seguro «sin» | — | — | 1 (en contra) | — |
| resto (una lección cada una) | 6 + 1* | 5 + 2* | — | — |

Lectura: 43 lecciones mal aplicadas contra 28 de regla fallida (1,5 por cada
una; el 24/11 la proporción era 1,8). El único bloque de fallos de la regla
sigue siendo el M5: 20 de los 28. Fuera del M5 no falla ninguna regla en tres
partidos, salvo la lista de penales (§3).

## 2. Lo nuevo de la v1.10: ¿se cumplió? ¿funcionó?

- **El rearme del doble pivote cuenta como el de la línea (M3).** Se aplica
  y funciona cuando se escribe: en Galatasaray (1584488:a:4) Torreira sale al
  71' y el gol llega al 74'; en Aurora (1645565:a:3) el rearme es al 60' y el
  gol al 69', fuera del tramo escrito, y la regla «sin ventana de minutos» lo
  cubre. Nottingham (1557505:a:4) cambia pieza por pieza, conserva el seguro y
  no concede, y Ipswich (1557502:b:2) repite el patrón en dos partidos
  seguidos. Hay dos incumplimientos: Concepción (1505582:b:3) no escribió
  quién queda de seguro, y Jaén (1651670:a, copa) lo escribió solo para el
  65-80 cuando el rearme fue al descanso. **Funciona.** Lo que falla es el
  tramo fijo, no la regla.
- **Cuánto concede mientras espera (M2/M5).** Se escribió y no alcanzó. En
  Galatasaray (1584488:a) el texto decía «concede poco volumen pero no cero»
  y el rival terminó con 2,69 de xG contra 2,09; en Bayern (1575239:a), «menos
  volumen que el que genera», y quedó en 2,16 contra 2,65. Son dos FAVORABLE
  que escribieron lo que conceden y fallaron por volumen igual. La propuesta
  del 24/11 decía que esto la tumbaría con tres partidos o más; con dos,
  **sigue en observación**. Con la frase escrita, el FAVORABLE no bajó.
- **Renglón 6: figurar en otro renglón no saca a nadie.** Hubo un
  incumplimiento claro: Ñublense (1505580:b:3), donde Graciani figuraba solo
  como centrador y marcó de cabeza en un córner. La regla se cumplió en Ávila
  (1651676:a:2, copa) y en el City (1557499:b:5). Va en la misma línea Trinidense
  (1632076:b:2): el reconvertido no figuró como llegada y marcó. Hay pocos
  casos para juzgar el efecto.
- **La pregunta 5, con el DT de hoy.** Ninguna lección la cobra de forma
  directa. La más cercana es Willem II (1552251:a): la forma sin balón de un
  DT nuevo se importó de un partido de visita y en casa presionó alto. Es la
  misma idea aplicada a la quinta línea. **No se puso a prueba.**

## 3. Patrones con material (≥ 3 partidos distintos)

### Para la app

1. **La referencia de un solo partido o de la temporada sostiene el
   veredicto o la posesión: 9 partidos.** En volumen, Espanyol
   1570473:b (una racha), Paderborn 1575239:b, Palestino 1505584:a:2 (otro
   partido y con otra cuenta de jugadores), Frosinone 1550220:a y Angers
   1552840:b:2 (promedio de temporada) y Fortuna 1552248:a:2 (la reputación).
   En posesión, Huachipato y Ñublense 1505580:a:3 y :b:4 (n = 1), Limache
   1505582:a:2 y Brentford 1557499:a:5 (sin sede ni `n`). La regla está
   escrita y se incumple igual, como el 24/11. Haría falta que la app entregue
   la referencia de volumen y de posesión con su sede, su DT y su `n`, y que
   avise si la razón cita un número sin `n` ≥ 2.
2. **La razón dice que manda la línea menos favorable, o escribe la condición,
   y el veredicto publicado es otro: 7 partidos.** Pasa en Bologna
   1550218:a:2, Telstar 1552250:a, PEC 1552248:b, Monaco 1552840:a y La Serena
   1505581:a. Falta la línea contraria en Paderborn 1575239:b:4 y en Burgos
   1651683:b:6 (copa). Sigue pendiente lo que pidió el 24/11: el parte guarda
   solo `veredicto` y `razon` por rama. Con un campo `lineaContraria` y su
   etiqueta, el backend podría frenar la publicación cuando la razón dice
   «manda la menos favorable» y el veredicto es más alto.
3. **La vía de expulsión deja fuera a quien ve la roja: 5 partidos.** Fueron
   el central sin amarilla previa en Sporting (1575562:a:2), el segundo
   central ante dos puntas en La Serena (1505581:a:3), el pivote del seguro en
   Palestino (1505584:a, **segunda vez seguida**, y el cierre anterior ya lo
   había anotado), el extremo que repliega y comete el penal en Brentford
   (1557499:a:3) y el mediapunta que presiona en el PSG (1552844:b:4). La app
   podría listar a todos los de la línea del duelo y del seguro con sus
   amarillas de la base, y traer a la apertura la lección abierta del mismo
   equipo.
4. **El M3 escribe el costo o quién queda atrás para un solo tramo o para una
   sola rama: 4 partidos.** Son Bologna 1550218:a:4, Concepción 1505582:b:3,
   Barcelona–Celta 1570476:a:3 y :b:3, y Jaén 1651670:a (copa). En
   1570476:a:3 ya había una lección abierta (1570555:a) que no se aplicó. La
   app podría pedir el campo «quién queda de seguro» en cada rama del M3.

### Para el texto del skill

5. **Ejecutor de penales: con el primero en cancha, patea otro.** Hay 3
   partidos, todos `regla_fallo`. En Marítimo (1575562:b:3) pateó el pivote
   Danilović, que no estaba en la lista. En Aurora (1645565:a:5) el primero,
   con 5 de 5, estaba en cancha y pateó el tercero, que lo erró. En Everton
   (1505584:b:2) el primero también llevaba 5 de 5 y pateó el tercero, que
   había entrado. El texto podría decir que **con dos de muestra corta o un
   tercero que entra, el orden se escribe como no fijado**, sin cambiar ningún
   número. A favor de la lista hay 6 casos (Roma, Alavés, Galatasaray, Lille,
   Coventry, Napoli).
6. **El lanzador de la pelota parada no fue el escrito: 3 partidos.** En
   Bologna 1550218:a:3 lanzó Ferguson y no Orsolini (y faltó la segunda
   jugada, que la regla ya pide); en Le Havre 1552837:b:2 el lanzador estaba
   «sin confirmar» y fue el punta; en Chelsea 1557500:a:5 lanzó Neto y no
   Palmer. Propuesta: **el lanzador se escribe como lista con todos los
   titulares que patean**, igual que la lista de penales.
7. **M5 · la rama persiguiendo escrita NEUTRO que por volumen fue FAVORABLE: 6
   partidos.** Son Roma 1550218:b (2,9 contra 1,02), Rizespor 1584488:b, AZ
   1552244:a (2,3 contra 0,51), Lens 1552837:a (2,18 contra 0,45), Aston
   Villa 1557497:a (2,0 contra 0,64) y Bournemouth 1557498:a:3. En las seis,
   el que persigue tiene el banco de la hoja o es local y el rival se encierra
   con ventaja. Junto con los NEUTRO de igualado que subestimaron (Monza
   1550224:a, Lorient 1552843:b:2, Chelsea 1557500:a:4, United 1557503:a:2,
   Guaraní 1632076:a:5) son 11 NEUTRO-refugio. Los FAVORABLE de más son 4 sin
   copa (Bayern, Galatasaray, Limache, PSV) y los DESFAVORABLE de más, 1 (Audax
   1505581:b). Es número, así que va a medición (§4).

## 4. Candidatos a medir y casos sueltos

- **La banda de «parejo» del M5**, el mismo candidato del 24/11. En este tramo
  suma 20 `regla_fallo`, 11 de ellas NEUTRO-refugio. Conviene medir aparte la
  **rama persiguiendo con el banco de la hoja contra un rival que defiende una
  ventaja**: 6 partidos en el mismo sentido.
- **Vida útil 55-65 del improvisado**: Marítimo (1575562:b) se rompió al 54'
  y al 60' aun con uno más. Es un caso a favor.
- **Candidato «el seguro sin impide un FAVORABLE persiguiendo»**: a favor
  Sparta (1552249:a:2), en contra Lens (1552837:a:2), que ya es el **segundo
  caso en contra** tras Dinamarca–Noruega.
- **Candidato «el segundo de la lista de penales recibe la falta»**: suma
  Marítimo con reserva (el VAR registra la falta a nombre de Tejón, segundo de
  la lista, sin crónica).
- **Casos sueltos para seguir.** El error en la salida del que tiene la pelota
  sin presión alta del rival, ante un bloque de cinco (Bournemouth 1557498:a,
  `regla_fallo`; la quinta línea pide presión rival). El renglón 4 escrito
  para una pareja cuando salió el central de costado de una línea de cinco
  (Toluca 1653454:a:2). La media distancia sin el 9 (Lecce 1550225:b, Villa
  1557497:a:3: 2 partidos con la regla ya escrita). El banco atado a un minuto
  (Trinidense 1632076:b:3, Olimpia 1632077:a:3). La razón de la rama que no dice
  qué vía queda si sale la pieza que la sostiene, también con ventaja (PSV
  1552244:b, Mijnans fuera al 17'). La reserva por la muestra mala del
  ejecutor y el arquero rival (Napoli 1550225:a:4). La vía media distancia
  como principal contra un bloque de cinco, que da remates sin xG (Strasbourg
  1552843:a:4).
- **Copa.** De las 14 lecciones, 4 son `regla_fallo` del M5.

## 5. Incidencias de la app

- **DT del parte distinto del que dirigió el partido**: Real Ávila 1651676,
  en las 4 lecciones del lado a, con el aviso automático en `cuarentena`. El
  parte dice «Manel Menéndez» y el banco de la ficha, «Jose Erimia». Puede ser
  un cambio de DT que la base no tenía o un problema de identidad; hay que
  revisarlo en `backend/identidad.py` o en el DT de la base.
- **Insumo**: la baja de una sola fuente (Willie, «🔴 lesionado») entró y
  marcó (Independiente Petrolero 1645565:b:2). El once de referencia de otra
  competición puso de titular a quien fue banco (Málaga 1651662:b:5, copa).
  El grid tardío movió de carril al extremo en Brentford (1557499:a:3). Y la
  pregunta 3 del checklist no se rehízo con la hoja (Liverpool 1557500:b:4).
- **Lecciones abiertas que no viajan a la siguiente apertura del mismo
  equipo**: Palestino (la vía de expulsión del pivote, dos partidos
  seguidos), Barcelona (1570555:a, quién queda atrás) y Espanyol (1570467, la
  referencia de volumen, que se aplicó al revés). Haría falta que la app
  muestre en la apertura las lecciones abiertas del equipo.
- **Jev**: vuelve a etiquetar. 21 de 159 lecciones traen `modoFallo =
  lectura` (casi todas lecciones de cabecera del lado), repartidas en 9
  `regla_fallo`, 9 `mal_aplicada` y 3 `regla_sostuvo`. No aporta a la clasificación.
