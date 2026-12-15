> **Reemplazado el 15/12/2026 (DEUDA 51).** Los skills de análisis viven ahora en
> `.claude/skills/<skill>/` (SKILL.md, reglas.yaml, calculos.md, HISTORIAL.md) y la
> corrida los carga del repo, sin zip: TDE v0.2.0, DTP v2.0, EFE v2.0, sad v5.0 y
> veredicto-sad. Esta carpeta queda como copia de las versiones en prosa anteriores.

> **Actualizado el 24/11/2026.** La copia del repo está en **teorema-del-echado
> v0.1.28**, **diagnostico-tactico v1.10**, **efe-clasificador v1.12** (rúbrica en
> `references/rubrica-efe-v1.12.md`) y **efe-dashboard v1.15** (propuestas aprobadas
> el 24/11 en `docs/revisiones/*_propuesta.md`, desde
> `docs/revisiones/estudio_lecciones_2026-11-24/`); sad-analysis sigue en v4.8.
> Zips subidos a la cuenta el 24/11 hacia las 07:54 de Lima.

# Snapshot de los skills — material de referencia, no fuente de verdad

> **Actualizado el 21/11/2026 (tarde).** La copia del repo está en **sad-analysis v4.8**
> (`docs/revisiones/SAD_v4.8_propuesta.md`: el juicio «¿entrarías?» del analista,
> `separacionLiga` y el cierre de las burbujas). La cuenta sigue con la v4.7 hasta
> Zip subido a la cuenta el 21/11 a las 08:40 de Lima.

> **Actualizado el 21/11/2026.** La copia del repo estaba en **sad-analysis v4.7**
> (`docs/revisiones/SAD_v4.7_propuesta.md`, aprobada el 21/11: el caso Bayern–Köln,
> el perfil DC del rival, el margen apretado y la lista de lo que no es motivo).
> Zip subido a la cuenta el 21/11 a las 04:41 de Lima.

> **Actualizado el 17/11/2026.** La copia del repo estaba en **sad-analysis v4.6**,
> **teorema-del-echado v0.1.27**, **efe-clasificador v1.11** (rúbrica en
> `references/rubrica-efe-v1.11.md`), **efe-dashboard v1.14** y
> **diagnostico-tactico v1.9** (propuestas aprobadas en `docs/revisiones/*_propuesta.md`
> del 17/11, desde `docs/revisiones/estudio_lecciones_2026-11-17/`). **Primera
> versión con núcleo**: el changelog, los casos y las mediciones de cada skill
> viven en su `references/HISTORIAL.md`, y `backend/test_nucleo_skills.py` cuida
> que una regla no quede solo ahí (`scripts/nucleo_reglas.json`). La cuenta sigue
> con la versión anterior hasta que el usuario suba los zips.

> **Actualizado el 10/11/2026.** La copia del repo está en **sad-analysis v4.5**,
> **teorema-del-echado v0.1.26**, **efe-clasificador v1.10** (rúbrica en
> `references/rubrica-efe-v1.10.md`), **efe-dashboard v1.13** y
> **diagnostico-tactico v1.8** (propuestas y decisiones en
> `docs/revisiones/RESUMEN_GENERACION_2026-11.md`). La cuenta sigue con la
> versión anterior hasta que el usuario suba los zips.
>
> *Nota anterior (22/10/2026):* `teorema-del-echado` está en **v0.1.22** (cada rama con su número,
> `docs/revisiones/TDE_v0.1.22_propuesta.md`); antes, en **v0.1.21**:
> la v0.1.20 vigente de la cuenta más la revisión aprobada por el usuario
> desde el dossier (`docs/revisiones/TDE_v0.1.21_propuesta.md`). Hasta que el
> usuario la suba a la cuenta, la cuenta sigue en v0.1.20. `diagnostico-tactico`
> se trajo de la cuenta el mismo día y está en **v1.4** (revisión aprobada,
`docs/revisiones/DTP_v1.4_propuesta.md`), y `efe-clasificador`, también traído
> de la cuenta, está en **v1.6** (`docs/revisiones/EFE_v1.6_propuesta.md`; la
> rúbrica pasa a `references/rubrica-efe-v1.6.md`). `efe-dashboard` se trajo de la
> cuenta el 21/10 (v1.8). `sad-analysis` está en **v4.0** y `efe-dashboard` en
> **v1.9** (revisión aprobada, `docs/revisiones/SAD_v4.0_propuesta.md`). El resto sigue siendo la foto del 13/09.

Copia de los cinco skills del pipeline SAD tal como estaban el **13.09.2026**,
subidos por el usuario para diseñar el bucle de aprendizaje
(`docs/APRENDIZAJE.md`).

Tres cosas que conviene tener claras antes de tocar nada aquí:

1. **La fuente de verdad son los skills de la cuenta de Cowork**, no esta
   carpeta. Esto es una foto para poder diseñar contra algo concreto y, el día
   que toque regenerar los `.zip`, tener una línea base con la que comparar.
2. **La app nunca escribe aquí.** Lo que la app acumula son *lecciones* en
   `efe.db`; convertirlas en una versión nueva de un skill es un paso manual
   que el usuario autoriza (ver la fase D del diseño).
3. **Si el usuario actualiza un skill en Cowork, esta copia queda vieja.**
   Antes de usarla como base de un `.zip`, pedir la versión del día.

## Qué hay dentro que importa para el bucle

| Skill | Su superficie de aprendizaje | Disciplina que impone |
|---|---|---|
| `teorema-del-echado` | `assets/casos/registro.csv` (44 columnas: lo declarado, lo observado y la `leccion`) + `references/CALIBRACION.md` | tres poblaciones (`ciega`, `por_resultado`, `post_resultado`) y **solo la ciega calibra**; Brier objetivo < 0.20; umbral binding N ≥ 5 |
| `diagnostico-tactico` | "REGISTRO DE LA CADENA — validación acumulada" (M5) | "los casos contaminados fijan rúbrica pero **no acreditan**" |
| `efe-clasificador` | registro de casos de validación (bloques A-H) | cada corrección derivada se ata a un caso numerado |
| `sad-analysis` | `references/casos_referencia.md` + `scripts/audit_protocol.py` | el script detecta pasos faltantes, **no modifica veredictos** |
| `futbol-timeline` | — | no tiene registro propio: su acierto se mide indirectamente |

La coincidencia entre los dos primeros no es casual y es lo que sostiene todo
el diseño: **un caso elegido porque pasó algo no prueba nada.** Cualquier
acumulación automática que mezcle las dos poblaciones infla la tasa de acierto
y produce exactamente el error que la calibración del TDE ya detectó una vez
(11% real contra 31% mezclado).

- `escribidor-escribano/`: el criterio de redacción (copia del 02/12/2026). Lo usan la historia de los equipos con especialista y sus partes; la copia está acá para que un agente de fuera la lea sin tener el skill instalado.
