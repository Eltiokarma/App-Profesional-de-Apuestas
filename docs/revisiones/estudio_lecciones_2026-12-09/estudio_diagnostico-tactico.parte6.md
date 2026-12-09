# DTP v1.10 · lecciones pendientes, tramo 6 (02 y 03/12/2026)

**Insumo:** 163 lecciones de 42 partidos (92 del 02/12, 71 del 03/12). Todas corrieron con la v1.10, que subió el 24/11. **72 lecciones de 18 partidos son de copa nacional** (Copa del Rey y DFB Pokal): enseñan, pero no acreditan. Quedan **91 acreditables de 24 partidos**. Detalle: `clasif_diagnostico-tactico.6.json`.

## 1. Conteo

| Clase | Todas (163) | Sin copa (91) | Copa (72) | Partidos |
|---|---:|---:|---:|---:|
| regla_sostuvo | 93 (57 %) | 50 | 43 | 39 |
| mal_aplicada | 37 | 21 | 16 | 28 |
| regla_fallo | 29 | 19 | 10 | 20 |
| insumo | 2 | 1 | 1 | 2 |
| no_dice | 2 | 0 | 2 | 2 |
| imprevisto / otro_skill | 0 | 0 | 0 | — |

En los lados fallados hay 29 lecciones donde la regla se sostuvo: el veredicto del lado no juzga la regla. La proporción mal aplicada / falló baja a **1,3** (era 1,8 el 24/11), sobre todo porque el M5 pesa más en este tramo.

### Por regla × clase (sin copa + copa)

| Regla normalizada | n | Partidos | sostuvo | mal aplic. | falló | otras |
|---|---:|---:|---:|---:|---:|---|
| M5 · veredicto contra lo concedido | 27 | 20 | 8+2 | — | **10+7** | |
| MECANISMO-ABIERTO | 13 | 12 | 5+7 | — | — | 1 no dice (copa) |
| M2 · banco ofensivo | 13 | 13 | 5+4 | 1+3 | — | |
| M2 · lista de penales | 12 | 11 | 5+5 | 1+1 | — | |
| M2 · veredicto de rama (vía entera, ceder/tener) | 10 | 8 | 0+4 | 5+0 | 0+1 | |
| M3 · rearme de la línea / quién queda atrás | 10 | 9 | 4+2 | 2+1 | 1+0 | |
| M2 · viasGol, otros renglones | 10 | 9 | 4+3 | 0+2 | 1+0 | |
| M2 · pelota parada con materia | 10 | 9 | 5+2 | 1+0 | 2+0 | |
| Checklist del bloque (5, 6, vida útil) | 8 | 8 | 3+3 | 1+1 | — | |
| M2 · viasGol renglón 6 (v1.10) | 7 | 7 | 4+2 | 1+0 | — | |
| M5 · conversión aparte | 7 | 5 | 3+4 | — | — | |
| M1 · grid, XI de referencia, rehacer | 6 | 6 | 0+2 | 1+1 | 1+1 | |
| M2 · cuánto concede mientras espera (v1.10) | 6 | 5 | 3+0 | 1+0 | 2+0 | |
| M2 · veredicto con condición / línea menos favorable | 5 | 5 | — | 2+2 | 1+0 | |
| M2 · vía de expulsión | 4 | 4 | — | 2+1 | 0+1 | |
| M2 · posesión por rama / perfil del rival | 3 | 3 | — | 2+0 | 1+0 | |
| M2 · duelos por carril y su vuelta | 3 | 3 | 1+1 | 0+1 | — | |
| M3 · rearme del doble pivote (v1.10) | 2 | 2 | 0+1 | 0+1 | — | |
| M6 · rotación / XI nuevo | 2 | 2 | — | 0+2 | — | |
| DTP-REHACER / once tardío | 2 | 2 | — | — | — | 2 insumo |
| Otras (ref. de volumen, sin stats, M4) | 3 | 3 | 0+1 | 1+0 | — | 1 no dice |

**Se sostienen:** MECANISMO-ABIERTO 12 de 13 (la otra, un `sin mecánica` que no se repitió: 1648357:a:5), la conversión aparte 7 de 7, los penales 10 de 12 (la base corta con el 9 en 1648355, 1651674 y 1645564) y la 6 con `sostuvoArquero` (1651660, 1492480, 1492484).

## 2. Lo nuevo de la v1.10

- **Renglón 6, «figurar en otro renglón no saca a nadie de este»: funcionó.** Se cumplió y marcó en dos partidos: Angeliño, del Deportivo, como centrador y llegada (1651674:b:3), y Capixaba, de Bragantino (1492482:a:4). Otras 4 lo confirman sin la doble mención (1557494:a:4, 1557495:b:4, 1651156:b:2, 1651658:b:3). Hubo una sola mal aplicada: Corinthians 1492487:b:4, donde Bidu, nombrado solo como centrador, hizo el 1-0.
- **«Cuánto concede mientras espera»: se escribe, pero no corrige la etiqueta.** Se escribió en 5 de los 6 casos.
  - Describió bien lo concedido en Vasco 1492489:a:2 y Bolívar 1645563:b:3.
  - En Bragantino 1492482:a («poco volumen pero claro», y concedió 3,10 contra 3,04) y en Cerro 1632079:b se escribió y se mantuvo un FAVORABLE que fue NEUTRO.
  - En San Antonio 1645564:a:4 el veredicto se sostuvo, pero el «poco volumen» del rival estaba mal leído (23 remates en contra).
  - Al revés, en City 1557494:a:3 la concesión escrita bajó la rama a NEUTRO y la vuelta no tuvo materia (1,09 contra 0,42).
  - Mal aplicada en Rubio Ñu 1632079:a: DESFAVORABLE sin decir cuánto concedía el rival.

  La regla deja ver lo que el cierre medirá; lo que falla es **la lectura de cuánto concede**, que vuelve a la banda de «parejo».
- **Pregunta 5 con el DT de hoy:** hubo una sola lección y fue mal aplicada. En Chapecoense 1492484:b:2, Bergantin repetía la línea de cinco y se respondió «reacción». La regla describe el caso: falta que se cumpla.
- **Rearme del doble pivote:** dos lecciones, las dos de copa.
  - Se sostuvo en Leganés 1651671:b:3: doble cambio al 59' y gol al 64'.
  - Se incumplió en Kaiserslautern 1648357:a:2: el pivote sale al 39' y el gol llega al 42', sin el seguro escrito.

  No alcanza para juzgarlo.
- **Candidato «con la condición sostenida por el propio parte, manda la condición»:** hay un caso nuevo, Once Caldas 1651157:a:5. Era NEUTRO con «FAVORABLE si Medellín sale»; salió, y fue FAVORABLE por volumen. Es el segundo cruce seguido con ese Medellín, un hecho de la cadena. Con Köln y Excelsior suman **3**. En contra hay 3 partidos donde la línea menos favorable era la buena y se publicó la otra: Atlético 1570555:b:2, Santa Fe 1651158:b:3 y, de copa, Deportivo 1651674:b.
- **Candidato del seguro «sin»:** suma dos casos a favor. Man United 1557495:b:2 persiguió con el seguro «sin» y salió DESFAVORABLE; el otro es de copa, Sestao 1651680:a:2.

## 3. Patrones con material (≥ 3 partidos)

### Para la app

1. **El recibo frena el veredicto que contradice su propia condición** (5 partidos, 4 mal aplicadas y 1 rehacer).
   - Se publicó NEUTRO o FAVORABLE con la línea contraria escrita y menos favorable, y se jugó esa línea: Atlético 1570555:b:2, Santa Fe 1651158:b:3.
   - Al rehacer, la hoja ya mostraba la condición y el veredicto no se movió: Recoleta 1632078:a:3 («si rota: DESFAVORABLE», y rotó) y Deportivo 1651674:b (el 5-4-1 en la hoja).
   - No se escribió el contrario: Mirandés 1651671:a.

   Es el pedido A2 del 24/11, sin hacer: un chequeo mecánico, no más texto.
2. **Quién queda atrás y el rearme, con los cambios a la vista** (5 partidos mal aplicados): Dortmund 1648355:b:3 (copa), Remo 1492487:a:2 (rearme con 0-0), Vitória 1492489:b:3 (el rearme estaba en la caja del EFE del mismo parte y no pasó al M3), Kaiserslautern 1648357:a:2 (pivote) y Nacional Potosí 1645562:b:3 (central reconvertido amonestado y relevado al descanso). Donde se escribió, se cumplió como vía (1570555:a, 1570561:a:4, 1651666:a:2, 1645563:a:2). Para la app: la lista de rearmes en los insumos (pendiente desde la v1.7) y la herencia de la caja de sensibilidad del EFE al M3.
3. **Vía de expulsión con toda la línea** (4 partidos): Nacional Potosí 1645562:b:3, Augsburg 1648354:b:2 (copa) y Villarroel 1645564:b, donde el expulsado fue un central de la línea nueva no nombrada. En Ceuta 1651665:a:6 (copa) la roja fue del relevo del banco. Es el mismo pedido del 24/11 (A3): las piezas de cada línea, con sus amarillas, en los insumos del DTP.
4. **El banco de la hoja, entero** (4 partidos, 3 de copa): Arosa 1651660:a (Lucas Castro, gol al 90+4), Cádiz 1651665:b:2 (canterano que asistió) y Castellón 1651666:b:2 (carrilero, gol) omitieron a alguien **con la hoja a la vista**; Grêmio 1492485:a:2 lo escribió «al 80'». En Sevilla 1651661:b:6 la lista completa cubrió al que marcó. Para la app: un aviso cuando un suplente de la hoja falta en el renglón 9, y otro cuando hay un minuto en la línea del banco.
5. **Perfil de balón del rival sin sede, DT ni `n`** (3 partidos): The Strongest 1645562:a:2 («de visita alterna» sin `n`), Bragantino 1492482:a:5 (la dirección se tomó del alternativo cuando la hoja traía siete titulares) y Mirassol 1492485:b («de visita cede», 64 %). Lo mismo pasó con ceder o tener usado como señal: Grêmio 1492485:a y Fulham 1557496:b. Es pendiente de la app desde la v1.7: la referencia por condición en los insumos.
6. **Once tardío o grid corregido después del pitazo** (7 partidos, casi todos contados en otra regla: 1632078, 1557496, 1651158, 1651661, 1651658, 1651657, 1651679). El cierre lo cobra bien como apertura caída.
7. **Lectura del grid y de los carriles:**
Valladolid 1651682:b (un defensor en la fila de medios era línea de cinco; se escribió 4-4-2), Osasuna 1651658:b:4 (los dos bloques del parte pusieron a Del Castillo en bandas distintas) y Santa Fe 1651158:b:2.

   Para la app: espejar los carriles entre los dos bloques y avisar cuando el rol que se escribe no coincide con la fila del grid.

### Para el texto del skill

1. **Escribir el relevo de la pieza que sostiene algo** (3 partidos, reglas distintas):
   - el relevo del banco que hereda la pieza amonestada vio la roja (Ceuta 1651665:a:6, copa);
   - el ejecutor de pelota parada salió al 59' y el córner del gol lo tiró el que entró (Bahía 1492481:a:2);
   - el reasignado que sostenía el M1 salió al 6' (Oriente 1645563:a:3).

   La lista de penales ya lo dice («puede salir antes») y se incumplió en Palmeiras 1492486:a:4. Propuesta: que cada pieza de `m2.piezas` lleve su relevo probable. Es una aclaración, sin número.
2. **Copa con rotación** (5 partidos, todos de copa: enseñan, no acreditan):
   - el M1 de Sant Andreu 1651679:a tomó el último once de liga;
   - Eibar 1651679:b:2 escribió la capa de nombres con el once de liga, con la rotación anunciada;
   - Mallorca 1651675:b y Valladolid 1651682:b:2 sostuvieron un FAVORABLE con un once híbrido o de filiales apoyado en la categoría;
   - Freiburg (1648357:a:4 y b:3) bajó a NEUTRO por «seis rotados» y generó 1,78 contra 0,65.

   M6 y las piezas (v1.5) cubren la mitad; falta «**la categoría no sostiene una rama ni la rotación del superior la baja**». Esperar casos de liga.
3. **M3 y TDE del mismo parte se contradicen:** el M3 de Corinthians 1492487:b:3 decía «Carrillo por un mediapunta» y el TDE decía «sigue atacando», que fue lo que hizo el DT. Es un solo caso, pero entra en la familia del candidato «manda la condición sostenida por el propio parte».

## 4. Candidatos a medir y casos sueltos

- **La banda de «parejo» del M5** sigue siendo el único fallo de volumen: 17 `regla_fallo` en 13 partidos (8 sin copa), más 2 de la v1.10 (Bragantino y Cerro).
  - 15 son NEUTRO que el volumen resolvió: 9 hacia DESFAVORABLE (1645562:a:3, 1651157:b:5, 1492485:b:2, 1492486:b:3, 1492488:b:3…) y 6 hacia FAVORABLE (1557494:a:3, 1492486:a:3, 1651158:a:2…).
  - 1 FAVORABLE de más: Tottenham 1557496:a.
  - 1 DESFAVORABLE de más: Portugalete 1651674:a, de copa.

  Es un número: va a medición, no al texto.
- **Pelota parada condicional que sí tuvo materia:** Nacional 1651158:a, con 6 córners de un rival que cedía el 68 %, e Inter 1492483:b:3 («el obligado que empuja fabrica córners aunque ceda»). En contra: Fluminense 1492482:b:4 y Mirassol 1492485:b:3. Hay que seguirlo.
- **Renglón 4:** el texto pide «la pieza que recibe» y erró el central que inicia (1492481:b:4). Caso suelto.
- **Penales:** el ejecutor que sale en los cambios del 85-90 (Palmeiras) y el único nombre en cancha con el de la base en el banco (Tenerife 1651667:b:2, copa). Son incumplimientos de la v1.7.

## 5. Incidencias de la app

1. **Cuarentena automática en Atlético Paso–Sevilla 1651661.** Las 7 lecciones, incluidas las del lado b (Sevilla), llevan «DT del parte distinto del que dirigió el partido (lado a: parte "Maxi Barrera", banco "Ubay Blanco")». Hay que verificar si el DT del parte es un error de identidad o de la base, y si la cuarentena del lado a debe arrastrar las del lado b. Se clasificaron igual, por la prosa.
2. **Jev volvió a etiquetar:** 10 lecciones con `lectura`, cuando el 24/11 no etiquetaba nada desde el 21/11. De esas 10, 6 son mal aplicadas, 2 regla falló y **2 regla sostuvo** (São Paulo 1492480:b, Flamengo 1492484:a: conversión y arquero). Jev sigue poniendo `lectura` donde la regla se cumplió.
3. **El falsador del 1X2 repite el error de penales del DTP** (Tenerife 1651667:b:2): es de sad-analysis.
4. **Insumo:** las dos lecciones `insumo` son de once tardío: Santa Fe 1651158:b:2 (DTP-REHACER tardío) y Atlético Paso 1651661:a:3 (formación corregida después del pitazo). Es la misma incidencia del 24/11 §3.2, sin cambios.
