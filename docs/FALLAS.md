# Clases de falla — qué nos falló, por qué, y qué lo impide ahora

> Creado el 30/10/2026 (pedido del usuario: «un escaneo preventivo sobre nuestro
> código o en general todo lo que falla, para en el futuro no fallar»). Es el
> catálogo que mantiene el mantenimiento: cada grupo de código que arregla dice
> a qué clase pertenece y, si la clase es nueva, la suma acá **con su guardia**.
> `backend/test_arquitectura.py` exige que cada clase tenga una.

## De dónde sale

859 incidencias del 18 al 30/10/2026:
- **Por estado:** 314 resueltas con código; 279 datos de la API; 106 eran por diseño; 83 descartadas; el resto abiertas o esperando decisión.
- **Por área, las que más se repiten:** ficha 129, F1 128, DT 121, DTP 107, TDE 84 y once 44. Casi la mitad es **identidad**: quién es quién, jugador o DT.
- **Ritmo:** entraban 110-135 por día en las primeras jornadas y 43-58 en las últimas.

El patrón que se repite no es «el código está mal escrito». Es otra cosa:
1. **Reparamos casos, no clases.** La misma regla vivía en varios módulos, se parchaba uno y el error volvía por el otro.
2. **Construimos lo básico recién cuando alguien tropezaba.** Las suspensiones, quién pasó una llave o el once de las copas solo se construyeron después de que un parte se equivocó.

Las guardias de abajo atacan esas dos causas:
- **Para el código**, el test de arquitectura en CI.
- **Para los datos**, el escaneo preventivo (`GET /analisis/cowork/escaneo`).
- **Para los partes**, las alertas calculadas.

Tres lugares donde vive una guardia:
- `backend/test_arquitectura.py` → reglas que se verifican **leyendo el código**. Fallan en CI.
- `backend/analisis/escaneo.py` (`CHEQUEOS`) → reglas que se verifican **mirando los datos** de la agenda. Las corre el mantenimiento y abre una incidencia por chequeo.
- Alertas calculadas del parte (`parte._ALERTAS_CALCULADAS`) → reglas que se verifican **sobre un parte**. Suenan en el recibo y en la tira.

---

### 1. Identidad: quién es quién (jugador y DT)

- **Síntoma:** un jugador sale dos veces en la tabla F1, una baja que jugó, un DT «equivocado» que era el mismo, un titular que no casa con la referencia.
- **Casos:**
  - Jugador: 381 (Wesley Natã), 423 (S. Córdoba), 449 (Emmanuel/Emanuel), 582, 673 (Bisanz), 724 (11 veces), 741 y 839 (J. Peña y Y. Guzmán, registros superpuestos), 855 (Danilo), 856 (Berríos).
  - DT: Hoeneß/Hoeneb y Bazalar/Balazar.
- **Causa:** cinco módulos con cuatro versiones de «una letra» y dos formas de quitar tildes.
- **Guardia:**
  - **La dependencia de la ficha cuenta a la persona, no al id (1243):** `jugadores.dependencia_fundida` suma la participación de los ids que la tabla F1 de la base junta (`f1_base.ids_equivalentes_tabla`) y rehace el HHI.
  - **El id que la API no mandó se resuelve en un lugar (1238):** `ficha_tactica.ids_de_la_hoja` lo usan la ficha y `parte.xi_de_ficha`: Espíndola 606836 salía resuelto en la ficha y sin id en `xi.ids`.
  - **La alerta y la tabla cuentan a la misma persona (1233):** `f1_base.faltantes` mira los ids que la tabla F1 de la base fundió en una fila (`idsAlternos`): F1-DECISIVO-FUERA no suena por «J. Rojas» 546779 cuando el parte cargó la fila «H. Rojas» 65974 que lo lleva.
  - **Regla única:** `backend/identidad.py`, con sus casos reales en `test_identidad.py`.
  - **Test de arquitectura (regla 1):** ninguna comparación de letras fuera de ese archivo, y ningún módulo que quite tildes a un nombre por su cuenta (811: el NFKD suelto tiraba la «ð»).
  - Los apodos conocidos del DT van en `identidad.APODOS_DT`, lista cerrada con su caso (951, «Pacheta»; 1397, «Koldo»; 1510, «Guila Bossle»).
  - **Dos pilas enteras distintas son dos DT** aunque compartan apellido (`identidad.pilas_distintas_dt`, 1096: «Héctor Ignacio Rodríguez Peña» no es el interino «Andrés Rodríguez»); la inicial no cuenta como pila y una contenida en la otra es la misma.
  - **La partícula pegada es el mismo apellido** (`identidad.PARTICULAS_DT`, 1530: «R. Demil» de la hoja es «Rik De Mil» de /coachs; el TDE leía un DT nuevo). Se pega solo si el otro nombre escribe esa forma junta.
  - **Escaneo:** chequeo `jugador-duplicado`.
  - Un id que aparece en dos clubes con menos de 3 días entre hojas es un id chocado, no un traspaso (`f1_base.OTRO_EQUIPO_GAP_DIAS`, 961).
  - Al depositar, la fila F1 cuyo nombre no es el de su `jugadorId` en la base se avisa en `faltan` (`parte.nombres_vs_id`, 938): el id manda en el IP, el nombre en la pantalla.
  - El mismo jugador con otro id entre dos hojas: `identidad.ids_equivalentes`, que usan `cambiosXi` y las parejas nuevas del DTP (899).
  - El ejecutor de penales con otro id que el plantel de hoy: se cruza por nombre con `identidad.mismo_jugador` y UN solo candidato (`dtp_cowork._nombres_plantel`, 1528: «M. Cvetkovic» 544636 en los eventos, 398190 en la plantilla).
  - **El duelo del M2 que nombra a uno fuera de la hoja** (1537, NEC–Twente: «Willumsson y Storm», y Storm no estaba ni de titular ni de suplente): `dtp_cowork.rehacer` busca en los duelos por carril los nombres del plantel de los dos equipos (`plantel` del once oficial) que la hoja completa no trae, y pide rehacer como con una pieza (690). Test en `test_cowork.py`.
  - **El diminutivo** es una lista cerrada en `identidad.HIPOCORISTICOS` («Fran»/«Francisco», «Rafa»/«Rafael», 937), nunca «el prefijo»: «Joselu» y «José» pueden ser dos personas.
  - **La sombra de la API** (0 partidos con minutos y ninguna hoja) se funde con su gemelo en `f1_base.deduplicar` (904). **Los ids que se alternan** también: nunca juntos en una hoja y 6+ hojas entre los dos con este equipo (Juan Francisco Bisanz figuró como 304371, 406291 y 304389, nunca dos a la vez); un arquero y uno de campo nunca se funden así.
  - **Lo que los datos no alcanzan a decidir** se marca y se protege, no se adivina: dos filas del mismo nombre que nunca compartieron hoja llevan `posibleMismoQue` y el bloque F no cuenta a una de baja si la otra jugó (932, Pratto). Dos ids que compartieron una hoja son dos personas, y el escaneo ya no las reporta (887, los dos «T. Palacios»).
  - **El homónimo exacto es otra persona** (1448, 19/11/2026, Peñarol–Cerro Largo: «A. Hernández» en las dos hojas, ids 844 y 406656): `identidad.mencion_compartida` ya no se saltea un nombre IDÉNTICO en `otros` (quien llama nunca se pone a sí mismo), así que «banco: A. Hernández» de Peñarol queda sin dueño y FUERA-EN-LA-HOJA no le cobra la mención al titular de Cerro Largo. Guardia en `test_identidad.py` y `test_cowork.py`.
  - **Con los dos ids, el id manda** (1455, 20/11/2026, Cerro–Nacional: «L. Rodríguez» 634053 de baja por el cruzado y el titular «L. Rodríguez» 51343 de la hoja): `identidad.misma_persona(nombre, id, nombre, id)` compara ids cuando los traen los dos lados y el nombre solo cuando falta uno. La usan FUERA-EN-LA-HOJA (`fuera` contra la hoja y el plantel ausente de la hoja) y el conteo de `perdido` contra la hoja. Guardia en `test_identidad.py` y `test_cowork.py`.
  - **La hoja con el id de uno y el nombre de otro** (1330, aprobada el 10/11/2026: Pasto, 305596 Paraszhidisz escrito «P. Preciado», que es el 527180): si el nombre de la hoja casa con UN solo otro jugador de la plantilla y no con el dueño del id (`identidad.id_cruzado`), los onces recientes de la tabla F1 le acreditan esa hoja al del nombre y la fila lleva `idCruzado` (`f1_base._cruces`). Y el mismo apellido con los minutos en un solo registro (el otro con partidos y 0 minutos, nunca juntos: «Jose»/«Jesús Sagredo» en Bolívar) se marca `posibleMismoQue`, sin fundir. Guardia en `test_identidad.py` y `test_cowork.py`.
  - **El que se fue:** su última hoja con otro club lo saca de la tabla (`f1_base.juegan_en_otro`, 931). La misma regla vale para todo: el ido no vuelve a la tabla por sus onces recientes (1032) y los penales lo dan fuera del plantel (`enPlantilla: false`, `juegaEn`, 1029).
    - Y al revés: el titular de los últimos onces de ESTE equipo está en el club aunque la plantilla de la API no lo traiga, o lo traiga con otro id (1465, 21/11/2026, Cerro: «E. Rodriguez» 674948, titular 5 de 10, salía «ya no están en el plantel» porque la plantilla trae a 354077). En `dtp_cowork.penales_temporada`, solo `juegaEn` lo da ido. Test en `backend/test_cowork.py`.
  - **Dos titulares con el mismo apellido:** la mención pegada a la inicial de uno no nombra al otro en `contraElOnce` (1027, los dos Mina del Emelec), y dos ids con el mismo nombre visible salen con el nombre largo o el id en el XI y los cambios del DTP (`dtp_cowork.desambiguar`, 1040, los dos «T. Palacios»).
  - **El id manda en el once oficial:** el alias de cada titular y suplente suma los nombres con que ese mismo id figuró en otras hojas y en `jugadores`, y `contraElOnce` (ausentes y piezas del M2) casa con cualquiera (1054: «A. Assis»/«S. Assis», «C. Jaime»/«Leonel Jaime»).
  - **La pila compuesta** (1077): «Nahuel Arias» es «Óscar Nahuel Arias» (`mismo_jugador`), y la hoja «O. Arias» casa con la fila «Nahuel Arias» solo como último recurso (`identidad.pila_compuesta_posible`: fila sin id, apellido único en la tabla y en la hoja). **Dos pilas enteras distintas** en algún nombre conocido de cada id —la plantilla o las hojas— son dos personas y la inicial no las funde (`identidad.pilas_enteras_distintas`, 1107: «Ángel Gonzales» / «D. Gonzáles» = «David Gonzales»); y la copia sin minutos tampoco se funde con un id con el que compartió hoja (1076, 1039).
  - **La prosa que nombra a un jugador** se lee con `identidad.menciona` (la mención pegada a otra inicial no es él: «N. da Silva» no es «K. Silva», 1111; ni el apellido que es la pila de otro: «Felipe Anderson» no es «Matheus Felipe», 1236; y en el cruce de suplentes del DTP, `identidad.solo_como_pila_de_otro`: la pieza «Gabriel Justino» no es «João Gabriel Castro Santos», 1241; y si casa solo por una letra, `identidad.casi_solo_como_pila_de`: «Pedro Porro», titular, no es Pedri, del banco, 1390) y sin lo que viene tras «por / en lugar de / sale» (`dtp_cowork.sin_salientes`, 1094: «entra Mondele por Vanzeir» no cuenta con Vanzeir), también en el aviso de `equipos.fuera`.
  - (11/11/2026, 1385/1386, Amorebieta–Logroñés) la grafía vasca (k/c, gu/g, tx/ch) en `apellido_casi`, la pila I/J (`misma_pila`), el apellido que la API trunca solo con la pila entera y sin patronímicos (`apellido_truncado`), y en una lista de banco del DTP el trozo es un nombre suelto (`menciona(…, nombre_suelto=True)`: «Josep Díaz» no es el titular Ekain Díaz). Tests en `backend/test_identidad.py`.
  - (21/11/2026, 1466, Coventry–Palace) **el apellido con guion es uno solo**: la mitad no nombra al compuesto (`identidad.mitad_de_compuesto` en `mismo_jugador`, y en `menciona` la palabra pegada con guion a otra que no es del jugador): «B. Thomas», titular, no es «B. Thomas-Asante», del banco. El mismo compuesto pegado o con espacio sigue casando (1331), y la raya «–» separa (1347). Tests en `backend/test_identidad.py`.
- **Si vuelve:** el caso nuevo va a `identidad.py` con su test. Nunca un `if` en el módulo donde apareció.

### 2. El DT de la base, viejo o cruzado

- **Síntoma:** el parte se escribe con el entrenador saliente; cuarentenas por DT equivocado.
- **Casos:** deudas 2 y 6 (17 de 22 DT salientes el 16/09; la alineación rancia de Santa Fe–Cali; Pellegrini Ripamonti).
- **Guardia:**
  - **Una inicial que no es de ninguna pila del otro separa** (1428, 15/11/2026, Defensor: la hoja «A. Rodríguez», el interino Andrés, casaba con «Héctor Ignacio Rodríguez Peña» de /coachs y la base registraba a Héctor «desde la alineación» con la llegada del interino): `identidad.pilas_distintas_dt` mira también las iniciales, y con ella `mismo_dt`, `mismo_nombre_dt` y `jugadores.elegir_entrenador`. Tests en `backend/test_identidad.py` y `backend/test_jugadores.py`.
  - **Refresco diario:** `jugadores --dt-agenda`; la alineación vale solo si es de los últimos 3 partidos.
  - **Alertas** `DT-DISCREPANCIA` y `DT-SIN-DT`.
  - **Cuarentena automática** que enseña.
  - **Escaneo:** chequeo `dt-sin-confirmar`.
  - Un país o un equipo no es un DT: se filtra al guardar la hoja (como en /coachs) y al leerla (`jugadores.es_nombre_de_dt`, 1019, «Bolívia»).
  - Un once sin DT en la hoja entre dos entrenadores hace incierto el debut: el cambio de la semana (F1 del TDE sin dato) se afirma solo si el debut más viejo posible cae en la semana (`tde.cambio_dt_reciente`, 1037, Llaneros).
  - Un partido JUGADO sin hoja entre el último once del DT anterior y el primero del actual también hace incierto el debut, y la llegada de ESE DT en la base manda sobre el primer once capturado (`tde._primero_sin_hoja` y `tde._desde_en_base` en `cambio_dt_reciente`, 1439, selecciones: Maldera, Hagi). Test en `backend/test_cowork.py`.
  - Lo que se lee del DT es del DT que está: la formación dominante del calendario cuenta solo los onces de su banco (665), y su «primer banco visto» es la llegada solo si el partido anterior tiene hoja con otro DT; si no, `desdeConfirmar` (750).
  - **Un cambio de forma del nombre en el banco es un cambio de fuente, no una llegada** (`identidad.forma_dt` en `jugadores.dt_de_alineaciones`, 1100/1123: la liga chilena pasó el 10/10 de «Davis Gonzalez» a «W. Ribonetto»): toda la racha del actual en una forma y toda la del anterior en otra → `desde` vacío.
  - **El corte visto en el banco gana a una etapa vieja de /coachs** (`jugadores.elegir_entrenador`, 1128, Famalicão: el interinato de 2024 de Silva daba «asentado ~700 días» con el cambio del 25/10 a la vista); `--dt-agenda` rehace ese registro.
  - Con `dt.banco` `api_errada` declarado con fuente, `DT-VS-BANCO` no suena (1103): su `nombre` es quien se sienta de verdad, no el de la hoja.
- **Si vuelve:** la prensa manda; la base es la alarma, no la verdad.

### 3. El once que llega tarde, y el rehacer que no alcanza

- **Síntoma:** `DTP-REHACER` sin rehacer, el once de una copa capturado con la ficha, la prosa escrita sobre el once viejo.
- **Casos:** 444/451/454 (orden de la cola), 735, 737 (copas fuera de la cola del en vivo), 847, 848, 849 y 850.
- **Guardia:**
  - **El duelo con dos del equipo en bandas opuestas:** `dtp_cowork.roles_vs_grid` marca el duelo de carril que junta a jugadores del mismo equipo que el grid oficial pone en la izquierda y en la derecha (1438, 17/11/2026, Croacia–Chequia: «Perišić y Gvardiol» en el carril izquierdo y Perišić en 4:3; sin casilla escrita no se veía). Si la casilla escrita de alguno ya se contradijo, esa explicación manda y no se suma al compañero. Pide rehacer como el resto de rolesVsGrid. Test en `backend/test_dtp.py`.
    - Solo el carril que nombra una BANDA: el duelo del centro junta siempre a uno de cada lado del grid (1457, 21/11/2026, Racing–Central Español y Progreso–Torque). Quién está en el duelo lo decide `identidad.menciona` («A. Garcia», fuera de la hoja, no es el titular «M. García», 1459). Y sale UN motivo por duelo, con cada uno en `jugadores` (1458: el mismo texto cuatro veces inflaba DTP-REHACER a 3 KB). Tests en `backend/test_dtp.py`.
  - **El titular que las ramas del TDE siguen llamando banco:** el caso `dtpBanco` de FUERA-EN-LA-HOJA lee también las notas de las ramas (`reasignacion`) y el detalle de las vías del TDE, y `nombrados_de_banco` entiende «X y Y del banco» (1434, 17/11/2026: en 5 de 12 veredictos de la fecha FIFA las ramas seguían con titulares de banco tras el rehacer; Kazajistán con Islamkhan y Kenzhebek, que asistió los dos goles). Y la `senalXi` que dice leer el once oficial («R. Cardozo arranca en el banco» con Cardozo titular, 1520, 27/11/2026, Petrolero–Real Oruro; la que cuenta el último once de otro partido no se mira). Y «X, del banco» / «X, desde el banco», con la coma (1508, 26/11/2026, Brujas–Liverpool: «relevo del rol: Nyoni, del banco probable» con Nyoni titular); el condicional («si no arranca») sigue sin afirmarse. Lo inverso —un suplente de la hoja como pieza del seguro— no se lee todavía: «pieza» no dice si arranca. Test en `backend/test_cowork.py`.
  - **El banco que no está en la hoja:** FUERA-EN-LA-HOJA `noConvocado` cuando el DTP o una rama del TDE cuentan de banco con uno del plantel que la hoja oficial no trae (1423: K. Moore en Gales tras el rehacer). Test en `backend/test_cowork.py`.
  - **La corrección de después del pitazo también es el grid:** con la misma formación y otras casillas (huellas distintas) el momento de DTP-REHACER es `tardio` (`parte._corregida`, 1418: Israel con el grid reescrito a las 15:50 salía `conocido` y el veredicto lo cobraba al DTP). Test en `backend/test_cowork.py`.
  - **La casilla escrita es del que la frase nombra sin la suya:** «Idah de segundo punta junto a Parrott (4:1)» no le cobra a Parrott el 4:1 de Idah (`dtp_cowork.roles_vs_grid`, 1411); con su casilla al lado, cada uno responde por la suya (1391). Test en `backend/test_dtp.py` La casilla se lee también con el rol delante en el mismo paréntesis («Tsitaishvili (extremo izquierdo, 4:1)», 1419).
  - **El titular del once oficial sin fila en la F1** (1068, aprobada el 10/11/2026: Estêvão, D. James, el arquero suplente Görgen, cuatro del Estoril; familia ONCE-SIN-FILA-F1): con el once de ESTE partido capturado, `f1_base.del_once_oficial` suma a la tabla F1 cada titular que no está ni por id ni por nombre, como fila `delOnceOficial` (ROT, `sinStatsDeTemporada`, zona de su casilla), y copiado al parte el bloque F lo casa por id. Guardia en `test_cowork.py`.
  - **Escaneo `once-tarde` (05/11/2026, 1231):** marca el once que el ciclo en vivo no pidió a tiempo, no el que la API publicó después del pitazo: si la primera versión llegó dentro de la ventana tardía del ciclo (`en_vivo.XI_VENTANA_TARDE_MIN`), es la causa decidida (1072, 1081, 1145) y no se deposita. Y solo se juzga con la ficha post-partido sellada (1248): antes, «nunca publicado» (copa de Bolivia, Venezuela) y «tarde» no se distinguen.
  - **Cola de onces:** `en_vivo.fixtures_para_xi` pide el once de todo partido con parte, de cualquier liga, y lo refresca a 40 minutos.
  - **Etiqueta del momento:** `momento_rehacer` distingue `tardio`, `sinRehacer`, `conocido` y `parteTardio` (el parte depositado por primera vez después del pitazo, 1392: sin depósito previo salía sin momento, como un parte viejo).
  - **Un disparo útil deja trabajo por delante (1374, 10/11/2026, Anaitasuna–Alavés):** `sinRehacer` exige un disparo de la grilla entre la llegada del once y la hora tope menos `REHACER_TRABAJO_MIN` (10, los del skill): el de :52 a 3 min de la hora tope no cuenta. Test en `backend/test_cowork.py`.
  - **El rehacer:** el modo rehacer de `corrida-sad` reescribe todo lo que nombra al once viejo.
  - **El rol también es del grid (1403, 14/11/2026, Eslovenia 1545654 y Serbia 1528965):** con la formación corregida por la API después del pitazo, los motivos `rol:` se miden contra las casillas nuevas: `parte.MOTIVOS_DEL_GRID` (`sistema:` y `rol:`) los deja `tardio`; solo un motivo que no es del grid y ya estaba vuelve el momento `conocido` (1350). Test «1403:» en `test_cowork`.
  - **El plantel del parte se completa con la hoja (1400, 14/11/2026, siete partes del 13/11):** el parte rehecho no traía a los titulares sin fila de la F1; al leerlo, `parte.con_filas_del_once` suma esas filas (ROT, `delOnceOficial`, `agregadaPorLaApp`) con la regla de la 1068, hasta `MAX_FILAS_DEL_ONCE` (4): con más, el plantel no casa y el conflicto del bloque F sigue a la vista. Test «1400:» en `test_cowork`.
  - **La alerta condicional al once también se rehace (1190, aprobada el 10/11/2026):** una alerta declarada condicional («si repiten X–Y», EJE-DEBUTANTE del EFE v1.9) con el once oficial de su equipo ya capturado sale en `GET /analisis/cowork/rehacer` como `ALERTA-CONDICIONAL-AL-ONCE`, aunque DTP-REHACER no suene (`parte.alertas_condicionales_con_once`; Barcelona 1635627, Feyenoord 1635662). Test «1190:» en `test_cowork`.
  - **Escaneo:** chequeo `once-tarde`.
  - El chequeo `once-tarde` del escaneo no cuenta el partido cuya ficha post-partido se selló sin alineaciones: la API no la dio nunca, es cobertura (deuda 5), no un once tarde (953; Copa del Rey con clubes de Tercera).
  - El último partido de copa no corta la cadena ni fija el M1: `aperturaPrevia` busca el último partido con parte (997), y el caso del bloque toma la fecha y la competición de ese mismo partido (`dtp_cowork._anterior_con_parte`, 1016) y `ultimoOnceDeLiga` acompaña al once rotado de copa (966); una apertura que entró «sin dato» de XI se reemplaza con la que lo trae (992).
  - Con la apertura de un partido anterior al último, `aperturaPrevia.cierreContra` trae el marcador y los goles de ESE partido: el cierre se valida contra él, no contra `partidoAnterior` (1035).
  - La rama jugada del DTP con los minutos empatados se resuelve a `igualadoOArriba` y lo dice (`empateDeMinutos`, 1057).
  - Las decisiones del VAR (gol anulado, penal confirmado) viajan en `objetivo.evidencia.var` para la autopsia, sin tocar el marcador (1066).
  - Lo que el texto pone en el banco no es el seguro: el rest defense quita los nombres pegados a «en el banco» / «de suplente» antes de buscar suplentes (`dtp_cowork.sin_en_banco`, 1047), como las piezas del M2 con `_DESDE_BANCO`.
  - Lo que la señal rotula «Alternativas: …» o pone «En el banco …: lista» no es un cambio anunciado: `contraElOnce` lo quita antes de dar por anunciado a un titular nuevo (`sin_alternativas`, `sin_en_banco`, 1075, Arsenal y Emelec).
  - El rol de `rolesReasignados` con una aposición entre comas («Erick Nunes, mediocampista de origen, de lateral derecho») se lee con el nombre de antes de la coma (`_roles_declarados`, 1074); y el rol en aposición directa, también en plural («S. Quintana y R. Lezcano, centrales del alternativo», 1519, 27/11/2026, Luqueño–Olimpia: el grid los dio de volantes y la guardia callaba), vale como «X de central»; `rolesVsGrid` pide rehacer desde el 10/11/2026 (1232: 9 reales y 0 falsos entre 9 decididos). La casilla escrita entre paréntesis («Fabian Correa (4:1)») en `rolesReasignados` o en los duelos del M2 también se compara con la del grid oficial (1391, Pasto–Junior: sin palabra de rol no se comparaba nada); cuenta el cruce entre la defensa o el arco y el resto, y el cambio de banda en la misma fila; medio contra ataque es frontera, porque una API que re-etiqueta la formación corre los números de fila.
  - Lo que el M2 escribe con nombre propio se mira contra el once entero, no solo la referencia: las piezas, el seguro de atrás y los duelos por carril (`m2.duelosCarril`, 1239, Botafogo–Atlético MG: la referencia cuadraba y los duelos nombraban a cuatro suplentes) pasan por la misma `_suplentes_nombrados`; un campo nuevo del M2 con nombres entra ahí, salvo los recambios (`veredictoRamas`, palancas del M3). Guardia: `backend/test_dtp.py` (1239).
  - Un `DTP-REHACER` tardío por una corrección de formación después del pitazo trae la hora de la corrección (`formacionCorregidaEn`, 1133): `onceFinalEn` es la versión del once hasta el pitazo.
  - Cada versión del once lleva la HUELLA DEL GRID por lado (`alineaciones_versiones.huella_grid`, hash corto) y su primera captura (`primera_en`; una versión que vuelve se re-sella): un cambio solo de casillas es versión nueva, una formación re-etiquetada con el mismo grid no es corrección, y el momento usa la primera versión con esa huella (1220, Libertad–Cerro y Portuguesa–La Guaira; test en `test_cowork`). Versiones viejas sin huella: por formación, como antes.
  - Un motivo que no es del grid sale `conocido` con la corrección tardía del sistema (1350) SOLO si los titulares no cambiaron: si la versión de después del pitazo de CUALQUIERA de los dos lados trae otros titulares (la huella guarda sus ids; un duelo del M2 nombra al rival), sigue `tardio` (1446, Hungría 1528995: Sallai titular en la hoja de las 19:17 y en el banco en la de las 21:41). Test en `test_cowork`.
  - Sin once capturado del último partido (de liga o de copa) viaja `ultimoOnceDeLiga` con la nota de que no es el del último, y `faltan` dice en qué se apoya el M1 (1117, 1125).
  - El caso del bloque que nombra al rival de otro partido toma la fecha de ese partido, no la del último con parte (`_partido_del_caso`, 1116).
  - **El motivo del M2 se mide con el once del rival** (1478, 22/11/2026, Utrecht–Cambuur): un duelo o una pieza rival del M2 nombra al otro equipo; si el once del rival cambió de titulares después del pitazo, ese motivo es tardío aunque el once propio ya estuviera depositado (`parte.momento_rehacer`). Test en `backend/test_cowork.py`. También si el rival no tuvo NINGÚN once antes del pitazo, y aunque el lado ya saliera `tardio` por su propia formación corregida (1496, 24/11/2026, Real Potosí–Bolívar: Cuellar, de Real, dejaba a Bolívar `conocido`).
- **Si vuelve:** mirar primero si el partido entró en la cola, y recién después la rutina.

### 4. Quién no puede jugar

- **Síntoma:** un sancionado disponible; una baja de la API que ya jugó; el ruido de «Missing Fixture».
- **Casos:** 772 (Neymar), 778, 835; Missing Fixture (71, 312, 415).
- **Guardia:**
  - **Sanciones de la base:** `backend/sanciones.py` calcula la roja y el ciclo de amarillas.
  - **Alerta** `SANCION-SIN-DECLARAR`.
  - **Missing Fixture:** cuenta solo las marcas vigentes, y una sanción es siempre señal.
  - **Escaneo:** chequeos `sancion` y `sancion-sin-declarar`.
  - La regla de la competición es la del reglamento: en Inglaterra la roja se cumple en cualquier competición doméstica (`sanciones.ROJA_DOMESTICA`, 958); el mismo evento dos veces no son dos amarillas (971); sin la regla de amarillas se dice (`sinRegla`, 1011); la hoja del partido de la roja no desmiente la sanción (980); la baja disciplinaria de la API lleva la competición donde se cumple (`soloCompeticion`, internacional 1178 · nacional 1193) y la tabla F1 y los ejecutores de penales del DTP no la cuentan en un partido de la otra (`f1_base.sancion_de_otra_competicion`, `dtp_cowork.competicion_de`; guardia en `backend/test_jugadores.py`); la baja sin id casa por la fila de su id y la nota se lee venga donde venga (969, 959).
  - En el umbral del ciclo de amarillas se dice si suspende o si ya cumplió (`cicloAmarillas`, 1043): un número en el umbral sin explicación se lee como sanción olvidada.
  - El que el parte da de baja no es su recambio: el recibo avisa (`faltan`, bloque `equipos.fuera`) cuando un jugador de `fuera` aparece como suplente o recambio en el DTP, las ramas del TDE o la matriz, en una frase sin negación (`parte.fuera_en_el_banco`, 1051).
  - **Alerta** `FUERA-EN-LA-HOJA` (tipo dato, 1213 y 1225): la hoja oficial manda sobre la prensa. Suena al depositar y al leer cuando un jugador de baja en `fuera` está en la hoja capturada, titular o banco (`caso: fuera`; Táchira 1646929: Pollero de baja, entró e hizo gol y asistencia), y cuando el DTP nombra como banco, en `viasGol` o `veredictoRamas`, a un titular de la hoja (`caso: dtpBanco`; Leipzig–City 1635710, Ameliano–Guaraní 1632051). `dtp` dice el bloque donde la frase es PROPIA: las vías de gol del `foco` se leen antes que las del `rival`, que suelen ser su espejo (1393, Armenia–Chipre). Los trozos «de banco» salen de `dtp_cowork.nombrados_de_banco` (sin condicionales «si no arranca»); quién es quién, de `identidad.menciona` y `identidad.mencion_compartida` (un apellido que también es de otro de la hoja no se afirma).
  - **El banco probable es de los convocados** (`backend/analisis/banco.py`, 1443, 18/11: De Miguel, del Tenerife, fallecido el 03/11, salía banco probable por sus entradas de octubre): sin el once, no entra quien no figura en ninguna de las 2 últimas hojas del equipo (`CONVOCATORIAS`; la nota lo nombra para confirmar en prensa) ni quien la regla única de «se fue» da en otro club (`f1_base.juegan_en_otro` / `salidos`). Test en `backend/test_banco.py`; `backend/test_arquitectura.py` verifica que el banco use la regla única. Y el escaneo lo dice cuando la base no tiene la hoja del último partido del equipo (chequeo informativo `ultima-sin-hoja`, prevención del 18/11: sin esa hoja el banco lee la anterior y una baja nueva no se ve; test en `backend/test_sanciones.py`).
  - La roja al cuerpo técnico no es de un jugador: `sanciones.del_equipo` la separa en `cuerpoTecnico` con la regla de la ficha (`ficha_tactica._cuerpo_tecnico_e_ids`) y la agenda la marca en `dt.expulsado` (919, 920); la roja sin id a alguien que no está en el plantel ni en la hoja también (`expulsion_cuerpo_tecnico`, 1101).
  - El evento de tarjeta de la API no es la verdad: `sanciones._depurar` lo verifica con la regla del fútbol (dos amarillas sin roja al mismo jugador son UNA, 1080) y con las «Red Cards» de las stats de la ficha (la roja que falta en los eventos, y el «Card upgrade» del VAR, que es roja solo si las stats la sostienen, 1135). La tabla F1 dice `amarillasSinRegla` (1126).
- **Si vuelve:** si es una regla de amarillas de otra liga, va a `UMBRALES` con la fuente del reglamento. Cada entrada de `UMBRALES` lleva en el comentario la URL del reglamento y la fecha en que se leyó (1067: UEFA, Eredivisie y Liga 1 Perú); una liga sin fuente queda fuera, con `sinRegla`, y `test_sanciones` verifica que las no confirmadas no estén.

### 5. La falla callada

- **Síntoma:** algo deja de funcionar y nadie lo ve.
- **Casos:**
  - Tres semanas sin cuotas prepartido (deuda 8): un `except` las tragaba en cada corrida.
  - Siete tests que CI no corría (30/10/2026).
  - Jev sin crédito tres días (22-24/11/2026): cada parte y cada veredicto sellaba `Jev respondió 402 … Insufficient credits` en su JSON y seguía, como está hecho; el dossier se quedó sin modos de fallo y el revisor sin hallazgos hasta que lo vio el estudio de lecciones.
- **Guardia:**
  - **Un servicio externo que responde con error se grita:** el chequeo `jev-caido` del escaneo (se deposita) lista los partes y veredictos de los últimos `escaneo.DIAS_JEV` días con el sello de Jev en `error`; lo que el veredicto perdió se rehace con `modo_fallo.reetiquetar` (`POST /analisis/jev/reetiquetar`, maestro; solo el sello con error y sin etiqueta, corta en el primer error nuevo). La coherencia del parte NO se rehace: era un aviso antes del pitazo. Tests en `backend/test_modo_fallo.py`.
  - **Latido:** el silencio cuenta como rojo; `cuotasPrepartido` y `presupuestoApi`.
  - **El vencido es el que ya debería estar cerrado (27/11/2026, 1517):** `latido.veredictosVencidos` cuenta solo los partes cuyo saque pasó hace más de `HORAS_VEREDICTO_VENCIDO` (12 h; `parte.veredictos_vencidos`), no toda la cola de `pendientes_veredicto`, que lista lo terminado aunque sea de hace una hora: el latido se ponía ámbar con Nottingham Forest–Chelsea recién terminado. Test en `backend/test_cowork.py`.
  - **Las derivadas que no se rehacen:** `latido.derivadas` (`parte.derivadas_al_dia`) mira la última corrida del pipeline (lo mismo que `lastPipelineRun` de /health) y cuántos partidos terminados de sad.db quedaron después; con más de `DERIVADAS_MAX_HORAS` (14 h, dos corridas perdidas) y partidos sin pasar, ROJO. Y la corrida diaria escribe el código de salida del pipeline (`corrida_diaria.motivo_pipeline`; −9 = el techo de memoria). La causa de esa vez estaba en los Deploy Logs: un fixture con el mismo equipo de local y de visita (dato de la API) rompía el UNIQUE de `team_levels` y el pipeline entero moría; `pipeline.sin_contra_si_mismo` lo saca antes de armar las historias (como `sin_duplicados` y `sin_ajenos`). Caso: 1430, 16/11/2026, tres días sin correr, ~250 partidos sin pasar (Slovakia 2-2 Faroe del 13/11) y el latido en ámbar por los veredictos. Tests en `backend/test_cowork.py` y `backend/ingesta/test_pipeline.py`.
  - **Test de arquitectura:** regla 4 (cada `except Exception` dice por qué es seguro seguir) y regla 2 (cada test corre en CI).
  - **Escaneo:** chequeos `sin-cuotas` y `ficha-sin-eventos`.
  - **La fase sin partidos previos se dice** (01/12/2026, 1542, Sport Huancayo–Universitario, semifinal de la Liga 1 tras el Clausura): `sanciones.del_equipo` cuenta tarjetas por fase (`_fase`) y una fase que arranca salía muda; ahora trae `sinPreviosEnLaFase` y la tabla F1 `amarillasSinPrevios` (no hay conteo; el arrastre de la fase anterior se confirma en prensa). Test en `backend/test_sanciones.py`.
  - **Sin dato no es cero en los penales:** «sin penales» del año se afirma solo si todos los partidos jugados tienen eventos; si no, la nota dice cuántos faltan y manda a la prensa (`penales.partidosJugados`, 1121, Boca sin la ficha del River 0-1).
  - **Un valor desconocido se dice, no se convierte callado:** un `estado` de baja que no es baja · duda · descanso vuelve en `rechazos`; el no convocado por descanso va a F4 y no pesa en el IP (807, rúbrica EFE v1.7).
  - **Un null dice por qué:** la tarjeta de la espina vacía trae `sinTarjeta` (K en 0, otra condición, sin guía; 866, 720). Un campo calculado que sale null sin motivo se lee como «falla» o como «cero».
  - **Lo declarado sin dato no se cobra:** el recibo no pide un bloque del TDE que el parte trae en `sinDato` (808) ni rechaza el `xiReferencia` que dice por qué no hay ningún once (813).
  - **La ventana de una rama va en su campo:** una rama del TDE que nombra su ventana en `nota` y no trae `ventana` sale en `faltan` al depositar (`parte.ramas_con_ventana_en_la_nota`, 1420: la roja de Tolima dejó la rama de inferioridad sin medir). Test en `backend/test_cowork.py`.
  - **El tope de una fecha lleva los microsegundos:** la base guarda `YYYY-MM-DD HH:MM:SS.ffffff` y un tope `<= «…21:00:00»` deja afuera, como texto, al partido de las 21:00 justas. `parte._choques` y `cronologia` cierran el tope con `.999999` (1414: la agenda filtrada a Perú no marcaba el choque de Alianza Atlético y Cristal a 24 h justas). Test en `backend/test_sanciones.py`.
  - **Depósito:** el bloque del TDE guarda `notas` y devuelve en `rechazos` cada clave que no guarda (`parte.CLAVES_BLOQUE_TDE`, 863): lo que llega y no se guarda se dice. Una lista de claves nuevas nace con TODO lo que el prompt pide mandar en ese bloque (928: `sinDato` quedó fuera y se rechazaba). Y con lo que el GET le agrega (`ECO_BLOQUE_TDE`): el eco de un parte vuelve con eso (981). Y con las filas que la app SUMA al leer (`con_filas_del_once`, 1404): su clave va a `_ECO_JUGADOR` y la fila `agregadaPorLaApp` se descarta al depositar (test de arquitectura «eco»). Lo que no se perdió no es un rechazo (1010: el `dt` sin antigüedad va en `sinAntiguedad`).
- **Si vuelve:** una fase que no guarda nada tiene que verse en el latido. Si no se ve, falta una señal.

### 6. Una regla del skill que se incumple

- **Síntoma:** el parte va contra una regla escrita del skill: la espina «sigue» en el récord, el EFE ordena un empate técnico, T.54 sin declarar, el favorito recortado sin dato.
- **Casos:** lecciones del 25-27/10.
- **Guardia:** la regla se CALCULA y suena en el recibo:
  - alertas `EFE-EMPATE-TECNICO`, `ESPINA-SIGUE-EN-EXTREMO`, `T.54-SIN-DECLARAR`, `TIPOLOGIA-VS-INDICES` y `HERENCIA-DTP`;
  - `vsMercado.naceDeRecorte`.
  - Lo que el TDE hereda del DTP se hereda en TODAS sus formas en `dtp_cowork.herencia_tde`, no solo el bloque: las ramas del que persigue (`parte.heredar_ramas`, con `rama_empuja`) toman el SOB2 de `nivelFocoPersiguiendo` y `HERENCIA-DTP` nombra la rama (1056, Westerlo, aprobada el 10/11/2026). Sin nivel persiguiendo, no se inventa. El veredicto NO lo aplica a partes viejos (una regla no se cobra hacia atrás; desde la v0.1.25 el defecto de la rama es `abierto` igual).
  - Una regla nueva no se cobra hacia atrás (`REGLAS_CALCULADAS_DESDE`): `parte.dto` pasa `marcar_posteriores` sobre la lista ENTERA de alertas, así que anotar el código con la hora de su merge basta (30/11/2026, prevención: TDE-RELEVANCIA-SIN-DECLARAR tenía su fecha del 01/11 y la marca solo se aplicaba a la espina y al empate técnico). `test_arquitectura` 5-decies lo verifica: cada código con fecha es una alerta calculada y `dto` marca la lista entera.
  - Una regla del skill que el recibo y el veredicto aplican vive en una función que usan los dos: `parte.rama_empuja` (qué rama del TDE declara `desenlace`, 908: la de empate en ECHADA no).
  - La alerta de una regla que el texto ya cumple (el `porque` la nombra) no va a la tira: un aviso permanente se deja de leer (ESPINA-VS-RIESGO 291, ESPINA-SIGUE-EN-EXTREMO 874).
  - Las K armadas en otra categoría se marcan en la tarjeta (`escala.historiaOtraCategoria`, 974/975; también si la historia ENTERA de liga es de la categoría de abajo, `enTodaLaHistoria`, 1034: el perfil DC y las otras familias leen toda la historia): solo marca, ningún número se mueve (decisión del 22/10).
  - La base de un equipo es la liga de su temporada en curso cuando sus últimos 5 partidos de liga son de ella, no la mayoría del año (`escala.base_de`, 824: el ascendido).
  - Lo que se dice del PRÓXIMO partido sale de la competición de ese partido, no de la base del último año: `separacion_liga.del_partido` (869, el ascendido).
  - Los días de descanso salen de `jugadores.dias_descanso` (por horas) en el calendario, el TDE, el DTP y el camino de recuperación; `test_arquitectura` lo verifica (769, 870).
  - **Un insumo armado sobre lo que la base no ve no es dato** (1357, 1366; Copa del Rey R128): el descanso de un equipo cuya liga no está en la base (solo copa o amistosos en la ventana) va null con motivo en el TDE, el DTP, la congestión y el calendario (`jugadores.sin_liga_en_la_base`, `test_arquitectura` lo verifica), y el P1a sobre un nivel POR DEFECTO del motor (sin filas o < 20 partidos, `ventana_nivel.nivel_por_defecto`) va a `noCalculables` en vez de «protector claro». μ y la fórmula no se tocan.
  - Un insumo calculado con muestra corta lo dice y no afirma (`PENALES_MUESTRA_MIN`, 942); el ejecutor de baja o sin titularidad reciente baja en la lista (895).
  - Una regla del skill «pendiente de la app» que se aprueba se implementa donde se calcula la alerta, con su proxy dicho: la F3 por zona GK no sale sola si la GK es la única zona crítica y el arquero disponible tiene titularidades en la temporada (`bloque_f.gk_cubierta`, `disponibilidad.gkCubierta`; 1323, EFE §F3, OFI 1593356).
  - **La zona GK sobre el arquero que ataja hoy** (rúbrica EFE v1.9, «pendiente de la app»; 1488, 22/11/2026, Amed–Rizespor): con el once, si un arquero de la tabla es titular en la hoja, la ausencia de otro arquero que no es 🔴 TF no reduce la zona GK (`bloque_f._zona_gk_del_dia`); el TF ausente sí (v1.8, `gkCubierta`). El IP y el ×1,5 no cambian. Test en `backend/test_cowork.py`.
  - Un aviso que cobra contra una lista de la base mira quién puede HOY (plantel y once oficial) y reconoce el texto que nombra al de la lista: `dtp_cowork._ejecutores_hoy` y `_nombra_ejecutor` (864, 885: el ejecutor en el banco, la línea que lo nombra con un «si no»). El mismo id con dos grafías es un jugador (872).
  - **La etiqueta de la prosa contra el número** (`parte.dual_sin_indices`, alerta `TDE-DUAL-SIN-INDICES`, 1442, Grecia–Serbia): «configuración dual» escrita con el IE o el ISE calculado por debajo de 5; como `TIPOLOGIA-VS-INDICES`, el número manda. Test en `backend/test_cowork.py`.
  - **La frase que calla una alerta se verifica contra el número** (1467, 21/11/2026, Tottenham–Ipswich y Coventry–Palace): «recomputado con el once» en la nota del bloque B calla `EFE-RECOMPUTO-PENDIENTE` solo si los puntajes A–E se movieron respecto del último depósito anterior al once de ese lado (`parte.efe_antes_del_once`, columna `efe_antes_once_json`); con los mismos puntajes la alerta sigue y lleva `fraseSinRecomputo` (EFE v1.11: «no cambió B ni F con ≥ 3 rotados es un incumplimiento»). Sin sub-scores estructurados, B se re-juzga a nivel de bloque (1470). Test en `backend/test_cowork.py`.
  - **El veredicto único que contradice a sus dos ramas** (1504, 25/11/2026, Galatasaray–Aston Villa: FAVORABLE con las dos ramas NEUTRO): aviso del recibo `M2-VEREDICTO-VS-RAMAS` (`dtp_cowork.avisos_veredicto_ramas`), el punto 2 de la DTP v1.8 en su caso sin ambigüedad. Test en `test_dtp`.
  - **La salida de la rama del que persigue mira el régimen entero** (TDE v0.1.23, disciplina 61: «desde el gol hasta el empate o el final»; 1518, 27/11/2026, Nottingham Forest–Chelsea): un penal o un autogol concedido no cierra la rama `siRecibePrimero`. Decide el primer gol posterior que no sea de otra vía (`veredicto.rama_jugada`, `otraViaAntes`); solo esos goles dan `otra_via`. Test en `backend/test_cowork.py`.
  - **La tipología del TDE es una de las seis** (1527, 29/11/2026, Coquimbo–Limache: «ECHADA-INV» entró sin rechazo y el veredicto no podía cobrar la causa modal): `parte.rechazo_tipologia` delata en el recibo, en el bloque y en cada rama, un código ECHADA-X que no sea VOL, FIS, SUP, PSI o NUM; el valor se guarda tal cual. La prosa del contrato y las variantes de SOB siguen entrando. Test en `backend/test_cowork.py`.
  - **La etiqueta dice lo mismo que la nota** (1526, 29/11/2026, Le Havre 1-3 Strasbourg: roja de Samatta al 49' con 0-1 y el 0-2 al 58' con diez): con una roja propia antes del gol que sigue —o la del rival con `siExpulsionRival` escrita— la salida de `siRecibePrimero` es `otro_regimen`, no `concedio` (regía la rama de la expulsión, disciplina 16); `rojaPrevia` / `rojaRivalPrevia` traen el minuto. Antes solo la nota lo decía y Aprendizaje mostraba «volvió a conceder». Test en `backend/test_cowork.py`.
- **Si vuelve:** si la regla se puede calcular, se calcula. Si no, va a la próxima revisión del skill.

### 7. Una regla del fútbol leída del marcador

- **Síntoma:** se deduce del resultado algo que el resultado no dice.
- **Casos:** 774 (Palmeiras pasó por penales y el parte lo dio por eliminado); 846 (partido único resuelto en los 90').
- **Guardia:**
  - **En la vuelta de una llave, quién va arriba sale del global (1247):** `veredicto.ventaja_de_la_ida` da con cuánto arrancó cada lado; la rama jugada del DTP se mide con eso (`ramaDelPartido` lleva la de los 90') y los tramos del TDE dicen el global en `llave`, sin cambiar la rama que manda cada tramo (disciplina 64 del skill).
  - **Llaves:** `backend/eliminatoria.py`, con `avanza` en null cuando no se sabe.
  - **Alerta** `ELIMINATORIA-AL-REVES`. Con dos llaves de la misma copa y desenlaces distintos (pasó octavos, cayó en cuartos), la frase solo se compara con la anterior si nombra a su rival (1031, Luqueño).
  - **La copa se nombra con su palabra entera** (1426, 15/11/2026, Defensor–Peñarol: «finalista del Uruguayo», la liga, sonaba por la Copa Uruguay que Peñarol perdió, porque «uruguay» se buscaba como pedazo del texto; lo mismo «brasil» en «brasileirao»): `parte.alertas_eliminatoria` casa el ancla de la competición por palabra; solo «penal» va por prefijo.
  - **Citar el error de una fuente no es afirmarlo** (1456, 20/11/2026, Recoleta–Guaraní: la nota decía que La Nación daba por error el pase de Guaraní ante Libertad, y la alerta castigaba esa transparencia): `parte.alertas_eliminatoria` no cobra una frase que trae a la vez una fuente (`_FUENTE`: según, prensa, diario, publicó…) y la marca de que está equivocada (`_EQUIVOCA`: por error, errónea, equivocó…). Hacen falta las dos: «cayó por un error del arquero» sigue sonando. Test en `backend/test_eliminatoria.py`.
  - **«Eliminatoria» es la llave, no la eliminación** (1499, 24/11/2026, Feyenoord–Porto: «Porto pasó la eliminatoria por penales» sonaba ELIMINATORIA-AL-REVES y el analista tuvo que reescribir «llave»): `_DICE_ELIMINADO` busca `elimin(?!atori)`; «eliminación» y «eliminado» siguen. Test en `backend/test_eliminatoria.py`.
  - **El formato del torneo no es un desenlace** (1524, 28/11/2026, Vélez–Independiente, cuartos del Clausura a partido único: «eliminación directa» sonaba ELIMINATORIA-AL-REVES y el analista tuvo que reescribir la frase): `parte._FORMATO` (eliminación directa, fase/ronda/llave/partido de eliminación, a eliminación) se saca del texto antes de leerlo, como la forma activa. «Quedó eliminado» sigue sonando. Test en `backend/test_eliminatoria.py`.
  - **Tests:** `test_eliminatoria`.
  - Los tramos del veredicto del TDE: el régimen lo define el marcador (una roja no abre otro, 943), el tramo que abre y cierra en el mismo añadido no pone a prueba la rama (745) y la roja con el id real de un titular con id negativo en la hoja se busca por nombre (940).
  - **El reloj y el tiempo jugado no son lo mismo** (1078, 1082, 1113): el añadido se queda en el 45 o el 90 para las ventanas (`veredicto.reloj_gol`, el ancla de la ventana de la rama y el orden de los goles), pero se JUEGA para contar minutos (`dtp_cowork._estado_por_tiempo`) y se ESCRIBE como pasó (`desdeTexto`/`hastaTexto` de los tramos). Un tramo dice la cuenta de jugadores (`enCancha`), no solo el signo.
  - **Lo que la disciplina 24 no cobra, no se cobra en ningún lugar** (1079, 1137, 1140): roto o con 3 de diferencia también en el tramo (`clase`, `cobrable`), la echada de base con el foco ya abajo (`clase_ventana(echada=)`), y la salida del que persigue con la roja rival y su línea escrita (`rojaRivalPrevia`). El rebote de un penal errado es la vía del penal (`rebotePenal`, 1136). Tests en `test_cowork` con el número de cada incidencia.
  - La prórroga se jugó solo si hay su marcador (la EFL Cup va directo a penales, 977); las copas a partido único van en `eliminatoria.PARTIDO_UNICO` con su caso (Copa Paraguay, 1017; KNVB Beker y copa de Bélgica, 1106) y las que no afirmamos en `FORMATO_SIN_AFIRMAR` con su motivo: `test_arquitectura` exige que toda copa de `extractor.LIGAS` esté en una de las dos.
  - **El nombre de la ronda se lee por su número** (1200): la API escribe «1/128-finals» y la palabra «final» la metía a la agenda de la Coupe de France (Guadalupe) y a la fase decisiva. `separacion_liga.equipos_de_ronda` da los equipos de la ronda y la usan `entra_desde`, `es_desde_cuartos`, `parte.es_fase_decisiva` y `tde._semi_o_final`; tests en `test_api` con el caso.
  - (11/11/2026) la prórroga que la API inventa copiando el marcador de los 90 en `score.extratime` no es prórroga (`eliminatoria._alargue_copiado`: el alargue repite el de los 90, no es 0-0 y el total no lo suma; 1384, Copa AUF) y la Copa AUF pasa a `PARTIDO_UNICO` (1383). Tests en `backend/test_eliminatoria.py`.
  - **La fase final de una liga a partido único** (1485, 22/11/2026, Defensa y Justicia 0-1 Barracas, octavos del Clausura argentino): `eliminatoria.FASE_FINAL_UNICA` lista las ligas, aparte de las copas, cuyas rondas de eliminación son un partido; quien gana a los 90 pasa. Solo las verificadas: las demás siguen con `avanza` null. Test en `backend/test_eliminatoria.py`.
  - **El gol de la prórroga no se cobra a ninguna ventana** (disciplina 23; 1486, 22/11/2026, Vélez–Belgrano): `veredicto.tramos_por_marcador` marca los tramos de la prórroga (`prorroga: true`) y su `golEnVentana` es null, como ya hacía el bloque. Test en `backend/test_cowork.py`.
- **Si vuelve:** toda regla de competición (llaves, sanciones, desempates) sale de la base con su fuente, nunca del texto.
  - **El partido ganado por mesa suma en la tabla** (1532, Primera de Chile: los 3-0 adjudicados a Everton y Cobresal contra Unión La Calera, `AWD`): `app._FIN_TABLA_SQL` lo cuenta en `tabla_posiciones` y en la temporada del equipo en su liga, como el reglamento; el nivel, la forma y los goles siguen sin él (no se jugó). Test en `backend/test_api.py`. Pendiente del usuario: el texto de la tabla del prompt en `analisis/motor._tabla_de` (zona del motor) tampoco lo cuenta.
  - **El global empatado tiene dueño en algunas ligas** (1535, Atlas 2-2 Toluca, vuelta de cuartos de la Liga MX: con 2-2 en el global pasaba Atlas, mejor ubicado): `eliminatoria.GLOBAL_EMPATADO_PASA_LOCAL` (lista cerrada por liga, sin la final) da `avanza` al local de la vuelta y la rama jugada del DTP cuenta ese empate como perseguir para el otro (`veredicto.rama_del_foco`, `empate_pierde`). Tests en `test_eliminatoria.py` y `test_cowork.py`.

### 8. La fuga del resultado (mirar el futuro sin querer)

- **Síntoma:** un backtest demasiado bueno.
- **Casos:** deuda 13: el nivel del rival escrito después del partido. El 1X2 subió de 47 % a 54 % y los puntos se calibraron con la fuga.
- **Guardia:**
  - **El cierre de un partido jugado no se reescribe callado (1246):** un re-depósito que cambia `dtp.bloques[].cierre` sale en `cierreModificado` y en el `aviso` del recibo (Gimnasia–Belgrano: un rehacer apurado cambió goles y asistencias del cierre contra Río Cuarto).
  - **La apertura del DTP se corrige solo antes del pitazo y solo por lo que su recibo marcó (1120, aprobada el 10/11/2026):** la apertura guarda en `reciboAlCongelar` las marcas de `faltan`/`rechazos` del depósito que la congeló; un re-depósito que corrige alguna la reemplaza con `aperturaCorregidaEn` y el motivo (`parte._sellar_o_corregir_apertura_dtp`). Sin marca corregida o ya jugado, manda la primera (test en `test_cowork`, «1120:»).
  - **Nivel previo:** `backtest_burbuja.nivel_rival_previo`, con su test anti-fuga.
  - **Vista al día del partido:** `antesDe=<fixture>` en `/constantes`, `/niveles` y `/burbujas`.
  - **Corte temporal** en todos los backtests; la guardia de 15-35 % de empates.
  - **Cada backtest tiene su test** (15/11/2026: `backtest_unxdos_motor`, el que dio los coeficientes del 1X2 del motor, no tenía ninguno): `backend/test_arquitectura.py` (2-bis) exige que cada `backend/backtest_*.py` lo importe un test del backend. El de `backtest_unxdos_motor` planta la fuga (el nivel con la fecha del partido) y comprueba que no entra y que, abierta a propósito, se notaría (`backend/test_backtest_unxdos_motor.py`).
- **Si vuelve:** todo backtest nuevo lleva un test que plante la fuga y la detecte.

### 9. El contrato desincronizado

- **Síntoma:**
  - El parte llega con un campo fuera de la forma (el número en `ieNivel`) o se pierde un bloque.
  - Un endpoint o una alerta sin documentar.
- **Casos:** los diez partes con `ieNivel` numérico; `timelineEventos` con tipos fuera de la lista; `/analisis/cowork/contrato` y 7 alertas sin documentar (30/10/2026).
- **Guardia:**
  - **Recibo:** `rechazos` y `faltan` en cada depósito.
  - **Forma del cuerpo:** `GET /analisis/cowork/contrato`, que sale de las mismas constantes que validan.
  - **Test de arquitectura (regla 3):** cada endpoint y cada alerta calculada están en `docs/openapi.yaml`.
  - **Test de arquitectura (regla 3-bis):** ningún enum del contrato trae un `no`/`yes`/`on`/`off` sin comillas, que YAML 1.1 lee como booleano (1059).
  - Un marcador viaja con el orden en que se lee: en los antecedentes `marcador` es el del equipo y `marcadorPartido` local-visita, como `marcadorPronosticado` (907).
  - El recibo trae `alertasAlLeer` (las calculadas que el GET le pone al parte, 771 y 806) y no rechaza lo que el prompt pide dejar vacío (el `dt.desde` sin fuente, 827): recibo y prompt dicen lo mismo.
  - **Una hora viaja con su zona:** la agenda y el escaneo dan `hora` en UTC (la de la base) y `horaLima`/`fechaLima` al lado; la regla de los 60 min y la hora tope salen de la de Lima (1230: Aldosivi–River «18:00» leído como Lima). Test de arquitectura (regla 5-quater).
  - **El ejemplo del prompt pasa el recibo:** un test lee la `reasignacion` de ejemplo de `docs/COWORK.md` y exige que no dispare `faltan` (1030: el recibo pedía `desenlace` y `sob2` que el ejemplo no traía).
- **Si vuelve:** primero el contrato, después el código (CLAUDE.md).
  - **La lista cerrada que la doc copia del código** (1534: `docs/COWORK.md` daba `echada` como mecanismo de `cortes` y el POST lo rechazó): la doc nombra `reventones.MECANISMOS` entera y `backend/test_arquitectura.py` compara las dos listas.

### 10. Lo que el skill o el prompt inventan

- **Síntoma:** el analista llama a algo que no existe y lo improvisa.
- **Casos:**
  - `/estadisticas/gap`, que no existe.
  - El Poisson sobre μ, en 78 partes, porque el skill pedía un modelo de goles que no había.
  - La Fe Perdida sin motor; el «checklist de 9 puntos».
- **Guardia:**
  - **Test de arquitectura (regla 5):** cada ruta que citan el skill de la corrida, `docs/COWORK.md` y el NÚCLEO de cada skill del pipeline (TDE, DTP, EFE, efe-dashboard y sad-analysis, sin su `HISTORIAL.md`; desde el 17/11/2026, cuando el TDE, el DTP y el EFE empezaron a mandar leer `tde/{id}`, `dtp/{id}` y `f1/{id}`) existe.
  - **Motores suspendidos:** sad v4.0 suspende lo que no tiene motor.
  - **El reemplazo de nombres que pisa al que ya estaba** (26/11/2026, incidencia 1507, rehaceres de Atlético–Viking e Inter–Stuttgart: «Moi de pivote en lugar de Moi», «Carlos Augusto por Carlos Augusto», «Belko (o Belko)»): el rehacer cambia cada saliente por el entrante y, donde la frase ya nombraba al entrante, queda el mismo jugador dos veces. El recibo lo dice con NOMBRE-REPETIDO (`parte.avisos_nombre_repetido`: el mismo nombre propio a los dos lados de «por», «en lugar de», «o», «y», «(o …)» o de una coma que cierra la lista; sin el `cierre` del DTP, el veredicto ni la entrada). Medido sobre 59 partes del 21-25/11: sin falsos. También con «en el lugar de» y una aposición con cifras entre los dos («R. Cardozo, volante de 35 años, de enganche en el lugar de R. Cardozo», 1520). Test en `backend/test_cowork.py`.
- **Si vuelve:** un insumo que el skill necesita y no existe se construye o se suspende. No se deja al analista adivinarlo.

### 11. Los datos sucios de la API

- **Síntoma:** el dato llega mal.
- **Casos** (279 incidencias): dos fixtures del mismo partido, cuotas incoherentes (Marathonbet), mojibake en los nombres, el grid de la API equivocado, `/coachs` atrasado, alineaciones que no llegan (deuda 5).
- **Guardia:**
  - **El grid revuelto no dice nada:** con el arquero de la hoja fuera de la fila 1 (o uno de campo en la 1) el grid no se lee como posiciones: UNA regla, `ficha_tactica.grid_confiable`, para la F1 (`f1_base._lineas_por_grid`) y el rol contra el grid (`dtp_cowork`, `casillas`) (1413 y 1415, Nacional–Albion: A. Martín Arias entraba como DEF y «el central en el arco» pedía rehacer). Test en `backend/test_cowork.py` y regla «grid» en `backend/test_arquitectura.py`.
  - **La respuesta degradada no pisa la buena** (1449, 20/11/2026, Coritiba–Santos, Flamengo–Athletico, Alcoyano–Mallorca): la API volvió a mandar después del partido los mismos titulares sin formación ni grid, y el reemplazo dejaba la ficha sin sistema ni casillas. `ficha_partido.guardar_alineaciones` conserva la formación y el grid ya capturados cuando el once es el mismo y viene sin las dos cosas, y no anota una versión nueva; un once distinto entra como venga. Test en `backend/test_ficha.py`.
  - `cuota_mercados.casas_dos_salidas_incoherentes`;
  - `cuota_mercados.historial_util`: el historial de cuotas es el de ESTE partido (21 días antes del pitazo, desde la primera captura con 3 casas) y una cuota ≤ 1,00 no es cuota (765, 779, 829);
  - `nombres.limpiar_nombre`;
  - la línea del jugador sale de la fila del grid cuando el once lo trae completo, no de la letra de la API (`f1_base._lineas_por_grid`, 725; la misma regla que el once oficial del DTP);
  - el pipeline sin duplicados;
  - la cobertura de fichas aprendida por liga;
  - el `conflicto` de la agenda y el chequeo `dos-partidos`, con la misma regla (`jugadores.choque`, 24 h) en el calendario y los próximos de /predicciones (843, 892).
  - el estadio renombrado por la API (patrocinio, traducción) no es cancha neutral: `ventana_nivel.cancha_neutral` compara por `venue_id`, normaliza el nombre, ignora el vacío y toma por casa la sede donde el local ya jugó 2+ veces (1090, `test_ventana_nivel`), y con el fixture a la vista solo una copa o un torneo internacional puede dar neutral (1207, Olimpia en «Manuel Ferreira», el nombre viejo de su estadio: todas las marcas falsas fueron de liga);
  - la sede habitual del local sale de sus partidos de local del ÚLTIMO AÑO (`ventana_nivel.SEDE_RECIENTE_DIAS`): sin 5 en ese año (equipo que bajó a una categoría que no ingestamos) no se afirma neutral, en liga ni en copa (1360, Amorebieta en Urritxe con la «habitual» de Lezama de 2023-24, `test_ventana_nivel`);
  - el homónimo con el id cruzado (1371, Atlético Nacional 1137 con dos partidos de la Copa Perú de otro club): un partido de una competición NACIONAL de un país distinto al del equipo no es suyo. El país del equipo sale de sus partidos nacionales (mayoría de 3+ y el doble que el ajeno, sin los pares de frontera como USA–Canadá), no de `teams.country`, que la ingesta deja vacío. UNA regla en `backend/partido_ajeno.py`: el pipeline saca el partido entero (`pipeline.sin_ajenos`) y los lectores suman `sql_fuera(team_id)` (listado de /fixtures, historia de niveles, forma, próximos de /predicciones, calendario, cronología, onces y forma del TDE, F2, partido anterior del DTP); chequeo `partido-ajeno` del escaneo (informativo desde el 12/11/2026, 1378: se cerraba siempre por diseño). Un lector nuevo de la historia de un equipo usa `sql_fuera`. Desde el 21/11/2026 (1473, Once Caldas–Nacional: el banco probable tomaba el partido de Copa Perú del homónimo como «último partido») también el banco probable (`banco._previos`, `ultima_sin_hoja`), los onces recientes y los partidos de la temporada de la F1 y el perfil del arquero, y `test_arquitectura` (5-ter) lo verifica en cada lector. Tests en `backend/test_sanciones.py` y `backend/ingesta/test_pipeline.py`;
  - la ficha con los goles cortados (1381/1382, Inter de Bogotá 1-2 América: eventos hasta el 14', un gol de tres): el veredicto solo mide minutos si los goles de la ficha dan el marcador de los 90 (`veredicto.goles_cuadran_90` → `evidencia.conFicha`; si no, ni ventana, ni tramos, ni rama, ni rama del DTP) y la ingesta repide UNA vez la ficha sellada temprano con los goles que no cuadran (`ficha_partido.goles_que_no_cuadran`). Tests en `backend/test_cowork.py` y `backend/test_ficha.py`;
  - **La banca parcial no dice quién falta** (1427, 15/11/2026, Belarus–Albania: la API publicó primero la banca de Albania con A. Ajeti solo y después 12): FUERA-EN-LA-HOJA `noConvocado` solo afirma «no está en la hoja» con una banca de `parte.BANCA_MIN_COMPLETA` (5) o más suplentes. Test en `backend/test_cowork.py`.
  - **La hoja con un titular de menos tampoco** (01/12/2026, 1543, Nacional Potosí–Oriente Petrolero: la API publicó 10 titulares, sin Juan Batista, que arrancó y salió al 45'): FUERA-EN-LA-HOJA `noConvocado` exige también `parte.TITULARES_HOJA_COMPLETA` (11) titulares. Test en `backend/test_cowork.py`.
  - **La API da vuelta el fixture después del parte** (1522, 28/11/2026, Racing–Liverpool de Montevideo 1651250, sede neutral): el parte guardó a Racing de local y la API puso después a Liverpool, y `xi/auto` le pegó al lado a el once del local de hoy (0 de 11). UNA regla, `parte.lados_invertidos` (los nombres sellados al depositar contra los del fixture, cruzados): `xi/auto` no cierra ni pisa y lo dice en `conConflicto` (`localInvertido`), el parte lleva la alerta LOCAL-INVERTIDO y el escaneo el chequeo `local-invertido` (agenda con parte y jugados). Todo lo demás sigue leyendo «lado a = local»; qué hacer con un parte invertido es decisión del usuario. Tests en `backend/test_cowork.py` y `backend/test_sanciones.py`; regla «lado invertido» en `backend/test_arquitectura.py`.
  - Un `dato_api` visto en 3+ partidos sube al usuario con una regla de código propuesta.
- **Si vuelve:** si se repite, deja de ser «dato de la API» y pasa a ser una regla nuestra.

### 12. El costo que se dispara

- **Síntoma:** la factura sube sin uso: Railway por la RAM, la API-Football agotada al mediodía, sesiones de rutina que engordan.
- **Casos:** `sad.db` de 30 GB (61 USD); deuda 9 (plan agotado a las 12:40); sesiones de rutina de 570.000 a 660.000 tokens.
- **Guardia:**
  - **Base de datos:** retención por fixture y `adelgazar`; los mercados guardados son solo los que se leen.
  - **API-Football:** el reparto del en vivo en el tiempo y el latido `presupuestoApi`.
  - **El partido «en juego» eterno** (22/11/2026: Coquimbo–Huachipato del 31/08 y Everton–U. de Chile del 27/09, que la API dejó en SUSP, eran candidatos del ciclo en vivo cada minuto; el 21/11 «fixtures» se comió 4.890 requests, el plan se agotó a las 13:50 de Lima y 18 partidos con parte quedaron sin once): el ciclo solo cuenta en juego un saque de las últimas `en_vivo.EN_JUEGO_TOPE_H` (12) horas (`piso_en_juego`). Test en `backend/test_en_vivo.py`; regla en `backend/test_arquitectura.py` (5-quater).
  - **Qué hizo el ciclo con el once (27/11/2026, 1515):** el hallazgo `once-tarde` lee el último intento de `xi_intentos` (`escaneo._intento_xi`). Si el ciclo lo pidió hasta el pitazo o después y la API no lo dio, es la causa decidida (1072, 1081, 1145) y no se deposita; si el último pedido fue antes del pitazo o no hubo ninguno, se deposita y lo dice (León–Cruz Azul y Pachuca–Chivas, Liga MX, no se podían clasificar sin la base). Test en `backend/test_sanciones.py`.
  - **La causa a la vista:** con el plan agotado ese día antes del pitazo, el hallazgo `once-tarde` del escaneo lo dice al lado (`escaneo._plan_agotado`, desde `presupuesto_api`; 22/11/2026, 1492: 18 partidos y la causa solo se veía cruzando con el latido). Test en `backend/test_sanciones.py`.
  - **Consultas:** la guardia de peso del escaneo (`test_sanciones`: las consultas no crecen con los partidos y las sanciones se calculan una vez).
  - **CPU de una regla nueva en un bucle caliente** (1472, 21/11/2026: el chequeo del apellido con guion de la 1466 corría en cada par de nombres de la tabla F1 y el escaneo pasó a cortarse a los 200-280 s): `identidad.tokens` y `compuestos` van guardados por nombre (`lru_cache`) y el compuesto solo se mira si un nombre trae guion (`_puede_tener_guion`). Test en `backend/test_identidad.py`. Una regla que se suma a `identidad.py` se mide con el perfil del escaneo sobre la demo antes del PR. Y en un bucle por pares, la comparación barata va antes que la consulta: `escaneo._duplicados` pregunta a la base (`juntos`) solo por el par cuyos nombres casan (1472: 8.640 → 2.418 consultas en 25 partidos de la demo, los mismos hallazgos; test en `backend/test_sanciones.py`).
  - **Sesiones:** el recordatorio de tamaño de las sesiones fijas.
  - **Contexto de cada corrida** (1377, 11/11/2026: una corrida de partes con la agenda vacía cargó ~50 mil tokens de skill y `CLAUDE.md`): la primera llamada de cada modo decide si hay trabajo, el skill `corrida-sad` es un índice con un archivo por modo y `CLAUDE.md` un resumen (la regla entera en `docs/REGLAS.md`). Lo cuida `test_arquitectura` (5-ter: tamaño del índice y de `CLAUDE.md`, un archivo por modo).
- **Si vuelve:** una consulta dentro de un bucle sobre partidos es un N+1: va en una sola consulta.

### 13. La métrica contaminada

- **Síntoma:** las tablas de Aprendizaje o la simulación dicen algo que no es cierto.
- **Casos:**
  - Las copas nacionales inflando el tramo de 60 %+.
  - Partes con el DT equivocado acreditando.
  - Reglas cobradas a partes escritos antes de que existieran.
- **Guardia:**
  - **Poblaciones:** `ciega`/`PRE`, `copa` y la cuarentena que enseña.
  - **Las copas nacionales fuera de toda métrica, en el código** (19/11/2026, prevención del mantenimiento): `test_arquitectura` 5-octies exige `escala.copas_nacionales` en las tres poblaciones que se miden (`parte.historial_valor`, `lecciones._casos`, `simulacion._insumos`) y en toda función de `backend/analisis/` que lea `veredicto_json IS NOT NULL` (salvo la huella de una caché): una métrica nueva no nace contaminada.
  - **Reglas nuevas:** `DESENLACE_DEFECTO_DESDE` y `REGLAS_CALCULADAS_DESDE` (`posteriorAlParte`).
  - **Cohortes** selladas al depositar.
  - **Se cobra lo que el parte muestra** (11/11/2026): el objetivo del veredicto lee el TDE con la herencia del DTP aplicada (`parte._heredar`, 1387: la rama se cobraba con el SOB2 escrito y el parte mostraba el heredado) y la ventana «desde el gol» de un tramo se ancla en el último gol, no en la roja que abrió el tramo (1388). Tests en `backend/test_cowork.py`.
  - **La ventana es la que el parte declaró, y la vía que no es la rama no se cobra** (17/11/2026): «+15 y el régimen hasta el final» se mide hasta el final y «hasta el empate» hasta el cambio del marcador en los tramos (`veredicto._regimen`, 1435, Cusco: el gol del 87' con diez quedaba fuera de [31,46]); el desenlace de una rama que cierra un penal o un autogol sale `porOtraVia` y no se cobra (1436, Grau; TDE «cumplido por otra vía»). Tests en `backend/test_cowork.py`.
- **Si vuelve:** lo que no es comparable sale de la métrica con su motivo, y se dice.

### 14. La automatización que no hace lo que creemos

- **Síntoma:** la rutina dispara y no hace nada, o hace lo de antes.
- **Casos:**
  - Rutina de sesión nueva sin el repo (13/10).
  - Disparar a mano desde fuera abre otra sesión.
  - El texto de una rutina solo se edita desde su propia conversación: las de mantenimiento seguían en «3 grupos» (30/10).
- **Guardia:**
  - **El veredicto con prensa espera la crónica:** un pendiente que lleva prensa no entra hasta `prensa.ESPERA_CRONICA_H` desde el saque (1425: la corrida de las 20:12 de Lima no encontró la crónica de partidos de esa tarde); los demás entran apenas figuran terminados. Test en `backend/test_prensa.py`.
  - **Sesiones fijas** con `git pull` en cada disparo.
  - **Ids anotados** en docs/DEUDA.md (deudas 11 y 17).
  - **El texto manda poco:** el texto de la rutina solo apunta al skill y el skill del repo manda.
  - **La salida temprana vive en el skill, no en el texto** (11/11/2026, 1377): las rutinas de partes, veredictos y rehacer no se pueden editar desde el mantenimiento, así que el índice `corrida-sad/SKILL.md` pone la primera llamada de cada modo y la salida en una línea ANTES de leer el modo; con un texto viejo («invocá el skill y seguí el modo X») la corrida vacía igual sale barata. Lo cuida `test_arquitectura` 5-ter. El texto nuevo, para pegar, queda en `docs/DEUDA.md` punto 20.
  - **La cola no se llena de lo mismo:** el escaneo mira 48 h de jugados en tres pasadas por día; un hallazgo del mismo partido que ya se cerró sin parche (`dato_api` · `por_diseno` · `descartada`) vuelve en `yaClasificadas` y no se reabre (`incidencias.depositar`, 03/11/2026: Lommel–Gent, 1145 → 1159). Y del escaneo tampoco reabre el partido jugado ANTES del cierre de una `resuelta` de la misma causa (22/11/2026: los 18 once-tarde del 21/11 volvieron como 1494 con la 1492 ya resuelta por el PR #627): no dice que el parche no alcanzó; lo jugado después sí entra nuevo. Test en `backend/test_cowork.py`. Y se compara la lista ENTERA de partidos del hallazgo, no solo el primero (26/11/2026, 1513: `jev-caido` volvió como 1500, 1512 y 1513 con la causa ya agrupada en la #1468, porque el escaneo depositaba `fixtureId` = el primero y la ventana lo cambiaba): el depósito trae `fixtures`, se guardan todos, y queda en `yaClasificadas` solo si TODOS ya estaban en una cerrada de la causa; con uno nuevo entra. Test en `backend/test_cowork.py` (1513).
  - **El escaneo no juzga lo que la automatización todavía no intentó:** «sin cuotas» suena a menos de `SAD_REFRESCO_VENTANA_HORAS` − 1 del pitazo (`escaneo.HORAS_CUOTAS`, 06/11/2026, 1255): con 12 h depositaba partidos que el refresco de 6 h aún no había pedido. Test en `backend/test_sanciones.py`.
  - **Una decisión del usuario no se vuelve a pedir** (24/11/2026, 1484): `incidencias.causas` da por decidida la familia cuya resolución cita la decisión con su número («decidida por el usuario en la #1379», `_DECIDIDA_EN`), aunque la #1379 caiga en otra familia por las palabras del título; sin eso la 447 salía `recurrente` y el mantenimiento la volvía a subir. Test en `test_cowork` (3-ter).
- **Si vuelve:** cambiar el skill, no el texto de la rutina. Si hay que cambiar el texto, crear la rutina nueva y desactivar la vieja.

### 15. El nivel del motor medido con partidos de otra exigencia

- **Síntoma:** el 1X2 del motor favorece al débil con fiabilidad «alta».
- **Caso:** 860, Konyaspor 0-4 Galatasaray.
  - El motor dio 41 % al 14.º y 31 % al líder.
  - La ventana de 20 del nivel de Galatasaray traía 6 amistosos de pretemporada (Monza 0-2, Venezia 0-3, Villarreal 1-2) y 3 de Champions. En esa ventana sacaba 1,65 puntos por partido; en la liga, 2,44.
  - Lo salvó seguir al mercado.
  - **Medido después (30/10): los amistosos NO eran la causa.** Sin ellos el local queda en 40,8 %. El 41 % sale de un nivel que separaba a los dos por solo 0,26, menos de lo que vale jugar en casa (0,382 de μ = 0,55 de nivel). La localía tampoco es: la de la Süper Lig, medida por liga, es 0,479, de las del medio. La forma no entra al 1X2. La primera explicación («el nivel mal medido y la regresión castigan dos veces») se contó antes de medir y no se sostuvo.
- **Guardia:**
  - **Composición contada:** `backend/analisis/ventana_nivel.py` cuenta de qué está hecha la ventana de cada lado (`ventanaNivel` en `/predicciones`).
  - **Fiabilidad:** con 3+ amistosos baja `fiabilidadMu` a «media», con `porVentana` y la nota.
  - **La misma marca donde el nivel entra a otra cuenta** (10/11/2026, decisiones del usuario): la diferencia de nivel del reventón (`rival.aFavor`/`favorito` de `/burbujas`) lleva `nivelConAmistosos` (`ventana_nivel.marcar_rival`, 1104, Strasbourg con −3 por «rival muy favorito» y 6 amistosos) y `golesAcotados` el mismo `porVentana` (`goles._ventana`, que usa `fiabilidad_con_ventana`, 1108, Kasımpaşa–Beşiktaş). Ningún punto ni MODELO_GOLES se mueve. Tests en `backend/test_ventana_nivel.py`. Un cálculo nuevo que use la diferencia de nivel trae la marca de la ventana o no sale.
  - **Escaneo:** el chequeo informativo `nivel-con-amistosos`. Desde el 02/11/2026 también son informativos `sancion`, `sin-plantel` y `dt-sin-confirmar`: listas para el parte que, depositadas, se cerraban siempre por diseño (el ruido de la cola es una falla de la guardia).
  - **Medición:** `backend/backtest_nivel_ventana.py` (30/10, 9.191 partidos de prueba). Sacar los amistosos del nivel no mejora el 1X2; sacar también los internacionales lo empeora donde hay amistosos. Con 3+ amistosos el motor queda el doble de lejos del mercado (0,084 de log-loss contra 0,041): eso sostiene el aviso.
  - El motor no se toca sin esa medición y sin el visto bueno del usuario.
  - **Copa nacional:** ahí el 1X2 sale del mercado, no del motor; `pronosticoVsMotor` del recibo no avisa (trae `copaNacional` y `porque`) con la misma marca que las métricas (`escala.copas_nacionales`; 1359, Copa del Rey R128, `test_cowork`).
  - **La localía donde no hay visita** (10/11/2026, incidencia 1333, decisión del usuario: Nacional Potosí–Real Potosí en el Ugarte, 49 % local contra 37 % del mercado; Blooming–Oriente en el Tahuichi): `ventana_nivel.sede_compartida` mira en la base si los dos tienen la misma sede de local en la temporada (mismo `venue_id`, o el mismo nombre sin contradecir la ciudad) y `fiabilidadMu.sedeCompartida` lo avisa («alta» → «media»); chequeo informativo `sede-compartida` del escaneo. La fórmula no se toca: quitar la localía de μ en esos partidos espera la medición con `backtest_localia_liga` sobre los clásicos de sede compartida. Tests en `backend/test_ventana_nivel.py` y `backend/test_sanciones.py`.
  - **Las etiquetas del calendario, con la misma vara** (10/11/2026, incidencia 1362, Real Jaén «EN CRISIS» por tres copas perdidas con equipos de categoría superior entre 2023 y 2025 y un amistoso): las derrotas de EN CRISIS son las de `calendario.CRISIS_VENTANA_DIAS`, sin amistosos (`ventana_nivel.es_amistoso`) ni copas perdidas con un rival de categoría superior (`escala.relacion`). Test en `backend/test_calendario.py`.
  - **El plantel que la base no ve** (08/11/2026, incidencia 1332, Santa Fe–Pasto: 20 canteranos por un paro, solo la cuota se enteró): el chequeo `mercado-salto` del escaneo (se deposita) marca un 1X2 del mercado que se movió más de 25 puntos en 24 h; el hecho se busca en prensa.
  - **La base del año que el equipo ya dejó** (01/12/2026, incidencia 1545, Huesca–Girona de Copa del Rey: el Huesca bajó de Segunda a Primera Federación, que la base no sigue, y la escala lo daba «Segunda», misma base que el Girona, sin ESCALA-LIGAS): `escala._dejo_la_liga` saca de la base una liga que lleva `DEJO_MIN_PARTIDOS` terminados en `DEJO_DIAS` sin ningún partido del equipo (ni por jugarse); el equipo queda «fuera del padrón» con `dejoLaLiga`. En el receso la liga no juega y la regla no dice nada. Test 1545 en `backend/test_cowork.py`. La base de un equipo se cuenta SOLO en `escala.base_de`: `backend/test_arquitectura.py` (5-undecies) falla si otro módulo vuelve a contar las ligas de un equipo con `GROUP BY league_id`.
- **Si vuelve:** mirar `ventanaNivel` antes de creerle a una divergencia grande entre el motor y el mercado. Y la causa de un número del motor se mide (`/predicciones` trae μ, nivel y `unXDos.d`) antes de escribirla.

### 16. Una regla de clubes aplicada a una selección

- **Síntoma:** en un torneo de selecciones la app trata a la selección como un club: los convocados «juegan en otro equipo» (su club), las selecciones salen «recién ascendidas».
- **Casos:** 1395 (tabla F1 de los 10 partidos de la Nations League: Iker Álvarez «en Córdoba» para Andorra) y 1396 (`RECIEN_ASCENDIDO` a casi todas las selecciones de la Nations League 2026-27), 13/11/2026.
- **Causa:** la base no marca qué equipo es una selección y el nombre contra el país falla («Faroe Islands» contra «Faroe-Islands»).
- **Guardia:**
  - **Una lista:** es selección quien juega algún torneo de `extractor.TORNEOS_SELECCIONES` (`escala.es_seleccion`); un torneo de selecciones es `escala.torneos_selecciones()`.
  - El descanso del F2 (`jugadores._congestion`) saca solo los amistosos de CLUBES (`escala.AMISTOSOS_CLUBES`): el de una selección en la fecha FIFA es partido (1432, Malta con 43 días y eran 4; el DTP ya lo contaba). Test en `backend/test_cowork.py`.
  - `f1_base.juegan_en_otro` devuelve vacío para una selección, y del lado de un CLUB no cuenta como «otro equipo» la hoja con una selección (1444, 18/11: Ranos, del Tenerife, «en Armenia»; el filtro por nombre contra país no la veía): las dos puntas consultan `escala.es_seleccion`; `calendario._es_ascendido` no etiqueta ascenso en un torneo de selecciones. Tests en `backend/test_cowork.py` y `backend/test_calendario.py`.
  - `backend/test_arquitectura.py` (5-quinquies) verifica que las dos reglas consulten la lista.
- **Si vuelve:** la regla nueva que mira el club o la categoría consulta `escala.es_seleccion` antes, y se suma a la guardia de arquitectura.

