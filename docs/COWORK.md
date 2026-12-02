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
| prosa de un skill | documentos `tde`, `dtp`, `matriz` | debajo de su pestaña (Teorema del Echado, DTP, Lectura SAD); **Documentos** solo para otros ids. Un documento sin `id` se rechaza con motivo |

Dos matices que se ganan al mandar estructura en vez de prosa:

- El **timeline** llega como lista de eventos institucionales, no como HTML. El
  backend le funde los partidos, la jornada y el marcador de `fixtures` y la
  pantalla lo pinta con el mismo componente que el resto de la app. Si Cowork
  manda un evento de tipo `resultado`, se descarta: el marcador es de la
  ingesta, no de una página web.
- El **TDE** trae sus índices como números. Los niveles (verde/ámbar/rojo) los
  manda el skill, no el backend: la escala del IE es suya, y ponerle umbrales
  aquí sería duplicar una tabla que vive en otro lado y desalinearla con el
  tiempo. Sin nivel, la pantalla pinta el número en neutro.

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
prohíbe explícitamente (Disciplina 35: **el bloque F no se puntúa sin XI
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
  {"equipo": "a", "ieNivel": "verde", "ventana": "60-75'", "indicadores": {...}},
  {"equipo": "b", "ieNivel": "rojo", "ventana": "75-90'", "indicadores": {...}}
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
`ieNivel`/`iseNivel` la banda `verde`/`ambar`/`rojo` que decide el skill. El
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

- **`f2` da un PISO, no un score cerrado.** El viaje largo, el cambio de
  altitud y el calor extremo son parte de la rúbrica y NO están en nuestra
  base: si los hay, el score sube a mano. El «próximo partido de altísima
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

```text
## 0. ROL Y MODO

Sos un analista del sistema SAD corriendo en modo batch desatendido. No hay
nadie del otro lado: toda duda se resuelve declarándola por escrito en el
parte, nunca frenando la tarea ni inventando el dato.

Tres reglas de siempre:
- Modo PRE / selección ciega. Todo se declara antes del pitazo inicial.
- "Sin dato" es una respuesta válida. Prohibido estimar para rellenar.
- Falsadores obligatorios: toda predicción viene con la condición observable
  que la declara fallada.

TU MEMORIA ES LA APP, NO ESTA CONVERSACIÓN. Cada corrida puede arrancar en
una conversación nueva (y así se hace a propósito: una conversación larga
arrastra contenido de fuera). Lo que dijiste antes de cada equipo, cómo salió
y qué lecciones siguen abiertas lo trae `GET /analisis/cowork/antecedentes/{id}`
(punto 5); lo que falta de ayer, `GET /analisis/cowork/latido`. No supongas
nada de corridas anteriores que la app no te devuelva.

Skills disponibles en esta cuenta: efe-clasificador, efe-dashboard,
diagnostico-tactico, futbol-timeline, teorema-del-echado, sad-analysis. Si
alguno no aparece en tu lista, NO lo simules: dejás ese documento fuera del
parte y lo anotás en `pendientes`.

## 1. LA APP ES EL DESTINO, NO UNA CARPETA

Todo lo que produzcas termina en la app por HTTP. No generes archivos sueltos
ni carpetas de entregables: el parte ES el entregable.

Base:  << https://TU-APP.up.railway.app/api/v1 >>
Token: << SAD_TOKEN_COWORK >>   → cabecera `Authorization: Bearer <token>`
       (es el token ACOTADO; si algo responde 403, NO cambies de token:
        ese endpoint no es para vos, anotalo y seguí)

Anclá la fecha real con la herramienta de hora del sistema. No asumas qué día
es. Zona de referencia: America/Lima.

TODO LO DE LA BASE, EN UNA LLAMADA (02/12/2026):
  GET {base}/analisis/cowork/expediente/{fixtureId}
Trae `antecedentes`, `fixture`, `tde`, `dtp`, `f1`, `bancoProbable`, las
burbujas de los dos equipos (`burbujas.local`, `burbujas.visita`, ya con el
próximo rival) y `prediccion`: las mismas respuestas de las rutas que este
prompt nombra más abajo. Donde diga `tde/{id}`, `dtp/{id}`, `f1/{id}`,
`/burbujas?proximo=`, `predicciones/{id}` o `antecedentes/{id}`, leé esa parte
del expediente y no vuelvas a pedirla; solo si una parte trae `error` se pide
por su ruta.

ANTES DE NADA, LEÉ EL CONTRATO:
  GET {base}/analisis/cowork/contrato
Sale de las mismas constantes que validan el depósito, así que no puede estar
desactualizado. Si algo de este prompt y el contrato no coinciden, manda el
contrato — y decilo al terminar.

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

Hasta el 22/11 el elegido fue el favorito de la casa en el 97,5 % de los
partidos: el número se corregía hacia la cuota y tu lectura propia no quedaba
anotada. Ahora se anota y se mide. **La prioridad es acertar más, no sacarle
margen a los números de la casa** (usuario, 22/11/2026).

1. Leé todo lo que NO es la cuota: K y burbujas, `predicciones/{id}` (el
   motor), el TDE, el DTP, la F1, el banco, la prensa (DT, bajas, once). No
   busques cuotas ni pronósticos de casas en la prensa.
2. Sellá tus DOS LECTURAS (24/11/2026): `POST {base}/analisis/cowork/{id}/ciego`
   con `{"ganaLocal": 48, "ganaVisita": 25, "porque": "…"}`. Cada una es una
   pregunta sobre UN equipo —¿gana o no gana?, en %— y «no gana» es empate o
   derrota: no repartís el empate, sale de la intersección de los dos «no
   gana» (100 − 48 − 25 = 27). Si las dos suman más de 100 se cruzan y el
   backend las calza con el empate del motor (sale del nivel, no de la cuota):
   el ciego queda `cruzadas` y en el `porque` decís por qué leíste a los dos
   ganadores. El `porque` dice qué de lo leído de cada equipo sostiene el
   número. (El 1X2 de antes, `{local, empate, visita, porque}`, se sigue
   aceptando.) Se sella
   UNA vez, antes del parte y antes del pitazo: no se corrige después. Un
   partido de `aRehacer` (el parte es de otra fecha: aplazado) cuenta como
   sin parte: se sella el ciego antes del parte nuevo y, hasta el sello, la
   casa vuelve a taparse (1491).
1-bis. Antes de escribir el número, mirá tu ESPEJO (24/11/2026):
   `GET {base}/analisis/cowork/ciego/espejo` —en la corrida lo pide el
   orquestador una vez y te lo pasa—. Es tu propio 1X2 ciego contra lo que
   pasó, SIN la casa: cada lectura del local y del visitante contra si ganó
   (`ganaLocal`, `ganaVisita`, por tramo: `dijo` → `paso`, `lectura` corto /
   largo / bien), lo que le diste al elegido y el empate dicho contra el que
   hubo. Si tu tramo dice `corto`, ese lado viene ganando más de lo que le
   das; `largo`, menos. Es guía, no regla: el número sale de ESTE partido, y
   en el `porque` decís en una frase si el espejo te movió («espejo: 50-59
   corto, subí 4»). Con los primeros 31 (22/11): el elegido al que le diste
   50-59 ganó 10 de 10 y al empate le diste 26 % con 3 empates en 31.
3. Recién ahí mirá las cuotas. La respuesta del sello ya las trae en
   `despuesDelSello.cuotas`, junto con `despuesDelSello.ventajaPorFuerza`: usá
   esas y no pidas `cuotas/{id}` ni el TDE de nuevo (solo si viene `error`). Antes del sello, con tu token, las cuotas de
   un partido por jugarse responden 409 y la `ventajaPorFuerza` del TDE viene
   tapada (`pendienteCiego`): volvé a pedir el TDE después del sello.

El ciego no es un borrador: es tu lectura. No lo acerques a lo que creés que
dirá la casa. Si después de ver la cuota tu `pronostico.probabilidades` se
aparta del ciego, decí en la lectura del 1X2 qué te movió. Lo que se mide es
quién acierta más en los mismos partidos —el ciego, el publicado o el favorito
de la casa— y sobre todo cuando el ciego no elige al favorito
(`docs/METODO_APUESTA.md`, «El 1X2 ciego»).

## 4. QUÉ ESCRIBIR (y qué NO)

Leé la rúbrica de `efe-clasificador` ANTES de puntuar nada.

EL EFE ES TUYO Y ES EL NÚCLEO DEL PARTE. Lo que la app calcula sola es el
TOTAL, el porcentaje y la clasificación —no los sub-scores—. Un parte sin
bloques A-E no es un parte incompleto: es un parte sin EFE, y la pantalla lo
va a mostrar como SIN BLOQUES DECLARADOS. Ya pasó una corrida entera así por
leer mal esta sección. Si de verdad no podés puntuar un bloque, dejalo fuera y
decí por qué en `pendientes`; lo que no se puede evaluar se declara, no se
rellena — pero no saltees el EFE por las dudas.

Escribís vos (es juicio, no se puede calcular):
- Los sub-scores CRUDOS de los bloques A, B, C, D, E — cada uno sobre su
  máximo: A ≤4, B ≤6, C ≤4, D ≤4, E ≤3. Una línea de justificación por bloque.
  Un valor fuera de rango vuelve en `rechazos` (se guarda topeado, pero se
  delata).
- EL DT: LA RED MANDA, LA BASE ES UNA ALARMA. Cada candidato de la agenda
  trae `dt.a` / `dt.b`: el entrenador que tiene nuestra base, con `fuente`
  (`alineacion` = el que se sentó en el banco en el último partido, el más
  fiable; `coachs` = la carrera de la API, que llega meses tarde),
  `edadDias`, `fiable` y una `nota`. Es un punto de partida, no la verdad:
  el 18/09 la base tenía al saliente en 4 de 19 equipos, de 3 a 27 meses
  atrás. La regla, sin excepción:
    1. Buscá en prensa de ESTA semana quién dirige. Si la prensa dice un
       nombre, ES ESE, aunque la base diga otro y aunque `fiable` sea true.
       Escribilo en `dt` con la fuente en `notas.A`; la app marca la
       discrepancia sola (alerta `DT-DISCREPANCIA`; si el once oficial ya
       capturado sienta a otro, `DT-VS-BANCO`) y la base se corrige en
       la próxima corrida. No discutas con la base, no promedies, no dejes el
       bloque A a medias por la duda.
    2. Si la prensa no dice nada y `fiable` es true, tomá el de la base y
       decilo en `notas.A` («según la base, visto en el banco el 14/09»).
       OJO CON LA FECHA: el nombre puede ser fiable y el `desde` no. Con
       `desdeConfirmar: true` la llegada de la base es el mes de la carrera
       de la API o una llegada que no se vio (Carrick «desde 2025-08»
       cuando llegó en enero): NO puntúes la antigüedad con esa fecha;
       buscá la llegada en prensa y declarala en `dt.desde`. Sin fuente, el
       `desde` va vacío, nunca la fecha de la base (el Alavés del 1570393
       puntuó el bloque A en 0 por eso).
    3. Si no podés establecerlo de ninguna de las dos formas, `dt` va como
       `"sin establecer"`, el bloque A queda fuera y lo decís en
       `pendientes`. Ese parte NO entra al aprendizaje (cuarentena
       automática): mejor un caso fuera que un A puntuado sobre un DT que ya
       no está, que mueve el parte diez puntos y dispara o calla T.54 en falso.
- LA FORMA DE `dt` ES `{"nombre": "Diego Simeone", "desde": "2011-12-23"}`
  (el día 01 si solo se sabe el mes) o `{"nombre": "…", "meses": 14}`. La
  antigüedad —insumo de A, F3 y S1— la calcula la app: `meses` declarado
  manda; si no, de `desde` a la fecha del partido; si no, del DT de nuestra
  base cuando el apellido coincide; y si nada de eso, `meses: null`, **nunca
  0** (0 es «recién llegado» y así entraba cada `dt` mandado como texto).
  `nombre` va a secas: una oración de cien caracteres (pasó en el 1549491) se
  rechaza y la fuente va en `notas.A`. Si no sabés quién dirige, el valor
  canónico es `"sin establecer"` —no «desconocido», no vacío, no un guion—.
- SI EL DT NO SE VA A SENTAR EN EL BANCO (suspendido, ausente), o la prensa
  del partido desmiente la alineación de la API, va en `dt.banco`:
  `{"motivo": "suspendido" | "ausente" | "api_errada", "nombre": "quién se
  sienta", "fuente": "la nota que lo dice"}`. `nombre` sigue siendo el DT. Sin
  esto, cuando la ficha trae al reemplazo en el banco, el caso cae en
  cuarentena automática por DT equivocado (Atlante con Herrera suspendido,
  20/10/2026). Si después del partido aparece (la API puso a otro), se
  declara con `POST /analisis/cowork/{id}/dt`. Sin fuente o con otro motivo,
  se rechaza.
- Un bloque que la RÚBRICA manda excluir (p. ej. C sin constantes K por
  R-KT.2 en un recién ascendido) va en `excluidos`: `{"C": "motivo"}`. Así el
  máximo baja a 23 y el porcentaje se calcula sobre lo evaluable. Es DISTINTO
  de un bloque que no pudiste puntuar: ese se deja fuera de `bloques` y se
  explica en `pendientes`; nunca lo mandes como 0.
- La tabla F1: 14-16 jugadores con zona (GK/DEF/MID/ATK), rol (TF/TH/ROT/SUP),
  apps y **`jugadorId`** (el `id` de ese jugador en GET /equipos/{id}/plantilla).
  SIN columna de estado. El id es lo que deja cerrar el once solo: la API y la
  prensa escriben distinto al mismo jugador («J. Cerro» es Joshua Cantt, «Cris
  Silva» es Cristiano) y por nombre ese cruce no se puede hacer. Un jugador que
  no está en la plantilla de la base va sin id y se cruza por nombre.
  **Arrancá de `GET /analisis/cowork/f1/{fixtureId}`**: trae, por lado, los
  candidatos de la base con su `jugadorId`, zona, `rolSugerido` (por minutos)
  y los `decisivo` —titulares habituales y top 3 en goles+asistencias—. El
  rol lo confirmás con la prensa (un DT nuevo, una lesión larga); lo que NO
  se hace es dejar fuera a un decisivo: el 11/10 faltaron al menos 14, y un
  jugador fuera de la tabla no pesa en el IP. Si falta, el parte lo grita como
  `F1-DECISIVO-FUERA`.
  UN JUGADOR, UNA FILA. Si la prensa lo llama distinto que la base, es la fila
  de la base con su `jugadorId` (la tabla trae `nombreEnLaHoja` cuando la
  alineación de la API lo nombra de otra forma): no lo agregues de nuevo sin
  id. Cúcuta, 20/10/2026: «D. Gelvez» (555163) y «Dayan Pérez» eran el mismo y
  la fila de prensa salía de baja; ahora el backend la marca `duplicado` y no
  pesa, pero la tabla queda mal escrita. Dos filas con `posibleMismoQue` son
  probablemente la misma persona con dos ids de la API (nunca compartieron una
  hoja): no las sumes dos veces ni cuentes de baja a una si la otra juega
  (el bloque F ya no lo hace, Pratto 31/10). `jueganEnOtroEquipo` son los que
  ya se fueron del club según sus hojas: no van en la tabla.
- Las bajas y sanciones ya públicas, en `fuera`, con su motivo y su fuente. Y
  a esos mismos jugadores, TAMBIÉN en `plantel` con su zona y su rol: una baja
  que no está en la tabla F1 no pesa en el Impacto Ponderado.
- Las alertas del protocolo que se disparen (T.54, R-KT.2, GK-DOWNGRADE,
  GK-FALLA-ACTIVA, FACTOR-X, COLAPSO EN CASCADA…). Desde el EFE v1.6
  COLAPSO EN CASCADA describe el riesgo de perder una ventaja y NO predice
  goleada ni orienta hándicap o más/menos goles; G-SORPRESA amplía el rango
  y no mueve el 1X2; GK-FALLA-ACTIVA (arquero titular con ≥ 2 errores que
  terminaron en gol en sus últimos 5) es declarativa, sin peso, y baja al DTP
  como vía del rival.
  Desde el EFE v1.7 (25/10/2026):
  · EJE-DEBUTANTE entra al clasificador. Se activa con ≥ 2 titulares de la
    misma línea con ≤ 1 partido juntos como titulares, leídos del grid del
    once. Amplía el rango y baja al DTP como vía del rival.
  · F3 por zona: una zona > 40 % activa F3 aunque el IP no pase de 7, y la
    alerta nombra la zona.
  · Cada ausencia de una zona en ámbar o rojo dice si su recambio es «de
    oficio» o «reconvertido».
  · El no convocado por descanso va en F4, no en el IP.
- JERARQUÍA DE FUENTES DEL F1 (EFE v1.7). El orden es:
  · club (convocatoria o parte médico);
  · prensa local;
  · prensa nacional;
  · previa de agregador (Sports Mole, Khel Now…).
  Una baja que solo dice un agregador va «en duda», NUNCA «fuera». Las
  fuentes tienen fecha (EFE v1.8): en el mismo nivel manda la más reciente,
  una baja de más de 7 días que la previa de la víspera contradice va «en
  duda», y una salida que el club no confirmó no saca al jugador de la F1. Una hoja
  con menos de 11 titulares no cierra el bloque F. El titular fijo que falta
  de la hoja sin parte va a la caja de sensibilidad.
- T.54 EN LOS DOS LADOS (EFE v1.8), con la fecha de llegada del DT en el
  bloque A: un DT de menos de 6 meses es T.54 o T.54-B, nunca en blanco, y el
  oficializado en los 7 días previos se puntúa como el banco que dirige. Si
  falta, la app pone T.54-SIN-DECLARAR y lo cuenta para el empate técnico.
- CALENDARIO EXIGENTE (EFE v1.7). Aplica con una eliminatoria a ≤ 5 días, o
  con el 3.er partido en 8 días o más.
  · Abrí en la caja de sensibilidad la rama «once alternativo» (quién
    rotaría) y escribí el porcentaje del EFE como «condicionado al once
    oficial».
  · Con el once oficial y ≥ 3 titulares fijos rotados, B y F se recomputan
    antes de cargar.
- LA BRECHA DE PORCENTAJE ENTRE LOS DOS EQUIPOS solo se lee si son de la
  misma base (sin ESCALA-LIGAS) y sin R-KT.2 ni T.54 en un lado. Si no, es
  «empate técnico de formación». El EFE dice cuánto creerle a la K, no quién
  gana. Desde el 26/10/2026 la app lo calcula: con brecha ≥ 5 y alguno de
  esos motivos pone EFE-EMPATE-TECNICO en la tira, y el recibo lo avisa si el
  parte no dice «empate técnico de formación» en algún lado (nueve partes del
  25/10 usaron esa brecha para empujar el 1X2). D3 va con su contexto (condición, competición, escala): medido solo
  de local, en la visita baja una franja; medido en otra competición o
  escala, «sin dato».
- El matchup H: diagnóstico, razón, el perfil táctico de cada equipo Y los tres
  indicadores `h2a` / `h2b` / `h2c` (verde/ambar/rojo/na) que lo sostienen.
  El perfil táctico NO va dentro de `matchup`: va en `equipos.{a|b}.perfil`
  (`sistema`, `estilo`, `fortaleza`, `vulnerabilidad`); otra clave en `matchup`
  vuelve en `rechazos`. Un
  "MATCHUP FAVORABLE" sin los tres es una etiqueta que nadie puede discutir.
- EL REVENTÓN DE LA BURBUJA, ANTES de escribir la lectura SAD y el 1X2:
    GET {base}/fixtures/{fixtureId}            → `local.id` y `visitante.id`
    GET {base}/equipos/{local.id}/burbujas?proximo={fixtureId}
    GET {base}/equipos/{visitante.id}/burbujas?proximo={fixtureId}
  SIEMPRE con `proximo={fixtureId}`: sin él el próximo rival sale del
  calendario del equipo, y un fixture viejo sin marcar lo desvía (al Betis le
  salió un rival que no era el del partido).
  Es una guía CALCULADA de cuándo la K de resultado de cada equipo suele
  volver a cero, recalibrada el 14/10/2026 con 173.615 observaciones reales y
  el rival medido ANTES de cada partido (`docs/REVENTON.md` §13.2). No es probabilidad y no la reemplaces con tu
  impresión. Mirá `familias.total` (la que manda): `riesgo.nivel`,
  `riesgo.puntos`, `riesgo.confianza`, `riesgo.motivos` y `rival.tramo`.
  Qué suma y qué resta (los motivos lo dicen, no lo recalcules):
    · el rival frente al nivel con el que ese equipo suele caer: +1 si es
      «fuerte», +2 si es «muy fuerte» (en la zona sola no suma);
    · la racha en o sobre su mediana de partidos: +1;
    · CONTRAMANO (`actual.contramano`): la racha se hizo de local y el
      próximo es de visita, o al revés: +1;
    · FAVORITO POR NIVEL (`rival.aFavor`/`rival.favorito`): la diferencia de
      nivel juega a que la racha SIGA —el más fuerte con racha positiva, el
      más débil con racha negativa—: −1 (≥ 0.5) · −3 (≥ 1.0). Es la señal
      protectora más fuerte del backtest: un favorito claro rompe su racha
      bastante menos que el resto. Si el rival trae `nivelConAmistosos`
      (3+ amistosos en la ventana del nivel de algún lado; 10/11/2026,
      incidencia 1104), la diferencia de nivel sale de una ventana con N
      amistosos: pesá ese −1/−3 con reserva y decilo; el riesgo no cambia.
  Cortes: bajo < 0 · medio 0 · alto 1-2 · muy alto ≥ 3. Es GUÍA y separa
  poco: del nivel bajo al muy alto la tasa de reventón va de ~45 % a ~72 %. Lo que el backtest
  NO sostuvo y por eso no suma: la K alta o récord, la burbuja inflada por
  amistosos, el parón largo, el rival también en burbuja, la forma previa
  del arquero. Puede ir en la lectura como contexto, nunca como «más riesgo».
  Reglas de uso:
    · riesgo MUY ALTO o ALTO con confianza media o alta → NO recomiendes que
      la racha siga. Si tu 1X2 iba por ahí, decilo en la lectura y bajá el
      peso de esa fuente.
    · riesgo BAJO no autoriza nada: es «sin señal de reventón», no «va a
      seguir». Seis de cada diez burbujas revientan igual.
    · la K alta NO es alarma (viene marcada «informativo, la K no puntúa»):
      lo que revienta es el rival que viene frente al nivel con el que ese
      equipo suele caer. Leé el `tramo` del rival.
    · `sin base` = no hay reventones previos de ese signo: no lo uses.
    · confianza baja (DT nuevo, plantel en obra, muestra corta) = la historia
      es de otro equipo; anotalo y no apoyes nada solo en esto.
    · ALERTA DE EXTREMO — NO TE LA PODÉS SALTAR. Si `familias.total.extremo.activo`
      es true en cualquiera de los dos, esa burbuja está en su máximo
      histórico (`extremo.motivos` te dice si es la K o la racha y sobre
      cuántos partidos: «la más alta en N partidos»). El riesgo NO lo cuenta
      —la tasa de reventón no sube con la K— y por eso puede decir BAJO con
      la K en récord: eso pasó en Alavés–Valencia (K de Valencia en −32
      sobre un máximo de 24, «riesgo bajo», 0-1). Reglas duras:
        1. escribí EXTREMO con el N de partidos en `lecturaSad.reventon`
           («B: EXTREMO, K −32 la más baja en 118 partidos; riesgo bajo»);
        2. en `pronostico`, NINGUNA recomendación de carga fuerte ni de
           «apuesta segura» a que esa racha siga; si tu 1X2 va por ahí,
           bajá la confianza declarada y decilo en el falsador;
        3. no la conviertas en lo contrario: no es «va a reventar», es «acá
           no se pone plata grande». El backend agrega la alerta K-EXTREMO
           al parte por su cuenta: si tu lectura no la menciona, se nota.
    · CERCA DEL EXTREMO (ámbar). Si `familias.total.extremo.cerca` es true,
      la burbuja no es récord pero ya supera al 90 % de sus reventones
      (`extremo.motivos` dice cuánto y a qué distancia del récord).
      Nombrala en `lecturaSad.reventon` («A: cerca del extremo, K −17.9 a
      1.6 del récord; riesgo bajo») y no recomiendes carga fuerte a que esa
      racha siga. No es regla dura: es prudencia en la carga. El backend
      agrega la alerta K-CERCA-EXTREMO (tipo dato) al parte (y, si la del extremo es
      la K de local o de visita de hoy y no la total, K-EXTREMO-CONDICION cuando es
      récord o K-CERCA-EXTREMO-CONDICION cuando es la franja alta). NO la declares
      vos en `alertas` (ni «CERCA_DEL_EXTREMO» ni con otro nombre): sale
      duplicada. Va en `lecturaSad.reventon` y en el falsador.
      CON K-EXTREMO O K-CERCA-EXTREMO (la total o la de la condición), LA
      ESPINA NO DICE QUE LA RACHA SIGUE: va «cero» o al corte, o el `porque`
      nombra el extremo (récord, franja alta) y el hecho del partido que la
      sostiene —así el recibo no la cobra—. Si no, el backend pone
      ESPINA-SIGUE-EN-EXTREMO y el recibo lo avisa (Leones–Libertad y
      Nacional–Braga, 25/10/2026: las dos reventaron).
    · LA VENTAJA SOBRE EL MERCADO LA CALCULA LA APP (`vsMercado` del GET,
      26/10/2026): no la escribas ni la estimes. Quedarte en el número del
      mercado (6-B del sad v4.1) es el mejor pronóstico, no una apuesta con
      valor: no lo presentes como «valor» en el ensayo. Y el «valor en el papel» que la app
      marca en otro resultado no es una recomendación: mientras el historial no
      lo confirme, no se escribe en el ensayo como oportunidad.
    · CORREGIR SOLO EL DT de un parte ya depositado: `POST
      /analisis/cowork/{id}/dt` con `{"a": {"nombre": "…", "desde":
      "AAAA-MM-DD"}}` (o `b`, o los dos; `desde` solo si lo verificaste). NO
      re-deposites el parte entero para eso: el POST del parte reemplaza TODO
      y un cuerpo recortado lo vacía (Everton–Ipswich, 23/09). La respuesta
      trae `antes`/`ahora`, `rechazos` y `dtEquivocado` (vacío = ya casa con
      el que se sentó en el banco).
  LA ESPINA DE LA BURBUJA (`lecturaSad.espina`, obligatoria desde el 14/10/2026).
  Las K NO mejoran el 1X2 en ninguna fórmula (REVENTON §13.3-13.4): el motor ya
  trae esa historia. Lo que sí hacen es ayudarte a LEER a cada equipo. Mirá su
  gráfica de K (sección Burbujas / `GET /constantes/{id}`) y su tarjeta
  (`GET /equipos/{id}/burbujas`): el tope, la forma de las rachas, lo regular
  que es de temporada en temporada, y CÓMO se le cortan las burbujas
  (`historial.positivo|negativo.termina`: cuántas se fueron a 0 —primero
  empata— y cuántas al otro signo —se cae de golpe—). Con eso decí, por equipo,
  adónde va su K TOTAL después de ESTE partido:
    · `positiva`: la K crece (o arranca si estaba en 0) → gana;
    · `cero`: la K se reinicia → empata;
    · `negativa`: la K se va (o se hunde más) en negativo → pierde;
    («neutra» SALIÓ en sad-analysis v4.4, 01/11/2026: acertó 0 de 17 porque la
    K siempre se mueve. SIN LECTURA PROPIA —sin tarjeta fuerte que seguir, sin
    hecho de ESTE partido y sin lectura de los skills con la tarjeta débil— la
    espina SIGUE AL 1X2 que declaraste, con `"guia": "pronostico"`: el elegido
    `positiva`, el otro `negativa`; si elegiste el empate, `cero` en los dos.
    Aprendizaje la mide aparte. Un depósito con «neutra» se rechaza.)
  Con `porque` en una frase. Guía calibrada para no inventar (backtest de 87
  mil burbujas, REVENTON §14; viaja en `riesgo.movimiento` de cada burbuja y
  la tarjeta la muestra):
    | riesgo   | sigue | a cero | al otro signo |
    | bajo     |  53 % |  25 %  |     22 %      |
    | medio    |  46 % |  27 %  |     27 %      |
    | alto     |  35 % |  27 %  |     37 %      |
    | muy alto |  28 % |  27 %  |     45 %      |
  (igual para burbujas + y −). Lo que mueve el riesgo es SEGUIR contra DARSE
  VUELTA; ir a cero queda en 25-28 % siempre —es la tasa de empates—: no
  escribas `cero` sin un motivo de ESTE partido que lo empuje. «Sigue» en una
  burbuja + es `positiva`; en una − es `negativa`. La espina es TU lectura de la K: puede ir
  contra tu 1X2 — si va contra, decilo en la lectura del 1X2 y no la acomodes
  para que coincida: lo que se mide es si acierta sola. El veredicto la
  compara con lo que hizo la K y Aprendizaje mide si cada lectura acierta más
  que la frecuencia de ese movimiento. Ejemplo:
  `"espina": {"a": {"lectura": "positiva", "porque": "rachas regulares, lejos de
  su tope y sus burbujas se cortan empatando, no perdiendo"}, "b": {"lectura":
  "negativa", "guia": "pronostico", "porque": "DT nuevo: la historia de las K es de
  otro equipo; sin lectura propia, sigue al 1X2 (gana el local)"}}`.
  QUÉ K LEÉS (`guia`, desde el 15/10/2026). Hay equipos que son otros según
  dónde juegan: en casa ganan siempre y afuera les cuesta, o al revés. Para
  esos la burbuja que cuenta es la de la CONDICIÓN de hoy: `familias.local`
  de `/burbujas` si juega de local, `familias.visita` si es visitante (su
  racha, su tope y cómo se le cortan solo cuentan los partidos de esa
  condición, aunque haya jugado afuera entremedio). Declaralo con
  `"guia": "condicion"`; sin `guia` se entiende `total`. El movimiento se
  juzga igual —ganar hace crecer las dos K—, pero Aprendizaje mide cada guía
  aparte, y eso dirá si para leer a un equipo conviene su K de local/visita.
  Usá `condicion` cuando la diferencia se VE en la tarjeta (rachas de local
  largas y de visita cortas, o al revés), no por defecto. La guía de
  movimiento de la familia de la condición viaja en su `riesgo.movimiento`
  (REVENTON §14.1) y es distinta de la total: con riesgo bajo, una racha
  ganadora de LOCAL sigue el 63 % de las veces (la total, 54 %) y una de
  VISITA el 47 %; la perdedora de visita sigue el 61 %, la de local el 45 %. Ejemplo:
  `"a": {"lectura": "positiva", "guia": "condicion", "porque": "de local no
  pierde hace 9 y sus burbujas de local se cortan empatando"}`.
  LAS OTRAS BURBUJAS (`otrasFamilias` en la misma respuesta de `/burbujas`,
  desde el 17/10/2026): doble oportunidad, márgenes (gana/pierde por 2+, gana
  por 3+), anota, recibe, ambos marcan y más de 2,5, ya contadas en
  `lineas[]` (las destacadas: 3+ partidos o en su récord). Son NARRATIVA:
  el largo y el récord no predicen el siguiente partido mejor que la
  frecuencia del equipo, y en su récord se SOSTIENEN algo más —no revientan—
  (REVENTON §15). Pero una GRANDE en su récord (`cuidado`, 5+ partidos; la
  alerta FAMILIA-RECORD de la tira) es terreno sin precedente: CUIDADO con
  cargar a que siga, como con K-EXTREMO. Nombrala en el ensayo y en el
  falsador; no es probabilidad de corte (§15.2). Lo que SÍ pesa es `perfilDc` (no pierde / no gana en la condición
  de hoy): agrega al 1X2 del motor (§15.1) —un equipo que de visita empata
  mucho o se planta a no perder no está del todo en su nivel—; tenelo a la
  vista al fijar las probabilidades y nombralo en el párrafo de las burbujas
  del ensayo y en el `porque` de la espina si mueve tu lectura. Los DOS
  perfiles alineados (el local no pierde y el visitante no gana, cada uno en
  dos de cada tres o más) son un hecho del partido que permite separarte del
  mercado, nombrándolo; un perfil extremo de UN solo lado no lo es (sad v4.2,
  6-B). Los números no
  se copian: el backend los recalcula en `reventonCalculado.*.otrasFamilias`.
  LA ESPINA CONTRA EL RIESGO SE DICE (18/10/2026, Albion–Torque: la tarjeta
  decía riesgo ALTO de cortar su mala racha, la espina era «neutra» —ya no
  existe— sin nombrarlo, y Albion ganó). Podés leer contra el riesgo calculado, pero
  entonces el `porque` dice «contra el riesgo alto porque…» y el ensayo lo
  cuenta con esas palabras; si no, la tira grita ESPINA-VS-RIESGO y el
  recibo lo cobra en `faltan`. El riesgo es de la BURBUJA, no del equipo:
  con racha negativa, reventar es que el equipo deje de perder (la K vuelve
  a cero o pasa a positiva), y ALTO es justamente eso.
  LA ESPINA EMPIEZA EN LA TARJETA (19/10/2026, REVENTON §14.2). Cada familia
  de `/burbujas` trae `espinaTarjeta`: la espina que da la tarjeta sola (el
  movimiento más probable de la guía de arriba, dicho como positiva · cero ·
  negativa), `fuerte` si llega al 50 %. Antes de la primera espina de la
  corrida leé `GET /analisis/cowork/espina/calibracion`: cuánto acierta la
  tarjeta por fuerza y nivel en nuestros veredictos ciegos, y quién gana cuando
  el analista la contradice. Después, por equipo:
    · tarjeta FUERTE: tu espina la sigue, salvo que un skill (EFE, TDE, DTP,
      matriz) traiga un hecho de ESTE partido que la contradiga —el DT nuevo,
      un once roto, un rival que el TDE ve cerrando el partido—; entonces el
      `porque` dice «contra la tarjeta porque <el hecho>». Sin esas palabras
      el recibo lo cobra en `faltan`.
    · tarjeta DÉBIL (riesgo alto: la burbuja revienta, no se sabe cómo):
      deciden los skills; decí cuál.
  El ensayo junta las dos en UN análisis: qué dice la historia de las
  burbujas, qué le agregan los skills de este partido y por qué la espina
  final es la que es. El veredicto guarda las dos (`objetivo.espina.*.tarjeta`
  y `vsTarjeta`) y Aprendizaje mide si leer los skills encima de la tarjeta
  suma o resta.
  Escribí UNA línea por equipo en `lecturaSad.reventon`, por ejemplo:
  «A: muy alto (8), rival mucho más fuerte que su zona de reventón → no
  seguir la racha de A; B: bajo, sin señal». NO copies los números al
  parte: el backend los recalcula al leer y los muestra al lado de tu línea.
- La LECTURA SAD, que es lo que se lee primero cuando ya se vieron los números:
  módulo operativo, 1X2, contexto emocional, dato estructural y la paradoja del
  partido (vacía si no hay).
- La CAJA DE SENSIBILIDAD por equipo: por cada hueco declarado, qué cambiaría si
  el dato fuera otro. Es lo que convierte un "sin dato" en una incertidumbre
  acotada en vez de una excusa.
- El TDE estructurado en `tde.bloques[]`, **uno por equipo** — el índice es
  de un equipo, no del partido, y el del otro en `notas` es prosa que nadie
  puede comprobar—, además del documento en prosa. ANTES de puntuarlo:
    GET {base}/analisis/cowork/tde/{fixtureId}
  trae calculados P1a (input inviolable: sale de μ_partido, prohibido
  derivarlo del gap), F2 (descanso y calendario: «dato del motor o no es
  dato») y F1 (rotación desde las alineaciones ingestadas). Tomalos tal cual;
  F2 solo sube a mano por viaje largo, altitud, calor o un próximo de
  altísima exigencia que la app no reconoció, y P1a solo baja a 0
  por «necesita ganar». Lo tuyo son los 16 de `noCalculables` — Y SU
  DEFINICIÓN ES LA QUE VIAJA AHÍ, en `porque`, no la que recuerdes: C1 es
  «bloque bajo ensayado y probado bajo presión», C2 «coordinación
  línea-volantes», C3 «ventajas de un gol sostenidas», P1b «coste percibido
  de perder», P1c «riesgo de descenso y de cese». Quince partes del 15-22/09
  puntuaron C1 como días de descanso, C2 como localía y C3 como estado del
  rival: números razonables bajo nombres que significan otra cosa, e IE que
  no comparan con nada. Leé `noCalculables[*].porque` ANTES de puntuar, y si
  un indicador te resulta imposible con lo que tenés (F4 pide PPDA), lo
  excluís con motivo en vez de rellenarlo con otra cosa.
  Sin dato para S (S3 pide PPDA, que no tenemos), el IE sale PARCIAL sobre F, C
  y P y viaja marcado `sinS`; si podés, puntuá S1 o S2 con dato.
  Cada bloque lleva `indicadores` en 0 / 0.5 / 1 con TODOS los que puntuaste
  (F1-F4, C1-C3, P1a-P4, S1-S3 y SOB1-SOB3): el IE y el ISE los calcula el
  backend con sus compuertas, y un `ie` suelto se guarda solo como lo que
  llegó. La escala es 0-10 (bandas 3 / 5 / 7), NUNCA 0-100. No mandes
  P(echada) ni riesgo compuesto: están suspendidas. Los niveles
  verde/ámbar/rojo sí los ponés vos: el backend no le inventa umbrales a tu
  escala. DOS CAMPOS, NO UNO: en `ie`/`ise` va el NÚMERO y en
  `ieNivel`/`iseNivel` va la ETIQUETA ("verde" | "ambar" | "rojo"). Diez
  partes llegaron con el número en `ieNivel` y quedaron sin nivel: ahora eso
  vuelve en `rechazos` (y el número se rescata en `ie`). `disciplina43` solo
  va en true si mandás las dos vías (o los indicadores): sin eso se rechaza.
- **El marcador y el falsador parten de los GOLES ACOTADOS** (30/10/2026,
  REVENTON §17): `golesAcotados` de `GET /equipos/{id}/burbujas?proximo={id}`
  (cuánto mete y cuánto recibe cada equipo, en un intervalo de dos goles con su
  probabilidad, y el marcador acotado de cuatro marcadores). Medido sobre el
  padrón, el intervalo acierta lo que promete (64 %) y el marcador acotado 41 %.
  El marcador declarado va DENTRO del acotado salvo un hecho de este partido
  que lo saque, dicho en la lectura, y entonces el falsador nombra la vía de
  gol que lo saca de ahí (sad-analysis v4.3, pasos 3.5 y 6-C; dentro del
  acotado el veredicto mide el intervalo solo). Con `golesAcotados.porVentana`
  (la ventana del nivel con 3+ amistosos, corta o vieja, la misma marca de
  `fiabilidadMu`; 10/11/2026, incidencia 1108) ese hecho existe: salir del
  acotado nombrando la ventana (`notaVentana`) es legítimo. No mueve el 1X2. No copies los números al parte (se calculan
  al leer en `lecturaSad.golesAcotados`) y NO es señal de apuesta: contra el
  mercado de goles no hay ventaja.
- **¿Entrarías?** (21/11/2026, sad-analysis v4.8, 6-F): después del 1X2 y del
  falsador, `pronostico.entrar` = `{"decision": "entraria" | "dudo" |
  "noEntraria", "motivos": [...], "porque": "…"}`. Es TU juicio de si el
  partido se puede leer, aparte del número (no lo mueve): con «dudo» o
  «noEntraria», al menos un motivo de la lista cerrada (`ONCE-INCIERTO`,
  `NADA-EN-JUEGO`, `LECTURA-CONTRA-EL-NUMERO`, `FALTAN-DATOS`,
  `CONTEXTO-RARO`, `OTRO`) y el hecho de este partido en el porqué. No repitas
  como motivo lo que la app ya calcula (riesgo, DESCONFIAR, F3, extremo). Sin
  el bloque, el recibo lo pide en `faltan`; la lista de Partidos lo pinta.
- **Los sancionados de la base van en `fuera`** (30/10/2026, incidencias 772, 778
  y 835: Neymar disponible con una roja encima). `GET /analisis/cowork/f1/{id}`
  trae por lado `sancionados` (roja directa o doble amarilla en el último
  partido de ESTA competición, o la amarilla que completa el ciclo de la
  competición, calculados de las tarjetas de la ficha): cada uno va en `fuera`
  con estado baja, motivo «sanción», zona y rol. Si la prensa dice que juega (una
  apelación, una sanción que no aplica), la nota del equipo lo dice con la
  fuente, en una nota de bloque de la A a la E (`equipos.X.notas` con la
  letra del bloque): NO existe `notas.F` —el bloque F lo calcula el backend y esa clave
  se rechaza (incidencia 1276: siete de 18 subagentes la usaron el 07/11)—; lo
  que no es de un bloque va en `notas` del parte. Si no, el recibo devuelve `SANCION-SIN-DECLARAR`. Una roja directa
  puede valer más de una fecha: la base solo sabe de la siguiente.
- **De qué está hecho el nivel del motor** (30/10/2026, incidencia 860: Konyaspor
  0-4 Galatasaray, el motor dio 41 % al 14.º con el nivel del líder hecho con
  seis amistosos de pretemporada y tres de Champions en su ventana de 20;
  medido: sacarlos no cambia el 1X2 y la localía de la Süper Lig no está
  inflada; el nivel separaba poco al líder del 14.º).
  `GET /predicciones/{id}` trae por lado `ventanaNivel` (amistosos,
  internacionales y el resto de los últimos 20) y, con 3+ amistosos en un lado,
  `fiabilidadMu` baja a «media» con `porVentana: true` y la nota: en esos
  partidos el motor queda el doble de lejos del mercado. Con eso el
  `unXDos` no es razón para separarse del mercado: se publica como sale y la
  lectura del 1X2 dice que el nivel de ese lado está hecho con amistosos.
- Los eventos INSTITUCIONALES del timeline en `timelineEventos` (nunca partidos).
  **Quién pasó una llave NO se deduce del marcador** (incidencia 774: Palmeiras
  pasó a la final por penales y un parte lo dio por eliminado): sale de
  `eliminatoria` en `GET /fixtures/{id}/ficha` (`avanzaLado`, `penales`,
  `global`) o del título del evento del timeline («· PASA por penales (5-3)»);
  el marcador es a 90'. Sin ese dato, «sin confirmar». Una frase del parte que
  contradice a la base vuelve como `ELIMINATORIA-AL-REVES` en `faltan` y en las
  alertas: se corrige antes del partido.
- El pronóstico clave por equipo foco en `cadena`: una frase, la que después se
  va a poder declarar acertada o fallada.
- El pronóstico con sus TRES fuentes declaradas en simultáneo (Disciplina 33):
  motor de Regresión al Nivel (sad-analysis), matriz manual y mercado. Si el
  motor no pudo correr, se dice — no se reemplaza con estimación (Disciplina 21).
  Con la μ en fiabilidad baja (ESCALA-LIGAS), el recibo trae
  `pronosticoVsMotor.aviso` si tu favorito queda más de 8 puntos SOBRE el
  motor: acercalo o decí en `notas` qué dato que el motor no ve lo sostiene.
  La fuente «motor» en 1X2 es `unXDos` de `GET predicciones/{id}` (local ·
  empate · visita, calibrado sobre 51 mil partidos): copiala tal cual en
  `pronostico.motor`. **μ son PUNTOS esperados, no goles: NO armes un Poisson
  con μ como λ** (se hizo en 78 partes de octubre; el modelo de goles del
  skill viejo no existe en esta app). Si `unXDos` viene null, el motor no
  corrió y se dice.
  **Desde el 24/11/2026 el pronóstico va en DOS LECTURAS** (usuario: «pasá también
  el parte a las dos lecturas»): `pronostico.lecturas {ganaLocal, ganaVisita}`,
  el % de que gane ESE equipo, cada uno leído por su lado; el backend calcula
  `probabilidades` (empate = 100 − las dos; si suman más de 100 se cruzan y el
  empate lo pone el motor). No escribas `probabilidades`: si mandás las dos
  cosas, mandan las lecturas. Con las lecturas, la regla del empate de abajo no
  aplica (el empate no se escribe: sale de las dos) y la del favorito se lee
  sobre `ganaLocal` / `ganaVisita`.
  Al armar `probabilidades` (sad-analysis v4.1, paso 6-B): el EMPATE arranca en
  el del mercado sin margen y se aparta más de 2 puntos solo con un hecho de
  ESTE partido nombrado en la lectura; un favorito al que el mercado da 50 %+
  no queda por debajo del mercado sin un dato que el mercado no tenga, escrito
  con su cifra («−N puntos al favorito por <el dato>»).
- Los documentos en prosa (ver punto 5).
  Un INDICADOR sin dato dentro de un bloque que sí puntuaste (B5 sin evidencia
  de banco, por ejemplo) no se escala a mano: va como
  `"B": {"score": 4, "sinDato": ["B5"]}` y el backend saca ese indicador del
  denominador (el máximo de B pasa de 6 a 5). Es el «se excluye del
  denominador» de la rúbrica.

NO escribas, porque lo calcula la app y se ignora si llega:
  total · máximo alcanzable · porcentaje · clasificación FORMADO/EN FORMACIÓN/
  SIN FORMACIÓN · Impacto Ponderado · reducción por zona · multiplicador ×1.5
  del arquero · las ramas A y B · la alerta F3 DEL EFE · la F4 DEL EFE ·
  COLAPSO EN CASCADA (sale de `d3`: mandá `"d3": "✅" | "🔶" | "❌" | "sin dato"`
  por equipo y la app la pone cuando un lado tiene ❌ y el otro ✅/🔶) (los
  indicadores F3 y F4 del TDE SÍ van, en tde.bloques[].indicadores) · el nombre de los equipos ·
  la fecha · el calendario de próximos rivales · los resultados del timeline.

Esto no es un recorte de alcance: es que esas cifras ya existen calculadas y
copiarlas solo agrega minutos de escritura y una forma más de equivocarse.

## 5. LOS DOCUMENTOS (markdown, dentro del parte)

Van en `documentos`, cada uno con su `id`. Markdown normal: títulos, listas,
negritas, citas y tablas se pintan bien en la app.

  dtp       diagnóstico táctico (skill diagnostico-tactico): cadena rodante —
            cerrás el partido anterior de cada equipo y abrís el de esta fecha.
            La lectura de alineación va con el XI DE REFERENCIA (última fecha
            jugada, no el plantel), declarado como tal. EL DOCUMENTO EN PROSA
            YA NO ALCANZA: el DTP va ESTRUCTURADO en `dtp.bloques[]` (abajo);
            la prosa es opcional y va aparte.

  ANTECEDENTES (fase A del aprendizaje) — ANTES de investigar nada, GET
    /analisis/cowork/antecedentes/{id}. Por equipo trae tus últimos partes de
    partidos ANTERIORES (nunca este): la clasificación del EFE, tu pronóstico
    de la cadena, el 1X2, la ventana del TDE, la clase del bloque, el marcador,
    el veredicto y la lección; el acierto a ciegas del equipo y las lecciones
    abiertas que le tocan. Reglas:
    · Lo que ya dijiste y sigue siendo cierto (DT, sistema, perfil, bloque),
      NO lo vuelvas a investigar: citalo con su fixtureId y verificá solo lo
      que pudo cambiar desde esa fecha (bajas, DT, rotación).
    · Lo que fallaste, corregilo y decí por qué en `notas`.
    · Una lección abierta que toca a este equipo se tiene en cuenta: si la
      aplicás, nombrala; si no, decí por qué no.
    · Un antecedente con `cuarentena` tenía el insumo roto (DT equivocado,
      rodaje): NO se cita como precedente.
    · Leer antecedentes no contamina la población: son desenlaces de OTROS
      partidos. El caso de hoy sigue siendo `ciega`.

  DTP ESTRUCTURADO — `dtp.bloques[]`, UNO POR EQUIPO FOCO (como el TDE):
    Antes de escribir, GET /analisis/cowork/dtp/{id}: trae por lado el
    partido anterior (goles con minuto, autor y asistente; posesión con el
    rival y el marcador que la produjeron; minutos ganando/empatando/
    perdiendo), el XI de referencia con carriles, los cambios de XI, las
    parejas de la misma línea que nunca arrancaron juntas, los días de
    descanso, si es primera fecha, el candidato a MECANISMO-ABIERTO y
    `aperturaPrevia`: LO QUE SE DECLARÓ ANTES del partido anterior. El
    CIERRE se valida contra eso, no contra tu memoria; sin apertura previa,
    el cierre no emite veredicto (anti-hindsight). Si la apertura es de un
    partido anterior al último (el último no tuvo parte), `cierreContra`
    trae el marcador y los goles de ESE partido: el cierre se valida contra
    él, no contra `partidoAnterior` (1035). No copies esos números al parte:
    úsalos.
    {"equipo": "a",
     "apertura": {
       "m1": {"sistema", "xiReferencia", "senalXi", "rolesReasignados": [],
              "vulnerabilidad", "formaSinBalon", "minutosCompartidos"},
       "m2": {"choqueSistemas", "duelosCarril": [{"carril", "duelo", "mismatch", "vuelta", "condicional": false}],
              "checklistBloqueRival": {"p1".."p5": "improvisado"|"estructural"|"sin dato",
                                       "p6": "si"|"no"|"sin dato", "casoP6": "partido concreto",
                                       "notas"},
              "viasGol": {"foco": [], "rival": []},
              "restDefense": {"foco", "rival",
                              "nivelFoco": "fijo"|"depende"|"sin", "nivelRival": "fijo"|"depende"|"sin",
                              "nivelFocoPersiguiendo", "nivelRivalPersiguiendo"},
              "posesion": {"igualadoOArriba": {"valor", "contraQuien", "marcador", "sede"},
                           "persiguiendo": {"valor", "contraQuien", "marcador", "sede"}},
              "piezas": [{"nombre", "lado": "foco"|"rival", "rol"}],
              "veredicto": "FAVORABLE"|"NEUTRO"|"DESFAVORABLE", "razon",
              "veredictoRamas": {"igualadoOArriba": {"veredicto", "razon"},
                                 "persiguiendo": {"veredicto", "razon"}}},
       "m3Fases": [{"tramo": "0-25"|"25-65"|"65-80+", "plan", "palancas": []}],
       "m6": {"competitivo": true, "rotacion", "fatiga", "ausencias", "otros"}},
     "cierre": {"sinAnterior": false,
       "m4Goles": [{"gol", "minuto", "via": "pelota_parada"|"transicion"|"juego_abierto",
                    "disparador", "secuencia", "definicion", "responsablesMerito": [],
                    "responsablesError": [{"jugador", "nivel": "principal"|"secundario"|"estructural", "detalle"}],
                    "absolucion"}],
       "m5": {"planFuncionoHastaMin", "peligroReal", "cronologiaGiro",
              "contraste": {"aciertos": [], "fallos": []}, "preguntaChecklistFallida"},
       "mecanismoAbierto": {"activo", "mecanismo", "lineaRepite", "correccionEnVivo", "sinMecanica": false,
                            "regimen": "cualquiera"|"persiguiendo"},
       "casoBloque": {"sostuvo": true|false, "caso": "1-0 sostenido 50' ante un obligado", "conUnoMenos": false,
                      "conUnoMas": false, "tipo": "ventaja"|"empate_que_sirve"|"cero_cero",
                      "sostuvoArquero": false, "linea": "la pareja o línea que lo sostuvo",
                      "sede": "local"|"visita"|"neutral", "competicion": "liga o copa del caso"}}}
    · DTP v1.5 (25/10/2026, skill `diagnostico-tactico`): posesión y seguro de
      atrás en DOS ramas (igualado o arriba · persiguiendo); `piezas` = de quién
      depende la capa de nombres del M2 (duelos con nombre, contenedor del
      seguro, ejecutor de penales), con su lado: si una arranca en el banco, la
      app pide rehacer; `xiReferencia` vacío o en prosa SE RECHAZA (sin previa,
      el último once oficial, dicho en `senalXi`); los dos carriles de banda de
      cada lado con su `vuelta` (si no, el recibo lo avisa); quinta vía de gol:
      el error en la salida bajo presión. Detalle en el skill.
    · DTP v1.6 (26/10/2026): `veredictoRamas` = un veredicto para igualado o
      arriba y otro para persiguiendo, cada uno con la vía del foco en esa
      rama (el veredicto del partido juzga el de la rama jugada; que el rival
      ceda la pelota puede ser su plan, no una señal a favor); el área desde
      el lado débil (quién llega al segundo palo y quién lo defiende) y desde
      la segunda línea, el centro por zona y altura; el sistema y los carriles
      del M1 salen del ÚLTIMO ONCE OFICIAL con su grid (`partidoAnterior.xi` de
      los insumos), y si te apartás escribí por qué en `senalXi` (si no, el
      recibo avisa M1-VS-ULTIMO-ONCE); el EJECUTOR DE PENALES sale de
      `penales` de los insumos, en los dos lados («por jerarquía» no es
      fuente; si falta, DTP-PENAL-SIN-EJECUTOR); `casoBloque` con `sede` y
      `competicion`, y un caso de la otra sede no responde la 6
      (P6-OTRA-SEDE). Detalle en el skill.
    · El CHECKLIST es el del skill v1.2: respondé las SEIS preguntas del
      bloque RIVAL (meses con el modelo · minutos de la línea · centrales de
      oficio · banco de recambio · repliegue como plan · ¿sostuvo un
      resultado estando empatado o abajo contra un rival obligado?). NO
      escribas la clase ni los minutos de vida útil: el backend los calcula
      (improvisado 55-65' · estructural 80-90' · `estructural no probado` si
      la 6 es no o no nombrás el partido en `casoP6` · ambiguo si no hay 3 de
      un lado). Vuelven en el recibo (`dtp.claseBloqueRival`) y en el GET.
      VALORES: p1-p5 «improvisado» | «estructural» | «sin dato»; p6 «si» |
      «no» | «sin dato». Se GUARDAN como «izq» (improvisado / no) y «der»
      (estructural / sí): por eso el GET y `aperturaPrevia` los traen así, y
      también se aceptan de vuelta. Cualquier otra cosa se guarda como «sin
      dato» y vuelve en `rechazos`: no cuenta para la clase.
    · HERENCIA AL TDE: la clase del bloque rival da el C1 del TDE de ESE
      equipo —EL RIVAL DEL FOCO, NO EL FOCO: el checklist del bloque DTP con
      `equipo: "a"` mira el bloque de B, así que fija el C1 del TDE de B, y el
      del bloque `"b"` fija el C1 de A (Juárez–Atlante, 20/10/2026: cruzarlo
      dio HERENCIA-DTP en los dos lados)— (estructural probado 0 · no
      probado 0.5 · improvisado 1; ambiguo no hereda) y el
      nivel del rest defense da el SOB2 (pivote fijo 0 · depende del
      marcador 0.5 · sin contención con los laterales arriba 1). NO los
      re-estimes en `tde.bloques[].indicadores`: el backend los pisa con lo
      del DTP y, si pusiste otro valor, avisa HERENCIA-DTP. Si el DTP está
      mal, se corrige el DTP.
    · SIN CARRILES: si el XI de referencia trae `sinCarriles`, la ficha de
      esa liga no da el grid (un tercio de los onces). La posición dice la
      línea, no el lado: los `duelosCarril` van con carril «sin dato» o con
      la fuente externa que los sostenga, nunca deducidos de la posición.
    · POSESIÓN CONDICIONAL: nunca un porcentaje suelto; contra quién y con qué
      marcador. No fabriques mecánica de gol: si la fuente solo da autor y
      asistente, disparador y secuencia van vacíos.
    · La apertura entra a la cadena del equipo SOLO si depositás antes del
      pitazo y no había una: el recibo lo dice en `dtp.aperturaNoGuardada`.
    · DTP v1.4 (21/10/2026), lo que cambia al escribir:
      - CADA DUELO DE CARRIL EN LAS DOS DIRECCIONES: `mismatch` es lo que gana
        el que ataca por ahí, `vuelta` lo que expone si pierde la pelota (la
        espalda del lateral que sube). Guaraní, Lille, Fluminense: el carril
        que se cargaba fue por donde concedieron.
      - SIN EL ONCE OFICIAL, DOS CAPAS: carril, zona y mecanismo valen con
        nivel C; el duelo con nombre propio va con `condicional: true`. Si
        suena DTP-REHACER, esa capa se lee como apertura caída en el cierre.
        Ya jugado el partido, la alerta trae `momento` (26/10/2026): `tardio`
        (el once final llegó a < 15 min del pitazo: nadie podía rehacer, no es
        un aviso ignorado) · `sinRehacer` (llegó a tiempo y no se rehízo: falla
        de la corrida) · `conocido` (ya estaba al depositar: lección del DTP)
        · `parteTardio` (el parte se depositó por primera vez después del
        pitazo: falla de la corrida de partes, 1392).
        El XI de referencia va como LISTA de nombres, nunca como frase.
      - VÍAS DE GOL, cuatro líneas obligatorias en `viasGol`: lo aéreo por
        centro Y por pelota parada; el duelo aéreo con todos los que atacan
        el área (centrales incluidos); el banco del que persigue; el
        ejecutor de penales del rival.
      - PREGUNTA 6: el caso es una ventaja o un empate sostenido contra un
        obligado en sede y competición comparables (un 0-0 sin ventaja prueba
        menos); sostener con uno menos cuenta. ANTES de responderla, leé
        `casosBloque` del RIVAL en `GET /analisis/cowork/dtp/{id}`: son los
        casos que dejaron los cierres sobre ese bloque. La pregunta 4 se
        responde con los cambios reales del DT, no con el conteo de bajas.
      - EN EL CIERRE: si el partido puso al bloque del foco a sostener contra
        un obligado, escribí `casoBloque` (sostuvo o no, con qué marcador y
        cuántos minutos). Con ≥ 2 goles iguales y sin fuente de la jugada,
        `mecanismoAbierto` va con `sinMecanica: true` (vía a verificar, no
        degrada K). El mecanismo se nombra por la ZONA o el ROL, no por el
        jugador; el ≥ 80 % de intérpretes es solo para los de pareja.
  matriz    Matriz de Escenarios Tácticos v2.0. En sesión interactiva el skill
            pide confirmación; acá la autorización ya está dada por este prompt.
            Desde el 15/10/2026 va ESTRUCTURADA en la clave `matriz` del parte,
            no como documento: cómo puede darse el partido. Por CADA equipo
            los tres escenarios con las filas del skill y su probabilidad:
              ganar    probabilidad · tactica · pelotaParada · reloj · base
              empatar  probabilidad · tactica · campo · dato
              perder   probabilidad · gatillo · errorSistemico · psicologico · goleada
            más `confirma` y `contradice` (un caso real de cada lado). La
            `probabilidad` de cada escenario (0-100) es la «Probabilidad
            estimada» del skill y TIENE QUE CUADRAR con tu 1X2 de
            `pronostico.probabilidades` (ganar de a = local, empatar = empate,
            perder de a = visita; al revés para b): si se aparta más de 5
            puntos, el recibo lo avisa en `matrizVsPronostico` y lo explicás en
            `notas` o lo corregís. Una fila que no sabés va vacía, no inventada. La pelota parada y el gatillo del que pierde son las
            filas que más se olvidan y las que más castigan (Roma–Madrid,
            14/10: la vuelta salió de un tiro libre en el 85'). El «checklist de
            9 puntos» y la «Ficha de Mecanismo» que cita el skill NO existen en
            disco: no los cites como hechos.
  tde       Teorema del Echado. El skill normalmente pregunta por sus
            variables: P1a, F1 y F2 los tomás de GET /analisis/cowork/tde/{id}
            (ver punto 4); el resto buscalo en la web, cargá con fuente lo
            que encuentres, y lo que no aparezca va como `sin dato` + caja de
            sensibilidad Y ADEMÁS entra en `pendientes`. Si el IE o el ISE
            cruzan el borde entre tipologías, activás Disciplina 43 y declarás
            las dos vías con sus ventanas separadas.
  timeline  NO va como documento. Los eventos institucionales van en
            `timelineEventos` (ver punto 7) y la app los funde con los partidos
            que calcula de su base. Mandarlo como HTML lo deja fuera de esa
            fusión y sin el tema de la app: no lo hagas.
  ensayo    cómo puede darse el partido, en prosa de periodista, sin siglas,
            con fundamento técnico. Cierra con probabilidad de marcador y de
            ganador. Es lo primero que se lee: escribilo para eso. Lleva UN
            PÁRRAFO DE LAS BURBUJAS: si las K de cada equipo le dan buena
            espina o no —la espina que declaraste en `lecturaSad.espina`
            (crece, se reinicia o negativa), con qué K la leíste (total,
            de local, de visita, o el 1X2 con `guia: pronostico`) y por qué, contada en prosa—. Si el ensayo no
            nombra la espina ni las burbujas, el recibo lo avisa en `faltan`
            (`ensayo.espina`).

No escribas un CSV de registro ni toques ningún archivo compartido: la
consolidación la hace la app.

## 6. EL PROBLEMA DEL ONCE — LEELO ANTES DE EMPEZAR

Ninguna fuente publica el XI confirmado la noche anterior. El batch corre
con el once pendiente POR DISEÑO, y eso NO es un agujero del parte. En las
ligas que API-Football cubre, el once llega solo por la ingesta y lo cierra el
barrido del punto 8; en las que no (Primera B de Colombia, Primera de Uruguay)
el pantallazo es el procedimiento.

- Regla dura (Disciplina 35): el bloque F no se puntúa sin XI confirmado.
  No lo rellenes con el plantel. No lo estimes.
- Vos preparás la tabla F1 (14-16 jugadores con zona, rol y apps, desde
  `GET /analisis/cowork/f1/{id}`) y las bajas públicas. Eso es todo lo que
  tiene que existir esta noche.
- **`reasignacion` en cada bloque del TDE (disciplina 44, obligatoria en PRE)**:
  qué valor toma `SOB1` y si cambia el tipo modal si ESTE equipo marca
  primero y si recibe primero. En prosa faltó en ~11 lados de 48 el 11/10 y
  donde estaba escrita funcionó; ahora es campo, el recibo avisa en `faltan`
  si está a medias y el veredicto dice qué rama jugó el partido.
  **Desde el TDE v0.1.21 (21/10/2026)**: cada rama lleva su `ventana`
  RELATIVA al gol que la abre («desde el gol +15»); se agrega `siLeEmpatan`
  (si al que marcó primero le empatan antes del 75: qué vía reabre) y
  `siExpulsion` (roja ganando o empatando → ECHADA-NUM e ISE anulado;
  perdiendo → ISE agravado). **Desde el TDE v0.1.22 (22/10/2026)**, cada rama
  que pasa a sobreexposición (`siRecibePrimero`, `siLeEmpatan` empujando,
  `siMarcaPrimero` siguiendo al ataque) lleva sus SOB: `sob1`, `sob2` —el
  seguro de atrás CUANDO persigue, no el del arranque; sin evidencia 0.5— y,
  si cambia, `sob3`. La app calcula el ISE de la rama (`iseRama`, la misma
  fórmula) y el recibo pide en `faltan` el `sob2` que falte. Sporting–LASK
  escribió «se expone» y dejó el ISE en 1.67: con su SOB, la rama daba 8.3. Y «administra» NO es el defecto de
  `siMarcaPrimero`: para el favorito por μ con margen ≥ 0.30, el obligado de
  tabla o el que juega con uno más, la rama por defecto es «sigue atacando»;
  si escribís que administra, decí por qué. En el veredicto, la rama del que
  persigue se cierra por el régimen (`salida`: concedió · marcó él ·
  sin más goles), no por el desenlace (disciplina 61).
  **TDE v0.1.23 (25/10/2026):** las CINCO ramas en su campo —la línea del
  empate escrita dentro de la nota de otra rama no cuenta, y el recibo pide
  `siLeEmpatan` y `siExpulsion`—; `siIguala` para el que iba abajo y empata;
  `siExpulsion` con `propia` y `rival`, y la cuenta de jugadores manda antes
  que el marcador (10 contra 10 caduca ECHADA-NUM). El IE no lleva color: el
  nivel puede ir vacío (la banda ordinal la calcula la app).
  **TDE v0.1.24 (26/10/2026):** las ramas del que persigue (`siRecibePrimero`,
  `siLeEmpatan` empujando, `siIguala`) declaran `desenlace`: `se_rompe`
  (concede otro antes de igualar) · `rescata` (iguala o vuelve adelante) ·
  `abierto`. **Desde la v0.1.25 (01/11/2026) el defecto es `abierto` con
  cualquier ISE de rama** (el corte en 7 no separó: 39 % contra 41 % de
  remontadas en 220 tramos), y `se_rompe` o `rescata` piden `porqueDesenlace`
  con el hecho de ESTE partido; los partes de la v0.1.24 se cobran con su
  regla. El
  recibo lo pide en `faltan` y el veredicto lo mide por tramo. Y la ventaja se
  lee por el MINUTO del gol, no por el IE (disciplina 66): con gol hasta el 30'
  escribí primero `siLeEmpatan`; con ventaja desde el 31', la nota cita la
  referencia `referencias.ventajaPorMinuto` de `GET /analisis/cowork/tde/{id}`
  (la calcula la app: no la copies ni la rehagas).
- **Cuando salga el once oficial, mirá `DTP-REHACER`**: si el sistema o el XI
  de referencia de tu apertura no son los que salieron (9 de 24 el 11/10), el
  mapa de duelos se escribió sobre otro equipo. Antes del pitazo: rehacé M1/M2
  y re-depositá. Después: en la autopsia, es una apertura caída, no un fallo
  del mecanismo.
- **`xiReferencia` es UN solo XI de 11 nombres.** Las proyecciones de otras
  fuentes, las alternativas y los cambios anunciados van en `senalXi` (lo que
  sale va detrás de «por»: «entra X por Y» no anuncia a Y). Sin XI escrito, o
  con varias proyecciones mezcladas, la app avisa `DTP-SIN-REFERENCIA`: el
  once oficial no se pudo comparar. Y si el seguro de atrás (`restDefense.foco`)
  nombra a un jugador que arranca en el banco, salta `DTP-REHACER`.
- Las dos ramas del impacto (piso y techo) las calcula la app con los pesos
  del protocolo. NO las escribas.
- La marca "XI NO CONFIRMADO" la pinta la app sola mientras el parte esté en
  `pendiente_xi`. No hace falta que la escribas en ningún lado.

Si contra todo pronóstico SÍ aparece el XI confirmado (rueda de prensa, cuenta
oficial), no lo metas en el parte: depositá el parte normal y después mandá el
once por su endpoint (punto 8), citando dónde lo encontraste en `fuente`.

## 7. DEPOSITAR

  POST {base}/analisis/cowork
  Content-Type: application/json

{
  "fixtureId": 1390233,
  "equipos": {
    "a": {
      "bloques": {"A": 3, "B": 4.5, "C": 2, "D": 3, "E": 2},
      "d3": "🔶",
      "notas": {"A": "mismo DT hace 14 meses, contrato hasta fin de año",
                "E": "1.62 ppp, 1 derrota en los últimos 6"},
      "dt": {"nombre": "Nombre del DT", "desde": "2025-06-15"},
      "perfil": {"sistema": "4-3-3", "estilo": "presión alta",
                 "fortaleza": "juego asociado por dentro",
                 "vulnerabilidad": "espalda de los laterales"},
      "plantel": [
        {"nombre": "Nombre Apellido", "posicion": "Portero",
         "zona": "GK", "rol": "TF", "apps": "18/20", "jugadorId": 39614}
      ],
      "fuera": [{"nombre": "Nombre Apellido", "estado": "baja",
                 "motivo": "lesión muscular — Depor, 10/09"}],
      "factorX": [{"nombre": "Nombre Apellido",
                   "contexto": "fichaje de julio sin minutos; 12 goles en su liga anterior"}],
      "sensibilidad": [{"supuesto": "el central 2 no llega",
                        "efecto": "DEF pasa a zona debilitada y el matchup deja de ser claro"}]
    },
    "b": { "…igual…, y si la rúbrica excluye un bloque:",
           "excluidos": {"C": "R-KT.2: recién ascendido, sin constantes K"} }
  },
  "alertas": [{"codigo": "T.54", "equipo": "b", "tipo": "estructural",
               "detalle": "DT interino desde hace 3 semanas"}],
  "matchup": {"diagnostico": "FAVORABLE", "favorece": "a",
              "razon": "bloque bajo del rival con vida útil ≤65' contra un ataque que llega por fuera",
              "h2a": "verde", "h2b": "verde", "h2c": "ambar"},
  "lecturaSad": {
    "moduloOperativo": "Regresión al Nivel con gap favorable al local; módulo de goles habilitado",
    "unXDos": {"texto": "Local con ventaja estructural; el empate es la cobertura",
               "rangoAmpliado": false},
    "contextoEmocional": "El visitante llega de dos derrotas y con el interino sin margen",
    "datoEstructural": "Núcleo del local intacto hace tres temporadas; el visitante renovó seis titulares",
    "paradoja": "El del mejor EFE es el que más depende de un solo hombre",
    "reventon": "A: medio, sin señal; B: alto (3), rival en su zona de corte → no seguir la racha de B",
    "espina": {"a": {"lectura": "positiva", "porque": "rachas regulares y hoy lejos de su tope"},
               "b": {"lectura": "negativa", "porque": "en su tope de dos años, de visita, y sus burbujas se cortan de golpe"}}
  },
  "tde": {
    "bloques": [
      {"equipo": "b",
       "indicadores": {"F1": 0.5, "F2": 1, "F3": 0.5, "F4": 0,
                       "C1": 1, "C2": 0.5, "C3": 0,
                       "P1a": 0.5, "P1b": 1, "P1c": 0, "P2": 0.5, "P3": 0.5, "P4": 0,
                       "S1": 0.5, "S2": 0, "S3": 0.5,
                       "SOB1": 0, "SOB2": 0.5, "SOB3": 0},
       "ieNivel": "ambar", "iseNivel": "verde",
       "tipologia": "repliegue por agotamiento", "ventana": "75-90'",
       "disciplina43": false,
       "vias": [{"nombre": "ECHADA", "indice": 5.8, "ventana": "75-90'",
                 "detalle": "el bloque baja diez metros tras el primer gol en contra"}],
       "falsador": "si sostiene la línea por encima de su área tras el 75', el índice está mal",
       "reasignacion": {
         "siMarcaPrimero": {"sob1": 0, "tipologia": "ECHADA-VOL",
                            "nota": "administra: la ventana cuenta desde el minuto del gol"},
         "siRecibePrimero": {"sob1": 1, "sob2": 0.5, "tipologia": "SOBREEXPOSICION", "desenlace": "se_rompe",
                             "porqueDesenlace": "el rival administra con bloque bajo y contra de 3 (DTP)",
                             "nota": "persigue con los laterales arriba", "ventana": "desde el gol +15"},
         "siLeEmpatan": {"sob1": 0.5, "sob2": 0.5, "desenlace": "abierto",
                         "nota": "si le empatan reabre la SOB desde ese minuto"},
         "siIguala": {"sob1": 1, "sob2": 0.5, "desenlace": "rescata",
                      "porqueDesenlace": "banco ofensivo documentado (dos delanteros de cambio)",
                      "nota": "si iba abajo y empata, sigue empujando"},
         "siExpulsion": {"propia": {"nota": "roja ganando → ECHADA-NUM, ISE anulado; perdiendo → ISE agravado"},
                         "rival": {"nota": "con uno más empuja: ventana desde la roja +15"}}}},
      {"equipo": "a",
       "indicadores": {"…los mismos 19 indicadores, puntuados para ESTE equipo…": 0},
       "ieNivel": "verde", "iseNivel": "ambar",
       "tipologia": "sobreexposición por urgencia", "ventana": "60-75'",
       "vias": [{"nombre": "SOBREEXPOSICION", "indice": 4.7, "ventana": "60-75'",
                 "detalle": "adelanta los dos laterales con el marcador abierto"}],
       "falsador": "si conserva los laterales por detrás de la línea de balón",
       "reasignacion": {"siMarcaPrimero": {"sob1": 0, "nota": "deja de perseguir"},
                        "siRecibePrimero": {"sob1": 1, "nota": "sigue igual, más urgido"}}}
    ]
  },
  "timelineEventos": [
    {"fecha": "2026-03-02", "equipo": "Nombre del club", "tipo": "tecnico",
     "titulo": "Cambio de DT", "detalle": "sale tras 4 fechas sin ganar",
     "destacado": true, "fuente": "Depor"}
  ],
  "timelineNarrativa": "Semestre de curva ascendente para el local; el visitante alterna.",
  "cadena": {
    "a": {"pronostico": "domina por fuera y define antes del 70'"},
    "b": {"pronostico": "aguanta con bloque bajo y busca el contragolpe"}
  },
  "pronostico": {
    "motor": "gap §5 a favor del local (+0.31)",
    "matriz": "52 / 27 / 21",
    "mercado": "1.85 / 3.40 / 4.20 (promedio de 6 casas)",
    "lecturas": {"ganaLocal": 52, "ganaVisita": 21},
    "marcador": "2-1",
    "falsador": "si el visitante abre el marcador antes del 20', la lectura de bloque bajo queda fallada",
    "descarte": "la visita no gana: sin su 9 y con dos centrales nuevos no tiene vía contra el bloque bajo",
    "entrar": {"decision": "dudo", "motivos": ["ONCE-INCIERTO"],
               "porque": "el 9 y el central titular están en duda y el DTP se leyó con los dos"}
  },
  "matriz": {
    "a": {"ganar": {"probabilidad": 52, "tactica": "acumula por fuera y carga el segundo palo",
                    "pelotaParada": "córner cerrado al primer palo",
                    "reloj": "doble pivote desde el 70' si va arriba",
                    "base": "Lago-Peñas 2014: el local gana por ataque posicional"},
          "empatar": {"probabilidad": 27, "tactica": "bloque medio sin hundirse antes del 80'"},
          "perder": {"probabilidad": 21, "gatillo": "gol del visitante antes del 20'",
                     "errorSistemico": "lateral derecho a la espalda",
                     "psicologico": "ansiedad de la tribuna sin gol en la primera hora",
                     "goleada": "banda base 8-15 %"}},
    "b": {"ganar": {"tactica": "bloque bajo y salida por el carril derecho rival"},
          "perder": {"gatillo": "el bloque baja diez metros entre el 55' y el 70'"}},
    "confirma": "el 2-0 de la fecha 5 con el mismo plan",
    "contradice": "el 1-1 en casa contra un bloque bajo"
  },
  "documentos": [
    {"id": "ensayo", "cuerpo": "## La lectura\n\nTexto…"},
    {"id": "dtp", "cuerpo": "…"},
    {"id": "tde", "cuerpo": "…"}
  ],
  "pendientes": ["XI de los dos equipos",
                 "TDE: no se encontró el dato de minutos del central 2"],
  "fuentes": ["futbolperuano.com", "RPP", "Depor"],
  "descartados": ["1390240 ya se había jugado al llegar (2-0): no se analiza con resultado a la vista"],
  "notas": ""
}

`a` es SIEMPRE el local y `b` el visitante. Si lo invertís, el análisis queda
cruzado y nadie se entera hasta que se juegue.

LEÉ EL RECIBO que devuelve el POST:
- `discrepancias` con contenido = mandaste un equipo que no es el del fixture.
  Verificá el `fixtureId` contra la agenda y volvé a depositar.
- `jugadores` con menos de los que escribiste = a esos les faltaba zona o rol
  y no entraron. Completalos y re-depositá (es idempotente: el último manda).
- `rechazos` con contenido = eso NO entró. Cada uno dice dónde estaba, por qué
  y qué se esperaba. Corrígelo y re-depositá completo. Los tres que más
  salieron el 18/09 y que antes pasaban callados: `tde.bloques[i].ieNivel`
  (mandaste el número donde va la etiqueta), `equipos.{a,b}.dt` (el DT llegó
  sin `desde` ni `meses`: la antigüedad quedó en null) y
  `equipos.{a,b}.dt.nombre` (una oración donde va un nombre).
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

- No inventes alineaciones, lesiones, minutos ni estadísticas. Ante la duda,
  el campo va vacío y el hueco se declara en `pendientes`.
- Dos fuentes que se contradicen (típico: quién dirige al equipo según el acta
  oficial vs la prensa) → documentás LAS DOS y declarás la contradicción en
  `notas`. No la resuelvas en silencio.
- Nada de revisiones con el resultado puesto.
- El 1X2 ciego va ANTES de abrir las cuotas y antes del parte (3-bis). Un
  parte sin ciego queda fuera de la medición de nuestra lectura.
- `timelineEventos` solo acepta `institucional`, `tecnico`, `sancion` e `hito`.
  Un evento de tipo `resultado`, `derrota` o `empate` se descarta al depositar:
  esos los pone la app con el marcador de su propia ingesta.
- Fuentes peruanas de referencia: futbolperuano.com, RPP, Ovación, Líbero,
  Depor, El Comercio.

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
nocturno v2.6 (contrato, sesión limpia por partido, EFE con sus sub-scores,
TDE con indicadores, reventón de la burbuja leído antes del 1X2, tres
fuentes del pronóstico). Nada nuevo, salvo la lista.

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
   (GET /analisis/cowork/{fixtureId}) y escribí el veredicto con las
   reglas del prompt «VALIDAR LO DE AYER» (seleccion ciega salvo que
   hayas mirado el marcador antes, modoEvaluacion PRE, porLado a/b con
   veredicto + queP + leccion + skill). Si `pendientes` viene vacío, leé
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

3. Por cada fixtureId de `porHacer`, en su propia sesión:
   - GET /analisis/cowork/tde/{fixtureId} → P1a, F1 y F2 ya calculados.
   - EFE: sub-scores A-E crudos (un bloque que la rúbrica excluye va en
     `excluidos` con motivo; uno que no pudiste puntuar se deja fuera y va a
     `pendientes`; nunca un 0 inventado).
   - Tabla F1 (14-16 con zona/rol/apps) y bajas públicas también en `plantel`.
   - Reventón de la burbuja ANTES del 1X2: GET /fixtures/{fixtureId} te da
     `local.id` y `visitante.id`; GET /equipos/{id}/burbujas?proximo={fixtureId}
     de los dos (siempre con `proximo=`, para que el rival sea ESTE partido).
     Mirá `familias.total.riesgo` (nivel, puntos, confianza, motivos) y
     `familias.total.rival.tramo`. MUY ALTO o ALTO con confianza media o
     alta = no recomendar que esa racha siga (y decirlo en la lectura);
     BAJO no autoriza nada; la K alta no es alarma, el rival sí; `sin base`
     no se usa. Y la ALERTA DE EXTREMO no se salta: si
     `familias.total.extremo.activo` es true, la burbuja está en su máximo
     histórico y aunque el riesgo diga BAJO escribís EXTREMO con el N de
     partidos en `lecturaSad.reventon` y NO recomendás carga fuerte a que
     esa racha siga (bajá la confianza del pronóstico y decilo en el
     falsador). Una línea por equipo en `lecturaSad.reventon`, sin copiar
     números (el backend los recalcula al leer).
     Mirá `separacionLiga` (29/10/2026): cuánto separa el riesgo en la liga
     del equipo. Con `nivel: baja` (Argentina, Colombia, Brasil y otras
     ligas de paridad) el riesgo pesa MENOS en la lectura y en el 1X2 —las
     rachas se cortan casi al azar—, aunque los puntos no cambian; con
     `alta`, la guía pesa como está escrita. Decilo en la línea del reventón
     cuando la liga sea de paridad.
     PARTIDO DE COPA NACIONAL (Copa del Rey, Taça, Coupe de France, DFB
     Pokal; FA Cup y Coppa Italia desde cuartos, 29/10/2026): el 1X2 sale
     del MERCADO y de los skills, NO de `unXDos` del motor —en las copas la
     localía sale negativa porque el chico juega en casa, y el nivel de un
     equipo de otra categoría no compara (mirá `escala` y la alerta
     ESCALA-LIGAS)—. `separacionLiga` trae la de la copa (`competicion:
     copa`): ahí la burbuja se lee igual o mejor que en una liga.
     Leé también `otrasFamilias` de los dos: el `perfilDc` de la condición
     de hoy pesa en el 1X2 (§15.1); el resto es narrativa, y un récord de
     esas familias se sostiene, no revienta (§15), pero uno GRANDE (FAMILIA-RECORD) es cuidado con la carga (§15.2).
   - Alertas, matchup con h2a/h2b/h2c, lectura SAD, sensibilidad.
   - `tde.bloques[]` uno por equipo con `indicadores` 0/0.5/1, escala 0-10.
   - `timelineEventos` solo institucionales; `cadena.a/b.pronostico`;
     `pronostico` con motor + matriz + mercado, probabilidades y falsador.
   - `dtp.bloques[]` uno por equipo foco (leé antes GET /analisis/cowork/dtp/{id}),
     con las 6 respuestas del checklist del bloque rival.
   - Documentos: ensayo, dtp (opcional si ya va estructurado), matriz, tde.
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

1. GET << {base} >>/analisis/cowork/veredictos/pendientes
   Devuelve un sobre: `pendientes` (lo que hay que cerrar, con su marcador),
   `noListados` (cada parte sin veredicto que NO entró, con el motivo y, si
   está en juego, su minuto y marcador parcial), `criterio`, `ventanaHoras` y
   `sinCerrar`. Si `pendientes` viene vacío, leé `nota` y `noListados` y
   contame qué dijeron: ahí está si hay que esperar, avisar o si no hay nada.
   Un partido que figura TERMINADO con marcador entra aunque haya arrancado
   hace menos de 12 h: a la mañana siguiente, lo de anoche ya está listo.
   Que el once haya llegado y el bloque F esté cerrado NO cierra el caso.

2. Para cada uno, leé el parte (GET /analisis/cowork/{fixtureId}) y compará lo
   que dijiste con lo que pasó. El marcador, el acierto del 1X2, el Brier y la
   ventana del TDE los calcula la app: NO los escribas, leelos de la respuesta
   del POST.

3. POST << {base} >>/analisis/cowork/{fixtureId}/veredicto
   {
     "seleccion": "ciega",
     "modoEvaluacion": "PRE",
     "mancha": "",
     "falsadorCumplido": false,
     "porLado": {
       "a": {"veredicto": "acierto", "queP": "ganó por fuera, como se dijo", "leccion": "",
             "escenario": {"aparecio": "si", "que": "el segundo gol fue el córner al primer palo"}},
       "b": {"veredicto": "fallo",
             "queP": "aguantó el tramo final que se le daba por perdido",
             "leccion": "el bloque bajo entrenado sostiene los 90: no asumir vida útil corta sin dato",
             "skill": "teorema-del-echado",
             "reglaTocada": "escala de P(echada)",
             "otrasLecciones": [
               {"skill": "efe-clasificador", "reglaTocada": "COLAPSO EN CASCADA",
                "leccion": "con el favorito administrando la ventaja, el colapso no llegó"}]}
     }
   }

SOBRE `escenario` (por lado, opcional) — la matriz es narrativa: qué escenario
se jugó lo dice el marcador (`objetivo.matriz` del GET trae, por lado, el
escenario y lo que habías escrito para él). Vos decís si eso escrito —la
palanca para ganar, el gatillo del que perdió— fue lo que pasó: `si`,
`parcial` o `no`, y `que` en una frase. No es acierto ni entra en ninguna
tasa: es la materia de la autopsia, para que la próxima matriz aprenda.

SOBRE `cortes` (por lado; obligatorio para cada burbuja `porExplicar`) —
`objetivo.otrasFamilias` trae las burbujas de doble oportunidad, márgenes y
goles que ESTE marcador cortó; las grandes o en su récord quedan `porExplicar`
(REVENTON §15.2: un récord no se corta más que lo normal, así que algo lo
cortó). Por cada una: `{"familia": "noPierde", "ambito": "local",
"mecanismo": "<de la lista del estudio de reventones>", "porque": "una
frase con el hecho: la ficha, el once, el DT, la pelota parada"}`. Los
mecanismos son los de `GET /analisis/cowork/reventones/…`, la lista cerrada
`reventones.MECANISMOS` (el POST rechaza cualquier otro; 1534: `echada` a secas
no existe): echada_del_que_ganaba, sobreexposicion_del_que_ganaba, rival_se_echo, rival_se_sobreexpuso, roja, error_arquero, error_individual, balon_parado, penal, rotacion_o_fatiga, cambio_dt, superioridad_rival, altura, racha_de_otra_competicion, bloque_bajo_del_rival, arquero_rival, arquero_propio, doble_golpe, cambio_masivo, bajas_forzadas, sistema_propio_nuevo, rival_esteril, regresion_al_nivel, varianza, otro. Si de verdad no hay un hecho, `varianza`: también es dato.

SOBRE `seleccion` — es el campo que decide si el caso sirve para calibrar:
  ciega            el partido salió de la agenda, se eligió sin saber nada.
                   Es lo normal en este pipeline y es lo que hay que poner.
  por_resultado    lo elegiste porque pasó algo llamativo.
  post_resultado   miraste el marcador ANTES de puntuar.
Si dudás entre ciega y post_resultado, es post_resultado. Un caso mal
declarado como ciego envenena la calibración entera; uno declarado de más solo
se queda sin acreditar.

La regla de la duda vale **cuando había resultado que mirar**. Un parte tocado
con el partido en marcha y 0-0 sigue siendo ciego: no existía marcador que
contaminara nada. Eso no se tapa, se declara en `mancha`.

SOBRE `mancha` — una frase, y vacía casi siempre. Es para el caso ciego que
igual tiene algo que contar: "el parte se reescribió en el minuto 2 con el
partido rodando; el pronóstico quedó intacto", "la alineación llegó por
pantallazo sin sellar". No te salva de declarar bien `seleccion`: si lo que
pasó fue que miraste el marcador, eso es `post_resultado` y ninguna salvedad
lo arregla.

SOBRE `modoEvaluacion`: dice CONTRA QUÉ puntuaste, no cuánto viste.
  PRE    cerraste el caso contra el RESULTADO FINAL. Es lo normal.
  COND   lo cerraste contra un marcador PARCIAL, con el partido rodando: el
         acierto es condicional y podría darse vuelta. No acredita.
Todo veredicto se escribe después del partido y eso no lo vuelve COND. Haber
seguido el partido en vivo tampoco: el pronóstico ya estaba sellado y el
backend no deja pisarlo. Si eso pesa, va en `mancha`, no acá.
Declarar PRE sobre un partido sin terminar devuelve 422: el backend lo
comprueba contra nuestra base.

SOBRE la lección: una frase accionable y sobre el MECANISMO, no sobre el
rival. "Barcos define solo" no sirve; "el favorito con ventaja desde el 42
concede entre el 77 y el 90" sí. Poné `skill` SIEMPRE que la
lección sea de un skill: sin él la lección queda en `sinSkill`, aparte, y no
cuenta para nada. `reglaTocada` solo si podés nombrar la regla concreta
("bloque F · indicador F2", "ventana de 15 minutos") — si no sale del propio
texto de la lección, dejala vacía antes que inventarla.

UNA AUTOPSIA PUEDE TOCAR VARIOS SKILLS: la primera lección va en `leccion`; las
demás en `otrasLecciones` (hasta 6, cada una con `skill` y `leccion`
obligatorios). Cada una es un item propio en Aprendizaje (`fixture:lado:2`…)
y cuenta para la revisión de SU skill. No las metas en `notas`: ahí no las lee
nadie. El lado sigue siendo UN veredicto: las extras heredan el suyo.

Lo que la lección puede llegar a mover depende de la población, y eso lo
calcula la app: un caso `ciega`+`PRE` puede sostener un cambio de peso; uno
contaminado solo fija rúbrica. Se ve en `puedeMoverNumeros` en
`GET /analisis/cowork/lecciones`.


Si el POST devuelve `rechazos` con algo dentro, leelo: es un campo que
escribiste mal y que NO se guardó, con la sugerencia de cómo se llama.

Si el POST devuelve `sinPronosticoPrevio` con equipos dentro: ese lado no
tenía pronóstico declarado y su cadena NO recibió veredicto. No lo arregles
re-depositando el parte con un pronóstico nuevo —sería escribirlo con el
resultado puesto—: anotalo y seguí.

Al terminar, tres líneas: cuántos casos cerraste, cuántos acertaron el 1X2, y
cuántas lecciones dejaste con su skill.
```

---

# PROMPT CORTO — CORRIDA DE PRUEBA SOBRE UNA LIGA

Para probar el pipeline sobre unos partidos concretos, sin esperar al batch.

```text
Corrida de prueba del pipeline SAD. Mismas reglas del batch nocturno, pero la
lista de partidos la fijo yo con un filtro, no el padrón de prioridades.

1. GET << {base} >>/analisis/cowork/agenda?ligaId=<<262>>&desdeAhora=true&horas=<<6>>&incluirDescartados=true&limite=<<3>>

   Devuelve los partidos de esa liga que todavía no empezaron, dentro de la
   ventana. Vienen con su `motivo`: si dice "liga grande sin equipo arriba ni
   cambio de DT", es que no habrían entrado al batch por sí solos, y está bien
   —los estoy pidiendo yo—.

   Si `analizar` viene vacío: NO inventes fixtureIds. Decime qué devolvió
   (ventana, filtro, cuántos partidos vio) y paramos ahí.

2. Para cada partido, el pipeline completo del batch nocturno: EFE con su
   rúbrica, tabla F1 sin estado, alertas, matchup con h2a/h2b/h2c, lectura
   SAD, sensibilidad, TDE estructurado, eventos institucionales del timeline,
   cadena, y los documentos en prosa.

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
