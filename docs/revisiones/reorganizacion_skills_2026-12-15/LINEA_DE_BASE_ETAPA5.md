# Etapa 5: la semana entera de los skills nuevos (DEUDA 51)

Esta medición se hizo el 22/12/2026, entre las 15:11 y las 15:25 UTC, contra
la API de producción con el token acotado de Cowork. Producción y el repo
estaban en el mismo commit, `abf07a6`. Los números crudos están en
`LINEA_DE_BASE_ETAPA5.json`.

El método es el de `LINEA_DE_BASE.md`, con los scripts de `medicion/`, sin
cambios. La ventana va del 15/12 al 21/12 por fecha UTC del partido. Las
lecciones por ficha se contaron aparte, sobre `GET …/lecciones?limite=2000`,
cruzadas con el `fichasDisparadas` sellado en cada parte.

Este documento cierra la semana que la medición del 20/12
(`VERIFICACION.md`) cubría a medias, porque tenía 6 días y 74 partidos
cerrados. Las cautelas de aquel documento siguen en pie y no se repiten aquí:
el instrumento de la clase cambió, y unos 30 PRs del mantenimiento tocaron el
recibo en la misma semana. Lo que aquí se escribe compara números, y no dice
«mejor» ni «peor» donde la muestra no lo sostiene.

## 0. La muestra

| | Línea de base | VERIFICACION (20/12) | Esta semana |
|---|---:|---:|---:|
| Días | 30 | 6 | 7 |
| Partes | 533 | 112 | 135 |
| Con veredicto | 525 | 74 | 133 |
| De copa nacional | 62 (11,6 %) | 48 (42,9 %) | 53 (39,3 %) |
| Ciego con cuota, sin copas | 313 | 41 | 81 |

Los 135 partes sellaron sus fichas disparadas: ninguno quedó sin sello. Cada
parte tiene entre 417 y 508 fichas disparadas, con una media de 460.

## 1. El 1X2 ciego sin copas nacionales, contra la casa

| | n | El ciego acertó | La casa acertó | Diferencia |
|---|---:|---:|---:|---:|
| Línea de base | 313 | 158 (50,5 %) | 164 (52,4 %) | −1,9 pts |
| Esta semana | 81 | 43 (53,1 %) | 45 (55,6 %) | −2,5 pts |

El ciego eligió lo mismo que la casa en 74 de los 81 partidos. En los 7 en que
se apartó, acertó 1 y la casa acertó 3. La distancia con la casa es la misma
dentro del ruido: con 81 partidos, una tasa tiene un margen de unos ±11
puntos. El espejo de la API (`/ciego/espejo`, con toda la historia) pasa de
49,7 % a 50,1 %.

## 2. Las alertas y los avisos del recibo

**Las dos alertas que pidió la etapa 5** casi no se movieron. Los números son
la parte de los partes en que aparece cada una:

| Alerta | Base | Esta semana |
|---|---:|---:|
| EFE-EMPATE-TECNICO | 67,4 % | 65,2 % |
| DTP-REHACER | 58,9 % | 57,8 % |

DTP-REHACER había bajado a 44,6 % en la medición del 20/12. Con la semana
completa volvió al nivel de la base, y los 78 partes en que aparece son
`tardio`.

**Las otras alertas `dato`** promedian 4,71 por parte, contra 4,21 en la
base. Las diferencias más grandes son las mismas que explicó el 20/12, y
salen de las copas o de arreglos del mantenimiento:

- FUERA-EN-LA-HOJA baja de 45,4 % a 24,4 %;
- ESCALA-LIGAS sube de 14,8 % a 37,0 %;
- DT-DISCREPANCIA sube de 9,9 % a 19,3 %;
- VIAS-SIN-BANCO sube de 0,9 % a 12,6 %.

**El recibo sellado en la apertura del DTP** pasa de 31 % a 82 % de partes
que alguna vez tuvieron una marca. La subida viene de marcas que la base casi
no tenía:

- `tde.reasignacion.ventana`: de 2,9 % a 18,5 %;
- NOMBRE-REPETIDO: de 1,5 % a 11,1 %;
- FUERA-EN-LA-HOJA: de 8,6 % a 23,0 %.

87 partes corrigieron la apertura antes del pitazo, contra 121 en 30 días en
la base.

**Los avisos nuevos de la etapa 3** (VIAS-RENGLON-FALTA,
M2-RAMA-ARRIBA-FALTA, TDE-VIA-SIN-FALSADOR) no se pueden contar con este
método. La API no guarda el recibo de cada depósito, y estos avisos no
quedaron entre las marcas selladas de la apertura. En el control del 15/12
los cinco partes revisados a mano dieron cero en los tres.

## 3. Las lecciones

### 3.1 Por clase

Son 1.486 lecciones de 129 partidos. La clase la pone el veredicto citando
el `reglaId`, y en la base la ponía un lector sobre la prosa, así que las dos
columnas no miden lo mismo (`VERIFICACION.md` §2).

| Skill | Lecciones por partido (base → semana) | sostuvo | mal aplicada | regla falló | insumo | no dice |
|---|---|---|---|---|---|---|
| TDE | 3,4 → 2,9 | 78 → 69 % | 12,0 → 12,7 % | 5,6 → 1,3 % | 0,4 → 3,7 % | 4,1 → 12,4 % |
| DTP | 4,0 → 4,2 | 56 → 60 % | 26,1 → 15,0 % | 14,8 → 1,5 % | 1,6 → 17,4 % | 1,1 → 4,2 % |
| EFE | 1,7 → 3,6 | 61 → 73 % | 19,6 → 10,4 % | 7,7 → 2,2 % | 1,1 → 4,8 % | 9,6 → 8,4 % |
| sad | 1,5 → 0,8 | 49 → 60 % | 17,9 → 26,0 % | 30,1 → 6,0 % | 0,3 → 2,0 % | 0,5 → 3,0 % |

Sin copas nacionales (926 lecciones, 80 partidos), el TDE baja a 9,5 % de mal
aplicadas y el DTP sube a 16,4 %. El EFE y sad quedan casi igual. La forma
de la tabla es la del 20/12:

- «regla falló» cae en los cuatro skills;
- el DTP declara más insumo, por DTP-M5-rehacer-tardio;
- sad sigue recibiendo menos de una lección por partido, y es el único skill
  donde la parte de mal aplicadas sube.

### 3.2 Las reglas peor aplicadas del README §4.4

La base cuenta las lecciones `mal_aplicada` del estudio del 09/12, que cubre
unas dos semanas. Esta semana se cuenta por ficha.

| Regla (fichas) | Base: mal aplicadas | Semana: lecciones | Semana: mal aplicadas |
|---|---:|---:|---:|
| TDE 65 (`TDE-D65-*`) | 43 | 87 | 16 |
| DTP M3, el rearme (`DTP-M3-rearme`, `DTP-M5-rearme`) | 48 | 11 | 2 |
| DTP M5, contra lo concedido | 37 | 17 | 1 |
| TDE 66, la vía del empate desde el DTP | 23 | 20 | 2 |
| EFE EJE-DEBUTANTE (`EFE-AL-EJE-DEBUTANTE`) | 20 | 12 | 3 |
| TDE 44, «sigue atacando» (`TDE-D44*`) | 20 | 97 | 15 |
| EFE F3 (`EFE-F3-*`) | 19 | 73 | 5 |
| sad, el descarte (`SAD-6B-descarte*`) | 13 de 14 | 6 | 5 |
| sad, el marcador fuera del acotado (`SAD-6C-fuera-acotado`) | 9 de 17 | 0 | 0 |

**Las tres reglas a las que la etapa 3 les dio un campo** son el rearme
(`quienQuedaAtras`), lo concedido (volumen como dato) y la vía del empate
(`viasGol` del rival). Juntas tienen 5 mal aplicadas en 48 lecciones.

**Dos reglas siguen igual.** El descarte de sad sigue mal aplicado casi
siempre: 5 de 6. La TDE 65 y la TDE 44 siguen siendo las que más lecciones
mal aplicadas juntan, con 16 y 15.

**Las diez fichas con más lecciones mal aplicadas** esta semana son estas:

- TDE-D65-hecho-del-partido y DTP-M2-veredicto-ramas: 14 cada una;
- DTP-M2-cuanto-concede: 9;
- TDE-D44f-si-iguala: 8;
- DTP-M2-rama-uno-menos, EFE-AL-EJE-anuncia y DTP-POS-perfil-rival: 7 cada una;
- DTP-M2-condicion-contrario: 6;
- DTP-M2-viasGol-renglon9 y EFEDASH-6-goleada: 5 cada una.

Cinco de las diez son del M2 del DTP. DTP-M2-veredicto-ramas es la ficha de
la rama «arriba» nueva.

### 3.3 El `reglaId`

| | Lecciones | Parte |
|---|---:|---:|
| Con `reglaId` de una ficha que existe | 1.481 | 99,7 % |
| … y que está entre las disparadas del parte | 1.397 | 94,0 % |
| … y que no disparó (LECCION-ID-NO-DISPARO) | 84 | 5,7 % |
| `reglaId: nueva` (propone una ficha) | 5 | 0,3 % |
| Sin `reglaId` | 0 | — |

Sin copas, las que no dispararon son 51 de 926, el 5,5 %.

## 4. Los tokens por partido

Ningún endpoint da el gasto de la corrida por partido, y esta medición no
recorrió las siete sesiones de partes de la semana. Hay dos referencias:

- **El control del 15/12:** la conversación de cada subagente de partes llegó
  a su punto más alto entre 390 y 450 mil tokens, en tres partidos de Copa del
  Rey. Un parte del 14/12, con los skills viejos, había llegado a 408 mil.
- **La carga medida en caracteres** (`VERIFICACION.md` §3 y §5): era de unos
  380 mil por partido, y bajó a unos 295 mil después del arreglo del 20/12.
  Antes de la reorganización eran unos 500 mil.

Para medir los tokens hace falta sumar el `usage` de los subagentes de cada
sesión de partes (list_events, tipo `assistant`). Queda para la repetición de
enero.

## 5. Lo que se puede decir con esta muestra

**Lo que funciona.** Todos los partes sellan sus fichas, y casi todas las
lecciones (99,7 %) citan una ficha que existe. El 94 % cita una ficha que
disparó en ese partido.

**Lo que no cambió de forma visible.** La distancia del ciego con la casa,
EFE-EMPATE-TECNICO y DTP-REHACER.

**Lo que la muestra no deja separar.** Las reglas con campo nuevo tienen
pocas lecciones mal aplicadas. Pero también tienen pocas lecciones, y la
clase la pone ahora otro instrumento.

**Lo que hay que mirar.**

- sad tiene más mal aplicadas y menos lecciones que antes;
- el descarte de sad sigue sin chequeo;
- se concentran lecciones mal aplicadas en el M2 del DTP, incluida la rama
  «arriba» nueva.

La repetición con unos 300 partidos cerrados sin copa nacional queda para
mediados de enero, con los mismos scripts.
