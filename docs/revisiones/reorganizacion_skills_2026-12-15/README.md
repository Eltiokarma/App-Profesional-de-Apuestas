# La reorganización de los skills: inventario y propuesta (DEUDA 51, etapa 1)

15/12/2026. Es la etapa 1 del punto 51 de `docs/DEUDA.md` y termina en el
**punto de freno**: la etapa 2 (escribir los skills nuevos) no arranca hasta
que el usuario dé el visto bueno y responda las decisiones del §6.

Esta etapa no cambió ninguna regla, ningún número ni ningún archivo de la app.
Solo inventarió lo que hay y propone adónde va cada cosa.

## 1. Qué se hizo

Seis lectores revisaron, línea por línea, todo lo que hoy le dice al analista
cómo trabajar. A cada regla vigente le asignaron un id estable y un destino.
Cada inventario se comprobó con python: el JSON carga, los ids son únicos y
ninguna ancla de `scripts/nucleo_reglas.json` quedó sin entrada.

| Inventario | Fuente | Entradas |
|---|---|---:|
| `inventario_tde_skill.json` | SKILL del TDE v0.1.28 | 146 |
| `inventario_tde_refs.json` | referencias del TDE (INDICE_IE, TIPOLOGIA, DETECCION_DATOS, CALIBRACION, PLANTILLA_CASO) | 143 |
| `inventario_dtp.json` | SKILL del DTP v1.10 | 165 |
| `inventario_efe.json` | rúbrica del EFE v1.12 y efe-dashboard v1.15 | 196 |
| `inventario_sad.json` | sad-analysis v4.8 y sus referencias | 264 |
| `inventario_copias.json` | `docs/COWORK.md` desde la l. 746 y los seis archivos de la corrida | 196 |
| `inventario_recibo.json` | los códigos de `backend/analisis/parte.py` | 73 |

Todo está en `inventario/`, con un resumen por inventario (`resumen_*.md`) y el
encargo que recibieron los lectores (`ENCARGO_INVENTARIO.md`). Cada entrada de
regla tiene un tipo: `metodo`, `principio`, `ficha`, `calculo` (lo hace el
backend), `historial` (no se carga) o `retirar`. Además trae la regla
condensada, cuándo aplica, qué la dispara (`siempre`, `dato` o `parte`), en qué
campo del parte se escribe, quién la verifica (`recibo`, `recibo_posible`, `dato`
o `criterio`), su ancla en el texto de hoy y las lecciones que la tocaron.

## 2. Lo que se carga hoy y lo que se cargaría

| Skill | Caracteres hoy | Fichas y cálculos con la forma nueva | Lo que se carga siempre |
|---|---:|---:|---:|
| TDE (SKILL) | 110.510 | ~54.000 (~85 fichas tras fundir duplicados) | método ~3.000 y principios ~2.000 |
| TDE (referencias) | 109.446 (el 39 % es historia) | ~40.000; el analista, ~32.000 | método ~1.500 y principios ~1.600 |
| DTP | 84.975 (y 36.000 de historial) | ~64.000 | ~19.000 con las 25 fichas `siempre` |
| EFE | 115.742 | ~70.600 (94 de 163 disparan por un dato) | método ~1.500 y principios ~1.900 |
| sad-analysis | 102.225 | ~83.000-94.000 | ~4.000, más ~9.000 de las 25 `siempre` |
| Copias fuera de los skills | 138.710 | ~55.000 de operación y ~6.000 de citas por id | el prompt del analista baja de ~69.000 a ~13.000 |

El ahorro no sale de condensar cada regla, porque muchas ya son cortas y cada
ficha suma un ejemplo y un contraejemplo. Sale de tres cosas:

- **No cargar la historia**: las capas de versiones, los casos que la fundaron y
  los candidatos pasan a `HISTORIAL.md`.
- **No cargar las fichas que no disparan**: el expediente sabe qué fichas tocan
  a cada partido.
- **No copiar**: COWORK.md y los encargos citan el id y dejan de repetir el texto.

Estimado por partido con las cuatro capas: entre 90 y 140 mil caracteres, contra
los ~420 mil de hoy más el prompt. La cifra fina sale cuando el expediente
dispare fichas de verdad, en la etapa 3.

## 3. La estructura nueva

```
.claude/skills/<skill>/
  SKILL.md        método en prosa corta (cita ids) + 8-10 principios al frente
  reglas.yaml     las fichas: id, regla (2-3 oraciones), aplica_cuando, disparo,
                  se_escribe_en, verifica, ejemplo, contraejemplo, va_con, cede_ante
  calculos.md     lo que calcula el backend, para leerlo y no rehacerlo
  HISTORIAL.md    versiones, casos y candidatos; el analista no lo carga
```

Hay que reconocer un costo de la forma nueva: quedan unas 600 fichas en total
(614 antes de fundir: TDE 162, DTP 104, EFE 134, sad 214). Por eso cuentan las reglas de
edición del punto 51 (una regla por ficha, ampliar = editar «aplica cuando»,
tope de largo, «mal aplicada» no cambia el texto) y que el veredicto lea solo
las fichas que dispararon.

**Un skill nuevo para el veredicto.** Hay 42 reglas de análisis que hoy viven
solo en COWORK.md y en los encargos. Unas tienen dueño claro: el ciego y el 1X2
van a sad, el DT y las fuentes al EFE, la herencia al TDE y el banco de la hoja
al DTP. Las de la disciplina del veredicto (`CW-VAL-*`, `ENC-V-*`) no tienen
dueño. La propuesta es un skill `veredicto-sad` con sus fichas, porque el
veredicto es el eslabón que fabrica los aprendizajes falsos.

## 4. Lo que encontró el inventario

### 4.1 Reglas que se contradicen y siguen escritas como vigentes

Lo más grave: el analista hoy recibe órdenes opuestas y el resultado depende de
cuál lea primero.

- **Copias viejas en COWORK.md**:
  - manda la disciplina 35 del TDE, que derogó la 55 (l. 1515), y conserva el «antes del 75» (l. 1524);
  - las «cuatro líneas» del DTP, cuando el skill tiene 11 renglones (l. 1448);
  - EJE-DEBUTANTE como «vía del rival» (l. 953) y el recómputo «con 3 o más fijos rotados» (l. 980);
  - el riesgo bajo «seis de cada diez revientan», que sad 1.7 (h) prohíbe escribir;
  - la espina en el extremo «a cero», que sad 1.6 (g) cambió en la v4.4. El `comoSeArregla` del recibo (`parte.py`:4396) repite la versión vieja.
- **El encargo de partes contra la rúbrica**: pone las amarillas como baja (la
  rúbrica dice duda) y le agrega a COLAPSO una condición que no existe.
- **Dentro del TDE**:
  - las referencias mandan corregir μ por la localía de la liga, cosa que la disciplina 47 y `tde.py` prohíben;
  - el PASO 4 y varias referencias piden probabilidades suspendidas desde la v0.1.20;
  - la 33 choca con la 47 sobre publicar dos μ;
  - la 51 y la 54 tratan el mercado en clave de valor, contra CLAUDE.md;
  - el recibo propone como hecho válido «el rival sigue atacando», que la 65 rechaza.
- **Dentro del DTP**: los penales vacíos (v1.5 contra v1.7-1.8) y MECANISMO-ABIERTO,
  que manda «degradar las K» en una capa que no usa K.
- **Dentro de sad**: «prevalece el delta» contra 6-A; la regla del empate 6-B
  contra `pronostico.lecturas`; los pisos de no-victoria contra el número del
  mercado; truncar la ventana contra «la fórmula del nivel no se toca».
- **Entre el texto y el código**: la echada termina con el 2.º gol en el skill y
  con el 3.º en el veredicto; los umbrales de roles (80/50/20 contra 75/50/25) y
  del arquero cubierto difieren entre la rúbrica y la app; `openapi.yaml` describe
  todavía la espina «neutra» y un `ieNivel` con semáforo.

### 4.2 Reglas que viven donde la corrida no las lee

- **Diez reglas del EFE están solo en efe-dashboard**, que la corrida no carga:
  GOLEADOR-AL-BANCO (sad la usa sin definirla), FECHA-1, E-CUARENTENA, TRAMO
  TRAMPA, COLAPSO POR VENTAJA PERDIDA y otras.
- **sad**: dos gatillos y el corte de la ventana están solo en las referencias.
- **TDE**: el registro canónico por sha256, el criterio de `pre_rubrica` y el
  test de esquema vigente están solo en el HISTORIAL.
- **En el código, sin texto**: el IE sin S (divisor 7), el umbral de P1a en 0,30 y
  `dosVentanas`.
- **Solo en COWORK**: `sinCarriles` y las 42 exclusivas del §3.

### 4.3 Lo que se propone retirar

27 entradas `retirar`. Entre ellas:

- las probabilidades suspendidas del TDE: P(gol|SOB) en dos versiones, P(fractura) y la cadena;
- la corrección de μ por localía;
- la tabla del mercado de `ley_regresion_nivel` y «el value no cura el reset»;
- las referencias suspendidas de sad: Poisson v6, Fe Perdida y Tensión (15.600 caracteres que hoy viajan con el skill);
- las salidas manuales: JSX, «ofrecer el siguiente paso» e «inglés para la Premier»;
- la condición «arriba» de la v1.8 del DTP.

Nada se retira sin la respuesta del §6.

### 4.4 Qué no se puede ver hoy

**El recibo no frena nada.** De 73 códigos, ninguno bloquea; solo frena
`ParteInvalido`. Además, unos diez avisos dependen de que la prosa diga una
frase, y los cuatro de COHERENCIA no son deterministas.

**Las reglas peor aplicadas casi no tienen chequeo.** El orden sale de las
lecciones `mal_aplicada` del estudio del punto 50:

| Regla | Mal aplicadas | Hoy | Propuesta |
|---|---:|---|---|
| TDE 65: el desenlace del que persigue y el banco condicionado | 43 | recibo de forma | recibo de contenido contra `bancoProbable` |
| DTP M3: el rearme | 48 (todo M3) | criterio | campo «quién queda atrás» por rama |
| DTP M5: contra lo concedido | 37 | criterio | volumen por bloque y en el área, como dato |
| TDE 66: la vía del empate desde el DTP | 23 | criterio | comparar con los `viasGol` del DTP rival |
| EFE EJE-DEBUTANTE | 20 | `parejasNuevas` solo sobre el XI de referencia | correrlo sobre el once oficial |
| TDE 44: el defecto «sigue atacando» | 20 | criterio | recibo posible con `p1a.margen` |
| EFE F3 | 19 | calculada | que la nota nombre la zona y quién la cubre |
| sad: el descarte | 13 de 14 | ninguno | `faltan` sin `pronostico.descarte` |
| sad: el marcador fuera del acotado | 9 de 17 | ninguno | determinista contra los cuatro del acotado |
| sad: el falsador | 8 de 12 | solo su presencia | una cláusula por (1X2)/(marcador), sin volumen en el 1X2 |

Entre las fichas y los cálculos de los cuatro skills, el inventario marca 125
que ya verifica el recibo, 203 que podría verificar, 173 que dependen de un dato
y 218 que quedan a criterio. La espina de sad y la TDE 65 quedan fuera de
la máquina hasta medirlas, como dice el punto 51.

**Campos que el parte no tiene** (marcados `NUEVO`):

- `viasGol` por renglón: sin él, 11 fichas del DTP quedan en `criterio`;
- el falsador por vía del TDE;
- la caja de sensibilidad calculada;
- la vía de cada gol en el cierre;
- ARQUERO-NUEVO y FECHA-1 como datos;
- la posesión y el veredicto «arriba» del DTP;
- el estado «banco probable» en la F1 del EFE.

## 5. El orden de las etapas siguientes

1. **Etapa 2, los skills nuevos** (~3 M tokens, 20-30 USD): con las decisiones del
   §6 resueltas, escribir `SKILL.md`, `reglas.yaml`, `calculos.md` y
   `HISTORIAL.md` de cada skill en `.claude/skills/`, con revisión del Escribano.
   Lleva el test de que toda ancla y toda entrada `ficha` del inventario tienen
   su ficha. Antes de tocar nada, la versión de hoy se etiqueta en git y se mide
   la línea de base: las tasas de avisos del recibo y el estudio del punto 50.
2. **Etapa 3, la app**: el contrato con los campos `NUEVO`, el expediente que dice
   qué fichas disparan, el recibo por id, la lección con lista cerrada y la CI.
3. **Etapa 4**: COWORK.md y los encargos citan por id; el contrato sale del
   openapi.
4. **Etapa 5**: verificación contra la línea de base.

## 6. Decisiones para el usuario (el punto de freno)

Al lado de cada una va mi recomendación. Las marcadas ✱ cambian lo que el
analista hace, y conviene que las decida el usuario. Las demás son limpieza que
se puede aceptar en bloque.

### Generales

1. ¿Se aceptan la estructura del §3 y el skill `veredicto-sad`? → **Sí.**
2. ¿Se aceptan en bloque las 27 retiradas del §4.3 y las fusiones de duplicados
   (TDE de 99 a ~85 fichas, DTP con seis reglas fundidas)? → **Sí.**
3. ¿Sale efe-dashboard de la corrida? Hoy no se carga; sus reglas útiles pasan
   a fichas del EFE. → **Sí.**
4. ✱ Las listas cerradas de sad (hechos de la espina, lo que no es hecho, lo
   medido que no es motivo): ¿una ficha por elemento, para que el veredicto
   elija el id exacto, o una por lista, que ahorra unos 11 mil caracteres? →
   **Una por elemento**: el objetivo es la precisión del veredicto, y solo se
   cargan si disparan.
5. Cuando el texto y la app miden distinto (umbrales de roles, arquero cubierto,
   brecha ≥ 5, la echada con 2 o 3 goles): ¿la ficha dice lo que la app mide y
   anota la diferencia? → **Sí.** La rúbrica no puede mandar algo que nadie
   calcula. Si se prefiere la rúbrica, se cambia el código en la etapa 3, con
   backtest donde haya un número calibrado.

### TDE

6. ✱ ¿Se retira la corrección de μ por localía (INDICE_IE, PLANTILLA)? → **Sí**:
   lo prohíben la 47 y `tde.py`.
7. Entre la 33 y la 47, ¿manda la 47 (μ_partido en una sola versión)? → **Sí.**
8. ¿Salen la 51 y la 54 (el mercado) del TDE, al historial? → **Sí**: chocan con
   «apostamos por acierto».
9. ¿Son erratas las «probabilidades de ambas vías» (PASO 4) y los «8-10 casos»
   (PASO 6)? → **Sí.**
10. ¿Se retiran las reglas del `registro.csv` (11, 15, 58), ahora que el registro
    es la base de partes? → **Sí**, salvo que el usuario lo siga usando.
11. ✱ «Necesita ganar»: ¿baja P1a a 0 (rúbrica y backend) o vive solo en SOB1
    (lección)? → **Abierta**: cambia un indicador puntuado.
12. ✱ P1a sin motor: ¿cualitativo declarado o `sin dato` + caja? → **`sin dato` +
    caja**, como hace el backend.
13. ✱ ¿La copia renglón por renglón (66) se exige también en `siIguala` y
    `siLeEmpatan`? → **Sí**: lo piden las lecciones.
14. ✱ La echada: ¿termina con el 2.º gol (skill) o con el 3.º (veredicto)? →
    **Abierta.**

### DTP

15. ✱ Penales sin base: ¿«nunca vacía», con el lanzador de pelota parada
    (v1.7-1.8), o «sin ejecutor, dicho así» (v1.5 y el recibo)? → **«Nunca
    vacía»**, que es lo último decidido, y el recibo se alinea.
16. ¿Se retira «degradar las K» de MECANISMO-ABIERTO? → **Sí**: el DTP no usa K.
17. ✱ ¿El veredicto por rama gana la rama «arriba», como la posesión? → **Sí**, con
    campo nuevo en la etapa 3.
18. ¿`viasGol` pasa a ser estructurado por renglón? → **Sí** (etapa 3).
19. ¿La regla de `sinCarriles` sube a ficha del DTP? → **Sí.**
20. Los candidatos, ¿a un `candidatos.yaml` aparte del HISTORIAL, para que el
    cierre siga sumando casos? → **Sí.**

### EFE

21. ✱ Amarillas de la base: ¿baja (encargo) o duda (rúbrica v1.10)? → **Duda**,
    como dice la rúbrica; se corrige el encargo.
22. ✱ Caja de sensibilidad: ¿un porcentaje sin el sin-dato (app) o los dos
    extremos (dashboard)? → **Los dos**: el porcentaje de la app y los extremos
    calculados por el backend.
23. ✱ Las diez reglas que solo viven en el dashboard: ¿entran como fichas? →
    **Que entren** GOLEADOR-AL-BANCO, FECHA-1, E-CUARENTENA, TRAMO TRAMPA y la
    rebaja de confianza en copa. **Que se retiren** COLAPSO POR VENTAJA PERDIDA
    (contradice la v1.6), K-INV, CRISIS-EX y la banda de goleada del 8-15 %
    (probabilidad suspendida). **Abiertas**: T.54-E y GK-SIN-CATEGORÍA.
24. G-CLÁSICO, T.6 y «formación fraccionada», que usan módulos que la app no
    tiene: → **retirar** salvo que el usuario los use.
25. ¿La app calcula B6, D1, E2-E4, A1-A2 y el diagnóstico H3? Son fórmulas ya
    definidas, y solo cambia quién las escribe. → **Sí** (etapa 3).
26. ¿Se borra `backend/analisis/prompts/EFE_v1_5_prompt.md`, la copia vieja que usa
    la vía API? → **Revisarlo en la etapa 3**: hay que ver antes si `cliente.py`
    lo sigue usando.
27. ✱ COLAPSO EN CASCADA: ¿solo la app, sin la condición «sigue atacando»? →
    **Sí.**

### sad-analysis

28. ¿Se retiran «prevalece el delta», la tabla del mercado y «el value no cura
    el reset»? → **Sí** (CLAUDE.md).
29. ✱ Con `pronostico.lecturas`, ¿se retira la regla del empate 6-B? → **Sí**:
    manda la intersección de las lecturas.
30. ✱ ¿En `probabilidades` van los pisos de no-victoria o el número del mercado?
    ¿Y con μ < 0,30 manda el motor o el mercado? → **Abierta.**
31. ✱ ¿Se unifican las listas de hechos de 1.6 (g) e (i)? ¿La rotación o el
    descanso confirmados valen también en el extremo? → **Abierta**: la espina
    está fuera de la máquina hasta medirla.
32. ¿La viñeta «leer el corte en el extremo sin hecho no funcionó» pasa a
    historial? → **Sí.**
33. ¿Entran al skill las reglas que viven solo en casos_referencia y en
    ley_regresion_nivel, salvo «truncar la ventana»? → **Sí.** «Truncar la
    ventana» se retira, porque la fórmula del nivel no se toca.
34. ¿La Auditoría 2 se reemplaza por la lista de fichas que disparan? → **Sí.**

### Copias y corrida

35. ¿Siguen vigentes las fuentes peruanas (CW-9-fuentes-peru)? → **Abierta.**
36. Hay arreglos de bugs que no esperan a la etapa 2: el `comoSeArregla` de
    ESPINA-SIGUE-EN-EXTREMO y el de `tde.reasignacion.desenlace`, el «a cero» de
    las l. 1344 y 4396 de `parte.py`, y las copias viejas de COWORK de §4.1. ¿Se
    arreglan ya? → **Sí, en un PR aparte**, porque hoy orientan mal cada parte.
