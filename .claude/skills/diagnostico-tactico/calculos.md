# Cálculos y referencias del DTP

Lo que calcula la app y lo que el analista consulta como tabla. El analista no vuelve a estimar lo que está acá: lo toma del lugar que se indica. Cuando un cálculo todavía es manual, se dice qué falta en la app.

## DTP-CAD-anterior · Qué es «partido anterior»

Es el último partido terminado del mismo equipo foco, sin importar la competición. Lo calcula `insumos_equipo` en `backend/analisis/dtp_cowork.py` y lo entrega en los insumos del DTP (`GET …/analisis/cowork/dtp/{id}`) como `partidoAnterior`, junto con `aperturaPrevia` y `cierreContra`. Sin partido anterior en la base, los insumos lo dicen en `faltan` y el DTP abre sin cierre (`DTP-CAD-sin-anterior`).

## DTP-CHK-tabla · Las seis preguntas del checklist del bloque rival

Se responden antes de dar cualquier número de minutos de vida útil, sobre el bloque del rival del foco. Cada respuesta va en `m2.checklistBloqueRival.{p1..p6}`, con `casoP6` y `notas`; un valor fuera de la lista se guarda como «sin dato» y figura en `rechazos`.

| N.º | Pregunta | Lado improvisado | Lado estructural |
|---|---|---|---|
| 1 | ¿Cuántos meses lleva el equipo con ese modelo defensivo? | menos de 3 | 6 o más |
| 2 | ¿Cuántos minutos competitivos acumula esa línea de fondo concreta? | menos de 300 | 800 o más |
| 3 | ¿Los centrales son de oficio o improvisados? | improvisados o laterales reconvertidos | de oficio |
| 4 | ¿Hay capacidad de refresco, con carrileros y centrales de recambio? | no | sí |
| 5 | ¿El repliegue es un plan o una reacción al marcador? | reacción | plan |
| 6 | ¿Sostuvo alguna vez una ventaja o un empate contra un rival obligado a atacar, en sede y competición comparables? | no: las vallas invictas salieron sin presión real, o el único caso es de otra sede o competición, con uno más, sostenido por el arquero o con otra línea | sí, con un caso concreto nombrado y completo (sostener con uno menos cuenta) |

Cómo se responde cada una está en las fichas `DTP-CHK-p1-modelo`, `DTP-CHK-p4-cambios`, `DTP-CHK-p5-plan` y `DTP-CHK-p6-*`. Las preguntas 1 y 2 tienen umbrales que la app podría calcular con los minutos de la línea; hoy se responden a mano.

## DTP-CHK-recuento · La clase del bloque y su vida útil

La calcula `clasificar_bloque` en `backend/analisis/dtp_cowork.py`; el parte no escribe la clase, que sale en `dtp.claseBloqueRival`.

- Tres o más respuestas del lado improvisado en las preguntas 1 a 5 dan **improvisado**, con 55-65 minutos de vida útil.
- Tres o más del lado estructural dan **estructural**, con 80-90 minutos. La pregunta 6 no entra en el recuento: es una llave. Con la 6 en el lado improvisado, o sin caso nombrado en `casoP6`, la clase es **estructural no probado**: conserva los 80-90 minutos, pero la alerta de degradación sí se emite.
- Sin tres de un lado, la clase es **ambigua** y se publican las dos lecturas.
- Con el checklist sin responder no hay clase ni minutos (`DTP-P-clasificar-antes`).

## DTP-INT-tde · Lo que el TDE hereda del DTP

Lo calcula `herencia_tde` en `backend/analisis/dtp_cowork.py`; si el TDE declara otro valor, el recibo avisa HERENCIA-DTP (tipo dato), y si el DTP está mal, se corrige el DTP.

- **C1 del TDE**: sale de la clase del bloque que calculó el DTP del rival, porque el checklist mira el bloque rival. Estructural probado vale 0, estructural no probado 0,5 e improvisado 1; un bloque ambiguo no hereda y queda el C1 declarado.
- **SOB2 del TDE**: sale del rest defense (`DTP-M2-rest-defense`). Pivote fijo vale 0, depende del marcador 0,5 y sin contención con los laterales arriba 1. Se toma primero el `nivelFoco` del propio equipo y, si falta, el `nivelRival` del DTP del rival.
- **SOB2 de las ramas en que el equipo persigue**: sale de `nivelFocoPersiguiendo`, o del `nivelRivalPersiguiendo` del rival; sin ninguno de los dos no se hereda nada.

## DTP-M4-via-derivada · La vía del gol y la lista de categorías

La vía del gol (pelota parada, transición o juego abierto) se deriva de la familia de su categoría, y una categoría «sin fuente» deja la vía vacía. Derivarla en la app está pendiente; hasta entonces la escribe el analista con esta tabla. La familia «penal» no tiene vía en el enum actual del contrato (`pelota_parada`, `transicion`, `juego_abierto`).

| Familia | Categorías |
|---|---|
| Pelota parada | córner directo; segunda jugada de córner, que incluye el córner en corto; tiro libre directo; centro de tiro libre; lateral |
| Penal | penal, con su origen (falta, mano o VAR) y «en el rebote» si se atajó y se convirtió después |
| Transición | transición tras recuperación alta, media o baja (la contra tras un córner rival es baja) |
| Salida | error en la salida bajo presión: pase o despeje propio en campo propio |
| Ataque elaborado | centro lateral; pase interior entre líneas; combinación por dentro; desborde individual |
| Directo | balón largo a la espalda, pelotazo o pase elevado sin recuperación previa |
| Remate | tiro de media distancia |
| Pelota sucia | rebote o segunda jugada en el área; error del arquero en la atajada; autogol |
| Sin fuente | sin fuente, con la vía vacía |

Las marcas **desvío** (el remate cambió de dirección en un rival) y **banco** (el autor o la pieza del gol había entrado) no son categorías. El skill solo dice que la vía se deriva de la familia: la de pelota parada da pelota parada y la de transición da transición, pero la vía de las demás familias no está fijada por escrito, y la fijará la app al derivarla.

## DTP-M4-fuentes-tabla · Dónde buscar la crónica de un gol

Tabla fechada el 10/11/2026; se rehace con cada revisión del skill. Se usa con `DTP-M4-fuentes`: antes de escribir «sin fuente», el cierre abre al menos dos páginas de su liga, y el resumen del buscador no es fuente.

| Liga | Idioma de búsqueda | Probar primero | Si no sale |
|---|---|---|---|
| Premier y equipos ingleses en Europa | inglés | sitio del club (match report), flashscore.com/news, PA Media (irishnews.com y otros) | 101greatgoals.com |
| Bundesliga y alemanes en Europa | inglés | bundesliga.com (match report) | flashscore.com/news (fcbayern.com da 403) |
| Serie A | inglés o italiano | livescore.com (Football Italia) | flashscore |
| LaLiga | español | sin medir | flashscore.es, sitio del club |
| Argentina | español | contextotucuman.com | elgrafico.com.ar, 442.perfil.com (solo la definición); tudn da 403 |
| Brasil | portugués, con «como foi» | jb.com.br, flashscore.com.br | sin reserva medida |
| Liga MX | español | foxsports.com.mx | planoinformativo.com, record.com.mx |
| Perú | español | exitosanoticias.pe, caretas.pe | prensa del país del jugador extranjero (primicias.ec para un ecuatoriano); americatv.com.pe da poco |
| Colombia | español | noticiasrcn.com | winsports.co, occidente.co |
| Chile | español | redgol.cl (sin medir más) | sin reserva medida |

La consulta que funcionó es «[local] [marcador] [visitante] [goleadores] [report, crónica o como foi]». Un partido de menos de 48 horas puede no estar indexado: va «sin fuente · a reintentar» (`DTP-M4-reclasificar`).

## DTP-MEC-contar · La frecuencia del MECANISMO-ABIERTO

La frecuencia se cuenta y la jugada la nombra el analista. Se cuentan los pares de goles en contra separados por 15 minutos o menos, si hubo corrección entre ellos (`DTP-MEC-correccion`) y quién asistió cada gol, porque un mismo asistidor en los dos goles ya es pista de zona. Hoy los insumos traen `partidoAnterior.mecanismoAbiertoCandidato` con un corte más grueso, dos o más goles recibidos con minuto y autor; los pares, la corrección y los asistidores calculados están pendientes de la app, y hasta entonces se cuentan con los eventos de la ficha.

## DTP-MEC-umbrales · Los umbrales del MECANISMO-ABIERTO

Son dos o más goles en 15 minutos o menos, o sin corrección entre ellos, y el 80 % o más de los intérpretes repetidos para los mecanismos de pareja. No cambian sin el backtest a la vista. Los puede calcular la app con los eventos de la ficha.

## DTP-M5-fuente-volumen · De dónde sale el volumen del cierre

Los insumos del cierre traen `partidoAnterior.stats`: remates, remates al arco y xG de los dos lados, del partido entero. La API no los parte por tramo, así que el cierre dice cuánto del partido duró la rama jugada. El volumen por bloque (dentro y fuera del área, córners, atajadas del arquero rival, la parte de la rama), los penales del partido y la marca «sin stats» están pendientes de la app; la rama jugada ya la calcula el veredicto (`dtp.porBloque[].ramaJugada`).

## Otros números que viven en el código

- **El corte de ausentes de DTP-REHACER** vive en `backend/analisis/dtp_cowork.py`; el skill no lo enuncia y no se mueve sin medición (ver `DTP-HIST-corte-rehacer` en `HISTORIAL.md`).
- **El momento tardío de DTP-REHACER** es de 15 minutos antes del pitazo en la alerta (`DTP-M5-rehacer-tardio`).
