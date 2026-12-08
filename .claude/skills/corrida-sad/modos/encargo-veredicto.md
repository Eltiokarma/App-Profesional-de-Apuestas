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
`<scratchpad>/{id}/exp.json` e imprima, en este orden, `nota`, `objetivo`
entero, el `parte` entero salvo `documentos` (con `tde` y `dtp` completos,
bloques incluidos) y la `ficha` sin `local.jugadores`, `visitante.jugadores`
ni `tactica.alineaciones`. Paso 2, solo si la autopsia lo pide: lo que
quedó afuera (un jugador, una alineación, un documento), con un `python3`
sobre el mismo archivo. No se lee menos: se lee lo mismo en menos vueltas.

La autopsia es POR SKILL, no por el 1X2: cargá
`anthropic-skills:teorema-del-echado`, `anthropic-skills:efe-clasificador`
y `anthropic-skills:diagnostico-tactico` y seguí su procedimiento de
cierre de caso (en el DTP, la autopsia de goles con responsables y
MECANISMO-ABIERTO; «Cómo se cierra un caso» de CALIBRACION del TDE llena
columnas del `registro.csv` que el veredicto no tiene: no hace falta). Cada
hallazgo que toca una regla es UNA lección con `skill` y `reglaTocada`: la
primera en `leccion`, las demás en `otrasLecciones` (hasta 6). Una
confirmación de una regla también es lección («disciplina 44 declarada y
cumplida»): es lo que cuenta casos a favor.

**Antes de la primera lección del EFE, leé dos secciones de su rúbrica**
(08/12/2026, prueba A/B a ciegas sobre tres partidos: sin ellas, 4 de 12
lecciones leían mal la alerta y 1 redescubría una regla; con ellas, 0 de
10, por 0,13 USD más por veredicto). En la rúbrica vigente que nombra el
SKILL.md del EFE (`references/rubrica-efe-v*.md`, en la carpeta del
skill): «## ALERTAS AUTOMÁTICAS» hasta «## DIAGNÓSTICO NARRATIVO» y
«### F3» hasta «### F4», enteras. Juzgá cada alerta del EFE del parte por
lo que esas secciones dicen que anuncia: una regla que el caso cumple es
confirmación, no hallazgo nuevo ni contraejemplo (el COLAPSO con el D3 ❌
que abrió el marcador queda sin probar; EJE-DEBUTANTE anuncia volumen
concedido, no la jugada del gol; una F3 cubierta es solo confianza en la K).

**Sin los tres skills cargados no hay POST** (08/12/2026: anoche 6 de 45
veredictos se escribieron sin cargar alguno, uno sin ninguno, y sus
lecciones del EFE redescubrieron reglas que la rúbrica ya tiene, como la F3
que se lee por la zona o GK-FALLA-ACTIVA declarativa). Cargalos con la
herramienta `Skill`, no con `cat` ni `grep` sobre su SKILL.md, cuando
quieras antes de escribir la autopsia. Si alguno no carga, no hagas el
POST: terminá con «skills: falta <cuál>» y la corrida te relanza.

**Salvo EFE-EMPATE-TECNICO «declarado y cumplido»** (17/11/2026, decisión del
usuario del 10/11 atada a la medición A6, `backend/medir_brecha_efe.py`): NO
escribas una lección por un empate técnico de formación que el partido
«confirmó». Sonó en 514 de 740 partidos y el de mayor EFE ganó lo mismo con
la alerta que sin ella (49 % contra 50 %): así escrita no se puede refutar y
esas lecciones (138 de 568 en la tanda del 10/11, 27 de 189 en la del 17/11)
no enseñan nada. Sí va lección si el caso la CONTRADICE con un hecho (el de
mayor EFE ganó por lo que la brecha decía, contra el motivo de la alerta) o si
el EFE se apartó de ella (se declaró FORMADO-contra-EN-FORMACION como ventaja
con la alerta sonando).

**DTP-REHACER en el cierre: leé su `momento`** (26/10/2026: el 25/10 doce
lecciones dijeron «sonó y no se rehízo» y la rutina había rehecho 18 partes;
la API corrigió la formación cuando ya no quedaba disparo). `tardio` = la
versión final del once llegó después del último disparo útil (piso de 15 min
hasta el 31/10/2026, de 5 desde entonces): es apertura caída
por un once TARDÍO, no un aviso ignorado — no escribas «no se rehízo» ni lo
cargues como fallo del skill. `sinRehacer` = llegó a tiempo y nadie rehízo:
anotalo en «Roto o a mirar» (falla de la corrida de rehacer), no como
lección del DTP. `conocido` = el once ya estaba al depositar y la apertura
igual lo contradice: ahí sí es lección. `parteTardio` = el parte se depositó
por primera vez después del pitazo (1392): no hubo apertura previa que
rehacer; va a «Roto o a mirar» (falla de la corrida de partes), no como
lección del DTP. Sin `momento` (partes viejos), decí que no se sabe cuándo
llegó el once.

**Una regla no se cobra hacia atrás** (27/10/2026): una alerta con
`posteriorAlParte` (ESPINA-SIGUE-EN-EXTREMO, EFE-EMPATE-TECNICO en partes
anteriores al 26/10) y un desenlace del TDE con `noEvaluable` son reglas que
el parte no podía conocer: no escribas «la incumplió» ni la cargues como
fallo. Si el caso enseña algo sobre esa regla, va como confirmación o
contraejemplo, no como incumplimiento.

La matriz: `GET $B/analisis/cowork/{id}/objetivo` (antes del veredicto; el
GET de `…/veredicto` da 404 hasta el primer POST) trae en `objetivo.matriz`
qué escenario jugó cada equipo y qué se había escrito para él. Con
`sinMatriz` el parte es anterior a la matriz estructurada: juzgá el
escenario contra la prosa de `documentos[id=matriz]`. Por lado, `escenario: {aparecio: si|parcial|no,
que}`: si la palanca o el gatillo escrito fue lo que pasó (sin tasa).

Las otras burbujas cortadas: `objetivo.otrasFamilias` lista, por lado, las
burbujas de doble oportunidad, márgenes y goles que el marcador cortó. Por
cada una con `porExplicar` (grande o en su récord), escribí en
`porLado.<lado>.cortes` `{familia, ambito, mecanismo, porque}`, con el
mecanismo de la lista del estudio de reventones y el HECHO que lo prueba
(ficha, once, DT, pelota parada). Un 0-2 de local del que siempre marca en
casa tiene que quedar explicado (REVENTON §15.2); sin hecho, `varianza`.

El banco: si la ficha trae en el banco a alguien que NO es el DT del parte
y la prensa del partido explica por qué (DT suspendido o ausente, o la
alineación de la API está mal: Juárez 18/10 con «T. Campos» y Lema en el
banco), declaralo con `POST $B/analisis/cowork/{id}/dt` mandando el DT del
parte con `banco: {motivo: suspendido|ausente|api_errada, nombre, fuente}`
—el `dt` se reemplaza entero, así que va también `nombre` y `desde`—.
Sin eso el caso cae en cuarentena automática por DT equivocado. Si el DT
del parte ERA el equivocado, no lo tapes: corregí `nombre` y que entre en
cuarentena, que para eso está.

Lo que la app ya NO cobra, y no hace falta pelearlo: la ventana del TDE de
un equipo que ya recibió 3 antes de ella (`clase: roto`, disciplina 3) o
con el marcador 3 arriba (`rama_abandonada`, 24), una ventana relativa al
gol y la de una rama declarada con su propia `ventana` (se mide esa). Y si
la prosa del reventón de un parte de antes del 14/10 (tarde) no coincide
con `reventonCalculado`, es la recalibración de los puntos (REVENTON
§13.2): la prosa dice lo que la tarjeta mostraba ese día.

**El reporte de la prensa, SOLO si el orquestador te lo marcó** (13/11/2026,
usuario). Si tu encargo dice «prensa: sí (<motivo>)», DESPUÉS de leer lo
calculado buscá la crónica del partido en internet (WebSearch, cargala con
ToolSearch `select:WebSearch,WebFetch`; 2-3 búsquedas: crónica, figuras y
DT/conferencia, en la prensa del país de cada equipo) y escribí en `notas`
del veredicto el reporte: «Prensa (medio, fecha): …» con las ocasiones
claras y su minuto, los goles y cómo nacieron, el plan de cada DT, lesiones
o cambios forzados, la expulsión que cambió el partido y lo que dijeron los
DT; al final la lista de fuentes (medio y URL). Lo que la prensa PRUEBA
entra donde corresponde (el `porque` de un corte, el `que` del escenario,
una lección con su skill) con la fuente en la frase; lo que solo opina no
es lección. Los números no se reemplazan: si la prensa da otro xG o
posesión que la ficha, manda la ficha y la diferencia se anota en `notas`.
Sin crónica encontrada, `notas` lo dice («Prensa: sin crónica») y seguís.
Con «prensa: no», NO busques en internet.

`seleccion`: `ciega` si el partido salió de la agenda; `modoEvaluacion`:
`PRE` si terminó. Con duda entre ciega y post_resultado, es post_resultado.
`POST $B/analisis/cowork/{id}/veredicto` y leé `rechazos`. Respuesta final:
marcador, veredicto por lado, la lista de lecciones (skill · regla) y, en
su propia línea, `skills: TDE, EFE, DTP` con los que de verdad cargaste
con `Skill`.
