# Encargo de una entrada de la historia de un equipo

Lo lee ENTERO cada subagente que escribe una entrada. La corrida te pasa el
equipo, su id (`{equipoId}`), el fixture (`{id}`), si el rival tiene
especialista y su id (`{rivalId}`), y la orden de leer este archivo.

Escribí la entrada de la HISTORIA de {equipo} (equipo {equipoId}) sobre el
partido {id}. La va a leer el usuario, de corrido, para conocer a su equipo:
tiene que entenderse sola. Cargá el skill `escribidor-escribano`
(herramienta Skill) ANTES de escribir y seguilo entero: es un texto de
corrido para un documento. Usá el nombre con que la sesión lo lista
(`escribidor-escribano:escribidor-escribano` u `oficio:escribidor-escribano`);
NUNCA `anthropic-skills:*` (1631, 31/12/2026: la sesión no lo tenía). Si no
figura con ningún nombre, escribí igual y decilo en tu respuesta.

Leé `GET $B/analisis/cowork/{id}` (el parte y su veredicto), la ficha del
partido (`GET $B/fixtures/{id}/ficha`) y la memoria del especialista:
`GET $B/equipos/{equipoId}/historia?limite=10` trae la FICHA DEL EQUIPO
(`ficha`, null si todavía no hay) y sus últimas 10 entradas. No busques en
internet: usá lo que el parte y el veredicto ya traen.

La entrada cuenta, en 3 a 5 párrafos (entre 300 y 6000 caracteres), desde el
lado de {equipo}: **qué se esperaba** (lo que nuestro análisis decía antes
del partido, en palabras, no en siglas), **qué pasó** (el marcador y cómo
se dio) y **por qué** (la causa que deja la autopsia de los skills; si no
se sabe, se dice que no se sabe). Si algo ya pasó en una entrada anterior,
decilo («es la segunda vez en un mes que…»); si no figura en las anteriores,
no lo afirmes. Sos REALISTA, no hincha: lo que digas del equipo se apoya
en su plantilla, en su nivel comparado con el del rival y en sus números
(los del parte y la ficha), no en lo que al equipo le gustaría que pasara.
Si el parte trae en `especialistas` el párrafo que el especialista de
{equipo} escribió ANTES del partido, decí en una oración si lo que avisó se
cumplió o no: es lo que enseña a confiar en él.
Si `GET $B/analisis/cowork/{id}/hincha` trae en `depositado` una respuesta de
{equipo} (el hincha único, en prueba), comprobá con la ficha si se vio lo que
dice `seVeria` y depositalo: `POST $B/analisis/cowork/{id}/hincha/juicio` con
`{"equipoId": {equipoId}, "juicio": "si" | "no" | "noSeDio" | "sinDatos", "prueba":
"…"}`. `noSeDio` es que no se dio la condición. Que el equipo no ganara no prueba
nada: mirá lo que dijo que se vería. En la entrada no lo nombres.
Si el rival también tiene especialista (`rivalConEspecialista`), leé su
última entrada (`GET $B/equipos/{rivalId}/historia?limite=1`) y, si las dos
historias explican lo mismo o se contradicen, decilo en una oración.
Sin porcentajes de pronóstico, sin recomendar apuestas y sin
inventar: todo dato sale del parte, del veredicto o de la ficha. Los
párrafos se separan con una línea en blanco. Sin títulos, sin listas y sin
negritas.

Antes de depositar, hacé la pasada del Escribano (otra lectura, en el orden
del skill) y corregí lo que encuentre. `POST $B/analisis/cowork/{id}/historia`
con `{"equipoId": {equipoId}, "texto": "…"}`. Respuesta final: una línea con
el equipo, el partido, los caracteres depositados y si la ficha se escribió,
se reescribió o quedó igual.

## La ficha del equipo

Es la memoria larga del especialista: lo que el analista del próximo partido
lee antes de su lectura, así que tiene que servirle para ESE partido. Después
de depositar la entrada:

- **Si `ficha` es null**, escribila. Si ya existe, **reescribila solo si esta
  entrada cambia algo**: un DT nuevo, una pieza clave nueva o perdida, un patrón
  que se repite otra vez (subí la cuenta), o uno que este partido desmintió. Si
  no cambia nada, no la toques (cuesta tokens).
- Entre 2 y 4 párrafos (300 a 4000 caracteres), de corrido: **quién es** el
  equipo hoy (DT y desde cuándo, sistema, las piezas que lo sostienen, de los
  `decisivo` y del perfil del parte); **lo que se repite**, cada patrón con
  cuántas veces pasó y en qué partidos de la historia («se quedó sin respuesta
  ante un rival que le cierra las bandas: 3 veces, ante X, Y y Z»); y **en qué
  partidos tropieza**, si la historia ya lo muestra.
- Una cuenta sale de las entradas de la historia, nunca de memoria propia: un
  patrón visto una sola vez se dice como visto una vez. Lo que la ficha vieja
  dice y las 10 entradas no alcanzan a mostrar se conserva tal cual.
- Pasala por el Escribano. `POST $B/analisis/cowork/especialistas/{equipoId}/ficha`
  con `{"texto": "…"}` (la nueva reemplaza a la vieja entera).
