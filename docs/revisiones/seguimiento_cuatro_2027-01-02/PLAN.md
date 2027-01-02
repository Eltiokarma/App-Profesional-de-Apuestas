# Seguimiento de cuatro variables · plan escrito antes de mirar

Usuario, 02/01/2027: «Sí, mide las cuatro». Aprobado: **medir**. No aprobado:
cambiar pesos, reglas o skills, ni pasar nada a main. Sale de
`estudio_fallos_doble_2027-01-02/`, donde las cuatro quedaron flojas.
Este plan se commiteó antes de contar un solo partido nuevo.

## Qué se cuenta

- Partidos con el parte cerrado y la cuota sellada en el parte (`vsMercado`), del
  30/12 en adelante, que **no** están entre los 300 del estudio
  (`estudiados.json`) y que **no** son Fiorentina–Lazio (1550251): ese inspiró
  una de las cuatro y va aparte. Copas nacionales, aparte.
- Elegido: el lado con más probabilidad en nuestro 1X2 (empatados, la visita, igual
  que en el estudio).
- **Perdido**: el elegido perdió (falló la doble oportunidad). **Esperado**: la suma
  de lo que la cuota le daba al rival.

## Las cuatro (definición del estudio, sin cambios)

| | Variable | Dónde se lee en el parte | Qué se espera |
|---|---|---|---|
| 1 | El rival tiene la defensa improvisada | bloque del DTP del elegido: `calculado.bloqueRival.clase` = `improvisado` | pierde **más** de lo esperado |
| 2 | Muchas bajas del elegido | `disponibilidad.ipNivel` del elegido = `rojo` | pierde **más** |
| 3 | Contexto raro | `CONTEXTO-RARO` entre los motivos de «entrar» | pierde **más** |
| 4 | La lectura contradice al número | `LECTURA-CONTRA-EL-NUMERO` entre los motivos de «entrar» | **no** pierde más: frena de gusto |

La 3 y la 4 solo existen cuando el parte dudó o no entró: «entraría» va sin motivos.

## Cuándo se decide

**160 partidos nuevos con la variable presente**, cada una por su cuenta. Con esos se
ve, 8 veces de cada 10, una diferencia de 10 puntos (perder 32 % donde la cuota
esperaba 22 %), con 1 de 80 de falsa alarma por variable (1 de 20 entre las cuatro).
Una diferencia menor no se ve con este tamaño.

- **1, 2 y 3**: se propone el cambio si perdió más de lo esperado por 2,24 desvíos o
  más (unos 12 partidos de más en 160). Si no, se deja como está.
- **4**: se propone que frene menos si queda descartado que pierda 10 puntos más (en
  160, hasta unos 4 partidos por encima de lo esperado). Si no, se deja como está.
- **Antes de los 160 no se concluye**, aunque el conteo parcial impresione. Se mira
  cuando se quiera, pero se decide una sola vez, con los primeros 160.
- El cambio siempre lo decide el usuario.

Al ritmo del estudio (300 partidos en 32 días): la 2 y la 4, unos dos meses; la 1,
dos meses y medio; la 3, unos seis meses.

## Dos más, agregadas el 02/01/2027

Usuario: «Dale, continúa, por favor», a la pregunta de sumarlas. Salen de
`estudio_burbujas_2027-01-02/` y `prueba_frenos_2027-01-02/`. Se escribieron sin ningún
partido nuevo contado (0 al agregarlas). Mismos partidos, mismo elegido, copas y
Fiorentina–Lazio aparte.

| | Variable | Dónde se lee en el parte | Qué se espera |
|---|---|---|---|
| 5 | La burbuja iba en contra y el ensayo la cambió | `reventonCalculado.{lado}.espinaTarjeta.lectura` dice que el elegido no sigue ganando (`negativa` o `cero`) o que el rival sigue (`positiva`), y `espina.{lado}.lectura` dice otra cosa | pierde **más** |
| 6 | Los dos frenos a la vez | racha + del elegido con `extremo.activo` o `extremo.cerca` (familia total), y el rival de local con `perfilDc.noPierde` ≥ 0,75 en 30 partidos o más | pierde **más** |

- **La 5 se decide con 160**, con la misma regla que 1, 2 y 3. Salió en 76 de 300: unos
  dos meses y medio.
- **La 6 se decide con 45**, con el mismo corte de 2,24 desvíos. Es muy rara: 0 en los 300
  partes y 21 en 1.590 partidos viejos con cuota. Con 160 tomaría más de tres años. Con 45
  solo se ve una diferencia grande, de unos 20 puntos (43 % contra 23 %), y aun así toma
  cerca de un año. Una diferencia menor no se va a ver.
- Con seis variables, la falsa alarma de alguna sube a 1 de 14.

## Cómo se repite

```bash
python docs/revisiones/seguimiento_cuatro_2027-01-02/cuenta.py
```

Solo lee (`SAD_API_BASE`, `SAD_TOKEN_COWORK` del entorno). Guarda lo contado en
`partidos.json` para no volver a bajarlo. Si un skill cambia cómo se calcula alguna
de las cuatro, se anota acá la fecha y se cuenta aparte.

## Conteos

- **02/01/2027, 17:30 UTC aprox.**: 0 partidos nuevos. Hay 11 jugados sin cerrar
  (más Fiorentina–Lazio); entran cuando la corrida de veredictos los cierre.
  Faltan 160 en cada variable. Copas: 1 (Felgueiras–Estrela).
  Antes se comprobó que `cuenta.py --prueba` da las mismas cifras del estudio.
- **02/01/2027, al sumar la 5 y la 6**: 0 partidos nuevos; faltan 160 y 45. `--prueba` repite las cifras de los 300 (la 5: 76, 18 perdidos).
