# efe-clasificador v1.12 · tramo 2: lecciones del 29/11 al 03/12/2026

Son 179 lecciones de 110 partidos, todas con la v1.12, que subió el 24/11. Por fecha: 29/11 81 · 30/11 14 · 01/12 30 · 02/12 50 · 03/12 4.
De copa nacional hay 45 lecciones de 30 partidos: 35 de la Copa del Rey y 10 de la DFB Pokal. Hay una en cuarentena, Utrecht 1552235:b:4, por el DT; la clasifiqué igual.
Veredicto del lado: 91 acierto, 71 fallo y 17 parcial.
Clasificación por la prosa: `clasif_efe-clasificador.2.json`.

## Conteo

| clase | total | sin copa | copa |
|---|---|---|---|
| regla_sostuvo | 116 (65 %) | 89 | 27 |
| mal_aplicada | 41 | 27 | 14 |
| no_dice | 12 | 10 | 2 |
| regla_fallo | 7 | 6 | 1 |
| insumo | 1 | 1 | 0 |
| imprevisto | 1 | 0 | 1 |
| otro_skill | 1 | 1 | 0 |

De las 116 regla_sostuvo, 44 vinieron en lados con fallo.
En copa, la proporción de mal_aplicada es casi la mitad más alta: 31 % contra 20 % sin copa. Casi toda sale del rehacer y de la rama con rotación.

| regla (normalizada) | n | partidos | sostuvo | mal_apl. | fallo | no_dice | otras |
|---|---|---|---|---|---|---|---|
| EJE-DEBUTANTE | 44 | 39 | 30 | 5 | 1 | 8 | – |
| F3 (zona, rol de hoy, «cubierta») | 33 | 33 | 19 | 9 | 2 | 3 | – |
| B5 (banco por rol / impacto) | 22 | 20 | 16 | 5 | 1 | – | – |
| Rehacer con el once (B, F, B5, bajas, H) | 16 | 15 | 1 | 15 | – | – | – |
| B6 / arquero / zona GK | 14 | 13 | 12 | 1 | – | – | 1 imprevisto |
| Rama «once alternativo» | 11 | 11 | 7 | 3 | 1 | – | – |
| D3 / COLAPSO EN CASCADA | 7 | 7 | 4 | 1 | 2 | – | – |
| Jerarquía de fuentes | 7 | 6 | 7 | – | – | – | – |
| T.54 / bloque A | 6 | 6 | 5 | 1 | – | – | – |
| C4 | 5 | 5 | 4 | – | – | 1 | – |
| Caja de sensibilidad | 5 | 4 | 5 | – | – | – | – |
| Brecha / misma base | 3 | 3 | 2 | – | – | – | 1 otro |
| D1, G-BLOQUE, bloque E | 6 | 6 | 4 | 1 | – | – | 1 insumo |

## Lo nuevo de la v1.12: ¿se cumplió? ¿funcionó?

**1. EJE-DEBUTANTE anuncia volumen y no la vía: se cumplió y funciona.** Es la regla más tocada, con 44 lecciones, y 30 se sostienen. Casi todas ya hablan en el idioma de la v1.12:
- *Volumen concedido:* Sassuolo 1550213, Deportivo La Coruña 1570465, Dresden 1648358, Brighton 1557488, Manchester United 1557495 y Blooming 1645561.
- *Prosa de la v1.12 copiada:* Bahia 1492481 y Augsburg 1648354.
- *No puesta a prueba:* las 8 no_dice usan la cláusula nueva. Son Tottenham 1557486 (contra diez), OFI 1593371, Boca 1652887, Always Ready 1645561, Granada 1651657, Tenerife 1651667, NEC 1552239 y Cali 1651155. En todas el rival no atacó la línea.
- *Lo tumbaría* (la vía sale de la alerta sola): no pasó. Donde el gol nació en la línea, la lección lo trae con crónica: Fiorentina 1550215, Mönchengladbach 1648353, Almería 1651657 y Levante 1651659.
- *Contraejemplo:* Coventry 1557491 (13 remates, valla en cero).
- *Lo que falla es cerrar la alerta con el once:* va al patrón A.

**2. Condicional sobre la línea, no sobre la pareja: funcionó.** Ninguna condicional cayó por un cambio de nombre. Se escribió sobre la línea y se cerró bien en Aurora 1645555 (descartada con 3 de 4), Huesca y Girona 1651669, Levante 1651659, Cultural Leonesa 1651666, Manchester United 1557495 y Auxerre 1552829.

**3. F3 «cubierta por la segunda línea o por el banco»: se escribió dos veces y faltó nueve.**
- *Se escribió:* Atlético-MG 1492481, con volumen pero de afuera, como dice «sin anuncio no es volumen intacto», y Chelsea 1557490.
- *Faltó* en 9 partidos (ver patrón B). Ninguna lección tumba la cláusula.

**4. C4 con su condición: se cumple y se sostiene.** Hay 4 sostuvo:
- Villarreal 1570464 (amplió el rango), Real Sociedad 1570561 y Real Oruro 1645558 (patrón con el DT de hoy).
- Atlas 1651506: el C4 se repitió en la rama que la nota daba por otra («hoy no protege, persigue»). Advierte que el estado del partido no es una «condición» que excluya el patrón. Es un caso solo.

**5. Arco sin dueño, «otro» con nombre: no se puso a prueba.** No atajó ningún arquero que la caja no nombrara. Los terceros arqueros estaban declarados: PAOK 1593366, Mallorca 1651675 y Mushuc Runa 1639841, donde atajó uno de los dos nombrados.

**6. El freno del recibo (aprobado el 24/11, punto 4 de la propuesta): no está en la app.**
- FUERA-EN-LA-HOJA y EFE-RECOMPUTO-PENDIENTE siguen como `tipo: dato`. Lo confirman `parte.py` (líneas 2250 y 5015) y DEUDA 43: «Sin decidir: el recibo que frena».
- El resultado es el del 24/11: **15 mal_aplicada del rehacer en 15 partidos**, contra 14 en 13 la semana anterior.
- Los arreglos del 01-04/12 afinan el aviso; no bloquean.

## Patrones con material (≥ 3 partidos)

### Para la app

**A. El rehacer con el once queda a medias** (15 partidos, 6 de ellos de copa). La regla está escrita tres veces. Esto es incumplimiento.
- *B y F sin recomputar con la alerta sonando y el once a 22-30 minutos del pitazo (no tardío):* Luqueño 1632078 (otro arquero), Freiburg 1648357, Rayo Majadahonda 1651675 (otro arquero), Mirandés y Leganés 1651671 (rotaron siete y diez) y Como 1550209 (B6 «sin dueño» con Butez en la hoja).
- *B5 con titulares de la hoja (FUERA-EN-LA-HOJA):* Bournemouth 1557481, Toluca 1651506, Liverpool 1557493, Atlético 1570555 y Real Madrid 1570561. En Real Madrid, Camavinga, «banco», hizo el 0-1.
- *Bajas de la hoja que siguen en B y H:* Udinese 1550215 (Zaniolo, el mejor del partido, siguió restando en la zona ATK) y Erzurumspor 1584479.
- *Ni recómputo ni marca de once tardío:* Cádiz 1651665 (once a 19 minutos) y Leipzig 1648351 (tope de las 16:55; F, D1 y H sin rehacer).
- **Pedido:** aplicar lo aprobado. El recibo rechaza el EFE rehecho cuando `efeB5` o `fuera` nombran a alguien de la hoja, o cuando EFE-RECOMPUTO-PENDIENTE sigue activa, salvo la salida declarada «once tardío: EFE sin recomputar».
- Va con la incidencia de DEUDA 44 (09/12): partes del 05/12 cerrados con la alerta activa.

**B. EJE-DEBUTANTE no se cierra con el grid** (7 partidos). Se dejó condicional con el once a la vista en:
- Lyon 1552833 (27 minutos; los dos primeros goles nacieron de errores de esa línea);
- Manchester City 1557477;
- Atromitos 1593368 (la condición escrita se cumplió y concedió cuatro);
- Real Tomayapo 1645559 (29 minutos);
- Rayo Vallecano 1651664;
- Mirandés y Leganés 1651671.

La rúbrica todavía dice «**Pendiente de la app:** correr `parejasNuevas` sobre el once oficial». Era el patrón 2 del 24/11 (4 partidos) y ahora son 7.
**Pedido:** que la app declare o descarte la alerta con el grid, o que avise «EJE-DEBUTANTE sin cerrar».

### Para el texto del skill

**C. F3 de ATK o MID que suena con la zona cubierta** (9 mal_aplicada en 9 partidos, 2 de copa).
- *Con B5 ✅ o un recambio de rol en la casilla y sin la nota «cubierta»:* Monaco 1552833 (Balogun; 2,19 de xG), Nacional Potosí 1645562 (Peña y Villalba, del propio B5; 2,41 de xG), Coventry 1557491 (Thomas-Asante hizo los dos), Panathinaikos 1593368 y Athletic 1651672 (copa, ante una escala inferior).
- *Segunda línea o eje entero, sin escribirlo:* Barcelona 1570465, Bayern 1648352 (copa; goles de Pavlović y Kimmich) y Trabzonspor 1584481 (MID armada con rotables de copa y el medio de liga entero).
- *F3 leída como dirección del 1X2:* Monterrey 1651507 («sube el empate»).
- *Sostuvo sin cobertura:* Crystal Palace 1557479, Universitario 1651628, Brentford 1557489 y Athletico 1492480 (en conversión, v1.10).
- **Qué hacer:** que el chequeo de la nota F3 sea un paso. Antes de anunciar menos peligro, se nombra quién entra en cada casilla, cruzando con B5 y con el rol de hoy.
- **Para la app:** `f1/{id}` ya trae las titularidades por línea. Un aviso del tipo «F3 ATK/MID en rojo con B5 ✅ o recambio con titularidades en la casilla y sin la nota “cubierta”» cerraría la clase, igual que `bancoProbable` cerró el banco.

**D. La rama «once alternativo» no se abre o B5 no la sigue** (5 partidos, 4 de copa).
- *Rama no abierta:* Mushuc Runa 1639841 (con el hecho escrito), Sant Andreu 1651679 (descartada «por relato») y Sestao 1651680 (categoría inferior).
- *B5 ✅ puntuado sobre el banco de impacto que salió titular:* Eibar 1651679 (la v1.11 lo pide condicionado).
- *B5 ✅ apoyado en un partido ante Segunda Federación:* Sabadell 1651678 (la v1.9 dice que un partido no fija B5 alto).
- **Aclarar en el skill:** en copa, la rama va también al equipo de categoría inferior. Con Casa Pia 1647580 del 24/11 son 3 partidos. Sin anuncio, la rama va en dos variantes y no se descarta por la importancia del partido.

**E. B5 🔶 «por falta de evidencia»** (2 partidos más que se suman a la v1.7): Leverkusen 1575230 (Diaby, nombrado por rol, dio el 1-2) y Aston Villa 1557487 (Buendía, suplente). La v1.7 ya dice que «sin impacto documentado» es `sin dato`. Se repite. Basta con recordarlo en el paso B5 del `SKILL.md`.

### Lo que se sostiene sin discusión

- B5 por rol: 16 de 22 (Heerenveen 1552241, Real Sociedad y Sevilla 1570471, Frankfurt 1648355).
- B6 «mide continuidad, no vía» (v1.11): 12 de 14 (Feyenoord 1552237, Rosario Central 1651631, Cartagena 1651668, Mallorca 1651675).
- Jerarquía de fuentes y Duda con su rama: 7 de 7 (Instituto 1651630, Standard 1558695).
- La caja de sensibilidad (5 de 5) y T.54 como rango (5 de 6).

## Candidatos a medir (números)

- **COLAPSO: tasa base de goleada (A7).** Hay dos rupturas con D3 ❌ tras recibir primero:
  - Monza 1550207 (0-4);
  - Eyüpspor 1584478 (1-5, con T.54 y E en 0, el posible agravante).

  Se suman a Angers y San Marino. Real Sociedad 1570561 cayó en cascada con un C4 de patrón. La alerta «no predice la ruptura» y las clasifiqué sostuvo. El número sale del denominador, no de los casos.
- **D3 bajado una franja por la condición con pocos casos:** Leipzig 1575233 remontó un 0-2 de visita y Always Ready 1645556 rescató dos desventajas, con un solo caso del DT. Con Barcelona 1570455 y Cobresal del 24/11 son 4 casos en dos estudios. Mirar si «una franja abajo» se sostiene con menos de 3 partidos en la condición.
- **F3 DEF en rojo que no concede** (NEC 1552239; Albacete 1651656, de copa) y **B5 ✅ que no movió el volumen** (Guabirá 1645559). Son casos sueltos y no mueven nada.

## Casos sueltos (< 3 partidos) para seguir

- D1 con un DT que debuta: la caja del sistema va abierta, «otro sistema» (Estoril 1575550, 3-4-2-1 que ninguna previa daba).
- DT suspendido con su cuerpo técnico: no es un banco nuevo (Santa Fe 1651153). Es el **segundo caso** del candidato v1.10, después de la Universidad de Chile.
- El arquero sin rodaje también es vía de expulsión (Celta 1651660, Bayındır expulsado al 63'): imprevisto.
- Hull 1557479: dos errores con gol de Tzolakis; el próximo parte revisa GK-FALLA-ACTIVA.
- Rama con calendario europeo: mirar la liga tras cada jornada europea (AZ 1552242).
- El E mezcló sedes y no escribió las dos caras (Aston Villa 1557487). La regla v1.9 está: es incumplimiento.
- El D3 de liga leído en copa con once rotado (Ceuta 1651665) va `sin dato`, por la v1.7.

## Incidencias de la app

1. **El freno del recibo aprobado el 24/11 no está implementado** (ver §6 y el patrón A). Es la causa de la clase más repetida.
2. **Jev sigue sin etiquetar.** Solo 1 de las 179 lecciones trae `modoFallo` (Gimnasia 1652887, `lectura`), y por la prosa es insumo. Hay 71 lados con fallo sin etiqueta. Si ya tiene crédito, falta correr `reetiquetar` (DEUDA 43).
3. **El grid corregido después del pitazo** sigue apareciendo:
   - Gimnasia 1652887 (4-3-1-2 → 5-3-2): G-BLOQUE se descartó con el grid malo. Es insumo.
   - También en Rennes 1552836, Antwerp 1558689 y Stuttgart 1648358, sin cambiar la clase.
4. **El bloque A, con DT-VS-BANCO sonando, no se rehízo:** Utrecht 1552235 (Correia, despedido el 22/11; dirigió Otten). Es la lección en cuarentena.
5. **Otro skill:** Santa Fe 1651153:a:6. La espina y el ciego ordenaron por una brecha de 71 contra 68 con T.54 del otro lado. Va a sad-analysis.
6. **Base que da de baja a un titular:** Zaniolo en Udinese 1550215. El rehacer debió corregirlo, pero el dato de la base estaba mal.
7. Sin lecciones sin parte ni casos de identidad.
