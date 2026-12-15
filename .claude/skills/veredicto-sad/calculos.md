# Lo que calcula el backend en el veredicto

El veredicto no escribe ninguno de estos números: los lee del expediente
(`GET /analisis/cowork/expediente-veredicto/{id}`, en `objetivo`) o de la
respuesta del POST. El backend los recalcula al leer, así que corregir un caso
no deja copias viejas. Casi todo vive en `backend/analisis/veredicto.py`.

| Id | Qué es | Dónde vive |
|---|---|---|
| VER-K-1x2 | El acierto del 1X2: la selección con más probabilidad del pronóstico contra el resultado a 90 minutos. Un empate entre las dos más altas no se desempata a ojo y no cuenta como acierto. | `declarado_1x2` y `objetivo` → `unXDos` |
| VER-K-brier | El Brier de tres resultados, de 0 (perfecto) a 2. No se compara con un Brier binario, como el objetivo del TDE. | `_brier` → `objetivo.brier` |
| VER-K-marcador | El marcador exacto declarado contra el real. | `marcador_declarado` → `objetivo.marcadorExacto` |
| VER-K-ventana | Si cayó gol en la ventana del TDE, con sus goles, los del añadido y las rojas previas. Una ventana relativa al gol no se cobra en minutos del reloj, y sin ficha que cuadre con el marcador queda sin veredicto. | `ventana_a_cobrar`, `ventana_reloj`, `tramos_por_marcador` → `objetivo.tde.bloques[].golEnVentana` |
| VER-K-roto | La clase de la ventana: `roto` cuando el foco ya recibió 3 goles antes de ella, y `rama_abandonada` con el marcador 3 arriba o con la echada del que ya persigue. Ninguna de las dos se cobra. | `clase_ventana` (`recibidos >= 3`) |
| VER-K-rama | La rama del TDE que de verdad se jugó y el desenlace de cada tramo. | `rama_jugada`, `desenlace_del_tramo` |
| VER-K-reventon | Por lado, la burbuja total tal como estaba antes del partido y si el partido la reventó. Es observación, no acierto ni fallo: la tasa por nivel de riesgo se compara con la del backtest en las lecciones. | `reventon_objetivo`, `observado_por_marcador` |
| VER-K-respeto | Si el 1X2 declarado fue a favor de la racha, en contra o neutro (`pronosticoVsRacha`), y si respetó el riesgo (`respetoRiesgo`), que solo se juzga con riesgo alto o muy alto; `null` es «no aplica», nunca un fallo. | `pronostico_vs_racha` |
| VER-K-espina | La espina declarada contra el movimiento real de la K, con la tarjeta del día. | `espina_objetivo`, `tarjetas_partido` |
| VER-K-matriz | Qué escenario de la matriz jugó cada equipo y qué se había escrito para él. | `matriz_objetivo` → `objetivo.matriz` |
| VER-K-familias | Las otras burbujas que el marcador cortó; las grandes o en su récord quedan `porExplicar`. | `familias_objetivo` → `objetivo.otrasFamilias` |
| VER-K-dtp | El cierre objetivo del DTP: goles con su minuto, autor y asistente. | `dtp_objetivo` |
| VER-K-acredita | Si el caso acredita: solo `ciega` con `PRE`. | `acredita` |
| VER-K-mover | Si una lección puede mover números: acredita, sin cuarentena y fuera de copa nacional. | `backend/analisis/lecciones.py` → `puedeMoverNumeros`; `escala.copas_nacionales` |
| VER-K-cuarentena | La cuarentena automática: parte de otra fecha, sin DT declarado o con un DT distinto del que dirigió. | `backend/analisis/lecciones.py` (`_casos`) |
| VER-K-prensa | Qué veredictos llevan reporte de prensa y por qué. | `backend/analisis/prensa.py` |
