# DTP v1.10 · tramo 8 (05, 06 y 08/12/2026)

**Insumo:** 137 lecciones de 31 partidos (105 del 05/12, 10 del 06/12, 22 del 08/12). Ninguna de copa nacional (`copa` vacío en las 137) ni en cuarentena: las 137 acreditan. Todas posteriores a la v1.10 (24/11). Clasificación por lección en `clasif_diagnostico-tactico.8.json`, en el orden de la entrada.

## 1. Conteo

| Clase | Total | Sin copa | Copa | Partidos |
|---|---:|---:|---:|---:|
| regla_sostuvo | 80 (58 %) | 80 | 0 | 30 |
| mal_aplicada | 36 | 36 | 0 | 23 |
| regla_fallo | 19 | 19 | 0 | 13 |
| insumo | 1 | 1 | 0 | 1 |
| no_dice | 1 | 1 | 0 | 1 |
| imprevisto · otro_skill | 0 | 0 | 0 | — |

Por veredicto del lado: acierto 46/18/9/1/1 (sostuvo/mal/falló/insumo/no dice), parcial 11/4/0, fallo 23/14/10. En los lados fallados, 23 lecciones son de regla que se sostuvo: el veredicto del lado sigue sin decir si la regla funcionó. **1,9 mal aplicadas por cada regla que falla** (36 contra 19), igual que el 24/11.

| Regla normalizada | n | partidos | sostuvo | mal | falló | otras |
|---|---:|---:|---:|---:|---:|---|
| M5 · veredicto contra lo concedido | 34 | 24 | 20 | 2 | 12 | — |
| M2 · banco ofensivo (ramas, rol, minuto) | 10 | 10 | 7 | 2 | 0 | 1 insumo |
| Checklist del bloque · 5, 6 y vida útil | 10 | 10 | 8 | 2 | 0 | — |
| M3 · costo de rearmar (línea, carril, quién queda atrás) | 9 | 8 | 6 | 3 | 0 | — |
| MECANISMO-ABIERTO | 9 | 9 | 6 | 2 | 0 | 1 no dice |
| M2 · lista de penales | 9 | 9 | 6 | 2 | 1 | — |
| viasGol · otros renglones (1, 4, 7, 8) | 9 | 8 | 5 | 3 | 1 | — |
| M2 · pelota parada (materia y origen) | 6 | 6 | 3 | 3 | 0 | — |
| M2 · duelos por carril y mismatch | 5 | 4 | 5 | 0 | 0 | — |
| M2 · cuánto concede mientras espera (v1.10) | 5 | 5 | 3 | 2 | 0 | — |
| M2 · posesión por rama y perfil del rival | 4 | 3 | 1 | 3 | 0 | — |
| viasGol · renglón 6 y segunda línea (v1.10) | 4 | 4 | 2 | 2 | 0 | — |
| M2 · FAVORABLE en zona escribe quién remata | 3 | 3 | 0 | 3 | 0 | — |
| M2 · veredicto con condición / línea menos favorable | 3 | 3 | 0 | 1 | 2 | — |
| M2 · vía de expulsión | 3 | 3 | 1 | 2 | 0 | — |
| M3 · rearme del doble pivote (v1.10) | 3 | 3 | 2 | 1 | 0 | — |
| Candidato · seguro «sin» persiguiendo | 3 | 3 | 1 | 0 | 2 | — |
| M1 · grid, reconvertido y piezas | 3 | 3 | 1 | 1 | 1 | — |
| M5 · referencia de volumen no viaja | 2 | 2 | 0 | 2 | 0 | — |
| M5 · rama con diferencia numérica | 2 | 2 | 2 | 0 | 0 | — |
| M4 · autopsia | 1 | 1 | 1 | 0 | 0 | — |

**Lo que se sostiene entero o casi:** duelos por carril y su vuelta (5 de 5: Freiburg 1575242:a:3, Union 1575245:a:3, LDU 1639814:a:3), ramas por número (2 de 2), MECANISMO-ABIERTO intra-partido (6 de 6, incluido `sin mecánica` en AEK 1635608:a:3, Feyenoord 1635744:b:3, Sabah 1635749:b:3), banco en todas las ramas (AEK 1635608:a:5, Villarreal 1635749:a:6, Mainz 1575240:b:2, HSV 1575245:b:4), el 9 titular en la base corta de penales (Arouca 1575555:b:4, Başakşehir 1584485:a:6) y la alerta del «estructural no probado» (Nacional 1632074:b:3, IdV 1639814:b:3, Galatasaray 1635608:b:5: los tres no sostuvieron).

## 2. Lo nuevo de la v1.10

- **Cuánto concede mientras espera (M2):** 3 sostuvo, 2 mal aplicadas. Donde se escribió con dirección y zona, describió el partido: Augsburg 1575244:a («volumen parecido al que genera», 1,2 contra 1,05), Viking 1635744:a:4 («una o dos por tiempo», 2,96 contra 2,01), Gladbach 1575241:b:5. Donde se escribió **qué** concedía y no **cuánto**, la etiqueta quedó mal: Real Sociedad 1570482:b:4 (0,76 contra 2,36) y Bremen 1575243:b:2 (1,08 contra 2,38). Y en dos NEUTRO la razón ya decía que concedía y **la etiqueta no lo tradujo** (Başakşehir 1584485:a:5, 2,07 contra 3,33; IdV 1639814:b:5, 1,18 contra 2,66). La regla funciona; falta que lo escrito baje a la etiqueta.
- **Renglón 6, «figurar en otro renglón no saca a nadie de este»:** 2 sostuvo (Braga 1575555:a:4, Feyenoord 1635744:b:4: el lateral nombrado en los dos renglones marcó) y 1 incumplida con el caso exacto de la regla (Bremen 1575243:b: el lateral nuevo, solo centrador, hizo el 0-1). Además, la misma idea **en la otra dirección** falla en otros renglones (patrón B2).
- **Pregunta 5 con el DT de hoy:** un caso, mal aplicado (Alanyaspor 1584484:b:3: «sin dato» con un 5-3-2 de contra del cuerpo técnico de hoy; sostuvo 84 minutos de visita).
- **Rearme del doble pivote (M3):** se cumple. Barcelona 1635626:a:3 lo escribió y pasó por tercera vez seguida (pivote por extremo al 70', empate al 73'); del otro lado, City 1635626:b:4 sacó al pivote amonestado al 50'. Sin concesión, como prevé «vía, no certeza»: Real Oruro 1652888:a:4 e IdV 1639814:b:4 (contenedor del mismo rol). Mal aplicado en AEK 1635608:a:4: escrito solo para una de las dos piezas, salió la otra y el gol llegó a los 4 minutos.
- **Candidato «con la condición sostenida por el propio parte, manda la condición»:** un caso más a favor, Frankfurt 1575243:a:3 (segundo seguido de Frankfurt de local: NEUTRO por la línea menos favorable, 2,38 contra 1,08). Millonarios 1653635:b:6 publicó la línea menos favorable y se jugó la contraria (el obligado no se volcó), sin hecho del parte que la sostuviera: no suma al candidato, pero sí a que la línea menos favorable falla.

## 3. Patrones con material (≥ 3 partidos)

### Para el texto del skill

**T1. M5: el NEUTRO que el volumen resolvió (12 `regla_fallo` en 10 partidos, más 2 por la condición).** Es el mismo fallo de volumen del 24/11. NEUTRO subestimado: Leverkusen 1575241:a, Ameliano 1632075:a:3, Aucas 1639812:a, LDU 1639814:a:4, Mushuc 1639843:b:3, Fenerbahçe 1584485:b:7, Cruz Azul 1653455:a:2, Frankfurt 1575243:a:3, Táchira 1653792:a:3. Sobreestimado: Deportivo 1570479:b, Başakşehir 1584485:a:5, IdV 1639814:b:5, Manta 1639843:a:5. Solo un FAVORABLE de más (Bucaramanga 1653635:a:5, acertó por conversión). Novedad: **en cuatro partidos los dos lados escribieron NEUTRO y el volumen fue claro para uno** (1584485, 1639814, 1639843, 1653792). Hoy no se contradicen por regla, pero es el espejo del «dos FAVORABLE se contradicen»: con dos NEUTRO, la razón de cada uno debería decir por qué el otro tampoco domina. Aclaración sin número; la banda de «parejo» sigue a medir.

**T2. «Figurar en un renglón no saca a nadie de otro», en toda la lista (6 partidos).** La v1.10 lo dijo solo para el renglón 6. Falla en los otros: el enganche de tiro libre y media distancia centró el empate y no estaba en los centradores (Amed 1584484:a:6); el reconvertido escrito como llegada y por su espalda centró el gol (Alanyaspor 1584484:b); el 9 que remata de afuera no estaba en la media distancia (Bucaramanga 1653635:a:4); el central rematador de córner pateó el penal (Tomayapo 1652888:b); el delantero del banco pateó el penal sin ser tercer nombre (Mushuc 1639843:b); la pelota sucia la empujó la segunda línea y no los delanteros nombrados (Universitario 1651629:a:4); el pivote propio, solo recuperador, hizo el gol (Nacional 1632074:b:4). Propuesta: subir la frase del renglón 6 a regla de toda la lista de salida.

**T3. FAVORABLE apoyado en una zona sin quién remata (3 de 3 mal aplicadas):** Leipzig 1575240:a (10 de 18 de afuera; la razón misma decía «no en el área»), Libertad 1632075:b:2 (6 de 11), U. Católica 1639812:b (9 de 12). Más dos veredictos apoyados en que el foco cede (Mainz 1575240:b, 2 de Mayo 1632074:a:5). Regla de la v1.8 escrita; no se cumple.

**T4. Rearme escrito a medias (M3, 4 partidos):** el carril como «dos laterales» (Real Sociedad 1570482:b:3), el cambio del extremo delante del lateral en la rama que administra (IdV 1639814:b:4), el rearme para cuidar la ventaja (Galatasaray 1635608:b:6, empate en el 90+2), el doble pivote con una pieza (AEK 1635608:a:4). Lo que se escribe es una combinación; lo que pasa es otra. Aclarar: el rearme se escribe por rol y para cada pieza que puede salir, no para un cambio supuesto.

### Para la app

**A1. Pelota parada: la condicional sigue saliendo del «cede» propio (3 partidos):** Deportivo 1570479:b:2 (44 % y 11 córners), Carabobo 1653792:b (gol de tiro libre lateral; el rival hizo 15 faltas) y Freiburg 1575242:a:4 (el lateral largo al área no figuraba). Los córners **y las faltas** que concede el rival por sede, en los insumos, cortan esto; el texto ya lo dice desde la v1.9.

**A2. Perfil de posesión y referencia de volumen (4 partidos, 6 mal aplicadas):** posesión de otra sede o sin `n` (2 de Mayo 1632074:a:4 y b:5; Napoli 1635699:a:7, con el 58 % de Brujas citado en el propio parte) y xG de un solo partido (Arouca 1575555:b:3, Amed 1584484:a). Baja de 7 de 7 (24/11) a 2, pero sigue sin cumplirse donde aparece. Mismo pedido: la referencia por sede y DT con su `n` en los insumos.

**A3. Vía de expulsión con una sola pieza (2 partidos, más los 11 del 24/11):** Braga 1575555:a:5 (expulsado el carrilero reconvertido que defendía la vuelta), Real Oruro 1652888:a (roja del volante del carril, sin línea con uno menos). Las amarillas por pieza de toda la línea en los insumos del DTP siguen pendientes.

## 4. Candidatos a medir y casos sueltos

- **Banda de «parejo» del M5** (número): 14 lecciones más en este tramo (T1).
- **Vida útil 55-65 del improvisado** (número): el 5-4-1 de Gladbach se cayó hacia el 80' por tercera vez seguida (Bremen 78', Dortmund 80', Leverkusen 80'), hoy con el arquero (1575241:b:4).
- **Candidato «el seguro sin impide un FAVORABLE persiguiendo»:** 1 a favor (Feyenoord 1635744:b:2) y **2 en contra** (Leverkusen 1575241:a:2: el rival administró sin correr; Táchira 1653792:a:3, con el xG de prensa). Con Dinamarca–Noruega, ya son 3 en contra: el candidato depende de que el rival corra la contra; candidato a reformular o retirar.
- **MECANISMO-ABIERTO entre partidos seguidos:** las dos mal aplicadas son de mecanismo **entre partidos**, no dentro de uno: Leipzig 1575240:a:2 (segundo palo en pelota parada dos fechas seguidas, el cierre lo dejó inactivo) y Táchira 1653792:a (tercer partido de pelota parada lateral, nombrado por reloj, «descuento tardío»). Dentro del partido, 6 de 6. Seguir.
- **El arquero en la quinta línea:** Santa Clara 1575561:a:2, el 0-1 nació del pase del arquero; la pieza nombrada era la pareja.
- **Cambios guardados para el tramo final:** Porto 1575561:b:4 (rearme con el último cambio y lesión después: jugó con diez).
- **La hoja incompleta** (insumo): Benfica 1575559:b:4, Manu entró y asistió sin estar en la hoja capturada.
- **«Arquero que entra al once» como ventaja:** Vinto 1652889:a:2 (7 atajadas); la regla de la v1.3 ya dice que no activa la vía por serlo.

## 5. Incidencias de la app

1. **Once sin rehacer el 06/12:** Cruz Azul–Toluca 1653455 (el once salió 4-3-3 y línea de cinco; «el parte no se rehízo») y Cali–América 1653636 (línea de cinco que la apertura no tenía). Ninguna lección dice `tardio`: verificar si el rehacer corrió ese día. Manta–Mushuc 1639843 sí es `tardio`.
2. **Once capturado antes del depósito y no copiado:** Rayo 1570480:a:4 (14:48 contra 14:52). El aviso contra el once de este partido sigue pendiente.
3. **Volumen sin ficha:** Táchira–Carabobo 1653792 cerró el M5 con xG de prensa (El Nacional) y la ficha sin stats; la regla dice «no evaluable por volumen». Que el veredicto lo marque.
4. **Jev volvió a etiquetar:** 12 lecciones de orden 1 con `modoFallo` (11 `lectura`, 1 `varianza`). De las 11 `lectura`, 2 son de reglas que se sostuvieron (Libertad 1632075:b; Vinto 1652889:a, que perdió por el arquero rival: era `varianza`).
5. Sin lecciones sin parte, sin homónimos y sin problemas de identidad en este tramo.
