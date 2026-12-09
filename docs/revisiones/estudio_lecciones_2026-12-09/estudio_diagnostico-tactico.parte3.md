# DTP v1.10 · lecciones pendientes, tramo 3 (28 y 29/11/2026)

**Insumo:** 162 lecciones de 42 partidos (92 del 28/11, 70 del 29/11). **Ninguna es de copa nacional**: total y «sin copa» coinciden. Cinco lecciones (ADO Den Haag–Utrecht 1552235) vienen con **cuarentena automática** por DT del parte distinto del que dirigió (lado b: «Anthony Correia» en el parte, «Mark Otten» en el banco); se clasificaron igual y se marcan. Todas posteriores a la v1.10 (24/11). Clasificación por lección en `clasif_diagnostico-tactico.3.json`, en el orden de la entrada.

## 1. Conteo

| Clase | Total (162) | Sin copa (162) | Copa |
|---|---:|---:|---:|
| regla_sostuvo | 87 (54 %) | 87 | 0 |
| mal_aplicada | 45 | 45 | 0 |
| regla_fallo | 25 | 25 | 0 |
| insumo | 4 | 4 | 0 |
| imprevisto | 0 | 0 | 0 |
| otro_skill | 0 | 0 | 0 |
| no_dice | 1 | 1 | 0 |

Proporción como en el 24/11 (55 % sostuvo): **1,8 mal aplicadas por cada regla que falla** (45 contra 25), y 20 de las 25 que fallan son del M5.

| Regla normalizada | n | partidos | sostuvo | mal aplic. | falló | insumo | no dice |
|---|---:|---:|---:|---:|---:|---:|---:|
| M5 · veredicto contra lo concedido | 45 | 32 | 24 | 0 | 20 | 1 | 0 |
| M2 · viasGol (renglones 1-8) | 15 | 12 | 13 | 2 | 0 | 0 | 0 |
| M3 · rearme y quién queda atrás | 15 | 15 | 7 | **8** | 0 | 0 | 0 |
| M2 · veredicto de rama (vía, quién remata) | 10 | 10 | 8 | 1 | 1 | 0 | 0 |
| M2 · duelos por carril y mismatch | 8 | 7 | 5 | 3 | 0 | 0 | 0 |
| Checklist · pregunta 6 y vida útil | 8 | 8 | 7 | 0 | 1 | 0 | 0 |
| M2 · banco ofensivo (renglón 9) | 8 | 8 | 7 | 0 | 0 | 1 | 0 |
| M2 · lista de penales | 8 | 7 | 4 | 2 | 2 | 0 | 0 |
| M2 · vía de expulsión | 6 | 6 | 0 | **5** | 1 | 0 | 0 |
| M2 · renglón 6 / el reconvertido ataca | 6 | 6 | 1 | **5** | 0 | 0 | 0 |
| Estado de marcador · posesión y perfil | 5 | 5 | 0 | **5** | 0 | 0 | 0 |
| M1 · grid de la ficha / rehacer | 5 | 4 | 1 | 4 | 0 | 0 | 0 |
| MECANISMO-ABIERTO | 4 | 4 | 4 | 0 | 0 | 0 | 0 |
| Ramas por número | 4 | 3 | 4 | 0 | 0 | 0 | 0 |
| M2 · pelota parada con materia | 3 | 3 | 0 | 3 | 0 | 0 | 0 |
| Resto (quinta línea 2, «cuánto concede» 2, once tardío 2, otras 6 sueltas) | 12 | — | 2 | 7 | 0 | 2 | 1 |

Se sostienen enteras: **MECANISMO-ABIERTO** (4 de 4: Gaziantep 1584480:a:3, Oriente 1645554:b:4, Grêmio 1492473:b:3, Concepción 1505574:a:6, con la reserva y el «no viaja» bien aplicados), **ramas por número** (HSV, Nublense, Como–Juventus), el **banco en todas las ramas** (Iraklis 1593369:a:4, Nacional Potosí 1645554:a:2, Vasco 1492470:b, La Calera 1505578:a, Roma 1550207:a:3) y la **vida útil como techo** (Schalke 1575238:a:3, Samsunspor 1584483:a:3, Monza 1550207:b:2).

## 2. Lo nuevo de la v1.10: ¿se cumplió? ¿funcionó?

- **Rearme del doble pivote o del contenedor (M3).** Donde se escribió, funcionó: IdV 1639811:b:2 («si sale Alcívar, queda Ochoa»; salió al 42' y no concedió más). Pero **se incumplió en 4 partidos**, con gol en el tramo en los cuatro: Guabirá 1645553:a:2 (0-2 al 79'), Atlético-MG 1492470:a:4 (lateral y pivote al descanso), Concepción 1505574:a:5 (doble cambio al 35', goles al 38' y 43'), O'Higgins 1505575:b:2 (sale Avilés al 79', 1-1 al 82'). Con el «quién queda atrás» de la v1.8 (Botafogo 1492471:a:2, Vitória 1492479:a:4, Real Potosí 1645552:b:3, ADO 1552235:a:3) son **8 partidos de M3 sin quién queda de seguro**. La regla describe lo que pasa; lo que falla es escribirla.
- **Renglón 6, «figurar en otro renglón no saca a nadie de este».** Un caso exacto de la frase nueva incumplida: Vitória–Santos 1492479:a:2 (Baralhas, nombrado solo como contenedor, hizo el 1-1). Con los que llegan sin estar en el renglón (Vinto 1645553:b:4: el pivote y el lateral; O'Higgins 1505575:b:3: el lateral del carril como centrador; Kalamata 1593370:b:2: el volante que cabeceó; Huachipato 1505577:b:3: el central) son 5 partidos. **La frase no cortó el patrón**, como se predijo el 24/11: hace falta la app.
- **«Cuánto concede mientras espera».** 1 sostuvo (Amed 1584480:b:2: «de visita concede no poco», 23 remates en contra), 1 mal aplicada (Santos 1492479:b, FAVORABLE por nivel, parejo por volumen y sin la línea). Y un **hueco de alcance**: Vélez 1651632:a fue un NEUTRO apoyado en sus vías contra un bloque (no en el nivel ni en la contra), concedió 2,69 contra 1,37 y la regla no lo cubría. Independiente 1651632:b es el espejo: escribió lo que concedía y no lo que generaba, y subestimó.
- **Pregunta 5 con el DT de hoy** y el candidato «la condición sostenida por el parte»: ninguna lección los pone a prueba.

## 3. Patrones con material (≥ 3 partidos)

### Para la app

1. **La vía de expulsión sigue sin la línea entera: 5 mal aplicadas en 5 partidos**, y en los cinco la roja fue de una pieza no nombrada: Bayern 1575235:b:3 (Kimmich, contenedor del seguro, en `m2.piezas`), Barcelona SC 1639809:a:4 (el central y el relevo que entró), Villarroel 1645552:a:3 (el lateral del duelo), Palestino 1505571:b:2 (el pivote reasignado, amonestado al 4'), Ñublense 1505576:a:3 (el extremo del carril). La regla lo pide desde la v1.8; las amarillas siguen solo en la tabla F1. **Que `m2.piezas` y la línea del duelo traigan sus amarillas en los insumos del DTP, y que el recibo avise cuando una pieza del seguro no figura en la vía de expulsión.**
2. **M3 sin quién queda de seguro** (8 partidos, §2). El rearme se escribe en el 65-80 y llega antes (Real Potosí: central amonestado al descanso). Aviso en el recibo: rama sin `quienQuedaAtras` tras cambiar a un central, a un lateral o al contenedor.
3. **Grid no copiado con el once a la vista** (4 partidos): Samsunspor 1584483:a:3 (rehecho, siguió con Niasse de central cuando el grid lo ponía de pivote), Bragantino 1492476:b:4 (4-2-3-1 sobre un grid 4-3-3), Concepción 1505574:a:4 y U. de Chile 1505574:b:2 (doble pivote y carrilero leídos de la señal del XI). Sigue pendiente la lectura del grid en los insumos del rehacer.
4. **Perfil de posesión: 5 de 5 mal aplicadas en 5 partidos**: Arouca 1575546:a (adjetivo con DT nuevo), Moreirense 1575552:a:2 (promedio de temporada), Vélez 1651632:a:2 (etiqueta «de visita cede»), La Calera 1505578:a:2 (mezcla de sedes), Napoli 1550213:b (37 % contra el City). Todo lo que la v1.9 ya excluye por nombre. Mismo diagnóstico que el 24/11 (7 de 7): falta el perfil por sede, DT y `n` en los insumos.
5. **Pelota parada sin la materia del cruce** (3 partidos): Stuttgart 1575231:a:4 (condicionada a la posesión), Sassuolo 1550213:a:2 (principal por la media propia; el cruce dio 1 córner contra 10), Mirassol 1492477:a (condicional promovida a palanca de la matriz). Faltan los córners concedidos en los insumos.
6. **Renglón 6 y el reconvertido que ataca** (5 + 2 partidos): además de los del §2, Universidad de Concepción 1505578:b y Utrecht 1552235:b:2 (lateral reasignado leído solo por su espalda: marcó / asistió). Cruzar los titulares de banda y de segunda línea del grid contra el renglón 6, y los reasignados del M1 contra las `viasGol` del foco.

### Para el texto del skill

1. **El M5 sigue siendo la única regla que falla en volumen: 20 `regla_fallo` en 16 partidos**, pero ahora **domina la subestimación**: 12 veredictos por debajo de lo generado (Vitória 1575553:a:2, Kifisia 1593370:a, Macará 1639810:a:3, Villarroel 1645552:a:5, Independiente 1651632:b, Atlético-MG 1492470:a:5, Botafogo 1492471:a, Vitória 1492479:a:3, U. de Chile 1505574:b:3, La Calera 1505578:a:3, Elversberg 1575236:b:4, Recoleta 1632073:b:4) contra 8 de más (Estrela, Amed, Trinidense, Real Potosí, Vélez, Bahia, A. Italiano, Utrecht). Varios son los dos lados del mismo partido (Botafogo–Bahia, Vélez–Independiente, Villarroel–Real Potosí). Es la banda de «parejo» del 24/11: va a medir. Sin número, el texto puede decir que el NEUTRO no es el refugio cuando el M2 ya nombra una ventaja de un lado.
2. **La media distancia como vía principal choca con el M5** (4 partidos): la v1.7 la declara «vía principal del que tiene la pelota» contra un bloque bajo, y el M5 cuenta el volumen donde se remata. Trinidense 1632073:a:3 (FAVORABLE con 13 de 19 remates de afuera; 1,15 contra 1,25), Bayern 1575235:b:4 (10 de 11 de afuera), Athletico 1492477:b:3 (8 de 13), Millonarios 1651152:a:4. Aclaración sin número: **la media distancia es vía, pero sola no sostiene un FAVORABLE**; la rama escribe quién remata dentro del área (la regla del FAVORABLE por zona, extendida a la vía de afuera).
3. **El alcance de «cuánto concede»** (Vélez, §2; con Santos y U. de Chile, 3 partidos donde el veredicto no dijo lo que dejaba o lo que generaba): extender la línea a **todo veredicto**, no solo al apoyado en el nivel, la contra o la transición.

## 4. Candidatos a medir y casos sueltos

**A medir (números):** la banda de «parejo» del M5 (20 casos nuevos, ahora inclinados a subestimar); la **vida útil 55-65 del improvisado** (Union 1575234:b:2 sostuvo hasta el 85' y se rompió con la entrada del 9, no por el reloj; contra Schalke, Samsunspor y Monza, rotos antes).

**Casos sueltos (< 3 partidos):**
- *El seguro «sin» frena conceder, no generar*: Elversberg 1575236:b:4 (DESFAVORABLE por el seguro «sin», parejo en volumen). Se suma al candidato abierto «el seguro sin impide un FAVORABLE persiguiendo» como caso en contra.
- *El mismatch con la vía nombrada no subió la rama*: Paderborn 1575238:a:2 (5,41 de xG contra 1,28) y Udinese 1550215:a (duelo central). La regla de la v1.8 ya lo dice: mal aplicada, 2 partidos.
- *Lista de penales*: un veterano del doble pivote fuera de la lista con la base corta (Estrela 1575553:b) y un tercer titular con el de la base en el banco (Aucas 1639809:b:3); mal aplicadas, el 9 del banco (Barcelona SC 1639809:a:3) y el 9 titular (Coritiba 1492474:a:2).
- *Vía de expulsión del atacante que disputa el centro*: Millonarios 1651152:a:5 (la roja de Contreras en el duelo aéreo). Un caso.
- *Centros sin centrador*: Fiorentina 1550215:b:2, FAVORABLE persiguiendo por centros con un 4-3-3 de extremos cerrados y sin lateral que llegue.
- *Quinta línea con pareja nueva y presión alta*: ADO 1552235:a y Moreirense 1575552:a, mal aplicadas.
- *«AMBIGUO» como veredicto del M2* (ADO–Utrecht 1552235): no es etiqueta de la lista; que el recibo lo rechace.

## 5. Incidencias de la app

1. **Identidad: Tomás Palacios (central) fundido con Tiago Palacios** en el banco de Estudiantes (1647178:b:3): el defensor que entró al 67' y tuvo la ocasión más clara no figuraba en la lista. Va a `backend/identidad.py` con su test.
2. **DT del parte distinto del que dirigió**: ADO–Utrecht 1552235, lado b («Anthony Correia» en el parte, «Mark Otten» en el banco). La cuarentena saltó; la lección 1552235:a:2 muestra el efecto en el otro lado (perfil de balón de Utrecht medido con el DT anterior). La cuarentena debería alcanzar también a las lecciones del lado que usó el perfil del rival.
3. **Grid o formación corregidos después del pitazo** (4 partidos): Panetolikos 1593369:b:3, Huachipato 1505577:b:4 (y U. Católica 1505577:a:3), Viseu 1575545:a:2, Villarroel 1645552:a:4. Las lecciones lo leen bien como apertura caída.
4. **Jev vuelve a etiquetar, poco**: 10 lecciones con `modoFallo: lectura` (28-29/11), contra cero desde el 21/11. De las 10, 5 son mal aplicadas, 4 regla falló y 1 la regla se sostuvo (Coritiba 1492474:a): la etiqueta sigue sin separar «no se cumplió» de «la regla no describió».
5. Ninguna lección sin DTP depositado en este tramo.
