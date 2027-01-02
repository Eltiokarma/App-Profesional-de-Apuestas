# ¿El ensayo les da poco peso a las burbujas? · 02/01/2027

Usuario: «Fiorentina casi no perdía en casa, habría que ver sus burbujas. ¿Y por qué
lo vio? Pero igual no frenó». Solo lectura: no cambia pesos, reglas ni skills.

## Respuesta corta

- En Fiorentina–Lazio las burbujas de resultado favorecían a la Lazio, pero traían
  dos frenos: la racha de la Lazio estaba casi en su techo y Fiorentina casi nunca
  pierde dos seguidas en casa. El ensayo los vio y sus reglas no le dejaban usarlos
  para frenar.
- En general, la sospecha tiene base: de 111 partidos con la tarjeta de burbujas en
  contra del elegido, el ensayo la cambió en 76. Que eso cueste derrotas no está
  probado.

## Las burbujas antes del partido (1550251)

«Desde ahí» = las veces que la racha llegó al 90 % de la altura de hoy o más. Algunas
son partidos seguidos de la misma racha, así que pesan menos de lo que parecen.

| Burbuja | Hoy | Máximo previo | Qué pasó después, desde ahí |
|---|---|---|---|
| Lazio, ganando, total | 21,6 (3 partidos) | 38,0 | 12 veces: ganó 6, empató 2, perdió 4 |
| Lazio, ganando, de visita | 21,1 (3) | 39,7 | 5 veces: ganó 2, empató 1, perdió 2 |
| Lazio, sin perder | 19 en total, 11 de visita | 15 y 7 | sin precedente |
| Lazio, goles que anota | 102,9 total; 66,9 de visita | 125,9 y 60,8 | total, 10 veces: siguió 8, se cortó 2; de visita, récord |
| Fiorentina, perdiendo, total | −5,3 (1) | −23,9 | 65 veces: se cortó 46 |
| Fiorentina, perdiendo, de local | −5,3 (1) | −13,7 | 16 veces: se cortó 13 (ganó 8, empató 5, perdió 3) |
| Fiorentina, goles que recibe | 57,9 total; 32,5 de local | 59,6 y 32,4 | 4 veces cada una: en total siguió 3; de local se cortó 3 |

**Hacia dónde apuntaba la app.** Lazio: «sigue ganando», fuerte en total (54 %) y débil
de visita (47 %), riesgo bajo, cerca del techo. Fiorentina: «sigue perdiendo», fuerte en
total (52 %) y débil de local (45 %), riesgo bajo. El riesgo salió bajo en los dos porque
la ventaja de nivel de la Lazio resta 3 puntos. Las de goles decían goles de la Lazio y
goles recibidos por Fiorentina: salió al revés.

**El 79 %.** 190 partidos de local desde septiembre de 2020 (122 de liga, 46 de copas,
22 amistosos): 99 ganados, 51 empatados, 40 perdidos. Esta temporada, 64 % en 11. Contra
rivales de nivel 3 o más, 52 % en 48; de 3,4 o más, 37 % en 19, y la Lazio tenía 3,78.
Después de perder en casa volvió a perder 6 de 39 veces.

## Qué hizo el ensayo

- Escribió las dos: «no se recomienda cargar a que siga» y «de local no pierde el 79 %…
  se nombra y no mueve nada».
- En el número, nada: 47 % a la Lazio, casi lo de la casa (47,8). Su 1X2 ciego decía 52.
- En la conclusión, la racha cerca del techo evitó el «con todo». En el «entraría», nada:
  el porqué no nombra ninguna de las dos.

## Por qué lo vio y no frenó: lo mandan las reglas

- `SAD-6A-perfil-dc-motor`: con cuota, que el rival casi no pierda en casa «solo se nombra».
- `SAD-6B-dc-un-lado` y `SAD-6B-dc-otro-dt`: un solo lado es frecuencia, y con técnico
  nuevo no mueve el 1X2.
- `SAD-6F-no-repetir-app`: el riesgo de la burbuja y el extremo no valen como motivo de
  duda; «si no se ve nada así, es entraria».
- La lista de motivos no tiene «el rival casi no pierde en casa». Cabía en `OTRO`.
- La alerta RIVAL-RESISTE está pedida y no existe (`docs/DEUDA.md`).

Choca con lo ya medido en siete años (REVENTON §15.1): si el rival no pierde el 60 % o
más en su condición, el favorito por nivel deja de ganar 8,5 puntos más de lo esperado
(21.687 partidos, 64 de 73 ligas).

## Los 300 partes (29/11 al 30/12, sin copas)

«En contra» = la tarjeta de la app dice que el elegido sigue perdiendo o que el rival
sigue ganando. «Siguió» = el ensayo escribió lo mismo que la tarjeta.

| Burbujas | N | Perdió | Esperado (cuota) | Ganó / esperado |
|---|---|---|---|---|
| A favor del elegido | 136 | 19 (14 %) | 28,0 | 73 / 77 |
| En contra | 111 | 23 (21 %) | 29,2 | 52 / 54 |
| · el ensayo la siguió | 35 | 5 (14 %) | 9,6 | 18 / 17 |
| · el ensayo la cambió | 76 | 18 (24 %) | 19,7 | 34 / 37 |
| Sin tarjeta clara | 53 | 11 (21 %) | 11,3 | 30 / 29 |

- Cuando la burbuja iba en contra se perdió más que a favor, 21 contra 14 %, pero la
  cuota ya esperaba algo de eso y la diferencia puede ser azar (1 en 9).
- Cambiarla dio 24 % de derrotas contra 14 % siguiéndola: puede ser azar (1 en 5).
- 74 de las 76 cambiadas eran tarjetas débiles. De 7 fuertes en contra cambió 2.
- El ensayo leyó las burbujas a favor de su elegido en 241 de 300; la app, en 136.
- Rival que no pierde el 75 % o más en su condición: 18 partidos, perdió 2, se esperaban
  4,5. En este mes ese aviso no cazó tropiezos.
- Las derrotas por decisión están en la salida de `burb300.py`.

## Para decidir (del usuario)

1. Sumar al seguimiento una quinta variable: la burbuja iba en contra y el ensayo la cambió.
2. Dejar que «el rival casi no pierde en casa» y «racha cerca del techo» sirvan de motivo
   para dudar. Cambia una regla; no se hizo.
