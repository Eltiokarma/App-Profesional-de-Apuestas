# Teorema del Echado: lo que calcula el backend

Este archivo no se carga en los partes. Dice qué número o qué tabla calcula la app,
dónde vive y qué tiene que mandar el analista para que se calcule. El analista no
repite estas cuentas: manda los indicadores en 0, 0,5 o 1 y lee `calculado`.

Casi todo vive en `backend/analisis/tde.py` (la ficha `GET /analisis/cowork/tde/{id}`
y el índice) y en `backend/analisis/parte.py` (el bloque del parte, el recibo y las
ramas). Lo de calibración vive en `scripts/calibrar-tde.py`.

## 1. El IE y sus bloques

| id | Qué es | Dónde vive |
|---|---|---|
| TDE-P2-formula-ie, TDE-IE-0-formula | IE = (F·3 + C·2 + P·2 + S·1,5) / 8,5 × 10. Cada indicador vale 0, 0,5 o 1, y cada bloque es el promedio de los indicadores presentes: F tiene 4 (F1-F4), C tiene 3 (C1-C3), P tiene 6 (P1a, P1b, P1c, P2, P3, P4) y S tiene 3 (S1-S3). Si el IE declarado difiere en más de 0,1 del calculado, va a `discrepancia`. | `tde.py`: `PESOS_BLOQUE`, `DIVISOR_IE`, `INDICADORES`, `_indice()` |
| (regla que vivía solo en el código) IE sin S | Sin ningún indicador S, el IE se calcula sobre F, C y P con divisor 7,0 y viaja marcado `sinS` con `notaSinS`; con otro bloque vacío el IE sale `sinDato`. Es un IE parcial y se compara con reserva con uno completo. Decisión del usuario del 21/10/2026, incidencia 22. | `tde.py` `_indice()`: `sin_s`, `DIVISOR_IE - PESOS_BLOQUE["S"]` |
| TDE-P2-denominador-p, TDE-D59-denominador, TDE-PLA-A-denominador | Un bloque con indicadores sin dato se promedia sobre los presentes, y la reducción se declara en `compuertasOperadas` con el indicador que faltó y el denominador, en cualquier bloque. Si P1a falta, P se promedia sobre cinco. | `tde.py` `_indice()` (`nominal`, «bloque X promediado sobre n de m») y `_cobertura()` |
| TDE-D60-celda-cruda, TDE-PLA-C-crudo | El promedio de cada bloque se guarda crudo, antes de pisos y compuertas, al lado del transformado. Una compuerta que baja el crudo tiene efecto aunque el topeado coincida. | `tde.py` `_indice()`: `bloquesCrudos` |
| TDE-PLA-A-indicadores | Los indicadores se declaran en 0, 0,5 o 1; un `sob1` fuera de esa escala en una rama se rechaza. | `parte.py` `_bloque_tde()` |
| TDE-IE-F-f2-motor, TDE-PLA-A-f2-motor | Sin F2 del motor, el IE entero sale `sinDato` con su `comoSeArregla`. | `tde.py` `_indice()` (primer retorno) |

## 2. Compuertas, pisos y topes

| id | Qué es | Dónde vive |
|---|---|---|
| TDE-P2-compuertas, TDE-IE-COMP-declarar, TDE-PLA-A-compuertas | Las compuertas se aplican después de puntuar y se declaran en `compuertasOperadas` aunque no muevan el número («ACTIVA: el tope no mueve el número»). Las evaluadas que no se activaron no se listan. | `tde.py` `_indice()` |
| TDE-IE-COMP-1 | Compuerta 1: si P1a = 0, el bloque P vale el mínimo entre su promedio y 0,5. El tope va después del promedio, para que el 0 de P1a no entre dos veces. | `tde.py` `_indice()` |
| TDE-IE-COMP-2 | Compuerta 2: si C1 < 1, S2 se topa en 0,5. Bajar el punto de referencia con un repliegue entrenado es ejecutar el plan. | `tde.py` `_indice()` |
| TDE-IE-S-s3-na | Si F4 = 0 y C1 = 0 (bloque medio o bajo por diseño), S3 es n/a y S se promedia sobre S1 y S2. Puntuarlo 0,5 «por prudencia» inventa riesgo. | `tde.py` `_indice()` (`claves_s`) |
| TDE-IE-COMP-apilan | Las compuertas 2 y 3 y la regla n/a de S3 se apilan sobre el mismo perfil sin doble conteo, porque cada una corrige un indicador distinto. | `tde.py` `_indice()` (en serie) |
| TDE-IE-F-especial | Regla especial F: si F1 = 1 y F3 = 1, el bloque F no baja de 0,75. | `tde.py` `_indice()` |
| TDE-D49-tope-c, TDE-IE-C-tope | Si C3 = 1, el bloque C no baja de 0,60, sin importar C1 y C2. Es un piso de lectura, no un peso, y el crudo viaja al lado. | `tde.py` `_indice()` |

## 3. Los indicadores que calcula la ficha

| id | Qué es | Dónde vive |
|---|---|---|
| TDE-IE-F-f1 | F1: rotación de los últimos tres onces oficiales (menos de 0,5 cambios de media da 1, menos de 3 da 0,5, y si no, 0). Sin dato con cambio de DT en los siete días previos. La rúbrica pide además el nivel de los rotados, que la app no mira. | `tde.py` `f1_rotacion()`, `_onces_previos()` |
| (regla que vivía solo en el código) cambio de DT | Cambio de entrenador en los siete días previos, interinos incluidos: F1 y C2 sin dato. | `tde.py` `cambio_dt_reciente()`, `DT_CAMBIO_DIAS = 7` |
| TDE-IE-F-f2, TDE-IE-FECHA1-f2-fixture | F2: 6 días o más, sin viaje exigente y con un próximo accesible da 0; 4 o 5 días, 0,5; 3 días o menos, o un próximo de altísima exigencia, 1. Se calcula siempre desde el fixture, también en la fecha 1 (nivel B). Viaje, altura y calor van a la caja, no a F2. | `tde.py` `f2_calendario()`, `exigencia_proxima()` |
| TDE-IE-P-p1a-input | Favorito = el de mayor μ_partido (μ = 1,241 + 0,334·nivel − 0,357·nivel_rival + 0,382·localía, del motor). P1a nunca sale del gap ni del gap diferencial, ni de μ corregido a mano. | `tde.py` `p1a_protector()` |
| TDE-IE-P-p1a-escala-pre, (regla que vivía solo en el código) umbral 0,30 | P1a en PRE: con margen mayor que 0,30, 1 al favorito y 0 al otro; dentro de 0,30, 0,5 a los dos. «Necesita ganar» lo baja a 0 a mano (`puedeBajar`), y sin μ queda `sinDato`. | `tde.py` `UMBRAL_PROTECTOR = 0.30`, `p1a_protector()` |
| TDE-IE-P-proh-amistosos | La forma de los últimos cinco no puede ser de amistosos: la app avisa en `p1a.avisos` y excluye los amistosos de F1. | `tde.py` `_amistosos_en_la_forma()`, `_onces_previos()` |
| TDE-IE-P-trampa-snapshot | La forma no puede incluir el partido evaluado: todas las consultas filtran por fecha anterior. Queda como trampa solo en RETRO. | `tde.py` (todas las consultas, `f.date < fecha`) |
| CW-4-tde-nocalculables (lista) | Los dieciséis que la app no pone viajan en `noCalculables` con su definición en `porque`. | `tde.py` `NO_CALCULABLES`, `ficha()` |
| TDE-D66-referencia-minuto (insumo) | `referencias.ventajaPorMinuto`: no pierde y gana según el tramo del primer gol. | `tde.py` `ventaja_por_minuto()` |
| TDE-D66-referencia-fuerza (insumo) | `referencias.ventajaPorFuerza`: cuánto no gana con uno y con dos de ventaja según su probabilidad previa; `sinCuota` sin cuota. | `tde.py` `_ventaja_por_fuerza()` |

## 4. El ISE, las bandas y el riesgo

| id | Qué es | Dónde vive |
|---|---|---|
| TDE-IE-ISE-formula | ISE = (SOB1 + SOB2 + SOB3) / 3 × 10, sin pesos a propósito. | `tde.py` `_indice()` e `indice()` |
| TDE-IE-ISE-emision | El ISE se emite siempre, también con el IE sin dato; sin SOB viaja `iseNota`. | `tde.py` `indice()` |
| TDE-T-dos-vias-maximo, TDE-PLA-A-riesgo-tramo | El riesgo del tramo final es el máximo de las dos vías, nunca la suma, porque en un mismo equipo y ventana son excluyentes. `riesgo.via` dice cuál domina, sin porcentaje. | `tde.py` `_indice()`: `riesgo.regla`, `riesgo.via`, `riesgo.maximo` |
| (regla que vivía solo en el código) `dosVentanas` | Si el IE y el ISE están a menos de 0,5, `riesgo.dosVentanas` pide declarar las dos ventanas. | `tde.py` `_indice()` |
| TDE-D43-dual-anula (insumo) | Con IE ≥ 5 e ISE ≥ 5, `riesgo.dual` viaja con la lectura de la dual. | `tde.py` `_indice()` |
| TDE-IE-MAP-banda-ordinal | Banda ordinal del IE: bajo (menos de 3), medio-bajo (3 a 5), medio-alto (5 a 7) y alto (7 o más). Sin probabilidad ni color: `nivel` queda vacío con `notaNivel`. | `tde.py` `ORDINAL`, `_ordinal()` |
| TDE-IE-ISE-bandas | La referencia nombraba las bandas del ISE de I a IV con su lectura (I: no queda partido buscando el gol; IV: el gol en contra es el escenario modal). La app usa para el ISE los mismos tramos ordinales del IE. | `tde.py` `_ordinal()` sobre el ISE |
| TDE-P2-alta-semaforo | El semáforo y las tablas vuelven solo con las tres condiciones a la vez: cinco o más echadas ciegas en el esquema de seis indicadores, al menos dos fuera de la banda 3-5 y ningún positivo computable fuera del esquema vigente. Hoy hay cero. | `tde.py` `ALTA_DEL_SEMAFORO`, `TABLAS_SUSPENDIDAS` |
| TDE-IE-SAL-dos-dominantes | Los dos indicadores que más empujan el IE salen de indicador × peso del bloque / indicadores del bloque. Hoy los nombra el analista; el porqué queda en prosa. | por implementar en `tde.py` |

## 5. Las ramas y el cierre

| id | Qué es | Dónde vive |
|---|---|---|
| (insumo de TDE-D62-ise-de-rama) ISE de rama | `iseRama = (sob1 + sob2 + sob3) / 3 × 10` por rama; los SOB que faltan se heredan del bloque y se dicen en `iseRamaHeredados`. | `parte.py` (normalización de la reasignación) |
| (insumo de TDE-D65-desenlace) desenlace por defecto | Una rama que persigue sin desenlace lleva `desenlaceDefecto: abierto`. | `parte.py` |
| (insumo de TDE-D3-echada-no-es-derrota) `roto` | El veredicto marca `roto` con tres goles recibidos por el foco antes de la ventana y `rama_abandonada` con tres de diferencia o con el foco persiguiendo; ninguno se cobra. | `veredicto.py` (`recibidos >= 3`) |
| (insumo de TDE-D61-salidas-rama) salida | `salida`: concedio, marco, sinMasGoles, otra_via u otro_regimen; `otra_via` solo con penal o autogol. | `veredicto.py`, `_otra_via()` |
| (insumo de TDE-D50-relevancia-baja) relevancia | TDE-RELEVANCIA-SIN-DECLARAR suena con P1a y SOB1 en 0,5 o menos en los dos bloques. | `parte.py` `relevancia_tde()` |
| (insumo de TDE-P1-heredar-efe-dtp) herencia | C1 desde `c1Tde` y SOB2 desde `restDefense` del DTP, por rama cuando hay nivel persiguiendo; HERENCIA-DTP avisa la diferencia. | `dtp_cowork.py` `herencia_tde()`, `parte.py` |
| TDE-PLA-A-contramedida | La contramedida del tipo modal es una búsqueda en la tabla de tipos (TDE-TIP-*). Hoy la escribe el analista en el M3 del DTP. | por implementar |

## 6. La caja de sensibilidad (por implementar)

| id | Qué es | Dónde vive |
|---|---|---|
| TDE-IE-CAJA-extremos, TDE-D34-rango-conjunto | Cada indicador `sin dato` obliga a publicar el IE en los dos extremos del rango que abre; con dos o más, el mínimo y el máximo combinatorios de todos a la vez, no un rango por indicador. Si los extremos caen en la misma banda, el hueco es cosmético; si la cruzan, la lectura depende de un dato que no se tiene. | por implementar: `indice()` corrido con los `sinDato` en 0 y en 1, en `tde.bloques[].caja {min, max, cruzaBanda}` (campo nuevo de TDE-D32-caja-sensibilidad) |

## 7. Tipos, detección y nivel de dato (referencia)

| id | Qué es | Dónde vive |
|---|---|---|
| TDE-T-fractura-sobreexposicion-definicion, TDE-TIP-EVENTOS | FRACTURA: la línea retrocede, los volantes no la siguen y se abre la franja entre líneas. SOBREEXPOSICIÓN: la línea se queda alta, los volantes suben y el hueco queda a la espalda de centrales y laterales. Las dos tienen la misma contramedida: un hombre en la franja vacía. | fichas TDE-TIP-FRACTURA y TDE-TIP-SOB |
| TDE-DET-TRACK | Con tracking: altura de línea (caída de 8 m o más), distancia entre líneas (más de 18 a 20 m separa la echada de la FRACTURA), PPDA (+40 %: sin caída física es SUP, con caída es FIS), pases en el tercio propio (más del 55 % en 15'), field tilt (menos del 30 %), xG por ventana y segunda pelota (menos del 40 %, la primera señal). Hoy no hay tracking: es referencia. | referencia, sin fuente en la app |
| TDE-DET-PROXY | Sin tracking se trabaja con proxies y se declaran: minuto y perfil de los cambios, quién sale y por quién, zona de las faltas, córners, remates y amarillas por franja, posesión final contra la del descanso. Cambios y tarjetas con minuto están en `fixture_eventos`. | por implementar (perfil por franja) |
| TDE-DET-firma-sob | Firma de la sobreexposición: remates propios que suben mientras el rival pierde la pelota, contras rivales que crecen por franja, faltas tácticas propias en el círculo central entre el 75 y el 90 y los dos laterales por delante de la línea media. | referencia del cierre |
| TDE-DET-nivel-dato | Todo IE dice su nivel de dato: A con tracking o PPDA, B con proxies del partido, C solo con contexto. Antes del partido suele ser C. La app calcula un nivel con otro criterio (B si hay onces previos) y no viaja en `tde.bloques[]`. | `tde.py` `ficha()`: `nivelDeDato`, `notaNivelDeDato` |

## 8. Calibración y registro (mantenimiento, no partes)

| id | Qué es | Dónde vive |
|---|---|---|
| TDE-CAL-filtro | Toda métrica de frecuencia se calcula sobre selección ciega, `modo_evaluacion = PRE`, caso cerrado, sin `rama_abandonada`, sin `post_resultado` y sin RETRO. El texto viejo nombraba cuatro condiciones; el código aplica seis. | `tde.py` `CALIBRACION.filtro`, `scripts/calibrar-tde.py` |
| TDE-CAL-umbral-binding, TDE-D22-umbrales-en-positivos | La revisión de pesos y el alta del semáforo piden cinco o más echadas ciegas en el esquema vigente de seis indicadores; lo que manda es el número de positivos, no el de declaraciones. Una fila `pre_rubrica` sale del conteo. | `scripts/calibrar-tde.py`, `ALTA_DEL_SEMAFORO` |
| TDE-CAL-metricas | Acierto de banda (más del 65 % con N ≥ 10), error de ventana (MAE menor que 1), acierto de tipo (más del 55 %) y cobertura de vía (más del 60 % con N ≥ 10). Los Brier de P(echada), P(fractura) y P(sobreexposición) miden probabilidades suspendidas y no se calculan. | `scripts/calibrar-tde.py` |
| TDE-CAL-metodo-manual | Revisión manual de pesos (N de 8 a 24): verificar `esquema_P` y usar los recomputados; por bloque, comparar los que se echaron con los que no; si separa, el peso se mantiene o sube 0,5, si no, baja 0,5, y con el signo invertido se revisa la rúbrica. Se renormaliza, se recalcula todo y se revierte si el acierto de banda empeora. Nunca con un solo caso llamativo. | procedimiento de mantenimiento |
| TDE-D38-sesgo-tardio | El sesgo tardío es de la serie: se corrige solo como cambio de regla autorizado al alcanzar el umbral, nunca ajustando una fila. | procedimiento de mantenimiento |
| TDE-PLA-A-identificacion | Encabezado de una declaración: id, modo, `modo_evaluacion` (PRE o COND, con `estado_marcador` en COND), fecha, torneo, jornada, equipo, rival, condición, estadio y nivel de dato. En la corrida lo pone el parte. | parte (`fixtureId`, `selloEn`, bloque) |
| TDE-PLA-A-fuente-p1a | Fuente de P1a: μ_partido en PRE, la ventaja obtenida en COND; los μ usados; si el snapshot está contaminado; si VENTAJA-INESPERADA está activa. Nunca el gap, y nunca un margen corregido por localía (decisión 6). | `tde.py` `p1a_protector()` |
| TDE-PLA-C-vocabularios | Vocabularios del registro: `seleccion` (ciega, por_resultado, post_resultado), `modo` (PRE, DECLARADO, CERRADO, RETRO), `modo_evaluacion` (PRE, COND, RETRO), `clase_caso` (normal, rama_abandonada), `se_echo` (si, no, parcial, vacío), `esquema_P` (sin_esquema, 4ind, 6ind) y `estado_recomputo_esq6` (hecho, hecho_sin_procedencia, no_requiere, bloqueado, pre_rubrica). | `scripts/calibrar-tde.py` (lee el registro y verifica su sha256) |
| (reglas que vivían solo en el historial viejo) | El registro canónico vive en el repo y se verifica por sha256 antes de leerlo; `pre_rubrica` se decide barriendo el denominador de 1 al máximo nominal del bloque; «esquema vigente» es `esquema_P == 6ind` o recomputo no vacío, nunca «tiene recomputo». | `scripts/calibrar-tde.py`, `tde.py` `ALTA_DEL_SEMAFORO.comoSeLeeLaC` |
