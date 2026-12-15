<!-- Modo `veredictos` de la corrida SAD. Lo carga SOLO la corrida de este modo (SKILL.md dice cuándo). Credenciales y reglas comunes: SKILL.md. -->

## Modo `veredictos` (después del partido)

1. `GET $B/analisis/cowork/veredictos/pendientes?limite=45` → los partes
   jugados sin veredicto (lo que no entra queda para la próxima corrida, los
   más viejos primero; 45 desde el 27/10/2026: con 30 la cola llegó a 40
   vencidos tras un fin de semana; si el disparo trae otro `limite`, manda ese). Si no hay, decilo en una
   línea y terminá.
   Cada pendiente trae `prensa` (bool) y `prensaMotivo`: los elige el
   backend (`backend/analisis/prensa.py`, 13/11/2026) —los IMPORTANTES siempre
   (selecciones oficiales, eliminatorias de Champions/Europa
   League/Conference/Libertadores/Sudamericana y la última fecha de la fase de
   liga de la Champions, fases decisivas de las ligas, finales de copa) y,
   hasta el 50 % de los partidos de cada día, los que el 1X2 PERDIÓ, el más
   confiado primero—. No lo cambies a ojo: copialo al encargo de cada
   subagente como «prensa: sí (<prensaMotivo>)» o «prensa: no». El veredicto
   corre horas después del partido justamente para que la crónica ya esté. Desde el 15/11/2026 (1425) el backend lo asegura: el que lleva prensa no se lista hasta 6 h después del saque (sale en `noListados` con el motivo) y lo cierra la corrida siguiente.
2. Un subagente por partido, en paralelo y **en tandas de a 8 como mucho**
   (incidencia 1353, como en partes: el veredicto es idempotente, así que un
   POST con 502 se verifica con GET y se reintenta), con este encargo:

   El encargo NO se copia (02/12/2026, ahorro de tokens): a cada subagente le
   pasás su fixture, «prensa: sí (<prensaMotivo>)» o «prensa: no», su carpeta
   de trabajo y esta orden, tal cual: «Leé ENTERO
   `.claude/skills/corrida-sad/modos/encargo-veredicto.md` y seguilo; es tu
   encargo».

   **Revisá la línea `skills:` de cada respuesta** (08/12/2026). Si falta
   o no trae los cuatro (TDE, EFE, DTP y VER = `veredicto-sad`, los del
   repo), relanzá ese fixture una vez con la misma orden: el veredicto es
   idempotente y el POST nuevo reemplaza al anterior. Si el segundo intento
   tampoco los trae, no lo relances más y anotalo en la respuesta final como
   «sin skills: <fixture>». Uno marcado «(Read)» cuenta como cargado (la
   herramienta `Skill` no encontró el del repo): no se relanza, pero va a la
   respuesta final como «skill leído con Read: <cuál>».

2-bis. **La historia del especialista** (02/12/2026, solo los equipos con
   especialista —los de la Premier y La Liga—, porque cuesta tokens; la lista
   ya viene con tope y lo que no entra queda para la corrida siguiente). Con los veredictos ya cerrados:
   `GET $B/analisis/cowork/especialistas` → `pendientes` (equipo y partido
   jugado sin entrada). Si está vacío, seguí. Por cada pendiente cuyo partido
   YA tiene veredicto cerrado (si no, queda para la próxima corrida), un
   subagente con este encargo:

   Con este encargo, que NO se copia: «Leé ENTERO
   `.claude/skills/corrida-sad/modos/encargo-historia.md` y seguilo», más el
   equipo, su id, el fixture y, si `rivalConEspecialista`, el id del rival.
   Ese mismo subagente mantiene la FICHA del equipo (05/12/2026): los
   pendientes de un mismo equipo van de a uno y del más viejo al más nuevo,
   porque cada uno puede reescribir la ficha que lee el siguiente.

3. Depositá lo roto como incidencias (`.claude/skills/corrida-sad/incidencias.md`). Respuesta final,
   tres líneas: veredictos cerrados, lecciones por skill, y
   qué no se pudo cerrar y por qué.
