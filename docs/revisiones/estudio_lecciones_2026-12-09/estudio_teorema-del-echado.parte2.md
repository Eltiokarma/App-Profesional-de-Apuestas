# TDE v0.1.28 — lecciones pendientes, tramo 2 (partidos del 27 y 28/11/2026)

Insumo: `chunks/teorema-del-echado.2.json`, con 151 lecciones de 48 partidos (22 del 27/11 y 129 del 28/11). Todas se escribieron con la v0.1.28, que subió el 24/11. **No hay copa nacional** en el tramo, así que el total y el «sin copa» coinciden. Clasificadas por la prosa, sin mirar el veredicto ni `modoFallo`. La clasificación por lección está en `clasif_teorema-del-echado.2.json`.

## 1. Conteo

| clase | total | sin copa | copa |
|---|---:|---:|---:|
| regla_sostuvo | 113 (75 %) | 113 | 0 |
| mal_aplicada | 17 | 17 | 0 |
| regla_fallo | 13 | 13 | 0 |
| no_dice | 8 | 8 | 0 |
| insumo · imprevisto · otro_skill | 0 | 0 | 0 |

La proporción es la del 24/11 (75 % sostuvo). El veredicto del lado sigue sin medir la regla: de las 113 `regla_sostuvo`, 50 son de lados con fallo o parcial.

**Por regla × clase** (lecciones; entre paréntesis, partidos distintos):

| regla | n (partidos) | sostuvo | mal apl. | falló | no dice |
|---|---:|---:|---:|---:|---:|
| 61 · salidas, otra vía, cobro por la salida | 25 (23) | 25 | – | – | – |
| 66 · vía del empate, fuerza, minuto, banco | 24 (18) | 20 | 3 | – | 1 |
| 44 (b) · tipología de la rama de ventaja | 23 (22) | 19 | 2 | 2 | – |
| 63 · pieza del seguro y relevo | 16 (15) | 12 | – | 3 | 1 |
| 65 · desenlace y el hecho | 16 (16) | 7 | 8 | 1 | – |
| 44 (f) · siIguala | 9 (8) | 5 | 2 | 2 | – |
| 16 · expulsión | 9 (5) | 6 | – | 1 | 2 |
| 44 (a) · siLeEmpatan | 3 (3) | 2 | – | 1 | – |
| S1 | 3 (3) | 1 | 1 | – | 1 |
| 43 · configuración dual | 3 (3) | 3 | – | – | – |
| ventanas (37, +15 de rama, 75-90, vía 2) | 8 (8) | 6 | – | 2 | – |
| 17 · no testeado | 2 (2) | – | – | – | 2 |
| 50, 18, 20, 23, 24, 46, 14, C3, falsadores, candidato | 11 (11) | 8 | 2 | 1 | 1 |

## 2. Lo nuevo de la v0.1.28: ¿se cumplió? ¿funcionó?

**66 · la vía del empate copiada del DTP rival por renglón: se cumple y funciona.** Hay 11 lecciones `sostuvo` en 11 partidos donde el empate o el gol rival llegó por un renglón copiado y el cierre pudo decir por cuál. Ejemplos: Cali 1651151:a:4 (Ortiz y Pons en el córner), Torino–Lazio 1550214:b:4, Cambuur 1552234:a (dos empates, renglones 1/5/8 y 9), Nice 1552834:a:2, Aston Villa 1557482:b, Stuttgart 1575231:a:2, Cercle 1558690:a, Zulte Waregem 1558693:b (el banco Reyners, gol anulado), Amed 1584480:b:3 y Colo Colo 1505572:a:4. El hueco C6 de la v0.1.27, donde el empate llegaba por titulares que la nota no nombraba, ya no aparece cuando se copia entero.

Donde **no se copió entero**, falló en 3 partidos, todos `mal_aplicada`:
- Racing Montevideo 1651250:a: resumió la vía en dos nombres y uno ya había salido;
- Angers 1552828:a:2: copió el renglón con dos intérpretes y dejó fuera a Abdulhamid, que asistió el 2-2;
- U. Católica 1639811:a:2: omitió «pelota sucia ante Cueva» y el 1-1 fue un rebote en el área.

**63 · el relevo de la pieza con sus amarillas: se cumple y funciona.** Son 12 `sostuvo` en 12 partidos.
- **Relevo del rol y el seguro aguantó:** Petrolero 1645551:a:2, Cali 1651151:a:5 (los dos del doble pivote con amarilla antes del 33'), PSV 1552240:a:2, Charleroi 1558691:a:6 y U. Católica 1639811:a:4.
- **Entró otro rol, el seguro se leyó roto y se concedió:** Lille 1552832:b:3 (88'), Real Madrid 1570470:a:2 (61'), Panetolikos 1593369:b:2 (a los 3') y Zulte 1558693:b:2 (el relevo nombrado llegó tarde).

Las 3 `regla_fallo` de esta regla salen de su borde: el seguro no es solo el pivote. Ver §3.

**50 · RELEVANCIA BAJA «lean las ramas»:** una sola lección, Charleroi 1558691:a:5. El 0-0 llegó vivo al 75' y la regla se cumplió, pero mostró un hueco: no hay rama para el obligado que empuja sin ventaja (§4).

**44 (b) sin C3 como motivo (D3, a la app):** ninguna lección de este tramo usa C3 para elegir la tipología. Santa Clara 1575552:b:2 declaró C3 = 1 como referencia y no como riesgo, y lo hizo bien.

## 3. Patrones con material (≥ 3 partidos)

### Para la app

**A. El hecho del desenlace estaba en el parte y la rama quedó `abierto` (65): 8 `mal_aplicada` en 8 partidos.** Es lo que más se repite del tramo y ya era patrón el 24/11 (6 de 9). Hay dos familias:
- **Hacia `se_rompe`, con el estado del bloque propio según el DTP del mismo parte (5 partidos):** Parma 1550210:b (seguro «sin» y μ 1,95 contra 0,81), Genoa 1550211:b:2 (zaga rearmada), Elversberg 1575236:b:2 (seguro «sin» persiguiendo), Gençlerbirliği 1584483:b:3 (bloque improvisado con vida útil de 55 a 65') y Panetolikos 1593369:b (DESFAVORABLE persiguiendo y zaga rearmada).
- **Hacia `rescata`, con el banco condicionado (3 partidos):** Liverpool Montevideo 1651250:b, La Serena 1505572:b:4 y Le Mans 1552832:a.

En los dos casos el hecho ya lo trae el DTP o `bancoProbable`. Propuesta: el recibo avisa (`DESENLACE-CON-HECHO`) cuando la rama SOB dice `abierto` y el DTP del mismo equipo trae seguro «sin» persiguiendo, bloque improvisado o zaga rearmada, o cuando el banco ofensivo tiene cambios por hacer. Es un aviso y no un bloqueo: la 65 *permite* salir de `abierto` con un hecho, no lo *obliga*. Antes de convertirlo en defecto, ver §4 (Real Madrid 1570470:a).

**B. La copia de `viasGol` del DTP rival es incompleta (66): 3 partidos** (§2). La regla funciona cuando se cumple, y las tres fallas son de copia: un intérprete o un renglón que no pasó. Lo mismo que con `bancoProbable`: que la app rellene la nota de `siMarcaPrimero` con la lista de salida del DTP rival, renglón por renglón con sus intérpretes, o que el recibo avise si falta alguno.

**C. La vía del gol en el cierre sigue sin campo (61): 3 partidos.** Ipswich 1557482:a:4 (córner con fuente), Manchester United 1557484:a (0-3 de córner) y Frankfurt 1575231:b, donde el analista dice que «la app lo lee hoy como se_rompe porque la API marca Normal Goal». El campo de vía por gol aprobado el 31/10 (incidencia 744) sigue pendiente.

### Para el texto del skill

**D. El seguro es más que el pivote (63): 3 `regla_fallo` y 1 `mal_aplicada` en 4 partidos.**
- Colo Colo 1505572:a:3: el relevo del pivote se cumplió, y el seguro que se rompió fue el lateral, cambiado por un volante al pasar a línea de tres.
- Lommel 1558693:a: el pivote tuvo relevo del rol, pero salieron los dos centrales por delanteros.
- Atlético 1570466:b: siguió atacando con el doble pivote rotado (Hjulmand–Barrios) y `sob2` 0 heredado; concedió dos con ventaja.
- Bayern 1575235:b:2: la roja fue de Kimmich, pieza del seguro, y S1 había nombrado solo a dos centrales. Esta es `mal_aplicada`, porque S1 ya incluye al pivote.

Aclaración sin número: si el plan cambia la línea (pasa a tres, entran delanteros por centrales), la rama dice **quién queda atrás**, no solo el pivote. Una pareja del seguro rotada en el once oficial es evidencia para el `sob2` de la rama, que no vale 0 por herencia. Se puede apoyar en `parejasNuevas` del EFE.

**E. El defecto de `siIguala` («sigue empujando») y los motivos de «sostiene el punto»: 4 partidos en contra o fuera de la regla.**
- **El defecto no describió (`regla_fallo`, 2 partidos):** Bucaramanga 1651151:b, obligado con vuelta a cuatro días, retrocedió desde el 80'; Sparta 1552234:b:3, en el segundo 2-2, metió defensor y lateral.
- **Motivo excluido usado igual (`mal_aplicada`):** Aucas 1639809:b:2 escribió «el empate le sirve» y marcó a los 3'.
- **Fuera de la 44 (f) (`regla_fallo`):** Recoleta 1632073:b:2 escribió en `siLeEmpatan` «vuelve al bloque: el punto no le cambia nada» y atacó.

Aclaración: la lista «no son motivo» de la 44 (f) (el empate sirve, la tabla no obliga) vale también para `siLeEmpatan`. El defecto de `siIguala` se sostuvo en 5 partidos (Liverpool M., Lens, Lille, Trinidense, Barcelona SC), así que no se toca. Los dos que retrocedieron quedan como seguimiento.

**F. Lo que se sostiene entero:**
- 61: 25 de 25, con «marcó él» y otra vía bien leídas.
- 44 (b) «sigue atacando» del favorito por μ: 14 de 14, comprobado por la amenaza.
- 66 `ventajaPorFuerza` y minuto: Angers, Stuttgart, Kalamata, Excelsior, Amed, Alverca.
- 16 superioridad «no administra»: Petrolero, Strasbourg, Aucas y Liverpool M. (corto).
- 43 dual: 3 de 3.
- Motivo «plan del DT con fuente»: La Louvière 1558697:b:2 y Alavés 1570470:b.

## 4. Candidatos a medir y casos sueltos

**Candidatos (números o defectos: sin backtest no entran):**
- **Ventana anclada al cambio y no al gol (3 a favor, 1 en contra).** A favor: Atlético GO 1650250:b:2 (gol 19' después del triple cambio que sacó el seguro), Union Berlin 1575234:b (19' después del 9 rival) y Viseu 1575545:a (18' después del 0-1). Viene de la lección del 1570445. En contra: Elche 1570466:a:2, donde contra un favorito que administra el cambio ofensivo no se pagó (disciplina 14). La 45 prohíbe cambiar la unidad de ventana: se mide aparte con los minutos de los cambios del veredicto.
- **Doble golpe (61): 3 partidos más.** Torino 1550214:a (42'→44'), Elche 1570466:a (5'→7') y Barcelona SC 1639809:a:2 (3' después de igualar). León 1651502:a y Elche piden `se_rompe` cuando el primer gol cae muy temprano: es el mismo candidato, más el del defecto por quien persigue.
- **El banco como hecho para `rescata` (65).** Funcionó en Sparta 1552234:b:2 y en los 3 de §3.A. Falló en Real Madrid 1570470:a (bloque de cinco y arquero rival con 6 atajadas). Hay que medir si el hecho separa antes de convertir el aviso de §3.A en defecto. La 65 ya midió que `se_rompe` acierta el 46 %, casi lo mismo que `abierto`.
- **Roja propia empatando antes del descanso (16):** Bayern 1575235:b, con diez y el 73 % de la pelota, no concedió. Es contraejemplo de la referencia 11 de 12. Medir si el dueño de la pelota separa.
- **Defecto del obligado no favorito por μ (44 (b)):** LDU 1639810:b escribió «en su plan» contra el defecto y administró bien con ventaja temprana. Un caso, que suma a lo «a medir» del 24/11 sobre apartarse del defecto con motivo.
- **Ventaja de dos (44 (b)):** Cruz Azul 1651502:b:3 apoyó la ECHADA-VOL en un antecedente con ventaja de uno, y con dos de ventaja no administró. La regla de coincidencias ya pide el mismo marcador; falta que la rama diga con cuál vale.

**Casos sueltos (< 3 partidos):**
- El 0-0 tardío del obligado, sin rama (Charleroi 1558691:a:5).
- El gatillo de SOB escrito con nombres y no con el hecho (Beveren 1558691:b, `mal_aplicada` de la 18; el ejemplo del skill ya dice «segundo 9 o laterales arriba»).
- El falsador de la echada escrito por cambios y no por la amenaza (Iraklis 1593369:a:2).
- La vía escrita de la rama SOB que no incluye la pérdida en salida presionada (Moreirense 1575552:a:3).
- El relevo de rol que no evitó el gol con tres atacantes frescos (Coventry 1557483:b, `no_dice`).
- El gol del añadido tras relevar al pivote (Chivas 1651504:b:2; candidato ventana 90+).
- Rachas de concesión en el añadido (Trinidense 1632073:a:2: segunda fecha seguida).

## 5. Incidencias de la app

1. **Cuarentena por DT cruzado:** Racing Montevideo–Liverpool Montevideo 1651250, 5 lecciones. El parte pone a Chambian en el lado a y a Fossati en el b, y el banco del partido al revés. Hay que verificar si el parte invirtió los DT o si la app leyó el banco del otro lado (`backend/identidad.py` o la asignación local/visita).
2. **El campo de vía por gol sigue pendiente (61, incidencia 744):** 3 partidos donde un córner con fuente se lee `concedio`/`se_rompe` (§3.C).
3. **Jev volvió a etiquetar,** pero poco: 12 de 151 lecciones (11 `lectura`, 1 `tde`), todas de lados con fallo o parcial. De las 11 `lectura`, 4 son lecciones donde la regla se sostuvo: Cambuur 1552234:a, Manchester United 1557484:a, Frankfurt 1575231:b y Viseu 1575545:a. Sigue sin servir para cruzar.
4. **Sin lecciones sin parte ni homónimos** en este tramo.
