# Historial del EFE en fichas

Versión vigente: **v2.0 (15.12.2026)**, la reorganización en fichas (DEUDA 51). Entró a producción con el push a `main` del 14/12/2026 a las 22:17 de Lima; la corrida la carga del repo, sin zip.

Este archivo no se carga para analizar un partido. Guarda de dónde sale cada ficha, qué se
retiró y por qué, y qué quedó pendiente fuera de esta carpeta. Los números entre paréntesis
son las decisiones de `docs/revisiones/reorganizacion_skills_2026-12-15/DECISIONES_FABLE.md`.

## De dónde sale

Las fichas se escribieron el 15/12/2026, en la etapa 2 del punto 51 de `docs/DEUDA.md`, a
partir del inventario `inventario_efe.json` (196 entradas, ids `EFE-` y `EFEDASH-`) y de las
exclusivas del EFE en `inventario_copias.json` (ids `CW-` y `ENC-`). Las fuentes fueron la
rúbrica del clasificador v1.12 (`docs/skills/efe-clasificador/references/rubrica-efe-v1.12.md`)
y el skill efe-dashboard v1.15 (`docs/skills/efe-dashboard/`). Ninguna regla ni ningún número
cambió de sentido, salvo lo que mandan las decisiones citadas abajo.

El changelog completo y el apéndice de casos de validación siguen en
`docs/skills/efe-clasificador/references/HISTORIAL.md` y en
`docs/skills/efe-dashboard/references/HISTORIAL.md`. Acá va el resumen.

## Versiones

| Versión | Fecha | Qué trajo |
|---|---|---|
| v1.4 | 24/03/2026 | B5, T.54-B, el bloque H, G-BLOQUE, COLAPSO EN CASCADA y F4, tras Estudiantes 5-0 Central Córdoba (caso 1). |
| v1.5 | 25/03/2026 | B6, el ×1,5 de F2c, F5, GK-DOWNGRADE y FACTOR-X, tras Junior 2-0 Bucaramanga (caso 2). |
| v1.6 | 21/10/2026 | COLAPSO deja de predecir goleadas; barrido fijo de F5; T.54 descuenta lo heredado y respeta la serie nueva; B5 por lo que entra; GK-FALLA-ACTIVA; G-SORPRESA amplía el rango. |
| v1.7 | 25/10/2026 | La F3 por zona; recambio de oficio o reconvertido; la jerarquía de fuentes; el D3 con su contexto; la rama por calendario; el empate técnico de formación; EJE-DEBUTANTE entra a la rúbrica. |
| v1.8 | 28/10/2026 | T.54 en los dos lados con `dt.desde`; el rodaje del arquero; la zona por rol en el grid; las fuentes con fecha; la caja baja al H. |
| v1.9 | 01/11/2026 | La F1 lleva al equipo que puede jugar; la rama en los dos lados en copa; el arquero del día; las fuentes en las dos direcciones; qué anuncia la F3 por zona; D3 y E en la condición. |
| v1.10 | 10/11/2026 | El rehacer con orden fijo; D1 y T.54 corto condicionados; EJE-DEBUTANTE sobre el grid; la roja de la base es Baja y las amarillas Duda; la F3 DEF anuncia la vía o el volumen; el banco probable; el once tardío. |
| v1.11 | 17/11/2026 | Una fila por titular sin umbral; B y F se recomputan siempre; el arco mide continuidad; la rama por el clasificado o eliminado; B5 por rol en copa; el rol de hoy en la competición. |
| v1.12 | 24/11/2026 | EJE-DEBUTANTE dice una sola cosa y va condicional sobre la línea; la F3 cubierta por la segunda línea o por el banco; C4 con su condición; el arco sin dueño con nombre. |
| dashboard v1.15 | 2026 | Disciplina de categoría, FECHA-1, GOLEADOR-AL-BANCO, E-CUARENTENA, TRAMO TRAMPA y los extremos de la caja, que nunca llegaron a la corrida. |

Dos notas de la v1.12 viven solo aquí: «campeón consagrado» no abre la rama «once
alternativo» (dos partidos, uno en contra, y «sin nada en juego» ya lo cubre), y sigue
pendiente que la app cargue a todos los arqueros convocables en la F1 y en `bancoProbable`.

## Lo que cambió de destino por una decisión

**Retiradas, con su motivo:**

- `EFE-AL-G-CLASICO` (24): pedía pesar «módulos emocionales» que la app no tiene. La etiqueta
  CLÁSICO del calendario sigue y alimenta `EFE-G-modificador`.
- `EFE-AL-T6` (24): usaba un ICF que no se define en ningún lado.
- `EFE-AL-fraccionada` (24): no está en la lista de códigos y su nombre se confundía con la F3.
- `EFEDASH-4-colapso-ventaja` (23): COLAPSO POR VENTAJA PERDIDA predecía una diferencia
  amplia, contra la v1.6 del clasificador.
- `EFEDASH-4-K-INV` (23) y `EFEDASH-4-CRISIS-EX` (23): sin umbral ni criterio. Una crisis
  extra-cancha va en `notas`.
- La banda de goleada del 8-15 % de `EFEDASH-6-sesgos` (23): era una probabilidad suspendida
  y sin backtest. El resto de esa ficha sigue.
- El código GK-SIN-CATEGORÍA de `EFEDASH-1-B6-direccion` (23): su contenido quedó como
  contraejemplo de `EFE-AL-GK-DOWNGRADE`, con el dato nuevo ARQUERO-NUEVO.
- El código T.54-E de `EFEDASH-2-interino-promovido` (23): la regla entró como cálculo del
  bloque A, en `EFEDASH-1-asuncion-efectiva` y en `calculos.md`, sin alerta propia.
- `EFE-AL-tabla-resumen` (2): repetía la condición de cada alerta con sus marcas de versión;
  el índice sale de `reglas.yaml`.
- `EFEDASH-0-fuente-verdad` (2): la ruta del prompt del proyecto no existe y la rúbrica es la
  del clasificador. Queda la copia vieja `backend/analisis/prompts/EFE_v1_5_prompt.md`, que se
  revisa en la etapa 3 con el criterio de la decisión 26.
- `EFEDASH-4-alertas` (2): copia de las fichas de alertas.
- `EFEDASH-errores` (2): cada error repetía una regla que ya tiene ficha.
- `EFEDASH-3-render` y `EFEDASH-7-output` (3): pasos del dashboard interactivo (el JSX, el
  archivo, la coordinación con futbol-timeline). La app dibuja lo mismo y la corrida no los
  usa.

**Fundidas (2).** Cada ficha fundida conserva los ids en `origen`:

- `EFEDASH-6-palanca-banco` en `EFE-B5-por-rol`.
- `EFEDASH-6-arco-no-gatillo` en `EFE-B6-continuidad-no-via`.
- `EFEDASH-6-eje-no-gatillo` en `EFE-AL-EJE-anuncia`.
- `EFEDASH-4-F3` en `EFE-F3-segunda-linea`.
- `EFEDASH-1-F6` en `EFE-AL-EJE-DEBUTANTE`, con el origen de la alerta como campo nuevo.
- `EFEDASH-2-interino-promovido` en `EFEDASH-1-asuncion-efectiva` (23).
- `EFEDASH-1-B6-direccion` en `EFE-AL-GK-DOWNGRADE` (23).
- `ENC-P-bajas-viejas` en `EFE-F1-api-nivel4`: decían lo mismo.

**Entraron desde el dashboard (3 y 23):** GOLEADOR-AL-BANCO, FECHA-1, E-CUARENTENA, TRAMO
TRAMPA y la rebaja de confianza en copa, más las demás reglas del dashboard que la rúbrica no
tenía (categoría, once probable nivel C, asunción efectiva, bloque improvisado o
estructural, bloque no probado, la matriz y su disciplina).

**Entraron desde las copias:** las exclusivas del EFE de COWORK.md y de los encargos
(`CW-4-dt-red-manda`, `CW-4-dt-base-fiable`, `CW-4-dt-sin-establecer`, `CW-4-f1-una-fila`,
`ENC-V-banco-dt`, `ENC-V-empate-tecnico`) y las fuentes peruanas, `CW-9-fuentes-peru`, como
ficha que dispara solo en partidos peruanos (35). El 15/12/2026 respondieron las seis
fuentes de la lista (futbolperuano.com, RPP, Ovación, Líbero, Depor y El Comercio). Si Perú
sale de `ligas_vivo()`, la ficha vuelve a este historial.

**Pasaron a candidatos (20).** Las entradas de historial con candidatos abiertos
(`EFE-F3-candidatos`, `EFE-F4-candidato-genk`, `EFE-PUNT-candidatos`,
`EFE-AL-T54-candidatos`, `EFE-AL-EJE-candidatos`, `EFE-AL-G-SORPRESA-candidato` y
`EFE-AL-COLAPSO-candidatos`) se copiaron a `candidatos.yaml`, que lee el veredicto. De
`EFE-AL-COLAPSO-candidatos` quedan aquí la historia de la reescritura de la v1.6 y el caso de
referencia; el tope del bloque D por D3 ❌ es regla viva y está en `calculos.md`
(EFE-D3-tope). `EFEDASH-candidatos` dejó de mandar «ejecutarlos en cada EFE»: el parte no los
aplica y el veredicto los cuenta.

## Conflictos que se resolvieron al escribir

- **Amarillas (21).** El ciclo de amarillas es Duda con su rama, como dice la rúbrica v1.10
  (`EFE-F1-amarillas`). El encargo de partes las pone como baja y hay que corregirlo.
- **Caja de sensibilidad (22).** Van los dos números: el porcentaje de la app, sin el sin
  dato en el denominador, y los dos extremos, que calcula el backend
  (`EFE-CAJA-sensibilidad`, `calculos.md` EFEDASH-2bis-extremos).
- **COLAPSO EN CASCADA (27).** La calcula solo la app, sin la condición «sigue atacando» del
  encargo.
- **EJE-DEBUTANTE.** Rige la v1.12: amplía el rango y el volumen concedido, y la vía la fija el
  DTP. COWORK.md:953-955 conserva todavía «baja al DTP como vía del rival».
- **El recómputo.** Con el once, B y F se recomputan siempre, y el 3 es solo el corte desde el
  que la app lo exige. COWORK.md:980 conserva «con 3 o más fijos rotados».
- **B6 por lesión corta.** Rige la v1.10-v1.11: vía a vigilar, no vía del rival, salvo
  GK-FALLA-ACTIVA o errores documentados.
- **La reducción DEF.** Rige la F3 DEF de la v1.10: anuncia la vía del rival o el volumen
  concedido; el «no el volumen» de la v1.8 quedó corregido.
- **El principio de no sobrescribir.** Venía de las planillas; se conservó en la forma «lo
  declarado no se reescribe para que cuadre», porque en la app el POST reemplaza el parte
  entero y la apertura y el ciego se sellan solos.

## Diferencias entre el texto y la app (5)

Las fichas y `calculos.md` dicen lo que mide la app y anotan la diferencia. Cada una tiene
que quedar también como pendiente en `docs/DEUDA.md`, con la medición que la cerraría:

- Roles: `rolSugerido` corta por minutos con 75, 50 y 25 %; la rúbrica, por titularidades con
  80, 50 y 20 %.
- Arquero cubierto: `gk_cubierta` pide una titularidad en la temporada; la rúbrica, 15
  partidos en la categoría o titularidades en 12 meses.
- Empate técnico: la app pide una brecha de 5 puntos o más y cuenta T.54-B como T.54; la
  rúbrica no dice ninguna de las dos cosas.
- IP: la app usa 3 o menos para verde y 7 o menos para ámbar; la rúbrica dejaba un hueco entre
  3 y 3,5.
- El ×1,5 del arquero: la app lo aplica a todo titular fijo ausente; la excepción de dos
  arqueros que rotan solo toca la zona del día.
- Las ramas sin once: la app saca al titular fijo de más peso; la rúbrica decía «el 🔴 más
  pesado».
- La hoja incompleta: la app cierra el F desde 7 nombres casados y resuelve las alertas
  condicionales con 11 titulares; la rúbrica pedía 11 para cerrar el F.

## Pendiente fuera de esta carpeta

- `docs/DEUDA.md`: anotar las siete diferencias de arriba con su medición (5).
- `.claude/skills/corrida-sad/modos/encargo-partes.md:66-70`: las amarillas pasan a Duda (21),
  y en la l. 97 se quita «sigue atacando» de COLAPSO (27).
- `docs/COWORK.md:953-955` y `:980`: las copias viejas de EJE-DEBUTANTE y del recómputo, en el
  PR aparte de la decisión 36, ordenado respecto de la línea de base.
- `backend/analisis/prompts/EFE_v1_5_prompt.md`: si `cliente.py` lo sigue cargando, se
  reemplaza por una rúbrica generada desde estas fichas; solo se borra si nadie lo lee (26).
- Etapa 3: los campos nuevos que piden las fichas con `campo_nuevo`, los extremos de la caja,
  el segundo porcentaje de E-CUARENTENA y los cálculos marcados en `calculos.md` (25).

`ENC-V-empate-tecnico` vive en veredicto-sad: juzga la lección, no la formación, y un id no se repite entre skills.

## Ajuste del 02/01/2027, aprobado por el usuario

EFE-F4-rama-dos-lados-copa y EFE-F4-rama-calendario: en copa nacional la rama «once alternativo» va en los dos lados aunque el calendario esté libre. Base: 9 partidos de copa (`docs/revisiones/estudio_lecciones_2027-01-02`).

Avisos nuevos del recibo, sin cambiar la regla: LINEA-NUEVA-DE-GATILLO (EFE-AL-EJE-anuncia) y GOLEADOR-SIN-DECLARAR (EFEDASH-1-GOLEADOR-AL-BANCO).
