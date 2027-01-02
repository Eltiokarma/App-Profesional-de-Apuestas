# Prueba de dos frenos sobre partidos viejos · resultado

Definiciones y criterio: `PLAN.md`, commiteado antes de mirar. Números completos:
`salida.txt`. No cambia reglas, pesos ni skills. Fiorentina–Lazio queda fuera.

## Respuesta

**Ninguno de los dos conviene como motivo para dudar.**

- **Racha cerca del techo**: no avisa en ningún grupo. Con 2.407 casos viejos el elegido
  perdió 24,0 % y se esperaba 24,0 %.
- **El rival casi no pierde en casa**: avisa solo cuando el elegido sale del nivel a secas,
  sin cuota (+6,4 puntos, 3.794 casos). En los partidos con cuota y en nuestros partes no.
  No cumple la condición 3 del plan.

## Fallos evitados contra aciertos perdidos (doble oportunidad)

| Grupo | Freno | Frena | Evita | Quita | Al azar evitaría | Pierde / esperado |
|---|---|---|---|---|---|---|
| 300 partes | techo | 32 | 4 | 28 | 6 | 12,5 / 21,7 % |
| | casa, historial 75 % | 11 | 2 | 9 | 2 | 18,2 / 26,3 % |
| | casa, temporada 75 % | 29 | 3 | 26 | 5 | 10,3 / 22,8 % |
| | cualquiera de los dos | 43 | 6 | 37 | 8 | 14,0 / 22,9 % |
| Viejos con cuota (1.590) | techo | 144 | 23 | 121 | 32 | 16,0 / 19,8 % |
| | casa, historial 75 % | 180 | 41 | 139 | 40 | 22,8 / 25,2 % |
| | casa, temporada 75 % | 174 | 43 | 131 | 38 | 24,7 / 24,4 % |
| | cualquiera de los dos | 303 | 57 | 246 | 67 | 18,8 / 22,8 % |
| | los dos a la vez | 21 | 7 | 14 | 5 | 33,3 / 23,2 % |
| Viejos sin cuota (23.039) | techo | 2.407 | 577 | 1.830 | 607 | 24,0 / 24,0 % |
| | casa, historial 75 % | 3.794 | 1.416 | 2.378 | 957 | 37,3 / 30,9 % |
| | casa, temporada 75 % | 3.225 | 1.072 | 2.153 | 813 | 33,2 / 33,1 % |
| | cualquiera de los dos | 5.668 | 1.808 | 3.860 | 1.430 | 31,9 / 27,8 % |
| | los dos a la vez | 532 | 184 | 348 | 134 | 34,6 / 31,0 % |

«Al azar evitaría» reparte el freno entre todos los partidos, y el de la casa solo cae en
elegidos de visita, que pierden más. Contra esos: 1.221 sin cuota y 44 con cuota.

## Lo que se pidió mirar

- **Entraría** (39, 1 fallo): el techo frena 4, evita ese fallo (Juventus–Monza) y quita 3
  aciertos; la casa por historial frena 1 y quita 1. Son muy pocos para decidir.
- **Temporada contra historial largo**: el largo avisa más. La temporada sola no avisa ni
  sin cuota (+0,2). Con las dos, +2,8, menos que el historial solo.
- **El historial largo contra lo que ya había salido**: confirma que el techo no avisa. En
  la casa lo contradice a medias: con el nivel solo sí avisa; con nuestro elegido, no.
- **Los dos a la vez**, que era el caso de la Lazio: es la única pista. 7 derrotas en 21 con
  cuota (se esperaban 4,9) y +3,6 puntos en 532 sin cuota, con el intervalo tocando el cero
  (−1,0 a +8,1). No hubo ninguno en los 300 partes. No alcanza para decidir.

## Límites

Los viejos con cuota son solo del 11/10 al 20/12/2026: la app no guarda cuotas anteriores por
esta vía. Son 548 equipos del padrón. El cálculo del techo se comprobó contra el que los
partes traen sellado: coincide en 300 de 300. Se miraron 7 cortes en 3 grupos, así que alguno
puede salir por azar.
