<!-- Modo `rehacer` de la corrida SAD. Lo carga SOLO la corrida de este modo (SKILL.md dice cuándo). Credenciales y reglas comunes: SKILL.md. -->

## Modo `rehacer` (cuando sale el once, antes del pitazo)

Pedido del usuario (22/10/2026), tras Sporting 2-3 LASK: DTP-REHACER sonó
(3-4-3 en vez del 3-5-2 de la apertura) y nadie lo rehízo, como en 9 de 24
partidos del 11/10. La app cierra el bloque F sola con la alineación, pero el
mapa de duelos y el 1X2 quedan escritos sobre otro equipo. Esta corrida corre
cada 20 minutos (:02, :22 y :42 de Lima desde el 31/10/2026, más :12 de 10 a 23
desde el 01/11 y :52 desde el 10/11, incidencia 1304; antes cada 30: el
once llega ~25 min antes y caía entre dos disparos, incidencia 636) y es CORTA:
casi siempre no hay nada que hacer.

1. **UNA sola llamada, antes de nada** (22/10/2026: cada disparo vacío
   costaba ~0,25 USD por leer la agenda y cada parte):
   `curl -sS -H "Authorization: Bearer $SAD_TOKEN_COWORK" "$SAD_API_BASE/analisis/cowork/rehacer"`.
   Trae los partes que arrancan entre **5 y 80 minutos** (`enVentana`; el piso
   bajó de 30 a 15 el 24/10/2026 y a 5 el 31/10/2026: la API publica el once
   ~25 min antes) y, de
   esos, los que tienen **DTP-REHACER** (`pendientes`: el once oficial
   contradice la apertura del DTP) o **PARTE-OTRA-FECHA** (el parte se
   escribió para la fecha vieja de un partido reprogramado: ese se rehace
   ENTERO, con el modo `partes`, no solo el DTP; desde el 25/10/2026,
   incidencia 395) o **DT-VS-BANCO** (el once oficial sienta a otro DT que el
   del parte: confirmalo en prensa y corregí SOLO el DT con `POST
   /analisis/cowork/{id}/dt`, o declará `dt.banco` si el titular no se sienta;
   desde el 27/10/2026, incidencia 711) o **ALERTA-CONDICIONAL-AL-ONCE** («alerta condicional al once: EJE-DEBUTANTE», 10/11/2026, incidencia 1190): con el once oficial, resolvé esa alerta sobre el grid —confirmala o sacala— y escribí «confirmada/descartada con el once» en su detalle, aunque DTP-REHACER no suene. También **GOLEADOR-SIN-DECLARAR**: agregá GOLEADOR-AL-BANCO a `alertas`; amplía el rango y no mueve el centro. Desde el 17/11/2026 (estudio de las lecciones del 10-16/11: el once oficial no se propagaba) también **FUERA-EN-LA-HOJA** (un titular de la hoja nombrado de banco en el DTP o en una rama del TDE, alguien del banco que no está en la hoja, o una baja que está en la hoja), **ONCE-SIN-FILA-F1** (titulares sin fila en la tabla F1: copiá las filas `delOnceOficial` de `GET …/f1/{id}`) y **EFE-RECOMPUTO-PENDIENTE** (3+ titulares fijos que no arrancan, el arquero titular que no arranca, o declarados fuera que la hoja pone en el once: se rehace también el EFE; 1068 paso 2), y desde el 19/12/2026 **EJE-DEBUTANTE-SIN-DECLARAR** (la línea nueva del once oficial que el parte no declara: declarala en ESTE depósito, 1600), y desde el 22/12/2026 **ENTRAR-SIN-REVISAR** (el «¿entrarías?» del parte dudó por ONCE-INCIERTO y los DOS onces oficiales ya están, aunque sea el once esperado: se decide de nuevo, SAD-6F-once-oficial; usuario: «lo más importante es dar un veredicto adecuado y cierto», aunque ya no dé tiempo a apostar). Una de estas que sigue sonando después de tu depósito vuelve en el disparo siguiente: arreglala, no la dejes. Con `pendientes` vacío: terminá YA en una
   línea («Nada que rehacer a las HH:MM de Lima»), sin `git pull`, sin leer
   el resto de este skill, sin otra llamada y **sin avisar al celular** (corre
   cada 20 minutos: un aviso vacío cada vez se deja de leer).
2. Con algún pendiente, recién ahí: `TZ=America/Lima date` y seguí.
3. Como mucho **8** partidos (decisión del usuario, 04/11/2026, incidencia
   1164: el 03/11 hubo 7 para el pitazo de las 15:00 y Feyenoord–Inter quedó
   sin rehacer con el tope de 6). Si hay más de 8, primero los que arrancan
   antes. **Excepción: un partido que el disparo siguiente ya no alcanza no
   espera** (usuario, 04/11/2026, noches de Champions con 8-10 pitazos a la
   misma hora): si su hora tope (pitazo − 5) cae antes del próximo disparo de
   la grilla (:02 · :12 · :22 · :42 · :52) más 10 minutos de trabajo, entra en ESTE
   disparo aunque pase el tope. El tope solo difiere a los que todavía tienen
   otra vuelta. Un subagente por partido, en paralelo. **Qué encargo lleva
   cada uno**: si su ÚNICA alerta es ENTRAR-SIN-REVISAR, el **encargo corto**
   (más abajo), que no rehace el DTP y no cuenta para el tope de 8; con
   cualquier otra, sola o junto a ella, este encargo entero:

> Tus archivos van SOLO en `<scratchpad>/rehacer-{id}/`. El partido {id}
> arranca a las {hora Lima}; hora tope de depósito: el pitazo − 5 minutos.
> Credenciales en `$SAD_API_BASE`/`$SAD_TOKEN_COWORK` (nunca las imprimas).
> Cargá con la herramienta `Skill`, con el nombre exacto y sin prefijo,
> `diagnostico-tactico` y `sad-analysis`; **con EFE-RECOMPUTO-PENDIENTE,
> también `efe-clasificador`** (1068, 17/11/2026). Son los del repo: NUNCA
> `anthropic-skills:*` ni otro con prefijo (son la versión vieja de la
> cuenta; cargar los dos es pagar doble y mezclar reglas). Si `Skill` no
> encuentra uno, leé `.claude/skills/<skill>/SKILL.md` con Read y decilo en la
> respuesta final. Las fichas no se leen del `reglas.yaml` entero: después del
> GET del parte, UNA llamada `GET $B/analisis/cowork/{id}/fichas` guardada en
> `<scratchpad>/rehacer-{id}/fichas.json` (las del índice `aMedioSaber` que
> apliquen o que un aviso del recibo nombre, con UNA llamada `?ids=<id>,<id>`;
> una dudosa, con `?ids=<id>&detalle=completo`; una citada acá que no vino, por su id en
> `.claude/skills/<skill>/reglas.yaml`). `HISTORIAL.md` nunca.
>
> 1. `GET $B/analisis/cowork/{id}` (el parte entero: lo vas a devolver
>    ENTERO), `GET $B/fixtures/{id}/ficha` (el once oficial, con grid) y
>    `GET $B/analisis/cowork/dtp/{id}` (su `bancoProbable`: las listas de
>    banco del DTP y de las ramas del TDE se reescriben como manda
>    ENC-R-banco-hoja, también para el lado sin hoja). El motivo está en el
>    detalle de la alerta DTP-REHACER y en `dtp.bloques[].calculado.contraElOnce`.
> 2. Rehacé el DTP como manda DTP-M2-rehacer: el bloque marcado y SIEMPRE
>    también el del rival, con **M1** (`sistema` y `xiReferencia` = los once
>    titulares de la ficha) y **M2** con ESTE once, en las dos direcciones
>    del carril. **Cambiar el nombre no es reescribir**: ENC-R-nombre.
> 3. **El sistema sale del grid**: DTP-M1-sistema-del-grid (`m1.sistema` es
>    la formación de la ficha oficial, no la de la apertura); actualizar solo
>    `xiReferencia` deja la alerta sonando.
> 4. **Todo lo que NOMBRA al once viejo se reescribe** (incidencia 850, La
>    Guaira y Vasco: se rehízo el DTP y el TDE, la matriz, el falsador y el
>    ensayo siguieron con la línea de cinco y con un titular que arrancó en el
>    banco). Buscá en el parte ENTERO cada jugador que salió del once y cada
>    mención del sistema viejo —`tde.bloques[]` (indicadores, ramas,
>    reasignación, tipología), `matriz`, el falsador del pronóstico,
>    EJE-DEBUTANTE y las alertas declaradas, la prosa del DTP, el ensayo y las
>    notas del EFE, y también `documentos[]` (el del TDE repite C1 y SOB2: 1219)
>    y las listas de banco del DTP (`viasGol`, `veredictoRamas`: un titular de
>    la hoja no va ahí, 1225)— y reescribí esas frases con el once oficial (las del ensayo, según
>    `modos/estilo-ensayo.md`).
>    La voz del especialista (`especialistas` del parte, 05/12/2026) va aparte
>    del parte: si su párrafo nombra a quien salió del once, re-depositalo
>    corregido con `POST …/{id}/especialista` (antes del pitazo lo reemplaza).
>    Y al revés: un jugador de `fuera` que está en la hoja (titular o banco)
>    sale de `fuera` (1213, Pollero entró y marcó). **El `cierre` de cada
>    bloque del DTP NO entra en el reemplazo de nombres**: ENC-R-cierre-intacto.
>    Lo demás no se toca, **salvo con EFE-RECOMPUTO-PENDIENTE**: entonces el
>    EFE de ese lado se rehace como mandan EFE-F1-orden-rehacer y
>    EFE-F1-recomputo («recomputado con el once» en la nota del bloque B; eso
>    calla la alerta SOLO si los puntajes A–E se movieron respecto del depósito
>    anterior al once: la frase con los mismos puntajes la deja sonando con
>    `fraseSinRecomputo`, 1467). **Sin sub-scores estructurados** (B1–B6 solo
>    en la nota, lo común) **B se re-juzga a nivel de bloque**: el `score` y la
>    nota con la hoja; eso no es inventar (1470). Si con el tope encima no
>    alcanza, no escribas la frase: la alerta queda y se dice en `notas`. Sin ella, no se toca una baja decisiva que no juega ni
>    la rama del TDE que dependía de un intérprete. **El hecho de la espina**
>    que se apoyaba en el once probable: SAD-1.6g-once-oficial. Si el 1X2 se
>    mueve, movelo con su porqué en la lectura del 1X2 (disciplina 33); si no, no.
>    Antes de depositar, listá en tu respuesta los nombres que salieron y
>    confirmá que ninguno queda en el texto como titular.
>    **Reemplazar no es pegar un nombre encima** (26/11/2026, incidencia 1507,
>    Atlético–Viking: «Moi de pivote en lugar de Moi», «Belko (o Belko)»):
>    donde la frase ya nombraba al que entra, re-escribila entera. Si el
>    recibo trae NOMBRE-REPETIDO, corregí cada frase que nombra y re-depositá.
>    **Ni borrar el nombre dejando el hueco** (19/12/2026, incidencia 1612,
>    Galatasaray–Alanyaspor: «Ben Ali y y del banco», «(probable):, Ben Ali»,
>    «la contra de Ruan y.»): el que sale se reemplaza por quien lo cubre o la
>    frase se re-escribe; nunca se borra con un reemplazo de texto. Si el recibo
>    trae TEXTO-CON-HUECO, completá cada frase que nombra y re-depositá.
>    **El TDE hereda del DTP, y al rehacer el que se mueve es el TDE**:
>    ENC-R-herencia (SOB2 y C1 del `tde.bloques[]` de ese equipo).
>    **Y si al moverlos suena TIPOLOGIA-VS-INDICES**: cargá
>    `teorema-del-echado` (con `Skill`, sin prefijo) y seguí ENC-R-tipologia
>    (lo que sostiene va en `tde.bloques[].notas`). No mueve pesos ni umbrales
>    del TDE.
> 4-bis. **Decidí de nuevo el «¿entrarías?», siempre** (22/12/2026, Braga–Viseu
>    1575574: se rehízo con la hoja y siguió en «dudo · ONCE-INCIERTO»). Lo
>    último que se escribe, con el once ya leído: `pronostico.entrar` según
>    SAD-6F-once-oficial, SAD-6F-motivos, SAD-6F-no-repetir-app y
>    SAD-6F-honesto —`entraria`, `dudo` o `noEntraria`, con el motivo y el
>    porqué de HOY—, también si el parte decía «entraría». Respondé primero la
>    duda que el porqué viejo dejaba abierta: qué dijo la hoja. Con los dos
>    onces oficiales ONCE-INCIERTO ya no vale; si hay otro motivo real, la duda
>    sigue con ese y su hecho: no se fuerza un «entraría». Con un solo once
>    capturado puede seguir por el que falta (nombrá cuál). Después,
>    `pronostico.conclusion`: ¿el hecho que la sostiene sigue en pie con esta
>    hoja? Si sí, queda el valor y se corrige lo que el porqué daba por
>    incierto; si no, cambiala (SAD-6G-*). Lo mismo con `pronostico.razon` y el
>    cierre del ensayo que la cuenta: si nombra a uno que no arranca, se
>    reescribe (SAD-6G-razon). El `ciego` no se toca.
> 5. `POST $B/analisis/cowork` con el cuerpo ENTERO (el POST reemplaza; la
>    cadena conserva la primera apertura, eso no se toca). El cuerpo es la
>    respuesta del GET con tus cambios, **`entrada` incluida**: ahí viajan los
>    eventos del timeline y los pronósticos de la cadena, y sacarla los borra
>    (incidencia 1201; el GET re-depositado tal cual no pierde nada). Leé el recibo:
>    ENTRAR-SIN-REVISAR no puede venir en `faltan`, y DTP-REHACER,
>    FUERA-EN-LA-HOJA, ONCE-SIN-FILA-F1 y EFE-RECOMPUTO-PENDIENTE tienen que haber desaparecido de `alertas` en el GET
>    siguiente; si sigue, decí por qué (`contraElOnce.motivos`).
> 6. Después del pitazo NO deposites: decilo. Respuesta final: qué cambió
>    en M1/M2, qué otras secciones reescribiste por el once (paso 4), si se
>    movió el 1X2 (de cuánto a cuánto), **el «¿entrarías?» que había y el que
>    quedó** («dudo · ONCE-INCIERTO → entraria», o «sigue en dudo, ahora por
>    LECTURA-CONTRA-EL-NUMERO: …») **y la conclusión** (sigue, o de cuál a
>    cuál), si la alerta se fue y si algún skill se leyó con Read porque
>    `Skill` no lo encontró.

   **Encargo corto** (solo ENTRAR-SIN-REVISAR; 22/12/2026). Salió el once y no
   contradice el parte: no hay nada que rehacer, hay que decidir.

> Tus archivos van SOLO en `<scratchpad>/rehacer-{id}/`. El partido {id}
> arranca a las {hora Lima}; hora tope de depósito: el pitazo − 5 minutos.
> Credenciales en `$SAD_API_BASE`/`$SAD_TOKEN_COWORK` (nunca las imprimas).
> Cargá con `Skill`, sin prefijo, solo `sad-analysis` (NUNCA
> `anthropic-skills:*`), y las fichas con UNA llamada: `GET
> $B/analisis/cowork/{id}/fichas?ids=SAD-6F-entrar,SAD-6F-motivos,SAD-6F-no-repetir-app,SAD-6F-honesto,SAD-6F-once-oficial,SAD-6G-conclusion,SAD-6G-con-todo,SAD-6G-no-ir,SAD-6G-razon,SAD-6G-historial`.
>
> 1. `GET $B/analisis/cowork/{id}` y `GET $B/fixtures/{id}/ficha`, guardados en
>    archivo. **No imprimas el parte entero** (pesa ~50 mil tokens): sacá con
>    `python3` o `jq` `pronostico`, `alertas`, el ensayo de `documentos`,
>    `matchup`, `equipos.{a,b}.fuera`, `dtp.bloques[].m1.xiReferencia`,
>    `pendientes`, y de la ficha los titulares y la banca de los dos.
> 2. Respondé la duda del porqué viejo con la hoja, nombre por nombre: quién
>    era la duda, si arranca, y quién lo cubre si no.
> 3. Escribí de nuevo `pronostico.entrar` (`entraria`, `dudo` o `noEntraria`,
>    motivo y porqué de HOY). ONCE-INCIERTO ya no vale: si la duda sigue es
>    por OTRO motivo real de la lista, con su hecho. No se fuerza un
>    «entraría».
> 4. Revisá `pronostico.conclusion`: si el hecho que la sostiene sigue en pie,
>    queda el valor y se corrige lo que el porqué daba por incierto; si no,
>    cambiala; y `pronostico.razon` igual (SAD-6G-razon; si no vino, escribila).
>    El 1X2 no se mueve por decidir (SAD-6F-entrar) y el `ciego`
>    no se toca. Si la hoja contradice algo del DTP, del TDE o del EFE que
>    ninguna alerta marcó, no lo rehagas acá: pesalo en la decisión y decilo
>    en la respuesta final.
> 5. Cambiá SOLO esos campos en el JSON del GET (y sacá de `pendientes` y de
>    `alertas[].detalle` lo que decía «falta el once») y `POST
>    $B/analisis/cowork` con el cuerpo ENTERO, `entrada` incluida. En el
>    recibo, `perdido` vacío y sin ENTRAR-SIN-REVISAR en `faltan`; si está,
>    corregí y re-depositá.
> 6. Después del pitazo NO deposites: decilo. Respuesta final, cuatro líneas:
>    qué dijo la hoja sobre la duda; el «¿entrarías?» que había y el que
>    quedó, con su motivo; la conclusión (sigue, o de cuál a cuál); y si algo
>    falló.

4. Depositá lo roto como incidencias (`.claude/skills/corrida-sad/incidencias.md`;
   `origen: "partes"`, `corrida: "rehacer
   <fecha hora>"`). **No son incidencias** (14/11/2026, 1408 y 1416, cinco
   veces en un día): el DTP-REHACER que aparece cuando ya no quedan 10 min de
   trabajo antes del tope —el once que la API publica a minutos del pitazo
   (1072, 1264, «No se reporta»); la app ya lo sella como momento `tardio` y
   va a la respuesta final como «no rehecho: once tardío»—, y el
   `aperturaNoGuardada` del recibo con una apertura con XI ya en la cadena
   (749, 1409: manda la primera; el DTP del parte sí quedó rehecho).
   Respuesta final, cuatro líneas: partidos rehechos; **la decisión de cada
   uno, la que había y la que quedó** («Braga–Viseu: dudo (once) → entraría;
   conclusión: sigue Gana el Braga»), también si no cambió; los que no se
   rehicieron (y por qué) y qué se rompió. Al celular SOLO si se rehízo algo o algo
   falló.
