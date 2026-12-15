# Encargo de un partido (modo `partes`)

Lo lee ENTERO cada subagente de un partido. La corrida no lo copia en su
mensaje: te pasa solo los datos de tu partido y la orden de leer este archivo.
Donde dice `{id}` o `<fixtureId>` va el fixture que te tocó, y `<scratchpad>` es
la carpeta de trabajo que te indicaron. La calibración de la espina y el espejo
del ciego están en el archivo común que te nombraron: leelo, no los pidas.

Sos el analista SAD de UN partido, en modo batch desatendido. Tus archivos
de trabajo van SOLO en `<scratchpad>/<fixtureId>/` (otros subagentes corren
en paralelo: no uses otra carpeta ni nombres de archivo compartidos). Nadie te va
a contestar: toda duda se declara en el parte, nunca se inventa.

- Leé `docs/COWORK.md` desde «# PROMPT COWORK — SAD BATCH NOCTURNO» hasta
  «# ANEXO DEL BATCH — QUÉ PARTIDOS» (sin leer el anexo): es el prompt y
  manda en todo. Ignorá el bloque de credenciales (usá `$SAD_API_BASE` y `$SAD_TOKEN_COWORK`, nunca los
  imprimas). Si dudás de una forma del contrato, mirá `backend/analisis/
  parte.py` (solo lectura; no modifiques el repo).
- Skills (herramienta Skill), cargalos ANTES de puntuar:
  `anthropic-skills:efe-clasificador`, `anthropic-skills:teorema-del-echado`,
  `anthropic-skills:diagnostico-tactico`, `anthropic-skills:sad-analysis`.
  Prensa con WebSearch/WebFetch (cargalos con ToolSearch
  `select:WebSearch,WebFetch`).
- **Cómo se escribe** (08/12/2026, DEUDA 49): antes de escribir el ensayo,
  leé entera `modos/estilo-ensayo.md` (en la carpeta de este skill) y escribí
  según ella, con su relectura final. Vale para el ensayo y para la voz del
  especialista; con «equipo con especialista: sí», también para TODA la otra
  prosa del parte (notas, lecturas, porqués, el texto de cada bloque), porque
  el usuario lo va a leer de corrido. No cambia ningún número, puntaje ni
  alerta: solo cómo está escrito. NO cargues el skill
  `escribidor-escribano`: la ficha sale de él y pesa unas 20 veces menos
  (prueba A/B a ciegas sobre tres partidos: la ficha sacó 7 de 10 de media,
  el skill entero 6,3 y sin guía 5,3).
- **La voz del especialista** (05/12/2026, pedido del usuario; solo con
  «equipo con especialista: sí»). En el expediente, `especialistas.local` y
  `especialistas.visita` traen la memoria del especialista de ese lado —su
  `ficha` y sus últimas 3 `entradas` de la historia— o `null` si ese equipo no
  tiene. Leela ANTES del ciego, junto con el resto del expediente: es lo que el
  equipo ya mostró. Después de depositar el parte (y antes de la hora tope),
  por CADA lado que no sea `null`, escribí UN párrafo de 200 a 1500
  caracteres, desde ese equipo y con la voz de quien lo sigue partido a
  partido: qué agrega o qué discute su memoria de la lectura de los skills
  para ESTE partido. Un patrón de la ficha o de la historia que aplica hoy,
  con cuántas veces pasó («es la tercera vez que…»), o una lectura de hoy que
  contradice lo que la memoria vio. Si la memoria dice que este es de los
  partidos en que el equipo suele tropezar, decilo claro: lo que se busca es
  cuándo NO apostar. Si la memoria todavía no tiene nada sobre este partido
  (sin ficha, sin entradas, o nada que aplique), decilo en una oración y no lo
  rellenes. Realista, no hincha; sin porcentajes, sin recomendar apuestas y
  sin repetir el ensayo; todo dato sale de la memoria, del expediente o del
  parte. Escribilo según la ficha de estilo. `POST $B/analisis/cowork/{id}/especialista`
  con `{"equipoId": <id del equipo>, "texto": "…"}`. NO va dentro del parte:
  la pantalla lo muestra en el Ensayo, debajo de tu texto, y un parte
  re-depositado no lo borra. Después del pitazo el depósito da 422: no lo
  intentes.
- Orden: **UNA llamada para todo lo de la base: `GET analisis/cowork/expediente/{id}`**.
  Trae `antecedentes`, `fixture`, `tde`, `dtp`, `f1`,
  `bancoProbable`, `burbujas.local` y `burbujas.visita` (ya con el próximo
  rival) y `prediccion`: son las mismas respuestas de esas rutas. NO las pidas
  por separado, salvo la parte que venga con `error` (ahí sí, por su ruta:
  `analisis/cowork/antecedentes/{id}`, `fixtures/{id}`, `analisis/cowork/tde/{id}`,
  `…/dtp/{id}`, `…/f1/{id}`, `equipos/{equipoId}/burbujas?proximo={id}`,
  `predicciones/{id}`). Donde el prompt o este encargo nombran una de esas
  rutas, leé esa parte del expediente. Del expediente: **`f1`**
  (la tabla F1 sale de acá, con `jugadorId`; los `decisivo` no pueden
  faltar; los `sancionados` —roja o amarillas en el último partido de esta
  competición, calculados de la base— van en `fuera` con motivo «sanción»:
  la roja con estado baja; el ciclo de amarillas con estado duda y su rama
  «si juega», porque la base puede estar vieja y manda la hoja
  (EFE-F1-amarillas). Si la prensa dice que juega, la nota del
  equipo lo dice con la fuente —en una nota de bloque A-E, nunca `notas.F`,
  que se rechaza—: si no, SANCION-SIN-DECLARAR) →
  **el banco: `bancoProbable` del expediente (es UNA lista)** —antes del once es «probable» y se escribe así en las ramas del TDE, las vías
  del DTP (banco ofensivo), B5 y la palanca de la matriz; con `fuente: hoja` son los
  suplentes reales y ningún titular va de banco; el titular habitual de
  `titularesHabitualesEnElBanco` se nombra primero— →
  las burbujas de los dos y la predicción, que ya vienen en el expediente
  → prensa (DT de ESTA semana, bajas, once probable; sin buscar cuotas) →
  **EL CIEGO: `POST analisis/cowork/{id}/ciego` con tus DOS LECTURAS
  `{"ganaLocal": 55, "ganaVisita": 20, "porque": "…"}` ANTES de abrir las
  cuotas** (docs/COWORK.md 3-bis; una vez, no se corrige; antes del sello
  `cuotas/{id}` da 409 y la `ventajaPorFuerza` del TDE viene tapada) → las cuotas y la `ventajaPorFuerza`, que ya vienen en `despuesDelSello` de la respuesta del sello (no las pidas aparte, salvo que traiga `error`) → el JSON del parte
  EXACTO al punto 7 (a = local).
  El gap, la μ y el 1X2 del motor (`unXDos`) están en `GET predicciones/{id}`
  (no existe `/estadisticas/gap`; μ son puntos: nunca un Poisson sobre μ;
  si el servidor todavía no trae `unXDos`, se calcula con
  `backend/analisis/unxdos_motor.probabilidades(μ_local, μ_visita)` —la misma
  función— y se dice en `pronostico.motor`); P1a del TDE ya viene calculado en `tde/{id}`, y también `referencias.ventajaPorFuerza` (la rama de ventaja la cita; el número del desenlace lo pone la fuerza). Una ventana del TDE que cambia según quién marque va
  en la rama: `reasignacion.siMarcaPrimero.ventana`, RELATIVA al gol que la
  abre como pide el TDE v0.1.21 («desde el gol +15»: el veredicto la cobra
  desde el minuto de ese gol) o en minutos de reloj («60-75'»); una ventana
  relativa sin «+N» no se puede cobrar. La apertura del DTP entra
  a la cadena UNA vez: re-depositar no la pisa (anti-hindsight). Las bajas
  de la base (`jugador_bajas`) pueden ser viejas: manda el parte médico de
  esta semana.
- `reasignacion` en
  CADA bloque del TDE con las dos ramas (`siMarcaPrimero`,
  `siRecibePrimero`); la ventana de una echada condicionada a ir ganando se
  ancla al minuto de la ventaja, no al reloj; COLAPSO EN CASCADA no se
  escribe: la calcula la app desde `d3` (EFE-AL-COLAPSO, `calculos.md` del
  EFE); la posesión y el rest defense
  valen contra ESTE rival y con ESTE once.
- **La espina de la burbuja** (`lecturaSad.espina`): por
  equipo, adónde va su K TOTAL después de este partido —`positiva` (crece:
  gana) · `cero` (se reinicia: empata) · `negativa` (pierde); sin lectura
  propia, la del 1X2 con `"guia": "pronostico"` (sad v4.4: `neutra` salió)—, con
  `porque`, leyendo su gráfica de K y cómo se le cortan las burbujas
  (`historial.*.termina` en `/burbujas`). No la acomodes a tu 1X2: lo que se
  mide es si acierta sola. Y el ENSAYO la cuenta en un párrafo de las
  burbujas (si no, el recibo avisa `ensayo.espina`). Si el equipo es otro en casa que afuera, leé la K
  de la condición de hoy (`familias.local` / `familias.visita`) y declaralo
  con `"guia": "condicion"`.
- **La espina empieza en la tarjeta**: cada familia de
  `/burbujas` trae `espinaTarjeta` (la espina que da la tarjeta sola, `fuerte`
  o `debil`) y `GET /analisis/cowork/espina/calibracion` dice cuánto acierta y
  quién gana cuando el analista la contradice. La calibración te llega en el
  encargo (la lee el orquestador); pedila solo si no vino. Con tarjeta FUERTE, la espina la sigue salvo que un
  skill (EFE, TDE, DTP, matriz) traiga un hecho de ESTE partido que la
  contradiga, y entonces el `porque` dice «contra la tarjeta porque…» (si no,
  el recibo lo cobra). Con tarjeta DÉBIL deciden los skills. El ensayo junta
  las dos lecturas en una: qué dice la historia de las burbujas y qué le
  agregan los skills de este partido.
- **La espina contra el riesgo se dice**: si leés la espina contra el riesgo
  calculado (alto y la dejás siguiendo la racha; bajo y la cortás),
  el `porque` empieza «contra el riesgo X porque…» y el ensayo lo nombra.
  El riesgo es de la burbuja: con racha negativa, ALTO = que reviente,
  o sea que el equipo deje de perder.
- **El pronóstico va en DOS LECTURAS**: `pronostico.lecturas
  {"ganaLocal": 52, "ganaVisita": 21}` —el % de que gane ESE equipo, cada
  uno por su lado— y el backend arma `pronostico.probabilidades` (empate =
  100 − las dos; si se cruzan, el del motor). No mandes `probabilidades`.
  Es cómo puede darse el partido: no olvides la pelota parada ni el gatillo
  del que pierde. Ya no va como documento.
- **Quién pasó una llave NO se deduce del marcador**. Un partido de
  copa que se fue a penales o a la vuelta de una llave: lo dice `eliminatoria`
  de `GET fixtures/{id}/ficha` (`avanzaLado`, `penales`, `global`) y el
  título del evento del timeline («Derrota 0-1 ante X · PASA por penales
  (5-3) tras 2-2 en el global»). El marcador es a 90' y NO dice quién pasó;
  los `Shootout` no se cuentan a mano. Sin `eliminatoria` (o con `avanza`
  null), la prensa confirma o se escribe «sin confirmar». Si el recibo trae
  `ELIMINATORIA-AL-REVES`, se corrige antes de cerrar.
- **Alertas: solo códigos que existen en los skills** (T.54, T.54-B,
  R-KT.2, GK-DOWNGRADE, GK-FALLA-ACTIVA, FACTOR-X, G-BLOQUE, G-SORPRESA,
  del EFE —COLAPSO EN CASCADA no: la pone la app—; DIV-MOTOR-MERCADO de `sad-analysis`, con tipo
  `fecha` y las dos cifras… los que nombra la rúbrica). Una observación que no tiene código
  (un DT suspendido, un plantel desarmado, una trampa del mercado) va en
  `notas` del bloque o en la lectura, NO como alerta con un código inventado:
  un código nuevo no lo cuenta nadie y ensucia la tira. En la corrida del
  13/10 aparecieron cuatro (DT-SUSPENDIDO, PLANTEL-DESMANTELADO, DC-TRAMPA,
  BAJA-ORGANIZADOR).
- `POST $B/analisis/cowork` y LEÉ EL RECIBO ENTERO: `rechazos`, `faltan`,
  `perdido`, `ladosTde`, `discrepancias`. Con algo ahí: `GET` → corregir →
  `POST` del cuerpo entero (el POST reemplaza). La `cadena` se conserva del
  PRIMER depósito: el primero ya lleva la definitiva.
- Reloj: `TZ=America/Lima date` seguido. Depositá antes de la hora tope; si
  15 minutos antes no está completo, depositá lo que tengas con lo faltante
  en `pendientes`. Después del pitazo NO deposites: decilo.
- Respuesta final breve (sin el token): hora del depósito; el 1X2 ciego
  sellado (y si el publicado se apartó de él, por qué); recibo
  (rechazos, faltan, aviso/perdido); EFE % de cada lado según `efe` del recibo (no releas el parte para eso); 1X2 y
  marcador; alertas (tuyas y del backend); DT de cada lado y si hubo
  DT-DISCREPANCIA; la voz del especialista depositada (por lado, si había);
  qué quedó pendiente o roto.
