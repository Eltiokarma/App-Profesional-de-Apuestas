<!-- La lista «No se reporta»: lo decidido que se cierra siempre igual. La lee quien va a depositar incidencias (incidencias.md) y el mantenimiento cuando la amplía (paso 7-bis). -->

# No se reporta

- **No se reporta** (lo decidido; el mantenimiento suma acá lo que se cierra
  siempre igual, 31/10/2026): una liga que no publica onces (`nuncaVaALlegar`,
  deuda 5 de `docs/DEUDA.md`); un amistoso o una copa de categorías bajas sin
  ficha; un 502 pasajero del servidor durante un despliegue. Y desde la pasada
  del 31/10 (noche), cerradas siempre con la misma causa conocida: el `desde`
  de /coachs que es el mes de la carrera (482, 949: `desdeConfirmar` ya lo
  marca y la prensa manda); el gol o la tarjeta que la API acredita a otro
  jugador o equipo (642, 896, 910: el marcador manda); el /coachs atrasado con
  el DT que se fue (766, 880, 903: DT-DISCREPANCIA ya avisa); la sede o la
  fecha que la API no actualizó (814, 871, 882, 902); la sanción «probable»
  que la prensa corrige (877, 921: el detalle ya dice «confirmar en prensa»);
  y los campos que viajan en otro lugar del GET (`calculado.sinS`,
  `otrasFamilias.perfilDc`, `calculado.contraElOnce`: 678, 900, 944) —leé el
  contrato antes de reportar un campo ausente. Y desde la pasada del 31/10
  (mediodía): la roja que vale más de una fecha o el ciclo de amarillas con
  `conteoParcial` (993, 1007, 1012: la base solo infiere el partido siguiente
  y lo dice; la prensa manda); «sin ejecutor de penales» con menos de
  `PENALES_MUESTRA_MIN` partidos con eventos (995: la nota ya manda a la
  prensa; pasa en las ligas recién sumadas); el hándicap asiático −0,5 con la
  misma cuota que el 1 del 1X2 (1009: son la misma apuesta); el titular
  habitual contado sobre los onces en que estaba disponible (1013, 398/509);
  y un `contraElOnce` de ANTES de un rehacer: el rehacer pisa la apertura, así
  que reportá con el `xiReferencia` y la `senalXi` originales copiados en el
  detalle, o no se puede verificar (1021; la PRIMERA apertura queda en
  `GET /equipos/{id}/cadena`, que es contra la que el mantenimiento reproduce). Y desde la pasada del 31/10
  (tarde): el nombre del DT de /coachs en otro orden («Dario Insua Ruben»,
  1033: la comparación del DT no depende del orden); la primera captura del
  once sin formación, sin grid o con 10 titulares (1045, 988: el refresco a
  40 min la corrige si la API la publica); el orden de /constantes, que va del
  más nuevo al más viejo (1044, 782); la `zona` de la tabla F1, que es la de
  los onces recientes y no la del último grid (1042); y dos filas F1 con el
  mismo nombre que compartieron una hoja: son dos personas (1039). Y desde la
  pasada del 01/11 (noche): DTP-REHACER `tardio` con el once ya en el último
  depósito y la formación corregida DESPUÉS del pitazo (1053, 848: el detalle
  lo dice); la salida «pelota parada» del TDE (1058, 744: espera la v0.1.25);
  el bloque F cerrado con la ficha después del partido (1061: lo sellado
  antes del pitazo no se toca); la etiqueta `lectura_efe` (hoy `lectura`, 17/11/2026) del modo de fallo
  de Jev (1062, 794: insumo de la fase D, no juez); y un once que la API
  publica con 10 titulares (1060, 1045). Y desde la pasada del 02/11 (noche):
  el ONCE-SIN-FILA-F1 de un debut o recambio fuera de los últimos 3 onces
  (1069, 1118: con el once capturado la F1 ya lo suma como `delOnceOficial`, #1068); el once que la API publica
  después del pitazo (1072, 1081, 1145: la cola ya prioriza los partidos con
  parte); las capturas de «ambos marcan» anteriores al 27/10 (776, 1099); el
  límite del plan de Claude (1132: el latido ya lo pone en ámbar); y el «sin
  penales» o «sin otro ejecutor» con muestra corta o plantilla incompleta
  (1064, 1085, 1089, 1097). Y desde la pasada del 03/11 (mediodía): el
  ejecutor de penales que se fue del club y sigue en la lista con
  `enPlantilla: false` (718, 1154: va al final, la nota dice «ya no están en
  el plantel» y no cuenta como ejecutor vivo); el DT que vuelve al club y
  /coachs no registra la segunda etapa (1152: es el `desde` de la carrera,
  482/949, y /burbujas ya dice «aproximado: confirmar en prensa»); el
  sancionado por ciclo de amarillas que aparece en la hoja oficial (1156: la
  hoja manda y la F1 ya dice `cicloAmarillas: enLaHoja`); y la grafía rota del
  DT en la ficha que `identidad.mismo_dt` casa («S. Hoeneb» por Hoeneß, 1158:
  si no suena DT-VS-BANCO, el cruce ya la absorbió). Y desde la pasada del
  03/11 (tarde): el titular que la `senalXi` ANUNCIA y contraElOnce no cuenta
  como nuevo (1162: anunciado es referencia); la pieza del M2 —propia o
  rival— que pide rehacer aunque M1 y los duelos ya estén reescritos (1161,
  1163: DTP v1.5, el motivo dice «pieza del M2»); los titulares que la F1 trae
  con `fueraDePlantilla: true` (1167: la plantilla de la API no los tiene y la
  tabla los suma desde los onces); el ejecutor de penales con un id distinto
  del de su fila F1 (1168: dos ids de la API); y la fila F1 con nombre que no
  es el de su id, que el recibo ya avisa en `faltan` (1160, 938). Y desde la
  pasada del 03/11 (noche): el `desde` del DT vacío con fuente alineación
  (1184: a propósito, la prensa lo llena); ESPINA-SIGUE-EN-EXTREMO callada
  porque el `porque` nombra el extremo (1185, 874: la regla pide decirlo);
  el mismo jugador con dos ids o dos nombres entre la hoja, los eventos y la
  plantilla (1174, 1186, 1191: la app casa por id); la ficha de Venezuela o
  de la copa de Bolivia sin alineaciones, estadísticas o tarjetas (1176,
  1183, 1192); y la formación 4-1-4-1 contra 4-2-3-1 que no pide rehacer
  (1181: misma línea de atrás y un solo punta). Y desde la pasada del 04/11
  (mediodía): el lesionado largo o el que no sumó minutos y que la plantilla
  de la API no lista (1195: va en `fuera` sin `jugadorId`, el bloque F casa
  por nombre; la F1 lo suma recién con el once oficial, #1068); y el cierre del
  DTP contra un partido anterior al último, que viaja en
  `aperturaPrevia.cierreContra` de `GET /analisis/cowork/dtp/{id}` (1196: leé
  esa clave antes de reportarlo ausente). Y desde la pasada del 04/11
  (tarde): el id de la API que comparten dos jugadores de clubes distintos y
  saca a uno en `jueganEnOtroEquipo` (1208, misma clase que la 961: se carga
  sin `jugadorId`); el lateral con el carril cruzado en el grid de la ficha
  (1205, 987: es la columna que publicó la API); y 4-1-4-1 contra 4-2-3-1 sin
  rehacer (1203, ya decidido en la 1181). Y desde la pasada del 05/11
  (tarde): el `desde` del DT por el primer banco visto que la prensa adelanta
  (786, 1234: `_llegada_vista` solo lo da por confirmado si la hoja anterior
  trae a OTRO DT; si la API dejó al saliente en esa hoja, la prensa manda);
  el evento del tiempo añadido que la API guarda con el minuto ya sumado
  (1082, 1216: la ventana se ancla al reloj del gol); y la ficha de un partido
  con las estadísticas vacías (12 casos, todos `dato_api`: la API no las
  publica para esa liga). Y desde la pasada del 06/11 (mediodía): la etiqueta
  EN_CRISIS de un equipo que gana (1252: el criterio G2 es «3 derrotas
  seguidas O DT nuevo en 4 semanas», `calendario.CRISIS_DT_DIAS`, y viaja con
  su `dato`); el titular de la temporada que no fue titular en los últimos 10
  onces y no está en la F1 (1253, 809: el probable de la prensa lo suma con su
  `jugadorId`); y una liga sin regla de amarillas en `sanciones.UMBRALES`
  (1254, 1373: decidido con la #1067, PR #475 —una competición entra a
  `UMBRALES` solo con su reglamento—; la prensa manda). Y desde la
  pasada del 06/11 (tarde): el rehacer que no rehízo el EFE, el B6 del arquero
  nuevo ni la tabla F1 (1257, 1265: el paso 4 del modo `rehacer` los deja como
  estaban; el veredicto lo lee); el once que la API publica a minutos del
  pitazo (1264, familia de la 1072); y la sanción que la prensa dio y la base
  no (1263: si `f1/{id}` no la tiene en `sancionados` ni en `baja`, la fuente
  fue la prensa y la hoja manda). Y desde la pasada del 07/11 (noche): el
  banco de la API con el DT que se fue y que la prensa desmiente (1268, 1153:
  DT-VS-BANCO ya avisa; se corrige con la llave en `bancoDesmentido`); las
  tarjetas de las ESTADÍSTICAS de la ficha que no cuadran con los eventos
  (1274: nada las lee, manda `fixture_eventos`); y la fila F1 del parte sin
  `jugadorId` que no casa con un apodo de la hoja (1272, 1242: copiá el id de
  `f1/{id}`, es el cruce exacto). Y desde la pasada del 07/11 (mediodía): la
  lesión de esta semana que la API no lista o deja «Questionable» (1279:
  `jugador_bajas` es lo que da /injuries, la prensa del parte manda); una
  burbuja de otras familias larga y sin `cuidado` cuando su estado es banal
  (90 %+) o tiene menos de 3 burbujas previas (`record: null`; 1289, 834); la
  plantilla de `/equipos/{id}/plantilla` más corta que la F1 (1291, 1167: es
  la de la API, la F1 suma los onces); y la `linea` o el `caso` de
  `casosBloque` con nombres de otro partido (1293: es prosa del cierre que lo
  escribió, la `fecha` es la calculada). Y desde la pasada del 07/11
  (tarde): DT-DISCREPANCIA que sigue sonando con `dt.banco` declarado con
  fuente (1296, 1302: DT-VS-BANCO se apaga a propósito, 1103; la que queda
  avisa de /coachs atrasado, 766/880/903); la hoja de la API sin entrenador
  (1301: sin nombre no hay cruce, se declara `dt.banco` si hace falta); el F2
  del TDE en 1 con 3 días de descanso o menos (1300: es el tramo alto de la
  rúbrica, moverlo es revisión del TDE); y una «posible identidad» entre dos
  nombres sin efecto en el parte (1303): corré
  `identidad.mismo_jugador(a, b)` antes; si da False son dos personas y la
  app los trata así. Y desde la pasada del 07/11 (noche): la «Red Card»
  después de una amarilla sin el detalle «Second Yellow card» (1309: puede ser
  directa, el detalle ya pide confirmar en prensa); el `5-3-2` del `xi` con un
  `capturadoEn` anterior a la formación (1315: `formacionAlCerrar` vacío dice
  que la formación llegó en un refresco); el mismo jugador con dos registros de
  la API y nombres distintos («M. Ubandoma» / «M. Isah», 1314: sin nombre ni id
  común no hay regla); 5-4-1 contra 3-4-1-2 o 3-5-2 contra 3-4-2-1 sin rehacer
  (1311: misma línea de tres con carrileros, 734/1240); y un DTP-REHACER
  `sinRehacer` con el once a tiempo sin más dato (1305, 1270, 1401: la #1052
  se cerró rotando la sesión; reportalo SOLO con la respuesta de `/rehacer` del
  disparo que no lo trajo o el GET del parte antes del pitazo, que es lo único
  que deja ver la causa). Y desde la pasada del 08/11 (mediodía): el F2 o los
  `diasDescanso` «un día corto» (1322: son días ENTEROS por las horas entre
  saques, 769); `cierreContra` null del lado cuya apertura previa ES el último
  partido (1319, 1196: solo viaja cuando no lo es); la roja UEFA `senal` en
  `/equipos/{id}/plantilla` y `ruido` en `f1/{id}` (1327: la plantilla no sabe
  de qué partido se trata, 1178/1193); el `rolSugerido` del arquero sobre
  todos los onces y el de campo sobre los onces en que estaba en la hoja
  (1334, 879 y 398/509); RECIÉN ASCENDIDO durante toda la primera temporada
  (1335: se verifica con `/ligas/{id}/standings?temporada=<anterior>`); un
  falso positivo de COHERENCIA-* que se arregla reescribiendo la prosa (1336:
  Jev no es determinista y el revisor lo cuenta); y el titular de la temporada
  sin fila porque no jugó los últimos 10 onces (1318, 1253: el probable de la
  prensa lo suma con su `jugadorId`). Y desde la pasada del 08/11 (tarde): la
  tabla de un torneo corto que «no sale» con la temporada del año (1340: la
  temporada es la de la API; en la Liga MX el Clausura 2026 es la temporada
  2025: pedila con `temporada=<año−1>&fase=Clausura`); 4-1-4-1 contra
  4-2-3-1 que no suena DTP-REHACER aunque el otro lado sí haya sonado y falte
  un titular de la referencia (1342, 1343: el umbral es 3 ausentes, 1181); el
  titular de la hoja sin `jugadorId` (1354: lo publica así la API, el bloque F
  lo casa por nombre); el evento VAR «Penalty confirmed» que no terminó en
  penal (1355: es el evento de la API, se cobran el marcador y los goles); y ONCE-SIN-FILA-F1
  con 1, 2 o 3 titulares que el rehacer no rehízo en la F1 (1339: sumalo a la
  #1068, que espera la decisión; 1265). Y desde la pasada del 10/11
  (mediodía): la sede de la ficha con el local nominal que juega en la cancha
  del visitante (1361, 832, 814: la API no publica el traslado; la sede real va
  en el parte); la cuota extrema o sin línea visible del mercado de goles en un
  cruce de categorías muy distintas (1363, 831: llega así de la casa); el IE
  null cuando falta el F2 del motor (1358, 433: Disciplina 21, el ISE sale
  igual); y el equipo de categoría no ingestada sin plantilla ni calendario en
  una copa (1356, 1147: desde el 10/11 el descanso, el P1a y la cancha neutral
  de ese equipo ya salen «sin dato», #1357/#1366/#1360). La ONCE-SIN-FILA-F1
  de un titular del once oficial ya no va a la #1068: desde el 10/11 la F1 lo
  suma como `delOnceOficial` (PR #487); en un parte depositado ANTES del once
  sigue sonando hasta el rehacer (por diseño), pero si suena en uno depositado
  con el once ya capturado, es código otra vez. Y desde la pasada del 11/11
  (mediodía): la apertura del DTP sin XI que un segundo depósito «sin dato:
  no hay once» no reemplaza (1365, 617/581: solo la pisa UNA vez una apertura
  CON XI, decisión del usuario del 25/10, PR #236); el reventón del veredicto
  que se cobra sobre la familia TOTAL aunque la de la condición haya cortado
  (1375: manda la total, REVENTON §13; la de la condición viaja como dato);
  y el partido de un homónimo de otro país en la base de un equipo de interés
  (1371, 1378: `backend/partido_ajeno.py` ya lo saca de la historia, el nivel y
  el calendario; el escaneo lo marca a propósito). Y desde la pasada del 11/11
  (noche): el parte de una copa sin alineaciones que queda en `pendiente_xi`
  al cerrar el veredicto (1380, 941: con la ficha sellada sin once va a
  `nuncaVaALlegar` mientras no hay veredicto; después ese estado es la
  constancia de que el bloque F no cerró). Y desde la pasada del 14/11
  (mediodía): la prosa de `documentos[]` que un rehacer tomado a menos de
  20 min del pitazo no alcanzó a reescribir con el rol del que entró (1407,
  1219: la regla está en el paso 4 de `modos/rehacer.md` y no hay código
  que arreglar; si no llegás, decí en `notas` del parte qué prosa quedó con
  el once viejo, así el veredicto no la lee como análisis); y la tabla de posiciones sin los puntos que
  quitó un fallo administrativo (1405, 694: la tabla se calcula de los
  resultados de la base y no tiene fuente para una deducción; el dato de la
  prensa va en `notas` del parte).
  Y desde la pasada del 14/11 (tarde): el `aperturaNoGuardada` del recibo de
  un rehacer con una apertura con XI ya en la cadena (1409, 749: manda la
  primera; el DTP del parte sí se rehízo); «X y Y desde el banco» con X
  titular, que suena FUERA-EN-LA-HOJA (1410: por el texto no se distingue de
  los dos en el banco; escribí cada uno con su lugar); y el mismo jugador
  con otro apellido en la API y en la prensa («Alberto Baio» / «Alberto
  Costa», 1412: poné el `jugadorId` de la hoja en la fila de la prensa; por
  nombre no se casa una pila sola, 1386).
  Y desde la pasada del 15/11 (noche): el DT suspendido que la base no
  marca porque la API no publicó la roja (1424, Di Noia en Maldonado: la
  ficha del partido anterior trae 0 rojas; cuando la API la publica, la
  agenda trae `dt.expulsado`, 919/920): la prensa manda y va en `dt.banco`.
  Y desde la pasada del 15/11 (mediodía): el `actualizadoEn` del parte que
  se mueve cuando `xi/auto` recaptura el once después del final (1221, 1394:
  es informativo; el orden parte/pitazo, la simulación y el filtro «depositado
  antes del pitazo» leen `deposito_previo_en`, que sella solo el POST de la
  corrida); y el `dos-partidos` de un equipo con liga y copa a 24 h justas
  (1398, 1399: Alianza Atlético y Cristal, Liga 1 el 14/11 y Copa de la Liga
  el 15/11: es la fecha de la API, la agenda ya lo marca en `conflicto` y el
  parte confirma la fecha en prensa). Desde el 14/12/2026 el umbral es 36 h
  (`jugadores.HORAS_CHOQUE`, 1574: SC Braga con la Taça el 16/12 a una hora
  provisoria y la Conference el 17/12, 29 h): dos partidos del mismo equipo
  en días seguidos que el calendario o la agenda ya traen con `conflicto` no
  se reportan. Se reporta si chocan a menos de 36 h y NO viajan con
  `conflicto` (la regla no los vio), o si la fecha resulta ser un aplazado sin
  marcar (un partido que ya no se juega ese día), con la fuente.
  Y desde la pasada del 16/11 (tarde): el partido de la fecha que pasó y
  sigue «programado» sin marcador (1429, 1433: Alianza Lima–Cajamarca y dos
  más de la Liga 1 del 14/11, aplazados por la fecha FIFA que la API no
  marca; el extractor re-pide por fecha hoy−3d..+10d en cada corrida y
  `sanar_fechas` después, así que la base trae lo que da la API): el parte los
  trata como no jugados y no se reporta mientras la API no cambie. Se
  reporta si la prensa da el RESULTADO y la base sigue sin él después de una
  corrida. Y la hoja de la API de una selección con el DT anterior en el
  banco (1431: Nagelsmann y Stojković en las hojas de octubre de la Liga de
  las Naciones, Klopp y Paunović según la prensa): la disciplina 30 lee la
  hoja y DT-DISCREPANCIA ya avisa; la prensa manda y va en notas.
  Y desde la pasada del 18/11 (mediodía): el banco probable (sin el once)
  con alguien que hoy no puede estar porque murió, se retiró o se lesionó
  hace días, cuando la base NO capturó la hoja del último partido del equipo
  (1443: De Miguel, del Tenerife, fallecido el 03/11; la hoja del 15/11
  contra el Ceuta sin capturar). Desde el PR #575 el banco probable deja
  fuera a quien no está en ninguna de las 2 últimas hojas CAPTURADAS
  (`banco.CONVOCATORIAS`), y la API no marca a un jugador fallecido: el parte
  lo saca a mano y lo dice en notas. Se reporta si el jugador sigue en la
  lista con 2 hojas capturadas posteriores a su ausencia en las que no
  figura.
  Y desde la pasada del 20/11 (noche): el lado que queda en `dtEquivocado`
  con `disputado: true` después de declarar `dt.banco` con fuente (1450:
  Alcoyano–Mallorca, la hoja con «Luis Garrido» y la crónica con Fran
  Alcoy). Es por diseño (`parte.MOTIVOS_BANCO` y `dt_equivocado`): queda a
  la vista, pero NO aparta el caso, porque `lecciones._casos` pone en
  cuarentena solo los lados no disputados. No hace falta desmentir el banco.
  `dtEquivocado` sale vacío solo cuando el nombre declarado casa con el banco
  de la hoja o cuando la hoja no trae entrenador. Se reporta si un lado
  `disputado` aparece igual en una cuarentena automática.
  Y desde la pasada del 20/11 (mediodía): la coherencia (Jev) sin evaluar
  por timeout o falta de red (1451, 894: con varios depósitos a la vez Jev
  puede no contestar en `jev.TIMEOUT` × 3 intentos; el parte se deposita
  igual, el recibo trae `coherencia.error` y el revisor lo cuenta en
  `noEvaluados`). Si querés el guardrail en ese parte, re-depositalo igual
  al final de la corrida, de a uno, y vuelve a evaluar; no se reporta. Se
  reporta si `GET /analisis/cowork/revisor` da errores en más de la mitad
  de los partes de una corrida (Jev caído, no saturado). Y el partido de la
  agenda sin cuotas prepartido en la app (1453, 1261, 1267: decidido por el
  usuario en la #1379, dato de la API sin regla nueva): el escaneo lo marca
  con su chequeo `sin-cuotas` (informativo desde el 18/12/2026: no se
  deposita) y el parte usa la casa de la web con fuente y hora. Se reporta
  si el latido da `cuotasPrepartido` en alarma (la captura dejó de correr). Y el ciclo de amarillas que la prensa
  da y la base cuenta más corto en una liga con `amarillasSinRegla` (1452,
  Primera de Uruguay: Queiroz con 5 según la prensa y 2 en la base): sin
  la regla la base no afirma el ciclo y la prensa manda (1254, 1373, 1263).
  Se reporta, con el reglamento citado, si conseguís la regla de esa
  competición: entra a `sanciones.UMBRALES`.
  Y desde la pasada del 21/11 (mediodía): la coherencia (Jev) con **402
  «Insufficient credits»** (1468, 1471: la cuenta de Jev sin saldo; no es
  timeout ni saturación, 1451). Es del usuario (recargar) y ya espera en
  «Decisiones pendientes» como #1468: mientras esa siga en `usuario`, no se
  reporta otra vez; el parte se deposita igual y el error queda sellado en
  `coherencia`. Se reporta si el 402 sigue después de que #1468 pasó a
  `resuelta` (la recarga no alcanzó o la clave es otra).
  Y desde la pasada del 22/11 (noche): **la ficha incompleta o incoherente que
  trae la API** —eventos cortados o sin cambios, ficha sin eventos de un
  partido demorado o suspendido, posesión invertida respecto de los pases, la
  plantilla con el jugador en otro club— (1481-1484, 1490; familias #27, #94,
  #447 y #2, decididas por el usuario en la #1379: dato de la API, cubierto
  por su alerta o por la prensa, sin regla nueva). El veredicto se cierra con
  la prensa y lo dice en `notas`; no se reporta. Se reporta si la app CALCULA
  algo mal con esa ficha (un `avanza`, una ventana del TDE, una sanción) o si
  la misma ficha sigue incompleta 48 h después del partido.
  Y desde la pasada del 25/11 (mediodía): **el aplazado que la API todavía
  da en la fecha vieja** (1505, Clausura de Paraguay: 1632068, 1632069 y
  1632071 «NS» el 25/11 21:00Z, y la programación oficial los da el 29/11).
  Es la misma causa que la #1429 (la API publica tarde la postergación; el
  extractor re-pide por fecha hoy−3d..+10d y la base la sigue), que espera la
  decisión del usuario en «Decisiones pendientes»: mientras esa siga en
  `usuario`, un partido YA reportado no se reporta otra vez. Sin ciego ni
  parte, una línea en el resumen con la fuente; el escaneo ya lo marca
  `sin-cuotas`. Se reporta, con la fuente, un partido NUEVO aplazado sin
  marcar (entra a la misma familia), o el ya reportado si la API lo movió y la
  base sigue con la fecha vieja después de una corrida del extractor.
  Y desde la pasada del 26/11 (mediodía): **EFE-RECOMPUTO-PENDIENTE que no
  suena** con un once rotado (1503 Como–AEK, 1511 Brujas–Liverpool y
  Atlético–Viking; las dos por diseño en 48 h). La regla es la de
  `parte.alerta_recomputo_efe` (1068 paso 2, aprobada con la EFE v1.10): cuenta
  SOLO los titulares fijos (🔴 TF de la tabla F1) que el parte no declaró, y
  suena con `RECOMPUTO_MIN_TITULARES` = 3 o con el arquero TF en el banco; un
  TH o un ROT (el arquero que alterna incluido) no cuenta, y la nota del bloque
  B «recomputado con el once» con los puntajes A–E movidos la calla (1467).
  Antes de reportar, contá en `GET $B/analisis/cowork/f1/{fixtureId}` cuántos TF sin declarar
  arrancaron afuera; se reporta solo si son 3+ (o el arquero TF) y la alerta no
  está en el parte. Y la **cuarentena por DT equivocado que no aparece en el
  campo `cuarentena` del parte** (1497): ese campo es el de la llave maestra;
  la automática la calcula Aprendizaje al leer (`lecciones.py`, desde
  `dt_original_json`, 712), así que corregir el DT con `POST …/dt` basta. Se
  reporta si el caso con `dtEquivocado` sin `disputado` sigue contando en las
  métricas de Aprendizaje.
  Y desde la pasada del 28/11 (mediodía): el `conConflicto` de `xi/auto` con
  `localInvertido: true` (1522, Racing–Liverpool de Montevideo: la API invirtió
  local y visitante después del parte). Lo grita el chequeo `local-invertido`
  del escaneo, que el mantenimiento deposita, y el parte lleva la alerta
  LOCAL-INVERTIDO: no se reporta aparte. Un «casa con 0 de 11» SIN
  `localInvertido` sí se reporta, con el lado y el fixture.
  Y desde la pasada del 29/11 (mediodía): la «Red Card» de la LISTA DE BAJAS
  de la API (`baja.detalle: "Red Card"`) con `lectura: "desmentida"` en la F1
  (1529, Kabasele en Udinese–Fiorentina: baja del 29/08, jugó después con 0
  rojas). Los sancionados salen de los eventos de la base
  (`backend/sanciones.py`, la hoja manda), no de esa lista: si
  `f1/{id}` no lo trae en `sancionados` y la baja dice `desmentida`, no hay
  sanción. Se reporta si la ficha del último partido de la competición trae
  la roja en los eventos y `sancionados` no la tiene.
  Y desde la pasada del 30/11 (noche): **EFE-EMPATE-TECNICO que no sale con
  una T.54** cuando la brecha de los EFE está por debajo de 5 puntos (1539,
  Santa Fe–Nacional, 71,2 contra 68,3: `parte.BRECHA_EMPATE_MIN`; sin brecha
  grande no hay ventaja que cortar). Y **`ausentesDeLaReferencia` vacío
  después de un rehacer** que escribió el once oficial en `senalXi` (1536:
  lo que la señal anuncia cuenta como anticipado, regla de Villa 17/10): no
  hay ausente si la apertura vigente lo nombra.
  Y desde la pasada del 01/12 (noche): **el `jugadorId` NEGATIVO de la
  ficha** (1541, Tomás Ferreira Rodrigues en Vitória SC–Estrela): es el id
  sintético que la ingesta le pone, estable por nombre, al jugador que la API
  manda sin id (`ingesta/ficha_partido.py`). Nunca choca con uno real, y
  `ficha_tactica.ids_de_la_hoja` lo cambia por el real solo si el nombre casa
  con UN jugador de la plantilla. Se reporta si un id negativo aparece casado
  con la fila F1 de OTRO jugador. Y **`xi.ids` con una LISTA de ids bajo un
  mismo nombre** (1540, los dos «T. Palacios» de Estudiantes, titular y
  suplente): es la regla de la 372 (los homónimos de la hoja, en su orden).
  Antes de reportar, mirá `equipos.{lado}.disponibilidad.jugadores` en
  `GET /analisis/cowork/{id}`: cada id con su `hoja` («titular» / «banca»).
  Se reporta solo si los dos quedan en la misma fila o con la `hoja` cambiada.
  Y desde la pasada del 01/12 (mediodía): **`falsadorCumplido` dispar en un
  falsador MIXTO** (cláusulas «(1X2)» y «(marcador)», se cumplió solo la del
  marcador): entró tres veces (1421, 1544, y la decisión en #1402). Es UNA
  decisión de contrato que espera al usuario en «Decisiones pendientes»
  (#1402: si el booleano juzga solo el 1X2 o cualquier cláusula). Mientras
  tanto no se reporta: el veredicto anota en `notas` «falsador mixto:
  cláusula del marcador cumplida» para que la corrección sea mecánica cuando
  el usuario decida. Se reporta solo si el usuario ya decidió (#1402 cerrada)
  y un veredicto nuevo carga el booleano al revés de esa regla.
  Y la **escala de un equipo que bajó a una liga fuera de la base** (1545,
  Huesca en Primera Federación con «Segunda»): desde el PR de la 1545 la
  base lo da «fuera del padrón» con `dejoLaLiga`. Se reporta si
  `GET /equipos/{id}/burbujas` → `escala.equipo` todavía muestra la liga
  vieja cuando esa liga ya juega la temporada nueva sin él.
  Y desde la pasada del 02/12 (tarde): el motivo «once: N titulares que no
  estaban en el XI de referencia» de DTP-REHACER **no nombra a los que la
  apertura ya anunció** en `senalXi` o `rolesReasignados` (1553, Medellín:
  Loboa, anunciado al doble pivote). Es la regla de `dtp_cowork.rehacer` y no
  un conteo corto. Se reporta solo con el `xiReferencia` y la `senalXi`
  ORIGINALES copiados en el detalle, y si el que falta no está nombrado en
  ninguno de los dos. Y **«f1 no trae las filas `delOnceOficial`»** (1550,
  Arosa–Celta): `GET …/f1/{id}` las arma con el once capturado. Antes de
  reportarlo, mirá en `xi.{lado}.capturadoEn` del parte que el once ya
  estuviera, y copiá en el detalle la hora de tu consulta y las claves que
  leíste.
  Y desde la pasada del 04/12 (noche): **el autogol o el penal que la salida
  de una rama del TDE clasifica `otra_via`** aunque nazca de la vía escrita
  (1565, Paranaense–São Paulo: el autogol de Benavídez tras la entrada por la
  espalda del carrilero). Es la disciplina 61 del TDE (v0.1.23) y la app la
  aplica en `veredicto._otra_via` (1271). Si el veredicto cree que ese gol
  debería leerse como la vía, va como lección del TDE (la decide el usuario
  en Aprendizaje), no como incidencia.
  Y desde la pasada del 08/12 (mediodía): **el sistema declarado distinto
  del oficial que contraElOnce no cuenta como cambio**, en cualquiera de sus
  formas (familia 606: 606, 1214, 1240, 1311, 1570, cinco cerradas
  `por_diseno`; la última, 4-3-3 declarado contra 4-2-3-1 oficial). La regla
  es `dtp_cowork._forma`: con cuatro atrás solo cuenta si juega con dos
  puntas o con una/tres (4-3-3, 4-2-3-1, 4-1-4-1 y 4-5-1 son una forma;
  4-4-2 y 4-2-2-2, otra), y con tres o cinco atrás las puntas no cuentan
  (3-4-3, 3-4-2-1, 3-4-1-2 y 5-4-1 son la misma, 734). El cambio de roles
  dentro de la misma forma lo leen los roles contra el grid (`rolesVsGrid`,
  decisión pendiente en la #1232). Se reporta solo si cambia la línea de
  atrás (cuatro contra tres/cinco) o, con cuatro atrás, el número de puntas
  entre dos y una/tres, y contraElOnce no lo marca.
  Y desde la pasada del 15/12 (noche): **`fichasDisparadas: null` en un
  parte depositado antes de la etapa 3 de DEUDA 51** (1577: Juventus–Monza,
  Hull–Tottenham y U. Católica–Everton, depositados el 14/12). Las fichas se
  sellan en el depósito ANTES del pitazo (`disparo.sellar`) y la etapa 3
  entró el 15/12 a las 01:21 UTC; `docs/openapi.yaml` dice que va null en
  esos partes, y el veredicto no las sella con el partido jugado. Se juzga
  con `GET …/{id}/fichas` y se dice en notas. Se reporta solo si un parte
  depositado DESPUÉS del 15/12 a las 03:00 UTC llega sin ellas.
  Y **la roja con minuto negativo del DT o de un suplente que no entró**
  (1578, U. Católica–Everton: Garnero y Ó. Opazo al -5): la del DT la saltea
  `cuerpoTecnico` (155) y la del suplente `veredicto._rojas` por `_en_cancha`
  (655, 1561), así que los tramos y la autopsia no la ven; las sanciones sí
  la cuentan, por reglamento. El minuto es el de la API. Se reporta solo si
  una roja así mueve el número en cancha de los tramos o si una roja del
  banco no sale en las sanciones.
  Y desde la pasada del 16/12 (tarde): **EFE-RECOMPUTO-PENDIENTE que sigue
  sonando en un parte jugado que el rehacer SÍ atendió** (1576 Zamora–Betis,
  1583 Castellón–Albacete y Girona–Alavés, Copa del Rey: el once 27-28 min
  antes del pitazo, el rehacer reescribió DTP, TDE y matriz con la hoja y los
  puntajes A–E no se movieron, así que no escribió «recomputado con el
  once»). La alerta queda declarada para el veredicto, por diseño
  (`parte.alerta_recomputo_efe`, EFE v1.11, 1467/1470). Desde el 17/12
  (#1586, Cádiz–Sporting) el escaneo ya no la marca `recomputo-sin-atender`
  cuando el parte se re-depositó después del once y antes del pitazo; si
  aparece igual, el mantenimiento la cierra remitiendo a la #1576.
  El veredicto la juzga como disciplina del skill (B y F con ≥ 3 rotados), no
  la reporta. Se reporta si el rehacer NO corrió con el once en mano antes del
  pitazo (sin la línea «Rehacer con el once oficial» en notas).
  Y desde la pasada del 17/12 (noche): **la lección con una ficha del CIERRE
  que no está en `fichasDisparadas` del parte y no da LECCION-ID-NO-DISPARO**
  (1588: `DTP-M5-rehacer-tardio` en Cádiz–Sporting, Bucaramanga–Santa Fe y
  Mineros–ABB). Por diseño desde el PR #743 (#1584): las fichas que se
  escriben en el cierre o el veredicto (`disparo.es_de_cierre`) se suman al
  sello al cerrar (`leccion_id.disparadas_del_parte`), así que el recibo no
  avisa (FALLAS clase 6, `backend/test_leccion_id.py`). Se reporta si una
  ficha de ANTES del pitazo que no disparó pasa sin el aviso.
  Y la **roja que el mismo partido desmiente** (1587, Andorra–Tenerife: el
  expulsado al 4' pateó en la tanda): desde el PR #746 no cuenta para los
  tramos, el objetivo del TDE, las sanciones ni la F1
  (`sanciones.roja_desmentida`). Se reporta si una roja falsa SIN ningún
  evento posterior del jugador mueve los tramos (la prensa la desmiente y la
  base no tiene con qué).
  Y desde la pasada del 19/12 (tarde): **el mismo jugador con dos ids y DOS
  APELLIDOS distintos en la base** (1605, Lommel–La Louvière: 544505 «M. Isah»
  y 392187 «M. Ubandoma» son Mustapha Isah Ubandoma; la F1 los trae en dos
  filas). Es la causa de 1174/1186/1191 (la app casa por id) y la regla de
  identidad no los funde a propósito: sin el mismo apellido no hay fusión
  segura (673). El parte los une en UNA fila con `idsAlternos` y lo dice en
  notas; los chequeos contra la hoja casan por esos ids. Se reporta si, con
  la fila y sus `idsAlternos` declarados, una alerta contra la hoja (FUERA-EN-LA-HOJA,
  DTP-REHACER, EFE-RECOMPUTO-PENDIENTE) igual lo da por ausente.
  Y el **`recomputo-sin-atender` del escaneo** ya no marca el once que llegó
  sin un disparo útil de rehacer (#1607, PR #759: la misma regla que el
  `momento` `tardio` de DTP-REHACER); el hueco de la grilla antes de las 10
  de Lima es la decisión #1594: un partido de esas horas sin rehacer no se
  reporta mientras esa siga en `usuario`.
  Y desde la pasada del 21/12 (noche): **la ventana del TDE que cobra un gol
  recibido yendo arriba por uno o por dos, o en empate** (familia 147: 1463,
  1622, Charleroi 2-3 Genk): es la disciplina 24 en
  `veredicto.clase_ventana` (#1137): la rama se abandona solo con 3 de
  diferencia, con el foco ya roto (3 recibidos) o, en una ECHADA, con el foco
  ya perdiendo. Qué mecanismo fue el gol (echada con ventaja o
  sobreexposición) es la lectura del cierre y va como lección del veredicto;
  la ventana no tipifica el gol por la vía. Cambiar eso es una revisión del
  TDE (del usuario). Se reporta si la ventana cobra con 3 de diferencia o
  con el foco ya en 3 recibidos.
  Y desde la pasada del 22/12 (noche), con las copas nacionales en juego:
  **la cuota 1X2 de copa con el empate casi en cero** (1598, Lannion–Le Mans
  y Saint-Pierre Milizac–PSG de la Coupe de France: 1,02-1,07 al grande y el
  empate a 4-7 %). Es el «Match Winner» de varias casas que coinciden, desde
  la primera captura: el mercado espera una goleada. Un mercado «para
  clasificar» no tendría empate, y `cuota_mercados.cuota_key` guarda solo
  «Match Winner»/«Fulltime Result» (los de prórroga quedan fuera por
  `_BETS_FUERA`). La cifra es la de la casa y el parte la lee como está. Se
  reporta si `GET /cuotas/{id}/casas` muestra que el 1X2 guardado no casa con
  el «Match Winner» de las casas.
  Y **el XI de referencia sacado de la prensa sin fecha o de otra temporada**
  (1610, Chambly–Épinal: la liga del equipo no está en la base y el once de
  la prensa era del año anterior). La app no lo da y lo dice: `GET
  /analisis/cowork/dtp/{id}` trae en `faltan` «M1 sin XI de referencia».
  Exigir la fecha del once de la prensa es una regla del skill DTP (del
  usuario); llega por las lecciones de insumo DTP-M1-xi-referencia y
  EFE-F-xi-referencia del veredicto. Se reporta si la app ofrece como
  referencia un once de la base de otra temporada.
  Y **un estado de `fuera` que no es `baja` · `duda` · `descanso`** (1629,
  29/12/2026, rehacer de Hull–Leeds: Mendy, que no está en la hoja oficial,
  iba con estado «fuera»). El contrato acepta solo esos tres
  (`docs/openapi.yaml`, `fuera.estado`; `parte._fuera`, incidencia 807): lo
  desconocido se guarda «baja» y vuelve en `rechazos` con lo esperado, y pesa
  igual en el IP. El que no figura en la hoja es una **baja** con el motivo
  «no figura en la hoja»: escribilo así y el rechazo no sale. Se reporta si
  un estado de los tres vuelve cambiado en el GET.
  Y desde la pasada del 31/12 (noche): **el DT de la base que UNA sola
  fuente de prensa contradice** (1630, Felgueiras 1932 en la Taça: /coachs
  con un registro de 157 días, la ficha sin entrenador y una previa que
  nombraba a otro técnico). Es el /coachs atrasado (766/880/903, FALLAS
  clase 2). Lo cubren el chequeo `dt-sin-confirmar` y COWORK.md §A: un
  registro de más de 7 días se confirma en prensa, y si la prensa desmiente
  a la API va `dt.banco` en el parte o `POST …/dt` en el veredicto
  (ENC-V-banco-dt). Con una sola fuente no se corrige: va a la lección de
  insumo (CW-4-dt-base-fiable) y no se reporta. Con una segunda fuente se
  corrige con `POST …/dt`, que tampoco se reporta. Se reporta si ese POST
  falla o si el DT corregido no sale en el GET.
