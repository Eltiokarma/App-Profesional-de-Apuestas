# Lo que calcula la app en el EFE

Este archivo dice qué números del EFE salen del backend y dónde viven, para que el
analista los lea y no los rehaga. Lo que el parte trae de estos campos se recalcula en
`backend/analisis/parte.py` y `backend/analisis/bloque_f.py`, y se ignora si llega.

Dos marcas se repiten:

- **Pasa a la app en la etapa 3**: hoy lo escribe el analista con la tabla de la rúbrica;
  en la etapa 3 lo calculará el backend con su vector dorado y sin cambiar el número que da
  hoy la rúbrica (decisión 25).
- **La app mide distinto**: el texto dice lo que mide la app y anota la diferencia con la
  rúbrica, que queda pendiente de medir (decisión 5).

## Pesos y puntuación

**EFE-PUNT-formula** · La tabla de puntuación. TOTAL = A + B × 1,5 + C + D + E × 2, con un
máximo de 27 con C y de 23 sin C; el porcentaje es el total sobre el máximo alcanzable.
Con 70 % o más el equipo está FORMADO, de 40 a 69 % EN FORMACIÓN y con menos de 40 % SIN
FORMACIÓN. F, G y H no suman. Con menos de tres bloques declarados no hay porcentaje.
Dónde vive: `parte.py` (`PESO_BLOQUE`, `MAX_BLOQUE`, `clasificacion_de`).

**EFEDASH-2-tabla** · La copia de la tabla de puntuación que traía el dashboard, con la
misma fórmula. Agregaba que C sale del denominador con SIN DATOS K o con R-KT.2 y que, con
E-CUARENTENA, el máximo sin C ni E es 17. Dónde vive: `parte.py`, la misma fórmula; el
máximo de 17 es EFEDASH-2-E-cuarentena.

**EFEDASH-2-E-cuarentena** · El segundo porcentaje del ascendido. Con R-KT.2 activo, el
porcentaje se publica sobre 23 y sobre 17, sin C ni E. Dónde vive: todavía en ningún lado;
es aritmética sobre los sub-scores y pide un campo nuevo para el segundo porcentaje. La
regla de cuándo rige está en la ficha del mismo id.

**EFEDASH-2bis-extremos** · Los dos extremos de la caja de sensibilidad. Con algún
indicador sin dato, el backend calcula el porcentaje con cada sin dato en 0 y en 1; si los
extremos cruzan el 40 % o el 70 %, la clasificación depende de un dato que no se tiene. Se
publican junto al porcentaje de la app, que saca el sin dato del denominador (decisión 22).
Dónde vive: **pasa a la app en la etapa 3**, con los campos nuevos `porcentajeMin` y
`porcentajeMax`. El analista no los calcula.

## Bloque A

**EFE-A-indicadores** · Peso 1 y máximo 4. A1: el mismo DT hace un año (sí, seis meses o
más, menos de seis). A2: cambios de DT en 12 meses (0, 1, 2 o más). A3: contrato (nueve
meses o más, menos de seis, interino). A4: vínculo (ciclo de más de un año, nuevo con
proyecto, emergencia). La tabla deja sin fila el contrato de seis a nueve meses. Dónde
vive: `parte.py` valida el rango del sub-score. A1 y A2 **pasan a la app en la etapa 3**,
desde `dt.desde` y `entrenadores` de la base; A3 y A4 siguen saliendo de la prensa. Un
interino confirmado cuenta desde el inicio del interinato, así que su promoción no reinicia
A1 ni A2 (decisión 23, ficha EFEDASH-1-asuncion-efectiva).

## Bloque B

**EFE-B-indicadores** · Peso 1,5 y máximo 6, que ponderado da 9. B1: titulares con nueve
meses o más en el club (más de 70 %, de 40 a 70 %, menos de 40 %). B2: salidas de
titulares (de 0 a 2, 3 o 4, 5 o más). B3: bloque base intacto. B4: fichaje que rompe la
jerarquía. B5: banco con al menos dos jugadores que cambian el partido. B6: continuidad del
arquero. Dónde vive: `parte.py` valida el rango del sub-score. B6 **pasa a la app en la
etapa 3**, con las titularidades y los minutos del arquero de la base; B1 y B3 podrían
salir de las alineaciones. Para el rodaje del arquero, ver EFE-F3-gk-rodaje.

**EFE-B-desmantelado** · Si B1 es menor de 40 % y B2 es 4 o más, el plantel está
desmantelado y el bloque B no pasa de 1,5 puntos. El texto no dice si el 1,5 es crudo o
ponderado, y B2 = 4 cae en la franja 🔶 de la tabla. Dónde vive: en ningún lado; el parte
trae solo el total de B, así que la app no puede comprobarlo sin los sub-scores por
indicador.

## Bloque C

**EFE-C-indicadores** · Peso 1 y máximo 4. C1: ciclos sin picos anómalos. C2: rango estable
entre temporadas. C3: variación ΔV % contra la temporada anterior (menos de 10, de 10 a 20,
más de 20 puntos). C4: colapsos que el calendario no explica (raros, ocasionales,
frecuentes). Dónde vive: C1 a C3 salen del motor y de las constantes K de la base, y C3 es
aritmética; C4 lo declara el analista con sus casos (fichas EFE-C4-*).

**EFE-C-ventana** · La ventana mínima para que el rendimiento sea predictivo: ocho partidos
o menos SIN FORMACIÓN, de 9 a 15 EN FORMACIÓN y 16 o más FORMADO. Es una referencia: la
ventana del motor es fija, de 20 partidos, y este número no entra en ningún cálculo.

## Bloque D

**EFE-D-indicadores** · Peso 1 y máximo 4. D1: el mismo sistema por más de seis meses. D2:
reacción emocional predecible. D3: respuesta a las rachas negativas. D4: rol claro en la
liga por un año o más. Dónde vive: D3 se declara aparte en `equipos.{lado}.d3` y la app lo
lee para COLAPSO EN CASCADA. D1 **pasa a la app en la etapa 3**, desde la formación
dominante de `alineaciones`.

**EFE-D3-tope** · Si D3 es ❌, el bloque D no pasa de 2,5 sobre 4, sean cuales sean D1, D2 y
D4. Dónde vive: el recibo avisa EFE-D3-TOPE (tipo dato, `recibo_reglas.avisos_d3_tope`) con D
mayor de 2,5 y D3 ❌; no lo rechaza ni lo recorta. El tope se revisa con el backtest.

## Bloque E

**EFE-E-indicadores** · Peso 2 y máximo 3, que ponderado da 6. E2: puntos por partido de la
temporada (1,8 o más, de 1,3 a 1,79, menos de 1,3). E3: derrotas en los últimos seis (una o
ninguna, dos, tres o más). E4: puntos por partido contra la temporada anterior (igual o
mejor, caída de menos de 15 %, caída de más de 15 %); con menos de seis partidos, E4 es 🔶.
No hay E1. Dónde vive: E2, E3 y E4 **pasan a la app en la etapa 3**; son aritmética sobre
los resultados de la base y se podrán leer por condición.

## Bloque F

**EFE-F1-tabla** · La tabla F1 lista de 14 a 16 jugadores relevantes, disponibles o no, con
posición, zona (GK, DEF, MID o ATK), rol y partidos. Los pesos del rol son 🔴 titular fijo
×3, 🟠 titular habitual ×2, 🟡 rotación ×1 y ⚪ suplente ×0,5. **La app mide distinto**:
`rolSugerido` corta por minutos jugados y por los últimos diez onces, con 75, 50 y 25 %; la
rúbrica cortaba por titularidades, con 80, 50 y 20 %. La columna Estado de la rúbrica no
existe en `plantel` y va en `fuera`. Dónde vive: `f1_base.tabla` (candidatos,
`rolSugerido`, `decisivo`) y `bloque_f.PESOS_ROL`.

**EFE-F-ramas-AB** · Sin once, el IP y la reducción por zona se calculan en dos ramas: la A
con todos los disponibles conocidos y la B sin el titular fijo de más peso. **La app mide
distinto**: toma el titular fijo disponible de más peso, que suele ser el arquero por el
×1,5; la rúbrica decía «el 🔴 más pesado de cada equipo». Dónde vive: `bloque_f.ramas()`.

**EFE-F2a-ip** · El impacto ponderado: IP = Σ peso del rol × factor del estado, con Baja 1,0
y Duda 0,5. **La app mide distinto**: 🟢 con IP de 3 o menos, 🟡 hasta 7 y 🔴 por encima de 7;
la rúbrica dejaba un hueco entre 3 y 3,5. Dónde vive: `bloque_f.evaluar` y `nivel_ip`.

**EFE-F2-descanso** · El no convocado por descanso, con el titular disponible para el
partido siguiente, va a F4 como rotación voluntaria y no suma al IP. Dónde vive: `parte.py`
(`_DESCANSO`) y `bloque_f` (`FACTOR_ESTADO['descanso'] = 0`).

**EFE-F2b-reduccion** · La reducción por zona es el poder perdido de la zona sobre el poder
total de la zona, por cien: 🟢 por debajo de 20 %, 🟡 de 20 a 40 % y 🔴 por encima de 40 %.
Dónde vive: `bloque_f.evaluar` y `nivel_zona`.

**EFE-F2c-gk** · El arquero titular fijo de baja pesa 3 × 1,0 × 1,5 = 4,5, y en duda, 2,25.
**La app mide distinto**: aplica el ×1,5 a todo arquero titular fijo ausente, y la excepción
de dos arqueros de nivel parecido que rotan la aplica solo a la zona del día, no al IP.
Dónde vive: `bloque_f.MULT_GK` y `_impacto`.

**EFE-F3-alerta** · La F3, formación fraccionada por ausencia. Con el EFE FORMADO o EN
FORMACIÓN y, para la fecha, un IP mayor de 7, dos titulares fijos ausentes o más, o una
zona en 🔴, sale la F3: baja la confianza en la K, y la nota dice cuántos puntos de IP
vienen de titulares fijos y cuántos de la rotación. Sin once es provisional, sobre la rama
A. Dónde vive: `bloque_f.alerta_f3`, entre las alertas calculadas de `parte.py`; el
detalle todavía no separa los puntos de titulares fijos.

**EFE-F3-zona** · Una zona en 🔴 activa la F3 aunque el IP no pase de 7, y la alerta nombra la
zona. Dónde vive: `bloque_f.alerta_f3`, con el motivo «zona X en 🔴».

**EFE-F3-gk-rodaje** · La zona GK no activa la F3 sola cuando el arquero que ataja tiene
rodaje: se describe «cubierta» y amplía el rango; el ×1,5 y el IP no cambian. **La app mide
distinto**: `bloque_f.gk_cubierta` da el rodaje con al menos una titularidad en la
temporada, y solo si GK es la única zona crítica; la rúbrica pide 15 partidos en la
categoría o titularidades en los últimos 12 meses.

**EFE-F3-gk-del-dia** · Con dos arqueros que se alternan, la ausencia del que no es titular
del día no reduce la zona. Dónde vive: `bloque_f._zona_gk_del_dia`, solo con el once.

**EFE-F4-tabla** · F4 cuenta los titulares que el DT rotó por decisión técnica, si los
reemplazantes son 🟠 o más, el patrón de rotación y si el rendimiento se sostuvo: rotar dos
o más y sostener es profundidad, y rotar y caer es dependencia. No modifica el IP ni el
score. Dónde vive: `bloque_f.resolver`, que da `f4` con los rotados del XI tipo que quedaron
en el banco; el patrón previo y el rendimiento sostenido todavía no se calculan.

## Bloque G

**EFE-G1-mapa** · El bloque G, de peso 0, lista los próximos cuatro partidos, el de hoy
primero, con rival, fecha, localía, etiqueta, posición y notas. Dónde vive:
`backend/calendario.py`, `items_para_efe`.

**EFE-G2-etiquetas** · Las etiquetas de rival: CLÁSICO o DERBY, RECIÉN ASCENDIDO (R-KT.2),
EQUIPO SORPRESA, LOCAL FUERTE (70 % de victorias en casa o más), VISITA DÉBIL (menos de 25 %
fuera), EN CRISIS (tres derrotas seguidas o más, o un DT nuevo en las últimas cuatro
semanas) y BLOQUE BAJO (cinco defensores). Dónde vive: `calendario.etiquetas_de_rival`;
CLÁSICO es parcial, solo el derbi de ciudad y una lista.

## Bloque H

**EFE-H3-diagnostico** · El diagnóstico del matchup sale de H2: FAVORABLE si H2a es 🟢 y al
menos otro es 🟢; DESFAVORABLE si H2a es 🔴 o la mayoría es 🔴, y NEUTRO con mayoría 🟡 o
mezcla. Dónde vive: hoy lo escribe el analista en `matchup.diagnostico`, y COHERENCIA-MATCHUP
lo mira sobre la prosa. **Pasa a la app en la etapa 3**: el backend lo derivará de h2a, h2b
y h2c y avisará si no casa.

## Implicaciones para la lectura

**EFE-IMP-tabla** · Lo que cada clasificación le dice a la lectura del partido. FORMADO:
confianza ALTA, ciclos predecibles, ventana de 16 partidos o más y el gap opera con fuerza
plena. EN FORMACIÓN: confianza MEDIA, ventana de 9 a 15 y el gap opera, pero hay que
verificar el catalizador. SIN FORMACIÓN: confianza BAJA, ventana de ocho o menos, el gap
puede ser un artefacto y se aplican descuentos. La tabla de la rúbrica nombraba además
módulos que la app no tiene (decisión 24). Dónde vive: es derivable de la clasificación;
la prosa va en `lecturaSad.moduloOperativo`.

**EFE-IMP-modificador-F** · Si el diagnóstico es FORMADO o EN FORMACIÓN pero F2 está en 🔴, la
confianza efectiva de la fecha baja un nivel: de ALTA a MEDIA o de MEDIA a BAJA. Dónde vive:
el detalle de la alerta F3 lo dice; no hay un campo de confianza efectiva.

## Alertas calculadas

**EFE-AL-COLAPSO** · COLAPSO EN CASCADA. Si un equipo tiene D3 ❌ y el rival D3 ✅ o 🔶, la
alerta describe el escenario: si el rival abre el marcador, el equipo tiene que abrir
líneas y el riesgo es perder una ventaja o no poder recuperarla. No predice goleada ni
ruptura y no orienta el hándicap ni la línea de goles. La calcula solo la app, sin la
condición «sigue atacando» que agregaba el encargo de partes (decisión 27). Dónde vive:
`parte.alertas_colapso`, desde `equipos.{lado}.d3`; si el parte ya la trae, no se duplica.
Cuándo se evalúa en el veredicto: ficha EFE-AL-COLAPSO-cuando.
