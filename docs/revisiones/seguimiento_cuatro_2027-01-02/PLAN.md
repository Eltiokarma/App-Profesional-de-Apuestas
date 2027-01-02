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
