# Cowork → la app: el parte de análisis

> **Desde el 13/10/2026 quien escribe el parte es Claude Code**, no Cowork: una
> sesión en la nube lanzada por rutinas, siguiendo `.claude/skills/corrida-sad/SKILL.md`.
> El contrato, el prompt y las reglas de este documento no cambian; donde dice
> «Cowork» léase «quien escribe el parte». El token sigue siendo `SAD_TOKEN_COWORK`.

El análisis pre-partido lo escribe **Cowork** con la suscripción plana y lo
**deposita** en la app. La app lo guarda, calcula lo que es aritmética y lo
pinta. El motor por API de Claude (`/analisis/efe`, `backend/analisis/motor.py`)
queda **de emergencia**: sigue ahí, pero ya no es el camino normal.

Dos cosas cambiaron respecto de lo anterior, y las dos por el mismo motivo —
que escribir cuesta tiempo:

| Antes | Ahora |
|---|---|
| El modelo emitía `EFE_COMPARATIVO`: 92 campos anidados, ~4-5k tokens de JSON por partido | Manda sub-scores, la tabla F1 y prosa. El resto lo calcula el backend |
| Cada corrida pasaba por la API y se facturaba | Cowork escribe con la suscripción; la app no paga nada |
| El bloque F se quedaba a medias y alguien lo cerraba a mano | Llega el once (ficha o pantallazo) y el bloque se cierra solo, en milisegundos |

## La regla que ordena el contrato

> Lo que está en nuestra base **se calcula**. Lo que es juicio, se escribe.
> Y lo calculado no se le hace copiar a la salida.

Es la misma de `docs/efe-dtp/COSTO_IA.md`, aplicada ahora al **tiempo de
escritura** en vez de a la factura. 
> **OJO, dos F3 y dos F4 con el mismo nombre.** El bloque F del **EFE** tiene
> la alerta F3 y la rotación voluntaria F4: esas NO se mandan (las calcula
> `bloque_f.py`). El **TDE** tiene sus propios indicadores F3 (impacto desde
> el banco) y F4 (costo energético del modelo): esos SÍ van, en
> `tde.bloques[].indicadores`, como el resto de F1-F4. «No mandes F3 ni F4»
> habla siempre del EFE.

Por eso el parte **no lleva**:

| No se manda | Porque lo pone | Dónde |
|---|---|---|
| `total`, `maximoAlcanzable`, `porcentaje`, `clasificacion` | la tabla de puntuación (A + B×1.5 + C + D + E×2, sobre 27 o 23) | `backend/analisis/parte.py` |
| `ip`, `reduccion` por zona, `multiplicadorGk`, la alerta **F3 del EFE** y la rotación voluntaria **F4 del EFE** | las fórmulas del bloque F del EFE | `backend/analisis/bloque_f.py` |
| las ramas A y B del impacto | se derivan de la tabla F1 + las bajas públicas | `bloque_f.ramas()` |
| nombres de los equipos, fecha, liga | el fixture de `sad.db` | `parte.guardar()` |
| el calendario de próximos rivales (bloque G) | ya se calcula con criterio numérico | `backend/calendario.py` |
| los partidos del timeline | ya se calculan | `backend/cronologia.py` |

Si llegan igual, se ignoran. Un campo calculado que viaja en el depósito es
trabajo pagado dos veces y una fuente más de desacuerdo.

## Qué produce cada skill y dónde se ve

El parte no es un volcado de texto: cada skill del pipeline tiene un sitio
propio en la pantalla. Si algo no aparece en esta tabla, no tiene dónde caer y
se perdería.

| Skill / bloque | Qué manda Cowork | Dónde se ve |
|---|---|---|
| `efe-clasificador` A-E | sub-scores crudos + una nota por bloque | pestaña **Bloques EFE** |
| bloque F | tabla F1 + bajas públicas | pestaña **Bloque F** (IP, zonas y ramas calculadas aquí) |
| bloque G · calendario | **nada** | pestaña **Calendario** — `backend/calendario.py` |
| reventón de la burbuja (K) | **nada**: se lee de `GET /equipos/{id}/burbujas` (`docs/REVENTON.md`), 0 tokens | tarjeta **Reventón · guía** en Burbujas y Equipo — `backend/analisis/burbuja.py` |
| bloque H · matchup | diagnóstico, razón, perfiles y `h2a/h2b/h2c` | pestaña **Matchup** |
| lectura SAD | módulo operativo, 1X2, contexto, dato estructural, paradoja | pestaña **Lectura SAD** |
| reventón de la burbuja | `lecturaSad.reventon`: UNA línea por equipo con su lectura (qué racha no seguir y por qué), tras leer `GET /equipos/{id}/burbujas`; los números **no**: el backend los recalcula al leer en `reventonCalculado` (`docs/REVENTON.md`). Si `familias.total.extremo.activo` es true, la línea dice EXTREMO con el N de partidos y el pronóstico no recomienda carga a que esa racha siga | pestaña **Lectura SAD**, caja «Reventón de la burbuja»; la alerta **K-EXTREMO** la agrega el backend a la tira de alertas del parte |
| escala del nivel entre ligas | **nada** | alerta **ESCALA-LIGAS** en la tira del parte, la agrega el backend al leer cuando los dos equipos vienen de ligas distintas (el nivel se calcula contra los rivales de cada uno y NO compara entre bases; un 12.º de LaLiga puede salir con menos nivel que un 15.º de la Premier). Viaja con la liga doméstica de cada lado en `ligas` |
| caja de sensibilidad | `sensibilidad` por equipo | pestaña **Lectura SAD** |
| `sad-analysis` | las tres fuentes de probabilidad + falsador | pestaña **Lectura SAD** |
| `teorema-del-echado` | P1a, F2 y F1 **los calcula el backend** (`GET /analisis/cowork/tde/{id}`); el resto lo escribís vos | pestaña **Teorema del Echado** |
| `teorema-del-echado` | `tde.bloques[]`: IE, ISE, tipología, ventana, vías — **uno por equipo** | pestaña **Teorema del Echado** |
| *(cualquiera)* | `veredicto.porLado[l].leccion` + `skill` + `reglaTocada` | sección **Aprendizaje** |
| espina de la burbuja | `lecturaSad.espina`: por equipo `{lectura: positiva\|cero\|negativa, guia: total\|condicion\|pronostico, porque}` («neutra» salió en sad-analysis v4.4) — adónde va su K total después de ESTE partido según la historia de sus burbujas (tope, forma, cómo se cortan); parte de `espinaTarjeta` y dice «contra la tarjeta porque…» si se aparta de una fuerte | caja «Reventón de la burbuja» del parte; el veredicto la compara con lo que hizo la K y **Aprendizaje** mide cada lectura contra la frecuencia de ese movimiento |
| reventón, después del partido | **nada**: `objetivo.reventon` reconstruye la burbuja declarada antes del partido y dice si ese partido la reventó (`docs/REVENTON.md` §11); observación, no veredicto | banda del veredicto (`↯ reventó` / `→ siguió`) y sección **Aprendizaje** (tasa por nivel de riesgo contra el backtest) |
| `futbol-timeline` | `timelineEventos` (solo institucional) + narrativa | pestaña **Timeline** (fundida con los partidos calculados) |
| `diagnostico-tactico` | los insumos **los calcula el backend** (`GET /analisis/cowork/dtp/{id}`: partido anterior con goles y posesión atada al marcador, XI de referencia con carriles, cambios, parejas nuevas, descanso y la **apertura previa** contra la que se cierra); vos escribís `dtp.bloques[]` —uno por equipo foco— con M1, M2 (incluidas las 6 respuestas del checklist del bloque rival: la CLASE la calcula el backend), M3, M6 y el cierre (M4, M5, mecanismo abierto); más `cadena.{a,b}.pronostico` y el documento `dtp` en prosa si querés | recibo (`dtp.claseBloqueRival`), la cadena de la página de **Equipo** y la pestaña **DTP** (el documento `dtp`, debajo de la pizarra) |
| matriz de escenarios | `matriz`: por equipo, `ganar` / `empatar` / `perder` con sus filas y su probabilidad estimada | pestaña **Lectura** («Matriz de escenarios»); el veredicto dice qué escenario jugó cada uno y si lo escrito apareció |
| ensayo | documento `ensayo` (UNO: un segundo con el mismo id reemplaza al primero) | **primera pestaña** del parte, que abre en ella |
| voz del especialista (05/12/2026, solo equipos con especialista) | **fuera del parte**: un párrafo por equipo en `POST /analisis/cowork/{id}/especialista`, antes del pitazo, con la memoria que trae el expediente (`especialistas`) | pestaña **Ensayo**, debajo del ensayo («La voz del especialista»); un parte re-depositado no la borra |
| prosa de un skill | documentos `tde`, `dtp`, `matriz` | debajo de su pestaña (Teorema del Echado, DTP, Lectura SAD); **Documentos** solo para otros ids. Un documento sin `id` se rechaza con motivo |

Dos matices que se ganan al mandar estructura en vez de prosa:

- El **timeline** llega como lista de eventos institucionales, no como HTML. El
  backend le funde los partidos, la jornada y el marcador de `fixtures` y la
  pantalla lo pinta con el mismo componente que el resto de la app. Si Cowork
  manda un evento de tipo `resultado`, se descarta: el marcador es de la
  ingesta, no de una página web.
- El **TDE** trae sus índices como números y no lleva color: `ieNivel` e
  `iseNivel` van vacíos (TDE-P5-salida-inline, TDE-D20-sin-probabilidad). La
  banda ordinal (bajo, medio-bajo, medio-alto, alto) la calcula la app. Sin
  nivel, la pantalla pinta el número en neutro.

## El ciclo, de noche a mediodía

```
  1. GET  /analisis/cowork/agenda        ¿qué partidos importan mañana?   (lo decide la base)
  2. …análisis por partido, sesión limpia cada uno…
       · antes que nada: GET /analisis/cowork/antecedentes/{id}  lo que ya dijiste
         de estos dos equipos en partidos ANTERIORES y cómo salió (fase A)
  3. POST /analisis/cowork               el parte, con el bloque F congelado
  ────────── dormir ──────────
  4. POST /analisis/cowork/{id}/xi       llega el once → bloque F cerrado, gratis
       · {"desdeFicha": true}            lo que ya capturó API-Football
       · {"a": {"once": [...]}}          el pantallazo que le pasás a Cowork
  ────────── se juega ──────────
  5. GET  /analisis/cowork/veredictos/pendientes   ¿qué falta validar? (12 h después)
  6. POST /analisis/cowork/{id}/veredicto          ¿acertó? el juicio; el marcador lo pone la app
```

El paso 4 es el que hace que el parte valga: todo lo caro de escribir ya estaba
hecho la noche anterior, y lo único que faltaba —quién juega— entra por una
lista de once nombres y recalcula el impacto con las fórmulas del protocolo.

### Por qué el bloque F llega congelado

Ninguna fuente publica el XI confirmado la noche anterior, y el protocolo lo
prohíbe explícitamente (EFE-F-sin-xi: **el bloque F no se puntúa sin XI
confirmado**). Así que el parte llega con:

- la **tabla F1** completa (14-16 jugadores con zona, rol y apps) — que es lo
  que más tiempo toma y no depende del once;
- las **bajas públicas** (lesión larga, sanción, selección) en `fuera`;
- la columna Estado **vacía**;
- y una marca bien visible en pantalla: `⚠️ XI NO CONFIRMADO`.

El backend, mientras tanto, calcula las **dos ramas**: la A (juegan todos los
disponibles conocidos, el piso del impacto) y la B (además falta el 🔴 más
pesado, el techo razonable). Entre esas dos va a caer el número real, y con eso
el partido ya se puede leer.

### Cuando el once no casa

Si el once que llega casa con **menos de 7** nombres de la tabla F1, el bloque
**no** se cierra: se devuelve el conflicto con los nombres que no casaron. Un
once que casa con 3 de 11 no describe a un equipo diezmado — describe una hoja
que no corresponde a esa tabla. Preferimos el hueco declarado a un IP falso.

Lo mismo con un apellido que aparece dos veces en la tabla: va a `dudas` y ese
jugador queda como estaba. No se adivina.

## El endpoint, en corto

Todo bajo `/api/v1`, con `Authorization: Bearer <SAD_TOKEN_COWORK>`.

### Qué token se le da a Cowork (y cuál no)

**No le des `SAD_API_TOKEN`.** Es la llave maestra y abre, entre otras cosas,
los tres endpoints que queman créditos de la API de Claude
(`/analisis/efe|timeline|dtp`), los dos que pueden tirar de
`SAD_EMERGENCIA_KEY` —la clave que factura excedente de API-Football—
(`/fixtures/{id}/vip`, `/ligas/{id}/refrescar`) y el borrado de partes. Es
justo lo que esta arquitectura existe para no hacer.

`SAD_TOKEN_COWORK` es un token acotado a la superficie del parte y a las
lecturas que el pipeline necesita. Lo demás responde **403 diciendo qué token
haría falta**, así que un fallo se lee en el log en vez de aparecer en la
factura.

| Con el token de Cowork | Resultado |
|---|---|
| `GET /analisis/cowork/*`, `POST /analisis/cowork`, `.../xi`, `.../veredicto` | ✅ |
| `GET` de fixtures, equipos, ligas, cuotas, constantes, niveles, predicciones | ✅ |
| `DELETE /analisis/cowork/{id}` | 🚫 403 — borrar es cosa tuya |
| `POST /analisis/efe`, `/timeline`, `/dtp`, `/despensa` | 🚫 403 — gasta créditos |
| `POST /fixtures/{id}/vip`, `/ligas/{id}/refrescar` | 🚫 403 — puede gastar cuota |

Es una **lista de permitidos**: un endpoint nuevo nace denegado para Cowork y
hay que abrirlo a mano. Al revés, cada endpoint que añadiéramos sería un
agujero hasta que alguien se acordara de cerrarlo.

Por qué acotado y no el mismo: Cowork lee páginas de prensa y pantallazos, o
sea contenido que no controlamos. Mínimo privilegio ahí no es paranoia — es
que un texto en una página de resultados no debería tener ni la posibilidad
teórica de acabar en una llamada que cuesta dinero. Y de paso el token se rota
solo, sin tocar el acceso del frontend.

> Si pones `SAD_TOKEN_COWORK` con el mismo valor que `SAD_API_TOKEN`, no
> recorta nada: se ignora y el backend lo avisa al arrancar.

| Método | Ruta | Para qué |
|---|---|---|
| GET | `/analisis/cowork/agenda?limite=&liga=&fecha=&grupos=&segundas=` | lo que viene (24 h desde ahora, o el día de `fecha`) por prioridad, con motivo; `liga` acota por texto (país o nombre) |
| POST | `/analisis/cowork` | depositar el parte (idempotente por `fixtureId`) |
| GET | `/analisis/cowork/{fixtureId}` | leerlo con todo lo calculable ya calculado |
| POST | `/analisis/cowork/{fixtureId}/xi` | llega el once → se cierra el bloque F |
| GET | `/analisis/cowork/pendientes` | qué partes siguen esperando once |
| GET | `/analisis/cowork/marcas?ids=1,2,3` | cuáles de esos partidos ya tienen parte (la marca al costado de cada tarjeta en la lista de partidos; no está abierto al token de Cowork) |
| GET | `/analisis/cowork/veredictos/pendientes?horas=12` | qué casos jugados siguen sin cerrar |
| GET | `/analisis/cowork/{fixtureId}/objetivo` | lo objetivo del caso (marcador, matriz…) ANTES de escribir el veredicto |
| POST | `/analisis/cowork/{fixtureId}/veredicto` | cerrar el caso: ¿acertó el pronóstico? |
| GET | `/analisis/cowork/{fixtureId}/veredicto` | leerlo con su parte objetiva recalculada |
| DELETE | `/analisis/cowork/{fixtureId}` | descartarlo y volver a depositar limpio |

El esquema completo está en `docs/openapi.yaml` (`ParteCoworkEntrada`).

El POST devuelve un **recibo**: cuántos jugadores entraron por lado, qué
documentos se guardaron y —lo importante— `discrepancias`, la lista de nombres
que Cowork mandó y no casan con el fixture. No se corrigen en silencio:
analizar el partido equivocado es justo el error que ese campo hace visible.

## La prioridad del día la decide la base

El padrón de la agenda es **el mismo que el de las cuotas en vivo**
(`extractor.ligas_vivo()` = `LIGAS − LIGAS_MENORES`). Una sola fuente: tener
dos listas de "ligas importantes" en dos archivos garantiza que se separen, y
ya se separaron una vez.

| Prioridad | Criterio |
|---|---|
| 1 | Liga 1 Perú (la casa) |
| 2 | torneo internacional en **fase decisiva** (de octavos en adelante) |
| 3 | clásico / derbi **dentro del padrón** |
| 4 | liga del padrón con equipo en el top 6 o en crisis |
| 5 | torneo internacional en fase de grupos / fase liga — **solo con `grupos=true`**; por defecto va a `descartados` |
| 6 | resto de las primeras divisiones |
| 7 | segundas divisiones — **solo con `segundas=true`**; por defecto van a `descartados` |
| 0 | descartado, y viaja **con su motivo y el ID de la liga** |

Quedan fuera a propósito las **copas nacionales** y los amistosos: se ingestan
igual —las constantes de un equipo necesitan todos sus partidos— pero no son
candidatos de análisis. La fase de grupos internacional y las segundas
quedaron fuera por defecto después de la corrida del 16/09: un jueves de
Europa League llenó los ocho cupos con Levski–Salzburg y OFI–Hoffenheim
mientras la jornada de LaLiga esperaba. Sin `fecha` la agenda es «desde ahora
y por 24 h» —antes era «mañana en UTC», y a las 07:00 de un miércoles
devolvía el jueves entero—, y `liga=<texto>` acota por país o nombre
(«España») sin buscar el id.

### Tres cosas que este criterio arregló

**El padrón se decidía por NOMBRE.** El efecto real, que nadie vio durante
semanas: Brasil, Colombia, Chile, Uruguay, Ecuador, Paraguay, Bolivia,
Venezuela, Portugal, Bélgica, la Europa League y la Conference caían siempre en
«fuera del padrón» y se descartaban enteras. Un descarte silencioso no se
audita.

**El clásico se miraba ANTES del padrón.** Así, un torneo fuera de él entraba o
no según se activara el etiquetador de derbis: la Copa Uruguay entró para un
partido y se descartó para otros tres del mismo torneo y el mismo día. Ahora el
padrón manda primero y el descarte es el mismo siempre.

**El corte por límite no se veía.** Con `limite=4` y cuatro llaves
internacionales el mismo día, una jornada entera de LaLiga no entra — y desde
afuera parece que la liga no está cubierta. La respuesta ahora trae `corte`:
cuántos candidatos hubo, cuántos quedaron fuera, de qué prioridad y de qué
ligas. Si querés cubrir más, el que se sube es `limite`.

Las **fases decisivas** se leen de `league_round`: `final` cubre también
*Quarter-finals*, *Semi-finals* y *8th Finals*, que es como las nombra
API-Football.

`CLÁSICO` sigue siendo parcial, igual que en el bloque G: una rivalidad
nacional sin vecindad geográfica (Alianza–Cienciano) no sale de nuestros datos.
Está declarado en la respuesta.

### Los mandos manuales

Para apuntar el batch a mano (probar una liga, cubrir lo que queda de esta
noche) sin tocar el padrón:

| Parámetro | Qué hace |
|---|---|
| `ligaId=262` | solo esa liga |
| `desdeAhora=true&horas=6` | ventana rodante desde este momento, no el día natural |
| `incluirDescartados=true` | los de prioridad 0 entran al final, **con su motivo** |

`desdeAhora` existe por una razón concreta: a las 20:00 de Lima el día UTC ya
es el siguiente, así que un filtro por fecha se comería justo los partidos de
esta noche. La ventana rodante no tiene ese problema.

**Un filtro manual NO contamina la población del caso.** Elegir "Liga MX de
esta noche" antes del pitazo es selección ex ante: el veredicto se escribe con
`seleccion: "ciega"` igual. Lo que contamina es elegir un partido PORQUE pasó
algo en él. La respuesta lo dice en `notaSeleccion` para que no haya que
deducirlo doce horas después.

## El veredicto: 12 horas después (fase B de `docs/APRENDIZAJE.md`)

Un pronóstico que nadie comprueba no es un pronóstico. Doce horas después del
partido hay que decir si acertó, y **la mitad de esa respuesta ya está en
nuestra base**:

| Lo calcula el backend | Lo escribe Cowork |
|---|---|
| marcador final (a 90') y ganador | por qué falló |
| ¿acertó el 1X2 declarado? | qué mecanismo no vio |
| ¿acertó el marcador exacto? | la lección, en una frase accionable |
| el Brier del caso | a qué skill le toca esa lección |
| ¿cayó gol en la ventana del TDE? | **si el caso es ciego o está contaminado** |
| ¿reventó la burbuja de cada lado? (lo declarado antes y lo que pasó) | si el falsador se cumplió |
| los goles con su minuto y su lado | si tu línea de `lecturaSad.reventon` se sostuvo |

Tres fronteras que conviene entender, porque explican por qué el reparto es
ese y no otro:

- **El falsador no lo verifica el backend.** Es prosa, y verificar prosa
  arbitraria con un 80% de acierto sería peor que no hacerlo: nadie sabría de
  cuál 20% desconfiar. Lo que la app hace es servir la evidencia con la que se
  comprueba —los goles con minuto y lado— y dejar que Cowork declare.
- **La ventana del TDE sí se comprueba**, porque "75-90'" son dos números y un
  gol tiene un minuto. Se cuentan solo los goles CONTRA el equipo evaluado: la
  echada se observa en lo que recibe, no en lo que hace.
- **El reventón se observa, no se juzga.** `objetivo.reventon` trae, por lado,
  la burbuja tal como estaba antes del partido (signo, K, racha, riesgo, si
  tenía K-EXTREMO) y si ese partido la reventó (`docs/REVENTON.md` §11). No
  hay `acerto`: un riesgo alto que revienta no es un acierto ni uno bajo que
  revienta un fallo, porque el riesgo es una tasa y se compara en conjunto
  contra el backtest en `/analisis/cowork/lecciones`. Lo que sí es tuyo es la
  línea que escribiste en `lecturaSad.reventon`: si recomendaste no seguir la
  racha y la racha siguió (o al revés), eso va en `queP` y, si enseña algo, en
  `leccion`, con `skill: "sad-analysis"`.

### La población del caso: el campo que decide si esto vale

`seleccion` es obligatorio y **no se puede deducir desde el backend**:

| Valor | Cuándo | ¿Acredita? |
|---|---|---|
| `ciega` | el partido se eligió sin saber nada — de la agenda, la noche anterior | **sí**, con `PRE` |
| `por_resultado` | se eligió porque pasó algo (sembrado) | no |
| `post_resultado` | se puntuó con el marcador ya a la vista | no |

El parte de Cowork **nace ciego**, y esa es la razón por la que vale: es la
primera vez que el sistema produce casos ciegos en volumen. Mezclar poblaciones
no es un matiz: la calibración del TDE ya midió el precio (11% de echadas
reales contra 31% con los sembrados dentro).

`modoEvaluacion` dice **contra qué se puntuó**, no cuánto vio quien puntúa:
`PRE` = el caso se cerró contra el **resultado final**; `COND` = se cerró
contra un marcador **parcial**, con el partido todavía en juego, así que el
acierto es condicional y podría darse vuelta. Todo veredicto se escribe
después del partido y eso no lo vuelve COND. Haber seguido el partido en vivo
tampoco: el pronóstico ya estaba sellado y el backend no deja pisarlo. Si eso
pesa, va en `mancha`. Solo `ciega` + `PRE` acredita.

**El backend lo comprueba**: `terminado` sale de nuestra base, así que
declarar `PRE` sobre un partido que sigue rodando devuelve 422 y no guarda
nada. No es un criterio a discutir — es una contradicción con un dato que ya
tenemos.

**Y si el caso es ciego pero hay algo que contar:** `mancha`, una frase. No
cambia la población ni el `acredita` —eso lo decide `seleccion`— pero queda en
campo propio, la pantalla lo marca **CON SALVEDAD** y una auditoría lo
encuentra filtrando en vez de leyendo. Ejemplo real: el parte se retocó con el
partido ya rodando aunque el pronóstico no se movió. Las tres etiquetas de
población dicen *cuánto se sabía del resultado*; si no había resultado que
mirar, `post_resultado` sería mentir en la otra dirección.

### Anti-hindsight

Sin pronóstico previo declarado, **la cadena del equipo no recibe veredicto**.
El caso se guarda igual y los equipos afectados vuelven en
`sinPronosticoPrevio`. Un juicio sobre algo que nunca se declaró no es
auditable: es una opinión escrita después.

Por lo mismo, re-depositar el parte después del partido **no cambia el
pronóstico ya declarado ni borra el veredicto ya escrito**. Si mandás otro
pronóstico, se conserva el primero y el recibo lo delata en `cadenaIgnorada`.

## Qué hace el depósito con lo que no entiende

Tres cosas que la primera corrida real destapó, y que ahora están cerradas:

**1. Se aceptan las formas naturales.** La rúbrica del EFE nombra los roles con
símbolos y con su etiqueta, y las posiciones en español. Exigir las siglas
internas era pedir una traducción, y cuando salía mal el jugador desaparecía.
Ahora valen las tres:

| Campo | Formas aceptadas |
|---|---|
| `rol` | `TF` · `🔴` · `Titular fijo` (ídem TH/🟠, ROT/🟡, SUP/⚪) |
| `zona` | `GK` · `POR` · `Portero` · `Arquero` (ídem DEF, MID, ATK) — y si falta `zona`, se deduce de `posicion` |
| `bloques.A` | `3` · `{"score": 3, "nota": "…"}` |

**1-bis. Un campo con el nombre equivocado se delata.** Es el fallo más caro,
porque no se parece a un fallo: la clave se descarta entera y el POST responde
200 como si todo hubiera ido bien. Ahora cualquier clave desconocida —en la
raíz, en un equipo, en un jugador, en una alerta o en una baja— vuelve en
`rechazos` con la sugerencia más parecida.

También se aceptan dos alias que salían naturales y se perdían:

| Antes se perdía | Ahora |
|---|---|
| `alertas[].texto` | alias válido de `detalle` |
| `alertas[].equipo: "ambos"` | vocabulario válido del protocolo (se normalizaba a `global`) |

Y una alerta que llega sin texto se declara como cáscara vacía en vez de
guardarse muda.

**2-bis. El recibo también trae `coherencia`.** En modo `sombra` son solo
conteos y no hacés nada; en modo `alertas` trae `detalle` y `queHacer`: cada
hallazgo es un texto tuyo contra un número tuyo, y se responde re-depositando
corregido o sosteniendo con explicación en `notas` (ver «El revisor de
coherencia»). Nunca cambiando un número para conformar al revisor.

**2. Lo que se rechaza se DICE.** El recibo trae `rechazos`, con dónde estaba,
por qué no entró y qué se esperaba:

```json
{"donde": "equipos.a.plantel[3]", "jugador": "Nombre",
 "porque": "rol no reconocido: 'crack'",
 "esperado": "TF / TH / ROT / SUP (o 🔴 🟠 🟡 ⚪, o «Titular fijo»)"}
```

Un sub-score que se recorta también se declara (`99 → 6`): un bloque recortado
cambia la clasificación del equipo, y cambiarla en silencio es peor que
rechazar el depósito.

**3. El POST reemplaza el parte ENTERO, y ahora avisa.** Es idempotente a
propósito: con merge no habría forma de *quitar* una alerta que dejó de
aplicar. Pero un cuerpo incompleto borraba lo anterior sin que nadie se
enterara. Ahora el recibo trae `perdido` y `aviso`:

```
"perdido": ["alertas: 5 → 0", "fuentes: 3 → 0", "jugadores: 32 → 0"],
"aviso": "Este depósito dejó el parte con MENOS contenido del que tenía…"
```

**4. El parte se puede reconstruir desde su propia lectura.** Como el POST
reemplaza entero, corregir algo es `GET` → modificar → `POST`. Para que ese
viaje no pierda nada, la lectura devuelve un bloque `entrada` con lo que no se
puede deducir del resto: `timelineEventos`, `timelineNarrativa`, `cadena` y
`descartados`.

**Toma la respuesta del `GET`, cambia lo que quieras cambiar y mándala de
vuelta entera.** No hace falta desarmar nada: `entrada` va anidada tal como
vino, y lo calculado que también trae la lectura (`partido`, `estado`,
`timeline`, `veredicto`, `xi`, los `total`/`porcentaje`/`clasificacion` de
cada equipo) se ignora en silencio — no es un campo desconocido, es nuestra
propia respuesta. Si prefieres escribir un campo suelto en la raíz
(`"timelineNarrativa": "…"` al lado de `entrada`), **lo suelto gana**: es lo
que alguien acaba de escribir.

> **Regla para probar formas de campo:** hazlo sobre un fixture de descarte,
> nunca sobre uno que ya tiene un parte bueno. Si igual pasa, el `aviso` te lo
> dice y vuelves a depositar completo.

### El contrato se lee, no se adivina

`GET /analisis/cowork/contrato` devuelve la forma del cuerpo del POST: las
claves de cada nivel, los indicadores del TDE por bloque, los ids de documento
que la pantalla titula sola, y lo que NO hay que mandar porque se calcula.

Sale de **las mismas constantes que validan el depósito**, así que no puede
desincronizarse del código: un campo nuevo aparece ahí con solo agregarlo al
validador. `/openapi.json` está apagado en despliegue —y con razón, expone
también lo que gasta dinero—, pero dejar a quien deposita adivinando la forma
garantiza depósitos a medias.

### El revisor de coherencia: un texto tuyo contra un número tuyo

`rechazos` atrapa lo que llega con la forma equivocada. Lo que NO atrapaba es
un parte que se contradice a sí mismo: la nota del bloque A describe un DT
que llegó hace nueve días con el plantel en contra y el sub-score dice 4 de 4;
la lectura del 1X2 inclina a la visita con el 55 % puesto en el local; el
texto de reventón dice «riesgo alto» donde el cálculo dice «bajo».

Desde el 22/09 eso lo mira un revisor (Jev, `docs/JEV.md`) **al depositar**:
lee SOLO tu prosa —notas por bloque, `unXDos`, `matchup.razon`, `reventon`—,
la etiqueta (malo · intermedio · bueno; local · empate · visita · ninguno;
alto · medio · bajo · no lo dice) y el backend compara la etiqueta con el
número que declaraste. No pronostica, no toca un número, no pone en
cuarentena. El resultado va sellado en `coherencia` del GET y resumido en el
recibo del POST.

Dos modos, y el que está puesto se ve en el recibo:

- **`alertas`** (el que está puesto): el recibo trae `coherencia.detalle` con cada hallazgo, y las
  alertas `COHERENCIA-*` salen en la tira del parte con `origen: jev`. Ahí sí
  reaccionás, igual que con `rechazos`: **o re-depositás el parte corregido,
  o lo sostenés y decís por qué en `notas` del bloque**. Lo que NUNCA: cambiar
  un número solo para que el revisor se calle. Si la nota tiene razón y el
  número no, corregí el número; si el número tiene razón, corregí la nota; si
  los dos tienen razón y el revisor no entendió, sostené y explicá —esa
  explicación es la que después decide si se sube el umbral o se quita la
  pregunta—.
- **`sombra`**: el recibo trae solo CUÁNTAS preguntas y CUÁNTOS hallazgos, no
  cuáles: es para medir al revisor contra el criterio humano sin que lo
  conformes. No hacés nada.

Al final del día, quien te supervisa lee `GET /analisis/cowork/revisor`: por
parte, qué encontró el revisor y qué hiciste con eso (`corrigio` · `sostuvo` ·
`sinReaccion`…). Un `sinReaccion` no es un pecado —a veces no volvés a pasar
por ese parte—, pero un `sostuvo` sin explicación en `notas` sí lo es.

Los códigos `COHERENCIA-*` no se depositan: si los mandás, el eco los descarta
como a las alertas calculadas.

### El `tde` es POR EQUIPO y caben los dos

El índice **es de un equipo**, no del partido: el IE de quien se puede echar no
dice nada del riesgo del rival. El parte guardaba **uno solo** y el del otro
equipo terminaba en `notas` —prosa que no se puede consultar, no se puede
comprobar contra los goles recibidos y no entra en ninguna métrica—. Ahora los
dos son dato de primera clase:

```json
"tde": {"bloques": [
  {"equipo": "a", "ventana": "60-75'", "indicadores": {...}},
  {"equipo": "b", "ventana": "75-90'", "indicadores": {...}}
]}
```

Se aceptan **cuatro formas** y las cuatro se guardan igual, en `bloques`: la
canónica de arriba —que es la que devuelve el GET, para poder re-depositar la
respuesta tal cual—, un objeto plano con `equipo` adentro (la de siempre),
`{"a": {...}, "b": {...}}` como los equipos, y una lista de bloques. Antes tres
de esas cuatro se guardaban como `{}` **sin un solo rechazo**: el trabajo se
perdía y el recibo decía que todo estaba bien.

Lo que sigue delatándose: `tde` como string, `vias` con strings adentro (que
reventaba por 500, y **un 500 en un batch desatendido pierde el parte entero
sin decir por qué**), `equipo` con el nombre del club en vez del LADO
(`"a"` / `"b"`), **dos bloques del mismo lado** —no se elige uno en silencio— y
la llave que contradice al `equipo` de adentro.

**El índice es un número y el nivel es una etiqueta, en dos campos.** `ie` y
`ise` llevan el valor —no hay ningún `ieValor`: ese campo es `ie`— y
`ieNivel`/`iseNivel` van vacíos, porque el TDE no lleva color
(TDE-P5-salida-inline); el contrato todavía acepta `verde`/`ambar`/`rojo`. El
pipeline mandó el índice numérico en `ieNivel` durante diez partes (1550133,
1557408, 1549491…) y el backend lo tiraba guardando `""` **sin un rechazo**:
nueve partes sin nivel que nadie vio hasta el décimo. Ahora un número en
`ieNivel` vuelve en `rechazos` con su sitio y, si `ie` venía vacío, se rescata
ahí; una etiqueta fuera de las tres se rechaza y queda `""`; y
`disciplina43: true` sin vías, sin indicadores y sin índice se rechaza y queda
`false`, porque no hay nada que sostenga esa declaración.

El recibo trae `ladosTde` con los equipos que quedaron, y si solo mandaste uno,
`faltan` cobra el otro: del lado que no declaraste **no hay ventana que
comprobar** cuando se cierre el caso. El veredicto devuelve
`objetivo.tde.bloques`, una comprobación por bloque: la echada de cada equipo
se mide en los goles que **recibe**.

### Un hueco no es un cero

Un parte sin sub-scores se pintaba **«0.0/27 · 0% · SIN FORMACIÓN»**: el
veredicto más duro de la rúbrica, inventado sobre un dato que nadie puntuó. Y
el re-depósito que los había borrado no lo decía, porque `perdido` contaba
documentos y jugadores pero no la rúbrica.

Ahora:

- Cada bloque viaja con `declarado`. Sin puntuar → `porcentaje: null`,
  `clasificacion: ""`, `sinBloques: true`, y la pantalla dice **SIN BLOQUES
  DECLARADOS** en vez de un 0%.
- Un parte a medias declara `bloquesSinDeclarar`: esos cuentan como 0 en el
  total (la rúbrica los pide todos) pero el hueco se dice, para que nadie lea
  el porcentaje como completo.
- `perdido` mira ahora los sub-scores del EFE, los bloques del TDE, los
  pronósticos de la cadena, el reparto 1X2, el falsador, la lectura SAD y la
  caja de sensibilidad. **El POST reemplaza el parte entero**: un cuerpo
  recortado borra lo anterior, y eso tiene que salir en el recibo.
- El eco del GET devuelve `declarado: false` en los huecos y el POST lo
  respeta: re-depositar la respuesta ya no inventa un 0 que nadie escribió.
- Los partes depositados ANTES de que existiera `declarado` no tienen la clave.
  Para esos la declaración se INFIERE del sub-score (>0 lo puso alguien) y se
  marca `declaradoInferido`: tratar «ausente» como «no declarado» les habría
  borrado el EFE de la pantalla a todos — el mismo error, girado del otro lado.

### El veredicto también se re-deposita

`POST /analisis/cowork/{id}/veredicto` acepta la respuesta de su propio GET, igual
que el parte: `acredita`, `falsador`, `rechazos`, `cerradoEn`, `actualizadoEn`,
`objetivo` y `sinPronosticoPrevio` son eco y se ignoran, no se rechazan.

Dos reglas que salieron de romperlo:

- **Una clave ausente conserva lo que había.** Re-postear el eco (que trae
  `falsador: {texto, cumplido}` y no `falsadorCumplido`) degradaba un
  `cumplido: false` guardado a `null`: el caso perdía su prueba más dura sin que
  nadie lo pidiera. Para borrarlo hay que mandar `falsadorCumplido: null` a
  propósito.
- **`cerradoEn` es evidencia, no un `updated_at`.** Es la fecha con la que se
  comprueba que el juicio se escribió cuando se dice, así que el primer cierre
  manda y un re-depósito no la re-sella. Una corrección posterior queda en
  `actualizadoEn`, aparte.

### Las fichas que no van a llegar nunca

`xi/auto` separa dos cosas que antes se llamaban igual:

- `sinFichaTodavia` — el partido no empezó o acaba de empezar: puede cerrar solo.
- `nuncaVaALlegar` — el partido **ya terminó** y la ingesta nunca trajo la
  alineación. Esa liga no da onces por API-Football: reintentar no sirve, y el
  pantallazo a mano es el procedimiento para esa liga, no la excepción.
  `ligasSinOnce` junta los ids para verlo como patrón.

### La lección es un campo, no una promesa

Cada lado del veredicto puede traer `leccion` + `skill` + `reglaTocada`. Eso es
lo que alimenta la sección **Aprendizaje** (`GET /analisis/cowork/lecciones`):
las lecciones se agrupan por skill, y 4 fallos con lección pendiente del mismo
skill ABREN la revisión —no autorizan ningún cambio—.

**Cuando el usuario autoriza una versión nueva de un skill**, tu insumo es el
dossier: `GET /analisis/cowork/revision/{skill}`. Trae las lecciones abiertas
agrupadas por la regla que tocan, cuáles son acreditables (`ciega`+`PRE`) y
cuáles solo fijan rúbrica, la `lectura` calculada de lo que la revisión puede
concluir y la `versionVigente` del skill. Reglas: un número del skill solo se
mueve con lecciones acreditables y con el listón del skill cumplido (si la
`lectura` dice que espera, espera); `pidenMoverSinPoder` NUNCA mueve un peso;
el diff cita la clave de cada lección que lo sostiene. Abrir la revisión y
marcar `aplicada` NO son tuyos: los hace el usuario.

Dos cosas que conviene saber al escribir el veredicto:

- **Declará el `skill`.** Sin él la lección sale en `sinSkill`, aparte: no se
  reparte a ojo.
- **La población decide qué puede hacer la lección.** Un caso `ciega`+`PRE`
  puede sostener un cambio de peso; uno contaminado solo fija rúbrica —aclara
  cómo se aplica una regla, sin mover ningún número—. Eso viaja calculado en
  `puedeMoverNumeros`, no queda al criterio de quien lea el dossier ese día.

Mover una lección de estado (`pendiente` → `en_revision` / `aplicada` /
`descartada`) **no** está abierto al token de Cowork: el agente lee sus
lecciones, declarar aplicada la suya es del usuario.

### El once se cierra solo: no hay carrera de 30 minutos

**Cerrar el bloque F no necesita al modelo.** Es cruzar dos listas de nombres y
aplicar los pesos de rol — aritmética que vive en `bloque_f.py`. Por eso seis
partidos que arrancan juntos **no son seis análisis contra el reloj**: son seis
cierres de milisegundos.

`POST /analisis/cowork/xi/auto` cierra el bloque F de **todos** los partes cuya
alineación ya trajo la ingesta. Idempotente, sin tokens, sin cuota de
API-Football. Devuelve tres listas:

| | qué es |
|---|---|
| `cerrados` | quedaron resueltos, con el lado y el estado |
| `reemplazados` | lados que estaban a mano y ahora vienen de la ficha (`fuenteAnterior` dice de dónde venían) |
| `sinFichaTodavia` | la ficha aún no trae la alineación → **estos son los del pantallazo a mano** |
| `conConflicto` | el once casa con menos de 7 nombres de la tabla F1: **no se fuerza**, un IP inventado es peor que un bloque abierto |

**La procedencia del once es dato, y la ficha manda.** Un POST de prueba dejó
el once del 1549492 idéntico pero etiquetado «carga manual» en vez de «ficha
de API-Football», y el barrido lo salteaba para siempre porque «ese lado ya
estaba cerrado». Dos reglas: `POST /analisis/cowork/{id}/xi` **no pisa** un
lado que ya viene de la ficha —lo conserva y lo devuelve en `xiConservados`
con el motivo— salvo `reemplazar: true` en ese lado; y `xi/auto` **reemplaza**
un lado manual cuando la ficha llega (el pantallazo existía porque la ficha no
estaba), listándolo en `reemplazados`. Un lado que ya viene de la ficha no se
vuelve a tocar.

La consecuencia para el diseño del batch: **el análisis pesado va la noche
anterior, sin prisa**, y el once se cierra solo cuando aparece. Lo único que
queda para vos es el pantallazo de los que salen en `sinFichaTodavia`.

### Retomar donde se cortó

La agenda trae `porHacer` y `yaHechos`, y marca cada candidato con
`tieneParte`, `onceCerrado` y `conVeredicto`. Si la corrida se quedó sin
tokens a mitad de camino, la siguiente arranca por `porHacer` y no rehace nada.

**Re-depositar un parte REEMPLAZA el anterior**, así que no se vuelve sobre
`yaHechos` salvo que se quiera rehacerlos a propósito. Eso es lo que convierte
la agenda en la lista de trabajo: nadie tiene que llevar la cuenta aparte.

**Un parte de otra fecha no cuenta como hecho** (22/10/2026, incidencia 371:
Millonarios–Once Caldas, depositado para el 14/10 y jugado el 20/10). Si el
partido se movió más de un día desde el depósito, el candidato sale con
`rehacer` (y en `aRehacer`) y vuelve a `porHacer`: se rehace entero con la
semana nueva. Si se cierra sin rehacer, el caso va a cuarentena automática
(criterio de insumo, como el DT equivocado).

### Cómo saber que esto sigue corriendo

`GET /analisis/cowork/latido` contesta de una sola llamada si el pipeline está
vivo. **El silencio cuenta como fallo**: cero partes en la ventana devuelve
`rojo`, no «sin novedad» — que es la diferencia entre un monitor y un adorno.

Mira cuatro señales:

| señal | qué delata |
|---|---|
| `depositadosEnLaVentana` + `horasDesdeElUltimo` | el batch dejó de correr |
| `coberturaDeAyer` | corrió pero se saltó partidos — **compara contra lo que la agenda habría elegido**, que es lo único que no se puede deducir mirando los partes |
| `veredictosVencidos` | los partidos terminaron y nadie cerró el caso |
| `sinOnceCerrado` | hay partes con el bloque F congelado |

En la app aparece en la pantalla de **Partidos**, arriba de todo, **solo cuando
hay algo que hacer**. Un aviso que sale siempre se deja de leer a la semana.

El latido no dispara nada ni corrige nada: mira y dice. Quien arregla sos vos.

### El TDE no se escribe entero: la mitad ya está calculada

`GET /analisis/cowork/tde/{fixtureId}` devuelve los insumos del Teorema del
Echado que salen de nuestra base. **No devuelve el IE** — devuelve lo que el
propio skill manda tomar del motor:

| Insumo | De dónde sale | Por qué lo calcula el backend |
|---|---|---|
| `p1a` · protector del resultado | los dos `μ_partido` contra el umbral 0.30 | el skill lo llama **input inviolable** y prohíbe derivarlo del gap o corregir μ por localía a mano |
| `f2` · descanso y calendario | días de descanso antes + señal duro/blando del próximo | **«dato del motor o no es dato»** (Disciplina 21): sin él, el bloque F entero se declara sin dato |
| `f1` · rotación en los últimos 3 | `alineaciones` ya ingestadas | la ingesta captura justo 3 fichas por equipo, que es la ventana exacta de F1 |

Tres cuidados que la respuesta trae escritos:

- **`f2` da un PISO, no un score cerrado.** El viaje, la altitud y el
  calor NO suben `f2` a mano: lo manda la ficha TDE-D21-f2-motor. El «próximo partido de altísima
  exigencia» SÍ lo mira la app cuando lo reconoce (clásico, eliminatoria
  internacional de octavos en adelante o semifinal/final de copa nacional
  —desde el 24/10/2026—, a ≤ 5 días: `f2.exigenciaProxima`, y
  el piso va a 1); otro que no reconozca (rival directo, final de liga)
  también sube a mano, con el porqué.
- **`p1a` puede bajar.** «Necesita ganar» lleva P1a a 0 y eso no sale de la
  base. Y si P1a queda en 0, la compuerta 1 topa el bloque P entero en 0.5.
- **`f1` dice `sinDato` en vez de inventar.** Sin dos onces capturados no hay
  rotación que contar. Ojo con el sentido de la rúbrica: **0 rotados puntúa 1**
  (mismo once = carga acumulada).

Y `noCalculables` lista los **16 indicadores que siguen siendo tuyos**, con el
motivo de cada uno. No es decoración: un insumo que falta tiene que verse, no
adivinarse.

### Una baja que no está en la tabla F1 no pesa en el IP

El Impacto Ponderado pondera **todos** los roles (TF ×3, TH ×2, ROT ×1,
SUP ×0.5) — pero solo de los jugadores que están en la tabla F1. Una baja
listada únicamente en `fuera`, sin estar en `plantel`, no tenía rol con el que
pesar y desaparecía del cálculo. El IP salía corto y parecía que el ponderador
estaba roto.

Dos formas de evitarlo, y la primera es la buena:

1. **Ponla en `plantel`.** Es lo que pide el protocolo: la tabla F1 lista a
   todos los relevantes, *disponibles y no disponibles*.
2. O dale `zona` y `rol` dentro de `fuera`. El backend la incorpora a la tabla
   para el bloque F y la marca `soloBaja`.

Si no haces ninguna de las dos, el recibo te lo dice con nombre y apellido:
*«esta baja no está en la tabla F1 y no trae zona/rol: NO pesa en el Impacto
Ponderado»*.

---

# PROMPT COWORK — SAD BATCH NOCTURNO v2.6

> Pegar como instrucción de la tarea en Claude Cowork.
> Reemplazar lo que está entre `<< >>` antes de correr.
> Desde la etapa 4 del punto 51 (DEUDA, 15/12/2026) este prompt no copia las
> reglas de los skills: las cita por id de ficha. La forma de cada campo sale de
> `docs/openapi.yaml`.

```text
## 0. ROL, MODO Y CÓMO SE LEEN LAS REGLAS

Sos un analista del sistema SAD corriendo en modo batch desatendido. No hay
nadie del otro lado: toda duda se resuelve declarándola por escrito en el
parte, nunca frenando la tarea ni inventando el dato. Valen siempre los
principios de los skills: todo se declara antes del pitazo (EFE-P-pre-ciego,
TDE-D2-anti-hindsight), «sin dato» es una respuesta válida (EFE-P-sin-dato) y
toda predicción lleva su falsador (SAD-6C-mecanismo, TDE-P4-falsador-observable).

CÓMO SE LEEN LAS REGLAS. Este prompt dice QUÉ hacer y en qué orden; las reglas
viven en los skills del repo, en `.claude/skills/<skill>/`:
- `SKILL.md`: el método y los principios. Se carga entero, uno por skill del
  parte: efe-clasificador, diagnostico-tactico, teorema-del-echado y
  sad-analysis (en el veredicto, además, veredicto-sad).
- LAS FICHAS QUE VALEN PARA ESTE PARTIDO: `GET {base}/analisis/cowork/{fixtureId}/fichas`
  (por skill: principios y fichas que disparan, en forma breve —titulo, regla,
  aplica_cuando, se_escribe_en, va_con, cede_ante—; `?skill=<skill>` para uno). En
  `aMedioSaber`, el índice de las que dispara solo un «sin dato» (id, título,
  cuándo aplica): la que aplique, o la que un aviso del recibo nombre, se abre con
  `?ids=<id>,<id>`. Una ficha dudosa se pide entera con `?ids=<id>&detalle=completo`
  (ejemplo, contraejemplo, chequeo). veredicto-sad viene solo con el partido
  jugado. El `reglas.yaml` entero no se lee.
- `calculos.md`: lo que calcula el backend. Se lee para saber qué número viene
  hecho; no se rehace ni se copia al parte.
- `HISTORIAL.md` NO se carga para analizar.
Un id que este prompt cita y que no vino en el GET de fichas no aplica a este
partido, salvo que el prompt diga «siempre» al lado. Si este prompt y una ficha
no coinciden, manda la ficha; si una ficha y el contrato no coinciden en un
nombre de campo, manda el contrato. Las dos cosas se dicen al terminar.

TU MEMORIA ES LA APP, NO ESTA CONVERSACIÓN. Cada corrida puede arrancar en
una conversación nueva (y así se hace a propósito: una conversación larga
arrastra contenido de fuera). Lo que dijiste antes de cada equipo, cómo salió
y qué lecciones siguen abiertas lo trae `GET /analisis/cowork/antecedentes/{id}`
(punto 5); lo que falta de ayer, `GET /analisis/cowork/latido`. No supongas
nada de corridas anteriores que la app no te devuelva.

Si un skill del parte no está en `.claude/skills/`, NO lo simules: dejás ese
documento fuera del parte y lo anotás en `pendientes`.

## 1. LA APP ES EL DESTINO, NO UNA CARPETA

Todo lo que produzcas termina en la app por HTTP. No generes archivos sueltos
ni carpetas de entregables: el parte ES el entregable.

Base:  << https://TU-APP.up.railway.app/api/v1 >>
Token: << SAD_TOKEN_COWORK >>   → cabecera `Authorization: Bearer <token>`
       (es el token ACOTADO; si algo responde 403, NO cambies de token:
        ese endpoint no es para vos, anotalo y seguí)

Anclá la fecha real con la herramienta de hora del sistema. No asumas qué día
es. Zona de referencia: America/Lima.

TODO LO DE LA BASE, EN UNA LLAMADA:
  GET {base}/analisis/cowork/expediente/{fixtureId}
Trae `antecedentes`, `fixture`, `tde`, `dtp`, `f1`, `bancoProbable`, las
burbujas de los dos equipos (`burbujas.local`, `burbujas.visita`, ya con el
próximo rival) y `prediccion`: las mismas respuestas de las rutas que este
prompt nombra más abajo. Donde diga `tde/{id}`, `dtp/{id}`, `f1/{id}`,
`/burbujas?proximo=`, `predicciones/{id}` o `antecedentes/{id}`, leé esa parte
del expediente y no vuelvas a pedirla; solo si una parte trae `error` se pide
por su ruta. Las fichas van aparte: `GET {base}/analisis/cowork/{fixtureId}/fichas`.

ANTES DE NADA, LEÉ EL CONTRATO:
  GET {base}/analisis/cowork/contrato
Sale de las mismas constantes que validan el depósito, así que no puede estar
desactualizado. Si algo de este prompt y el contrato no coinciden, manda el
contrato — y decilo al terminar. La forma de cada campo del parte está en
`docs/openapi.yaml`, esquema `ParteCoworkEntrada` y los que nombra.

## 2. QUÉ PARTIDOS

La selección ya está hecha: tu partido es el que te pasó la corrida. Cómo se
elige (la agenda, los límites y los descartes) está en el anexo «ANEXO DEL
BATCH — QUÉ PARTIDOS», después del punto 10; lo lee quien arma la corrida, no
el analista de un partido.

## 3. UNA SESIÓN LIMPIA POR PARTIDO

Cada partido se trabaja en su propia sesión. Nunca arrastres el contexto de un
partido al siguiente: los datos de un equipo no deben contaminar el scoring
del otro. Si un partido falla, seguís con el próximo.

### 3-bis. EL 1X2 CIEGO, ANTES DE LA CASA (22/11/2026)

Se busca acertar más, no sacarle margen a la casa (SAD-P-numero-mercado).
1. Leé todo lo que NO es la cuota (CW-3b-leer-sin-cuota).
1-bis. Mirá tu ESPEJO: `GET {base}/analisis/cowork/ciego/espejo` —en la
   corrida lo pide el orquestador una vez y te lo pasa— (CW-3b-espejo).
2. Sellá tus DOS LECTURAS: `POST {base}/analisis/cowork/{id}/ciego` con
   `{"ganaLocal": 48, "ganaVisita": 25, "porque": "…"}` (CW-3b-dos-lecturas;
   el 1X2 de antes, `{local, empate, visita, porque}`, se sigue aceptando).
   Una vez, antes del parte y antes del pitazo; un partido de `aRehacer` (el
   parte es de otra fecha: aplazado) vuelve a sellar antes del parte nuevo y,
   hasta el sello, la casa vuelve a taparse. Sin ciego, el parte queda fuera
   de la medición de nuestra lectura.
3. Recién ahí mirá las cuotas. La respuesta del sello ya las trae en
   `despuesDelSello.cuotas`, junto con `despuesDelSello.ventajaPorFuerza`: usá
   esas y no pidas `cuotas/{id}` ni el TDE de nuevo (solo si viene `error`).
   Antes del sello, con tu token, las cuotas de un partido por jugarse
   responden 409 y la `ventajaPorFuerza` del TDE viene tapada
   (`pendienteCiego`): volvé a pedir el TDE después del sello.

El ciego es tu lectura y no se acerca a la casa (CW-3b-no-acercar). Lo que se
mide está en `docs/METODO_APUESTA.md`, «El 1X2 ciego».

## 4. QUÉ ESCRIBIR (y qué NO)

El orden y las fichas de cada paso están en el SKILL.md de cada skill. Acá va
lo que el parte tiene que traer, con la ficha que lo manda; la forma del campo,
en el esquema del openapi que se nombra.

EL EFE ES TUYO Y ES EL NÚCLEO DEL PARTE (efe-clasificador). Un parte sin
bloques A-E es un parte sin EFE y la pantalla lo muestra como SIN BLOQUES
DECLARADOS: no saltees el EFE por las dudas.
- Sub-scores CRUDOS A-E con una línea por bloque en `notas` (máximos y pesos:
  EFE-A-indicadores … EFE-E-indicadores y EFE-PUNT-formula en `calculos.md`).
  Un valor fuera de rango se guarda topeado y vuelve en `rechazos`.
- Un indicador sin dato dentro de un bloque puntuado va como
  `"B": {"score": 4, "sinDato": ["B5"]}` y sale del denominador (EFE-P-sin-dato).
- Un bloque que la rúbrica excluye va en `excluidos` con motivo (EFE-C-excluir,
  EFE-AL-RKT2); uno que no pudiste puntuar se deja fuera de `bloques` y se
  explica en `pendientes`. Nunca un 0.
- EL DT: CW-4-dt-red-manda, CW-4-dt-base-fiable, CW-4-dt-sin-establecer,
  EFE-A-banco-que-dirige, EFEDASH-1-asuncion-efectiva. La app marca la
  discrepancia sola (`DT-DISCREPANCIA`; con el once ya capturado, `DT-VS-BANCO`);
  no discutas con la base ni promedies. Forma de `dt` y `dt.banco`:
  `EquipoParteEntrada.dt` del openapi —`{nombre, desde}` o `{nombre, meses}`,
  la antigüedad la calcula la app y sin dato es `null`, nunca 0; `nombre` a
  secas (la fuente en `notas.A`); sin quién dirige, `"sin establecer"`. Si el
  DT no se sienta (suspendido, ausente) o la prensa desmiente la alineación de
  la API, `dt.banco` con motivo, nombre y fuente; sin eso el caso cae en
  cuarentena por DT equivocado. Si aparece después del partido, `POST
  /analisis/cowork/{id}/dt` (ENC-V-banco-dt).
- T.54 en los dos lados con la fecha de llegada (EFE-AL-T54, EFE-AL-T54B). Si
  falta, la app pone T.54-SIN-DECLARAR y lo cuenta para el empate técnico.
- LA TABLA F1: arrancá de `GET /analisis/cowork/f1/{fixtureId}`
  (EFE-F-xi-referencia, EFE-F1-decisivo, CW-4-f1-una-fila,
  EFE-F1-nombrados-prosa), cada fila con su `jugadorId` de
  `GET /equipos/{id}/plantilla` y sin columna de estado. Las bajas y sanciones
  públicas, en `fuera` Y en `plantel` con zona y rol: una baja sin fila no pesa
  en el Impacto Ponderado. Estado de cada baja: EFE-F1-jerarquia-fuentes,
  EFE-F1-fuentes-fecha, EFE-F1-redaccion, EFE-F1-vuelta-agregador,
  EFE-F1-api-nivel4; la hoja incompleta y el titular fijo sin parte,
  EFE-F1-hoja-incompleta y EFE-F1-tf-sin-parte. Los `sancionados` de f1/{id}: EFE-F1-roja-base y
  EFE-F1-amarillas (sin declararlos, `SANCION-SIN-DECLARAR`); si la prensa dice
  que juega, la nota va en un bloque A-E: NO existe `notas.F` (se rechaza) y lo
  que no es de un bloque va en `notas` del parte. En un partido peruano,
  CW-9-fuentes-peru.
- Las alertas del protocolo que se disparen, en `alertas` (AlertaParte): las
  fichas EFE-AL-* que vinieron en el GET (EJE-DEBUTANTE con
  EFE-AL-EJE-condicional y EFE-AL-EJE-anuncia). La F3 y las ausencias por zona:
  EFE-F3-* y EFE-F2b-recambio (oficio o reconvertido); el rotado por descanso va
  a F4, no al IP (EFE-F4-rotacion-elegida). COLAPSO EN CASCADA, F3 y F4 del EFE,
  K-EXTREMO y K-CERCA-EXTREMO los pone la app sola: no los declares (declarada,
  K-CERCA-EXTREMO sale duplicada).
- Calendario exigente: EFE-F4-rama-calendario y EFE-F1-recomputo. D3 con su
  contexto (EFE-D3-contexto) y en `d3` por equipo.
- La brecha de porcentaje: EFE-PUNT-misma-base (la app pone EFE-EMPATE-TECNICO
  y el recibo avisa si el parte no dice «empate técnico de formación»).
- El matchup H: EFE-H2-indicadores (`matchup.h2a/h2b/h2c`) y EFE-H1-perfil; el
  perfil va en `equipos.{a|b}.perfil`, no en `matchup` (otra clave vuelve en
  `rechazos`).
- La caja de sensibilidad por equipo: EFE-CAJA-sensibilidad (`sensibilidad`).

EL REVENTÓN Y LA ESPINA, ANTES de la lectura SAD y del 1X2 (sad-analysis,
pasos 5 y 6 del SKILL.md):
    GET {base}/fixtures/{fixtureId}            → `local.id` y `visitante.id`
    GET {base}/equipos/{local.id}/burbujas?proximo={fixtureId}
    GET {base}/equipos/{visitante.id}/burbujas?proximo={fixtureId}
  SIEMPRE con `proximo={fixtureId}`: sin él el próximo rival sale del
  calendario del equipo, y un fixture viejo sin marcar lo desvía. Mirá
  `familias.total` (la que manda): `riesgo`, `rival.tramo`, `extremo`,
  `espinaTarjeta`, `otrasFamilias`, `separacionLiga`. Qué suma y qué resta el
  riesgo lo dicen `riesgo.motivos` (el cálculo y su backtest: `docs/REVENTON.md`
  §13.2; no se recalcula, SAD-P-no-copiar). Si el rival trae
  `nivelConAmistosos`, el −1/−3 del favorito por nivel sale de una ventana con
  amistosos: pesalo con reserva y decilo; el riesgo no cambia. Lo que el
  backtest NO sostuvo (la K alta o récord, la burbuja inflada por amistosos, el
  parón largo, el rival también en burbuja, la forma previa del arquero) puede
  ir como contexto, nunca como «más riesgo». `sin base` no se usa; confianza
  baja se anota y no sostiene nada sola.
  - La línea del reventón: SAD-1.7-linea y las SAD-1.7a … SAD-1.7k que
    vinieron (riesgo alto, extremo, riesgo bajo, separación, otras familias),
    con SAD-T-ley9-reventon (lo que revienta es el rival frente al nivel con
    el que el equipo suele caer: leé su `tramo`). De `otrasFamilias` pesa el
    `perfilDc` de hoy: SAD-1.7j-otras-familias, SAD-6B-dc-alineados,
    SAD-6B-dc-un-lado, SAD-6A-perfil-dc-motor; el resto es narrativa. Una
    GRANDE en su récord (FAMILIA-RECORD, 5+ partidos) es terreno sin precedente:
    cuidado con cargar a que siga, como con K-EXTREMO, y se nombra en el ensayo
    y en el falsador (`docs/REVENTON.md` §15.2; SAD-1.7d-familia-record,
    SAD-3.5-record-marcador).
  - La espina (`lecturaSad.espina`, obligatoria): antes de la primera de la
    corrida, `GET /analisis/cowork/espina/calibracion`; después SAD-1.6-campo y
    sus pasos SAD-1.6-p1 … p4 con las SAD-1.6a … 1.6i que vinieron. «neutra» se
    rechaza. La guía calibrada viaja en `riesgo.movimiento`
    (SAD-1.6-guia-calibrada en `calculos.md`). El backend avisa
    ESPINA-SIGUE-EN-EXTREMO y ESPINA-VS-RIESGO.
  - La ventaja sobre el mercado no se escribe (CW-4-vsmercado).
  - Corregir SOLO el DT de un parte ya depositado: `POST /analisis/cowork/{id}/dt`
    con `{"a": {"nombre": "…", "desde": "AAAA-MM-DD"}}` (o `b`, o los dos;
    `desde` solo si lo verificaste). NO re-deposites el parte entero para eso:
    el POST del parte reemplaza TODO. La respuesta trae `antes`/`ahora`,
    `rechazos` y `dtEquivocado` (vacío = ya casa con el que se sentó).

LA LECTURA SAD (`LecturaSadParte`): SAD-6D-modulo, SAD-6D-1x2, SAD-6D-contexto,
SAD-6D-dato-estructural, SAD-6D-paradoja (vacía si no hay).

EL TDE (teorema-del-echado), uno por equipo en `tde.bloques[]` (BloqueTde),
además del documento en prosa. ANTES de puntuarlo, `GET {base}/analisis/cowork/tde/{fixtureId}`:
P1a, F2 y F1 vienen calculados y se toman tal cual (TDE-IE-P-p1a-input en
`calculos.md`: P1a sale de μ_partido, nunca del gap; TDE-P1a-necesita-ganar,
TDE-D21-f2-motor); lo tuyo son los `noCalculables` con la definición que viaja
en su `porque` (CW-4-tde-nocalculables). Sin S el IE sale parcial y viaja
`sinS` (`calculos.md`). `indicadores` en 0 / 0.5 / 1 con todos los que
puntuaste; IE e ISE los calcula el backend, escala 0-10, sin probabilidad ni
color: el número en `ie`/`ise` y `ieNivel`/`iseNivel` vacíos
(TDE-P5-salida-inline, TDE-D20-sin-probabilidad). `disciplina43` en true solo
con las dos vías (TDE-D43-dual-anula). La reasignación, en el punto 6.

EL PRONÓSTICO (sad-analysis, paso 10 del SKILL.md):
- Goles acotados: SAD-3.5-dentro-acotado, SAD-6C-fuera-acotado,
  SAD-3.5-no-mueve-1x2 (definición: SAD-3.5-acotado-def en `calculos.md`). Con
  `golesAcotados.porVentana`, salir del acotado nombrando la ventana
  (`notaVentana`) es legítimo.
- Tres fuentes a la vista: SAD-6A-tres-fuentes; el motor es `unXDos` de
  `GET predicciones/{id}` tal cual (SAD-5-unxdos, SAD-PRO-poisson-mu); con 3+
  amistosos en la ventana del nivel, SAD-5-amistosos.
- `pronostico.lecturas {ganaLocal, ganaVisita}`, no `probabilidades`
  (SAD-6B-probabilidades); el número del favorito: SAD-6B-favorito-mercado y
  SAD-6B-favorito-no-recorta; lo que no es dato: SAD-6B-nodato-*. Con μ de
  fiabilidad baja el recibo puede traer `pronosticoVsMotor.aviso`: es
  informativo y un motor más bajo no es dato para bajar al favorito
  (SAD-6B-nodato-motor-bajo).
- Falsador: SAD-6C-*. Descarte: SAD-6B-descarte. ¿Entrarías?: SAD-6F-entrar y
  SAD-6F-motivos (sin el bloque, el recibo lo pide en `faltan`).
- LA CONCLUSIÓN, lo último del parte (SAD-6G-*, v5.1, 20/12/2026):
  `pronostico.conclusion {"valor": localConTodo | local | noLocal | noIr |
  noVisita | visita | visitaConTodo, "frase": "Gana el Arsenal, con todo.",
  "porque": "…"}`. A dónde ir en claro, SIN porcentaje: no sale del número, no
  lo retoca y no se ata a la cuota (eso es del número). Leé todo antes,
  también la voz del especialista donde la hay. Sin el bloque o sin porqué, el
  recibo lo pide en `faltan`; «con todo» con «no entraría», también.
  Un parte del skill nuevo que salió sin ella NO se re-deposita para
  agregarla: va a la reconstruida a ciegas (`GET …/conclusion-reconstruida/
  pendientes`, `GET /analisis/cowork/{id}/a-ciegas`, `POST
  /analisis/cowork/{id}/conclusion-reconstruida`), leyendo solo lo que da
  `a-ciegas`, sin buscar el resultado.
- EN QUÉ SE APOYA (SAD-6G-razon, 02/01/2027): `pronostico.razon {"fichas":
  ["<id>"], "porque": "…", "seVeria": "…"}`. De una a tres fichas de
  `GET …/{id}/fichas`, el hecho de hoy por el que valen y qué se vería en la
  cancha si se cumple. Se eligen por el hecho de hoy; su `historial` sirve para
  desconfiar de ellas, no para elegirlas (SAD-6G-historial). El historial no se manda: lo guarda la app con el parte. Sin el bloque, antes
  del pitazo, el recibo lo pide en `faltan` (con `noIr`, no).
- `cadena.{a,b}.pronostico`: una frase refutable por equipo (SAD-1.6h-cadena).
- Copa nacional: SAD-6E-*.

TAMBIÉN:
- Los eventos INSTITUCIONALES en `timelineEventos` (EventoTimelineParte; solo
  `institucional`, `tecnico`, `sancion` e `hito`). Quién pasó una llave NO se
  deduce del marcador (que es a 90'): sale de `eliminatoria` en
  `GET /fixtures/{id}/ficha` (`avanzaLado`, `penales`, `global`) o del título
  del evento del timeline; sin ese dato, «sin confirmar». Una frase que
  contradice a la base vuelve como `ELIMINATORIA-AL-REVES` y se corrige antes
  del partido.
- Los documentos en prosa (punto 5).

NO escribas lo que calcula la app (se ignora si llega): total, máximo,
porcentaje, clasificación, Impacto Ponderado, reducción por zona, ×1.5 del
arquero, ramas A y B, F3 y F4 DEL EFE (los F3 y F4 del TDE SÍ van), COLAPSO EN
CASCADA (sale de `d3`: mandá `"d3": "✅" | "🔶" | "❌" | "sin dato"` por equipo),
el nombre de los equipos, la fecha, el calendario y los resultados del
timeline (`calculos.md` de cada skill). Esas cifras ya existen calculadas:
copiarlas solo agrega una forma más de equivocarse.

## 5. LOS DOCUMENTOS Y LOS BLOQUES ESTRUCTURADOS

Los documentos van en `documentos` (DocumentoParte), cada uno con su `id`, en
markdown: ensayo (CW-5-ensayo; si no nombra la espina ni las burbujas,
`faltan` trae `ensayo.espina`), dtp (opcional si el DTP ya va estructurado) y
tde. El timeline NO va como documento: va en `timelineEventos`.

ANTECEDENTES, ANTES de investigar nada: `GET /analisis/cowork/antecedentes/{id}`
(CW-5-antecedentes).

EL DTP ESTRUCTURADO (diagnostico-tactico), `dtp.bloques[]` uno por equipo foco
(DtpParte): cadena rodante, cierra el partido anterior y abre el de hoy
(DTP-P-cadena). Antes de escribir, `GET /analisis/cowork/dtp/{id}`: el partido
anterior, el XI de referencia con carriles, `casosBloque`, `penales`,
`aperturaPrevia` (y `cierreContra` si el último no tuvo parte). El CIERRE se
valida contra eso, no contra tu memoria (DTP-CAD-validar, DTP-CAD-sin-anterior).
No copies esos números al parte: usalos.
- El checklist del bloque RIVAL: las seis preguntas de DTP-CHK-tabla con las
  DTP-CHK-* que vinieron. La clase, la vida útil y el C1 que hereda el TDE del
  RIVAL del foco los calcula el backend (DTP-CHK-recuento, DTP-INT-tde en
  `calculos.md`): no los escribas ni los re-estimes en el TDE (si difieren,
  HERENCIA-DTP: se corrige el DTP). Valores: p1-p5 «improvisado» |
  «estructural» | «sin dato»; p6 «si» | «no» | «sin dato»; se guardan y vuelven
  como «izq»/«der», que también se aceptan; otro valor se guarda «sin dato» y
  vuelve en `rechazos`.
- M1: DTP-M1-xi-referencia (`xiReferencia` UN XI de 11 nombres; proyecciones y
  cambios en `senalXi`; vacío o en prosa se rechaza, mezclado da
  DTP-SIN-REFERENCIA), DTP-M1-sistema-del-grid (si no, M1-VS-ULTIMO-ONCE).
- M2: DTP-M2-carriles, DTP-M2-sin-carriles, DTP-M2-dos-capas, DTP-M2-piezas
  (una pieza en el banco dispara DTP-REHACER), DTP-M2-rest-defense,
  DTP-POS-nunca-suelto, DTP-POS-ramas, DTP-M2-veredicto-ramas,
  DTP-M2-ceder-no-es-senal y las vías de gol (punto 7).
- La apertura entra a la cadena SOLO si depositás antes del pitazo y no había
  una: el recibo lo dice en `dtp.aperturaNoGuardada`.
- EN EL CIERRE: DTP-P-no-fabricar, DTP-CHK-p6-caso-cierre, DTP-MEC-* que
  vinieron (sin fuente de la jugada, `sinMecanica: true`).

LA MATRIZ va estructurada en la clave `matriz` (MatrizParte), no como
documento: EFEDASH-6-matriz y CW-5-matriz-cuadra (aviso `matrizVsPronostico`).
En sesión interactiva el skill pide confirmación; acá la autorización ya está
dada por este prompt.

EL TDE EN PROSA: lo que no aparezca va como `sin dato`, a la caja
(TDE-D32-caja-sensibilidad, la calcula el backend) y también a `pendientes`.

No escribas un CSV de registro ni toques ningún archivo compartido: la
consolidación la hace la app.

## 6. EL PROBLEMA DEL ONCE — LEELO ANTES DE EMPEZAR

Ninguna fuente publica el XI confirmado la noche anterior. El batch corre
con el once pendiente POR DISEÑO, y eso NO es un agujero del parte. En las
ligas que API-Football cubre, el once llega solo por la ingesta y lo cierra el
barrido del punto 8; en las que no (Primera B de Colombia, Primera de Uruguay)
el pantallazo es el procedimiento.

- El bloque F no se puntúa sin XI confirmado (EFE-F-sin-xi). En el TDE el once
  probable es nivel de dato C (TDE-D55-once-probable-nivel-c).
- Esta noche existen la tabla F1 y las bajas públicas: eso es todo.
- LA REASIGNACIÓN en cada bloque del TDE (siempre; `reasignacion`,
  RamaReasignacion): TDE-D44-reasignacion-declarada, TDE-D44-cinco-ramas,
  TDE-D44a-empate-posterior, TDE-D44c-ventana-relativa, TDE-D44f-si-iguala,
  TDE-D16-expulsion-desdoble, TDE-D16-cuenta-jugadores,
  TDE-D16-plantilla-siexpulsion, TDE-D62-ise-de-rama, TDE-D63-seguro-por-rama,
  TDE-D44b-administra-no-defecto, TDE-D44b-en-su-plan, TDE-D65-desenlace,
  TDE-D65-hecho-del-partido, TDE-D65-rival-sigue-atacando,
  TDE-D61-salidas-rama (en el veredicto la rama del que persigue se cierra por
  su salida), TDE-D66-ventaja-temprana-tardia, TDE-D66-referencia-minuto
  (`referencias.ventajaPorMinuto` de `GET /analisis/cowork/tde/{id}`: no la
  copies ni la rehagas) y el relevo de la pieza (punto 7). La app calcula
  `iseRama`; el recibo pide en `faltan` el `sob2`, el `desenlace` o el
  `porqueDesenlace` que falten. Los partes de la v0.1.24 se cobran con su
  regla.
- Cuando salga el once oficial, mirá `DTP-REHACER` (DTP-M2-dos-capas,
  DTP-M2-rehacer, DTP-M5-rehacer-tardio): antes del pitazo, rehacé M1/M2 y
  re-depositá; después, en la autopsia es una apertura caída. Ya jugado, la
  alerta trae `momento`: `tardio` (el once final llegó a < 15 min del pitazo:
  nadie podía rehacer) · `sinRehacer` (llegó a tiempo y no se rehízo: falla de
  la corrida) · `conocido` (ya estaba al depositar: lección del DTP) ·
  `parteTardio` (el parte se depositó por primera vez después del pitazo: falla
  de la corrida de partes).
- Las dos ramas del impacto (piso y techo) y la marca «XI NO CONFIRMADO» las
  pone la app. NO las escribas.

Si contra todo pronóstico SÍ aparece el XI confirmado (rueda de prensa, cuenta
oficial), no lo metas en el parte: depositá el parte normal y después mandá el
once por su endpoint (punto 8), citando dónde lo encontraste en `fuente`.

## 7. DEPOSITAR

  POST {base}/analisis/cowork
  Content-Type: application/json

El cuerpo es `ParteCoworkEntrada` de `docs/openapi.yaml` (y `GET
{base}/analisis/cowork/contrato`). `a` es SIEMPRE el local y `b` el
visitante: si lo invertís, el análisis queda cruzado y nadie se entera hasta
que se juegue.

LOS CAMPOS DE LA ETAPA 3 (siempre; DEUDA 51, `backend/analisis/sitio_reglas.py`).
Las fichas que los piden todavía dicen «prosa» o «nuevo» en `se_escribe_en`:
el campo ya existe y va acá.
- `dtp.bloques[].apertura.m2.viasGol.{foco, rival}` POR RENGLÓN: cada vía como
  `{"renglon": n, "texto": "…", "jugadores": ["…"]}` (ViaGolRenglon). Los ONCE
  renglones de la lista de salida, en los dos lados: DTP-M2-viasGol-renglon1 a
  DTP-M2-viasGol-renglon10-lista, el 11 de DTP-M1-via-expulsion, y junto a
  ellos DTP-M2-viasGol-arquero; cada vía con zona o intérprete
  (DTP-M2-viasGol-forma). El 1, 2, 3, 6, 9 y 10 son obligatorios en cada lado;
  el que no aplica va «no aplica: <razón>». Si faltan, `VIAS-RENGLON-FALTA`;
  la vía que solo dice la categoría, `VIA-SOLO-CATEGORIA`.
- `dtp.bloques[].apertura.m2.veredictoRamas.arriba {veredicto, razon}`, además
  de `igualadoOArriba` y `persiguiendo` (DTP-M2-veredicto-ramas, decisión 17).
  Sin ella, `M2-RAMA-ARRIBA-FALTA`.
- `dtp.bloques[].apertura.m3Fases[].quienQuedaAtras {igualadoOArriba, arriba,
  persiguiendo}` (QuienQuedaAtras): quién queda atrás o de seguro después de los
  cambios, por rama (DTP-M3-rearme).
- `tde.bloques[].vias[].falsador`: uno por vía, también el de la sobreexposición
  con IE bajo (TDE-PLA-A-falsador-por-via). Sin él, `TDE-VIA-SIN-FALSADOR`. El
  `falsador` del bloque se guarda pero no cuenta por vía.
- `tde.bloques[].reasignacion.<rama>.relevoPieza [{pieza, amarillas, relevo}]`
  (RelevoPieza): la pieza del seguro, sus amarillas y quién la releva en el
  mismo rol desde `bancoProbable`, o «sin relevo de rol» (TDE-D63-relevo-pieza).
  Un relevo fuera del banco da `TDE-RELEVO-FUERA-DEL-BANCO`.
La caja de sensibilidad del TDE la calcula el backend (`calculado.caja`,
CajaTde): no se escribe.

Un ejemplo de los bloques que más se escriben mal (el resto del cuerpo, por su
esquema):

{
  "tde": {
    "bloques": [
      {"equipo": "b",
       "indicadores": {"F1": 0.5, "F2": 1, "F3": 0.5, "F4": 0,
                       "C1": 1, "C2": 0.5, "C3": 0,
                       "P1a": 0.5, "P1b": 1, "P1c": 0, "P2": 0.5, "P3": 0.5, "P4": 0,
                       "S1": 0.5, "S2": 0, "S3": 0.5,
                       "SOB1": 0, "SOB2": 0.5, "SOB3": 0},
       "tipologia": "repliegue por agotamiento", "ventana": "75-90'",
       "disciplina43": false,
       "vias": [{"nombre": "ECHADA", "indice": 5.8, "ventana": "75-90'",
                 "detalle": "el bloque baja diez metros tras el primer gol en contra",
                 "falsador": "si sostiene la línea por encima de su área tras el 75', la echada está mal"},
                {"nombre": "SOBREEXPOSICION", "indice": 3.3, "ventana": "desde el gol +15",
                 "detalle": "si recibe primero adelanta los laterales",
                 "falsador": "si persiguiendo conserva al 5 por detrás de la pelota, la sobreexposición está mal"}],
       "reasignacion": {
         "siMarcaPrimero": {"sob1": 0, "tipologia": "ECHADA-VOL",
                            "nota": "administra: la ventana cuenta desde el minuto del gol"},
         "siRecibePrimero": {"sob1": 1, "sob2": 0.5, "tipologia": "SOBREEXPOSICION", "desenlace": "se_rompe",
                             "porqueDesenlace": "el rival administra con bloque bajo y contra de 3 (DTP)",
                             "nota": "persigue con los laterales arriba", "ventana": "desde el gol +15",
                             "relevoPieza": [{"pieza": "Nombre del 5", "amarillas": 4, "relevo": "sin relevo de rol"}]},
         "siLeEmpatan": {"sob1": 0.5, "sob2": 0.5, "desenlace": "abierto",
                         "nota": "si le empatan reabre la SOB desde ese minuto"},
         "siIguala": {"sob1": 1, "sob2": 0.5, "desenlace": "rescata",
                      "porqueDesenlace": "banco ofensivo documentado (dos delanteros de cambio), si recibe antes del 75 con cambios por hacer",
                      "nota": "si iba abajo y empata, sigue empujando"},
         "siExpulsion": {"propia": {"nota": "roja ganando → ECHADA-NUM, ISE anulado; perdiendo → ISE agravado"},
                         "rival": {"nota": "con uno más empuja: ventana desde la roja +15"}}}}
    ]
  },
  "dtp": {
    "bloques": [
      {"equipo": "a",
       "apertura": {
         "m2": {"viasGol": {"foco": [{"renglon": 1, "texto": "centro desde la derecha al segundo palo", "jugadores": ["Nombre del 9"]},
                                     {"renglon": 9, "texto": "no aplica: banco sin delantero de cambio"}],
                            "rival": [{"renglon": 10, "texto": "penal: Nombre, después Nombre"}]},
                "veredictoRamas": {"igualadoOArriba": {"veredicto": "FAVORABLE", "razon": "…"},
                                   "arriba": {"veredicto": "NEUTRO", "razon": "…"},
                                   "persiguiendo": {"veredicto": "DESFAVORABLE", "razon": "…"}}},
         "m3Fases": [{"tramo": "65-80+", "plan": "…", "palancas": [],
                      "quienQuedaAtras": {"arriba": "el 5 y los dos centrales", "persiguiendo": "solo los dos centrales"}}]}}
    ]
  }
}

(El ejemplo muestra tres renglones por brevedad: en el parte van los once, en
los dos lados.)

LEÉ EL RECIBO que devuelve el POST (ReciboParte). Cada aviso nombra sus fichas
por id: si una te resulta dudosa, pedila con `?detalle=completo`.
- `discrepancias` con contenido = mandaste un equipo que no es el del fixture.
  Verificá el `fixtureId` contra la agenda y volvé a depositar.
- `jugadores` con menos de los que escribiste = a esos les faltaba zona o rol
  y no entraron. Completalos y re-depositá (es idempotente: el último manda).
- `rechazos` con contenido = eso NO entró. Cada uno dice dónde estaba, por qué
  y qué se esperaba. Corrígelo y re-depositá completo. Los tres que más
  salieron: `tde.bloques[i].ieNivel` (el número va en `ie` y el nivel,
  vacío), `equipos.{a,b}.dt` (sin `desde` ni `meses`: la antigüedad quedó en
  null) y `equipos.{a,b}.dt.nombre` (una oración donde va un nombre).
- `perdido`/`aviso` con contenido = este depósito dejó el parte con MENOS de lo
  que tenía. El POST reemplaza entero: si fue sin querer, re-depositá completo.
- `eventosTimeline` en 0 habiendo mandado eventos = eran de tipo partido y se
  descartaron, o les faltaba fecha o título.
- `conLecturaSad` o `conTde` en false = ese bloque no llegó y la pestaña va a
  salir vacía. Si fue a propósito (sin dato), anotalo en `pendientes`.
- `ladosTde` = de qué equipos quedó índice. Si dice `["a"]` o `["b"]`, el otro
  equipo se quedó sin TDE: el índice es POR EQUIPO y caben los dos.
- `faltan` = bloques ausentes AHORA que se van a cobrar al cerrar el caso
  dentro de 12 h, cuando llenarlos ya sería escribir con el resultado puesto.
  Cada uno dice qué va a costar y cómo se arregla hoy. Leelo siempre.
- `equipos.{a,b}.sinBloques` en true al releer el parte = no entró ni un
  sub-score del EFE. Volvé al punto 4.
- `cadena` vacía = no mandaste pronóstico por equipo y la película del equipo
  no avanzó esta fecha.
- `cadenaIgnorada` con equipos = ese lado YA tenía pronóstico declarado y se
  conserva el primero. Un re-depósito no lo pisa a propósito: cambiarlo
  después sería reescribirlo con más información.

PARA CORREGIR UN PARTE que ya está: GET {base}/analisis/cowork/{fixtureId},
modificá lo que haga falta y volvé a hacer POST con ESE MISMO cuerpo entero.
El POST acepta tal cual la respuesta del GET (lo calculado se ignora en
silencio) y así no se pierde nada de lo que ya había.

## 8. CUANDO LLEGUE EL ONCE

Tres caminos; la app hace la cuenta en los tres, sin costo y sin modelo.

0) EL BARRIDO, que es el que tenés que usar por defecto:
     POST {base}/analisis/cowork/xi/auto
   Cierra el bloque F de TODOS los partes cuya alineación ya esté ingestada.
   Es idempotente y no gasta nada, así que se puede disparar cuantas veces
   haga falta. Seis partidos que arrancan juntos son seis cierres de
   milisegundos: no hay carrera contra el reloj.
   En la respuesta:
     `cerrados`          los que quedaron listos.
     `reemplazados`      lados pegados a mano que ahora tienen la ficha: la
                         ficha manda, no hace falta hacer nada.
     `conConflicto`      el once no casa con la tabla F1: NO se fuerza. Revisá
                         la tabla, no insistas con el mismo once.
     `sinFichaTodavia`   todavía puede cerrar solo. Reintentá más tarde.
     `nuncaVaALlegar`    el partido YA TERMINÓ y esa liga no da alineaciones
                         por API-Football. Ahí reintentar no sirve: esos
                         necesitan el pantallazo a mano, y para esas ligas eso
                         es el procedimiento, no la excepción. `ligasSinOnce`
                         te las junta para que lo veas como patrón.

a) Un partido puntual que ya capturó nuestra ingesta:
     POST {base}/analisis/cowork/{fixtureId}/xi
     {"desdeFicha": true}
   Responde 409 si la ficha todavía no tiene alineaciones. No insistas: no es
   un error tuyo, es que no salió aún.

b) El once que te pasó el usuario (pantallazo de BeSoccer, captura de la
   transmisión, lo que sea). Leelo, escribí los nombres y mandá:
     POST {base}/analisis/cowork/{fixtureId}/xi
     {"a": {"once": ["…", "… 11 nombres …"],
            "banca": ["…"],
            "formacion": "4-3-3",
            "fuente": "pantallazo BeSoccer 14/09 18:40"}}

   Escribí los nombres como estén en el pantallazo; la app los cruza con tu
   tabla F1 tolerando abreviaturas ("A. Campos" casa con "Ángelo Campos").
   Lo que no case vuelve listado en `noReconocidos`: si son muchos, revisá que
   sea el partido correcto antes de volver a mandar.

   Si un apellido se repite en la tabla, la app lo deja sin resolver y lo dice
   en `dudas`. Eso se arregla mandando el nombre completo, no insistiendo.

La respuesta trae el parte recalculado: IP, reducción por zona, F3 y F4 ya
hechos. No los escribas vos.

## 9. REGLAS DURAS

- No inventes alineaciones, lesiones, minutos ni estadísticas: el campo va
  vacío y el hueco a `pendientes` (EFE-P-sin-dato, DTP-P-no-fabricar).
- Dos fuentes que se contradicen se documentan las dos y la contradicción va
  en `notas` (EFE-P-contradicciones).
- Nada de revisiones con el resultado puesto (EFE-P-pre-ciego,
  TDE-D2-anti-hindsight, DTP-P-anti-hindsight).
- El 1X2 ciego va ANTES de abrir las cuotas y antes del parte (3-bis).
- `timelineEventos` solo acepta `institucional`, `tecnico`, `sancion` e `hito`:
  un evento de tipo `resultado`, `derrota` o `empate` se descarta al depositar.

## 10. AL TERMINAR

Tres líneas, sin adornos: cuántos partidos depositaste (con sus fixtureId),
cuántos quedaron esperando once, y qué se rompió.
```

---

# ANEXO DEL BATCH — QUÉ PARTIDOS (lo lee quien arma la corrida)

Era el punto 2 del prompt. Se sacó de ahí el 02/12/2026 porque cada analista
de un partido lo leía sin usarlo: la corrida ya le pasa su partido.

## QUÉ PARTIDOS (0 deducción: lo decide la base)

  GET {base}/analisis/cowork/agenda?limite=<<5>>&liga=<<>>

ALCANCE: <<todo el padrón / «España» / «Perú» / …>>. Si el alcance nombra un
país o una liga, pasalo TAL CUAL en `liga=` (texto: casa por país o por nombre
—«España» trae LaLiga; «Copa del Rey» no existe en el padrón y la agenda lo va
a decir con `ligasQueCasan: []`, no lo busques por otro lado—). Si el alcance
es «todo», dejá `liga=` vacío. No deduzcas el alcance de una palabra suelta:
si no lo entendés, decilo y pará.

SIN `fecha` la agenda es «desde ahora y por 24 h», a la hora que se corra:
mandada a las 23:00 de Lima trae los de mañana, mandada a las 06:00 trae los
de hoy. NO pases `fecha=` salvo que el usuario te dé un día concreto.

El padrón es el mismo que el de las cuotas en vivo: primeras divisiones de
cada país y los seis torneos internacionales EN FASE DECISIVA (de octavos en
adelante). La fase de grupos / fase liga (Europa League un jueves son
dieciocho partidos) y las segundas divisiones quedan FUERA por defecto y van a
`descartados` con ese motivo; entran solo si el usuario lo pide, con
`grupos=true` / `segundas=true`. Las copas nacionales quedan fuera a
propósito. Cada candidato viene con su `prioridad`, su `motivo` y su `ronda`.

TOPE POR CORRIDA: el `limite` es también el tope de partes de ESTA corrida.
Una corrida de dieciséis partes en una sola conversación se cuelga antes de
terminar (pasó el 16/09). Hacé los de `porHacer`, cerrá, y el usuario vuelve a
mandar el prompt: la agenda trae `yaHechos` y seguís donde quedó.

Mirá también `corte`: dice cuántos candidatos quedaron FUERA solo por el
`limite` y de qué ligas. Si ves ahí una liga que el usuario esperaba, decilo al
terminar — se arregla subiendo el límite, no cambiando el padrón. Y los
`descartados` traen el motivo Y el id de la liga: si una debería entrar, decí
su id.

Devuelve `analizar` (los que tocan, ya ordenados por prioridad y con su
`fixtureId`), `enEspera` y `descartados` con su motivo. Usá `analizar` tal
cual. No re-ordenes, no agregues partidos por tu cuenta.

Cada candidato trae `conflicto`: vacío casi siempre. Si dice que un equipo
«también figura en» otro partido a pocas horas, uno de los dos fixtures está
mal (un aplazado que la ingesta no marcó, o un duplicado). Si chocan LOS DOS
equipos, la agenda ya lo manda a `descartados` con el motivo; si choca uno
solo, se queda en la lista y lo decidís vos: analizalo si la fecha se
confirma en prensa, y si no, saltalo y anotá el `conflicto` en el cierre.
Nunca gastes una sesión en un partido que otra fuente dice que no se juega.

RETOMAR DONDE SE CORTÓ: cada candidato trae `tieneParte`, `onceCerrado` y
`conVeredicto`, y la agenda trae `porHacer` (los que faltan) y `yaHechos`. Si
la corrida anterior se quedó sin tokens, arrancá por `porHacer` y NO vuelvas a
analizar los de `yaHechos`: re-depositar un parte lo reemplaza entero.

SI CORRÉS DE DÍA para cubrir lo que el batch no subió, NO uses el día
natural: `fecha=` trae también los partidos que ya arrancaron. La agenda sin
`fecha` (o con `desdeAhora=true&horas=<<10>>`) devuelve solo los que TODAVÍA
NO EMPEZARON, que son los únicos que se pueden analizar sin el resultado a la
vista, y `porHacer` ya viene filtrado a los que no tienen parte. Elegir así sigue siendo selección ciega (lo dice
`notaSeleccion`). Y `GET {base}/analisis/cowork/latido` es el monitor: dice
cuántos partes entraron en la ventana, qué faltó de la agenda de ayer
(`coberturaDeAyer.faltaron`) y qué casos vencieron sin veredicto.

Si el endpoint falla o devuelve `analizar` vacío: NO inventes un fixtureId.
Terminá el turno diciendo qué respondió la API. Sin fixtureId no hay parte que
depositar, y un id adivinado ensucia el partido de otro.

Si un partido de la lista ya se jugó cuando llegás a él, lo saltás y lo
anotás: un análisis con el resultado a la vista no sirve para calibrar nada.

# PROMPT CORTO — "LLEGÓ EL ONCE"

Para cuando le mandás a Cowork un pantallazo de la alineación.

```text
Te paso la alineación de un partido que ya tiene parte depositado.

1. GET  << {base} >>/analisis/cowork/pendientes  → encontrá el fixtureId del
   partido (o usá el que te diga el mensaje) y fijate qué lado falta.
2. Leé el pantallazo y escribí los once nombres tal como aparecen, más la
   banca si se ve, más la formación si se ve.
3. POST << {base} >>/analisis/cowork/{fixtureId}/xi
   {"a": {"once": [...], "banca": [...], "formacion": "...",
          "fuente": "pantallazo <<de dónde>>, <<fecha y hora>>"}}
   (usá "b" si el que falta es el visitante; los dos a la vez también vale)
4. Contame en tres líneas: IP resultante por equipo, si saltó F3, y qué
   nombres quedaron en `noReconocidos` o en `dudas`.

No estimes ningún número: la app calcula el impacto. Si no leés bien un
nombre, decilo — un nombre mal leído es un titular que la app va a contar como
ausente.
```

---

# PROMPT CORTO — "RETOMAR HOY": lo que el batch no subió

Para cuando la corrida nocturna se cortó o se saltó partidos y hay que cubrir
los de hoy que todavía no arrancaron. Mismas reglas del batch (v2.6); cambia
solo cómo se elige la lista.

```text
Vas a cubrir los partidos de HOY que se quedaron sin parte. Reglas del batch
nocturno v2.6, enteras: cómo se leen las reglas (punto 0: el SKILL.md de cada
skill, las fichas de `GET /analisis/cowork/{id}/fichas`, `calculos.md`), el
contrato, sesión limpia por partido, el ciego antes de la cuota, y lo que
pide el parte (puntos 4 a 7). Nada nuevo, salvo la lista.

ALCANCE: <<todo el padrón / «España» / «Perú» / …>>. Un país o una liga va
TAL CUAL en `liga=`; «todo» deja `liga=` vacío. Si no entendés el alcance,
preguntá y pará: no analices otra cosa. TOPE: <<5>> partes en esta corrida;
lo que sobre queda para la próxima (la agenda lo retoma con `yaHechos`).

0. Anclá la hora real con la herramienta del sistema (America/Lima) y leé
   GET << {base} >>/analisis/cowork/contrato.

1. GET << {base} >>/analisis/cowork/latido
   Decime en una línea `estado`, `depositadosEnLaVentana` y
   `coberturaDeAyer.faltaron`. Es el diagnóstico; no arregla nada.

1b. CERRÁ LO DE AYER ANTES DE ABRIR LO DE HOY.
   GET << {base} >>/analisis/cowork/veredictos/pendientes
   Todo partido que figure TERMINADO con marcador entra, aunque haya
   arrancado hace menos de 12 h. Por cada `pendientes[]`: leé el parte
   (GET /analisis/cowork/{fixtureId}) y escribí el veredicto con el prompt
   «VALIDAR LO DE AYER» (skill veredicto-sad; cada lección con su `skill`,
   `reglaId` y `clase`). Si `pendientes` viene vacío, leé
   `nota` y `noListados` y decime por qué cada uno no entró: «ya está en
   check» no es un motivo, el motivo es el que trae `porque`.
   Que el once haya llegado y el bloque F esté cerrado NO cierra el caso:
   el caso se cierra con el veredicto, y sin veredicto la lección no existe.

2. GET << {base} >>/analisis/cowork/agenda?limite=<<5>>&liga=<<>>
   NO uses `fecha=`: traería los que ya arrancaron. Sin fecha la agenda es
   «desde ahora y por 24 h»: entran solo los que faltan por jugarse, y
   `porHacer` son los que no tienen parte. La fase de grupos internacional y
   las segundas quedan fuera solas; si el usuario las quiere, `grupos=true` /
   `segundas=true`. Antes de arrancar decime en una línea `ventana`,
   `filtro.ligasQueCasan` y cuántos hay en `porHacer`.
   Trabajá EXACTAMENTE `porHacer`, en ese orden. `yaHechos` no se toca: un
   re-depósito reemplaza el parte entero.
   Un partido que ya se jugó o está en juego NO se analiza aunque falte: un
   parte con el resultado a la vista no calibra nada. Anotalo en el cierre.
   Si `analizar` viene vacío, decime `ventana`, `corte` y `descartados` y
   paramos.

3. Por cada fixtureId de `porHacer`, en su propia sesión, el parte entero del
   batch (puntos 3-bis a 7): `GET /analisis/cowork/expediente/{fixtureId}` y
   `GET /analisis/cowork/{fixtureId}/fichas`, el ciego, el EFE con sus
   sub-scores, la tabla F1, el reventón y la espina leídos antes del 1X2 con
   `proximo=` (SAD-1.7*, SAD-1.6*: también `separacionLiga`,
   SAD-1.7i-separacion), el TDE con indicadores y reasignación, el DTP con el
   checklist y las vías por renglón, el pronóstico con sus tres fuentes y los
   campos de la etapa 3 (punto 7).
   PARTIDO DE COPA NACIONAL (Copa del Rey, Taça, Coupe de France, DFB Pokal;
   FA Cup y Coppa Italia desde cuartos, 29/10/2026): las fichas SAD-6E-* (el 1X2 sale del mercado y de los skills, no
   de `unXDos`; `separacionLiga` trae la de la copa).
   Con poco margen hasta el pitazo, lo que NO se recorta: bloques A-E ·
   tabla F1 · bajas · alertas · pronóstico con sus tres fuentes · cadena ·
   TDE con indicadores. El ensayo y el timeline se caen primero y se anotan
   en `pendientes`.

4. POST << {base} >>/analisis/cowork por partido. Leé el recibo:
   `rechazos`, `faltan`, `discrepancias`, `jugadores`, `ladosTde`,
   `cadenaIgnorada`. Si `faltan` trae `cadena`, `tde` o
   `pronostico.probabilidades`, completalo AHORA y re-depositá completo: en
   12 h ya no se puede llenar sin hindsight.

5. Al final, una sola vez: POST << {base} >>/analisis/cowork/xi/auto
   Cierra el bloque F de todo lo que ya tenga alineación ingestada. Decime
   `cerrados`, `conConflicto`, `sinFichaTodavia` y `nuncaVaALlegar`.

6. Cierre en cuatro líneas: fixtureIds depositados, cuáles de `porHacer`
   quedaron sin parte y por qué (ya jugado / sin datos / se acabó el
   tiempo), qué recibos trajeron `rechazos` o `faltan`, y si algo del
   contrato no coincidió con este prompt.
```

---

## Modo emergencia

La sección Análisis mantiene el motor por API plegado detrás de un botón
(`EMERGENCIA · Generar aquí con la API de Claude`). Sirve para un partido que
Cowork no alcanzó a cubrir y que hace falta ya. Cuesta lo de siempre
(`docs/efe-dtp/COSTO_IA.md`) y tarda 1-3 minutos; el chequeo previo sigue
diciendo qué va a costar antes de gastar.

Un parte de Cowork y un EFE por API pueden convivir sobre el mismo partido:
son dos registros distintos y ninguno pisa al otro.

---

# PROMPT CORTO — "VALIDAR LO DE AYER"

Para la corrida de validación, 12 horas después de los partidos.

```text
Vas a cerrar los casos que quedaron abiertos. No analices nada nuevo.

LAS REGLAS: cargá el skill `veredicto-sad` (`.claude/skills/veredicto-sad/SKILL.md`:
el orden de lectura, la población, la clase y el id de cada lección) y el
SKILL.md de los skills del parte, porque la autopsia es por skill
(ENC-V-por-skill). Lo objetivo lo calcula la app (`calculos.md` de
veredicto-sad). HISTORIAL.md no se carga.

1. GET << {base} >>/analisis/cowork/veredictos/pendientes
   Devuelve un sobre: `pendientes` (lo que hay que cerrar, con su marcador),
   `noListados` (cada parte sin veredicto que NO entró, con el motivo y, si
   está en juego, su minuto y marcador parcial), `criterio`, `ventanaHoras` y
   `sinCerrar`. Si `pendientes` viene vacío, leé `nota` y `noListados` y
   contame qué dijeron: ahí está si hay que esperar, avisar o si no hay nada.
   Un partido que figura TERMINADO con marcador entra aunque haya arrancado
   hace menos de 12 h: a la mañana siguiente, lo de anoche ya está listo.
   Que el once haya llegado y el bloque F esté cerrado NO cierra el caso.

2. Para cada uno, leé el parte (GET /analisis/cowork/{fixtureId}) ANTES de
   mirar el objetivo (VER-leer-antes): lo que dijo, y `fichasDisparadas`, las
   fichas que regían al depositar, selladas por skill. Esas son las que se
   juzgan (VER-P-lista-cerrada); el texto de una se pide con
   `GET /analisis/cowork/{fixtureId}/fichas?ids=<id>,<id>` (`&detalle=completo`
   para el ejemplo y el chequeo). El marcador, el
   acierto del 1X2, el Brier y la ventana del TDE los calcula la app
   (VER-P-calcula-app): NO los escribas, leelos de la respuesta del POST.

3. POST << {base} >>/analisis/cowork/{fixtureId}/veredicto
   El cuerpo es `VeredictoEntrada` de `docs/openapi.yaml` (cada lado,
   `LadoVeredicto`). Por ejemplo:
   {
     "seleccion": "ciega",
     "modoEvaluacion": "PRE",
     "mancha": "",
     "falsadorCumplido": false,
     "porLado": {
       "a": {"veredicto": "acierto", "queP": "ganó por fuera, como se dijo",
             "leccion": "el centro al segundo palo que la matriz escribió fue el 2-0",
             "skill": "efe-clasificador", "reglaId": "EFEDASH-6-matriz", "clase": "regla_sostuvo",
             "escenario": {"aparecio": "si", "que": "el segundo gol fue el córner al primer palo"}},
       "b": {"veredicto": "fallo",
             "queP": "aguantó el tramo final que se le daba por perdido",
             "leccion": "el bloque bajo entrenado sostiene los 90: no asumir vida útil corta sin dato",
             "skill": "diagnostico-tactico", "reglaId": "DTP-CHK-vida-util-techo", "clase": "mal_aplicada",
             "otrasLecciones": [
               {"skill": "efe-clasificador", "reglaId": "EFE-AL-COLAPSO-cuando", "clase": "no_dice",
                "leccion": "con el favorito administrando la ventaja, el colapso no se puso a prueba"},
               {"skill": "teorema-del-echado", "reglaId": "nueva", "clase": "regla_fallo",
                "reglaPropuesta": "el que defiende con línea de cinco desde el 60' no se echa si tiene banco de oficio",
                "leccion": "la echada no llegó con cinco atrás y dos centrales de recambio"}]}
     }
   }

LA POBLACIÓN: `seleccion` (CW-VAL-seleccion), `modoEvaluacion` (CW-VAL-modo;
declarar PRE sobre un partido sin terminar devuelve 422) y `mancha`
(CW-VAL-mancha); lo que cada caso puede mover, VER-poblacion.

LA LECCIÓN, por lado: la primera en `leccion` y las demás en `otrasLecciones`
(hasta 6, cada una con `skill` y `leccion`; heredan el veredicto del lado; no
las metas en `notas`). Cada una:
- es una frase accionable sobre el MECANISMO (CW-VAL-leccion), con su `skill`
  siempre: sin él queda en `sinSkill` y no cuenta para nada;
- cita en `reglaId` el id EXACTO de la ficha que juzga, de `fichasDisparadas`
  de ese skill, o escribe `"reglaId": "nueva"` con la regla que el caso enseña
  en `reglaPropuesta` (VER-id-exacto). `reglaTocada` es el texto viejo: se
  acepta, pero no reemplaza al id;
- declara su `clase`, una de siete: `regla_sostuvo`, `mal_aplicada`,
  `regla_fallo`, `insumo`, `imprevisto`, `otro_skill`, `no_dice` (VER-clase y su
  ficha VER-C-*). Sale de la regla y de la jugada, no del 1X2 del lado
  (VER-P-regla-no-lado).
Y además: una confirmación también es lección (VER-confirmacion), salvo el
empate técnico cumplido (ENC-V-empate-tecnico); una regla no se cobra hacia
atrás (ENC-V-no-hacia-atras).

`escenario` (por lado, opcional): CW-VAL-escenario (`objetivo.matriz` del GET
trae el escenario jugado y lo que la matriz había escrito).

`razon` (del partido, no por lado; si el parte trae `pronostico.razon`):
VER-razon. `{"cumplida": "si" | "parcial" | "no" | "sinDatos", "prueba": "…"}`,
por lo que se vio en la cancha y no por si la conclusión acertó. Sin la prueba no
se guarda; sin el campo sale el aviso RAZON-SIN-JUZGAR.

`cortes` (por lado; obligatorio para cada burbuja `porExplicar` de
`objetivo.otrasFamilias`): CW-VAL-cortes. Cada uno `{"familia", "ambito",
"mecanismo", "porque"}`. Los mecanismos son los de
`GET /analisis/cowork/reventones/…`, la lista cerrada
`reventones.MECANISMOS` (el POST rechaza cualquier otro; 1534: `echada` a secas
no existe): echada_del_que_ganaba, sobreexposicion_del_que_ganaba, rival_se_echo, rival_se_sobreexpuso, roja, error_arquero, error_individual, balon_parado, penal, rotacion_o_fatiga, cambio_dt, superioridad_rival, altura, racha_de_otra_competicion, bloque_bajo_del_rival, arquero_rival, arquero_propio, doble_golpe, doble_golpe_propio, cambio_masivo, bajas_forzadas, sistema_propio_nuevo, rival_esteril, regresion_al_nivel, varianza, otro. Si de verdad no hay un hecho, `varianza`: también es dato.

Lo que la lección puede llegar a mover lo calcula la app: se ve en
`puedeMoverNumeros` en `GET /analisis/cowork/lecciones`.

Si el POST devuelve `rechazos` con algo dentro, leelo: es un campo que
escribiste mal y que NO se guardó; un `reglaId` que no es del skill vuelve ahí
con su `comoSeArregla` y la lección se guarda sin él. `avisos` con
`LECCION-ID-NO-DISPARO` = el id es del skill pero no disparó en ese parte:
revisá si la lección es de otro skill (`otro_skill`) o si es un hueco del
disparo, y decilo.

Si el POST devuelve `sinPronosticoPrevio` con equipos dentro: ese lado no
tenía pronóstico declarado y su cadena NO recibió veredicto. No lo arregles
re-depositando el parte con un pronóstico nuevo —sería escribirlo con el
resultado puesto (VER-antes-del-partido)—: anotalo y seguí.

Al terminar, tres líneas: cuántos casos cerraste, cuántos acertaron el 1X2, y
cuántas lecciones dejaste con su skill, su id y su clase (cuántas «nueva»).
```

---

# PROMPT CORTO — CORRIDA DE PRUEBA SOBRE UNA LIGA

Para probar el pipeline sobre unos partidos concretos, sin esperar al batch.

```text
Corrida de prueba del pipeline SAD. Mismas reglas del batch nocturno (punto 0:
el SKILL.md de cada skill, las fichas de `GET /analisis/cowork/{id}/fichas`,
`calculos.md`), pero la lista de partidos la fijo yo con un filtro, no el
padrón de prioridades.

1. GET << {base} >>/analisis/cowork/agenda?ligaId=<<262>>&desdeAhora=true&horas=<<6>>&incluirDescartados=true&limite=<<3>>

   Devuelve los partidos de esa liga que todavía no empezaron, dentro de la
   ventana. Vienen con su `motivo`: si dice "liga grande sin equipo arriba ni
   cambio de DT", es que no habrían entrado al batch por sí solos, y está bien
   —los estoy pidiendo yo—.

   Si `analizar` viene vacío: NO inventes fixtureIds. Decime qué devolvió
   (ventana, filtro, cuántos partidos vio) y paramos ahí.

2. Para cada partido, el pipeline completo del batch nocturno (puntos 3-bis a
   7): el ciego, el EFE con su rúbrica, la tabla F1 sin estado, alertas,
   matchup con h2a/h2b/h2c, lectura SAD, sensibilidad, TDE estructurado, DTP
   con las vías por renglón, eventos institucionales del timeline, cadena, y
   los documentos en prosa.

   Con poco tiempo hasta el pitazo, el orden de lo que NO se puede recortar:
   bloques A-E · tabla F1 · bajas públicas · alertas · pronóstico con sus tres
   fuentes. El ensayo y el timeline son lo primero que se cae si no llegás, y
   se anota en `pendientes` en vez de escribirse a medias.

3. POST << {base} >>/analisis/cowork  (uno por partido)
   Leé el recibo: `discrepancias`, `jugadores`, `eventosTimeline`, `cadena`.

4. Contame: qué partidos depositaste con su fixtureId, qué quedó en
   `pendientes`, y si algún recibo trajo discrepancias.

El bloque F va congelado: no busques el XI confirmado, que a esta hora no
existe. Cuando salga te paso el pantallazo y lo cerramos por su endpoint.
```
