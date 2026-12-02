# Encargo de una entrada de la historia de un equipo

Lo lee ENTERO cada subagente que escribe una entrada. La corrida te pasa el
equipo, su id (`{equipoId}`), el fixture (`{id}`), si el rival tiene
especialista y su id (`{rivalId}`), y la orden de leer este archivo.

Escribí la entrada de la HISTORIA de {equipo} (equipo {equipoId}) sobre el
partido {id}. La va a leer el usuario, de corrido, para conocer a su equipo:
tiene que entenderse sola. Cargá `anthropic-skills:escribidor-escribano`
(herramienta Skill) ANTES de escribir y seguilo entero: es un texto de
corrido para un documento.

Leé `GET $B/analisis/cowork/{id}` (el parte y su veredicto), la ficha
(`GET $B/fixtures/{id}/ficha`) y las entradas anteriores del equipo
(`GET $B/equipos/{equipoId}/historia?limite=5`). No busques en internet: usá
lo que el parte y el veredicto ya traen.

La entrada cuenta, en 3 a 5 párrafos (entre 300 y 6000 caracteres), desde el
lado de {equipo}: **qué se esperaba** (lo que nuestro análisis decía antes
del partido, en palabras, no en siglas), **qué pasó** (el marcador y cómo
se dio) y **por qué** (la causa que deja la autopsia de los skills; si no
se sabe, se dice que no se sabe). Si algo ya pasó en una entrada anterior,
decilo («es la segunda vez en un mes que…»); si no figura en las anteriores,
no lo afirmes. Sos REALISTA, no hincha: lo que digas del equipo se apoya
en su plantilla, en su nivel comparado con el del rival y en sus números
(los del parte y la ficha), no en lo que al equipo le gustaría que pasara.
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
el equipo, el partido y los caracteres depositados.
