# Línea de base de los partes antes de la reorganización de los skills (DEUDA 51)

Medido el 15/12/2026, entre las 00:50 y las 02:10 UTC, contra la API de
producción, con el token acotado de Cowork. El repo estaba en el commit
`ce02b9611c6b85b6265c2d90a7de7db4dedcdc7b`. Los números crudos están en
`LINEA_DE_BASE.json`, en esta misma carpeta.

Este documento fija cómo se comportan hoy los partes, para compararlos
después, en la etapa 5, con los que escriban los skills nuevos. No cambia nada
de la app y no interpreta los números como mejores o peores: solo los deja
registrados con el método que los produjo, para que la medición de después se
pueda repetir igual.

## 0. Qué se midió y cómo

**La ventana.** Son los partes de los partidos jugados entre el 15/11/2026 y
el 15/12/2026, por la fecha UTC del partido. La API no tiene un endpoint que
liste los partes, así que la lista se armó así: para cada día se pidió
`GET /fixtures?fecha=D&limit=500` y luego `GET /analisis/cowork/marcas?ids=…`,
que devuelve solo los fixtures que tienen parte. Un parte de un fixture que
`/fixtures` no devuelva habría quedado fuera, y el método no puede descartar
que haya alguno.

**Las fuentes de cada número:**

| Qué | Endpoint |
|---|---|
| El parte, sus alertas, el veredicto, el 1X2 ciego y el once | `GET /analisis/cowork/{fixtureId}` |
| El recibo sellado del depósito | `GET /equipos/{equipoId}/cadena?limit=30`, campo `apertura.reciboAlCongelar` |
| La cuota prepartido | `GET /cuotas/{fixtureId}/historial` |
| Las lecciones por skill | `GET /analisis/cowork/lecciones?resumen=true&limite=2000` |
| El espejo del ciego | `GET /analisis/cowork/ciego/espejo` |

**Una advertencia que vale para todo el documento.** El GET del parte
**recalcula las alertas al leer**, con el once oficial y el resultado que ya
están en la base. Por eso, las alertas de un partido jugado dicen lo que la app
ve hoy, no lo que el recibo le dijo al analista cuando depositó. El recibo del
depósito (`faltan`, `rechazos`) **no se guarda** en el parte: solo viaja en la
respuesta del POST. Lo único que queda guardado de él son las marcas que el
backend sella en la apertura del DTP (sección 3).

**Un hueco en la serie.** Entre el 06/12 y el 13/12 casi no hay partes: 3 el
06/12, ninguno el 07/12, 10 el 08/12, 2 el 09/12 y ninguno del 10/12 al 13/12.
El 14/12 vuelven a aparecer (8). No se investigó la causa. La comparación de la
etapa 5 debe tenerlo en cuenta, porque la mayor parte de la muestra es del
15/11 al 05/12.

## 1. Cuántos partes hay y cuántos tienen veredicto

En la ventana hay **533 partes**, y **525 tienen veredicto (98,5 %)**. Los 525
veredictos son de población `ciega` + `PRE`, es decir, todos acreditan. De los
8 partes sin veredicto, 7 son de partidos terminados el 14/12 que todavía no se
habían cerrado y 1 estaba en juego al medir (1656691, U. Católica–Everton).

De los 533, 62 son de una copa nacional (con la regla de
`escala.es_copa_nacional`). Esos partes se analizan, pero quedan fuera de las
métricas de Aprendizaje y del espejo del ciego.

| Concepto | Partes |
|---|---:|
| En la ventana | 533 |
| Con veredicto | 525 |
| Sin veredicto | 8 |
| De copa nacional | 62 |

## 2. Los avisos del recibo: con qué frecuencia aparece cada código

### 2.1 Alertas `tipo: dato`

Esta tabla cuenta, para cada código, en cuántos partes aparece al menos una
vez, con las alertas del GET de hoy. En total hay 2.245 alertas `dato`, una
media de 4,2 por parte, y solo 11 partes no tienen ninguna.

| Código | Partes | Fracción | Apariciones |
|---|---:|---:|---:|
| EFE-EMPATE-TECNICO | 359 | 67,4 % | 359 |
| DTP-REHACER | 314 | 58,9 % | 456 |
| FAMILIA-RECORD | 248 | 46,5 % | 290 |
| FUERA-EN-LA-HOJA | 242 | 45,4 % | 428 |
| K-CERCA-EXTREMO | 118 | 22,1 % | 131 |
| K-CERCA-EXTREMO-CONDICION | 98 | 18,4 % | 106 |
| ESCALA-LIGAS | 79 | 14,8 % | 79 |
| DESCONFIAR | 72 | 13,5 % | 72 |
| EFE-RECOMPUTO-PENDIENTE | 63 | 11,8 % | 81 |
| DT-DISCREPANCIA | 53 | 9,9 % | 58 |
| 1X2-CARGA-CONTRA-RIESGO | 43 | 8,1 % | 43 |
| COLAPSO-EN-CASCADA | 42 | 7,9 % | 42 |
| K-EXTREMO-CONDICION | 30 | 5,6 % | 30 |
| HUECO-DOBLE | 15 | 2,8 % | 16 |
| ONCE-SIN-FILA-F1 | 9 | 1,7 % | 10 |
| DT-VS-BANCO | 8 | 1,5 % | 10 |
| VIAS-SIN-BANCO | 5 | 0,9 % | 7 |
| COHERENCIA-1X2 | 5 | 0,9 % | 5 |
| COHERENCIA-REVENTON | 4 | 0,8 % | 4 |
| HERENCIA-DTP | 4 | 0,8 % | 7 |
| TIPOLOGIA-VS-INDICES | 2 | 0,4 % | 2 |
| COHERENCIA-BLOQUE, TDE-DUAL-SIN-INDICES, ESPINA-SIGUE-EN-EXTREMO, DTP-SIN-REFERENCIA, LOCAL-INVERTIDO, ESPINA-VS-RIESGO, SANCION-SIN-DECLARAR, F1-DECISIVO-FUERA | 1 cada uno | 0,2 % | 1-2 |

Las alertas que no son `dato` (las de tipo `estructural` y `fecha`) no las
pidió el encargo, pero están en el JSON (`alertasOtrosTipos`). Las más
frecuentes son T.54, en el 70 % de los partes; F3, en el 55 %; y
EJE-DEBUTANTE, en el 46 %.

### 2.2 `faltan` y rechazos de campo: el recibo sellado

El recibo entero no se puede medir, porque la API no lo guarda. Lo que sí se
guarda son sus **marcas**: cuando un depósito congela la apertura del DTP, el
backend le sella `reciboAlCongelar.marcas`, con la forma
`faltan:<bloque>:<código>` y `rechazo:<dónde>`. Lo hace
`_sellar_o_corregir_apertura_dtp` en `backend/analisis/parte.py`.

Esta fuente tiene dos límites:

- Si un re-depósito antes del pitazo corrige lo marcado, el sello se
  **reemplaza** por el recibo de ese re-depósito. Lo corregido queda escrito en
  `aperturaCorregidaMotivo`. Por eso se dan dos lecturas: el sello vigente, y
  la unión del sello con lo corregido («alguna vez en un recibo sellado»).
- Solo existe donde hubo apertura del DTP. Tienen sello 526 de los 533 partes
  (98,7 %).

**El sello vigente.** De los 526 partes con sello, 451 (85,7 %) no tienen
ninguna marca, 72 tienen algún `faltan` y 8 tienen algún rechazo.

**La unión del sello con lo corregido.** En esta lectura, 164 partes (31,2 %)
tuvieron alguna marca, y 121 corrigieron al menos una antes del pitazo.

Las fracciones de esta tabla son sobre los 526 partes con sello.

| Marca (código, o bloque cuando no tiene código) | Sello vigente | Alguna vez | Corregida antes del pitazo |
|---|---:|---:|---:|
| FUERA-EN-LA-HOJA | 23 (4,4 %) | 45 (8,6 %) | 26 |
| `tde.ie`, sin código | 30 (5,7 %) | 35 (6,7 %) | 6 |
| `equipos.fuera`, sin código | 4 (0,8 %) | 22 (4,2 %) | 21 |
| `equipos.{lado}.plantel`, sin código | 4 (0,8 %) | 20 (3,8 %) | 16 |
| EFE-EMPATE-TECNICO | 3 (0,6 %) | 18 (3,4 %) | 15 |
| DT-SIN-ANTIGUEDAD | 6 (1,1 %) | 16 (3,0 %) | 10 |
| `tde.reasignacion.ventana`, sin código | 3 (0,6 %) | 15 (2,9 %) | 12 |
| Rechazo en `equipos.{lado}.fuera` | 4 (0,8 %) | 12 (2,3 %) | 8 |
| DTP-PENAL-SIN-EJECUTOR | 2 (0,4 %) | 11 (2,1 %) | 10 |
| NOMBRE-REPETIDO | 1 (0,2 %) | 8 (1,5 %) | 7 |
| ELIMINATORIA-AL-REVES | 3 (0,6 %) | 7 (1,3 %) | 5 |
| `dtp.{lado}.m2.duelosCarril`, sin código | 0 | 6 (1,1 %) | 6 |
| Rechazo en `timelineEventos[]` | 3 (0,6 %) | 3 (0,6 %) | 0 |
| M2-VEREDICTO-VS-RAMAS, ESPINA-SIGUE-EN-EXTREMO | 0 | 3 cada uno | 3 cada uno |
| P6-OTRA-SEDE, DTP-INCOMPLETO, `dtp.{lado}.m2.piezas`, `tde.reasignacion.desenlace`, `lecturaSad.espina`, rechazo en `tde.bloques[]` | 0-1 | 2 cada uno | 1-2 |
| `ensayo.espina` y los rechazos en `fuera[].fuente`, `fuera[].estado` y `reasignacion.siMarcaPrimero.desenlace` | 0-1 | 1 cada uno | 0-1 |

**Lo que esta fuente no ve.** Los avisos de `faltan` que no se sellan porque el
depósito no congeló apertura, el texto de cada aviso y los rechazos que
bloquean el depósito (422 `ParteInvalido`) no se pueden medir con la API. Para
compararlos en la etapa 5 hará falta guardar el recibo, o leer la tabla
`parte_cowork` (el campo `parte_json.rechazos` sí se guarda, pero el GET no lo
devuelve).

## 3. El modo rehacer

Según `parte.py`, siete códigos meten un parte en el rehacer:

- los cinco de `REHACER_POR`: DTP-REHACER, DT-VS-BANCO, FUERA-EN-LA-HOJA,
  ONCE-SIN-FILA-F1 y EFE-RECOMPUTO-PENDIENTE;
- PARTE-OTRA-FECHA y ALERTA-CONDICIONAL-AL-ONCE, que `rehacer_pendientes`
  agrega.

La API no guarda qué partes entraron al rehacer: `GET /analisis/cowork/rehacer`
mira solo la ventana de los próximos minutos. Por eso se dan tres lecturas,
ninguna exacta.

**a) Partes que hoy cargan alguno de los siete códigos.** Son **400 de 533
(75,0 %)**. Los dos últimos códigos se reconstruyeron con la misma regla que
usa el backend. Para PARTE-OTRA-FECHA, la fecha del parte contra la del
fixture, con más de 1 día de diferencia. Para ALERTA-CONDICIONAL-AL-ONCE, una
alerta que no es `dato`, condicional al once y sin resolver, en un lado con
once de 11. En 132 partes el único código es DTP-REHACER.

| Código | Partes | Fracción |
|---|---:|---:|
| DTP-REHACER | 314 | 58,9 % |
| FUERA-EN-LA-HOJA | 242 | 45,4 % |
| EFE-RECOMPUTO-PENDIENTE | 63 | 11,8 % |
| ALERTA-CONDICIONAL-AL-ONCE (reconstruida) | 31 | 5,8 % |
| ONCE-SIN-FILA-F1 | 9 | 1,7 % |
| DT-VS-BANCO | 8 | 1,5 % |
| PARTE-OTRA-FECHA (reconstruida) | 0 | 0 % |

**b) El momento del DTP-REHACER.** El backend lo calcula después del pitazo
(`momento_rehacer`). De los 314 partes con DTP-REHACER, en 304 fue `tardio`:
el once final, o la formación corregida por la API, llegó cuando ya no quedaba
disparo. En 8 fue `conocido`: el once ya estaba y lo rehecho no lo corrigió. En
5 fue `sinRehacer`: llegó a tiempo y no se volvió a depositar. Hay partes con
más de un momento, uno por lado.

**c) Hubo re-depósito antes del pitazo.** Esta lectura solo se puede hacer
donde suena DTP-REHACER, porque es la alerta que trae `ultimoDepositoPrevio`.
En 253 de esos 314 partes, el último depósito antes del pitazo es más de 30
minutos posterior al primero.

Además, 121 partes corrigieron su apertura antes del pitazo a pedido del recibo
(sección 2.2).

## 4. Las lecciones por skill, por clase

La distribución por clase sale del estudio de las 3.208 lecciones pendientes
(`docs/revisiones/estudio_lecciones_2026-12-09/README.md`, §1). No se rehízo
aquí. Cubre los partidos del 24/11 al 08/12, y los de sad-analysis desde el
21/11. Todas las lecciones son ciegas y PRE.

| Skill | Lecciones | Partidos | sostuvo | mal aplicada | regla falló | insumo | imprevisto | no dice | otro skill |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| TDE v0.1.28 | 1.044 | 311 | 811 (78 %) | 125 | 58 | 4 | 1 | 43 | 2 |
| DTP v1.10 | 1.258 | 311 | 709 (56 %) | 328 | 186 | 20 | 1 | 14 | 0 |
| EFE v1.12 | 531 | 305 | 323 (61 %) | 104 | 41 | 6 | 2 | 51 | 4 |
| sad-analysis v4.8 | 375 | 258 | 184 (49 %) | 67 | 113 | 1 | 7 | 2 | 1 |

El estudio da también la distribución sin copas nacionales y el detalle por
regla.

La API no clasifica por clase. Lo que sí da, y queda como foto del 15/12 sobre
toda la historia (`limite=2000`, 14.749 lecciones), son el estado de cada
lección y el veredicto del lado al que se atribuyó:

| Skill | Versión | pendiente | aplicada | acierto | parcial | fallo | acreditables | solo rúbrica |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| diagnostico-tactico | v1.10 | 1.290 | 4.097 | 2.690 | 909 | 1.718 | 4.886 | 501 |
| teorema-del-echado | v0.1.28 | 1.067 | 3.750 | 2.344 | 856 | 1.513 | 4.306 | 511 |
| efe-clasificador | v1.12 | 548 | 2.300 | 1.384 | 505 | 897 | 2.521 | 327 |
| sad-analysis | v4.8 | 419 | 1.275 | 671 | 300 | 597 | 1.418 | 276 |
| efe-dashboard | — | 3 | 0 | 3 | 0 | 0 | 3 | 0 |

## 5. El acierto del 1X2 ciego

El GET del parte trae el ciego sellado (`ciego.elegido`). El resultado sale del
marcador del fixture. «La casa» es la selección con la cuota media 1X2 más baja
en la última captura de `/cuotas/{id}/historial` antes del pitazo.

El primer partido con ciego es del 22/11 a las 17:00 UTC. Desde entonces hay
359 partes, y 357 tienen ciego.

| Población | n | El ciego acertó | Con cuota prepartido | El ciego acertó (con cuota) | La casa acertó | Elegido distinto de la casa: el ciego acertó / la casa acertó |
|---|---:|---:|---:|---:|---:|---:|
| Todos | 356 | 181 (50,8 %) | 353 | 181 (51,3 %) | 185 (52,4 %) | 40: 11 / 15 |
| Sin copas nacionales | 316 | 158 (50,0 %) | 313 | 158 (50,5 %) | 164 (52,4 %) | 36: 8 / 14 |

El ciego eligió lo mismo que la casa en 313 de 353 partidos, y eligió el empate
una sola vez.

El espejo de la API (`/ciego/espejo`, sin copas nacionales ni cuarentenas,
desde el 22/11 a las 05:00 de Lima) da 316 partidos y 157 aciertos (49,7 %).
Dice también que el ciego le dio al empate un 26,8 % de media y que el empate
salió en el 28,2 % de los partidos (89 de 316). La diferencia de un acierto con
la tabla de arriba viene de que los dos filtros no son idénticos.

## 6. Lo que no se pudo medir

- **El recibo completo de cada depósito** (`faltan`, `rechazos`, `perdido`, el
  texto de cada aviso). La API no lo guarda, y solo se midió a través de las
  marcas selladas en la apertura del DTP (sección 2.2).
- **Las alertas tal como las vio el analista al depositar.** El GET las
  recalcula con el once y los datos de hoy.
- **Qué partes entraron al modo rehacer y cuántas veces.** No hay registro, y
  solo se dan las aproximaciones de la sección 3.
- **La clase de las lecciones fuera del estudio del 09/12.** La API no
  clasifica, y la clasificación del estudio es una lectura de la prosa.
