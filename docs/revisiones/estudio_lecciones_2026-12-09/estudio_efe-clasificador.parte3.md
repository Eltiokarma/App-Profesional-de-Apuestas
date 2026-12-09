# efe-clasificador v1.12 · tramo 3: lecciones del 03 al 08/12/2026

Son 175 lecciones de 86 partidos: 39 del 03/12, 26 del 04/12, 92 del 05/12, 6 del 06/12 y 12 del 08/12. Todas corrieron con la v1.12, que subió el 24/11. Hay 14 de copa (todas de la Copa del Rey, del 03/12) y 4 en cuarentena por un DT distinto en el parte (Sevilla 1651661 y Getafe 1651676, las dos de copa); estas se clasificaron igual. Clasificación por la prosa, en `clasif_efe-clasificador.3.json` (mismo orden que la entrada).

## Conteo

| clase | total | sin copa | copa |
|---|---:|---:|---:|
| regla_sostuvo | 100 | 91 | 9 |
| mal_aplicada | 36 | 34 | 2 |
| regla_fallo | 20 | 20 | 0 |
| no_dice | 16 | 14 | 2 |
| insumo | 1 | 0 | 1 |
| imprevisto | 1 | 1 | 0 |
| otro_skill | 1 | 1 | 0 |

Veredicto del lado: 87 acierto, 65 fallo, 23 parcial. En 33 de los 65 fallos la regla se sostuvo. De las 36 mal_aplicada, 19 llegaron en lados con acierto.

Criterio del 24/11: EJE-DEBUTANTE no puesta a prueba (rival que no ataca, con diez o de otra categoría) es `no_dice`; rival que atacó y línea que concedió poco, `regla_fallo`.

| regla (familia) | n | partidos | sostuvo | mal_apl. | falló | no_dice | otras |
|---|---:|---:|---:|---:|---:|---:|---|
| EJE-DEBUTANTE | 52 | 46 | 23 | 9 | 7 | 13 | – |
| F3 (zona, cubierta, rol) | 26 | 26 | 16 | 7 | 3 | – | – |
| B5 por rol | 21 | 19 | 16 | 3 | 2 | – | – |
| B6, arquero y GK-FALLA-ACTIVA | 12 | 12 | 7 | 3 | 1 | – | 1 imprevisto |
| D3 y COLAPSO EN CASCADA | 12 | 11 | 6 | 1 | 3 | 2 | – |
| C4 | 12 | 10 | 11 | – | – | 1 | – |
| Rama «once alternativo» | 8 | 8 | 5 | 3 | – | – | – |
| Rehacer con el once (B/F/H/B5/bajas) | 6 | 5 | – | 6 | – | – | – |
| Jerarquía de fuentes | 5 | 5 | 3 | 2 | – | – | – |
| Caja de sensibilidad / D1 | 4 | 4 | 4 | – | – | – | – |
| T.54 | 4 | 4 | 2 | – | 1 | – | 1 otro_skill |
| FACTOR-X | 3 | 3 | 3 | – | – | – | – |
| Bloque E | 2 | 2 | – | 1 | 1 | – | – |
| F1, candidatos al puesto | 2 | 2 | – | 1 | – | – | 1 insumo |
| G-BLOQUE, B4, EFE-EMPATE-TECNICO, OBJETIVO-COBRADO | 5 | 5 | 3 | – | 2 | – | – |

## Lo nuevo de la v1.12: ¿se cumplió y funcionó?

1. **EJE-DEBUTANTE anuncia volumen y no la vía.** Funciona, y las lecciones ya la escriben así. Ejemplos: 1584485:a:3 (3,33 de xG en contra, ningún gol de la línea), 1575245:b:6, 1552837:b:4, 1635699:a:4 y 1653453:a:3. El «no se puso a prueba» también se aplica bien: 1492486:a:5, 1552249:b:5, 1552841:a:4 y 1505584:b:4. Quedan restos de la lectura como vía: 1651676:b:4 (copa: «el gol confirma la alerta»), 1575562:b:4 y 1557500:a:2, donde la alerta nombró la vía del rival y esa vía no rindió.
2. **Condicional sobre la línea, sin once.** Se sostuvo donde se escribió: Vasco 1492489:a:3 (la línea repitió 3 de 4 y la alerta no se activó), Espanyol 1570473:b:3 y Concepción 1505582:b:2. Se incumplió en Huachipato 1505580:a:4, donde el DTP nombraba la línea y el EFE no escribió la condicional.
3. **F3 de ATK o MID cubierta por la segunda línea o por el banco.** Donde se escribió, se sostuvo: Audax 1505581:b:2, NEC 1552249:b:4, PSG 1552844:b:5 y Corinthians 1492487:b:5. **En 5 partidos no se escribió**, aunque el caso era justo el que la regla describe: Galatasaray 1584488:a:6 y 1635608:b:4 (el mismo caso que motivó la regla), Barcelona 1570476:a:5 y 1635626:a:5, y Napoli 1635699:a:5. En dos de ellos (Barcelona 1635626 y Napoli) la nota ni siquiera nombra la zona, y lo mismo pasa en Ñublense 1505580:b:5 e Inter 1550220:b. La regla es correcta y falta que se cumpla.
4. **C4 escrito con su condición.** Funciona: 11 de 12 se sostuvieron. Ejemplos: Villarreal 1570482:a:4 (los colapsos eran de visita y en casa no colapsó), Augsburg 1575244:a:5 (otra línea), Groningen 1552250:b:2, Guaraní 1632076:a:3, Man City 1557499:b:3, Napoli 1635699:a:3 y Porto 1575561:b:6 (una ventaja de otro tamaño amplió el rango). Real Sociedad 1570482:b:6 suma su quinto caso seguido.
5. **Arco sin dueño: el escenario «otro» lleva nombre.** Se incumplió en Mushuc Runa 1639843:b:7: atajó un tercer arquero, J. Collaguazo, que la caja no nombraba, y eso con la rama «once alternativo» abierta. En Chapecoense 1492484:b la caja puso el rebote como vía, sin GK-FALLA-ACTIVA, y no abrió «el arquero sostiene». Independiente Petrolero 1645565:b:5 se sostuvo.
6. **El freno del recibo (decisión 4 del 24/11).** No frena. El depósito entró con el EFE sin recomputar y con 3 o más fijos rotados o el arquero cambiado: Tottenham 1557496:a:4 (once a 28', y el H tampoco se rehízo, :a:5), Jaén 1651670:a:5 y Burgos 1651683:b:4 (copa), e Independiente del Valle 1639814:b:2. En Mónaco 1552840:a:3, Idumbo-Muzambo siguió en `fuera` estando en la hoja. Un grep en `backend/analisis/parte.py` no encuentra el rechazo: FUERA-EN-LA-HOJA y EFE-RECOMPUTO-PENDIENTE siguen siendo `tipo: dato` y solo meten el parte en `REHACER_POR`. Desde el 02/12 la nota B entra en el cruce de FUERA-EN-LA-HOJA (1548), pero como aviso. Verificar si el freno existe con otro nombre.

## Patrones con 3 o más partidos

### Para la app

- **EJE-DEBUTANTE con el once: la línea nueva queda en la prosa del DTP o de la caja y no llega como alerta del EFE** (9 mal_aplicada en 8 partidos). Sin alerta declarada: Bologna 1550218:a:6, Barcelona–Man City 1635626:a:6 y :b:5, Viking 1635744:a:3, Sabah 1635749:b:5 («posible» en la caja) y Huachipato 1505580:a:4. Descartada por la pareja y no por la línea entera, o con ≤ 1 titularidad juntos: Inter 1550220:b:2, Levante 1570480:b:6 y Köln 1575244:b:3. `alertas_condicionales_con_once` (parte.py ~8030) solo relee las alertas *declaradas* condicionales y no ve las que nunca se declararon. Es el pendiente del 24/11 (§7.2), que sigue sin hacer: correr `parejasNuevas` sobre el once oficial y avisar con `EJE-DEBUTANTE-SIN-DECLARAR` cuando la línea nueva del grid no está declarada o fue descartada por otra línea.
- **F3 sin zona o sin «cubierta»** (7 partidos, punto 3). F3 es una alerta *calculada* por la app (`_ALERTAS_CALCULADAS`). Que la app escriba la zona de la baja y proponga «cubierta» cuando B5 de esa casilla es ✅ o cuando la segunda línea tiene goles en la temporada.
- **El rehacer queda a medias** (6 mal_aplicada en 5 partidos, más Independiente del Valle y Cali 1653636:a:6, donde no hubo rehacer). Es el freno aprobado. Además hay un hueco nuevo: el cruce mira si B5 nombra a un titular de la hoja, pero no a alguien que **no está en la hoja**, como Moresche en Gualberto Villarroel 1645564:b:5.
- **Grid corregido después del pitazo** (insumo, 4 partidos): Huachipato 1505580, Everton 1505584, Auxerre 1552838 (escrito sobre una línea de tres, jugó de cuatro) y Deportivo 1570479. No cambia la clase, pero el veredicto debe distinguirlo.

### Para el texto del skill

- **EJE-DEBUTANTE puesta a prueba y sin volumen** (7 regla_fallo en 7 partidos, contra 23 sostuvo): Bolívar 1645563:b:5 (centrales de oficio), Guaraní 1632076:a:4, Chelsea 1557500:a:2, Forest 1557505:a:5, Barcelona 1570476:a:6, Mainz 1575240:b:3 (un rival que remató de lejos) y Millonarios 1653635:b:4 (doble pivote). Caben en «amplía el rango»: no piden texto, sí medir la tasa. Hay además 3 casos ante rivales muy inferiores que cuento como no_dice: Osasuna 1651658 y Sevilla 1651661, en copa, y Real Oruro 1652888, ante el peor ataque de la liga. Valencia 1651670, en cambio, concedió 16 remates a un rival dos categorías abajo. Se podría **aclarar** que un rival dos categorías abajo no pone a prueba la alerta.
- **D3 ❌ que no se cumple y COLAPSO que se rompe** (6 partidos). Rubio Ñu 1632079:a:2 y Ameliano 1632075:a:2 (D3 ❌ hecho solo con derrotas) recuperaron. Hoffenheim 1575242:b:2 tenía un D3 ❌ de un solo caso; la regla manda escribirlo «(1 caso)» y que amplíe el rango, así que es mal_aplicada. Botafogo 1492488:b:4, D3 ❌ de visita, se rompió (3 goles en 23'). Auxerre 1552838:b:5 y Angers 1552840:b:5 perdieron la ventaja sin romperse, como dice la alerta. **Contradicción en el texto**: la línea 585 de la rúbrica todavía dice «el riesgo es perder una ventaja o no poder recuperarla, **no romperse**», y la 595 (v1.9) dice que la alerta «no afirma que no se rompa». La lección de Botafogo cita la 585. Hay que alinear la 585 con la 595, sin tocar números.
- **B5 nombra uno y no el banco por rol** (3 mal_aplicada en 3 partidos): Telstar 1552250:a:4, Celta 1570476:b:6 (los extremos y el carrilero del banco) y 2 de Mayo 1632074:a:6 (el 9 que vuelve, anotado «sin efecto»). La regla ya existe y es incumplimiento. Si `bancoProbable` agrupa por rol, la caja podría copiarlo entero. B5 por rol se sostuvo 16 veces: es lo más sólido del tramo.
- **La rama no nombra la dosificación en vivo** (2 partidos: Grêmio 1492485:a:5 e Independiente del Valle 1639814:b:2, los dos con una final a ≤ 5 días). La v1.10 ya lo manda. Con Atlético Tucumán (v1.10) son 3 casos: si se repite, conviene un ejemplo en el SKILL.md. Fluminense 1492482:b no levantó la rama con la hoja casi titular.

## Candidatos a medir (números: sin backtest no entran)

- **La tasa de EJE-DEBUTANTE**: xG y remates en el área concedidos con la alerta, contra la media de los últimos 10 del equipo, separando el rival que ataca del que no. Este tramo da 23 a favor y 7 en contra. Remo 1492487:a:4 y Libertad 1632075:b:4 vuelven a apoyar el candidato «pesa hasta el primer rearme».
- **COLAPSO + AGRAVANTE (A7)**: Botafogo 1492488:b:4 (D3 ❌ de visita, se rompió) sería el sexto caso. Para el denominador: Rubio, Ameliano, Hoffenheim, Auxerre y Angers no se rompieron.
- **Umbral del B5 🔶 (A8)**: Aston Villa 1557497:a:5 es el segundo partido seguido decidido por el banco con el B5 en ámbar, y el cuarto caso del candidato.
- **EFE-EMPATE-TECNICO (A6)**: en Strasbourg–Lorient 1552843:a:5 la brecha ordenó por la línea de fondo. Es otro contraejemplo; falta correr `medir_brecha_efe.py`.

## Casos sueltos (menos de 3 partidos) que conviene seguir

- **OBJETIVO-COBRADO** (candidato hacia el EFE): Fluminense 1492482:b:2 no se desconectó con «nada en juego». Es un contraejemplo.
- **GK-FALLA-ACTIVA como vía firme no anticipó** (Hull 1557498:b:2: 8 atajadas). La rúbrica (línea 557) la baja como «vía de gol del rival» y la lección la lee como descriptiva de la racha. Primer caso. Amed 1584484:a:4 tuvo un error aislado de un titular fijo (imprevisto), que suma al conteo del segundo.
- **T.54 con un DT que vuelve** (Aucas 1639812:a:3): la vuelta se contó como llegada nueva y la base tenía «llegada vacía». Falta texto («se investiga su primer ciclo») y es probable que también falle el insumo de `dt.desde`.
- **El E medido con el once titular no viaja al rotado** (Leipzig 1575240:a:4), y el E en 0 hecho de visita que no pasó a la caja (Monza 1550224:a:5). Son 2 casos, del mismo bloque.
- B5 con estado físico tras 3 partidos en 7 días (Como 1550224:b:4); F3 de ATK en bloque bajo (Hull 1557498:b).
- **Jerarquía: una lista de una sola fuente tomada como Baja** (Independiente Petrolero 1645565:b y Toluca 1653455:b). La regla existe; son 2 casos de incumplimiento.
- **Candidatos al puesto desde la hoja entera** (Frankfurt 1575243:a:5). En copa, el goleador del filial no estaba en el plantel de la base (Málaga 1651662:b, insumo).

## Incidencias de la app

1. **El freno del recibo del 24/11 no se ve en las lecciones** (punto 6): verificarlo en producción.
2. **Falta el aviso de la línea nueva sin declarar** (parejasNuevas sobre el once). 8 partidos.
3. **Insumo**: el grid corregido después del pitazo (4 partidos). En Carabobo 1653792:b:4, la ficha de la base no tiene a M. Silva, el arquero titular. En Aucas 1639812, `dt.desde` no refleja el primer ciclo del DT. En Málaga 1651662, el filial no está en el plantel.
4. **Jev**: solo 3 de 175 lecciones traen `modoFallo` (todas `lectura`: 1492484:b, 1550220:b, 1557498:b), y las tres son del EFE. La etiqueta sigue casi ausente.
5. **Otro skill**: Bologna 1550218:a:5 (la espina de sad usó T.54 como motivo de derrota).
6. **Cuarentena**: 4 lecciones de copa (Sevilla 1651661 y Getafe 1651676) con un DT del parte distinto del que dirigió. Las clasifiqué igual.
