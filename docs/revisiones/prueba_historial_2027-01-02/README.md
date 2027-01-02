# ¿Sirve que cada regla llegue al ensayo con su historial? — 02/01/2027

> **Estado: PRUEBA CHICA, sin fusionar.** 6 partidos ya jugados, elegidos al
> azar entre los 30 del estudio del 01/01 que no decían «no ir». No se depositó
> nada en la app. Seis partidos no prueban nada: muestran cómo se usa.

## Qué se hizo

Analistas a ciegas (uno por partido y versión) leyeron el parte de antes del
pitazo y las fichas de ese día, y escribieron conclusión, razón y cierre. El
historial solo cuenta lecciones de días anteriores al partido. Un juez que no
sabía quién era quién comparó las 18 razones con los goles y los datos.

- **Sin**: las fichas como llegan hoy.
- **Con**: con el historial, «elegí mirando cómo le fue».
- **Corregida**: con el historial, pero «elegí por el hecho de hoy; el historial
  es para desconfiar». Es la que quedó en la rama.

## Qué salió

| Partido | Sin | Con | Corregida |
|---|---|---|---|
| Manchester United–Forest 2-0 | no | no | no |
| Coventry–Brentford 1-3 | no | no | no |
| Tottenham–Brighton 1-1 | sin datos | sin datos | sin datos |
| Westerlo–Gent 3-2 | no | no | no |
| Anderlecht–St. Truiden 2-2 | no | en parte | en parte |
| Athletic–Betis 2-1 | en parte | en parte | no |
| **Conclusión acertada** | **2 de 6** | **3 de 6** | **3 de 6** |

(¿Se vio en la cancha la razón escrita?) La única diferencia de acierto es
Tottenham–Brighton: el analista sin historial dijo «gana Brighton» y los otros,
«Tottenham no gana».

1. **No mejoró el acierto ni la razón.** Ninguna de las 18 se cumplió entera.
2. **El historial arrastra hacia la regla más citada.** En la primera versión, los 6
   eligieron «atacar al jugador fuera de puesto» (DTP-M2-mismatch-reconvertido;
   16 veces se sostuvo, 1 falló); sin historial fueron 3 de 6. Con la instrucción
   corregida bajó a 4 de 6.
3. **Los números del historial son generosos.** Esa regla de 16 a 1 fue razón en
   13 de las 18 respuestas y nunca se cumplió entera (8 no, 4 en parte, 1 sin
   datos; son solo 6 partidos repetidos). La lección suele decir que la idea era
   correcta, no que el partido se decidió por ahí. Por eso el historial no se
   puede leer como «acierta 16 de 17».
4. **Sí sirvió para descartar.** En Westerlo–Gent y Coventry–Brentford se dejó de
   lado la regla de la racha en su extremo porque venía fallando, y en
   Tottenham–Brighton se declaró que la regla elegida tenía suerte pareja y no
   se la dejó sola.
5. **«Qué se vería» funciona**: el juez pudo desmentir con un gol o un dato 11 de
   las 18 razones. Hoy, con el ensayo suelto, eso hay que interpretarlo.

## Límites

Seis partidos; analistas que no investigan, solo cierran un parte ya hecho, y ese
parte ya venía inclinado; la versión corregida se escribió después de leer las
salidas de la primera (aunque antes del juicio). Las razones y los juicios están en
`razones.json`.
