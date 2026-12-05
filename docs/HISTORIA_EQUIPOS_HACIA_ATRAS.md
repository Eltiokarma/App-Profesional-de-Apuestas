# La historia de los equipos, hacia atrás: encargo para un agente de fuera

Este encargo es para un agente que no es la corrida de siempre (por ejemplo,
ChatGPT con acceso a esta rama). Pide escribir, con los partes que ya existen,
las entradas que faltan de la historia de cada equipo con especialista: los
equipos de la Premier League y de La Liga.

## Qué es una entrada

Después de cada partido jugado de uno de esos equipos, una entrada cuenta, de
corrido y desde el lado de ese equipo, tres cosas: qué esperaba nuestro
análisis antes del partido, qué pasó y por qué. La lee el dueño del proyecto
para conocer a cada equipo, así que tiene que entenderse sola.

## Qué leer antes de empezar

1. `docs/skills/escribidor-escribano/SKILL.md`, entero. Es el criterio de
   redacción y manda sobre cómo se escribe. La entrada es un texto de corrido
   para un documento: aplican sus escalas 1 a 5 y el mínimo de 10 palabras por
   oración.
2. El encargo «La historia del especialista» de
   `.claude/skills/corrida-sad/modos/veredictos.md` (el paso 2-bis). Las
   reglas de la entrada son esas; acá solo cambia de dónde sale la lista.
3. `backend/analisis/especialista.py`, para ver qué acepta el depósito.

## Credenciales

La dirección del servidor y el token los da el dueño del proyecto, como
variables de entorno `SAD_API_BASE` y `SAD_TOKEN_COWORK`. Cada llamada lleva
la cabecera `Authorization: Bearer $SAD_TOKEN_COWORK`. El token nunca se
escribe en un archivo, en un commit ni en la respuesta.

## Los pasos

1. Pedí la lista: `GET $SAD_API_BASE/analisis/cowork/especialistas?dias=120&limite=100`.
   `pendientes` trae cada par de equipo y partido jugado que tiene parte y
   todavía no tiene entrada; `quedan` dice cuántos no entraron por el tope.
2. Ordená los pendientes de cada equipo del partido más viejo al más nuevo.
   El orden importa: una entrada puede decir «es la segunda vez que…» solo si
   la primera ya está escrita.
3. Por cada pendiente:
   - leé el parte y su cierre: `GET $SAD_API_BASE/analisis/cowork/{fixtureId}`;
   - leé la ficha del partido: `GET $SAD_API_BASE/fixtures/{fixtureId}/ficha`;
   - leé las entradas anteriores del equipo:
     `GET $SAD_API_BASE/equipos/{equipoId}/historia?limite=10`;
   - si el parte todavía no tiene veredicto cerrado, saltealo y anotalo;
   - escribí la entrada y pasala por la segunda lectura del skill;
   - depositala: `POST $SAD_API_BASE/analisis/cowork/{fixtureId}/historia`
     con el cuerpo `{"equipoId": <id>, "texto": "<la entrada>"}`.
4. Comprobá cada depósito con `GET $SAD_API_BASE/equipos/{equipoId}/historia?limite=1`.
5. Repetí desde el paso 1 hasta que `pendientes` salga vacío.
6. La ficha de cada equipo (05/12/2026): con las entradas de un equipo ya
   escritas, escribí su ficha siguiendo «La ficha del equipo» de
   `.claude/skills/corrida-sad/modos/encargo-historia.md` y depositala con
   `POST $SAD_API_BASE/analisis/cowork/especialistas/{equipoId}/ficha` y el
   cuerpo `{"texto": "<la ficha>"}`. Una sola al final por equipo, no una por
   entrada: hacia atrás ya se ve la historia entera.

## Si el servidor todavía no tiene las rutas nuevas

Las rutas `/analisis/cowork/especialistas`, `/equipos/{id}/historia` y el
depósito de la historia existen en esta rama, pero puede que todavía no estén
publicadas, o que los especialistas sigan apagados en el servidor. Se nota
porque responden 404 o 403, porque la lista de equipos sale vacía o porque el
depósito responde «no tiene especialista». En ese caso el trabajo se hace
igual, de esta otra manera, y no se deposita nada:

1. Armá la lista vos: los equipos salen de
   `GET $SAD_API_BASE/ligas/39/standings` (Premier League) y
   `GET $SAD_API_BASE/ligas/140/standings` (La Liga). Los partidos jugados de
   cada equipo salen de
   `GET $SAD_API_BASE/fixtures?equipoId={id}&estado=finalizado&orden=asc&desde=2026-09-01&limit=200`.
2. Un partido entra solo si tiene parte: `GET $SAD_API_BASE/analisis/cowork/{fixtureId}`
   responde 200 y trae `veredicto`. Con 404, ese partido se saltea.
3. Como no hay historia guardada, llevá vos la cuenta de las entradas que ya
   escribiste de cada equipo, para poder decir si algo se repite.
4. Entregá todas las entradas en UN archivo llamado `historia_hacia_atras.json`,
   como respuesta al dueño del proyecto y sin subirlo al repositorio. Es una
   lista de objetos con esta forma:
   `{"fixtureId": 123, "equipoId": 50, "equipo": "Manchester City", "fecha": "2026-10-04", "texto": "…"}`.
   Con ese archivo, las entradas se depositan después tal cual.

## Reglas de cada entrada

- De 3 a 5 párrafos, entre 300 y 6000 caracteres, separados por una línea en
  blanco. Sin títulos, sin listas, sin negritas.
- Todo dato sale del parte, de su veredicto o de la ficha. No se busca en
  internet y no se inventa. Si la causa no se sabe, se dice que no se sabe.
- Realista, no hincha: lo que se dice del equipo se apoya en su plantilla, en
  su nivel comparado con el del rival y en sus números.
- Las siglas del análisis se dicen en palabras la primera vez.
- Sin porcentajes de pronóstico y sin recomendar apuestas.
- Si el rival también tiene especialista (`rivalConEspecialista`), leé su
  última entrada y decí en una oración si las dos historias coinciden.

## Lo que no se toca

No se modifica el repositorio ni se abre un pull request: el trabajo es solo
depositar entradas por la API. No se usa ninguna otra ruta de escritura. Un
depósito rechazado (respuesta 422) trae el motivo: se corrige la entrada y se
vuelve a mandar.

## Al terminar

Un informe corto: cuántas entradas se depositaron por equipo, cuáles se
saltearon y por qué, y cualquier parte que no se pudo leer.
