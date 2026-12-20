# SAD · Análisis pre-partido — guía para el agente

App **autocontenida** de análisis pre-partido de fútbol y apuestas:
web (React + Vite + TS) + backend (FastAPI, solo lectura) + Motor SAD.
Todo en español (UI, commits, docs).

## Comandos

La lista entera está en **`docs/COMANDOS.md`** (sacada de acá el 02/12/2026: este
archivo se carga en cada paso de cada agente). Leela ANTES de tocar código o de
correr un test o un backtest. Lo de todos los días:

```bash
npm install && npm run dev        # web en http://localhost:5173
npm run build                     # typecheck + build (SIEMPRE antes de commitear)
pip install -r backend/requirements.txt
python -m uvicorn backend.app:app --port 8000
python -m backend.seed_demo       # DBs demo con esquemas reales (./demo_data)
python -m backend.test_api        # el contrato web↔backend
python -m backend.test_arquitectura # las guardias del código (docs/FALLAS.md)
```

Cada módulo de `backend/` tiene su `backend/test_<módulo>.py`, y todos corren
en CI (`.github/workflows/ci.yml`).

Modo de datos por `.env`: `VITE_DATA_SOURCE=mock` (motor local demo) o
`http` + `VITE_API_BASE_URL` (backend real). Ver `.env.example`.

## Arquitectura (contract-first)

```
docs/openapi.yaml  ←── FUENTE DE VERDAD del contrato web↔backend
src/api/           DTOs + cliente fetch tipado
src/services/      datasource.ts (Mock/Http, MISMO contrato) · appdata.ts (DTO→UI)
src/motor/         Motor SAD en TS: niveles ventana-20, q*/k* con reseteo,
                   fusión k = k⁺+k⁻, bins v6, regresión §5 — VERIFICADO contra
                   docs/MOTOR_SAD_EXTRACCION.md; no tocar fórmulas sin ese doc
src/sections/      Partidos (inicio) · Cuotas · Burbujas · Skills · Estadísticas ·
                   Aprendizaje (lecciones por skill) · Equipo
src/components/    KLineChart (picos K) · KBarChart (rachas de cuota) ·
                   TablaPosiciones (ÚNICA clasificación, con sus fases) ·
                   DtpPizarra (cierre+apertura del DTP y cadena) ·
                   ParteCowork (el parte depositado + caja del once) ·
                   TeamSearch, shell
backend/           FastAPI de SOLO LECTURA sobre sad/levels/constants/discreto.db
```

## Reglas del proyecto (resumen operativo)

**El texto entero de cada regla, con su caso y sus mediciones, está en
`docs/REGLAS.md`** (sacado de acá el 11/11/2026, incidencia 1377: este archivo
se carga en cada paso de cada agente). Leé la sección del área en
`docs/REGLAS.md` ANTES de tocar ese código, clasificar una incidencia de esa
área o revisar un skill. Acá queda lo que hay que hacer.

- **Las `.db` jamás se commitean**. `backend/ingesta/` es la única capa que
  escribe datos (extractor → sad.db, pipeline → derivadas). La clave de
  API-Football vive en `.env`/env vars, jamás hardcodeada ni con prefijo VITE_.
- **Contrato primero**: un cambio de API va a `docs/openapi.yaml`, luego
  backend + `src/api/types.ts` + ambos datasources (mock y http) + tests.
- **La matemática del motor es sagrada**: se valida contra
  `docs/MOTOR_SAD_EXTRACCION.md` y `scripts/test-motor.ts`. Números calibrados
  (puntos del reventón, umbrales, pesos de skills) solo con el backtest a la
  vista, en los dos lados (Python y TS) y en los vectores dorados.
- **Despensa del EFE**: campo sin fuente va VACÍO; `investigado_en` es la fecha
  real (`docs/DESPENSA_DESKTOP.md`).
- **UI**: inline styles con las variables del tema, números tabulares, todo en
  español. Teléfono: grilla de una columna = `minmax(0,1fr)`, botonera con
  `flexWrap`, y `scripts/audit-movil.mjs` a 360 y 390 px antes de dar por bueno
  un layout. Componentes ÚNICOS: `TablaPosiciones` (tabla con sus fases),
  `CalendarioSad` sobre `/equipos/{id}/calendario` (etiquetas desde
  `backend/calendario.py`), `RachasCuotas` + `ControlesCuotas` (sin cuota, la
  gráfica sale vacía), `puntosEtiquetados` de `src/lib/kview.ts` para toda
  gráfica de K, márgenes = sequía (`sequiaMargen`).
- **Parte de Cowork** (`docs/COWORK.md`, hoy lo escribe la corrida de Claude
  Code): el parte NO trae nada calculable —se recalcula en
  `backend/analisis/parte.py`/`bloque_f.py` y se ignora si llega—. Un bloque
  sin puntuar no es un cero (`declarado`; sin sub-scores, `porcentaje: null`).
  El POST reemplaza el parte entero y lo perdido sale en `perdido`; el
  veredicto acepta el eco de su GET y `cerradoEn` no se re-sella. Bloque F:
  `POST …/xi` o `xi/auto` (un once con < 7 nombres casados no cierra; no pisa un
  lado sin `reemplazar`). TDE uno por equipo, índice número / nivel etiqueta.
  `dt` = `{nombre, desde|meses}` (nunca 0; `dt.banco` para un DT ausente).
  Un bloque nuevo del prompt necesita su sitio en el parte.
- **Equipos de interés**: quien juega un torneo internacional de clubes se
  sigue entero (todos sus partidos y plantel) aunque su liga no esté en `LIGAS`.
- **Agenda**: el padrón es UNO, `extractor.ligas_vivo()` (vía `_padron()`); el
  orden, las copas medidas (prioridad 8), lo que queda fuera por defecto, el
  `corte` por `limite` y los descartes con motivo están en `docs/REGLAS.md`.
  Los torneos de selecciones son UNA lista (`extractor.TORNEOS_SELECCIONES`):
  los oficiales entran solos a la agenda; ninguno es copa nacional.
- **Vigilancia**: `latido` (el silencio cuenta como fallo; cobertura contra lo
  que la agenda habría elegido), incidencias depositadas por cada corrida y el
  mantenimiento que las verifica, agrupa por CAUSA y arregla la CLASE con un PR
  por grupo, fuera de las zonas sagradas. Resuelta = en producción (`/health` →
  `commit`).
- **`sad.db` es la factura de Railway**: la ingesta guarda solo los mercados de
  `backend/cuota_mercados.py`; retención por fixture con índice, una vez al
  día; lo pesado en SUBPROCESOS y con `SAD_SIN_HILOS=1` si importa `backend.app`.
- **Tres tokens**: `SAD_API_TOKEN` (maestra, nunca a un agente),
  `SAD_TOKEN_COWORK` (lista de permitidos: un endpoint nuevo nace denegado) y
  `SAD_TOKEN_WEB` (solo lee; lo que escribe va en modo administrador 🔑).
- **Jev** (`docs/JEV.md`): clasificador de TEXTO, nunca pronosticador ni juez de
  números; el texto de fuera va en `estado`; sin clave responde simulado con
  confianza 0; lo que responde se guarda SELLADO. Usos: coherencia del parte
  (`SAD_JEV_COHERENCIA`) y modo de fallo del veredicto (no toca métricas).
- **Skills**: dan narrativa y números (EFE %, IE/ISE, matriz); no se los juzga
  por ganarle al mercado (el 1X2 se mide aparte). La matriz va estructurada y
  el recibo avisa si se aparta > 5 puntos del 1X2.
- **Costo de la IA** (`docs/efe-dtp/COSTO_IA.md`): lo que está en la base se
  calcula (calendario, cronología, insumos del TDE), no se le pregunta al
  modelo, y lo que no se puede calcular se declara en `noCalculables`.
- **Lo que sale de la base, no del marcador ni de la API sola**: sancionados
  (`backend/sanciones.py`, la hoja manda), quién pasó una llave
  (`backend/eliminatoria.py`, `avanza` null antes que adivinado), de qué está
  hecho el nivel (`ventanaNivel`, `fiabilidadMu`; la fórmula NO se toca).
- **Identidad en UN archivo**: `backend/identidad.py` decide si dos nombres son
  la misma persona; un caso nuevo se arregla ahí con su test en
  `backend/test_identidad.py`.
- **Escaneo preventivo**: del código (`docs/FALLAS.md` +
  `backend/test_arquitectura.py`, en CI) y de los datos
  (`backend/analisis/escaneo.py`, `CHEQUEOS`). El mantenimiento arregla la
  clase y deja la guardia; la cola de incidencias no puede crecer.
- **Copas nacionales**: se analizan pero quedan fuera de toda métrica de
  Aprendizaje, del valor contra el mercado y de la simulación
  (`escala.copas_nacionales`).
- **Rol contra el grid y duelos del M2** piden rehacer el DTP
  (`dtp_cowork.ROLES_GRID_REHACE`).
- **Apostamos por ACIERTO, no por valor** (usuario, 21/11/2026, repetido
  porque se olvidaba): lo que se busca es **cuándo NO apostar**. Una señal
  (burbuja, alerta, semáforo, candidato) se juzga por cuánto más pierde o
  empata el elegido con ella que sin ella, qué parte de los partidos marca y
  qué parte de los tropiezos caza, y si se repite. **Nunca** por si la casa ya
  la cobra, si le saca margen o si leemos mejor que ella: eso no se mide ni se
  escribe como conclusión. Las burbujas no dicen quién gana: avisan cuándo no
  apostar.
- **La conclusión del parte** (`pronostico.conclusion`, sad v5.1, SAD-6G): a
  dónde ir en claro (gana X con todo o no, X no gana, no ir), sin porcentaje;
  no sale del número ni lo mueve. Se mide por acierto solo desde el 20/12/2026
  (`simulacion.CONCLUSION_DESDE`), nunca hacia atrás. Los partes del skill
  nuevo que salieron sin ella: la reconstruida a ciegas
  (`backend/analisis/reconstruida.py`), aparte y nunca mezclada.
- **El 1X2 ciego** (`backend/analisis/ciego.py`): el analista sella su 1X2
  ANTES de ver la cuota; con el token de Cowork la cuota de un partido por
  jugarse se abre después del sello. Se mide por acierto contra la casa.
- **Simulación de apuesta** (`backend/analisis/simulacion.py`,
  `docs/METODO_APUESTA.md`): el método proporcional va primero; cuenta desde el
  28/10/2026; con cada versión nueva de un skill, anotar la hora en
  `SUBIDA_VERSION`. La demo se GENERA del backend. No se abre al token de Cowork.
- **Reventón de la burbuja** (`docs/REVENTON.md`): `backend/analisis/burbuja.py`
  con espejo `src/lib/burbuja.ts` sobre `scripts/casos_burbuja.json` (una regla
  cambiada en un solo lado tumba un test); GUÍA, no probabilidad; puntos
  calibrados; extremo y cerca-de-extremo se gritan aparte; los amistosos
  cuentan; las otras familias (`familias.py`/`familias.ts`) son narrativa.
  `separacionLiga` dice cuánto pesar la guía; no mueve puntos.
- **DTP por Cowork** (`backend/analisis/dtp_cowork.py`): insumos de la ficha,
  `dtp.bloques[]` estructurado; la clase y `c1Tde` las calcula el backend; la
  apertura entra a la cadena una vez; el TDE hereda del DTP.
- **Git**: trabajar en rama + merge; push solo como respaldo.

## Estado actual

Lo hecho, sección por sección: `docs/REGLAS.md` (al final).

## Deuda, historia y pendientes → `docs/DEUDA.md`

Lo que se sabe roto o pendiente, la historia de cada decisión (puntos 1 a 19:
DT de la base, cuotas, plan de API-Football, sesiones fijas y rutinas con sus
ids, revisiones de skills, decisiones del usuario) y los siguientes pasos
viven en `docs/DEUDA.md`. Se sacó de acá el 03/11/2026 porque este archivo se
carga en cada paso de cada agente y la historia no hace falta para analizar un
partido. **Leelo antes de** clasificar una incidencia del mantenimiento,
revisar un skill, tocar las rutinas o retomar un pendiente del usuario; y un
pendiente nuevo se anota allá, no acá.
