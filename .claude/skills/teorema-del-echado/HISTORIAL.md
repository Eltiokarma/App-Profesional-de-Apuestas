# Teorema del Echado: historial

Versión vigente: **v0.2.0 (15.12.2026)**, la reorganización en fichas (DEUDA 51). Entró a producción con el push a `main` del 14/12/2026 a las 22:17 de Lima; la corrida la carga del repo, sin zip.

Este archivo no se carga en los partes ni en el veredicto. Guarda las versiones, lo
retirado con su motivo, las fusiones, lo que la app mide distinto del texto y los
candidatos. La historia larga del skill, con cada caso, sigue en
`docs/skills/teorema-del-echado/references/HISTORIAL.md` y en
`docs/skills/teorema-del-echado/references/CALIBRACION.md`.

## Versiones

- **v0.1.28** (`TDE-HIST-version`): la última versión en prosa, de 490 líneas y unos
  111 mil caracteres, con cinco referencias (INDICE_IE, TIPOLOGIA, DETECCION_DATOS,
  CALIBRACION y PLANTILLA_CASO).
- **Reorganización del 15/12/2026** (DEUDA 51, etapa 2): el skill pasa a método,
  principios y fichas con id. Ninguna regla ni ningún número cambió de sentido, salvo
  lo que mandan las decisiones de
  `docs/revisiones/reorganizacion_skills_2026-12-15/DECISIONES_FABLE.md` que se citan
  abajo. El inventario de origen está en
  `docs/revisiones/reorganizacion_skills_2026-12-15/inventario/inventario_tde_skill.json`
  y `inventario_tde_refs.json`.

Hitos que las fichas ya no nombran, para leer las lecciones viejas:

- v0.1.18: se prohíbe corregir μ_partido por la localía a mano (disciplina 47).
- v0.1.20: se suspenden las tablas de probabilidad, el riesgo compuesto y el semáforo
  (Brier peor que la tasa base en las dos vías).
- v0.1.21: la expulsión se desdobla según el marcador (disciplina 16).
- v0.1.23: se quita el tope «antes del 75» de `siLeEmpatan`.
- v0.1.25: el desenlace de la rama que persigue pasa a `abierto` por defecto (disciplina 65).
- v0.1.26: «en su plan» para los que no son favorito ni obligado, y «sigue atacando»
  describe la amenaza, no la pelota (disciplina 44 b).
- v0.1.27: la plantilla de `siExpulsion` y «SOB1 dice la necesidad, no el régimen».
- 10/11/2026: la disciplina 55 deroga la 35 (sin once confirmado, F1 es nivel C).
- 21/10/2026, incidencia 22: sin bloque S el IE se calcula sobre F, C y P con divisor 7.

## Lo que se retira, con su motivo

Nada se borra: lo retirado se recupera de aquí si vuelve a hacer falta.

| id | Qué decía | Por qué se retira |
|---|---|---|
| `TDE-P2-tablas-probabilidad-suspendidas` | Tablas IE → P(echada), ISE → P(sobreexposición) y riesgo compuesto. | Suspendidas en la v0.1.20: Brier peor que la tasa base en las dos vías (skill −1,79 y −0,60). Vuelven solo con el alta del semáforo (calculos.md). Decisión 2. |
| `TDE-IE-MAP-ie-prob` | Tabla IE → P(echada), con techo y piso de 10 y 90 %. | La misma suspensión; quedan las bandas ordinales. Decisión 2. |
| `TDE-IE-C-pfractura-mapeo` | Tabla de C → P(fractura). | La misma suspensión; la reemplaza TDE-P2-fractura-cualitativa. Decisión 2. |
| `TDE-IE-PGOL-fractura` | P(gol tras fractura) por perfil del rival, con «default alto». | La misma suspensión; sobrevive la vía de gol del rival en prosa. Decisión 2. |
| `TDE-IE-ISE-psob-suspendida` | Columna P(sobreexposición) y P(gol tras sobreexposición). | La misma suspensión. Decisión 2. |
| `TDE-D42-dos-versiones-pgol`, `TDE-IE-ISE-doble-publicacion` | P(gol tras sobreexposición) publicada con el rival administrando y sin él. | Publica un número suspendido; lo que queda (declarar la interacción con sus dos lecturas) está en el principio TDE-D14-interaccion-sin-coeficiente. Decisión 2. |
| `TDE-IE-P-localia-correccion` | Sumar al μ del local la diferencia entre la localía real de la liga y +0,382. | Lo prohíben la disciplina 47 y `tde.py`; corregir μ a mano es tocar la salida del motor (TDE-045/046 invirtió el favorito). Decisión 6. |
| `TDE-IE-FICHAMIN-localia-0382` | Si falta la localía modelada, usar +0,382 y declararlo. | La misma prohibición: μ_partido se publica como sale del motor. Decisión 6. |
| `TDE-D35-xi-sin-confirmar` | Sin XI confirmado, F1 sin dato. | Derogada por la disciplina 55 (TDE-D55-once-probable-nivel-c). Una copia vieja sigue en `docs/COWORK.md:1515` (decisión 36). |
| `TDE-D65-hecho-sin-peso` | No hay lista cerrada de hechos con puntos. | Duplica la disciplina 14, que vive en el principio TDE-D14-interaccion-sin-coeficiente. Decisión 2. |
| `TDE-IE-ISE-expulsion-candidato` | La anulación del ISE por roja según el marcador, como candidato. | Ya no es candidato: es la disciplina 16 y está en el contrato (`siExpulsion`). Su contenido vive en TDE-D16-expulsion-desdoble. Decisión 2. |
| `TDE-D51-mercado-dos-cantidades` | Registrar nivel de cierre y delta de apertura a cierre; «prevalece el delta». | Trata el mercado en clave de valor, contra «apostamos por acierto», y no habla del tramo final. Decisión 8. |
| `TDE-D54-dispersion-casas` | Candidato: rango entre casas y posición de la casa afilada. | La misma razón. Decisión 8. |
| `TDE-D11-huecos-registro` | Un hueco de numeración del registro no se rellena. | Regla del `registro.csv`, que hoy es la base de partes. Si el CSV vuelve a usarse, se recupera de aquí. Decisión 10. |
| `TDE-D15-esquema-por-fila` | Cada fila declara su esquema y se recomputa en columna aparte. | La misma razón (el test de «esquema vigente» queda en calculos.md). Decisión 10. |
| `TDE-D58-conteo-registro` | Cada versión declara el conteo de filas e ids del registro. | La misma razón. Decisión 10. |
| `TDE-P5-salida-dashboard` | Salida por defecto en un dashboard JSX validado con @babel/parser. | Salida manual de claude.ai; en la corrida el TDE va al parte. Decisión 2. |
| `TDE-CIERRE-siguiente-paso` | Ofrecer el siguiente paso al cerrar cada entrega. | Sin uso en la corrida automática. Decisión 2. |
| `TDE-INT-idioma` | Español, e inglés para la Premier League. | Choca con CLAUDE.md: todo en español. Decisión 2. |

Erratas que no pasan al método (decisión 9): el PASO 4 pedía «las probabilidades de
ambas vías», suspendidas, y el PASO 6 revisaba pesos «con 8 a 10 casos declarados»,
cuando la disciplina 22 cuenta positivos y no declaraciones (TDE-CAL-umbrales-revision).

## Fusiones (decisión 2)

Cada ficha fundida conserva en `origen` los ids que absorbió, para que las lecciones
viejas encuentren su regla:

- `TDE-T-echada-no-es-bloque-bajo` ← `TDE-TIP-VOC-bloque-estructural`
- `TDE-D8-dos-vias-siempre` ← `TDE-IE-ISE-emision`
- `TDE-D20-sin-probabilidad` ← `TDE-CAL-suspension`
- `TDE-D10-numero-manda` ← `TDE-IE-P-p1a-numero`
- `TDE-D2-anti-hindsight` ← `TDE-CAL-antihindsight`, `TDE-TIP-SOB-no-hindsight`
- `TDE-P0b-ficha-minima` ← `TDE-D41-motor-incompleto`
- `TDE-P0b-trampas-motor` ← `TDE-IE-FICHAMIN-mu-esperado`
- `TDE-P0b-fecha1` ← `TDE-D40-fecha1-dominio`, `TDE-IE-FECHA1-sin-dato`
- `TDE-D13-cond-no-es-pre` ← `TDE-IE-P-p1a-modo-cond`
- `TDE-P1-heredar-efe-dtp` ← `TDE-INT-herencia-efe-dtp`
- `TDE-D12-tendencia-gap` ← `TDE-IE-P-proh-tendencia`, `TDE-IE-P-proh-sobrerendimiento`
- `TDE-D48-bloque-no-probado` ← `TDE-IE-C-precedente`
- `TDE-IE-F-f3` ← `TDE-IE-F-f3-procedencia`
- `TDE-P1a-necesita-ganar` ← `TDE-IE-P-p1a-escala-pre` (la escala, en calculos.md; la baja por necesidad, en la ficha)
- `TDE-IE-P-motor-sin-datos` ← `TDE-D26-p1a-punto-medio` (decisión 12)
- `TDE-IE-P-ventaja-inesperada` ← `TDE-IE-C-ventaja-inesperada-agrav`
- `TDE-IE-C-arquero-nuevo` ← `TDE-D16-arquero-nuevo`
- `TDE-D32-caja-sensibilidad` ← `TDE-IE-FECHA1-caja` (y el cálculo de `TDE-D34-rango-conjunto` y `TDE-IE-CAJA-extremos`, en calculos.md)
- `TDE-P2-fractura-cualitativa` ← `TDE-IE-SAL-mecanismo`
- `TDE-P2-banda-5-7` ← `TDE-IE-MAP-banda57`, `TDE-IE-MAP-escala-advertencia`
- `TDE-IE-VEN-tipo-primero` ← `TDE-P3-mecanismo-antes-ventana`
- `TDE-TIP-FIS` ← `TDE-P3-regla-60-65`, `TDE-IE-VEN-coherencia-fis` (una ficha por tipo)
- `TDE-TIP-FRACTURA` ← `TDE-TIP-SOB-contraste`
- `TDE-D23-anadido` ← `TDE-IE-ADD-no-incluye`, `TDE-IE-ADD-casilla`
- `TDE-D24-rama-abandonada` ← `TDE-TIP-NOECHADA-rama-abandonada`
- `TDE-D16-expulsion-desdoble` ← `TDE-D44d-expulsion`, `TDE-IE-ISE-expulsion-candidato`
- `TDE-D16-plantilla-siexpulsion` ← `TDE-D16-via-propia-con-diez`
- `TDE-D66-ventaja-temprana-tardia` ← `TDE-D66-sileempatan-numero`
- `TDE-D66-referencia-minuto` ← `TDE-D66-lo-que-no-se-hace`
- `TDE-P4-falsador-observable` ← `TDE-IE-SAL-falsador`
- `TDE-D4-posesion-no-control` ← `TDE-DET-trampa-posesion`
- `TDE-D3-echada-no-es-derrota` ← `TDE-TIP-NOECHADA-roto` (decisión 14)
- `TDE-D61-salidas-rama` ← `TDE-D44e-cierre-sirecibe`
- `TDE-D61-via-del-gol` ← `TDE-D24-via-del-gol-ventana`

Las fichas de la disciplina 65 (`TDE-D65-*`) no se fundieron ni se ampliaron: están
fuera de la máquina hasta medirlas (criterio 4 de DECISIONES_FABLE.md).

Entran del inventario de copias, como fichas nuevas con su id: `CW-4-tde-nocalculables`
(de `docs/COWORK.md:1195-1202`), `ENC-R-herencia` y `ENC-R-tipologia` (de
`.claude/skills/corrida-sad/modos/rehacer.md:115-127`).

## Lo que cambió de sentido por una decisión

- **Decisión 7** (`TDE-D33-contradiccion-mueve-numero`): la disciplina 33 admitía
  «publicar los dos números con su origen». Manda la 47: el número se mueve hacia el
  motor o el conflicto queda abierto, y μ_partido no se publica en dos versiones.
- **Decisión 11** (`TDE-P1a-necesita-ganar`): «necesita ganar» baja P1a a 0, como
  dicen la rúbrica y `tde.py` (`puedeBajar`). La lección de FICHA MÍNIMA («la
  necesidad ya está en SOB1») queda como duda en la ficha.
- **Decisión 12** (`TDE-IE-P-motor-sin-datos`): P1a sin μ fiable va sin dato y a la
  caja. Se retiran el «puntuar cualitativo» de INDICE_IE y de PLANTILLA_CASO y el 0,5
  «con motivo» de la disciplina 26: el motivo puede ir en la nota, pero no entra como
  número.
- **Decisión 13** (`TDE-D66-via-empate-dtp`): la copia renglón por renglón se exige
  también en `siIguala` y `siLeEmpatan`, y se escribe «ver `ventajaPorMinuto`» en lugar
  de las cifras. La «nota con las dos columnas» se resuelve así: las dos columnas se
  leen, no se copian.
- **Decisión 14** (`TDE-D3-echada-no-es-derrota`): la clase `roto` llega con el tercer
  gol recibido, que es lo que mide `veredicto.py`. Con el segundo gol y el partido
  abierto, el cierre lo dice en prosa y la clase no cambia.

## Lo que la app mide distinto del texto (decisión 5)

Las fichas dicen lo que la app mide hoy. Cada diferencia va también como pendiente en
`docs/DEUDA.md`, con la medición que la cerraría; ningún umbral se cambia sin backtest
(etapa 3).

| Ficha | El texto decía | La app mide | Medición que la cierra |
|---|---|---|---|
| TDE-D3-echada-no-es-derrota | La echada termina con el segundo gol y el partido abierto. | `roto` con tres goles recibidos. | Recontar los veredictos cerrados con exactamente dos goles recibidos por el foco: si en la mayoría el tramo posterior se contó como prueba de echada sin serlo, el corte baja a 2 (decisión 14). |
| TDE-D50-relevancia-baja | SOB1 = P1a = 0,5 en los dos. | 0,5 o menos en los dos (`relevancia_tde`). | Contar los partes con algún 0 en esos indicadores y ver si la lectura por la rama acertó igual que con 0,5. |
| TDE-IE-P-especial-colapso | COLAPSO por P2 = 1 y «recibir el primer gol con probabilidad alta». | D3 ❌ contra D3 superior del rival. | La decisión 27 deja la regla de la app; medir cuántas veces se desintegró el equipo con la alerta activa. |
| TDE-P5-salida-inline | El IE no lleva color. | El contrato acepta `ieNivel` verde, ámbar o rojo, y `docs/COWORK.md:1205-1212` manda ponerlo. | Ninguna: es un arreglo de contrato y de copia (decisión 36). |
| TDE-P1a-necesita-ganar | La lección de FICHA MÍNIMA: la necesidad vive solo en SOB1. | `puedeBajar`: P1a a 0. | Sobre los partes cerrados donde P1a bajó por necesidad, recalcular el IE sin la baja y ver cuál acierta más la vía del tramo final (decisión 11). |
| TDE-IE-ISE-bandas (calculos.md) | Bandas I a IV del ISE, con su lectura. | Los tramos ordinales del IE. | Ninguna: es de nombre; decidir cuál queda. |
| TDE-CAL-filtro (calculos.md) | Cuatro exclusiones. | Seis condiciones (agrega PRE y cerrado). | Ninguna: el código es el correcto; actualizar la referencia. |
| TDE-DET-nivel-dato (calculos.md) | B = proxies del partido en curso. | B = hay onces previos; no viaja en `tde.bloques[]`. | Ninguna: es de criterio y de contrato. |
| TDE-IE-F-f1 (calculos.md) | Rotados «con nivel titularizable». | Cuenta cambios sin mirar el nivel. | Comparar F1 de la app con F1 a mano sobre una muestra de partes. |
| TDE-IE-ISE-sob1 | La cláusula «P1c = 1» sube SOB1. | La tabla manda (disciplina 18). | Candidato: P1c como modificador de SOB1; medir con los partes de SOB1 = 1 por P1c. |

Reglas que vivían solo en el código y ahora tienen texto (calculos.md): el IE sin S
(divisor 7, `sinS`), el umbral de P1a en 0,30 (`UMBRAL_PROTECTOR`), el aviso
`dosVentanas` (|IE − ISE| < 0,5) y el cambio de DT en siete días.

## Arreglos que no esperan a esta etapa (decisión 36)

Van en un PR aparte, después de medir la línea de base:

- El `comoSeArregla` de `faltan:tde.reasignacion.desenlace` en `parte.py` propone «el
  rival que no administra» como hecho válido para `rescata`; TDE-D65-rival-sigue-atacando
  lo rechaza.
- `docs/COWORK.md:1515` todavía manda la disciplina 35, derogada por la 55.
- `docs/COWORK.md:1524` conserva el «antes del 75» de `siLeEmpatan`.
- `docs/COWORK.md:1519-1555` resume las disciplinas 44, 61, 62, 65 y 66 sin la plantilla
  de `siExpulsion`, sin la pieza y su relevo y sin `ventajaPorFuerza`; le falta además
  «en su plan» y «la amenaza, no la pelota».
- `docs/openapi.yaml:4821` dice que el nivel persiguiendo «no se hereda al TDE»; quedó
  viejo frente a 4787 y a TDE-D63-sob2-desde-dtp.

## Calibración y casos (no se cargan)

- `TDE-CAL-numeros`: vía 1 con n 8, 48,9 % declarado y 12,5 % observado (skill −1,79);
  vía 2 con n 6, 50 % y 83,3 % (skill −0,60, y +0,36 con RETRO). Las dos vías fallan en
  direcciones opuestas, así que no hay corrección global.
- `TDE-CAL-pesos-hipotesis`: los pesos F×3, C×2, P×2 y S×1,5 son una hipótesis
  razonada, no ajustada.
- `TDE-CAL-estados`: conteos del registro, huecos de numeración y advertencias al 09,
  10 y 15/08/2026.
- `TDE-CAL-chequeo-v017`: chequeo sobre nueve ciegos (contaminado por RETRO), letalidad
  subestimada y separación aparente del ISE.
- `TDE-CAL-cierre-columnas`: las columnas de cierre del registro; las vigentes están en
  TDE-PLA-B-cierre.
- `TDE-CAL-cierres`: cierres TDE-005 a 018 y sus lecciones transversales.
- `TDE-CAL-sembrados-cuadrantes`: cuatro sembrados RETRO y once cuadrantes por cubrir.
- `TDE-CAL-v019`: el primer `rama_abandonada` y el «caso vacío» para calibrar.
- `TDE-IE-historial-registro`: por qué P1 se dividió (TDE-006), los recomputos de
  TDE-012 y TDE-015, la tabla de errores de ventana (MAE 1,8, siempre tardía) y el
  primer dato de la vía 2.
- `TDE-PLA-A-banda57`, `TDE-PLA-A-via2` y `TDE-PLA-A-dos-dominantes`: copias en la
  plantilla de reglas que ya están en TDE-P2-banda-5-7, en calculos.md y en
  TDE-P5-salida-inline.
- `TDE-TIP-SOB-interaccion`: copia en TIPOLOGIA de TDE-IE-ISE-interaccion.
- `TDE-INT-colapso-cascada`: COLAPSO EN CASCADA como caso de ECHADA-PSI con fractura
  alta y la banda de goleada del 8 al 15 %, que es una probabilidad suspendida; queda
  TDE-IE-P-especial-colapso.
- `TDE-DET-fuentes`: fuentes de prensa y estadística por liga. Para ligas con datos
  abiertos, buscar PPDA y field tilt antes de los proxies.

## Candidatos (abiertos, no son regla)

El detalle de cada uno y su condición de revisión está en `candidatos.yaml`.

- `TDE-IE-C-gk-falla`: GK-FALLA-ACTIVA, el titular habitual con dos o más errores con gol.
- `TDE-D61-doble-golpe`: el segundo gol a dos o tres minutos del primero.
- `TDE-IE-P-candidatos`: F1 condicionado a F2 y una ventana 90+ endógena.
- `TDE-IE-C-hipotesis-c1`: reescalar C1 con 0,5 para una línea estable sin repliegue ensayado.
- `TDE-IE-ISE-saturacion`: medir la distribución del ISE antes de tocar SOB2.
- `TDE-IE-VEN-s3-habilitante`: S3 como condición que habilita la echada.
- `TDE-IE-ADD-hipotesis`: el añadido producido por el que administra, y la densidad de Liga MX.
- `TDE-IE-S-hueco-organizador`: la salida temprana del armador, sin casillero.
- `TDE-D16-tabla-roja-pendiente`: la tabla de concesión tras roja propia, pendiente de la app.
- `TDE-D65-pendientes-y-candidato`: «cumplido por otra vía» (`porOtraVia`) pendiente de
  la app, el defecto por quién persigue (no aplicado) y la revisión del corte en 7, ya
  hecha y retirada.
- `TDE-INT-huecos-declarados`: OBJETIVO-COBRADO (EFE), MECANISMO-ABIERTO dentro del
  partido (DTP) y la conducta violenta desde el banco, que S1 no cubre.

## Ajuste del 02/01/2027, aprobado por el usuario

Aviso nuevo del recibo, sin cambiar la regla: EMPATE-LE-SIRVE (TDE-D44f-si-iguala). Base: 8 lecciones (`docs/revisiones/estudio_lecciones_2027-01-02`).
