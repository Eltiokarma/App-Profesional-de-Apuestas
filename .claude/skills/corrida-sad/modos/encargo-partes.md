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
- **Los skills son los del repo** (DEUDA 51, etapa 4). Cargalos con la
  herramienta `Skill` ANTES de puntuar, con el nombre exacto y sin prefijo:
  `efe-clasificador`, `teorema-del-echado`, `diagnostico-tactico` y
  `sad-analysis`. NUNCA `anthropic-skills:*` ni otro nombre con prefijo:
  quedaron en la cuenta y son la versión vieja; cargar los dos es pagar doble
  y mezclar reglas. Si `Skill` no encuentra uno del repo, leé
  `.claude/skills/<skill>/SKILL.md` con Read y decilo en la respuesta final.
  Cargar un skill trae su SKILL.md (método y principios), nada más.
- **Las fichas, UNA llamada después del expediente**: `GET
  $B/analisis/cowork/{id}/fichas` (forma breve: por skill, los principios y
  las fichas que disparan en este partido), guardada en
  `<scratchpad>/<fixtureId>/fichas.json`. `aMedioSaber` de cada skill es el
  índice de las fichas que dispara solo un «sin dato» (id, título, cuándo
  aplica): si su «aplica cuando» se da en tu partido, o un aviso del recibo
  la nombra en su `fichas`, abrila con UNA llamada `?ids=<id>,<id>` (enteras,
  disparen o no). veredicto-sad no viene antes del final. Una ficha dudosa,
  con `?ids=<id>&detalle=completo` (ejemplo, contraejemplo, chequeo). NO
  leas el `reglas.yaml` entero; una ficha que este encargo o el prompt citan
  por id y no vino en `fichas.json` se busca por su id en
  `.claude/skills/<skill>/reglas.yaml`. `calculos.md` de un skill, solo cuando
  haga falta un cálculo (lo que ya calcula la app no se rehace); `HISTORIAL.md`
  nunca.
- **Lo aprendido viaja con cada ficha** (02/01/2027): `historial` dice cuántas
  lecciones de partidos anteriores la vieron sostenerse (`sostuvo`), fallar
  (`fallo`) o aplicarse mal (`malAplicada`), y `comoRazon`, cuántas veces fue
  la razón de un parte y si se vio en la cancha: ese es el que manda. La razón de la conclusión
  (`pronostico.razon`, SAD-6G-razon) se elige por el hecho de hoy; el historial
  viene después y sirve para desconfiar de ella, no para buscar la ficha de
  mejores números (SAD-6G-historial). Elegila ANTES de escribir el ensayo, que
  la cuenta en su cierre, y que digan lo mismo. No cambia ningún número, puntaje ni alerta.
- Prensa con WebSearch/WebFetch (cargalos con ToolSearch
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
  rival), `prediccion` y `llaveAntes` (la ida y el global de una vuelta, la de
  la ficha; 1582): son las mismas respuestas de esas rutas. NO las pidas
  por separado, salvo la parte que venga con `error` (ahí sí, por su ruta:
  `analisis/cowork/antecedentes/{id}`, `fixtures/{id}`, `analisis/cowork/tde/{id}`,
  `…/dtp/{id}`, `…/f1/{id}`, `equipos/{equipoId}/burbujas?proximo={id}`,
  `predicciones/{id}`). Donde el prompt o este encargo nombran una de esas
  rutas, leé esa parte del expediente. Después, las fichas (arriba). Del
  expediente: **`f1`** (la tabla F1 sale de acá, con `jugadorId`:
  EFE-F1-decisivo, CW-4-f1-una-fila); los `sancionados` van en `fuera` con
  motivo «sanción» y el estado que mandan EFE-F1-roja-base y EFE-F1-amarillas
  (manda la ficha: el ciclo de amarillas es duda con su rama, nunca baja). Si
  la prensa dice que juega, la nota del equipo lo dice con la fuente —en una
  nota de bloque A-E, nunca `notas.F`, que se rechaza—: si no,
  SANCION-SIN-DECLARAR) →
  **el banco: `bancoProbable` del expediente (es UNA lista)**, que se escribe
  como mandan EFE-B5-por-rol, TDE-D66-banco-rival-lista y SAD-6A-banco-matriz →
  las burbujas de los dos y la predicción, que ya vienen en el expediente
  → prensa (DT de ESTA semana, bajas, once probable; sin buscar cuotas:
  CW-3b-leer-sin-cuota) →
  **EL CIEGO: `POST analisis/cowork/{id}/ciego` con tus DOS LECTURAS
  `{"ganaLocal": 55, "ganaVisita": 20, "porque": "…"}` ANTES de abrir las
  cuotas** (CW-3b-dos-lecturas; docs/COWORK.md 3-bis; antes del sello
  `cuotas/{id}` da 409 y la `ventajaPorFuerza` del TDE viene tapada) → las
  cuotas y la `ventajaPorFuerza`, que ya vienen en `despuesDelSello` de la
  respuesta del sello (no las pidas aparte, salvo que traiga `error`) → el
  JSON del parte EXACTO al punto 7 (a = local).
  El 1X2 del motor (`unXDos`), el gap y la μ están en `GET predicciones/{id}`
  (SAD-5-unxdos, SAD-PRO-poisson-mu; no existe `/estadisticas/gap`); si el
  servidor todavía no trae `unXDos`, se calcula con
  `backend/analisis/unxdos_motor.probabilidades(μ_local, μ_visita)` —la misma
  función— y se dice en `pronostico.motor`. P1a del TDE y
  `referencias.ventajaPorFuerza` ya vienen calculados en `tde/{id}` (la rama de
  ventaja la cita; el número del desenlace lo pone la fuerza). La apertura del
  DTP entra a la cadena UNA vez: re-depositar no la pisa (anti-hindsight). Las
  bajas de la base: EFE-F1-api-nivel4 (manda el parte médico de esta semana).
- El TDE: `reasignacion` en CADA bloque, con sus ramas y la ventana de cada
  una en su campo (TDE-D44-reasignacion-declarada, TDE-D44-cinco-ramas,
  TDE-D44c-ventana-relativa): relativa al gol que la abre («desde el gol +15»)
  o en minutos de reloj («60-75'»); una ventana relativa sin «+N» no se puede
  cobrar. COLAPSO EN CASCADA no se escribe: la calcula la app desde `d3`
  (TDE-IE-P-especial-colapso; `calculos.md` del EFE). La posesión y el rest
  defense: DTP-POS-perfil-rival, DTP-POS-ramas, DTP-M2-rest-defense.
- **La espina de la burbuja** (`lecturaSad.espina`, por equipo): la mandan
  las fichas SAD-1.6-* que disparan, empezando por SAD-1.6-campo y la tarjeta
  (SAD-1.6-p1-tarjeta-fuerte, SAD-1.6-p3-debil-skills,
  SAD-1.6-p3-debil-condicion, SAD-1.6-p4-pronostico); no se acomoda al 1X2
  (SAD-1.6-espina-contra-1x2) y contra el riesgo se dice
  (SAD-1.6-contra-riesgo-dicho). El riesgo es de la burbuja: con racha
  negativa, ALTO = que reviente, o sea que el equipo deje de perder. El
  ensayo la cuenta en el párrafo de las burbujas (CW-5-ensayo; si no, el
  recibo avisa `ensayo.espina`). La calibración de la espina te llega en el
  archivo común; pedila (`GET /analisis/cowork/espina/calibracion`) solo si
  no vino.
- **El pronóstico va en DOS LECTURAS** (SAD-6B-probabilidades; la forma,
  `pronostico` en docs/openapi.yaml): `pronostico.lecturas` y el backend arma
  `pronostico.probabilidades`. No mandes `probabilidades`. Ya no va como
  documento.
- **Quién pasó una llave NO se deduce del marcador**. Un partido de
  copa que se fue a penales o a la vuelta de una llave: lo dice `eliminatoria`
  de `GET fixtures/{id}/ficha` (`avanzaLado`, `penales`, `global`) y el
  título del evento del timeline («Derrota 0-1 ante X · PASA por penales
  (5-3) tras 2-2 en el global»). El marcador es a 90' y NO dice quién pasó;
  los `Shootout` no se cuentan a mano. Sin `eliminatoria` (o con `avanza`
  null), la prensa confirma o se escribe «sin confirmar». Si el recibo trae
  `ELIMINATORIA-AL-REVES`, se corrige antes de cerrar.
- **Alertas: solo códigos que existen en los skills** (los de sus fichas de
  alerta, como las EFE-AL-* y SAD-6A-div-motor-mercado; COLAPSO EN CASCADA
  no: la pone la app). Una observación que no tiene código (un DT suspendido,
  un plantel desarmado, una trampa del mercado) va en `notas` del bloque o en
  la lectura, NO como alerta con un código inventado: un código nuevo no lo
  cuenta nadie y ensucia la tira (13/10: DT-SUSPENDIDO,
  PLANTEL-DESMANTELADO, DC-TRAMPA, BAJA-ORGANIZADOR).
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
  qué quedó pendiente o roto; y si algún skill se leyó con Read porque
  `Skill` no lo encontró.
