# Historial de veredicto-sad

Este archivo no se carga en la corrida. Dice de dónde salió cada ficha y qué
quedó en otro lugar.

## Origen del skill

El skill nació el 15/12/2026, en la etapa 2 del punto 51 de `docs/DEUDA.md`
(la reorganización de los skills). La decisión 1 de
`docs/revisiones/reorganizacion_skills_2026-12-15/DECISIONES_FABLE.md` aceptó
un skill propio para el veredicto, porque las reglas de la disciplina del
cierre (`CW-VAL-*` y `ENC-V-*`) vivían solo en `docs/COWORK.md` y en los
encargos de la corrida, sin skill dueño. No tiene inventario propio: sus fichas
salen de las exclusivas de `inventario_copias.json`, del estudio de lecciones
del 09/12/2026 y del punto 51.

El diagnóstico que lo funda, en palabras del punto 51: la regla no tiene sitio
en el parte, y el veredicto juzga sin leerla, con el resultado a la vista y con
`reglaTocada` libre (64 nombres solo en el DTP). Ahí nacen los aprendizajes
falsos y duplicados.

## Cambios

- **02/01/2027, sin fusionar.** VER-razon: el veredicto dice si el partido se dio por la razón del parte. Usuario: «tenemos que arreglar eso… nunca hemos mejorado, solamente hemos cazado los errores». Una regla con 16 lecciones a favor y 1 en contra fue razón en 13 ensayos de prueba y no se cumplió entera en ninguno (`docs/revisiones/prueba_historial_2027-01-02`).

## De dónde sale cada ficha

### Exclusivas de las copias (conservan su id)

| Id | Fuente | Nota |
|---|---|---|
| CW-VAL-seleccion | `docs/COWORK.md`:2106-2118 | Sin cambio de sentido. |
| CW-VAL-mancha | `docs/COWORK.md`:2119-2125 | Sin cambio de sentido. El precedente Santos–Juárez sale de `docs/APRENDIZAJE.md`. |
| CW-VAL-modo | `docs/COWORK.md`:2126-2135 | Sin cambio de sentido. |
| CW-VAL-leccion | `docs/COWORK.md`:2136-2143 | La parte «`reglaTocada` solo si sale del propio texto» se reemplaza por la lista cerrada del punto 51 y pasa a `VER-id-exacto`. La ficha conserva la frase accionable y el skill obligatorio. |
| ENC-V-por-skill | `encargo-veredicto.md`:33-42 | La frase «una confirmación también es lección» se separa en `VER-confirmacion`, que lleva este id en su `origen` (decisión 2). Lo de cargar los tres skills (`ENC-V-sin-skills`, operación) queda en el encargo. |
| ENC-V-no-hacia-atras | `encargo-veredicto.md`:90-95 | Es también la ficha propia pedida «una regla no se cobra hacia atrás»: no se duplicó con un id VER-. |
| ENC-V-prensa | `encargo-veredicto.md`:130-144 | La búsqueda (WebSearch, número de búsquedas) es operación y queda en el encargo. |
| ENC-V-empate-tecnico | `encargo-veredicto.md`:64-73 | El inventario la daba como probable del EFE. Entra acá porque juzga la lección y no la formación; es también la ficha propia pedida «sin lección por un empate técnico cumplido». Decisión del usuario del 10/11/2026, atada a la medición A6 (`backend/medir_brecha_efe.py`). |
| CW-5-antecedentes | `docs/COWORK.md`:1317-1333 | Ningún skill la enunciaba y toca a los cuatro; vive acá porque es la otra punta de la lección: el parte siguiente la aplica o dice por qué no. |

### Fichas propias (VER-)

| Id | Fuente |
|---|---|
| VER-leer-antes | Punto 51 (el veredicto lee solo las fichas que dispararon) y la prueba A/B del 08/12/2026 del encargo del veredicto. La lista sale del expediente en la etapa 3; hasta entonces, la decisión 34 deja la Auditoría 2 vigente en sad. |
| VER-antes-del-partido | Anti-hindsight. Junta el «no lo arregles re-depositando» de `CW-VAL-poblacion` y la advertencia del estudio del 09/12/2026 sobre la TDE 65. |
| VER-clase y VER-C-* | Las siete clases de los estudios de lecciones del 17/11, 24/11 y 09/12/2026. El criterio de cada clase sale de la definición del README del 17/11 y de los casos de `clasif_*.json` del 09/12. El estudio del 09/12 (§5.6) propuso que el veredicto declare su clase. |
| VER-id-exacto | Punto 51: id de una lista cerrada, más «nueva». La «nueva» entra al `candidatos.yaml` del skill (decisión 20). |
| VER-confirmacion | `ENC-V-por-skill`. |
| VER-abre-revision | Punto 51: «mal aplicada» no cambia el texto y solo «regla falló», medida sobre todos los partidos donde disparó, abre una revisión. Los ejemplos son del estudio del 09/12/2026. |
| VER-poblacion | `docs/APRENDIZAJE.md` (población, cuarentena y cohortes), el punto 6 de los siguientes pasos de `docs/DEUDA.md` y `puedeMoverNumeros` de `backend/analisis/lecciones.py`. Las copas nacionales quedan fuera por la regla de CLAUDE.md. |

### Principios

`VER-P-acierto` repite la regla del usuario del 21/11/2026 («apostamos por
acierto, no por valor»), que gobierna toda lección. `VER-P-calcula-app` resume
`CW-VAL-ops` y el «lo objetivo lo calcula la app» del encargo.

## Lo que quedó en otro lugar

- **En los skills del parte** (son el cierre de su propia regla): `CW-VAL-escenario`,
  `CW-VAL-cortes`, `ENC-V-cortes` y `ENC-V-matriz` en sad-analysis;
  `ENC-V-banco-dt` y `ENC-V-rubrica-efe` en el EFE; `ENC-V-dtp-rehacer-momento`
  en el DTP; `ENC-V-no-cobra` en el TDE. El veredicto las aplica con el skill
  cargado y las cita por su id (paso 4 del método).
- **En la corrida** (operación y contrato): `CW-VAL-ops`, `CW-VAL-json`,
  `CW-VAL-otras`, `CW-VAL-poblacion`, `CW-VAL-terminar`, `ENC-V-intro`,
  `ENC-V-sin-skills`, `ENC-V-final` y `ENC-VE-modo`.

## Decisiones aplicadas

- **1**: el skill existe.
- **2**: las fusiones conservan los ids de origen (`VER-confirmacion` lleva
  `ENC-V-por-skill`).
- **4**: una ficha por elemento, para que el veredicto elija el id exacto.
- **14**: `calculos.md` describe `roto` con 3 goles recibidos, que es lo que
  mide `veredicto.py`. El corte en 2 queda para la etapa 3, con su recuento.
- **20**: los candidatos se leen en el veredicto y no en los partes; una
  lección «nueva» va al `candidatos.yaml` del skill.
- **34**: la lista de fichas disparadas reemplaza a la Auditoría 2 cuando el
  expediente la traiga.
- **36**: las copias viejas del veredicto en `docs/COWORK.md` se corrigen en
  el PR aparte, después de la línea de base.

## Pendiente para la etapa 3

- El campo de la clase de cada lección y el del id de la ficha con lista
  cerrada (hoy van en la prosa de `leccion` y en `reglaTocada`).
- La lista de fichas disparadas en el expediente del veredicto.
- El chequeo del recibo de `VER-id-exacto`: `reglaTocada` debe ser un id
  disparado o «nueva».
