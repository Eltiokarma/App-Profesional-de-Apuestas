# Deuda declarada, historia y siguientes pasos

Salió de `CLAUDE.md` el 03/11/2026 (pedido del usuario, para bajar el costo de
tokens): `CLAUDE.md` se carga solo en CADA paso de CADA agente que trabaja en
el repo —las rutinas de partes, veredictos, rehacer y mantenimiento y cada
subagente por partido— y esta historia (14 mil tokens) no le sirve a quien
analiza un partido. Acá está entera, sin cambios: se lee cuando hace falta
(el mantenimiento al clasificar una incidencia, quien revisa un skill, quien
retoma un pendiente del usuario). Lo NUEVO que se sabe roto o pendiente se
anota acá, no en `CLAUDE.md`.

## Deuda declarada (lo que se sabe roto o pendiente)

Está acá y no en la cabeza de nadie porque un pendiente que solo existe en una
conversación se pierde en la siguiente.

1. **El frontend recibía la llave maestra.** CERRADA (24/09/2026): la web
   lleva `SAD_TOKEN_WEB` (solo lectura) en `VITE_API_KEY` —en Vercel va como
   tipo **Config**: un Secret con prefijo `VITE_` no se puede guardar—, la
   maestra se rotó (se había filtrado en un chat el 23/09) y vive solo en el
   🔑 del navegador del dueño. Verificado por el usuario: la web carga y el
   modo administrador escribe. Queda, a conciencia: cualquiera con el link
   LEE los datos (no modifica ni gasta); cerrarlo del todo pide un login.
2. **Los DT de la ficha estaban viejos.** En la corrida del 16/09, 17 de 22
   entrenadores eran el SALIENTE (Bucaramanga con un DT de 2019). Causa
   encontrada: `/coachs?team=` devuelve a todos los que pasaron por el club
   y deja etapas viejas sin `end`; la ingesta tomaba la PRIMERA etapa abierta,
   que es la más antigua. Arreglado en `elegir_entrenador`
   (`backend/ingesta/jugadores.py`): manda la última alineación capturada y,
   si no, la etapa abierta con el `start` más reciente. Lo guardado con la
   regla vieja se rehace con `SAD_JUGADORES_SOLO_DT=1` durante UNA corrida
   programada (o `--solo-dt` a mano): 1 request por equipo. El `desde` trae
   el día 01 porque la API conoce el mes, no el día. El prompt (v2.5) sigue
   obligando a confirmar el DT en prensa antes de puntuar el bloque A.
   **Pendiente del usuario (16/09/2026, 18:00 Lima):** la variable ya está
   puesta en Railway; tras la primera corrida programada hay que QUITARLA,
   y la siguiente corrida de Cowork dirá si los DT ya salen bien. Desde el
   19/09 el refresco diario de `--dt-agenda` (punto 6) hace este trabajo
   solo para los equipos que juegan; la variable sobra.
3. **Colisión de nombres F3/F4.** RESUELTA sin renombrar (24/09): cada mención
   dice de qué skill habla. «No mandes F3 ni F4» es la alerta F3 y la
   rotación F4 DEL EFE (las calcula `bloque_f.py`); los indicadores F3/F4 del
   TDE SÍ van en `tde.bloques[].indicadores`. Lo dicen el prompt
   (`docs/COWORK.md`, con un recuadro) y el contrato que devuelve el backend
   (`loQueNoSeManda`). Renombrar habría desalineado los skills.
4. **Bucle de aprendizaje COMPLETO** (24/09): A (antecedentes,
   `GET /analisis/cowork/antecedentes/{id}`, solo partidos anteriores), B, C y
   D (dossier, `GET /analisis/cowork/revision/{skill}` + «Ver dossier»). Lo que
   falta es USO: casos ciegos en la cohorte vigente.
5. **Onces de ligas sin cobertura.** Medido el 24/09 con `ficha_partido
   --estado` (6.651 fichas, 44 % sin once): NUNCA dan alineaciones Paraguay
   División Intermedia (251), Venezuela Segunda (300), Bolivia Nacional B
   (710), Uruguay Segunda (269), Ecuador Serie B (243) y Copa Colombia (241);
   la mitad de las veces, Primera B de Chile (266) y de Colombia (240). Para
   esas el pantallazo a mano es el procedimiento (`nuncaVaALlegar`). La
   ingesta ya no paga por ellas: aprende la cobertura por liga (≥ 10 fichas
   sin un endpoint → no se pide; 1 de cada 20 sondea por si empieza a darlo)
   y no pide fichas de amistosos (`LIGAS_RUIDO`).
6. **Lo que la corrida de Cowork del 16/09 vio** (23 partes verificados
   contra prensa). Lo del DT, la agenda, el timeline, el contrato y
   `proximo=` se arregló en su momento; los cuatro puntos que quedaban
   anotados están hechos y quedan así:
   - **Calendarios y planteles vacíos en equipos que entran por el torneo**
     (Beşiktaş, NEC, Marsella, Crystal Palace, Torreense, Bournemouth).
     HECHO: `extractor.equipos_de_interes()` = los equipos de la edición
     vigente de un torneo internacional de clubes (`LIGAS_INTERNACIONALES`,
     una sola lista que la agenda importa); del feed por fecha se guardan
     TODOS sus partidos, estén en la liga que estén (0 requests), la purga
     de NS los respeta, `sanar_equipos_interes` les pide UNA vez la
     temporada doméstica entera (1 request por equipo, marcador en
     `.sanar_equipos.json`, tope `SAD_SANAR_EQUIPOS_MAX`) y la ingesta de
     jugadores los toma aunque su NS próximo sea fuera del padrón (su rival
     de esa liga no). Pendiente de ver en la próxima corrida real: que a
     esos equipos les aparezca el calendario y el plantel
     (`diagnostico --interes` lo lista). **Medido el 24/09**: 328 equipos de
     interés (entran los de las previas de UEFA), 84 con < 10 domésticos en
     el año —la temporada europea arrancó en agosto y solo estaba la
     vigente— y 67 sin plantel. Desde entonces `sanar_equipos_interes` pide
     también la temporada ANTERIOR (una vez, después de las vigentes de todos)
     para que el nivel tenga sus 20 partidos, y el diagnóstico mide la
     historia con los internacionales y dice por qué falta un plantel
     (`nunca pedido` · `API vacía`). La segunda medición dio 65 «API vacía»
     casi todos del MISMO día (17/09), Rennes y Shakhtar incluidos: un
     `/players` que FALLABA (red, límite) devolvía `[]` y se sellaba como
     «sin cobertura» por 30 días. Ya no se sella un fallo, y
     `jugadores --reintentar-vacios` re-pide los sellados así (dice cuántos
     eran error y cuántos siguen vacíos de verdad). Corrido el 24/09: 415
     sellados vacíos, 84 volvieron CON jugadores (eran error), 331 siguen
     vacíos —incluidos Ludogorets y Spartak Trnava, que la API sí cubre—:
     `jugadores --sondear <id>` dice si es la temporada (vigente vacía,
     anterior con datos) o que la liga no tiene cobertura. **Sondeado el
     25/09**: era la temporada —Ludogorets y Spartak Trnava con 0 jugadores en
     2026, 20 en 2025 y 27-31 en `/players/squads`—. HECHO: con la vigente
     vacía de verdad, la ingesta pide la lista actual (`plantel_actual`) y la
     temporada ANTERIOR filtrada a los que siguen en el club, y lo marca
     (`plantillas_meta.origen` = `anterior` · `plantel`); la plantilla viaja
     con `origenTemporada` y `plantelSinStats` (los que llegaron después), la
     pantalla de Equipo lo dice y el resumen para el EFE también. Cuando la
     API publica la vigente, el TTL normal (7 días) la toma sola. **Resultado
     (25/09)**: de los 331 que seguían vacíos, 307 quedaron con plantel
     (temporada anterior o solo la lista) y 24 son vacíos de verdad (la API no
     tiene ni lista). Un proceso largo desde la consola de Railway se corre
     con `nohup … > /data/x.log 2>&1 &`: la consola web lo corta.
   - **Nivel 3.2833 exacto en tres equipos**: NO es un tope ni un bug. El
     nivel vive en una retícula (~10.500 valores; ese tiene 24 combinaciones
     de puntos y goles). `docs/MOTOR_SAD_EXTRACCION.md` §2.5; `/niveles`
     trae `desglose` (P y G, verificado contra el nivel guardado) para que
     se vea de un vistazo. La fórmula no se tocó.
   - **Escala entre ligas**: HECHO. El parte agrega la alerta `ESCALA-LIGAS`
     (tipo `dato`, global) cuando la liga doméstica de cada lado —la más
     frecuente en su último año fuera de internacionales y amistosos— no es
     la misma base (`parte.misma_base`: mismo id, o mismo país en la misma
     categoría; Apertura/Clausura de Uruguay son la misma base).
     **Copas y divisiones (13/10/2026, Cristal–Bentín)**: una copa NO es una
     base (`backend/analisis/escala.py`, por lista o por nombre: FA Cup,
     Copa del Rey…); un equipo con solo partidos de copa en la base es
     `fuera del padrón` (casi siempre de abajo), no «primera». La alerta dice
     la relación (rival de categoría inferior · superior · fuera del padrón ·
     otra liga) y que el RIESGO DEL REVENTÓN también va con reserva: compara
     el nivel del rival con los que reventaron las burbujas en SU liga.
     `GET /equipos/{id}/burbujas` trae `escala` (las dos bases, la nota y el
     historial del equipo en copas contra otra base, con sus reventones) y la
     tarjeta lo pinta; los puntos calibrados no se mueven. En el estudio de
     reventones, `rival_de_otra_base` es señal CALCULADA; un amistoso que
     cierra la burbuja sigue siendo candidato (`enAmistoso`).
   - **El flag `Missing Fixture`** (acertó 10 de 23, separado por densidad):
     HECHO como señal con umbral. `PlantillaDTO.missingFixture` y
     `baja.lectura` (`senal`/`ruido`, umbral 25 % de la plantilla,
     `backend/jugadores.py`); una de ruido no cuenta en el resumen del
     skill, en la estabilidad de la burbuja (los dos lados) ni en las
     pantallas. El umbral es el primer corte: recalibrar con casos.
   - **El DT de la base, de nuevo (18/09, 4 de 19 con el saliente, de 3 a 27
     meses)**: la carrera de `/coachs` no lista al que llega. HECHO: la
     última alineación manda aunque no case con la carrera (`fuente`
     `alineacion`, `desde` = su primer partido en el banco), el nombre se
     arma con `firstname`/`lastname` (Tigres devolvía «Manuel Vucetich Rojas
     Victor») y `PlantillaDTO.entrenador` trae `fuente` y `actualizadoEn`.
     Lo guardado con la regla vieja se rehace en la próxima corrida de
     jugadores de cada equipo (TTL lento) o de una vez con `--solo-dt`.
     Y desde el 19/09 **el DT de la agenda se refresca cada día**
     (`jugadores --dt-agenda`, en la corrida diaria: alineación del último
     partido + `/coachs` si el registro tiene > 7 días o lo contradice; ≤ 2
     requests por equipo). La agenda lleva `dt.a/b` con `fuente`, `edadDias`
     y `fiable`; el parte avisa `DT-DISCREPANCIA` (la prensa manda, la base
     es alarma) y `DT-SIN-DT`; un parte con «sin establecer» en un lado va a
     cuarentena automática en el aprendizaje. Las alertas calculadas
     (`_ALERTAS_CALCULADAS`) no se depositan: el eco del GET las descarta.
   - **El DT de la base, tercera vez (22/09, Santa Fe–Cali con los dos DT
     cruzados; la Roma el sábado)**: NO era un cruce de equipos en la ficha
     —la alineación guarda al DT con el `team.id` de la API—. Era una
     ALINEACIÓN RANCIA: `dt_de_alineaciones` tomaba la última capturada sin
     mirar de cuándo era, y la liga colombiana dejó de publicar onces, así que
     «la última» era de meses atrás (Repetto sí dirigía a Santa Fe entonces)
     y le ganaba por regla a `/coachs`; el Cali salía con Dudamel por su
     etapa vieja abierta en la carrera. HECHO: la alineación cuenta solo si
     es de uno de los últimos `DT_ALINEACION_PARTIDOS` (3) partidos
     terminados del equipo; si no, manda la carrera. Y `dt_agenda` rehace
     con `/coachs` un registro `alineacion` que ninguna alineación fresca
     sostenga (`rancio`), aunque sea de ayer. `necesita_lentas` usa la misma
     regla. En la próxima corrida de `--dt-agenda` Santa Fe y Cali salen con
     `fuente: coachs` — y si `/coachs` también está atrasado, DT-DISCREPANCIA
     y la prensa mandan, como ya dice el prompt.
   - **`timelineEventos` válidos entran** pero Cowork reportó
     `eventosTimeline: 0` cuando mandaba tipos fuera de la lista; ahora se
     rechaza con motivo. Si vuelve a salir 0 con tipos válidos, mirar
     `timeline_del_parte`.
7. **Cierre de la sesión del 18-19/09/2026** (PR #66 a #75): `sad.db` de 30 GB
   a 0,54 GB (`adelgazar`, solo mercados del contrato, retención por fixture);
   los seis reportes de Cowork (niveles del TDE, `dt {nombre, desde}`, «sin
   establecer», DT desde la alineación, nombre del DT, procedencia del once);
   cuarentena, cohortes e intervalo de Wilson en Aprendizaje; reventón por
   período (todas las temporadas y años, DT, últimos 20) en la tarjeta y en la
   gráfica; DT fresco de la agenda cada día con alertas `DT-DISCREPANCIA` /
   `DT-SIN-DT` y cuarentena automática sin DT. **Lo que queda en manos del
   usuario, en orden:**
   - **Railway**: quitar `SAD_ADELGAZAR` (ya corrió; el marcador
     `.adelgazar_hecho.json` impide que se repita) y `SAD_JUGADORES_SOLO_DT`
     (punto 2); poner `Settings → Resource Limits` en 2 GB; mirar
     `Metrics → Memory` unos días: tiene que quedar plana por debajo de 1 GB.
     La factura del 08/10 todavía trae los días caros; la de noviembre es la
     primera limpia.
   - **Primera corrida con `--dt-agenda`** (06:30 del 20/09): en Deploy Logs la
     línea «DT de la agenda: N equipos · … · X DT cambiados» y que Sassuolo,
     Aucas, Comerciantes Unidos y ADT salgan con el DT vigente y `fuente`
     `alineacion`. Si un equipo sigue viejo, `ficha_partido --estado` dice si
     su liga da alineaciones; sin alineaciones la regla del banco no tiene de
     dónde sacar el DT y manda `/coachs` (que llega tarde): ahí la prensa es
     la única fuente y el prompt ya lo dice.
   - **Cowork**: los nueve partes con el índice en `ieNivel` (1550133,
     1557408, 1549491, 1549492, 1493146, 1493147, 1550967, 1639788, 1639849)
     se re-depositan con el nivel en la etiqueta y el número en `ie`; una
     pasada de `xi/auto` devuelve la procedencia del 1549492 a la ficha; el
     prompt vigente es el de `docs/COWORK.md` (dt con `desde`, la red manda
     sobre el DT de la base, `rechazos` se leen en cada depósito). Los partes
     de rodaje con `dt` vacío ya están en cuarentena automática.
   - **Aprendizaje** (actualizado 23/09): la cohorte vigente es ahora
     `c3-2026-09-23` (la `c2` tenía la alineación rancia del DT: referencia) y
     arranca vacía; un parte con el DT distinto del que se sentó en el banco va
     a cuarentena automática (`parte.dt_equivocado`, APRENDIZAJE.md C-bis; el
     apellido se compara tolerando la ß y una letra corrupta de la base). Un DT
     se corrige SOLO con `POST /analisis/cowork/{id}/dt` (abierto a Cowork;
     no toca nada más del parte), nunca re-depositando el parte entero. En
     la `c2`: la cohorte anterior (`c2-2026-09-19`) arrancó vacía; los
     42 casos de rodaje se miran con el selector y calibran nada. La
     cuarentena a mano queda para el caso puntual con motivo. Fases D y A
     hechas el 24/09 (punto 4).
   - **Reventón**: no hay backtest por período (la global sigue mandando en
     el riesgo, a propósito); «fase» (Apertura/Clausura) no está como período
     porque no vive en las filas del motor; las K de goles siguen fuera. Con
     datos reales, `temporada` en Europa es la 2025/26 entera y en Sudamérica
     el año natural: por eso viajan las dos.
   - **Sin cambios y aún abiertos**:
     deuda 5 (onces de ligas sin cobertura), el umbral de `Missing Fixture` a
     recalibrar con casos, y ver en la próxima corrida real que a los equipos
     de interés (Beşiktaş y compañía) les aparezcan calendario y plantel.
8. **Tres semanas sin cuotas prepartido** (18/09 → 11/10/2026). El filtro
   de mercados del 18/09 (`cuota_key`) hacía `.strip()` sobre el valor y el
   feed trae valores numéricos («Exact Goals Number»): el extractor se caía
   en la fase de cuotas con `AttributeError` en CADA corrida y refresco, sin
   guardar nada y quemando ~1.500 requests/día de `/odds`; los fixtures sí
   entraban (fase anterior) y el en vivo también (otro camino), por eso nadie
   lo vio. Arreglado en `cuota_key` (cualquier tipo) y `capturar_cuotas_lote`
   (un partido que falla al guardar no corta la corrida). Lección: una fase
   que no guarda NADA tres semanas seguidas tiene que verse — se notó porque
   los partes de LaLiga salieron con el mercado vacío. HECHO: el latido
   mira las cuotas prepartido (`cuotasPrepartido`: de los NS de las próximas
   48 h cuántos tienen captura y cuándo fue la última; con ≥ 10 y ninguno,
   ámbar con el motivo), por fixture contra el índice. El mismo día: el DT
   con dos apellidos no casaba (`mismo_nombre_dt`) y `xi/auto` mandaba a
   `nuncaVaALlegar` un once de la ficha en conflicto.

9. **El plan de API-Football se agotó al mediodía** (11/10/2026, 12:40 de
   Lima). El en vivo servía cuotas a quien llegara primero: el fútbol europeo
   de la mañana se comió el plan y la tarde sudamericana —Liga 1 incluida—
   quedó sin una cuota en juego hasta el reset (19:00 Lima). HECHO: reparto
   en el tiempo (`backend/ingesta/en_vivo.py`): una consulta por liga cada
   `SAD_LIVE_ODDS_INTERVALO_MIN` (2) minutos, cola por rango del padrón
   (Perú · internacionales · resto, `rango_liga`) y un ritmo que compara lo
   que queda del plan con lo que cuesta cubrir lo que falta hasta el reset
   (de igual o mejor rango) y, si no alcanza, ESTIRA el intervalo en
   proporción (tope `SAD_LIVE_ODDS_INTERVALO_MAX_MIN`, 15) en vez de dejar a
   alguien en cero. Y se ve: el marcador de la ingesta guarda el consumo por
   hora, la hora de agotado y el resumen de ayer; el latido lo trae en
   `presupuestoApi` y pasa a ámbar si el plan se agotó antes de las 22:00 UTC.

10. **Las autopsias del 11/10/2026** (`docs/autopsias/2026-10-11.md`, 24
   partidos cerrados con los skills) dejaron tres huecos de FORMATO, no de
   juicio, y ahora son campos que se cobran solos: la reasignación por primer
   gol del TDE (disciplina 44) va en `tde.bloques[].reasignacion` —el recibo
   avisa si falta y el veredicto dice qué rama jugó el partido—; la tabla F1
   se arma desde la base (`GET /analisis/cowork/f1/{id}`, `f1_base.py`) y un
   decisivo que falta grita `F1-DECISIVO-FUERA`; y el once oficial contra la
   apertura del DTP marca el bloque a rehacer (`contraElOnce`, `DTP-REHACER`).
   Un lado del veredicto lleva varias lecciones (`otrasLecciones`, items
   `fixture:lado:N`). Pendiente: cargar las lecciones de las autopsias en los
   veredictos del 11/10 y que el usuario abra la revisión de cada skill.

11. **Cowork queda sustituido por Claude Code** (13/10/2026; el 12/10 Cowork
   dejó sin parte 6 de los 8 partidos de la agenda). La corrida la hace una
   sesión de Code en la nube lanzada por rutinas, con el skill del repo
   `.claude/skills/corrida-sad/SKILL.md` (modos `partes` y `veredictos`, un
   subagente por partido) sobre el mismo contrato y prompt de
   `docs/COWORK.md`. Credenciales en las variables del entorno de la nube:
   `SAD_API_BASE` y `SAD_TOKEN_COWORK` (el acotado; el maestro nunca). El
   once ya no espera a nadie: el ciclo en vivo, al capturar alineaciones
   prepartido, corre `parte.cerrar_onces_pendientes` (lo mismo que
   `xi/auto`). **Las variables viven en DOS sitios**: Railway (el servidor
   que valida el token) y el entorno de Claude Code (las rutinas que lo
   usan); rotar el token o cambiar la URL es hacerlo en los dos. En el
   entorno de Code van en formato `.env` y un `#` abre un comentario: el
   token lleva uno, así que va ENTRE COMILLAS DOBLES (sin comillas se
   guardaba cortado en 11 de 20 caracteres y respondía 401). Ese campo es
   visible para quien use el entorno: vale para la fase de prueba con el
   token ACOTADO; al salir de prueba, rotarlo (9 de sus 20 caracteres se
   pegaron en un chat el 13/10) y pasarlo a una sección de secretos si el
   producto la ofrece. Rutinas (hora de Lima, desde el 17/10/2026): partes en TRES tramos, cada
   uno en su propia ventana de 5 h del plan y con los partidos que arrancan
   antes del siguiente —04:47 (`desdeAhora&horas=7`), 09:52 (`horas=6`) y
   14:56 (`horas=14`), `limite=30` desde el 25/10/2026 (antes 20; el usuario
   subió el plan, y un `limite` menor en el texto de una rutina se ignora);
   el tramo lo fija el SKILL por la hora de
   Lima, porque el texto de una rutina solo se cambia desde su propia
   conversación— en la sesión «SAD · corrida de partes
   (rutina)»; veredictos 20:12 (`limite=45` desde el 27/10/2026: con 30 la cola llegó a
   40 vencidos) en «SAD · corrida de veredictos (rutina, v3)»
   (`session_01WwsfbT7QwmMGN9rpzPDcW6`, rutina «SAD · veredictos (v3)»
   `trig_01MnCrTQMjsWo64rWVqoEsv7`, desde el 30/10/2026: la v2,
   `session_01WwsfbUiB1MkP3VjjniTpvR`, llegó a 692.000 tokens sin compactar y
   212 USD en tres días, y su rutina `trig_018kTWHJsh8y2evXLMySfJcF` quedó
   desactivada; la v1, `session_01BG2WdPWLP7jrAqFiDCC26P`,
   llegó a 571.000 tokens y se había usado para otra conversación: una sesión
   fija es SOLO de su rutina); **mantenimiento** 12:23 y 21:47 en «SAD · mantenimiento
   (rutina)» (desde el 22/10, deuda 17); **rehacer** cada 20 min desde el
   31/10/2026 (:02, :22 y :42, de 05 a 23 de Lima; :12 de 10 a 23 desde el 01/11;
   :52 de 05 a 23 desde el 10/11, incidencia 1304; antes cada 30, :07 y :37) en
   «SAD · rehacer DTP con el once (rutina)», desde el 22/10/2026: modo `rehacer`
   de `corrida-sad`, los partes con DTP-REHACER a 5-80 min del pitazo (antes
   15-80; depósito hasta el pitazo − 5), avisa solo si hizo algo. El once llega
   ~25 min antes y caía entre dos disparos (incidencia 636): `parte.REHACER_GRILLAS`
   juzga cada parte con la grilla de SU día. Un fin de semana trae 50-65 candidatos del padrón (15-23 por
   tramo) y la meta es el 80 % (`COBERTURA_META`, latido); medido el 17/10:
   ~5 dólares por parte y ~2,7 por veredicto a precio de lista, y una ventana
   de 5 h da ~150-200. Corren en sesiones FIJAS con el repo
   (cada disparo es un mensaje nuevo que hace `git pull` de main): una
   rutina de sesión nueva arrancaba sin el repo, sin `add_repo` y con otro
   modelo, y no pudo leer el skill (13/10, 12:48).
   **Disparar la rutina a mano** («ejecutar ahora», `fire_trigger`) tampoco
   sirve: abre una sesión NUEVA sin repo y con otro modelo, que termina sin
   hacer nada (17/10, 06:09). Una corrida fuera de horario se lanza mandando
   el mismo mensaje de la rutina a la sesión fija (`send_message`).

12. **El estudio de los reventones hacia atrás** (13/10/2026,
   `backend/analisis/reventones.py`, modo `reventones` de `corrida-sad`).
   Las probabilidades propias salen de entender POR QUÉ revienta una burbuja,
   no de la cuota: `GET /analisis/cowork/reventones?liga=` lista las burbujas
   significativas (≥ 3 partidos, o 2 sobre la mediana de la K pico) que
   reventaron —racha positiva que revienta / racha negativa que se corta—;
   `GET …/reventones/{fx}/{equipo}` las da «al día del partido» (burbuja y
   nivel de los dos con `antesDe`, ficha táctica, DT del banco); el estudio
   (`POST …/estudio`) aplica el TDE a LOS DOS equipos, el DTP y el EFE de ese
   día y guarda el MECANISMO y las SEÑALES PREVIAS de listas cerradas más
   lecciones por skill, que entran a Aprendizaje (`rev:…`). Población siempre
   `post_resultado`: fija rúbrica, no mueve números; el resumen por mecanismo
   es frecuencia entre estudiados, no probabilidad (falta el denominador de
   las burbujas que no reventaron). Primera tanda: Liga 1 Perú, 6 meses.

13. **Fuga del resultado en los backtests del reventón** (14/10/2026,
   `docs/REVENTON.md` §13.1). El «próximo rival» de los backtests salía de
   `fila["nivelRival"]`, que se escribe DESPUÉS del partido y ya trae el
   marcador; lo destapó el backtest del 1X2 (47 % → 54 % de acierto, demasiado
   bueno). Arreglado con `backtest_burbuja.nivel_rival_previo` y su test. La
   app no la tenía, pero los puntos de §12.2 (favorito −2/−4, tramo del rival)
   se calibraron con ella. Re-corrido limpio el mismo día (§13.2): AUC 0.715 →
   0.615, puntos nuevos (rival 0·1·2, favorito −1/−3, cortes 0/1/3) y
   `TASA_BACKTEST` rehecha; contramano y favorito siguen siendo reales, más
   chicos. Y el 1X2 limpio (§13.3): la burbuja NO mejora
   el pronóstico del motor (log-loss idéntico, IC cruzando cero, también con
   riesgo alto o extremo): no entra a la fórmula, queda como freno de la carga. Las K mismas tampoco (§13.4: resultado y goles,
   totales y por condición, cruzadas local × visita: Δ log-loss < 0.001 con
   IC cruzando cero): el nivel del motor ya contiene esa historia. Dos tropiezos
   del mismo día, con su guardia: una K con clave `ga` pisó el marcador (7 %
   de empates; ahora aborta fuera de 15-35 %) y el pipeline dejaba «no such
   table» mientras rehacía las derivadas (ahora en una transacción).
   **Las K se quedan en la LECTURA** (decisión del usuario, 14/10/2026): cada
   parte declara la **espina de la burbuja** por equipo (`lecturaSad.espina`:
   adónde va su K total después del partido —`positiva` crece/gana · `cero`
   se reinicia/empata · `negativa` pierde · `neutra`—, con `porque`), el
   veredicto la compara con lo que hizo la K (`objetivo.espina`) y Aprendizaje
   mide cada lectura contra la frecuencia de ese movimiento
   (`acreditables.espina`, Wilson, n ≥ 10). La tarjeta de burbujas dice cómo
   se le cortan al equipo (`historial.*.termina`: a cero o al otro signo) y
   el backtest da la guía calibrada por signo y riesgo (`movimiento`,
   REVENTON §14). Una lectura fuera de las cuatro se rechaza con motivo.
   **La espina puede leerse con la K de la condición** (15/10/2026, pedido del
   usuario: hay equipos que en casa ganan siempre y afuera no): `guia: total |
   condicion` por lado (la K local si juega de local, la de visita si es
   visitante); el movimiento se juzga con el mismo marcador y Aprendizaje mide
   cada guía aparte (`acreditables.espina.porGuia`). La guía de movimiento por
   condición sale del backtest (`movimientoCondicion` en `--calibrar`,
   `MOVIMIENTO_CONDICION` en `burbuja.py` y su espejo TS, REVENTON §14.1) y
   viaja en `riesgo.movimiento` de `familias.local`/`visita` solo si esa
   familia se mueve en el próximo partido. La + de local aguanta más que la
   total y la + de visita menos; la − de visita es la que más se sostiene.
   **La espina empieza en la tarjeta** (19/10/2026, pedido del usuario: «tiene
   una base más sólida y estadística; hay que juntarlo con los skills»):
   `espinaTarjeta` (el movimiento más probable de `riesgo.movimiento` como
   positiva · cero · negativa, `fuerte` ≥ 50 %, `burbuja.espina_tarjeta` y
   espejo TS, vectores `scripts/casos_espina_tarjeta.json`) viaja en cada
   familia de `/burbujas` y en `reventonCalculado`; el parte la sigue o dice
   «contra la tarjeta porque…» (si no, `faltan`; la débil no se cobra), el
   veredicto guarda las dos (`objetivo.espina.*.tarjeta`/`vsTarjeta`) y
   `GET /analisis/cowork/espina/calibracion` dice quién gana cuando el
   analista la contradice (REVENTON §14.2). Con guía de la condición, el
   veredicto mide la tarjeta de la condición (Monza 4-0 Cagliari: la total del
   Cagliari estaba en 0); y `objetivo.tarjetas` lee las DOS tarjetas del
   partido como un 1X2 —concuerdan · discrepan · una sola— para medir si dos
   tarjetas débiles que coinciden aciertan más que una sola
   (`acreditables.espina.tarjeta.partido`): medición, no regla todavía.

14. **Integridad del partido: solo ANOTACIÓN** (15/10/2026, decisión del
   usuario tras el Roma 3-4 Real Madrid de la Champions: un gol de pelota
   parada con dos defensores que saltan y el rematador solo). El sistema NO
   juzga amaño, ni de jugadores ni de árbitros, y nada de esto entra a la base,
   al parte ni a una métrica: con un video no alcanza y una etiqueta así sobre
   un partido o un jugador no se pone sin pruebas. El usuario irá contando
   estos casos en la conversación. Pendiente de RASTREAR, sin construir:
   si algún indicador medible podría alertar —el candidato es un movimiento
   anómalo de las cuotas en vivo (`odds_live`) contra el marcador, que es lo
   que usan los servicios de integridad—. Una remontada sola NO es señal: lo
   que se predice es el resultado final.

15. **Cierre de la sesión del 14-15/10/2026** (PR #120 a #142). Hecho: el
   backtest del reventón y del 1X2 limpios de fuga (deuda 13), la espina de la
   burbuja con guía total o de la condición y su guía de movimiento calibrada
   (REVENTON §14-14.1), la matriz estructurada por equipo con su probabilidad
   por escenario, el reventón calculado con la K de la condición al lado de la
   total, `DTP-REHACER` con varios sistemas y una carpeta por subagente en
   `corrida-sad`. **Para revisar en la próxima sesión, en orden:**
   - **Partes con la matriz nueva** (primeros: corrida del 15/10, 12:48 Lima):
     que traigan los escenarios por equipo con sus filas y su probabilidad, si
     el recibo avisó `matrizVsPronostico` y cómo se ve el cuadro en Lectura.
   - **Espina**: primeros veredictos que la miden el 16/10 (06:52 Lima);
     cuántos partes usaron `guia: condicion` y cuántos la total. Aprendizaje
     compara recién con n ≥ 10 por lectura.
   - **Reventón con la K de la condición**: que `reventonCalculado.*.condicion`
     salga con número en partes como Boca–Vasco (1639863: total en 0 tras un
     2-2, K local de Boca +18 y de visita de Vasco +6, las dos muy alto) y que
     la guía de movimiento por condición aparezca en la tarjeta.
   - **Fichas**: que la corrida de fichas complete las stats del 1549745
     (Bucaramanga–Águilas, `capturada` con stats vacías: alineación y eventos
     venían del ciclo en vivo); su falsador quedó sin evaluar y el veredicto
     ya está cerrado. El once de Águilas trae a «Eduar Arízalas» titular sin
     id (id negativo nuestro) y además entrando al 86': es dato de la API; si
     se repite, marcar como anomalía al titular que también entra de cambio.
   - **Skill `efe-dashboard`** (fuera del repo, del usuario): decidir si dice
     que la matriz es narrativa con números y si se escriben o se quitan el
     «checklist de 9 puntos» y la «Ficha de Mecanismo», que no existen.
   - **Ideas propuestas, NO pedidas**: medir en Aprendizaje la estimación
     propia contra el mercado y el motor (las cuotas ya están en la base);
     juntar el marcador exacto (19 de 46 partes dieron 1-1, 6 exactos); espina
     de goles (las K de goles siguen fuera del reventón por decisión).
   - **Del usuario, sin cambios**: levantar con 🔑 las cuarentenas falsas,
     abrir la revisión del TDE, decidir Jev y rotar el token acotado al salir
     de prueba (deuda 11).

16. **La Ley 5 del skill `sad-analysis` (Tensión del Favorito / culebra) sale
   del skill** (19/10/2026). REDACTADO el 21/10 en `sad-analysis` v4.0
   (`docs/revisiones/SAD_v4.0_propuesta.md`): la Ley 5, la Fe Perdida, el
   Poisson v6 y la Ley 8 quedan suspendidos —el skill era del sistema viejo y
   78 de 209 partes armaron el 1X2 con un Poisson sobre μ—, el skill pasa a ser
   el de la síntesis y las K pesan el 60 % de la LECTURA (decisión del usuario).
   Pendiente del usuario: subir el zip a su cuenta. Hoy es «filtro obligatorio» y parte
   de la «convergencia crítica» (K techo + DC trampa + tensión → el favorito
   no gana). Lo medido: el estudio de ML de feb/2026 dejó `ml_break_score`
   roto (42,9 % en cero, sin relación con resultados) y el ICF con r = 0,10;
   y el backtest del 19/10 (63.475 partidos del padrón 2019-2026, 43.118
   favoritos por nivel previo + 2.088 por cuota prepartido real) no encontró
   culebra: con la jornada «intacta» el siguiente favorito gana igual o algo
   MÁS de lo esperado (+0 a +4 pts, IC cruzando cero), en el día entero y en
   la jornada de una liga. La combinada de los k favoritos del día sale lo que
   da el producto de sus probabilidades (4 favoritos: 14,3 % contra 13,0 %):
   que «alguno no gana» es multiplicación, y lo que la hace perder es el
   margen de la casa cobrado una vez por partido (favorito suelto −4 %). Lo
   que queda en pie para reescribirla: «la combinada de favoritos tiene poca
   probabilidad y paga el margen k veces», sin «el siguiente favorito va a
   caer». Las K (Ley 1) son la teoría central y NO se tocan. Pista sin prueba
   (71 días con cuotas): la combinada de los favoritos MÁS fuertes del día
   salió más de lo que pagaba el mercado (+48 %, IC −9 % a +116 %); seguir
   midiéndolo con más días antes de creerlo.

17. **Cierre de la sesión del 21-22/10/2026** (PR #173 a #193). Hecho:
   1X2 del motor desde μ (`unXDos`, logística calibrada), `sad-analysis` v4.0 y
   `efe-dashboard` v1.9 (en la cuenta), EFE v1.6, DTP v1.4, TDE v0.1.22 (ramas
   con su número, redactada), doble oportunidad incoherente fuera, aviso del
   1X2 sobre el motor (`pronosticoVsMotor`), rutina de rehacer DTP cada 30 min,
   veredicto del TDE tramo por tramo con la ventana del reloj aparte, y la cola
   de incidencias vaciada (88 → 0; casi todas eran pocas causas repetidas:
   `contraElOnce`, identidad del jugador, tabla F1, bajas, duplicados). Railway
   estuvo caído el 21-22/10 y producción quedó en el PR #171: un push durante
   la caída se pierde (`docs/DESPLIEGUE.md`); desplegado el 22/10 con el #185.
   **El mantenimiento corre en su propia sesión fija** desde el 22/10, 12:23 y
   21:47 de Lima, POR GRUPOS de causa (hasta 3 grupos de código por pasada, un
   PR por grupo). Desde el 27/10 en «SAD · mantenimiento (rutina, v2)»
   (`session_01WwsfbSrNaKynS84SUXEwvA`, con el paso 0 de aprobadas, por
   desplegar y cola del usuario). **Desde el 30/10/2026** (usuario: «sube el
   mantenimiento»), tres pasadas con el escaneo preventivo. **Desde el
   31/10/2026, sin tope y con la cola en cero como meta**: «mediodía, v4»
   `trig_015duhSraveED4viUq6nFXkL` (12:23), «tarde, v4»
   `trig_01FM66KeT2BUGgcdRJhCCBnw` (17:41) y «noche, v4»
   `trig_01QVZvEiqDoHi33Y6KRFZCev` (21:47), con un texto que NO lleva números
   («manda el skill, no este texto»): las v3 (`trig_014bHDmKimigTHfUyw7NxqjJ`,
   `trig_01UptRFtNs3mW8sXUGzmg2ju`, `trig_01GF5XY1GyyskhDNBe496hDG`) y las v2
   (`trig_01L7qjpE7b5BRCH5DRbQLyPz`, `trig_01AJ8oSr5jAadzyq6ZN6rgid`) quedaron
   desactivadas porque su texto decía «hasta 6» o «hasta 3» y solo se edita
   desde su propia conversación. Con tres pasadas la sesión engorda más rápido: revisar su
   tamaño cada dos o tres días; la v1
   (`session_018rYwkkxMKQpJpfTdkxScvd`) llegó a 341.000 tokens y 69 USD en
   cinco días y sus rutinas quedaron desactivadas. Las dos rutinas viejas, que disparaban en la sesión de trabajo,
   quedaron DESACTIVADAS (no borradas). **Pendiente, en orden:**
   - **Del usuario**: subir `teorema-del-echado` v0.1.22 a la cuenta (zip de
     `docs/skills/teorema-del-echado/`) y verificar que cargue; marcar con 🔑
     las lecciones de Sporting–LASK y de las ramas como `aplicada` en v0.1.22;
     desmentir el banco de Juárez si quedó en cuarentena (incidencia 356);
     levantar las cuarentenas falsas; rotar el token acotado (deuda 11).
   - **Verificar**: el primer disparo de la sesión nueva de mantenimiento
     (23/10, 12:23 Lima) — que tenga el repo, las credenciales y agrupe; la
     próxima corrida del pipeline saca los duplicados (Rayo Zuliano 16/09 y
     11/06/2025, Portuguesa 16/09: su K deja de sumar el partido dos veces;
     `pipeline --duplicados` los lista); las bajas `desmentida` en Equipo.
   - **Rutina de rehacer**: desde el 27/10 en la sesión
     `session_01WwsfbTrhC56SCybz9zK3CQ`; desde el 31/10/2026 con las rutinas
     `:02, v5` `trig_01Gv8F164s7s6aYVMRXyD5Lr`, `:22, v5`
     `trig_01HaXT3mjisnuqwhoC7LnuAy` y `:42, v5` `trig_01M8XfUko8f6H4r26HYm14Rr`
     (las `:07, v4` y `:37, v4` quedaron desactivadas), más `:12, v5`
     `trig_01Lo32FnwNkLfNc4RcBYPRma` de 10 a 23 desde el 01/11/2026 (989); al rehacer, el SOB2 y el
     C1 del TDE se reescriben con el DTP rehecho, nunca el DTP vuelve atrás para
     callar HERENCIA-DTP (634). Los pendientes ya aprobados para la próxima
     revisión de cada skill viven en `docs/revisiones/PENDIENTES.md`. La v3
     (`session_01RrrZSSk2eoz89TzKFput5q`) llegó a 660.000 tokens y 30 USD en dos
     días. Del 26/10 al 27/10 en la v3 (la v2,
     `session_01X5KodpKV93A7bBePdiczAZ`, llegó a 570.000 tokens en dos días y
     ~0,36 USD por disparo vacío: con los rehaceres el historial crece rápido,
     rehacerla cada pocos días). Antes, desde el 24/10, en la v2 (el
     texto llama a `GET /analisis/cowork/rehacer` ANTES de cualquier git); la
     vieja (`session_01V3tPBuV4pgvD7rMF39twu9`, rutinas desactivadas) releía
     ~490.000 tokens de historial en cada disparo vacío (~0,33 USD, ~12 al
     día). Una sesión fija de rutina se rehace cuando su historial engorda. Medido el
     22/10, ~0,25 USD por disparo vacío (crece con el contexto de la sesión) y
     ninguno rehízo nada por la tarde. Decidido (usuario, 22/10): comprobación
     barata `GET /analisis/cowork/rehacer` (los partes con DTP-REHACER a 15-80
     min); el skill la llama primero y el mensaje de las rutinas v2 también.
   - **Hechos el 22/10** (usuario): COLAPSO EN CASCADA calculada (162:
     `equipos.{lado}.d3` ✅/🔶/❌, o leído de la nota del bloque D;
     alerta `COLAPSO-EN-CASCADA`, escenario de perder la ventaja, sin goleada);
     Jev pregunta el reventón de la total y el de la condición por separado
     (160); F2 del TDE a 1 con un clásico o una eliminatoria internacional de
     octavos en adelante a ≤ 5 días (339, `f2.exigenciaProxima`: la rúbrica ya
     lo decía, faltaba el cálculo; Estambul entra a los clásicos documentados).
   - **Hechos el 23/10** (usuario, tras ver los casos): récord de racha solo si
     SUPERA el máximo y con 3+ partidos (67; igualar con 3+ queda en ámbar;
     REVENTON §10.3: Cusco, Medellín, Juan Pablo II y Leones del Norte dejan de
     gritar, el Leipzig con 11 sobre 9 sigue); INFLADA en cualquier racha
     abierta con la mitad o más de amistosos (311, Stuttgart); y la
     estabilidad cuenta llegadas y salidas CON MINUTOS en el primer equipo
     (43, `jugadores.revolucion_de`, `revolucion.enPapeles` con el total: 58 de
     60 equipos de la agenda salían «inestables», la Juventus por 85 traspasos
     de los que 7 jugaron); la llegada cuenta si jugó DESPUÉS de llegar (#201)
     y los cortes pasan de 3/6 a **10/20** (usuario: con minutos, 82 de 82
     seguían sin salir estables; primer corte sin backtest, revisar con casos). Lo de otra categoría (el ascendido juega distinto)
     lo considera el analista con `escala`; el cálculo no se corta.
   - **Mantenimiento del 23/10, revisado** (#196-198 bien hechos): la 44a NO se
     cobra a los partes creados en la caída de Railway (21/10 09:28 → 22/10
     14:00 UTC, `veredicto.SIN_RAMAS_SERVIDOR`: el servidor rechazaba
     `siLeEmpatan`; sale «no evaluable», 393); y dos «dato de la API» pasan a
     código (usuario): el mismo jugador con dos ids y minutos en los dos se
     funde en la tabla F1 si el nombre completo coincide y nunca estuvieron en
     la misma hoja (381, `idsAlternos`, el bloque F casa con cualquiera), y el
     titular habitual solo por minutos es decisivo hoy si fue titular en la
     mitad de los últimos onces (387, `f1_base.decisivo_hoy`).
   - **Copas nacionales de Europa a la base** (406, usuario 23/10): FA Cup,
     EFL Cup, Copa del Rey, Coppa Italia, DFB-Pokal, Coupe de France y Taça
     de Portugal entran a `LIGAS` como MENORES —la misma regla que las copas de
     Sudamérica, que ya entraban al motor—: salen gratis del feed por fecha, el
     backfill baja sus temporadas, no van a la agenda ni al en vivo, y
     `extractor.COPAS_EUROPA` no elige equipos para fichas ni cuenta como liga
     doméstica (el de quinta división de la FA Cup no gasta requests). Las K
     de los equipos europeos pasan a contar sus partidos de copa. La copa de
     Bélgica (147) entró el mismo día, con el id confirmado en Railway.
   - **Missing Fixture, 24/10** (usuario, 415 con 71 y 312): la densidad cuenta
     solo las marcas VIGENTES —las que el once ya desmintió inflaban el 25 %:
     Real Madrid 10 de 30 (ruido) eran 3 vigentes (señal)— y una SANCIÓN (roja,
     amarillas, suspensión) es señal aunque el equipo esté en ruido
     (`jugadores.es_sancion`). El umbral del 25 % no se movió. La 408 (punto
     por racha ≥ mediana con mediana 1) quedó por diseño: separa equipos.
   - **Decisiones del 24/10** (usuario, tras el mantenimiento): FAMILIA-RECORD y
     `porExplicar` solo con la racha RARA para el equipo (420, 450:
     `probRacha` = frecuencia propia ^ largo < 5 %, REVENTON §15.2); la rutina
     de rehacer mira desde 15 min (444, 451, 454: el once llega ~27 min antes;
     depósito hasta el pitazo − 10); semifinal y final de copa nacional suben
     el F2 del TDE a 1 a ≤ 5 días (435; cuartos y antes no).
   - **Documentos del parte** (usuario, 24/10): el ensayo es la PRIMERA pestaña
     y el parte abre en ella; la prosa del TDE, del DTP y la matriz va debajo
     de su pestaña y «Documentos» queda para otros ids (desaparece si no hay).
     Al depositar, un documento sin `id` se rechaza con motivo (los 17 partes
     del 16/09 tenían 4-5 «nota» sin nombre: se titulan con su primer
     encabezado) y dos con el mismo id dejan el último. El veredicto muestra
     la confianza del 1X2 («Dijimos LOCAL 54 % (54/26/20) · tramo 50-59 …»),
     también arriba del ensayo. Arriba quedan el veredicto y los anillos del
     EFE; la carga del once y «Alertas y revisor» van PLEGADAS debajo de las
     pestañas (con su resumen: cuántas alertas, cuántas estructurales).
   - **25/10** (usuario): la cola de onces del ciclo en vivo pide PRIMERO los
     partidos con parte, después los que no empezaron y al final los en juego
     (`en_vivo.fixtures_para_xi`: Leipzig, Coventry y Antwerp llegaron al
     pitazo sin once capturado; 444/451/454/562/564/567/570 son esa causa). Y
     el botón 🔑 «Cerrar las anteriores a vX» del dossier pasa a `aplicada` las
     lecciones de partidos anteriores al corte de la versión vigente
     (`lecciones.CORTE_VERSION`: actualizarlo con cada versión nueva).
   - **Skills, 25/10** (usuario aprobó): **DTP v1.5** (`docs/revisiones/DTP_v1.5_propuesta.md`:
     quinta vía de gol, caso de la pregunta 6 completo, dos ramas por marcador,
     MECANISMO-ABIERTO con régimen, dos carriles con vuelta, `m2.piezas` contra
     el once —una pieza en el banco pide rehacer, incidencia 525— y
     `xiReferencia` vacío rechazado) y **sad-analysis v4.1** (calibración del
     1X2: el empate parte del mercado, el favorito ≥ 50 % no se recorta bajo el
     mercado sin dato propio; bajas del ataque rival por zona). El SOB2 del TDE
     sigue heredando el nivel de hoy, no la rama persiguiendo (pendiente del
     usuario; decidido el 10/11, 1056: el bloque hereda el de hoy y las RAMAS
     del que persigue, `nivelFocoPersiguiendo`). Y **TDE v0.1.23** (aprobada entera, incluye la v0.1.22 que nunca
     se subió): `siIguala`, `siExpulsion {propia, rival}` (→ `siExpulsionRival`),
     la línea del empate y de la expulsión exigidas en el recibo, la cuenta de
     jugadores manda en la disciplina 16, `salida: otra_via` (penal o autogol)
     y la casilla `anadido` del cierre; el IE no lleva color (una banda en
     `ieNivel` ya no se rechaza, 533) y `TIPOLOGIA-VS-INDICES` avisa la
     tipología que contradice IE contra ISE (538). Los tres subidos el 25/10.
     Y **EFE v1.7** + `efe-dashboard` v1.10 (aprobada entera el 25/10, desde
     las 168 lecciones del 21-24/10, `docs/revisiones/EFE_v1.7_propuesta.md`):
     F3 por zona y recambio de oficio/reconvertido, jerarquía de fuentes del F1
     (agregador = duda), D3 con contexto, rama «once alternativo» con
     calendario exigente, brecha de porcentaje solo en la misma base,
     EJE-DEBUTANTE en el clasificador con ≤ 1 partido juntos
     (`dtp_cowork.parejas_nuevas_de`) y T.54 con interino que repite el once.
     Pendiente del usuario: subir los dos zips y cerrar con 🔑 las anteriores.
   - **DTP-REHACER con su hora (26/10)**: el veredicto del 25/10 dio 12
     lecciones «sonó y no se rehízo» y la rutina había rehecho 18 partes: la API
     corrige la formación en el refresco de los últimos 15 min, cuando ya no
     queda disparo. Cada versión del once queda con su hora
     (`alineaciones_versiones` en sad.db), el parte sella su último depósito
     antes del pitazo (`deposito_previo_en`) y, jugado el partido, la alerta
     trae `momento` (`tardio` · `sinRehacer` · `conocido`, `parte.momento_rehacer`);
     el veredicto no carga un `tardio` al skill. Y los partidos CON parte
     piden el once otra vez a 40 min del saque (`en_vivo._refresco_temprano`)
     para que el disparo de :07/:37 vea la versión corregida.
   - **DTP v1.6 (26/10, usuario aprobó entera)**, desde las 123 lecciones del
     25/10 (`docs/revisiones/DTP_v1.6_propuesta.md`): `m2.veredictoRamas` (un
     veredicto por rama; `objetivo.dtp.porBloque[].ramaJugada` dice cuál se
     jugó, por minutos), el área desde el lado débil y la segunda línea, M1
     desde el último once y su grid (aviso `M1-VS-ULTIMO-ONCE`), el ejecutor
     de penales de la base (`penales` en los insumos del DTP, aviso
     `DTP-PENAL-SIN-EJECUTOR`), `casoBloque.sede`/`competicion` (calculadas si
     faltan; aviso `P6-OTRA-SEDE`), el costo de rearmar la línea, el
     reasignado con tarjetas, la media distancia contra el estructural y M5
     con volumen y conversión aparte. Pendiente del usuario: subir el zip y
     cerrar con 🔑 las anteriores a v1.6.
   - **EFE y sad, reglas que se incumplían, calculadas (26/10, usuario)**: de
     las lecciones del 25/10, `EFE-EMPATE-TECNICO` (brecha del EFE ≥ 5 con T.54 /
     R-KT.2 en un lado o ESCALA-LIGAS: no ordena el partido; el recibo lo avisa
     si el parte no dice «empate técnico») y `ESPINA-SIGUE-EN-EXTREMO` (la
     espina «sigue» con K-EXTREMO o K-CERCA-EXTREMO, total o de la condición).
     Las revisiones EFE v1.8 y sad v4.2 quedan para el 28-29/10, con partes
     escritos de punta a punta con v1.7 y v4.1.
   - **Ventaja sobre el mercado (26/10, usuario, tras PSG–Lyon 70 % contra 71 %)**:
     `vsMercado` del GET del parte (`parte.ventaja_mercado`, al leer, contra la
     última captura prepartido): por selección, nuestra contra el mercado sin
     margen, la cuota media (con margen), la justa y el valor esperado; estado
     `con valor` (valor ≥ 3 % Y ≥ 3 pts sobre el mercado) · `sin ventaja` ·
     `sobre`/`bajo el mercado`. Caja «Contra el mercado» en el pronóstico del
     parte. Seguir al mercado (sad v4.1) es el mejor pronóstico, no una apuesta.
     **Corregido el mismo día** (usuario, Santa Clara–Benfica: «valor» de 14 %
     contra 10 % a cuota 9 en verde, nacido de recortar al favorito): sin
     historial el estado es `valor en el papel` (ámbar); `naceDeRecorte` lo
     dice cuando sale de dejar al favorito del mercado (50 %+) 3 pts abajo sin
     «−N puntos al favorito por <dato>» escrito (6-B). `con valor` vuelve solo
     con `parte.historial_valor` confirmado: apostar 1 unidad a cada selección
     con valor, a su cuota, en los partes que acreditan, n ≥ 50 y el intervalo
     de la ganancia sobre cero; la tabla «Valor contra el mercado · ¿ganó?» de
     Aprendizaje lo muestra (con recorte, sin recorte y siempre a nuestro
     elegido de referencia).
   - **Mantenimiento del 27/10, decisiones del usuario**: (712) el DT corregido
     DESPUÉS del pitazo con `POST …/dt` no saca el caso de la cuarentena: se sella
     el original (`dt_original_json`, una vez por lado) y `dt_equivocado` compara
     con ese; antes del pitazo la corrección manda. (673, con 619 y 667) el mismo
     jugador con iniciales distintas («J. Bisanz» / «F. Bisanz») se funde en la
     tabla F1 con el mismo apellido, nunca juntos en una hoja y, además, sucesión
     (uno deja de aparecer cuando aparece el otro) o los mismos goles y
     asistencias (no cero); sin pedir la posición, y la fila queda marcada
     `fundidoPorInicial`. Dos pilas enteras distintas siguen siendo dos personas.
     Y la **cuarentena que enseña** (usuario, por Comerciantes–Cienciano):
     `POST …/cuarentena` con `ensena: true` saca el caso de toda métrica pero
     deja sus lecciones con las del skill y en el dossier, fijando rúbrica
     (`cuarentenaEnsena`, casilla marcada por defecto en Aprendizaje). La
     automática por DT EQUIVOCADO también enseña (usuario, mismo día); la de
     parte sin DT y la de parte de otra fecha no.
     **Una regla no se cobra hacia atrás** (usuario, 28/10): el desenlace por
     defecto del TDE v0.1.24 sale `noEvaluable` en un parte creado antes del
     26/10 04:00 UTC (`veredicto.DESENLACE_DEFECTO_DESDE`; lo declarado se mide
     siempre) y ESPINA-SIGUE-EN-EXTREMO / EFE-EMPATE-TECNICO en un parte
     anterior al 26/10 05:00 UTC viajan con `posteriorAlParte`
     (`parte.REGLAS_CALCULADAS_DESDE`): se muestran, no se cobran.
   - **EFE v1.8 y sad-analysis v4.2 (28/10, usuario aprobó enteras)**, desde
     las 179 y 165 lecciones de los partes del 25-27/10
     (`docs/revisiones/EFE_v1.8_propuesta.md`, `SAD_v4.2_propuesta.md`). EFE:
     T.54 en los dos lados con la fecha del DT (alerta calculada
     `T.54-SIN-DECLARAR`, que cuenta para `EFE-EMPATE-TECNICO`), arquero
     suplente con rodaje y arco sin dueño, la zona del ausente por su rol en el
     once y el eje del medio, fuentes del F1 con fecha y la caja de
     sensibilidad que baja al matchup; `efe-dashboard` v1.11. sad: el delta de
     la cuota y la razón que cae (6-A), los dos perfiles DC alineados como
     hecho (6-B), la tarjeta débil de la condición no se sigue por defecto y
     la lista de lo que no es un hecho (1.6), falsador sobre conversión o vía
     y marcador con el volumen de los dos lados. La v4.1 acertó 44 de 67 (66 %)
     y la v4.2 no afloja ninguna de sus reglas. Pendiente del usuario: subir
     los tres zips y cerrar con 🔑 las anteriores a v1.8 y a v4.2.
   - **Aprendizaje reordenado (25/10)**: resumen sin lecciones, pestañas, el
     cierre en bloque arriba de cada skill, lecciones de a 20 y el inventario
     guardado por huella (`SAD_CACHE_INVENTARIO_S`; antes 46 s y 6,3 MB). La
     versión vigente sale de `CORTE_VERSION` (en Railway no hay `docs/`): con
     cada versión nueva se suma ahí, y un test exige que coincida con el
     snapshot. **Confianza del 1X2**: tabla por tramo y versión en «Métricas ·
     confianza» y marca de color en Partidos (`src/lib/confianza.ts`).
   - **Escala entre ligas** (300, 309, 294, 79): decidido «solo marcar» (22/10):
     rival (`escalaComparable`), tarjeta de la espina, perfil DC y P1a llevan la
     marca y su nota; ningún número calibrado se mueve.
   - **Decisiones del usuario** (incidencias en `usuario`, con su propuesta
     escrita): escala entre ligas en el reventón, la espina y el P1a (300,
     309, 294, 79: el rival no suma con `ESCALA-LIGAS` y la espina no sale
     «fuerte» — números calibrados, con el backtest a la vista); derbi a ≤ 5
     días en el F2 del TDE (339, regla del skill); COLAPSO EN CASCADA
     calculada desde los D3 del EFE (162); dos falsos positivos de Jev (160,
     338); estabilidad inflada por cesiones (43); marca INFLADA en la K de la
     condición (311); racha récord con mínimo 3 partidos (67). Y recalibrar
     el umbral del 25 % de `Missing Fixture` con 28, 71 y 312 (ruido que era
     baja real; la API que no marca una lesión publicada).
   - **TDE v0.1.24 (26/10, usuario aprobó)**, desde la medición sobre los 253
     casos ciegos de la cohorte c3 (`docs/revisiones/TDE_v0.1.24_propuesta.md`):
     disciplina 65, las ramas del que persigue declaran `desenlace` (`se_rompe`
     · `rescata` · `abierto`; con ISE de rama ≥ 7 el defecto es `se_rompe`:
     remontó 2 de 38 contra 7 de 33 con < 7), el recibo lo pide, el veredicto lo
     mide por tramo (`tramos[].desenlace`) y Aprendizaje lo cuenta
     (`acreditables.desenlaceTde`, tasa con n ≥ 10; el corte en 7 se revisa con
     n ≥ 30); disciplina 66, con la ventaja manda el minuto del gol y no el IE
     (`GET /analisis/cowork/tde/{id}` → `referencias.ventajaPorMinuto`, de la
     base y anterior al partido). Lo medido que NO se sostuvo y no se escribe:
     las dos espinas en «cero» no anuncian el empate, la espina contra la
     tarjeta acierta igual que la que la sigue, la brecha del EFE con T.54 y la
     rama «persiguiendo» del DTP no separaron; EFE v1.7, DTP v1.5 y sad v4.1 se
     miden antes de proponerles nada. Pendiente del usuario: subir el zip del
     TDE v0.1.24 a la cuenta.
   - **Ideas, no pedidas**: pintar los `tramos` del veredicto en Aprendizaje y
     en la vista de derrotas del favorito (12 de 44 tuvieron segundo giro);
     el 1X2 de la cohorte sale SUBCONFIADO (60 %+ acertó 18 de 18, 40-49 %
     → 54 %): medir con más n antes de tocar nada; archivar la sesión
     temporal `session_01NuzvTgFR41DgJsU122s6EE`.

18. **Ideas del usuario por hacer** (30/10/2026), sin construir todavía:
   - **El gol temprano cierra una cuota interesante** (lo vio el usuario con su
     hermano, y él lo miraba hace tiempo): muchas veces una apuesta a buena
     cuota se resuelve TEMPRANO —el gol llega pronto y la deja encaminada o
     cerrada—, no por valor ni por rareza del mercado, sino como un patrón que
     se repite («funciona como que está amañado o tilt o como sea»). Acotar por
     ahí: medir con `fixture_eventos` (minuto del primer gol) y las cuotas
     prepartido y en vivo (`odds_history`, `odds_live`) en qué partidos y a qué
     cuota el primer gol cae antes del 15-20', y si eso se anticipa (tramo de
     cuota, liga, burbuja de goles, TDE). Aclarar con el usuario qué apuesta
     «se cierra» antes de diseñar el backtest. Se ANOTA, no se juzga
     integridad (deuda 14).
   - **Las constantes de goles ACOTAN, no adivinan el 1X2**: goles anotados y
     recibidos por condición (local del local × visita del visitante) dan un
     intervalo («mete 1 o 2») y un marcador acotado, que puede definir al
     ganador sin acertarlo siempre. Lo que se midió (§13.4: las K de goles no
     mejoran el 1X2; §15: la burbuja de goles no predice mejor que la
     frecuencia propia) NO es esta pregunta. Y el marcador no se repite tanto:
     un equipo que empata mucho empata con marcadores distintos. Backtest en
     `backend/backtest_goles.py` (REVENTON §17). **Medido el 30/10**: el cruce
     local × visita acota de verdad (−0,051 de log-loss), las constantes
     agregan poco (−0,002), el intervalo de dos goles acierta 64 % (promete 65 %)
     y el marcador acotado 41 %; contra el mercado de goles NO hay ventaja (el
     +17 % de «ambos marcan» era el artefacto de Marathonbet) y el marcador se
     repite lo que da el azar. **HECHO el mismo día**: `backend/analisis/goles.py`
     (las mismas variables que el backtest) da `golesAcotados` en `/burbujas`
     (tarjeta), en `lecturaSad` del parte (al leer) y en `objetivo` del
     veredicto, y Aprendizaje lo mide (`acreditables.golesAcotados`). El modelo
     calibrado se pega en `goles.MODELO_GOLES` desde `backtest_goles --padron
     --modelo` (pegado el 30/10: 50.823 partidos). **`sad-analysis` v4.3**
     (30/10, `docs/revisiones/SAD_v4.3_propuesta.md`, UN solo punto): el
     marcador declarado va dentro del acotado salvo un hecho de este partido, y
     entonces el falsador nombra la vía que lo saca (3.5, 6-C); el acotado no
     mueve el 1X2. NO integra las lecciones del 28-30/10: el botón «Cerrar las
     anteriores a v4.3» NO se pulsa para sad (esas lecciones esperan a la
     revisión siguiente). Subida a la cuenta el 30/10 a las 05:47 de Lima
     (`SUBIDA_VERSION`).

19. **Cuatro skills redactados el 01/11/2026** (usuario aprobó las propuestas
   de `docs/revisiones/`): **TDE v0.1.25** (el defecto del desenlace pasa a
   `abierto` con cualquier ISE de rama —el corte en 7 no separó: 39 % contra
   41 %—, `se_rompe`/`rescata` piden `porqueDesenlace`, la pelota parada va a
   `otra_via` (744); la app cobra los partes de la v0.1.24 con su regla,
   `veredicto.regimen_desenlace`), **sad-analysis v4.4** (sale la espina
   `neutra` —0 de 17—, entra `guia: pronostico`: sin lectura propia la espina
   sigue al 1X2; un depósito con `neutra` se rechaza; el favorito con el número
   del mercado), **DTP v1.7** y **EFE v1.9** + `efe-dashboard` v1.12.
   `CORTE_VERSION` con fecha 01/11. Lo que los skills marcan «pendiente de la
   app» está en `docs/revisiones/PENDIENTES.md`. Los cinco zips se
   subieron el 01/11 hacia las 08:00 de Lima (anotado en `SUBIDA_VERSION`, 1143;
   el tramo de las 04:47 de ese día corrió con la versión anterior).
   **Pendiente del usuario**: cerrar con 🔑 las anteriores de cada skill.

20. **Sesiones fijas que no engordan** (03/11/2026, usuario; el límite
   semanal se agotó el 02/11 y las rutinas quedaron paradas hasta las 20:00 de
   Lima). Una sesión fija relee su historial ENTERO en cada paso: la de
   veredictos llegó a 708 mil tokens en tres días (~14 USD por corrida solo en
   releer), la de partes a 389 mil y 2.715 USD acumulados, y rehacer gastaba
   ~0,30 USD por cada uno de sus 71 disparos diarios vacíos. Se rotaron las
   cuatro el 03/11 y desde entonces una rutina de esta sesión de trabajo
   («SAD · rotar sesiones fijas de las rutinas (v8)», `trig_01Lav5mJp3ym538484gN7KaK`,
   03:17 de Lima TODOS los días; desde el 25/12 es la v15,
   `trig_01MuVYGFgJZrHvS6WSDY57vy` en `session_01WwsfbT7NTazgthbT3ByJyx` —la
   v14 quedó desactivada al rotarse a sí misma con 204 mil; la v15 nace en el
   nivel 7 de anidamiento de 8: la próxima vez que se rote a sí misma hay que
   crearla a mano desde una conversación de trabajo, como la v9—; desde el 23/12 fue la v14,
   `trig_0144g7SuAe3VGyAoDzGpr44P` en `session_01WwsfbTvwwBf2uYCbRRxiXF` —la
   v13 quedó desactivada al rotarse a sí misma con 210 mil—; desde el 21/12 fue la v13,
   `trig_017hAb6etwYdiZDyp3raPcQu` en `session_01WwsfbUXwcNDPu1Bu6ComJN` —la
   v12 quedó desactivada al rotarse a sí misma con 212 mil—; desde el 19/12 fue la v12,
   `trig_01MGNEcaUZt8mjmcny79sTAG` en `session_01WwsfbVqKQPRdYUaQUuJ6hh` —la
   v11 quedó desactivada al rotarse a sí misma con 211 mil—; desde el 17/12 fue la v11,
   `trig_015bzae8NnBNa6NNr9DQNHRj` en `session_01WwsfbUJTV8Tn8eGUzkTgYN` —la
   v10 quedó desactivada al rotarse a sí misma con 218 mil—; desde el 15/12 fue la v10,
   `trig_014VCE9GnXELBi7VKSzr9g89` en `session_01WwsfbSH3btWKf9E6LUFcGf` —la
   v9 quedó desactivada al rotarse a sí misma con 195 mil—; desde el 13/12 fue la v9,
   `trig_0184wuxtLoETfUjM9XZ5LS5v` en su PROPIA sesión fija
   `session_01WwsfbWLYopMpYLhnvunPUt`, creada a mano desde una conversación
   de trabajo (nivel 1 de anidamiento: la v8 estaba en el 7 de 8) —la v8,
   `trig_01Lav5mJp3ym538484gN7KaK` en `session_01WwsfbUxpKJuVp7dUwUK5g6`
   (341 mil), quedó desactivada; la v7,
   `trig_01BSHViEGtGc4PZ4UbGRRwXV` en `session_01WwsfbU6BK8By1FrSsp5yYb`, quedó
   desactivada al rotarse a sí misma con 204 mil; la v6,
   `trig_01G8Ry8o53XqUwJVvqoHmHd5` en `session_01WwsfbSnrVBkWjNjbrRqwgr`, quedó
   desactivada al rotarse a sí misma con dos corridas encima; la v5,
   `trig_019xQBbZqDGLdfnQhMR4qmEc` en `session_01WwsfbVucctWbKcwLnUEN7L`, quedó
   desactivada al rotarse a sí misma con dos corridas encima; la v4,
   `trig_01B32EgEm2JFkY4qm2sf5gGz` en `session_01WwsfbSgbhYqpciGfAgwWzK`, quedó
   desactivada al pasar de 167 mil; la v3,
   `trig_018m2iN31i2MzFrwmd4HaZse` en `session_01WwsfbVj9a5d89k8KamHAGw`, quedó
   desactivada al rotarse a sí misma; la v2,
   `trig_015FqQ7fuvPtKmJfqmB1aL1E` en `session_01WwsfbVU6T15uLMLwCcCFfe`, quedó
   desactivada al pasar de 228 mil; antes disparaba en la conversación de
   trabajo, ya cerrada: `trig_0156fv2ZZpxW5z1rgo3pbeXN` desactivada—; la
   medición de `rolesVsGrid` del 05/11 (`trig_01Hvq4UW8N1xCCLSXDwDkhHF`) ya
   corrió: 9 reales y 0 falsos, propuesta en la incidencia 1232) rota la que pase de 150 mil tokens. Medido en
   la primera noche: una sesión nueva arranca en ~90 mil tokens (sistema,
   herramientas, CLAUDE.md); rehacer suma ~3.500 por disparo vacío (~250 mil
   por día) y cada disparo vacío costó ~0,10 USD con la sesión chica (antes
   ~0,30); una pasada de mantenimiento suma ~200 mil y costó 40 USD. **Sesiones y rutinas vigentes** (02/01/2027 03:23 de Lima, rotación de la rutina:
   tres —partes 162 mil a v53, mantenimiento 200 mil a v60 y rehacer 350 mil
   a v61—; veredictos (v54, 143 mil) sigue; la de rotar (v15) sigue sin
   rotarse a sí misma por el anidamiento (pendiente: crearla a mano desde una
   conversación de trabajo); las rutinas reemplazadas quedan desactivadas.
   Antes, 01/01/2027 03:24 de Lima, rotación de la rutina:
   las cuatro —partes 169 mil a v52, veredictos 188 mil a v54, mantenimiento
   218 mil a v59 y rehacer 341 mil a v60—; la de rotar (v15) sigue sin
   rotarse a sí misma por el anidamiento (pendiente: crearla a mano desde una
   conversación de trabajo); las rutinas reemplazadas quedan desactivadas.
   Antes, 31/12 03:24 de Lima, rotación de la rutina:
   las cuatro —partes 195 mil a v51, veredictos 207 mil a v53, mantenimiento
   240 mil a v58 y rehacer 398 mil a v59—; la de rotar (v15) sigue sin
   rotarse a sí misma por el anidamiento (pendiente: crearla a mano desde una
   conversación de trabajo); las rutinas reemplazadas quedan desactivadas.
   Antes, 30/12 03:24 de Lima, rotación de la rutina:
   las cuatro —partes 175 mil a v50, veredictos 162 mil a v52, mantenimiento
   232 mil a v57 y rehacer 389 mil a v58—; la de rotar (v15) sigue sin
   rotarse a sí misma por el anidamiento (pendiente: crearla a mano desde una
   conversación de trabajo); las rutinas reemplazadas quedan desactivadas.
   Antes, 29/12 03:24 de Lima, rotación de la rutina:
   las cuatro —partes 177 mil a v49, veredictos 154 mil a v51, mantenimiento
   210 mil a v56 y rehacer 368 mil a v57—; la de rotar (v15) sigue sin
   rotarse a sí misma por el anidamiento (pendiente: crearla a mano desde una
   conversación de trabajo); las rutinas reemplazadas quedan desactivadas.
   Antes, 28/12 03:22 de Lima, rotación de la rutina:
   tres —veredictos 199 mil a v50, mantenimiento 282 mil a v55 y rehacer 401
   mil a v56—; partes (v48, 141 mil) sigue; la de rotar (v15) sigue sin
   rotarse a sí misma por el anidamiento (pendiente: crearla a mano desde una
   conversación de trabajo); las rutinas reemplazadas quedan desactivadas.
   Antes, 27/12 03:22 de Lima, rotación de la rutina:
   las cuatro —partes 264 mil a v48, veredictos 239 mil a v49, mantenimiento
   283 mil a v54 y rehacer 386 mil a v55—; la de rotar (v15) NO se rotó a sí
   misma: está en el nivel 7 de 8 y su reemplazo nacería en el 8, sin poder
   crear sesiones; hay que crearla a mano desde una conversación de trabajo
   (las cuatro nuevas también nacieron en el nivel 8); las rutinas
   reemplazadas quedan desactivadas. Antes, 26/12 03:20 de Lima, rotación de la rutina:
   tres —veredictos 160 mil a v48, mantenimiento 184 mil a v53 y rehacer 327
   mil a v54—; partes (v47, 149 mil) y la de rotar (v15, recién estrenada)
   siguen; las rutinas reemplazadas quedan desactivadas. Antes, 25/12 03:19 de Lima, rotación de la rutina:
   tres —mantenimiento 184 mil a v52, rehacer 320 mil a v53 y la de rotar 204
   mil a v15—; partes (v47, 139 mil) y veredictos (v47, 148 mil) siguen; las
   rutinas reemplazadas quedan desactivadas. Antes, 24/12 03:20 de Lima, rotación de la rutina:
   tres —partes 153 mil a v47, mantenimiento 184 mil a v51 y rehacer 349 mil
   a v52—; veredictos (v47, 144 mil) y la de rotar (v14, recién estrenada)
   siguen; las rutinas reemplazadas quedan desactivadas. Antes, 23/12 03:25 de Lima, rotación de la rutina:
   las cinco —partes 168 mil a v46, veredictos 171 mil a v47, mantenimiento 224
   mil a v50, rehacer 372 mil a v51 y la de rotar 210 mil a v14—; las rutinas
   reemplazadas quedan desactivadas. Antes, 22/12 03:21 de Lima, rotación de la rutina:
   las cuatro —partes 176 mil a v45, veredictos 216 mil a v46, mantenimiento 360
   mil a v49 y rehacer 390 mil a v50—; la de rotar (v13) sigue, recién estrenada;
   las rutinas reemplazadas quedan desactivadas. Antes, 21/12 03:20 de Lima, rotación de la rutina:
   las cinco —partes 369 mil a v44, veredictos 388 mil a v45, mantenimiento 320
   mil a v48, rehacer 593 mil a v49 y la de rotar 212 mil a v13—; las rutinas
   reemplazadas quedan desactivadas. Antes, 20/12 03:20 de Lima, rotación de la rutina:
   las cuatro —partes 339 mil a v43, veredictos 371 mil a v44, mantenimiento 498
   mil a v47 y rehacer 564 mil a v48—; la de rotar (v12) sigue, recién estrenada;
   las rutinas reemplazadas quedan desactivadas. Antes, 19/12 03:25 de Lima, rotación de la rutina:
   las cinco —partes 227 mil a v42, veredictos 214 mil a v43, mantenimiento 236
   mil a v46, rehacer 677 mil a v47 y la de rotar 211 mil a v12—; las rutinas
   reemplazadas quedan desactivadas. Antes, 18/12 03:22 de Lima, rotación de la rutina:
   las cuatro —partes 194 mil a v41, veredictos 200 mil a v42, mantenimiento 286
   mil a v45 y rehacer 679 mil a v46—; la de rotar (v11) sigue, recién estrenada;
   las rutinas reemplazadas quedan desactivadas. Antes, 17/12 03:23 de Lima, rotación de la rutina:
   las cinco —partes 243 mil a v40, veredictos 216 mil a v41, mantenimiento 337
   mil a v44, rehacer 672 mil a v45 y la de rotar 218 mil a v11—; las rutinas
   reemplazadas quedan desactivadas. Antes, 16/12 03:20 de Lima, rotación de la rutina:
   las cuatro —partes 181 mil a v39, veredictos 166 mil a v40, mantenimiento 260
   mil a v43 y rehacer 703 mil a v44—; la de rotar (v10) sigue, recién estrenada;
   las rutinas reemplazadas quedan desactivadas. Antes, 15/12 03:20 de Lima, rotación de la rutina:
   las cinco —partes 194 mil a v38, veredictos 168 mil a v39, mantenimiento 231
   mil a v42, rehacer 753 mil a v43 y la de rotar 195 mil a v10—; las rutinas
   reemplazadas quedan desactivadas. Antes, 14/12 03:19 de Lima, rotación de la rutina:
   veredictos —175 mil— a v38, mantenimiento —215 mil— a v41 y rehacer —296 mil—
   a v42; partes —0, todavía sin disparar— y la de rotar siguen; las rutinas
   reemplazadas quedan desactivadas. Antes, 13/12 16:50 de Lima, rotación a mano
   pedida por el usuario: «creo que se detuvieron». Las rutinas SÍ disparaban;
   las sesiones quedaban en «necesita acción» por el token: partes y
   veredictos con 403 de `SAD_TOKEN_COWORK`, y mantenimiento cortó el
   mediodía porque la API respondía SIN token —ese día `/analisis/cowork/*`
   daba 200 hasta sin cabecera: falta `SAD_API_TOKEN` en Railway, pendiente
   del usuario—. Rotadas las cinco: partes —159 mil—, veredictos —138 mil—,
   mantenimiento —156 mil—, rehacer —450 mil— y la de rotar —341 mil—; las
   reemplazadas quedan desactivadas):
   - partes (v53): `session_01WwsfbTDLPTpYyeJ4WiLcE7` · 04:47
     `trig_01LG8YNzidV3jWBv1rwR23Mk`, 09:52 `trig_01Vy5nPBnpMqmJcdTWCmWtGp`,
     14:56 `trig_01P3mH7SXpQub6JrFddgPkQ2`;
   - veredictos (v54): `session_01WwsfbSN7TfGBrGANfjiuH3` · 20:12
     `trig_01KTvRFLPH13n1uqGrFtEtyE`;
   - mantenimiento (v60): `session_01WwsfbVm6AEyVSF86ZQNXUk` · 12:23
     `trig_01AZ3qnzBhVNgsDtEJaouiQL`, 17:41 `trig_015Uw2hCX4qPvoLFtezhQyoR`,
     21:47 `trig_01LN6YonQCvNLMrVsweNDPn6`;
   - rehacer (v61): `session_01WwsfbVDtS5F7JCnnKAoHBY` · :02
     `trig_01T2HQuF8nmnv23Bv1VXkYtX`, :12 `trig_01YJrYb1fCiG54HjR1W9tqGK`,
     :22 `trig_013SteHTsJYTTgdsGGvbskSD`, :42 `trig_019ztgJx9KNPpa7AMrBYaQcn`,
     :52 `trig_01B5ND9NZfUDxUYoDZTUBJMg` (:52 desde el 10/11, incidencia 1304).
   Medido el 03/11 con las sesiones nuevas: partes 117 USD (8 partes en el tramo
   3), veredictos 50 USD (18 veredictos), mantenimiento 29 USD por pasada,
   rehacer 41 USD en el día (hubo rehaceres reales). Las rutinas viejas quedaron desactivadas, no borradas. **Probado el mismo
   día**: una rutina con sesión NUEVA por disparo sigue arrancando sin el repo
   (en `/home/user`, sin `git`) y con otro modelo; las credenciales sí están.
   Sirve solo para un `curl`, y aun así cuesta más que una sesión fija chica
   (escribe en caché el prompt de sistema cada vez): no se usa. Y `CLAUDE.md`
   pasó de 27 mil a 12 mil tokens (esta deuda vive acá desde ese día), porque
   se carga en cada paso de cada agente. Pendientes del mismo estudio, sin
   aprobar todavía: separar el núcleo de cada skill de su historial (el TDE
   lleva 24 mil tokens de registro de cambios) y traer los insumos de un parte
   en un solo paso.
   **Rutinas ahorradoras** (11/11/2026, incidencia 1377, usuario: «todos los
   skills o rutinas que desplegamos deben ser ahorradores sin afectar el
   resultado»): el skill `corrida-sad` quedó como índice con la salida en una
   línea por modo (PR #496) y `CLAUDE.md` bajó de 49 a 18 KB (la regla entera,
   en `docs/REGLAS.md`). Las tres de mantenimiento ya leen el índice y
   `modos/mantenimiento.md` (editadas desde su sesión el 11/11). Las de partes,
   veredictos y rehacer solo se editan desde SU conversación: con el texto
   viejo igual salen baratas (cargan el índice de 6 KB, que manda la primera
   llamada antes de seguir), pero el git pull y el skill se cargan antes de
   esa llamada. Texto propuesto, para pegar en la conversación de cada una (y
   la rotación lo copia a la generación siguiente):
   - **partes** (tramo N, `horas` = 7 · 6 · 14): «Nueva corrida SAD de partes
     (tramo N). PASO 0, antes de cualquier otra cosa y sin git ni leer
     archivos: `curl -sS -H "Authorization: Bearer $SAD_TOKEN_COWORK"
     "$SAD_API_BASE/analisis/cowork/agenda?desdeAhora=true&horas=H&limite=30"`
     (nunca imprimas las credenciales; si falta alguna, terminá diciendo
     cuál). Si `porHacer` viene vacío: UNA línea («Nada que hacer en partes a
     las HH:MM de Lima»), avisala al celular y terminá, sin git ni skill. Lo
     de corridas anteriores en esta conversación NO cuenta como dato. Solo con
     trabajo: `git checkout main && git pull origin main`, leé
     `.claude/skills/corrida-sad/SKILL.md` y `modos/partes.md` y seguí ese
     modo entero (lo que trajo el paso 0 no se vuelve a pedir). No commitees
     ni toques el código. Esta sesión es SOLO para las rutinas de partes.
     Terminá con las tres líneas del skill.»
   - **veredictos**: el mismo molde con
     `veredictos/pendientes?limite=45`, «Sin veredictos pendientes a las HH:MM
     de Lima» y `modos/veredictos.md` (no levantes cuarentenas, no abras
     revisiones, no commitees).
   - **rehacer**: el texto vigente, cambiando «invocá el skill `corrida-sad` …
     y seguí la sección «Modo `rehacer`» desde el paso 2» por «leé
     `.claude/skills/corrida-sad/modos/rehacer.md` y seguilo desde el paso 2».

21. **Pendientes al cerrar la conversación del 03/11/2026** (se retoman en
   una conversación nueva: esta llegó a 545 mil tokens y cada paso la releía).
   - **Punto 3 del ahorro, propuesta lista para decidir**:
     `docs/revisiones/NUCLEO_SKILLS_propuesta.md`. Pasar el registro de cambios
     de cada skill a `references/HISTORIAL.md` baja lo que carga cada
     subagente de partes de 142,8 mil a 106,7 mil tokens (−25 %, ~0,65 USD por
     parte). Hay **13 reglas que hoy viven SOLO en un historial** (10 del TDE,
     entre ellas las disciplinas 34 a 39, que el núcleo cita; 1 del DTP; 2 de
     efe-dashboard) y se copian literales al núcleo antes de mover. **Dudas
     del usuario antes de aplicar**: (1) disciplina 35 del TDE («sin XI, F1 sin
     dato») contra la 55 («once probable = nivel C»): ¿cuál vale?; (2) ¿siguen
     vigentes la 34, la 37 y «no bajar P(gol) con ejecutor de penales» tras la
     suspensión del riesgo compuesto en v0.1.20?; (3) ¿`registro.csv` (16,5 mil
     tokens) se busca con Grep por equipo en vez de leerse entero en el PASO 0?;
     (4) ¿el FACTOR-X del suplente con impacto desde el banco entra también en
     la rúbrica del EFE?; (5) ¿el encargo dice si se carga efe-dashboard?
     Contradicciones que el traslado deja a la vista (sin corregir: serían
     cambios de reglas): LA TESIS del TDE todavía pide el riesgo compuesto, la
     tabla IE→probabilidad de INDICE_IE no dice que está suspendida, la rúbrica
     v1.9 se presenta como «EFE v1.7» y `docs/skills/README.md` dice TDE
     v0.1.22.
   - **Punto 4 del ahorro (sin empezar)**: los insumos de un parte en UN paso
     (`scripts/insumos_parte.sh <fixture>`) y una vista corta del parte para
     veredictos (el GET del parte pesa ~27 mil tokens).
   - **Palancas de volumen, para que decida el usuario** (medido 03/11, a
     precio de lista; el límite semanal ronda los 2.000 USD): los veredictos
     cuestan ~3,3 USD cada uno (45 por noche ≈ 50 % del límite) y una pasada
     de mantenimiento ~40 USD (tres por día ≈ 40 %). Opciones: mantenimiento en
     1-2 pasadas por día y/o tope de veredictos por noche en ~25.
   - **Verificar mañana**: el gasto de un día entero con las sesiones nuevas
     (`get_session` de las cuatro, `usage.cost_usd`) contra estos números, y
     que la rotación de las 03:17 haya corrido.
   - **Ya anotados en otros puntos y siguen**: medir `rolesVsGrid` (rutina del
     05/11, 646); cerrar con 🔑 las lecciones anteriores a las versiones
     subidas el 01/11 (TDE v0.1.25, sad v4.4, DTP v1.7, EFE v1.9); lo que los
     skills marcan «pendiente de la app» en `docs/revisiones/PENDIENTES.md`.

22. **El método de apuesta** (03/11/2026, usuario): el win rate es lo que se
   mejora y Kelly sobre nuestras probabilidades queda como alarma (con que no
   baje mucho alcanza), no como meta: la cuota la pone la casa. Investigado el
   mismo día sobre 374 partes (15/09-01/11) con remuestreo por días y con los
   resultados sorteados según el mercado (sin ventaja): el elegido es el
   **proporcional al 1 % con freno por tramo** (`docs/METODO_APUESTA.md`), en
   la simulación como serie `proporcional`. Martingala, Fibonacci y
   D'Alembert no agregan ventaja y sin ella quiebran la mitad de las veces o
   más. **Pendiente**: volver a medir con un mes sin huecos (los datos del
   domingo 01/11 desde las 17:00 al lunes 02/11 a las 12:00 se perdieron).

23. **El criterio de contacto de la martingala** (04/11/2026, usuario: «las
   gráficas son muy reveladoras… hay que medirlo cada fin de semana»). En
   nuestros partes, tras 3 fallos seguidos se acertó 20 de 30; en la base, no.
   Regla fija (100+ casos tras 3 fallos, 65 %+, intervalo sobre el promedio):
   `trasFallos` en la simulación y la rutina «SAD · criterio de contacto
   (semanal, v2)» `trig_01FPQZSDDb1GsMtYdbKAAFYu`, lunes 07:43 de Lima, en su
   PROPIA sesión fija «SAD · criterio de contacto (rutina semanal)»
   `session_01WwsfbUaxB9wXNcyxwMHGQL` desde el 09/11 (la v1,
   `trig_011ha3sLwm2qqjCpfpHLmFYx` en la sesión de trabajo
   `session_01WwsfbUajmjoAmjLG4pPY2i`, quedó desactivada).
   `docs/METODO_APUESTA.md`. Mediciones: 04/11, tras 3 fallos 6 de 9 (66,7 %),
   promedio 62,1 %, martingala 143,69; **09/11, tras 3 fallos 12 de 28
   (42,9 %), promedio 59,6 % (192 de 322), martingala 123,99 con caída máx.
   33 %: en observación** (faltan 72 casos para los 100).

24. **La ley anticulebras del usuario, medida** (07/11/2026, usuario: «no
   pueden ser los siete locales… si no, cualquier pastrulo gana»; el empate
   de la U contra Sport Boys). `backend/backtest_culebra.py` (test:
   `test_backtest_culebra`): por LIGA-DÍA (misma liga, mismo día de Lima, 3+
   partidos), el partido siguiente según lo que ya terminó 2 h antes. Medido
   sobre 34.970 partidos de las ligas nacionales del padrón (2022-2026) y
   1.221 con cuota en 324 liga-días (jul-nov 2026): **sin culebra**. Tras
   locales ganadores el empate del siguiente NO sube (+0,7 · −1,1 · −1,9 pts
   con 1 · 2 · 3+ previos) y el local gana igual o algo más; los días con
   todos los locales ganando salen MÁS que la permutación (405 contra 376,
   z +1,9): los días van en racha. La combinada pierde por el margen cobrado
   una vez por partido, no por culebras. **Pistas abiertas, con pocos casos**
   (rehacer con más meses de cuotas: `--api` y `--cache`):
   - **Empate tras 2+ locales ganadores**: 1 u al empate con la cuota real dio
     ROI +5,9 % (n = 50; tras 1+, +0,8 % con n = 201) contra −12,3 % a ciegas.
     La frecuencia de empate en la muestra grande no sube: probablemente suerte.
   - **Favorito VISITANTE tras un día en que ganaron todos los favoritos**:
     ganó 39,7 % contra 46,6 % de su cuota (n = 68; con 2+ previos, 31,8 %
     contra 45,6 %, n = 22). Lo único con forma de culebra.
   - La **combinada de los favoritos más fuertes** del día (punto 16) sigue
     abierta.
   Falta medirla con NUESTROS elegidos (días en que los elegidos de una liga
   van todos al mismo lado): los datos de la simulación no están abiertos al
   token de Cowork; iría en `backend/analisis/simulacion.py`. Unas 30
   comparaciones: una o dos «significativas» son lo esperable por azar.

25. **La resaca del clásico, PISTA** (07/11/2026, usuario: «tras ganar el
   clásico iba con cuidado; el siguiente gana, el otro rompe»; Cristal le
   ganó a Alianza y empató 1-1 en Tarma con ADT). Medido el mismo día sobre
   35 mil partidos de las ligas nacionales del padrón (2023-2026; 2022 de
   calentamiento): fuerza Elo secuencial (solo partidos anteriores, K 20,
   localía 60) y lo esperado por liga y tramo de diferencia de Elo; el
   ganador en su partido siguiente y subsiguiente (≤ 14 días por paso).
   Clásicos: `calendario.clasico_documentado` + `clasico_nacional` + derbis
   de ciudad puestos a mano para la prueba (Manchester, Merseyside, Milán,
   Roma, Madrid, Rosario, Avellaneda…): 417 en 69 rivalidades. **En todas
   las ligas, no hay resaca**: tras ganar un clásico el siguiente sale +3,3 ±
   4,5 pts sobre lo esperado y el subsiguiente +1,0 ± 4,7; grande le gana a
   grande (ambos Elo 1600+), +3,3 y −1,4. Por país, mitad y mitad. **La
   pista**: en el SUBSIGUIENTE, las grandes ligas europeas van todas abajo
   —Inglaterra −8 (n 34), Turquía −16 (24), España −7 (20), Portugal −8
   (13), Italia −3 (21)—, juntas unos −9 ± 9; y grande le gana a grande,
   Italia −16, Turquía −28, Alemania −12. Encontrada MIRANDO la tabla
   (selección después de ver; ~70 comparaciones, 5 cruzan su margen, 3 hacia
   arriba). Brasil, Grecia, Colombia y Paraguay van al revés. **Regla fija
   para medirla** sin volver a elegir el grupo: desde el 08/11/2026, los
   clásicos ganados en Inglaterra, España, Italia, Portugal y Turquía; el
   subsiguiente partido de liga del ganador contra lo esperado por Elo (o por
   la cuota sin margen, cuando haya). Se toma en serio si con 60+ casos nuevos
   sigue por debajo con el intervalo entero bajo cero. Aparte, sin clásico:
   tras CUALQUIER victoria el siguiente rinde −2,7 ± 3,0 en Perú y −2,3 ±
   3,4 en Bolivia; es la altura (una sola localía por liga subestima la de
   Tarma o La Paz), no una resaca, y el mercado ya la paga.

26. **Burbuja inflada contra burbuja construida, CONTRA LA CASA** (08/11/2026,
   usuario: «si el Real Madrid le gana por accidente al PSG, en el siguiente
   grande se va a la mierda»). Fuente nueva: **football-data.co.uk** (CSV
   públicos, cuota de CIERRE de Pinnacle y promedio de casas), 62.320
   partidos 2012-2026 de Inglaterra, España, Italia, Alemania, Francia,
   Países Bajos, Portugal, Bélgica, Grecia, Turquía, Argentina, Brasil y
   México; sin Perú, Colombia ni Chile. Cada señal partida en 2012-18 y
   2019-26: lo real sale en las DOS mitades. Resultado:
   - **Muerto con esta muestra**: la anticulebra por liga-día (empate tras
     favoritos ganadores +0,6 · +0,9 · +0,1 pts con 1 · 2 · 3+ previos, las
     mitades no coinciden), los partidos a la MISMA hora (todos los favoritos:
     154 de 1.687 tandas contra 146,5 esperados) y el amaño contra el grande
     (los favoritos ganan +0,8 sobre su cuota en los 62 mil).
   - **Señal 1, el batacazo** (burbuja INFLADA por un golpe): el que ganó con
     ≤ 25 % rinde bajo su cuota en el siguiente (−1,4 ± 1,2; mitades −1,0 y
     −1,8) y el subsiguiente (−2,1 ± 1,2; −2,1 y −2,0), y contra rival fuerte
     −2,6 ± 1,6. La casa lo sobrevalora.
   - **Señal 2, el invicto largo** (burbuja CONSTRUIDA): 10+ sin perder gana
     +1,8 ± 1,3 sobre su cuota y 15+ +2,6 ± 2,1, las dos mitades igual. La
     casa lo subestima.
   - Ninguna gana sola al margen del promedio de casas (−1 a −8 %); con
     Pinnacle quedan en cero. Casi todo es Europa (Américas: pocos casos, no
     se ve). Son AJUSTES de confianza dentro del método, no apuestas.
   **Medido en NUESTRAS elecciones el mismo día** (269 cerradas desde el 28/10,
   historia del elegido por `/fixtures?equipoId` y la cuota del partido previo
   por `/cuotas`): todas +8,9 ± 5,8 sobre la cuota; elegido tras batacazo
   +10,5 ± 25,5 (n = 14); invicto 5+ +21,0 ± 13,7 (n = 46), 10+ +10,5 ± 25,5
   (n = 13), 15+ n = 3. Sin muestra para decidir. **Pendiente**: rehacerlo con
   100+ apuestas por grupo; si el batacazo resta y el invicto suma sobre
   NUESTRO acierto, avisos en el parte (como K-EXTREMO) que muevan la
   confianza, no el 1X2. Los scripts de esta medición no quedaron en el repo:
   el método es este texto.

27. **Aprendizaje y Simulación rápidos, cuarentena en un paso** (09-10/11/2026,
   usuario: «la sección Aprendizaje carga mucho y es bien lenta, igual
   Simulación. Poner algo en cuarentena es un dolor de huevos»). Ningún número
   cambió: cada cambio se probó contra la salida de antes byte a byte y queda
   `backend/test_velocidad.py` en CI.
   - **Dónde se iba el tiempo**: el 95 % del inventario era rehacer el
     objetivo de cada veredicto (~1 s por caso en producción), que vencía a los
     10 minutos aunque nada hubiera cambiado, y otra vez tras cada deploy. La
     historia del mismo equipo a la misma fecha se pedía tres veces por caso.
   - **PR #453**: el objetivo se guarda con la HUELLA de sus insumos (parte,
     fila del partido + eventos + alineación, derivadas; si el pipeline las
     reescribió, una firma estrecha de la historia de los dos equipos hasta ese
     día decide si el caso cambió); `historias_compartidas()` dentro de cada
     caso; hilo `calentar-aprendizaje` (`SAD_CALENTAR_S`, 300 s). **PR #456**:
     un candado por clave (una cohorte lista esperaba detrás del buscador), el
     buscador (límite 2000) también caliente, y el chequeo de DT de cada caso
     lee `dt_base_json`/`dt_original_json` de la fila ya leída en vez de abrir
     dos conexiones más por caso (`_casos` 330 → 132 ms en el banco).
   - **PR #454**: `cuotas_mercado` pide a SQL solo 1X2 y doble oportunidad (era
     el 85 % de la simulación) y `simulacion()` se rehace solo si cambia su
     huella (partes desde el 28/10, partidos con su liga, cuotas).
   - **Medido** (token de Cowork; `/analisis/simulacion` no se abre a ese
     token, así que Simulación se midió en un banco local con volumen de
     producción). Aprendizaje, `resumen=true` en frío: ANTES 502 a los 300 s y
     115 s al reintentar; DESPUÉS 71 s una vez tras el deploy (lo calcula el
     hilo en el fondo) y 3,5-3,9 s con veredictos entrando. **Con #456
     desplegado** (`b670de4`, 10/11 02:24 UTC): el primer pedido justo después
     del deploy, 72 s (vigente) y 64 s (buscador), mientras el hilo calcula; a
     partir de ahí vigente 0,56-0,63 s, página 0,56 s y buscador 0,66-0,69 s
     (antes 60 s).
     Banco local: visita a los 31 min 3,5 s → 0,2 s; pipeline sin cambios de
     historia 3,5 s → 0,3 s. Simulación (banco): 180-236 ms → 24 ms desde la
     segunda lectura.
   - **PR #455, la cuarentena en un paso**: la incidencia trae
     `propuestaCuarentena` (declarada por el mantenimiento en `POST …/estado`
     con `cuarentena: {fixtures, motivo, ensena}`, o leída del texto de las
     propuestas viejas: la 7, la 774 y la 1153 salen bien); la tarjeta
     Decisiones pendientes la pone con un botón (formulario ya escrito,
     editable) y la incidencia queda `resuelta` (`hecha: true` en
     `…/decision`); en Aprendizaje, «Buscar caso · cuarentena» la pone por
     partido sin abrir una lección. La regla no cambió: por criterio, motivo
     de 12+ y llave maestra. El skill `corrida-sad` dice cómo mandarla.
   - **Pendiente**: tras cada deploy el primer cálculo sigue costando ~1 min de
     CPU en el fondo (el caché vive en memoria; guardarlo en disco exige saber
     qué código lo produjo, y casi todo PR toca `app.py` o `parte.py`).

28. **Cuatro skills redactados el 10/11/2026** (usuario, 09/11: «fue una
   semana de muchísimos errores»). Propuestas en `docs/revisiones/` con el
   dossier del 10/11 (corte de las 02:13 UTC) y comprobadas con los veredictos
   del 07-08/11 (corte de las 04:29 UTC). Resumen en
   `docs/revisiones/RESUMEN_GENERACION_2026-11.md`. Las versiones son
   **sad-analysis v4.5**, **TDE v0.1.26**, **EFE v1.10** + `efe-dashboard`
   v1.13 y **DTP v1.8**. `CORTE_VERSION` queda con fecha 10/11.
   Decisiones del usuario del 10/11:
   - **1056 aprobada** (heredar y avisar): las ramas del que persigue heredan
     el SOB2 de `nivelFocoPersiguiendo` del DTP. Va en el TDE 14 y en el
     DTP 16, que se suben juntos. En el backend, HECHO (rama
     `claude/mant-1011-herencia-ramas`): `herencia_tde` da `SOB2persiguiendo`,
     `parte.heredar_ramas` lo aplica a las ramas que `rama_empuja` y
     HERENCIA-DTP nombra la rama; el veredicto no lo cobra hacia atrás.
   - **1068 opción (c)**, empezando por la (b): la F1 suma al titular del
     once oficial que falta (`delOnceOficial`); el rehacer carga el EFE solo
     con 3+ titulares fijos cambiados o con otro arquero.
   - **El EFE es v1.10, no 2.0.**
   - **El origen de la burbuja** sigue la decisión del 03/11: mueve la
     confianza, nunca el 1X2.
   - Lo demás, como recomendaba cada propuesta, y se confirmaron los cuatro
     puntos que agregaron los subagentes (EFE 4 y 5 aflojan; SAD 11 reparte
     el empate desde el local; SAD 9 entra con 2 casos; DTP 10 queda
     candidato).
   - **El núcleo** (`NUCLEO_SKILLS_propuesta.md`) queda aprobado con las cinco
     recomendaciones del resumen, pero **no se aplicó**: va después de subir
     estas versiones.
   Los cinco zips se subieron el 10/11 hacia las 07:15 de Lima (anotado en
   `SUBIDA_VERSION`). **Pendiente del usuario**: marcar la 1056 y la 1068 con 🔑 y cerrar las lecciones
   anteriores de cada skill. **Pendiente de la app**: lo que está en
   `docs/revisiones/PENDIENTES.md`, «Redactado el 10/11».

29. **El semáforo del elegido** (11/11/2026, usuario: «dale, encárgalo… me
   apoyaré de ese semáforo»). Un color calculado al lado de la etiqueta del
   elegido (`backend/analisis/semaforo.py`): 🟢 nuestro 1X2 a ≤ 2 pts de la
   casa sin margen en los tres resultados y el marcador declarado con el
   elegido · 🟡 falla una · ⚪ sin dato. Medido sobre 374 partes
   (15/09-01/11): a ≤ 2 pts el elegido ganó 66,7 % contra 53,7 % de la cuota
   (n 177); con el marcador en contra, 39,8 % (83 de 374); apostando solo
   cuando el marcador acompaña, 60,1 % contra 55,6 % (ROI +4,3 % contra
   +2,5 %). Va en Partidos y en el parte (chip), en la simulación (cada
   apuesta, la serie en papel `metodoVerde` y la tabla «Semáforo del
   elegido») y en la sección «Semáforo» de `python -m backend.contacto`.
   **Criterio POR ESCALONES** (11/11/2026, usuario: «150 son muchos, lo
   ponemos de forma progresiva»; fijado el mismo día, antes de que hubiera
   verdes nuevos), desde los partidos del 11/11: en **70** y **110** verdes
   nuevos, `prometedor` si el límite inferior del IC (Wilson 95 %) queda sobre
   lo que pedía la cuota; en **150**, `confirmado` con el elegido +5 pts sobre
   lo que pedía, el IC entero encima y los amarillos por debajo (la regla
   original), si no `sin_contacto`; en cualquier escalón, `no_se_sostiene` si
   acierta menos de lo que pedía; antes de 70, en observación
   (`simulacion.criterio_semaforo`, `docs/METODO_APUESTA.md`). Con 70 solo
   pasa si sigue tan fuerte como lo visto (+12 pts aprox.): si no sirve se
   sabe en una semana.
   **Anti-Goodhart**: el analista no lo ve (ni recibo, ni prompt, ni endpoint
   del token de Cowork; `test_semaforo` lo verifica). La demo de Simulación
   ahora se rehace con `python scripts/generar_simulacion_demo.py`.
30. **Las selecciones entran** (12/11/2026, usuario: «ya es tiempo de
   meterle diente a estas ligas»). Medido antes de tocar nada (REVENTON
   §16.2): el reventón separa en selecciones con AUC 0,697 sobre 1.845
   burbujas, monótono en cuatro tramos de tiempo, pero quien trabaja es el
   nivel, no la K. Hecho: `extractor.TORNEOS_SELECCIONES` (una lista: Mundial,
   Liga de las Naciones, Euro y su clasificación, Copa América, Copa Africana,
   Copa Asiática, Copa Oro, Nations League de la Concacaf, las seis
   eliminatorias y el repechaje, y los amistosos SOLO de absolutas) en la base
   y el backfill; los oficiales al padrón y a la agenda (prioridad 4, una
   llave 2); amistosos, Oceanía y la Concacaf NL menores; la escala ya no
   toma «World Cup»/«Copa America»/«Asian Cup»/«Africa Cup of Nations» por
   copas nacionales —**eso los sacaba de Aprendizaje y de la simulación desde
   el 29/10: los partes del Mundial vuelven a contar**—. Pendiente:
   - **medir la Liga de las Naciones** cuando el backfill la baje
     (`backtest_burbuja --liga 5`) y anotar su AUC en
     `separacion_liga.SEPARACION_SELECCIONES`;
   - **contra el mercado**: `backtest_burbuja_1x2` sobre selecciones cuando
     haya cuotas capturadas (hoy casi no hay: el sesgo que el usuario
     sospecha —que la burbuja lea el nivel que la casa también ve— solo se
     zanja ahí);
   - **la μ**: `backtest_gap --por-liga` en selecciones (sedes neutrales del
     Mundial, localía de las eliminatorias en altura); la ventana de 20 de
     una selección son dos años, y los amistosos bajan `fiabilidadMu` (860):
     se mide, la fórmula no se toca;
   - **sanciones**: la regla de amarillas de la Liga de las Naciones y de las
     eliminatorias no está en `sanciones.UMBRALES` (sin regla no se infiere);
   - **en vivo**: `en_vivo.rango_liga` no distingue selecciones (rango 2); en
     una fecha FIFA casi no hay clubes y no hace falta, se mira si el cupo
     se queda corto.

31. **«Quién avanza» aparte del 1X2 en las eliminatorias** (12/11/2026,
   usuario, sin construir). Caso: Tarancón 1-2 Levante (1644379, Copa del
   Rey, partido único): el parte dijo VISITA 84 %, a los 90 fue 1-1 y Levante
   ganó en la prórroga. El ✗ es correcto: el 1X2 se liquida a los 90'
   (`veredicto._G90_*`, como las casas), y una apuesta a Levante se perdía.
   Pero el «84 %» mezcla dos preguntas —gana en los 90 y pasa de ronda— que
   en una copa contra un equipo de categorías abajo pueden estar lejos: el
   chico aguanta los 90 y cae en la prórroga. Usuario: «si hubiésemos
   apostado al equipo, perdíamos, pero si apostábamos a quién clasifica,
   ganábamos; el analista tendría que tomar en consideración que hay
   prórroga». Propuesta, por decidir (toca el contrato del parte y los
   skills, zona del usuario):
   - en una eliminatoria (partido único o vuelta), el parte declara además
     `avanza` (lado + probabilidad), con el 1X2 a los 90 intacto;
   - el veredicto lo mide contra `backend/eliminatoria.py` (`avanza`; null
     no se cuenta) y Aprendizaje lo muestra aparte del 1X2, sin mezclarlo;
   - el skill `sad-analysis` dice cómo pasar del 1X2 a «avanza» (prórroga y
     penales; en la vuelta, el global);
   - en la lista de partidos, «PRÓR.»/«PEN.» bajo el marcador y el 1-1 de
     los 90 en el título del chip, para que el ✗ no parezca contradecir el
     1-2 (campo nuevo en `/fixtures`, contrato primero).
   Las copas nacionales siguen fuera de las métricas y de la simulación
   (`escala.copas_nacionales`); esto pesa sobre todo en las internacionales
   de clubes y de selecciones.
32. **El semáforo pasa a las ESPINAS** (13/11/2026, usuario, tras Italia 3-1
   Francia en verde: «no encontramos value a la cuota… el semáforo dice:
   por más que la casa diga esto, mejor no apostemos»; «armá el semáforo
   nuevo con las espinas»). Reemplaza la regla del punto 29, que medía
   cercanía a la casa y pintaba verde casi todo (Francia 48 % = la casa, con
   su espina NEGATIVA y su burbuja de visita en récord). Ahora
   (`backend/analisis/semaforo.py`): 🟢 la espina del elegido positiva y la
   del rival no dice que siga · 🟡 la del elegido cero, o la del rival
   positiva o cero · 🔴 `noApostar`: la del elegido negativa · ⚪ sin espina
   o sin 1X2. Medido sobre 721 partes (14/09-12/11, sin copas nacionales):
   elegido con espina positiva 59 % (601), cero 44 % (34), negativa 26 %
   (19); verde contra amarillo 59 % contra 43 % (75), +16 pts al elegirla y
   +17 al comprobarla. Lo que NO entró, medido el mismo día (informes en el
   scratchpad de la sesión): la burbuja del elegido (de un partido, riesgo
   alto, récord) no baja su acierto —en récord gana MÁS—; la rotación del
   once no revienta burbujas más que su riesgo (sí se anticipa: descanso
   ≤ 3,5 días, rotó en el anterior, el próximo es copa o llega en ≤ 3,5 días;
   pendiente de pedirla al analista en el porqué). **Criterio nuevo** desde
   los partidos del 13/11 (`semaforo.DESDE`): lo que se juzga es la
   desconfianza, no la cuota: en **30** amarillos + rojos nuevos,
   `prometedor` si el verde acierta 10+ pts más; en **60**, `confirmado` con
   10+ pts y el IC de los no-verdes entero por debajo del verde; en
   cualquier escalón `no_se_sostiene` si no separan
   (`simulacion.criterio_semaforo`). Sigue anti-Goodhart: el analista no ve
   el color (si lo viera, escribiría la espina a favor de su elegido).
   Pendiente del usuario: si el prompt le pide al analista que no elija
   contra su propia espina (cambia la población que se mide).
33. **El nivel propio entra al riesgo del reventón** (13/11/2026, usuario:
   «es más probable que un equipo de Cajamarca pierda su burbuja perdiendo
   antes que Barcelona pierda un partido en casa»; «sumá el nivel propio al
   riesgo con backtest»). Medido sobre 151.132 observaciones de 445 equipos
   bajadas con el token de Cowork (REVENTON §18): coef −0,20 a favor (grande
   ≥ 3 con racha +, chico < 2 con racha −) y +0,31 en contra, iguales en las
   dos mitades → −1 / +1 punto; AUC 0,627 → 0,633. Los demás puntos no se
   tocaron. Pendiente: correr el padrón entero con la llave maestra
   (`/analisis/burbujas/backtest?padron=true&calibrar=true`) para confirmar
   estos puntos y rehacer `TASA_BACKTEST`/`MOVIMIENTO_BACKTEST`. Estudiado
   el mismo día y descartado: la «cara de empate» (burbuja grande + rival
   parejo + goles vivos) no separa en ningún nivel.
34. **Vercel solo despliega `main`** (14/11/2026, usuario). El plan gratis
   corta en 100 despliegues por día y cuenta CADA push a cualquier rama: ese
   día las ramas del mantenimiento, de Codex y de Claude lo agotaron y el
   #532 (ya mergeado) y el #533 quedaron sin desplegar («api-deployments-
   free-per-day»). `vercel.json` apaga las vistas previas de las ramas
   (`git.deploymentEnabled`: `"*": false`, `"main": true`): cada PR mergeado
   gasta un despliegue. Lo que se pierde: la vista previa del PR antes de
   mergearlo (se prueba con `npm run dev` o la demo).
35. **Revisión de los skills desde las lecciones del 10-16/11** (17/11/2026,
   usuario: «vamos a actualizar los skills… primero la app y después el paso
   2»). **Paso 1 hecho**: `docs/revisiones/estudio_lecciones_2026-11-17/`
   (las 882 lecciones pendientes leídas una por una: las reglas se sostienen
   en su mayoría; lo que más se repite es el once oficial que no se propaga al
   rehacer; la etiqueta `lectura_efe` de Jev fuera del EFE es «regla del
   propio skill mal aplicada», 7 de 107 en el TDE y 4 de 102 en el DTP hablan
   del EFE). **App, hecho en esta rama**: `EFE-RECOMPUTO-PENDIENTE` (1068 paso
   2, aprobado con la EFE v1.10) y el rehacer (`parte.REHACER_POR`) que ahora
   también entra con FUERA-EN-LA-HOJA, ONCE-SIN-FILA-F1 y esa alerta; el modo
   `rehacer` carga `efe-clasificador` con ella (PR #560). **El banco
   probable, hecho** (`backend/analisis/banco.py`, `bancoProbable` en
   `f1/{id}`, `dtp/{id}` y `tde/{id}`, `test_banco`): UNA lista para EFE B5,
   DTP `bancoOfensivo` y TDE; con el once y la banca completa es la hoja, antes
   es probable (entradas y goles/asistencias entrando en los últimos 10).
   **Pendiente de la app**: Jev A0 (`lectura` por skill, ya decidido el 10/11)
   y medir la costumbre de rotación por DT (A8, solo medición). **Después**: paso 2, las propuestas de TDE
   v0.1.27, DTP v1.9, EFE v1.11 y sad-analysis v4.6 (con el núcleo).
   **Paso 2 hecho el 17/11**: las cuatro propuestas aprobadas con todas las
   recomendaciones (la frase de la espina con 3+ partidos de la v4.6 NO
   entra) y aplicadas en `docs/skills/` con el núcleo (`references/HISTORIAL.md`
   en cada skill, `backend/test_nucleo_skills.py` en CI); `CORTE_VERSION` al
   17/11. Ya en la app: `ventajaPorFuerza` en `tde/{id}` (#563) y DESCONFIAR
   sellada en el primer depósito (#564). **A6 medida el 17/11** (`backend/medir_brecha_efe.py --api`, 740
   partidos que acreditan, cohorte vigente): EFE-EMPATE-TECNICO sonó en 514
   (69 %). Con la alerta, el de mayor EFE ganó el 49 % (IC 45-54) y el
   favorito de la casa el 59 %; con brecha ≥ 5 y SIN la alerta, 50 % (IC
   41-60) contra 55 %; con brecha < 5, 38 % contra 55 %. **La alerta no separa**
   (49 contra 50) y la brecha del EFE no ordena el partido mejor que la casa en
   ningún grupo. Decisión del 10/11 atada a esto («la corrida deja de escribir
   una lección por cada empate técnico declarado y cumplido, solo con A6
   medido»): **aplicada el 17/11** en el modo `veredictos`
   (`.claude/skills/corrida-sad/modos/veredictos.md`). Los cinco zips se subieron el 17/11 hacia las 08:20 de Lima
   (anotado en `SUBIDA_VERSION`). **Pendiente del usuario**: cerrar con 🔑 las
   lecciones anteriores al corte. **Pendiente de la app** (de «Para la app» de cada
   propuesta, en PENDIENTES): `pronostico.descarte`, `1X2-CARGA-CONTRA-RIESGO`,
   el texto de ONCE-SIN-FILA-F1, la medición A6 del EFE, `EJE-DEBUTANTE-SIN-
   DECLARAR`/`onceTardio` y los avisos del grid del DTP.

36. **¿El favorito gana menos con su racha sin perder en récord?** CERRADA
   (21/11/2026, usuario, tras Bayern 1-1 Köln: «la burbuja de doble
   oportunidad hablaba»). `backend/backtest_dc_record.py` corrido en el
   servidor sobre el padrón (REVENTON §15.3): 161.810 casos, 12.187 con
   récord, +0,4 pts de «no gana» (IC −0,7 a +1,3) y contra la casa −3,7 pts
   (IC −8,3 a +1,6, n 317). No separa: queda como descripción, sin peso y
   fuera del semáforo.

37. **El equipo contra sí mismo, contra la cuota** (21/11/2026, usuario,
   tras Bayern 1-1 Köln). Medido en el padrón (`backend/backtest_forma_cuota.py`,
   `docs/METODO_APUESTA.md`, 1.249 favoritos con cuota): ninguna señal
   separa y se repite. La forma del favorito no avisa nada (−1,9 pts); el
   rival que no pierde se acerca (−5,2 pts, IC −10,4 a +0,1) solo en la
   segunda mitad. **Candidato fijado para medir hacia adelante desde el
   22/11/2026:** favorito de la casa entre 50 y 70 % contra un rival que no
   perdió 6+ de sus últimos 10 → no apostar. **Pendiente:** re-correr con
   unos 300 casos nuevos de ese grupo y decidir. **Validado en el padrón el
   21/11** (`backend/backtest_rival_resiste.py`): el rival que resiste es real
   contra el nivel (forma +2,6 pts, perfil DC +8,5, en las dos épocas y en la
   mayoría de las ligas) pero **la casa ya lo cobra** (−1,0 y −2,2 pts); las
   burbujas del rival no lo ven. El candidato queda sin base contra la casa
   (−0,2 pts en el tramo 50-70 %): se anota como lectura, no como regla.
   **Leído por acierto** (como apuesta el método), baja de 2 a 6 pts en todos
   los cortes: queda **candidato del semáforo** desde el 22/11/2026, «verde
   con rival que no perdió 6+ de 10 → amarillo». **Pendiente:** medirlo con
   los partes desde esa fecha (unos 150 verdes) y decidir. **Por segmento**
   (gigantes tipo Bayern o Arsenal, casa 70 %+): medido en el padrón el
   21/11. La forma reciente se achica a 1-4 pts con el control fino de
   ventaja; **el perfil DC del rival** (no pierde el 60 %+ en la condición)
   queda en 7-10 pts en todos los segmentos de favoritos y caza ~60 % de los
   tropiezos. Contra la cuota 70 %+ casi no cambia (n 291). **Segundo
   candidato del semáforo** desde el 22/11/2026: «verde con rival de perfil
   DC 60 %+ → amarillo». **Pendiente:** medir los dos con los partes desde
   esa fecha.

38. **El margen del favorito: el hándicap −1,5 y dónde no entrar** (21/11/2026,
   usuario). `backend/backtest_margen.py` (REVENTON §15.4): por cuánto gana el
   favorito por segmento y por liga, la cuota justa del −1,5 y del −2,5, y si
   las burbujas del margen del rival y del favorito marcan dónde no entrar.
   **Medido en el padrón el 21/11** (REVENTON §15.4): el gigante gana por 2+
   el 37 %; con cuota 80 %+, el 64 % (justa del −1,5 ≈ 1,56). No cubre el −1,5
   el 76-83 % cuando el rival casi nunca es goleado en su condición y el
   favorito no viene goleando (+7 a +9 pts, se repite); en Sudamérica y
   México el gigante cubre 6-20 pts menos que en Europa. Las burbujas abiertas
   del margen, débiles. **Pendiente:** juntar cuotas para la tabla fina por
   tramo de cuota (hoy 291 casos de 70 %+).

39. **Revisión `sad-analysis` v4.7 desde el caso Bayern 1-1 Köln** (21/11/2026,
   usuario: «deja bien anotados los aprendizajes, incluso cuando fueron
   categorizados y cuando no; lo debe leer el analista»). Propuesta en
   `docs/revisiones/SAD_v4.7_propuesta.md`: lo que entra al skill (riesgo bajo
   no es «sin señal»; el perfil DC del rival que el motor no ve; el margen del
   favorito y la goleada; el grande que gana apretado en Sudamérica; citar los
   perfiles enteros), la lista cerrada de lo medido que NO es motivo, y dos
   alertas calculadas para la app. **Aprobada el 21/11/2026** con todas las
   recomendaciones y aplicada al SKILL (puntos 1-6; `CORTE_VERSION` v4.7,
   `references/HISTORIAL.md`, anclas en `scripts/nucleo_reglas.json`).
   Zip subido el 21/11 a las 04:41 de Lima (`SUBIDA_VERSION`, 09:41 UTC).
   **Pendiente:** el punto 7 (alertas RIVAL-RESISTE y HANDICAP-APRETADO) espera que el usuario
   pida el desarrollo.

40. **El semáforo de las burbujas y el cruce de las dos** (21/11/2026,
   usuario tras Ameliano 1-0 Luqueño, 1632063). `backend/backtest_semaforo_burbujas.py`
   (REVENTON §19): el semáforo con la tarjeta en vez de la espina del
   analista, probado contra 2019-2026 y contra la casa, y el cruce de las dos
   burbujas (acuerdan / chocan). Corrido el 21/11 (REVENTON §19.1): el
   semáforo de las tarjetas avisa cuándo no apostar (rojo: el elegido no gana
   61,6 % contra 51,0 % por nivel; 30,6 contra 22,0 en la casa 60 %+), salvo
   en 70 %+, donde avisa el favorito que viene de empatar (35 contra 14 %,
   n 48); el cruce no avisa y el «más empate» con las dos en riesgo no se
   sostiene. Se juzga por acierto, nunca contra la casa (regla en
   `CLAUDE.md`). Congelados el 22/11/2026 como tercer y cuarto candidato del
   semáforo (`METODO_APUESTA.md`, «Las burbujas: cuándo no apostar»): no
   verde de las tarjetas con la casa bajo 70 %, y el favorito de 70 %+ que
   viene de empatar. **Pendiente:** medirlos hacia adelante con los otros
   dos (30 no-verdes para mirar, 60 para decidir).

41. **Pendientes que dejó el 21/11/2026** (caso Bayern, v4.7 y las burbujas):
   - **Medir hacia adelante los cuatro candidatos del semáforo** desde el
     22/11/2026 (`METODO_APUESTA.md`): rival que no perdió 6+ de 10; rival de
     perfil DC 60 %+; no verde de las tarjetas con la casa bajo 70 %; favorito
     de 70 %+ que viene de empatar. 30 no-verdes para mirar, 60 para decidir;
     por acierto, nunca contra la casa (regla en `CLAUDE.md`).
   - ~~**Propuesta `sad-analysis` v4.8**~~: HECHA el 21/11 junto con el juicio
     «¿entrarías?» del analista (`docs/revisiones/SAD_v4.8_propuesta.md`,
     `pronostico.entrar`, quinto candidato del semáforo). Zip subido el
     21/11 a las 08:40 de Lima (`SUBIDA_VERSION`, 13:40 UTC): desde ahí se
     mide el quinto candidato. Lo que tenía:
     llevar
     `separacionLiga` al skill (hoy solo está en el prompt de `COWORK.md`)
     junto con la regla general de las otras familias (el perfil DC pesa, el
     resto es narrativa), y cerrar en 1.7 (a) el candidato «con las dos
     burbujas en riesgo, más empate»: medido el 21/11 (REVENTON §19.1), no se
     sostiene. Sumar lo de §20 (21/11): el típico por período no avisa mejor
     que el de toda la historia; la racha larga se sostiene y la de un
     partido es la frágil; ganar toda la racha por la mínima es un aviso
     débil (+2-3 pts), y venir anotando 5+ seguidos protege.
   - **Punto 7 de la v4.7**: las alertas `dato` RIVAL-RESISTE y
     HANDICAP-APRETADO calculadas por la app, solo si el usuario pide el
     desarrollo (contrato primero).
   - **Hándicap por tramo de cuota**: rehacer la tabla del margen (REVENTON
     §15.4) cuando haya más cuotas acumuladas.
   - ~~Cerrar el capítulo de las burbujas~~: HECHO el 21/11 (REVENTON §20.1
     y §20.2: no hay periodicidad, los goles de la racha mueven 2-3 pts, las
     burbujas son lectura y freno; lo que queda son los dos candidatos del
     semáforo).

42. **El 1X2 ciego** (22/11/2026, usuario: «la prioridad es mejorar el
   acierto, no sacarle margen a los números de la casa»;
   `docs/METODO_APUESTA.md`, «El 1X2 ciego»): HECHO el sello y la medición
   (`backend/analisis/ciego.py`, `backend/test_ciego.py`). Pendientes:
   - HECHO el 24/11: el `DESDE` pasó al 22/11 (los 31 primeros ciegos son de
     ese domingo y la tabla los dejaba fuera) y el ESPEJO
     (`GET /analisis/cowork/ciego/espejo`): la calibración propia sin la casa,
     que la corrida de partes pasa a cada subagente antes de sellar y la
     rutina de los lunes informa. Medido ese día en 31: los tres 21 de 31, el
     ciego comprime hacia el medio (50-59 ganó 10 de 10) y le da de más al
     empate (METODO_APUESTA, «El 1X2 ciego»).
   - HECHO el 24/11 (usuario): el ciego son DOS LECTURAS, una por equipo
     (`ganaLocal`, `ganaVisita`); el empate es 100 − las dos y, si se cruzan
     (suman más de 100), el empate del motor las calza (`ciego.calzar`). El
     espejo calibra cada lectura por su lado. Pendiente: medir con 60 si las
     `cruzadas` avisan cuándo no apostar, y si el `pronostico.probabilidades`
     publicado del parte también pasa a las dos lecturas (hoy sigue en 1X2).
   - HECHO el 24/11: el parte también en dos lecturas (`pronostico.lecturas`,
     el backend arma el 1X2) y la curva de calibración contra los resultados
     (`calibracion_lecturas`, `backtest_calibracion_lecturas`). Medido: lo
     dicho comprime (b ≈ 1,4) pero la curva NO mejora fuera de la muestra
     (semana a semana empeora la visita, 0,5414 → 0,5509); con la ventana de
     dos semanas que pidió el usuario (`VENTANA_DIAS = 14`, 227 partes desde
     el 09/11) lo publicado está casi calibrado y la curva empeora en los dos
     lados: no entra al número, queda en el espejo. **Pendiente**: re-correr el backtest con 60 ciegos y
     más semanas; y llevar la matriz por equipo (efe-dashboard ya da «para
     ganar» con su probabilidad) como fuente de las dos lecturas.
   - HECHO el 24/11 (usuario): cuatro series «verde sin alertas» en la
     simulación (método, método fuera del medio, martingala cuidada y ganar
     fijo, sin DESCONFIAR ni la burbuja del elegido en riesgo alto;
     METODO_APUESTA, «Verde sin alertas»). **Pendiente**: mirarlas con 100+
     apuestas desde el 25/11 (`SIN_ALERTAS_DESDE`), y si el riesgo alto se
     sostiene como filtro o sale.
   - **Mirar la tabla con 60 cerrados con ciego** (cuenta desde el 22/11):
     ciego contra publicado contra favorito de la casa, y el desacuerdo.
     Primera mirada con 40 el 25/11 (METODO_APUESTA, «El 1X2 ciego»): el ciego
     acierta 68 % contra 65 % y se queda corto en el número; el usuario quiere
     sacar la 6-B y calibrar el número propio: se decide con los 60.
   - **Revisar las reglas de anclaje del sad-analysis** (v4.1 «el empate
     parte del mercado», «el favorito no se recorta»; v4.2 «el mercado que se
     mueve»; v4.5 «no restan bajo el mercado») con el ciego a la vista: se
     justificaron por el Brier, no por el acierto.
   - **Llevar el paso del ciego al skill** (`sad-analysis`, «Orden
     anti-anclaje»): hoy vive en el prompt (`COWORK.md` 3-bis) y en el
     encargo de la corrida; el skill no lo nombra.
   - **Frenar la plata en la copia de la casa** (propuesto el 22/11, sin
     decisión del usuario todavía): el método apostando solo con el semáforo
     en «confirma» y la casa en 60 %+.

43. **Revisión de los skills desde las lecciones del 17-23/11** (24/11/2026,
   usuario: «¿actualizamos los demás skills? veo mucho aprendizaje»). **Paso 1
   hecho**: `docs/revisiones/estudio_lecciones_2026-11-24/` (1.231 lecciones
   pendientes de TDE, DTP y EFE leídas una por una; sad-analysis fuera: subió
   v4.7/v4.8 el 21/11). Las reglas se sostienen en su mayoría (TDE 75 %, DTP
   55 %, EFE 61 %); `bancoProbable` y el rehacer del 17/11 bajaron los errores
   de banco, grid y F1, y el incumplimiento se movió al resto del rehacer (EFE
   con EFE-RECOMPUTO-PENDIENTE sonando y depositado igual). En el DTP, M5 es la
   única regla que falla en volumen (50 de 119). **Incidencia**: Jev dejó de
   etiquetar el modo de fallo desde el 21/11 (0 de 39 lados fallados el 22/11).
   **Jev (decidido el 24/11, hecho)**: la causa era la cuenta de Jev sin
   crédito (402 desde el 22/11 01:31 UTC). Escaneo `jev-caido` y
   `POST /analisis/jev/reetiquetar` (maestro; docs/JEV.md, FALLAS clase 5).
   **Pendiente del usuario**: recargar el crédito de Jev y, con `jev/ping` en
   verde, correr el `reetiquetar?aplicar=true`. Ojo: producción habla con
   `jevtypesafeai.com` (intermediario no afiliado, `oficial: false`); el
   revisor de coherencia costó 0,12 USD en 12 días (180 partes, 23 marcados,
   16 corregidos) y la etiqueta del modo de fallo coincide con el estudio en
   la mitad de lo que etiqueta: propuesto que el veredicto declare su clase.
   **Paso 2 hecho (propuestas, sin aplicar)**: `docs/revisiones/TDE_v0.1.28_propuesta.md`,
   `DTP_v1.10_propuesta.md` y `EFE_v1.12_propuesta.md` (+ efe-dashboard
   v1.15). **Aprobadas el 24/11 con todas las recomendaciones y aplicadas**
   (PR #637; `CORTE_VERSION` al 24/11); zips subidos ese día hacia las 07:54
   de Lima (`SUBIDA_VERSION`, 12:54 UTC). Sin decidir: el recibo que
   frena y los datos por sede (§5 del README).

44. **El caso City y el nivel largo** (25/11/2026, usuario: «mi lógica de
   separar el nivel era como por hype e hinchada… la matemática le sacó la
   vuelta a mis principios, me da miedo»). El City ganó 1 de 7 con la casa
   entre 55 y 75 % (1,4 % de chance para un equipo) y nada lo marcó. Medido:
   - El favorito que viene fallándole a lo esperado no separa, ni contra el
     nivel (5 años) ni en los grandes (`backtest_favorito_falla`,
     METODO_APUESTA «El favorito que viene fallando»).
   - **El nivel largo sí predice mejor** (`backtest_nivel_largo`, 49.841
     partidos, prueba desde el 14/03/2026; MOTOR §2.6): el actual + el
     promedio de 3 años juntos bajan el log-loss del 1X2 en −0,0081 en todos
     y en −0,052 en los partidos de los grandes (55,8 → 60,1 % de acierto).
     El largo solo es peor en todos y mucho mejor en los grandes.
   - Las alertas del parte, calibradas sobre 370 partes (METODO_APUESTA,
     «Las alertas del parte, calibradas»): ninguna separa en el sentido de no
     apostar con muestra; T.54-B era el City contándose a sí mismo.
   **Pendiente, decisión del usuario** (el motor es sagrado: MOTOR §2 + los
   dos lados + vectores dorados): llevar al motor el nivel combinado (F).
   Antes: correrlo con `--padron` en el servidor (707 equipos, todas las
   ligas) y medir qué cambia en μ, el gap y el reventón, que también leen el
   nivel.
   **HECHO el 25/11 (usuario, «calibremos solo el semáforo, hacia atrás»)**:
   el semáforo calibrado por razones (METODO_APUESTA, «El semáforo calibrado
   por razones»; `backtest_semaforo_razones`), y el mismo día **retirado del
   chip** (usuario): el número publicado separa mejor. Decide el número: serie
   «Método 55 %+» (`metodo55`), primera en la Simulación; las series por color
   y el semáforo de las espinas siguen como dato hasta cerrar su medición.
   **El nivel de 3 años ya se calcula en el backend** (25/11, usuario: «sí,
   hazlo»), pero solo para la serie «Más de 2,5 goles» (`golesMas25`,
   METODO_APUESTA «Más de 2,5 goles»), que no apuesta cuando los dos equipos
   suman menos de 5,18. El motor sigue sin tocarse. Se revisa con lo que la
   serie haga desde el 25/11, porque el corte salió de los partidos de atrás.

45. **La doble oportunidad: acertamos más y ganamos menos** (25/11/2026,
   usuario: «podemos encontrar una forma, pero no ahora»). En 1.000 partes
   cerrados, el elegido más el empate acierta el 77 % (el simple, el 56 %),
   pero pierde −4,6 % en plano (el simple gana +2,6 %): cubre el empate, que
   la casa daba al 24,5 % y salió en el 21 %. En el 55 %+ sin alertas casi
   empata (−1,0 %) con rachas de derrota más cortas. Estudio en
   `docs/revisiones/ESTUDIO_DOBLE_OPORTUNIDAD_2026-11.md`. **Pendiente**:
   buscar dónde el empate sale más de lo que la casa cobra; si se encuentra,
   recién ahí una serie en papel.

46. **La caída del control y lo estacional** (01/12/2026, usuario: «solamente
   cuando vemos el control ya nos damos cuenta de que puede ser estacional»).
   Medido con `backend/backtest_cierre_torneo.py` (5 años, 25 ligas, 21.740
   favoritos por nivel; `docs/METODO_APUESTA.md`, «¿La caída del control es
   estacional?»): el cierre del torneo NO avisa (últimas 4 fechas +0,7 pts,
   IC −1,4 a +3,0) ni la ventana 08/11-01/12 (−1,9); el ARRANQUE sí y se
   repite (primeras 4 fechas +3,7, IC +1,1 a +6,3; Sudamérica en enero-marzo).
   Pendientes:
   - **Revisar los partes para mejorar el método de apuestas** (usuario,
     01/12: «hay que dejar como pendiente revisar los partes y empezar a
     estudiarlos»): por qué el método más nuevo (55 %+) queda casi a la par de
     «solo en verde» en ROI; de dónde viene la caída del control por región,
     por tipo de torneo (selecciones, internacionales, liga) y por tramo
     (60 %+ contra menos), antes y después del 08/11; y si el elegido dejó de
     ser el favorito de la casa desde las dos lecturas del 24/11.
   - **Martingala 60 %+ ajustada**: sigue recuperando TODA la deuda de la
     línea (`1 + perdida / (cuota − 1)`), lo que el 14/11 se corrigió a ⅓ en
     la «fuera del medio». El escalón de −37 u y los saltos de la gráfica
     salen de esa regla; mirar la fila (monto, cuota, línea) para descartar
     una cuota mal capturada y decidir con el usuario si se pasa a ⅓ o se
     retira.
   - **El arranque como alerta por fecha**: volver a correr el backtest en
     febrero de 2027 y decidir si entra al EFE (alertas por fecha) para el
     muy favorito en sus primeras 4 fechas en Sudamérica.
   - **Segunda tanda, medida el mismo día** (pedido del usuario): el cierre
     del Apertura no avisa (+0,0); los torneos internacionales cerca no le
     bajan la victoria al favorito; el rival que ya no se juega nada lo hace
     ganar más (−11,8, se repite); y el favorito que ya no se juega nada contra
     uno que sí no gana 62 % contra 50 % (+12,5, IC +3,6 a +21,8), pero son 95
     partidos en 5 años y la segunda mitad no separa: pista para las últimas
     fechas, no regla.
   - **Por qué cae la curva** (medido con el favorito de la casa en los 2.104
     partidos del padrón con cuota, sin partes): del 28/10 al 07/11 el
     favorito ganó 60 % y en todo otro tramo desde septiembre 55-56 %. La
     Simulación arrancó en la mejor racha; desde el 08/11 el favorito gana lo
     de siempre y la plana baja de a poco. **Falta** (con los partes): por qué
     lo analizado cayó más que el padrón (53 % contra 56 %), es decir, la
     mezcla de partidos de la agenda (Sudamérica y el favorito local son donde
     más bajó).
   - **Tercera tanda (el usuario tenía razón con el cierre de 2026)**: con el
     favorito de la casa, en Sudamérica sin Brasil el favorito en sus últimas
     4 fechas ganó 45,8 % (240) contra 56,3 % fuera (485), con la misma fuerza
     según la casa; México 27 % contra 56 %. Hacia atrás (favorito por nivel,
     septiembre-noviembre) va en el sentido 4 años de 5, pero ese corte se
     eligió después de ver 2026. El torneo internacional a 7 días y la copa
     nacional a 7 días no avisan. **Pendiente**: volver a medir con el cierre
     de 2026 terminado y decidir si «cierre de año en Sudamérica y México»
     entra como alerta por fecha.
   - **Cuarta tanda**: las primeras 4 fechas del Apertura separan y se
     repiten (el favorito gana 40,0 % contra 47,6 %; 5 años, 9 ligas de 9); las
     del Clausura no; el mercado de Europa abierto no; la liga en fecha FIFA
     le baja 5 puntos al muy favorito. **Candidatas a alerta por fecha**, a
     decidir por el usuario: «arranque del año en Sudamérica y México» y
     «fecha FIFA con muy favorito».
   - **Skills y burbujas por región** (usuario, 01/12: «deberíamos ajustar
     nuestro skill a regiones, sea continentes o países, pero tendríamos que
     analizar burbujas de todos los tipos para cada uno»). Hoy corta por liga
     solo el reventón total (`backtest_burbuja --padron`, `separacionLiga`).
     Plan: (1) agregar el corte por región y por país a `backtest_familias`,
     `backtest_reventon_cruzado` y `backtest_semaforo_burbujas`, con la base
     de cada región sacada de esa región; (2) correrlos con `--padron` en el
     servidor (bajar las historias de `/constantes` de 600 equipos por la API
     pesa cerca de 1 GB); (3) primero por región (Europa, Sudamérica, México)
     y por país solo donde la región separe, porque por país quedan pocas
     burbujas de cada tipo; (4) recién con eso, decidir qué cambia en cada
     skill.
   - **Quinta tanda (burbujas por liga y favorito por equipo, 10 ligas)**:
     las burbujas no se comportan distinto por región (no piden skill por
     región); el favorito SÍ depende del equipo y se repite (r +0,46 entre
     mitades), casi todo por el tamaño del club: el favorito ocasional (menos
     de 30 veces en 5 años) gana 33 % donde el nivel esperaba 47 %.
     **Pendiente, a decidir por el usuario**: una marca «favorito ocasional»
     para la lectura por nivel (ciego y sad-analysis), contada solo con lo
     anterior al partido; va de la mano con el nivel largo (DEUDA 44). La
     corrida fue suelta y sin amistosos: si se adopta, pasa a un backtest con
     test y se repite en el servidor con `--padron`.
   - **Sexta tanda: la marca «favorito ocasional» medida** (favorito por
     nivel en menos del 20 % de sus 40 partidos de liga anteriores): el
     favorito gana 39,7 % contra 53,0 % (+10,0 en el mismo tramo, IC +8,5 a
     +11,5), marca el 16,6 %, caza el 20,3 % de los tropiezos, los 5 años y 25
     ligas de 25. Con el favorito de la casa en 2026, el ocasional ganó 48 %
     contra 61 % del habitual en el tramo 45-60 %. **Pendiente, a decidir por
     el usuario**: llevarla al backend como dato del partido (`favoritoOcasional`
     de los dos equipos, calculado, no preguntado al modelo), a la lectura
     ciega y como serie en papel de la Simulación.
   - **Hecho el 01/12: la costumbre de ser favorito como número**
     (`backend/analisis/costumbre.py`, `test_costumbre`): viaja en cada apuesta
     de la Simulación con su tabla por bandas y dos series planas (sin el
     ocasional, bajo 20 %; solo el habitual, 50 %+), que cuentan desde el
     02/12. Decisión del usuario: NO se le muestra al analista (se pega a la
     casa); es una señal aparte. **Pendiente**: revisar la tabla con 60
     cerradas nuevas; si acompaña, decidir si pasa a la lista de Partidos y a
     una serie del método (no plana).
   - **La fusión, probada y retirada (02/12)**: la costumbre no suma encima
     del verde sin alertas (las 71 apuestas que sacaba ganaban 63 %). Quedan
     las dos planas de la costumbre, a decidir si también salen. **Lo que
     sigue**: señales de NO apostar medidas sobre nuestro elegido, no filtros
     de favoritos; candidatas ya medidas con el favorito de la casa en 2026:
     el cierre de torneo en Sudamérica y México y el favorito local del
     partido parejo. Falta estudiar las apuestas que pierde la mejor serie
     (pide los partes, que el usuario todavía no autorizó a bajar).
   - **Hecho el 02/12: el cierre de torneo como señal de NO apostar**
     (`backend/analisis/cierre.py`, `test_cierre`): cada apuesta lleva
     `cierreTorneo`, la tabla «Cuándo no apostar» lo cuenta con y sin, y la
     serie «verde sin alertas fuera del medio, sin cierre americano» se lee
     contra la mejor. Cuenta desde el 03/12. **Pendiente**: el cierre de 2026
     termina en diciembre; volver a mirar con el Apertura de 2027. Y el
     semáforo solo no separó del 13 al 30/11 (46 % contra 45 %): si en
     diciembre tampoco, se revisa.
   - **Los casos (02/12): queda como aprendizaje, no se mide** (usuario:
     «déjalo como aprendizaje, no midamos, parece que aportará poco»). Con el
     largo de la racha, cómo viene el equipo casi no avisa y cómo viene el
     RIVAL avisa poco: saca unos 3 fallos de cada 100 apuestas (con el rival
     ganando 2+ nuestro elegido no ganó 24 de 41). No entra a la Simulación ni
     se repite con la K, salvo que el usuario lo retome.
   - **El experto por equipo (02/12)**: idea del usuario (un especialista por
     equipo, realista y no hincha, que da el veredicto final de «hoy no
     apostar» después de leer los skills). La comprobación previa dijo que hoy
     tendría poco de donde aprender, así que se empieza por la MEMORIA.
     **Hecho**: la historia escrita por equipo (`backend/analisis/especialista.py`,
     `test_especialista`) para TODOS los equipos de la Premier y La Liga, para
     poder cruzar lo que dice cada lado. Tras cada partido cerrado con parte,
     la corrida de veredictos escribe la entrada con el skill
     `escribidor-escribano` y la deposita; el parte de esos equipos también
     pasa por ese skill; se lee en la pantalla Equipo. La historia hacia atrás
     la puede escribir un agente de fuera con `docs/HISTORIA_EQUIPOS_HACIA_ATRAS.md`
     (el skill está copiado en `docs/skills/escribidor-escribano/`).
     **Hecho el 05/12** (usuario: «vamos por eso, además tiene que aportar un
     párrafo al Ensayo del parte para cada equipo»; antes de los 15 partidos
     por equipo que se pensaban esperar): lo que lo hace especialista es su
     memoria. (1) La FICHA del equipo (`ficha_equipo`, `POST
     /analisis/cowork/especialistas/{id}/ficha`): quién es y lo que su historia
     ya mostró que se repite, con cuántas veces; la escribe y la reescribe,
     solo cuando cambia algo, el mismo subagente que escribe la entrada de la
     historia. (2) Más memoria: ese subagente lee la ficha y 10 entradas (antes
     5); el analista del parte, la ficha y 3 entradas, en el expediente. (3) LA
     VOZ DEL ESPECIALISTA antes del partido (`previa_especialista`, `POST
     /analisis/cowork/{id}/especialista`): un párrafo por equipo, antes del
     pitazo, que el parte trae al leer en `especialistas` y la pantalla muestra
     en el Ensayo. Va aparte del parte para que un re-depósito no lo borre. Lo
     escribe el analista del partido y no un subagente aparte (releer el parte
     costaba tokens); la entrada de después dice si su aviso se cumplió.
     Sigue todo APAGADO sin `SAD_ESPECIALISTAS=1`.
     **Pendiente**: leer las primeras fichas y voces y ajustar los encargos;
     con 15 partidos por equipo, ver si los avisos del especialista separan
     (cuánto más tropieza el elegido cuando avisa) antes de darle peso.
     **Revisado el 02/01/2027** (`docs/revisiones/revision_hincha_2027-01-02/`,
     50 partidos, 97 voces, sin copas): avisa contra su equipo en 77 de 97 y el aviso no
     separa (favorito con aviso firme, 15 de 22; sin aviso, 8 de 13). Lógica del
     usuario: UN hincha lógico, el mismo razonamiento para cada equipo, y el
     cruce de los dos lados. Propuesta escrita ahí (cinco preguntas iguales para
     todos, con «de cuántas» y la liga al lado). **Armado en la rama el mismo día**
     (el usuario lo aprobó «para probarlo, sin que pese en el ensayo»):
     `backend/analisis/hincha.py`, `GET|POST /analisis/cowork/{id}/hincha`,
     `…/hincha/juicio`, `…/hincha/medida` y `modos/encargo-hincha.md`. No se ve
     en la pantalla ni entra al parte. Al fusionar arranca solo en los partidos
     de la Premier y La Liga. **Falta**: que el usuario decida pasarlo a main; con
     60 partidos, mirar `medida` antes de darle peso. Ojo: son 7 patrones por
     equipo, así que alguno sale «distinto» por azar; por eso se pide la causa.
   - **Los fallos en doble oportunidad (02/01/2027)**, usuario: «cazar nuestros
     partes fallidos para darle menos peso a ciertas variables»
     (`docs/revisiones/estudio_fallos_doble_2027-01-02/`). 300 partes sin copas:
     fallaron 53 y la cuota esperaba 69. De 83 variables ninguna separa más que el
     azar; no se movió ningún peso. **Para seguir**: defensa improvisada del rival
     como razón a favor, muchas bajas del elegido, contexto raro, y la duda por
     «la lectura contradice al número». Repetir la medida con partidos nuevos,
     solo sobre esas cuatro, antes de tocar algo.
     **Aprobado medirlas** («Sí, mide las cuatro»): plan y conteo en
     `docs/revisiones/seguimiento_cuatro_2027-01-02/` (`cuenta.py`); se decide
     una sola vez por variable, con 160 partidos nuevos que la tengan.
   - **Las burbujas en el ensayo (02/01/2027)**, usuario: «puede que el ensayo a
     veces le dé menos peso a las burbujas» (`docs/revisiones/estudio_burbujas_2027-01-02/`).
     Con la tarjeta en contra del elegido (111 de 300), el ensayo la cambió en 76:
     perdió 18 contra 5 de 35 siguiéndola; puede ser azar. En Fiorentina–Lazio vio
     que el rival casi no pierde en casa y las reglas SAD-6A-perfil-dc-motor y
     SAD-6F-no-repetir-app no le dejaban frenar. **Probado el mismo día sobre
     partidos viejos** (`docs/revisiones/prueba_frenos_2027-01-02/`): ni la racha
     cerca del techo ni el rival que casi no pierde en casa convienen como motivo
     de duda. El segundo avisa solo con el elegido por nivel sin cuota (+6,4 pts,
     3.794 casos). Los dos a la vez quedan como pista, con 21 casos con cuota.
     **Sumadas al seguimiento** (usuario: «Dale, continúa»): los dos frenos a la
     vez (se decide con 45 partidos) y la burbuja en contra que el ensayo cambió (160).
   - **Decisión que es del usuario**: si la Simulación debería mostrar al lado
     del control la misma curva en todo el padrón, para ver de un vistazo si
     una caída es nuestra o de los favoritos en general.
   - **Las derrotas del 60 %+ desde el 27/11 (09/12/2026)**, usuario: «hay que
     entender esas 29 derrotas». Con la casa en 60 %+, el elegido no ganó 29 de
     66 (antes, 35 de 182); 17 fueron empates. Cayeron en jornadas: el sábado
     05/12, 11 de 19, y el fin de semana del 28-29/11, 9 de 24. Los métodos que
     aguantaron no leyeron nada que la plana ignorara: los salvó el freno del
     tramo 60+ (pausó 19 de las 29, y también 18 de las 37 victorias). En los 19
     partes del 05/12 (estructura completa en todos) lo único que separó fue el
     rival con el IP del EFE en rojo (más de 7, varios titulares fijos fuera):
     6 de 8 favoritos no ganaron, contra 5 de 11; en las seis el favorito dominó
     sin convertir y el rival hizo su gol de pelota parada, de un error o de un
     rebote. **Comprobada el mismo día en los 248 partidos de 60 %+ con parte:
     no se sostiene.** Con el rival en rojo, el favorito no ganó 16 % antes del
     27/11 (contra 21 % sin rojo: ahí sí era ventaja, como leía el parte) y 48 %
     desde el 27/11 (contra 41 %). La caída es general: de 19 % a 44 % en todos
     los grupos, en las ligas de Europa (17 → 40 %) y de América (26 → 50 %), y
     en los dos tramos de la casa (60-70: 27 → 52 %; 70+: 9 → 31 %). Lo único
     que ya separaba antes y separa más ahora, en las ligas de Europa: el
     favorito con un partido de Champions, Europa League o Conference en los 1-4
     días SIGUIENTES no ganó 11 de 44 (25 %) antes y 8 de 14 (57 %) después;
     sin torneo cerca, 16 % y 29 %. Choca con `backtest_cierre_torneo.py` (5
     años: con internacional a 4 días el favorito ganó MÁS, −4,7), que mezcla
     antes y después del partido europeo y usa el favorito por nivel.
     **Medido el 09/12** (usuario: «desde que la Champions cambió de formato;
     mi hipótesis es diciembre o vacaciones»), con `casos()` y `separa()` del
     backtest, ligas de Europa desde el 01/09/2024, 3100 partidos de favoritos
     que juegan copa europea: con el europeo en los 1-4 días SIGUIENTES el
     favorito gana MÁS (no gana 34,8 % contra 41,4 %, −5,7, IC −9,4 a −1,6),
     sobre todo en septiembre y octubre; desde diciembre esa ventaja desaparece
     (diciembre 41 % contra 40 %; enero a mayo, parejo o peor) y diciembre de
     2025 fue malo (12 de 21) pero diciembre de 2024 no (7 de 27): indicio, no
     regla. Diciembre en sí no es peor en Europa (favorito por nivel que no
     gana: 44 % en 2024, 45 % en 2025, contra 40-50 % en octubre y noviembre);
     lo de 2026 es raro (52 % en los primeros 61 partidos de diciembre). En
     Sudamérica sí pesan enero y febrero (arranque, ya medido el 01/12).
     **Cerrado el 09/12** (usuario: «la evidencia muestra que solamente fue
     algo de esta temporada»): no se lleva a la Simulación ni a una regla; el
     resumen está en `docs/METODO_APUESTA.md`, «La caída del favorito de 60 %+
     desde el 27/11». Queda abierta solo la incidencia del recómputo del EFE.
   - **Incidencia: el recómputo del EFE con el once, sin atender al pitazo**
     (09/12/2026). En los partes del 05/12, Willem II–Feyenoord (1552251) y
     Barcelona–Celta (1570476) cerraron con EFE-RECOMPUTO-PENDIENTE activa sobre
     el elegido, y Napoli–Lecce (1550225) dejó escrito en `pendientes` «EFE sin
     recomputar con el once». El rehacer no atendió una alerta que la rúbrica
     (EFE v1.11) da como incumplimiento. Para el mantenimiento: contar cuántos
     partes de la última semana cierran con la alerta activa y ver si el rehacer
     la lee; la guardia sería que el rehacer no dé por cerrado un parte con
     EFE-RECOMPUTO-PENDIENTE. No se depositó por la API: la sesión que la
     encontró solo tenía el token de lectura.
     **Tomada por el mantenimiento del 09/12 (mediodía).** Medido: de los 100
     partes jugados del 02 al 09/12, 17 cierran con la alerta sonando y 14 con
     el once de ese lado capturado 15+ minutos antes del pitazo (casi todos de
     la Copa del Rey del 02-03/12, con rotación; el once llega 16-28 min antes
     y el rehacer rehace el DTP pero no el EFE). El rehacer SÍ la lee
     (`parte.REHACER_POR` la incluye desde el 17/11 y `modos/rehacer.md` pide
     recomputar), pero con el tope encima el modo permite dejarla y decirlo en
     `notas`. Guardia: el chequeo `recomputo-sin-atender` del escaneo (se
     deposita; FALLAS clase 3) la grita cada vez. Que el recibo FRENE el
     depósito rehecho con la alerta sonando sigue siendo decisión tuya
     (estudio de lecciones del 24/11, «El recibo que frena»). Tampoco se pudo
     depositar desde el mantenimiento: el `SAD_TOKEN_COWORK` del entorno de la
     sesión responde como el token de lectura de la web (`POST …/incidencias`
     → «La web no puede POST … con su token de lectura»).

47. **Ahorro de tokens: lo auditado** (02/12/2026, usuario: «hay que ver cómo
   ahorramos tokens primero»; no hacer merge de los especialistas hasta
   decidirlo). Dos auditorías de solo lectura:
   - **Qué carga cada agente.** Un subagente de partes carga ~490.000
     caracteres de instrucciones: los cuatro skills el 77 % (377.000; la
     rúbrica del EFE 88.000, el TDE 114.000, el DTP 88.000, sad-analysis
     77.000), el prompt del batch de `docs/COWORK.md` el 16 % (76.700) y
     `CLAUDE.md` el 5 % (24.000, de los cuales 14.900 son la lista de
     comandos). Un subagente de veredictos, ~250.000 (tres skills enteros).
     Mantenimiento puede leer hasta ~310.000 (DEUDA 124.000, FALLAS 76.000,
     REGLAS 40.000). El orquestador además escribe el encargo entero (12.000)
     en cada una de las 50 llamadas.
   - **Qué hace el analista que puede hacer el código.** Un parte son 14
     llamadas a la API como mínimo; con un «expediente» del partido en una
     sola respuesta, las cuotas dentro del sello del ciego y el EFE dentro del
     recibo, quedan 4. `/burbujas` trae 16 KB por equipo que el prompt no usa.
     El recibo ya valida unas 40 reglas que el prompt además explica (12-15 KB).
     Calculable y hoy lo hace el modelo: bloque E y C3 del EFE, parte de A, B
     y D, cuatro índices del TDE (S1, S2, C3, P1c), CALENDARIO EXIGENTE,
     EJE-DEBUTANTE, y copiar a mano el plantel, los sancionados, P1a/F1/F2 y
     el 1X2 del motor.
   **Tanda 1, hecha el 02/12** (sin riesgo para el análisis): la lista de
   comandos salió de `CLAUDE.md` a `docs/COMANDOS.md` (de 24.000 a 10.200
   caracteres en cada agente); los encargos de partes, veredictos e historia
   viven en `modos/encargo-*.md` y la corrida los manda por referencia, con la
   calibración y el espejo en un archivo común; el punto 2 del prompt pasó a
   un anexo que el analista no lee; la respuesta del sello del ciego trae las
   cuotas y la ventaja por fuerza (`despuesDelSello`) y el recibo trae el EFE
   de cada equipo (`efe`): tres llamadas menos por parte. Los especialistas
   quedan APAGADOS hasta que el usuario ponga `SAD_ESPECIALISTAS=1`.
   **Tanda 2, hecha el 02/12**: el expediente del partido
   (`GET /analisis/cowork/expediente/{id}`, `test_expediente`) junta en una
   llamada lo que el analista leía en ocho, con las burbujas sin las listas
   que el análisis no lee (en producción, de 90 KB a unos 13 por equipo); un
   parte pasa de 14 llamadas a 4. Del prompt del batch y del encargo salieron
   fechas, números de incidencia, anécdotas y párrafos repetidos (prompt de
   72.400 a 68.900 caracteres; encargo de 12.500 a 9.500), sin tocar reglas:
   comprobado que no se perdió ningún campo entre comillas invertidas ni
   ningún código de alerta. **A mirar en la primera corrida tras publicar**:
   que cada analista lea su encargo, que los partes lleguen completos y que
   no suban los rechazos.
   **Tanda 3, hecha el 02/12 (la parte segura)**: el expediente del cierre
   (`GET /analisis/cowork/expediente-veredicto/{id}`): el parte, lo objetivo y
   la ficha en una llamada en vez de tres, con el parte sin lo que el cierre
   no lee (un parte mediano pesa 155 KB al leerlo; salen unos 38). **Queda
   sin hacer, a decidir por el usuario**: que el servidor arme el plantel
   desde la base y el analista mande solo los ajustes (es el mayor ahorro de
   texto escrito, pero cambia cómo se arma la tabla F1), los sancionados a
   `fuera` solos (hoy tiene la excepción «la prensa dice que juega») y heredar
   P1a, F1 y F2 del TDE como ya se hace con C1 y SOB2 (pisa lo declarado
   cuando discrepa: mueve el índice). También sin tocar: `reventonCalculado`
   (24 KB por parte) y el modo `rehacer`, que lee el parte entero.
   **Orden propuesto**: (1) sin riesgo: sacar los comandos de `CLAUDE.md`,
   encargo por referencia, quitar del batch lo que el encargo ya anula, las
   cuotas en el sello del ciego, el EFE en el recibo, validaciones nuevas en
   el recibo; (2) el expediente del partido y el prompt partido y sin
   historia; (3) valores por defecto al depositar y el objetivo del veredicto
   en una llamada; (4) solo con medición y decisión del usuario: insumos del
   EFE y del TDE calculados, extractos de los skills para el veredicto,
   saltar la búsqueda del DT.

48. **Qué gastan las rutinas, medido** (08/12/2026, usuario: «ahorrar tokens es
   el objetivo»; el 7 % de la semana se fue en una noche). Desde el reinicio
   del límite (08/12, 01:00 UTC), a precio de lista: veredictos 139 USD (45
   veredictos y 22 historias, 67 subagentes), rehacer ~20 (sesión fija de
   740 mil tokens: el 06 y 07/12 el límite frenó también la rotación; ya
   rotada, el disparo vacío bajó de 0,47 a 0,08 USD) y mantenimiento ~4-7.
   - **Las rutinas corren en Opus 5.5, nunca en Fable 5.2** (usuario,
     08/12): Fable cuesta el doble (8/40 contra 4/20 por millón; la caché
     igual). La rotación crea las sesiones con `claude-opus-5-5` y las cuatro
     vigentes lo tienen (comprobado el 08/12). Cambiar el modelo de ESTA
     conversación no toca las rutinas.
   - **Dónde se van los 139 USD**: escribir caché 44 % (cada subagente carga
     lo suyo por primera vez: 67 × ~177 mil tokens), releerla 38 %, texto
     generado 17 %. El orquestador pesa poco: lo caro es lo que carga cada
     subagente.
   - **Qué carga un subagente de veredicto** (medido sobre 1557500,
     Chelsea–Liverpool, tokens ≈ caracteres / 3,3): los tres skills ~105 mil
     (TDE 114 KB + CALIBRACION 37, rúbrica EFE 88 + 10, DTP 88), el
     expediente-veredicto ~60 mil (196 KB: `ficha.*.jugadores` 35 KB,
     `lecturaSad.reventonCalculado` 23 KB, `dtp.bloques` 26, `tde.bloques`
     20) y el sistema ~20 mil. Uno de historia ~120 mil (escribidor 104 KB,
     el parte ENTERO 161 KB, ficha 42, historia 20). Uno de partes ~200 mil
     (punto 47) y ~230 mil con especialista (más el escribidor).
   - **Dónde está el peso dentro de los skills**: en el TDE, «Disciplina» son
     84 de 114 KB; en el DTP, «MÓDULOS» 80 de 88; en la rúbrica del EFE, el
     bloque F 34 y las alertas 21 de 88. Mucho es caso y fecha de cada regla
     (54, 97 y 86 marcas de versión), no la regla.
   - **Un veredicto medido paso a paso** (08/12, 1505581 con prensa, sin el
     POST): 24 llamadas, 2,16 USD en frío (1,9 dentro de la rutina, donde las
     ~52 mil fichas de sistema y herramientas ya se comparten entre
     subagentes; las otras ~23 mil se escriben en cada uno). Escribir caché
     1,23 (los skills ~0,45, el expediente ~0,30), releer 0,64, salida 0,29.
     El expediente ya se lee por partes con python (diez llamadas). Los
     skills se cargan AL FINAL (pasos 18-20), así que casi no se releen:
     ponerlos en el prompt de base de un subagente fijo costaría lo mismo
     (se ahorra la escritura, se paga la relectura en cada paso). No leyó
     `rubrica-efe` ni `CALIBRACION` del TDE (a mirar: el encargo nombra «Cómo
     se cierra un caso»).
   - Opciones a decidir (usuario): extracto de cierre de cada skill para el
     veredicto; expediente-veredicto sin `jugadores` ni `reventonCalculado`;
     historias en Sonnet 5.5 (prueba A/B de 5 antes); paso 0 barato del
     mantenimiento; rehacer cada 15 min en vez de 10.
   - **Aplicado el 08/12 (usuario): B, D y dos arreglos del veredicto.**
     B: el expediente en dos pasos. D: la prevención del mediodía y de la
     tarde se salta si nada cambió. Además, medido en la corrida del
     07-08/12 (los 45 subagentes, evento por evento): 6 de 45 no cargaron
     los tres skills (uno ninguno) y sus lecciones del EFE redescubrieron
     reglas (F3 por zona, GK-FALLA-ACTIVA declarativa) → sin los tres
     skills no hay POST y la corrida relanza una vez. Ninguno leyó la
     rúbrica del EFE (3 con un `grep`); 22 abrieron «Cómo se cierra un
     caso» del TDE, que llena columnas del `registro.csv` que el veredicto
     no tiene → el encargo ya no la pide. Prueba A/B a ciegas (Barcelona–
     Celta, Napoli–Lecce, Monaco–Angers, sin POST, un evaluador sin saber
     el origen): sin la rúbrica, 5 de 12 lecciones del EFE correctas, 4 con
     la alerta mal leída (COLAPSO con el D3 ❌ que abrió, EJE-DEBUTANTE
     leída como vía, F3 cubierta juzgada por volumen, D3 🔶 por ❌) y 1
     redescubrimiento; leyendo «ALERTAS AUTOMÁTICAS» y «F3», 9 de 10
     correctas y ninguna mal leída; mejor en los 3 partidos; 2,30 contra
     2,17 USD por veredicto. N = 3 y una corrida por brazo: es tendencia,
     no certeza; lo omitieron las dos versiones (COLAPSO sin probar de
     Lecce, las T.54). A mirar en una semana: lecciones del EFE con
     «contraejemplo» o «no se cumplió» contra la rúbrica.

49. **El ensayo se escribe con una ficha, no con el Escribano entero**
   (08/12/2026, usuario: «el ensayo que se redacte se redacte mejor… el
   escribidor escribano gasta muchos tokens»). El skill pesa 104 KB y está
   hecho para alumnos de Mesa de Estudios; solo lo cargaban los partes con
   especialista. Se sacó lo que aplica a
   `.claude/skills/corrida-sad/modos/estilo-ensayo.md` (4,6 KB): la verdad,
   un asunto por párrafo, el enlace entre oraciones, mostrar antes de
   calificar, un glosario de la jerga de la casa (K, espina, corte,
   tarjeta, siglas de los skills) que el Escribano no tiene, dos ejemplos
   de antes y después y una relectura de cinco preguntas. Conserva las
   frases que busca el recibo («burbuja», «empate técnico de formación»,
   «contra el riesgo»). La leen todos los partes y `rehacer`; el Escribano
   entero ya no se carga en los partes (sigue en `encargo-historia.md`).
   - **Prueba A/B a ciegas** (Monterrey–Chivas, Boca–Gimnasia, Real Jaén–
     Valencia; reescribir el ensayo desde el parte, sin POST; un evaluador
     con el Escribano entero y el material para verificar cifras): con la
     ficha 8, 7 y 6 (media 7,0; primera en dos partidos), con el skill
     entero 5, 6 y 8 (6,3), sin guía 6, 4 y 6 (5,3), el original de
     producción 3, 5 y 5 (4,3; en Monterrey se escribió antes del once
     oficial, así que el original quedó en desventaja). Tokens por
     redactor: ~104 mil sin guía, ~114 mil con la ficha, ~155 mil con el
     skill. La ficha fue la única versión sin K, espina, tarjeta ni corte
     sin explicar; el skill entero no las traduce porque no conoce la casa.
   - **Lo que la prueba corrigió**: la ficha decía que el empate técnico
     de formación es «que los dos llegan igual de armados», y un ensayo lo
     escribió así. Es al revés: hay una brecha en los números, pero no se le
     puede creer. Corregido antes de aplicar.
   - **Límites**: N = 3, una corrida por brazo, el evaluador es el mismo
     modelo; «contra el riesgo» no se dio en ningún partido. Si el
     Escribano cambia, se refresca la ficha (dice de qué versión salió).

50. **Revisión de los skills desde las lecciones del 24/11 al 08/12**
   (09/12/2026, usuario: «tenemos como 3000 asuntos por aprender; primero hay
   que clasificarlos, entenderlos y luego recién aplicarlos»). **Paso 1
   hecho**: `docs/revisiones/estudio_lecciones_2026-12-09/` (las 3.208
   lecciones pendientes de los cuatro skills leídas una por una en 20 tramos;
   sad-analysis entra con v4.7/v4.8). Sostuvo: TDE 78 %, DTP 56 %, EFE 61 %,
   sad 49 %. Lo de la v0.1.28 del TDE funcionó; el texto de la DTP v1.10 es
   correcto pero no se cumple; el M5 sigue siendo la única regla del DTP que
   falla en volumen (131 de 357); en sad falla el HECHO de la espina, no la
   regla (va a medir). **El freno del recibo decidido el 24/11 no se hizo** y
   el rehacer con el once empeoró en el EFE. **Pendiente del usuario**: las
   decisiones del §7 del README (recibo que frena, datos para la corrida, paso
   2 con TDE v0.1.29, DTP v1.11, EFE v1.13 y sad-analysis v4.9).

51. **Los skills se reorganizan y viven en el repo** (09/12/2026, usuario,
   tras el estudio del punto 50 y dos rondas de debate con Fable 5.2:
   «no quisiera ir con un prototipo, me gustaría cambiarlos de frente… que
   vivan en el repo, porque esto de subir los skills a mí no me convence»).
   **Agendado por el usuario para el lunes 14/12/2026 a las 20:00 de Lima. NO
   está programado como rutina**: se arranca en una conversación, a mano.
   - **Antes de empezar**: los créditos de la cuenta listos; durante unas horas
     la generación de partes queda cedida a este trabajo (el usuario lo
     supone así; confirmarlo y pausar la rutina si hace falta).
   - **El diagnóstico**: la regla no tiene sitio en el parte (si vive en prosa,
     su ausencia no se ve) y el veredicto juzga sin leerla, con el resultado a
     la vista y con `reglaTocada` libre (64 nombres solo en el DTP): ahí nacen
     los aprendizajes falsos y duplicados. Una regla vive hasta en seis copias
     (zip de la cuenta, `docs/skills`, `docs/COWORK.md`, encargos, recibo,
     `nucleo_reglas.json`) y crece por capas (DTP M3 ~3.000 caracteres).
   - **La forma nueva** (cada skill en `.claude/skills/<skill>/`, sin zip; el
     merge aprueba y el parte sella el commit del skill): el **método** en
     prosa corta que nombra las reglas por id; 8-10 **principios** al frente;
     las **fichas** (`reglas.yaml`: id fijo, regla en 2-3 oraciones, aplica
     cuando, se escribe en, lo verifica recibo/dato/criterio, un ejemplo y un
     contraejemplo, va con / cede ante); el **historial** que el analista no
     carga. El expediente dice qué fichas disparan; el veredicto lee solo
     esas y elige el id de una lista cerrada (más «nueva»). Reglas de edición
     con test: una regla por ficha, ampliar = editar «aplica cuando», sin
     marcas de versión en el cuerpo, tope de largo, «mal aplicada» no cambia
     el texto (va a campo, dato o recibo), solo «regla falló» medida sobre
     todos los partidos donde disparó.
   - **Sin piloto** (decisión del usuario), con tres resguardos: inventario de
     cada regla vigente con su destino y test de que ninguna ancla queda sin
     ficha; línea de base medida antes (tasas de avisos del recibo y este
     estudio); la versión actual etiquetada en git para volver.
   - **Etapas y costo estimado** (precio de lista, ~6-9 USD por millón):
     (1) inventario y propuesta ~2 M tokens, 12-20 USD, punto de freno;
     (2) los skills nuevos con revisión del Escribano ~3 M, 20-30; (3) la app
     (contrato del parte, expediente con fichas, recibo por id, lección con
     lista cerrada, generador, CI) ~4-6 M, 30-55; (4) `COWORK.md` y encargos
     por id ~1 M, 6-10; (5) verificación ~1,5 M, 10-15. Total ~80-130 USD,
     hasta ~150 con retrabajo. Se recupera con la carga diaria de las rutinas
     (punto 48: los skills son ~105 mil de ~177 mil tokens por subagente).
   - **Queda en pausa**: la sombra del recibo que frena (punto 50, §7.1) se
     retoma dentro de este trabajo, ya con ids. Fuera de la máquina hasta
     medirlas: la espina de sad y la TDE 65.
   - **Etapa 1, hecha (15/12/2026)**: el inventario y la propuesta están en
     `docs/revisiones/reorganizacion_skills_2026-12-15/`. El usuario delegó
     las 36 decisiones del punto de freno en Fable 5.2
     (`DECISIONES_FABLE.md`).
   - **Etapa 2, hecha (15/12/2026)**: los cinco skills nuevos están en
     `.claude/skills/`: teorema-del-echado, diagnostico-tactico,
     efe-clasificador (absorbe efe-dashboard), sad-analysis y veredicto-sad.
     Llevan `disable-model-invocation: true` hasta la etapa 4, así que la
     corrida sigue con los skills de la cuenta. La guardia es
     `backend/test_reglas_skills.py`, en CI. La versión anterior a la
     reorganización es el commit 8f32e59; la línea de base está en
     `LINEA_DE_BASE.md`.
   - **Pendientes que dejó la etapa 2:**
     - **Las diferencias entre el texto y la app (decisión 5)**: cada skill
       las lista con su medición en la sección de diferencias de su
       `HISTORIAL.md`. Se cierran en la etapa 3, cambiando el código o la
       ficha.
     - **El PR de la decisión 36**: los `comoSeArregla` de
       ESPINA-SIGUE-EN-EXTREMO y de `tde.reasignacion.desenlace`, el «a cero»
       de `parte.py`, las copias viejas de COWORK.md y de `encargo-partes.md`
       (las amarillas, COLAPSO con «sigue atacando»). Sale después de medir
       la línea de base.
     - **El tamaño de `reglas.yaml`**: TDE 119 K, DTP 85 K, EFE 101 K y sad
       144 K. Lo que se carga por partido depende de que el expediente filtre
       las fichas que disparan (etapa 3).
     - **Los chequeos propuestos**: los `chequeo` marcados «propuesto» los
       escribieron los agentes y no existen en el recibo.
     - **La regla provisional de veredicto-sad**: `VER-leer-antes` usa las
       fichas que el parte cita y las que disparan sus alertas mientras el
       expediente no traiga la lista.
   - **Etapa 3, hecha en parte (15/12/2026)**:
     - **Qué está en la app.** Cada ficha condicional dice qué la dispara (`dispara`: alerta, campo o condición). `backend/analisis/disparo.py` calcula qué fichas valen en cada partido, con `GET /analisis/cowork/{id}/fichas`, y sella `fichasDisparadas` con el parte. Cada aviso del recibo nombra sus fichas. La lección cita `reglaId` de una lista cerrada, con su `clase`, y se cuenta por ficha (`porReglaId`). Además entraron los campos nuevos del DTP y del TDE (`backend/analisis/sitio_reglas.py`), los chequeos de sad y del EFE (`backend/analisis/recibo_reglas.py`) y la corrección de textos de la decisión 36.
     - **Las condiciones, hechas (15/12/2026).** A las 24 de la semilla se suman `condiciones_tde.py`, `condiciones_dtp.py`, `condiciones_efe.py` y `condiciones_sad.py` (sad y veredicto), cada una con su test de True, False y None. Las de cuota dan None hasta que el 1X2 ciego está sellado. Quedan en None a propósito, porque su ficha no trae el número: `nada_en_juego` (EFE, dónde corta la zona) y `rotacion_por_copa` (sad, `SIN_UMBRAL`).
     - **Lo que bajó la carga** (demo 900600, sin parte): disparaban 476 de 659 fichas (antes 502). El ahorro grande viene de la forma breve de `GET …/fichas` (default; `?detalle=completo` trae ejemplo y chequeo): 142 K caracteres contra 377 K del JSON completo. Las fichas que siguen disparando sin dato son sobre todo las que dependen del parte, del once o de datos que la demo no trae.
     - **«O» con lo desconocido, decidido (usuario, 15/12/2026).** Una ficha cuyos disparadores dan False y None (ninguno True) se manda: un «no» no tapa un «sin dato». Con eso disparan 540 de 659 en la demo y la forma breve pesa 158 K caracteres.
     - **Pendiente: lecturas a revisar del agente de sad** (`margen_apretado` con una mitad, favorito por `unXDos`, `origen_burbuja` medido desde la base, `aparta_del_mercado`/`delta_cuota`/`pronostico_aparta_ciego` sin umbral → casi siempre True).
     - **Pendiente: la gramática del disparo.** Solo tiene «o», y las fichas con «A y B» se disparan de más.
     - **Pendiente: los avisos sin medir.** DC-TRAMPA, con el umbral literal de 1,05, va a sonar en casi todos los partidos: hay que medirlo antes de confiar. VIAS-RENGLON-FALTA y M2-RAMA-ARRIBA-FALTA sonarán hasta que el prompt pida esos campos, y eso entra en la etapa 4.
     - **Pendiente: la pantalla.** Todavía no muestra los campos nuevos (renglones, arriba, quienQuedaAtras, caja, relevo).
     - **Pendiente: decisiones 25 y 5.** B6, D1, E2-E4, A1-A2 y H3 en la app, con sus vectores dorados, y las diferencias texto-app de los HISTORIAL.
   - **Etapa 4, hecha (15/12/2026; usuario: «arranca la etapa 4»)**:
     - **La corrida usa los skills del repo.** Los SKILL.md perdieron `disable-model-invocation`; los encargos (partes, veredicto, rehacer, reventones) los cargan por su nombre sin prefijo y prohíben `anthropic-skills:*` (guardia en `test_reglas_skills`). Las fichas del partido salen de UNA llamada a `GET …/{id}/fichas` (breve); `HISTORIAL.md` no se carga. El veredicto carga además `veredicto-sad`, juzga solo `fichasDisparadas` y la lección cita `reglaId` con su `clase`.
     - **COWORK.md cita por id.** El prompt del batch bajó de ~71 K a ~32 K caracteres (el archivo, de 135 K a 93 K): las copias citan la ficha (las viejas que contradecían, README §4.1, ahora mandan la ficha), el contrato cita los esquemas del openapi, y §7 pide los campos de la etapa 3 (renglones de `viasGol`, `quienQuedaAtras`, `veredictoRamas.arriba`, `vias[].falsador`, `relevoPieza`).
     - **Carga estimada por partido**: prompt ~32 K + cuatro SKILL.md ~30 K + fichas breves ~158 K (demo, con la regla del medio saber) + encargo ~11 K ≈ 230 K, contra ~500 K antes (skills ~420 K + prompt ~72 K + encargo). La cifra real sale de la etapa 5.
     - **Sin ficha (el texto se quedó en COWORK o en el encargo)**: quién pasó una llave (`eliminatoria`); solo códigos de alerta que existen; el −1/−3 con `nivelConAmistosos` con reserva; FAMILIA-RECORD «cuidado con cargar a que siga»; los `momento` de DTP-REHACER salvo `tardio`; la prioridad de entrega; estilo y especialista; dos de rehacer. Candidatas a ficha.
     - **Corregido al juntar**: DTP-M5-rehacer-tardio decía 15 minutos (el código dice 5, `REHACER_DESDE_MIN`); `se_escribe_en` de cinco fichas apuntaba a «prosa»/«NUEVO» con el campo ya existente; COWORK l. ~702 decía que el viaje y la altitud suben F2 a mano (TDE-D21-f2-motor lo prohíbe).
     - **Pendiente**: `posesion.arriba` lo pide DTP-POS-ramas y no está en el openapi; el estudio de reventones no acepta `reglaId`; `encargo-historia.md` sigue con el escribano de la cuenta (no es skill de análisis; resuelto el 01/01/2027, 1631: lo pide por el nombre que lista la sesión). Nada de esto está en producción hasta el merge a `main`, y conviene pasarlo junto (si no, la corrida vería los skills viejos y los nuevos a la vez).
   - **Etapa 5, primera medición (20/12/2026; usuario: «arranca la etapa 5»)**: `docs/revisiones/reorganizacion_skills_2026-12-15/VERIFICACION.md` (+ `.json`), con 112 partes del 15/12 al 20/12, 74 cerrados y 43 % de copa nacional. La muestra no alcanza para decir si mejoró.
     - **Funciona y no empeoró lo medible.** Todos sellan `fichasDisparadas`; 886 lecciones citan 177 fichas (2 `nueva`). El ciego sigue a la misma distancia de la casa (−1,3 pts contra −1,1).
     - **La carga real es ~380 K por partido, no ~230 K.** El GET de fichas sin parte pesa ~306 K (539 fichas). Los tres motivos: 184 fichas por parte sin `dispara`; 82 por campo del parte, que antes del depósito siempre disparan; y 13 condiciones verdaderas en ≥ 95 % de los partidos. `rival_internacional` y `club_peruano` dan None siempre. **Pendiente**: decidir cómo filtrar esos tres grupos.
     - **Sin resolver**: los avisos del recibo con códigos que ya existían suben del 14 % al 31 % (skills o recibo más exigente, no se separa); «regla falló» cae en los cuatro skills (puede ser el instrumento: hace falta clasificar a ciegas una muestra); sad recibe 0,7 lecciones por partido (antes 1,5).
     - **Repetir** con ~300 cerrados sin copa nacional (mediados de enero), con los mismos scripts de `medicion/`.
     - **La carga, atacada (20/12/2026)** (`VERIFICACION.md` §5): índice `aMedioSaber` + `?ids=`, veredicto-sad solo con el partido jugado, `porQue` sin ruido, `veredicto.*` antes del final es «no», el país sale de la liga y 10 de las 61 fichas sin `dispara` lo recibieron. El GET sin parte baja de 298 K a 221 K (−26 %, medido sobre 12 partidos reales); la carga por partido, a ~295 K. **Pendiente del usuario**: el piso son ~370 fichas que aplican siempre; bajar más pide acortar su texto (p. ej. una «regla corta» para la forma breve).

52. **La conclusión del parte** (20/12/2026, usuario: «muchas veces el parte al
   final, como no puede sacar un porcentaje, se acomoda a lo que dice la
   cuota… la cosa no era indicar un porcentaje, sino que el parte nos diga él
   gana o él no gana, o no sé por quién apostar, así en claro… una conclusión
   así fija»). **Hecho**: sad-analysis v5.1, fichas SAD-6G-*;
   `pronostico.conclusion {valor, frase, porque}` con siete valores
   (localConTodo, local, noLocal, noIr, noVisita, visita, visitaConTodo). El
   número del 1X2 queda como estaba (sigue al mercado y sirve a la simulación
   y al ciego). El «¿entrarías?» sigue aparte para no cortarle la serie al
   semáforo; «con todo» con «no entraría» lo avisa el recibo. Se ve en la caja
   del parte, en un chip de Partidos (`lista-partidos`) y en la Simulación: la
   tabla de la conclusión y la serie «Plana por la conclusión» (gana 1 u, con
   todo 2 u, «X no gana» 1 u a la doble oportunidad contraria, no ir nada).
   **Se mide solo desde el 20/12/2026** (usuario: «no lo vamos a hacer desde
   atrás… los skills han cambiado mucho y la narrativa a veces pudo haber
   estado bugueada»): `simulacion.CONCLUSION_DESDE`.
   **Pendiente**: con 30 partidos cerrados con conclusión, mirar si «con todo»
   acierta más que «gana» y si en «no ir» el elegido del número tropieza más
   que donde sí se fue; con 60, decidir. Por acierto, nunca contra la casa.
   Entró a `main` el 20/12 hacia las 08:20 de Lima (`SUBIDA_VERSION`).
   **La reconstruida a ciegas** (20/12, usuario: «quiero que se aplique para
   los partidos desde que usamos el nuevo skill… reconstrúyelas a ciegas y
   muéstralas aparte… tendrían que ser las de hoy también, todas las que no
   fueron analizadas»): `backend/analisis/reconstruida.py`. Los partes
   depositados antes del pitazo desde v5.0 (15/12, `reconstruida.DESDE`) sin
   la conclusión del analista reciben una escrita después leyendo solo
   `GET …/a-ciegas` (sin veredicto, sin objetivo, sin cronología calculada,
   sin documentos de después). Se sella una vez, guarda si el partido ya se
   había jugado, y se ve y se mide APARTE: caja punteada en el parte, tabla
   «La conclusión reconstruida a ciegas» y serie «Plana por la conclusión
   reconstruida». Nunca entra a la tabla del analista. Límite: un parte
   re-depositado entero después del pitazo no deja marca (se filtra por
   `generadoEn`); y el lector es un modelo que puede conocer resultados de
   su entrenamiento solo si el partido es anterior a su corte, que no es el
   caso de diciembre de 2026.

53. **El «¿entrarías?» con el once oficial** (22/12/2026, usuario: «que el SAD
   decida de nuevo… lo más importante es dar un veredicto adecuado y cierto»).
   **Hecha la primera parte**: ENTRAR-SIN-REVISAR en la cola del rehacer y en el
   recibo, paso 4-bis y encargo corto en `modos/rehacer.md`,
   `backend/test_entrar_once.py`. Medido ese día: 77 de 120 partes del 17 al
   22/12 llevaban ONCE-INCIERTO (31 el domingo 20). Un rehacer entero costó
   ~2 USD (Sporting–Estoril); el encargo corto se ESTIMÓ en ~0,6-0,9 USD, sin
   medir. **Pendiente**: (a) medir el costo real del encargo corto en la primera
   semana y cuántas dudas cambian; (b) el aviso al celular con la decisión nueva
   (el usuario lo dejó para después).

54. **Lo aprendido llega al ensayo** (02/01/2027, usuario: «el ensayo debe
   apoyarse en lo que aprende de los skills»). **Hecho y en `main`** desde el 02/01
   hacia las 09:39 de Lima (sad-analysis v5.2):
   `historial` por ficha en `GET …/fichas`, `pronostico.razon` con «qué se
   vería», SAD-6G-razon y SAD-6G-historial. Prueba en 6 partidos:
   `docs/revisiones/prueba_historial_2027-01-02/`: no movió el acierto; el
   historial arrastra a la regla más citada, por eso la instrucción dice que
   sirve para desconfiar y no para elegir. **Hecho también, en la
   misma rama** (usuario, 02/01: «tenemos que arreglar eso… nunca hemos
   mejorado, solamente hemos cazado los errores»): el veredicto dice si la
   `razon` se cumplió (VER-razon) y el historial lo cuenta aparte
   (`comoRazon`), sembrado con los 30 partidos del estudio; dos jueces
   coincidieron en 29 de 30 (`…/prueba_historial_2027-01-02/`, §«El
   veredicto»). **Pendiente**: (a) con 30
   razones nuevas juzgadas, mirar qué fichas se ven en la cancha y si acertar
   va con eso (en los 30 del estudio: 4 de 6 cuando se vio, 6 de 14 en parte, 3
   de 7 cuando no; son pocos); con 60, decidir si las que nunca se cumplen dejan de poder sostener
   una conclusión; (b) los candidatos 2 a 5 del estudio del 01/01.
55. **Lecciones del 09/12 al 02/01** (02/01/2027, usuario: «Lee lecciones,
   tope $14» y «Publica y programa»). `docs/revisiones/estudio_lecciones_2027-01-02/`.
   **Hecho, en `main`**: con la burbuja del elegido en riesgo alto y leída
   «sigue», la conclusión llega hasta «el rival no gana» (36 partidos: ganó 12);
   en copa nacional el once alternativo va en los dos lados; y tres avisos del
   recibo, EMPATE-LE-SIRVE, LINEA-NUEVA-DE-GATILLO y GOLEADOR-SIN-DECLARAR (este
   también en `GET …/rehacer`). **No aprobados**: los avisos de la racha como
   táctica y de qué pasa con diez. **Pendiente**: con 30 partidos nuevos del
   elegido en riesgo alto, mirar si «el rival no gana» acertó.

## Siguientes pasos (en orden)

1. **Desplegar**: Railway (backend + volumen + ingesta programada) y Vercel
   (frontend) — guía paso a paso en `docs/DESPLIEGUE.md`.
2. **Familias nuevas de burbujas** — spec completa en `docs/ROADMAP_BURBUJAS.md`:
   `k_dc`, márgenes (±1/2/3+ goles) y k_cuota_* sobre cuotas prepartido (1X2 y
   doble oportunidad, con su regla de huecos) hechos, y `favorito`/`tapado`
   (24/09, derivados al leer en `/constantes-cuota` con el nivel del rival;
   botón «Favorito» en `ControlesCuotas`). La familia está completa.
3. **xG/posesión desde estadísticas por partido**: HECHO (24/09).
   `/equipos/{id}/stats` promedia xG (a favor y en contra), posesión, tiros a
   puerta y córners de `fixture_stats` (`ficha_tactica.promedios_avanzados`,
   últimos 10 terminados con ficha) y cada promedio viaja con su muestra en
   `avanzadas.n`: la ingesta de fichas solo cubre los últimos partidos de
   equipos con un NS próximo, y un null de la API es «sin dato», no cero. Se
   ve en Estadísticas (comparativa) y en Equipo (Temporada). El gap §5 NO
   los usa: la matemática del motor no se tocó.
4. **Historial de cuotas por fixture**: HECHO (fases 1-3 de
   `docs/EXTRACCION_TIEMPO_REAL.md`). `odds_history` con 3 fotos al día +
   refresco de las últimas 6 h (`SAD_REFRESCO_MIN`) y `odds_live` en juego;
   `GET /cuotas/{id}/historial` dibuja la curva real en Cuotas (apertura →
   pitazo, y el tramo en vivo con su escala), solo con ≥ 2 capturas por
   selección: con menos, la pantalla lo dice y muestra la cuota actual a
   secas. Retención: `SAD_ODDS_HISTORY_DIAS` (90) y `odds_live` por fixture.
   Qué ligas dan cuotas en vivo (fase 3, decisión 1): `diag_vivo
   --cobertura` lo mide contra los partidos jugados. **24/09** (21 días, 30
   ligas): ninguna en cero; Liga MX en 4 % (1 de 25, 46 rondas vacías
   seguidas) es la única sospechosa; el resto entre 40 y 100 %.
5. **DTP** (Diagnóstico Táctico de Partido) — diseño en
   `docs/efe-dtp/DTP_DISENO.md`. **Fases A y B hechas**: ficha de partido
   (alineaciones con `grid`→carriles, eventos con asistente y stats en
   `/fixtures/{id}/ficha.tactica`) y motor (`POST /analisis/dtp` por equipo
   foco, cadena rodante en `cadena_dtp`, `GET /equipos/{id}/cadena`). Queda la
   fase C **también hecha**: pizarra en la sección Análisis (toggle de equipo
   foco) y cadena en la página de Equipo. **Grid medido (24/09)**: 63 % de
   los onces trae el grid completo (carriles reales); sin grid —Primera
   Nacional de Argentina, Liga de Expansión MX, Segunda de Perú, las Primera
   B, Copa del Rey— el XI viaja con `sinCarriles`: la posición da la línea,
   no el lado, y M2 va por línea o con fuente externa citada. xG en el 48 %
   de las fichas con stats.
6. **Bucle de aprendizaje** — `docs/APRENDIZAJE.md`. **Fase B hecha**: el
   veredicto a las 12 h (`POST /analisis/cowork/{id}/veredicto`,
   `backend/analisis/veredicto.py`). Lo objetivo lo calcula el backend
   —marcador, acierto del 1X2, Brier de tres resultados, si cayó gol en la
   ventana del TDE, los goles con su minuto, y el **reventón** de cada lado:
   la burbuja declarada antes del partido (vista «al día del partido») y si
   ese partido la reventó, como observación sin acierto ni fallo— y se
   RECALCULA al leer; Cowork
   solo escribe el juicio y, sobre todo, la POBLACIÓN del caso (`ciega` /
   `por_resultado` / `post_resultado`), que no se puede deducir y que decide
   si acredita. Solo `ciega` + `PRE` acredita: los contaminados fijan rúbrica
   pero NO acreditan, y ninguna métrica puede mezclarlos. Sin pronóstico
   previo la cadena no recibe veredicto, y re-depositar el parte no pisa el
   pronóstico declarado ni borra el veredicto escrito. **Fase C hecha**: las
   lecciones acumuladas por skill (`backend/analisis/lecciones.py`,
   `GET /analisis/cowork/lecciones`, sección **Aprendizaje**). El CONTENIDO de
   cada lección se DERIVA del veredicto al leer —no hay copia que se quede
   vieja cuando alguien corrige un caso—; aparte solo se guarda el ESTADO
   (`leccion_estado`), que es lo que corta el bucle infinito. Marcar `aplicada`
   EXIGE la versión del skill donde entró; cada lección viaja con
   `puedeMoverNumeros` (solo `ciega`+`PRE` sostiene un cambio de peso, el resto
   fija rúbrica); el sesgo de atribución se declara antes de los conteos; la
   tasa de reventón por nivel de riesgo se compara con la del backtest
   (`acreditables.reventon`, `TASA_BACKTEST` en `burbuja.py`, solo con n ≥ 10
   por nivel) y un nivel fuera del rango ABRE la revisión de los puntos sin
   moverlos (`docs/REVENTON.md` §11); **¿el 1X2 respetó la burbuja?** —por
   lado, `pronosticoVsRacha` (aFavor · enContra · neutro: si el 1X2 declarado
   apostó a que la racha sigue o se corta) y `respetoRiesgo` (SOLO con riesgo
   alto/muy alto; `null` es «no aplica», nunca un fallo), calculados en
   `veredicto.pronostico_vs_racha`; las lecciones cruzan cada grupo con su
   1X2 y su Brier (`acreditables.reventon.respetoRiesgo`): un Brier peor en
   «a favor» es la evidencia de que el riesgo vale para el pronóstico—; y
   mover estados NO está abierto al token de Cowork: el agente lee sus
   lecciones, declarar aplicada la suya es del usuario. **Cuarentena y
   cohortes** (C-bis, hechas): la cuarentena es POR CRITERIO y NUNCA POR
   RESULTADO (motivo obligatorio, `veredictoAlPoner` como evidencia, token
   maestro), saca el caso de toda métrica; la cohorte se sella AL DEPOSITAR
   (`parte.COHORTE`, lo anterior es `rodaje`), un re-depósito no la cambia,
   y las métricas se leen por cohorte (`?cohorte=vigente`, la vista por
   defecto). El reventón por nivel se compara con el backtest por INTERVALO
   (Wilson 95 %), no por el punto. **Fase D hecha**: el dossier
   (`lecciones.revision`, `GET /analisis/cowork/revision/{skill}`, botón «Ver
   dossier»): lecciones abiertas por regla, acreditables vs. solo rúbrica,
   métricas ciegas del skill contra su listón, versión vigente del snapshot y
   una lectura calculada de lo que la revisión puede concluir; `POST …/abrir`
   (maestro) las pasa a `en_revision`. **Fase A hecha**: los antecedentes
   (`backend/analisis/antecedentes.py`, `GET /analisis/cowork/antecedentes/{id}`):
   por equipo, lo dicho en partidos ANTERIORES y cómo salió, acierto a ciegas
   y lecciones abiertas; Cowork los lee antes de investigar y el caso nuevo
   sigue siendo ciego. La app nunca mueve un peso de un skill por su cuenta.
   Snapshot de los skills en `docs/skills/`.
7. Fase nube completa cuando toque: `docs/SERVICIOS_EXTERNOS.md` (Postgres).
