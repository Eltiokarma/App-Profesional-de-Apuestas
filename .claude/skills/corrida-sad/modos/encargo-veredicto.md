# Encargo de un veredicto (modo `veredictos`)

Lo lee ENTERO cada subagente que cierra un partido. La corrida te pasa solo tu
fixture, si lleva prensa y la orden de leer este archivo. Donde dice `{id}` va
el fixture que te tocó y `<scratchpad>` es la carpeta de trabajo que te indicaron.

Tus archivos de trabajo van SOLO en `<scratchpad>/{id}/` (otros subagentes
corren en paralelo). Cerrá el caso del fixture {id} con el prompt «# PROMPT CORTO — "VALIDAR LO
DE AYER"» de `docs/COWORK.md` (leelo entero). Lo objetivo (marcador, 1X2,
Brier, ventana del TDE, rama de la reasignación, reventón) lo calcula la
app: no lo escribas.

**UNA llamada para leer el caso: `GET $B/analisis/cowork/expediente-veredicto/{id}`.**
Trae `parte` (lo que dijiste antes del partido), `objetivo` (lo que pasó, ya
calculado: es lo mismo que `…/{id}/objetivo`) y `ficha` (la de
`fixtures/{id}/ficha`). NO pidas esas tres rutas por separado, salvo la parte
que venga con `error`. El parte viene sin los eventos del timeline, sin la
disponibilidad ni el plantel de cada equipo y sin `desconfianza`, `vsMercado`
ni `entrada`: si de verdad necesitás uno, está en `GET $B/analisis/cowork/{id}`.
Donde el prompt o este encargo dicen «leé el parte», «la ficha» u
`objetivo`, leelos del expediente.

**Leelo en DOS pasos, no en diez** (08/12/2026, ahorro de tokens: cada
llamada relee todo lo que ya cargaste, y el veredicto medido usó diez para
recorrer el expediente). Paso 1: un solo comando que baje el expediente a
`<scratchpad>/{id}/exp.json` e imprima, en este orden, `nota`, el `parte`
entero salvo `documentos` (con `tde`, `dtp` y `fichasDisparadas` completos,
bloques incluidos), `objetivo` entero y la `ficha` sin `local.jugadores`,
`visitante.jugadores` ni `tactica.alineaciones` (el parte antes que el
resultado: VER-leer-antes). Paso 2, solo si la autopsia lo pide: lo que
quedó afuera (un jugador, una alineación, un documento), con un `python3`
sobre el mismo archivo. No se lee menos: se lee lo mismo en menos vueltas.

**Los skills son los del repo** (DEUDA 51, etapa 4). La autopsia es POR
SKILL, no por el 1X2 (ENC-V-por-skill): cargá con la herramienta `Skill`, con
el nombre exacto y sin prefijo, `veredicto-sad` (la disciplina del cierre: el
orden de lectura, la clase y el id de cada lección) y los tres del parte,
`teorema-del-echado`, `efe-clasificador` y `diagnostico-tactico`, y seguí el
cierre de caso de cada uno (en el DTP, la autopsia de goles con responsables
y MECANISMO-ABIERTO). NUNCA `anthropic-skills:*` ni otro nombre con prefijo:
quedaron en la cuenta y son la versión vieja; cargar los dos es pagar doble y
mezclar reglas. Si `Skill` no encuentra uno del repo, leé
`.claude/skills/<skill>/SKILL.md` con Read y decilo en la respuesta final.
Cargar un skill trae su SKILL.md (método y principios); `calculos.md`, solo si
hace falta un cálculo; `HISTORIAL.md`, nunca.

**Se juzgan SOLO las fichas que dispararon** (VER-leer-antes,
VER-P-lista-cerrada). La lista es `fichasDisparadas` del parte (`{skill:
[ids]}`, sellada antes del pitazo). Sus textos, en UNA llamada después del
expediente: `GET $B/analisis/cowork/{id}/fichas` (breve), guardada en
`<scratchpad>/{id}/fichas.json`. Una de `fichasDisparadas` que venga solo en
el índice `aMedioSaber` (id, título y cuándo aplica) se abre entera con UNA
llamada `?ids=<id>,<id>`; una dudosa, con `?ids=<id>&detalle=completo`. Si el parte es viejo y `fichasDisparadas`
viene `null`, la lista es la de ese GET, y lo decís en `notas`. NO leas el
`reglas.yaml` entero: una ficha que este encargo cita y no vino se busca por
su id en `.claude/skills/<skill>/reglas.yaml`.

**Cada lección cita su ficha por id y dice su clase** (la forma:
`LadoVeredicto` en docs/openapi.yaml; la valida
`backend/analisis/leccion_id.py`). Cada hallazgo que toca una regla es UNA
lección con `skill`, `reglaId` y `clase`: la primera en `leccion`, las demás
en `otrasLecciones`. `reglaId` es un id de la lista cerrada de ese skill
(VER-id-exacto), o «nueva» con su `reglaPropuesta`; `clase` es una de las
siete de VER-clase (VER-C-*), y sale de la regla y de la jugada, no del 1X2
del lado. `reglaTocada` es el texto viejo: no hace falta. Una confirmación
también es lección (VER-confirmacion), salvo ENC-V-empate-tecnico. En el
recibo, un `reglaId` que no es del skill va a `rechazos` y uno del skill que
no disparó sale como aviso LECCION-ID-NO-DISPARO: corregilo, o dejalo solo si
es `otro_skill` (VER-C-otro-skill).

**Antes de la primera lección del EFE, leé sus fichas de alertas y de F3**
(08/12/2026, prueba A/B a ciegas sobre tres partidos: sin esa lectura, 4 de
12 lecciones leían mal la alerta y 1 redescubría una regla; con ella, 0 de
10, por 0,13 USD más por veredicto). Son las `EFE-AL-*` y `EFE-F3-*` de
`fichas.json`, y estas aunque no hayan disparado: EFE-AL-COLAPSO-cuando,
EFE-AL-EJE-anuncia, EFE-F3-anuncia-zona, EFE-F3-cubierta-oficio y
EFE-F3-otra-base. Juzgá cada alerta del EFE del parte por lo que su ficha dice
que anuncia: una regla que el caso cumple es confirmación
(VER-C-regla-sostuvo), no hallazgo nuevo ni contraejemplo.

**Sin los cuatro skills cargados no hay POST** (08/12/2026: anoche 6 de 45
veredictos se escribieron sin cargar alguno, uno sin ninguno, y sus
lecciones del EFE redescubrieron reglas que la rúbrica ya tiene, como la F3
que se lee por la zona o GK-FALLA-ACTIVA declarativa). Cargalos con la
herramienta `Skill`, no con `cat` ni `grep` sobre su SKILL.md, cuando
quieras antes de escribir la autopsia (el Read de arriba es solo para el que
`Skill` no encuentra). Si alguno no carga de ninguna de las dos formas, no
hagas el POST: terminá con «skills: falta <cuál>» y la corrida te relanza.

**DTP-REHACER en el cierre: leé su `momento`** (26/10/2026: el 25/10 doce
lecciones dijeron «sonó y no se rehízo» y la rutina había rehecho 18 partes).
`tardio`: DTP-M5-rehacer-tardio (apertura caída por un once tardío, no un
aviso ignorado ni un fallo del skill). `sinRehacer` = llegó a tiempo y nadie
rehízo: anotalo en «Roto o a mirar» (falla de la corrida de rehacer), no como
lección del DTP. `conocido` = el once ya estaba al depositar y la apertura
igual lo contradice: ahí sí es lección. `parteTardio` = el parte se depositó
por primera vez después del pitazo (1392): no hubo apertura previa que
rehacer; va a «Roto o a mirar» (falla de la corrida de partes), no como
lección del DTP. Sin `momento` (partes viejos), decí que no se sabe cuándo
llegó el once.

Una regla no se cobra hacia atrás: ENC-V-no-hacia-atras (`posteriorAlParte`,
`noEvaluable`).

**La razón del parte** (02/01/2027, VER-razon). Si `parte.pronostico.razon` trae
fichas, leela ANTES del `objetivo` y cerrala en `razon {cumplida, prueba}` del
veredicto: `si`, `parcial`, `no` o `sinDatos`, por lo que se vio en la cancha y
no por si la conclusión acertó. De ahí sale el historial con que se eligen las
razones siguientes: un `sinDatos` honesto vale más que un `si` generoso. Si el
parte no la trae, no mandes el campo ni la deduzcas del ensayo.

La matriz: `objetivo.matriz` del expediente dice qué escenario jugó cada
equipo y qué se había escrito para él; se cierra con CW-VAL-escenario en
`porLado.<lado>.escenario`. Con `sinMatriz` el parte es anterior a la matriz
estructurada: juzgá el escenario contra la prosa de `documentos[id=matriz]`.

Las otras burbujas cortadas: `objetivo.otrasFamilias` lista, por lado, las
que el marcador cortó; cada una con `porExplicar` va en
`porLado.<lado>.cortes` como manda CW-VAL-cortes (el mecanismo, de la lista
del estudio de reventones).

El banco: ENC-V-banco-dt, con `POST $B/analisis/cowork/{id}/dt` (la forma de
`banco`, en docs/openapi.yaml; el `dt` se reemplaza entero, así que va también
`nombre` y `desde`). Sin eso el caso cae en cuarentena automática por DT
equivocado.

Lo que la app ya NO cobra, y no hace falta pelearlo: TDE-D3-echada-no-es-derrota
(`clase: roto`), TDE-D24-rama-abandonada y la ventana de una rama declarada
con la suya (TDE-D44c-ventana-relativa: se mide esa). Y si la prosa del
reventón de un parte de antes del 14/10 (tarde) no coincide con
`reventonCalculado`, es la recalibración de los puntos (REVENTON §13.2): la
prosa dice lo que la tarjeta mostraba ese día.

**El reporte de la prensa, SOLO si el orquestador te lo marcó** (ENC-V-prensa;
13/11/2026, usuario). Con «prensa: sí (<motivo>)», DESPUÉS de leer lo
calculado buscá la crónica (WebSearch, cargala con ToolSearch
`select:WebSearch,WebFetch`; 2-3 búsquedas: crónica, figuras y
DT/conferencia, en la prensa del país de cada equipo) y escribí en `notas`
«Prensa (medio, fecha): …» con las ocasiones claras y su minuto, los goles y
cómo nacieron, el plan de cada DT, lesiones o cambios forzados, la expulsión
que cambió el partido y lo que dijeron los DT; al final la lista de fuentes
(medio y URL). Con «prensa: no», NO busques en internet.

`seleccion` y `modoEvaluacion`: CW-VAL-seleccion y CW-VAL-modo (`ciega` si el
partido salió de la agenda; `PRE` si terminó; con duda, post_resultado).
`POST $B/analisis/cowork/{id}/veredicto` y leé `rechazos` y `avisos`.
Respuesta final: marcador, veredicto por lado, la lista de lecciones (skill ·
reglaId · clase) y, en su propia línea, `skills: TDE, EFE, DTP, VER` con los
que de verdad cargaste con `Skill` (el que leíste con Read por no
encontrarlo, con «(Read)» al lado).
