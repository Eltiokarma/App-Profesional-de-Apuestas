# efe-clasificador v1.12 · tramo 1: lecciones del 24 al 29/11/2026

Son 177 lecciones de 109 partidos, todas ciegas PRE. Por fecha: 24/11 22 · 25/11 22 · 26/11 9 · 27/11 33 · 28/11 72 · 29/11 19. Las 22 del 24/11 pueden haber corrido con la v1.11 (la v1.12 subió ese día). Hay una sola de copa nacional: Real Potosí 1650231, de la Copa de la División Profesional. Dos están en cuarentena por DT distinto (Racing Montevideo–Liverpool Montevideo 1651250) y las clasifiqué igual.
Clasificadas por la prosa; alerta no materializada o no puesta a prueba = `no_dice` (criterio del 24/11).

## Conteo

| clase | total | sin copa | copa |
|---|---|---|---|
| regla_sostuvo | 107 (60 %) | 107 | 0 |
| mal_aplicada | 27 | 27 | 0 |
| no_dice | 23 | 23 | 0 |
| regla_fallo | 14 | 14 | 0 |
| insumo | 4 | 3 | 1 |
| otro_skill | 2 | 2 | 0 |
| imprevisto | 0 | 0 | 0 |

De los 59 lados con fallo, 33 son regla_sostuvo. De las 27 mal aplicadas, 17 son de lados con acierto.

| regla (normalizada) | n | partidos | sostuvo | mal | falló | no dice | insumo/otro |
|---|---|---|---|---|---|---|---|
| EJE-DEBUTANTE (sin el rehacer) | 42 | 40 | 23 | – | 1 | 16 | 2 insumo |
| F3 (incluye la cobertura v1.12 y el relevo con rodaje) | 41 | 38 | 31 | 3 | 5 | 2 | – |
| **Rehacer con el once** (B/F, EJE, H, B5, bajas, F1, hoja < 11) | 23 | 22 | 2 | 20 | – | – | 1 insumo |
| B5 por rol | 17 | 17 | 14 | 1 | 1 | 1 | – |
| D3 (por condición, ❌ y COLAPSO) | 16 | 16 | 8 | 1 | 4 | 3 | – |
| B6 / arquero / GK-DOWNGRADE | 9 | 9 | 9 | – | – | – | – |
| C4 por condición | 5 | 5 | 4 | – | – | 1 | – |
| Brecha y EFE-EMPATE-TECNICO | 4 | 4 | 1 | – | 3 | – | – |
| Jerarquía de fuentes y contradicciones | 4 | 4 | 4 | – | – | – | – |
| T.54 ≤ 2 partidos y D1 🔶 en dos variantes | 4 | 4 | 3 | 1 | – | – | – |
| Caja de sensibilidad y rama «once alternativo» | 4 | 4 | 4 | – | – | – | – |
| T.54 heredado en el descarte | 2 | 2 | – | – | – | – | 2 otro (sad) |
| Otras (FACTOR-X 2, G-BLOQUE, B3, A3, identidad) | 6 | 6 | 4 | 1 | – | – | 1 insumo |

## Lo nuevo de la v1.12: ¿se cumplió y funcionó?

**1. EJE-DEBUTANTE anuncia volumen, no la vía.** Se cumplió: el veredicto escribe «volumen concedido» y no cobra el gol sin crónica. 20 casos, entre ellos Bayern 1635682:b:6, Willem II 1552238:b:3, Levante 1570468:a:5, Köln 1575236:a:3, Lorient 1552835:b:3, PSV 1552240:a:6 y Santos 1492479:b:4.
- Los `no_dice` subieron de 11 a 16. Dentro de ellos hay un grupo que ya no es «el rival no atacó»: la línea confirmada con el once **fue atacada y concedió poco**.
- 7 partidos: Aston Villa 1635667:b:2 (0,45 de xG), Alanyaspor 1584475:a:4 (1,0 con el penal), Cruz Azul 1651502:b:5, La Louvière 1558697:b:5 (0,44 en 11 remates), Volos 1593372:a:4 (0,90), Botafogo 1492471:a:5 (0,88) y Flamengo 1492474:b:4 (0,91). Villarreal 1635728:b:6 (1,24 y valla en cero) queda en el borde.
- Lecturas al revés de la v1.12: Rio Ave 1575546:b («señala la vía») y Santa Clara 1575552:b.

**2. Sin once, la condicional va sobre la línea.** Funcionó en 3 de 4: PSV 1635715:b:3, América 1650514:a:4 y Gaziantep 1584480:a:4. En Gaziantep, la condicional sobre la línea aguantó la corrección tardía del grid.
- Falló en Colo Colo 1505572:a:6: la línea repetía 3 de 4 con la pareja central nueva, y el 0-1 nació de esa pareja (un caso).

**3. F3 de ATK o MID cubierta por la segunda línea o por el banco.** El resultado es mixto.
- *Se aplicó y se sostuvo:* Brentford 1557484:b:4 (cubierta de oficio por Wilson) y PSG 1552835:a:6.
- *Se aplicó y falló:* Galatasaray 1635667:a:2 (uno de los casos que motivaron la cláusula): «la cubre la segunda línea» y el ataque cayó a 0,45 de xG; el gol vino del 9 de recambio que B5 listaba sin impacto. «Cubierta» pide nombrar la pieza que hereda la casilla.
- *No se aplicó* (mal_aplicada, 3 partidos): Vila Nova 1650250:a:2, Coquimbo 1505573:a:4 y U. de Chile 1505574:b. La vía era la segunda línea y la F3 se leyó como degradación del ataque. U. de Chile hizo 2,72 de xG y 5 goles.

**4. C4 con su condición.** Se sostuvo en 4 de 4: Porto 1635663:b:5; PSG 1635703:a:6, tercer caso escrito «amplía el rango, no fija dirección»; Universidad Católica 1639811:a, cuarto caso con el mismo DT; y Corinthians 1492461:b:4, por la vía del D3. ABB 1645550:a:4 es no_dice: sostuvo la ventaja por el arquero.

**5. Arco sin dueño con nombre.** Funcionó en Como 1635649:a:4 (la caja con los dos arqueros) e Independiente Rivadavia 1649565:b:2 (GK-FALLA-ACTIVA condicional por arquero). Esta vez no apareció ningún tercer arquero sin fila.

**Lo que se sigue sosteniendo:**
- F3 como «confianza en la K, no dirección»: 31 de 41 en total y 30 de 33 en la F3 común.
- B6 y el ×1,5 que «mide la ausencia»: 9 de 9 (Oriente 1645554:b:3, Kortrijk 1558692:b:4, Flamengo 1492474:b:5).
- B5 por rol: 14 de 17; nombró al que decidió en 10 partidos (Bodø 1635641, Marítimo 1575551, Gaziantep 1584480, La Calera 1505578…).
- La jerarquía de fuentes, incluida la roja de la base como nivel 1: A. Italiano 1505571:a:5.
- T.54 ≤ 2 partidos con D1 en dos variantes: Chapecoense 1492472:a:5, Manchester United 1635735:b:6.

## Patrones con material (≥ 3 partidos)

### Para la app

**A. El rehacer con el once sigue a medias.** Son 20 mal aplicadas en 19 partidos. El 24/11 eran 14 en 13: **subió**. Es incumplimiento de una regla escrita, por subtipo:
- *B y F sin recomputar, «por el tope», «por tiempo» o «por la hora tope»:* Palmeiras 1492472:b (seis fijos y el arquero fuera: publicó FORMADO 79,6 % y el alternativo perdió 0-3), Viking 1635625:b:4, Konyaspor 1584475:b:4, Orense 1639839:b, Atlético 1570466:b:6 y Liverpool 1635642:b:7 (sin la nota «recomputado»).
- *EJE-DEBUTANTE sin resolver con el once a la vista:* Manchester City 1635692:a:4, Sabah 1635718:a:6 (4,06 de xG en contra), Sparta 1552234:b:5, Gençlerbirliği 1584483:b (condicional sobre una pareja) y Concepción 1505574:a:3 (`parejasNuevas` la marcaba).
- *H o la prosa no releídos con el grid:* Independiente del Valle 1639789:b:4, Atlas 1651505:b:5 y Macará 1639810:a:2.
- *B5 con titulares de la hoja:* Leipzig 1635713:a:4 y Barcelona 1635718:b:5. *Una baja que está en la hoja:* Parma 1550210:b:5.
- *F1 sin fila:* São Paulo 1492478:a:3 (seis suplentes de la hoja) y Tomayapo 1645550:b:5. *Hoja de 10 tomada como baja:* Racing Montevideo 1651250:a:6, que la v1.7 ya cubre.

Domina el reloj: el once llega 26-29' antes y la corrida no termina. Del 1 al 4/12 la app sumó la nota B en FUERA-EN-LA-HOJA (7a12c72), el recibo que dice qué bloque reescribir (450135a), RECOMPUTO con el once alternativo (2e50265) y la hoja < 11 (1e338d0); sigue sin **freno** (DEUDA 46: el 05/12 se cerró con la alerta viva).

- **Que el recibo rechace el rehacer** con la alerta viva, o que exija la salida declarada «once tardío: EFE sin recomputar».
- **Correr `parejasNuevas` sobre el grid oficial** y avisar: son 5 partidos, contra 4 el 24/11, y sigue pendiente desde el 10/11.

**B. Ligas sin once de la API.** Son 3 partidos bolivianos:
- Real Potosí 1650231:a:6, de copa: la API nunca publicó el once.
- Tomayapo 1645550:b:6: el once no llegó a la ficha.
- Gualberto Villarroel 1645552:a:6: grid corregido después del pitazo.

Que el parte lo sepa de antemano por liga (`onceTardio` / fuente del once) y no lo descubra en el veredicto.

### Para el texto del skill

**C. D3 ❌ que recuperó el empate o remontó.** Son 3 regla_fallo en 3 partidos: Atlético-MG 1492461:a:4 (serie de 2 casos; empató con diez y con el banco), Mainz 1575234:a:2 (serie 0 de 5 y remontó con el 9 del banco) y U. de Concepción 1505578:b:5 (igualó a los 20' y perdió). A estos se suma Remo 1492478:b:6, que igualó y perdió; ahí la lección da por sostenido el COLAPSO.
- Según la escala v1.7, «empata y no remonta» es 🔶, no ❌. En el lado contrario, Westerlo 1558697:a:4, con D3 🔶, no reaccionó en dos casos.
- **Aclaración:** la serie del D3 cuenta por separado «recupera el empate» y «no recupera», y la nota dice cuántos casos son de cada cara. La serie corta (2 casos) se escribe con su n.
- Si se mueve el nivel, va a medir (A7).

**D. El relevo con rodaje que la reducción por zona no ve.** Son 3 regla_fallo en 3 partidos. La fórmula no se toca: el número va a medir y la aclaración es de lectura.
- Millonarios 1650513:a:5: reconversión con llegada; el lateral reconvertido a volante marcó.
- Athletic 1570469:b:3: un titular de otra línea pasó a 9 (Iñaki) y la reducción de ATK fue del 60 %; hizo 3,68 de xG.
- Independiente 1651632:b:3: los reemplazos ya habían jugado juntos.
- A estos se suma Coquimbo 1505573:a:4, donde pesa la zona que pierde piezas del rol y no la que pierde un nombre con relevo.
- **Aclaración**: la regla v1.9 «toda zona en rojo dice quién la cubre» incluye al titular reubicado de otra línea y a la reconversión con minutos en la casilla. Solo para ATK y MID; para DEF, Independiente es un caso suelto.
- Junto con el patrón 3 de lo nuevo: «cubierta» nombra **la pieza que hereda la casilla**, no «la segunda línea» en abstracto (Galatasaray).

### Otro skill (sad-analysis / descarte), 4-5 partidos

El descarte o el ciego leen una salida del EFE como dirección:
- Beveren 1558691:b:3 y Vinto 1645553:b:2: la racha del DT anterior usada con T.54.
- Millonarios 1650513:a:5: el ciego leyó la F3 como dirección.
- Brest 1552830:a:4: la reducción DEF leída como goles.
- Independiente 1651632:b:3: la ausencia cargada entera.

Va a la revisión de sad-analysis («con T.54 la serie del DT anterior no sostiene un descarte»; «la F3 no da dirección»).

## Candidatos a medir (números)

- **EJE-DEBUTANTE confirmado y atacado sin volumen** (7 partidos, §1). Medir el xG concedido con la alerta confirmada contra sin ella; si no se separa, pasa a «confianza» como la F3.
- **EFE-EMPATE-TECNICO disparado por R-KT.2 o T.54 cuando la brecha nace del bloque B** (2 regla_fallo): Paderborn 1575238:a:4 (dos ascendidos de la misma categoría) y Nacional Potosí 1645554:a:5 (DT de reserva con otro plantel, 5-0). Más Trinidense 1632073:a:5 (brecha de E y C2, partido parejo) y Cruz Azul 1651502:b:4 a favor: A6 (`medir_brecha_efe.py`, sin correr).
- **D3 ❌ de serie corta** (patrón C) y COLAPSO + AGRAVANTE: Angers 1552828:a:3 cayó en cascada ante un rival con D3 sin dato (dato para D3-DEGRADADO). Va a A7.
- **B5 🔶 por un solo suplente de impacto**: Racing Santander 1570468:b:2 nombró solo a Villalibre y decidió el triple cambio. Es el cuarto caso con Le Mans y Albion; va a A8. Además, B5 ✅ no remontó con el banco cargado por la copa (Betis 1570463:a:4).
- **Reducción por zona con relevo con rodaje** (patrón D).

## Casos sueltos (< 3 partidos) para seguir

- Palmeiras 1647178:a:4: el efecto del relevo, por su rol de hoy en el carril, no por su perfil.
- Toluca 1651505:a:6: salida anunciada del DT con fuente va en A3. Werder 1575237:a:5: remontadas de la base que el D3 no contó.
- Alverca 1575545:b:2: F3 de MID sin recambio pesa solo si hay que rotar. Mainz–Union 1575234:b:4: EJE cobra con el rematador de área rival en cancha.

## Incidencias de la app

1. **Identidad**: el apodo «Μπένι» no se casó con Bernardo Martins (Kifisia 1593370). → `backend/identidad.py` con su test.
2. **Jev**: solo 3 de 177 lecciones traen `modoFallo` (las tres `lectura`: Palmeiras 1492472:b, Orense 1639839:b y Santa Clara 1575552:b). En los 59 lados con fallo, la etiqueta casi no aparece después del arreglo del 24/11 (2cc1c67): verificar que el reetiquetado corrió. Por la prosa, las tres son del EFE: dos del rehacer y una EJE no_dice.
3. **Cuarentena**: Racing Montevideo 1651250 (DT cruzado entre lados, Chambian/Fossati). La lección del lado a es una baja tomada de una hoja de 10, la misma clase que la v1.7 y que el commit 1e338d0 (01/12) ya ataja.
4. **Grid de la API errado antes del pitazo con DT nuevo** (Chapecoense 1492472, Manchester United 1635735, Zulte Waregem 1558693): lo cubrieron las dos variantes; insumo conocido.
