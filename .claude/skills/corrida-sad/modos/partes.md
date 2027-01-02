<!-- Modo `partes` de la corrida SAD. Lo carga SOLO la corrida de este modo (SKILL.md dice cuándo). Credenciales y reglas comunes: SKILL.md. -->

## Modo `partes` (antes del partido)

1. `GET $B/analisis/cowork/contrato` (manda sobre cualquier ejemplo) y
   `GET $B/analisis/cowork/latido` (qué quedó roto de ayer: decilo al final).
2. `GET $B/analisis/cowork/agenda?desdeAhora=true&horas=N&limite=30` con
   el TRAMO de esta corrida, que termina donde empieza la siguiente (cada
   tramo cae en su propia ventana de 5 h del plan; un fin de semana trae
   15-23 partidos por tramo y la meta es el 80 % del padrón). **El tope es
   30 por tramo desde el 25/10/2026** (el usuario subió el plan): un
   `limite` MENOR en el mensaje del disparo es de antes de esa fecha y se
   ignora —el texto de una rutina solo se cambia desde su propia
   conversación, y el del tramo 3 todavía dice `limite=20`—. N lo fija la
   HORA DE LIMA a la que corrés, aunque el disparo diga «24 h»:

   | Corrés entre (Lima) | Tramo | `horas` |
   |---|---|---|
   | 03:00 y 08:59 | 1 (hasta ~11:45) | 7 |
   | 09:00 y 13:59 | 2 (hasta ~16:00) | 6 |
   | 14:00 y 02:59 | 3 (hasta la madrugada) | 14 |

   Leé también `GET $B/analisis/cowork/espina/calibracion` UNA vez acá y
   guardala en `<scratchpad>/comun.json` (clave `espinaCalibracion`); a cada
   subagente le pasás la RUTA de ese archivo, no el contenido: que no la pida cada uno
   (incidencia 1206, cinco subagentes colgados de la misma llamada).
   Lo mismo con `GET $B/analisis/cowork/ciego/espejo` (24/11/2026, usuario:
   «sacar nuestras propias probabilidades y calibrarlas»): el historial del
   ciego SIN la casa —cada lectura del local y del visitante contra si ganó
   (`ganaLocal`, `ganaVisita`), lo que le dimos al elegido, el empate dicho
   contra el que hubo y sus `avisos`—. UNA vez acá: guardá `ganaLocal`,
   `ganaVisita`, `calibracion`, `empate` y `avisos` (no `ultimos`) en el mismo
   `<scratchpad>/comun.json` (clave `espejo`).
   Si el mensaje del disparo trae otros parámetros de agenda, mandan esos,
   salvo un `limite` menor que 30 (ver arriba).
   Usá la misma consulta en el paso 4 → la lista de trabajo es
   `porHacer` (lo ya depositado está en `yaHechos`: no se rehace). Un partido
   en `aRehacer` tiene un parte de OTRA fecha (aplazado o movido): va en
   `porHacer` y se rehace ENTERO, con la semana nueva —sin rehacerlo, el caso
   cae en cuarentena automática al cerrar el veredicto—. La `hora` de la
   fila es UTC: la de Lima viaja en `horaLima`/`fechaLima` (incidencia 1230),
   y con esa se fija la hora tope del encargo. Descartá
   los que arrancan en menos de 60 minutos: un parte no se escribe con el
   pitazo encima y JAMÁS después del pitazo.
2-bis. **Equipos con especialista** (02/12/2026): pedí UNA vez
   `GET $B/analisis/cowork/especialistas` y, en el encargo de cada partido,
   agregá «equipo con especialista: sí» si el local o el visitante está en
   `equipos`, y «equipo con especialista: no» en el resto. Con «sí», el
   subagente escribe además la voz del especialista de cada lado que lo tenga
   (un párrafo para el Ensayo; su encargo dice cómo).
3. **Un subagente por partido, en paralelo** (herramienta Agent, tipo
   `general-purpose`), **en tandas de a 8 como mucho** (decisión del usuario,
   10/11/2026, incidencia 1353: con ~20 subagentes leyendo a la vez el servidor
   respondió 502 durante 20-40 s; la tanda siguiente sale cuando vuelve la
   anterior; un POST que dio 502 puede haber guardado: GET antes de reintentar). Es la «sesión limpia por
   partido» del punto 3 del prompt: el contexto de un partido no contamina al
   otro. A cada uno le pasás el `fixtureId`, los dos equipos, la hora de
   inicio en Lima, la **hora tope** (inicio − 45 min), su fila de la agenda, si
   hay «equipo con especialista», la ruta del archivo común y esta orden,
   tal cual: «Leé ENTERO `.claude/skills/corrida-sad/modos/encargo-partes.md`
   y seguilo; es tu encargo». Nada más: el encargo no se copia.
3-bis. **El hincha único** (02/01/2027, EN PRUEBA; solo los partidos con
   «equipo con especialista: sí»): cuando vuelve el parte de un partido, un
   subagente aparte y chico, con el `fixtureId` y esta orden: «Leé ENTERO
   `.claude/skills/corrida-sad/modos/encargo-hincha.md` y seguilo; es tu
   encargo». No le cuentes nada del parte ni de su conclusión. Si falla, no se
   rehace: el parte no depende de él.
4. Al volver todos: `POST $B/analisis/cowork/xi/auto` (cierra los onces que
   ya estén; el ciclo en vivo del backend lo vuelve a hacer solo cuando salen
   las alineaciones). `GET …/agenda` de nuevo: `porHacer` tiene que
   haber quedado vacío salvo lo que se descartó a propósito.
5. Depositá lo roto como incidencias (`.claude/skills/corrida-sad/incidencias.md`). Respuesta final,
   tres líneas: partes depositados (fixtureId y partido),
   cuáles no y por qué, y qué se rompió (incluido lo que dijo el latido).

### Encargo de un partido

Vive en `.claude/skills/corrida-sad/modos/encargo-partes.md`. NO lo copies en el
mensaje al subagente ni lo leas vos: cada subagente lo lee entero (02/12/2026,
ahorro de tokens: copiado eran 12.000 caracteres de salida por partido, y
quedaban acumulados en tu contexto).

