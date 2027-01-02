# Historial · `diagnostico-tactico`

Versión vigente: **v2.0 (15.12.2026)**, la reorganización en fichas (DEUDA 51). Entró a producción con el push a `main` del 14/12/2026 a las 22:17 de Lima; la corrida la carga del repo, sin zip.

Este archivo no se carga para analizar un partido. Guarda las versiones del skill, los casos que fundaron cada regla, lo que se retiró con su motivo y cómo se pasó del texto largo a las fichas. Se lee al revisar el skill o al clasificar una lección.

## La reorganización en fichas (DEUDA 51, etapa 2, 15/12/2026)

El DTP v1.10 vivía en `docs/skills/diagnostico-tactico/SKILL.md` (88 mil caracteres) y en `references/HISTORIAL.md` (36 mil). La etapa 1 lo inventarió en 165 entradas (`docs/revisiones/reorganizacion_skills_2026-12-15/inventario/inventario_dtp.json`), y la etapa 2 lo pasó a esta carpeta con las decisiones de `DECISIONES_FABLE.md`. Ninguna regla ni ningún número cambió de sentido, salvo lo que mandan las decisiones citadas abajo. Este origen del skill, con su frontmatter, su versión y su nacimiento como «Bloque H» del EFE, queda registrado como `DTP-ORIGEN`.

### Decisiones aplicadas

- **Decisión 2, retiradas y fusiones.** Se retira `DTP-POS-arriba-condicion`: el texto de la v1.8 decía que «arriba» se escribía aparte solo cuando el foco no era favorito o podía ponerse arriba temprano, y la v1.9 lo borró por decisión del usuario, porque «arriba» va siempre aparte. Las seis reglas que crecieron por capas quedan fundidas, y cada ficha conserva en `origen` los ids de sus capas:
  - `DTP-M3-rearme` conserva `DTP-M3-rearme-v1.6` (en el 65-80', un cambio obligado que rearma la defensa), `DTP-M3-rearme-v1.7` (en cualquier tramo, con la roja de un defensor y la pelota parada inmediata), `DTP-M3-rearme-v1.8` (quién queda atrás en todas las ramas y el costo del carril) y `DTP-M3-rearme-v1.10` (el doble pivote o el contenedor cuentan como la línea).
  - `DTP-M1-sistema-del-grid` conserva `DTP-M1-sistema-del-grid-v1.6` (el último once oficial con su grid y dos excepciones), `DTP-M1-sistema-del-grid-v1.7` (manda el once oficial de este partido si ya está) y `DTP-M1-sistema-del-grid-v1.8` (con el once a la vista, el sistema se copia de la ficha y la coordenada citada tiene que existir), y además la copia `ENC-R-sistema-grid` del encargo de rehacer.
  - `DTP-M1-via-expulsion` conserva `DTP-M1-via-expulsion-v1.6` (el reasignado que persigue al velocista), `DTP-M1-via-expulsion-v1.7` (las amarillas de toda pieza del seguro) y `DTP-M1-via-expulsion-v1.8` (los dos lados, toda la línea y la vuelta de suspensión).
  - El banco, `DTP-M2-viasGol-renglon9`, conserva las capas de las líneas obligatorias de `viasGol`: `DTP-M2-viasGol-capa-v1.4`, `DTP-M2-viasGol-capa-v1.5` y `DTP-M2-viasGol-capa-v1.8`. El resto de esas capas quedó repartido por renglón.
  - Los penales quedan en dos fichas, `DTP-M2-viasGol-renglon10-fuente` y `DTP-M2-viasGol-renglon10-lista`, cada una con sus capas de la v1.5 a la v1.9 fundidas.
  - La media distancia queda en `DTP-M2-viasGol-renglon7` (capas v1.6, v1.7 y v1.8), y la posesión en las fichas `DTP-POS-*`. El caso fundador de la posesión condicional, `DTP-POS-origen` (CD Moquegua, F7 del Clausura 2026, modelado cediendo el 77 % y terminó con más pases que el visitante), queda en el `origen` de `DTP-POS-nunca-suelto`.
  - Además se funde `DTP-M5-referencia-volumen` en `DTP-POS-referencia`, porque la referencia de volumen del M5 era la misma regla que la de posesión aplicada al xG.
- **Decisión 5, cuando el texto y la app miden distinto.** Cada ficha dice lo que la app mide hoy y anota la diferencia en su `chequeo`. Las diferencias son cinco, y cada una tiene que anotarse también en `docs/DEUDA.md` con la medición que la cerraría (pendiente del orquestador, porque la etapa 2 no escribe fuera de esta carpeta):
  1. `DTP-M2-viasGol-renglon9`: VIAS-SIN-BANCO solo mira las vías del foco; el lado rival no se comprueba.
  2. `DTP-M2-viasGol-renglon10-lista`: el recibo acepta «sin ejecutor» cuando la base no trae penales (incidencia 802), y la ficha dice «nunca vacía» (decisión 15).
  3. `DTP-M1-sistema-del-grid`: M1-VS-ULTIMO-ONCE ya mira el once de hoy, pero solo para callarse; el aviso contra el once oficial y la coordenada inexistente no existen.
  4. `DTP-CHK-p6-tipo`: `clasificar_bloque` no distingue `cero_cero`; con la 6 en «sí» y `casoP6` lleno, da estructural probado.
  5. `DTP-M5-rehacer-tardio`: el skill y la alerta cortan el momento tardío en 15 minutos, y el encargo del veredicto toma 5 minutos como piso desde el 31/10.
- **Decisión 15, penales sin base.** Rige «nunca vacía», con el lanzador de pelota parada declarado sin fuente (lo último que se decidió, en la v1.7 y la v1.8). Se retira la frase de la v1.5 «solo queda vacío si el equipo no tiró ningún penal en el año, dicho así». El recibo se alinea en la etapa 3 y deja de aceptar «sin ejecutor».
- **Decisión 16, «degradar las K» del MECANISMO-ABIERTO.** Se retira de `DTP-MEC-efecto` la orden de degradar las K defensivas del equipo para el partido siguiente, y de `DTP-MEC-sin-mecanica` la aclaración «sin degradar K». El DTP no usa K (`DTP-P-capas`) y ninguna capa del sistema aplicaba esa orden. El mecanismo sigue entrando al M2 del próximo rival como vía declarada.
- **Decisión 17, la rama «arriba» del veredicto.** `DTP-M2-veredicto-ramas` pide tres veredictos, igualado, arriba y persiguiendo, como la posesión. Hasta que exista `m2.veredictoRamas.arriba` (etapa 3), el de «arriba» va en prosa dentro de la razón de `igualadoOArriba`.
- **Decisión 18, `viasGol` por renglón.** Queda como `campo_nuevo` de `DTP-M2-viasGol-forma` para la etapa 3. Hasta entonces, las fichas de renglón siguen en `recibo_posible` o `criterio`.
- **Decisión 19, `sinCarriles`.** La regla que solo vivía en `docs/COWORK.md` (l. 1425-1428, inventariada como `CW-5-dtp-sin-carriles`) sube a la ficha `DTP-M2-sin-carriles`.
- **Decisión 20, los candidatos.** Pasan a `candidatos.yaml`, que se carga en el veredicto y no en los partes. Son `DTP-CAND-seguro-sin`, `DTP-CAND-penales-segundo`, `DTP-CAND-p6-arquero`, `DTP-CAND-penales-serie`, `DTP-CAND-mecanismo-baja-veredicto`, `DTP-CAND-ventaja-amplia`, `DTP-CAND-p1p2-izquierda` y `DTP-CAND-condicion-sostenida`. La regla del bloque de candidatos queda como ficha `DTP-CAND-bloque`.
- **Decisión 36, las copias viejas.** El PR aparte que corrige textos de ayuda y copias tiene que tocar, del lado del DTP, estas copias, después de registrar la línea de base de la etapa 2:
  - `docs/COWORK.md:1448-1451`, que sigue con «cuatro líneas obligatorias» de la v1.4, cuando el skill tiene once renglones;
  - la pregunta 6 de `docs/COWORK.md`, formulada como «¿sostuvo un resultado estando empatado o abajo…?», distinta de `DTP-CHK-tabla`;
  - la cita del TDE (l. 474) a un campo `bancoOfensivo` del DTP que el parte no tiene;
  - el `comoSeArregla` de `avisos_carril`, que todavía cita «DTP v1.4-1.5» y «DTP v1.5».

### Entradas del encargo de rehacer que pasan a fichas

Del inventario de copias entran como fichas las tres exclusivas del DTP: `ENC-R-banco-hoja`, `ENC-R-nombre` y `ENC-R-cierre-intacto`, todas de `.claude/skills/corrida-sad/modos/rehacer.md`. La copia `ENC-R-m1m2` (rehacer también el bloque del rival, incidencia 525) queda en el `origen` y en el `aplica_cuando` de `DTP-M2-rehacer`.

### Lo que queda dudoso o pendiente de decisión

- **Salida A, registro manual e idioma.** La pregunta 4 de la etapa 1 (retirar el dashboard JSX en `/mnt/user-data/outputs`, el registro manual de la cadena y el inglés para la Premier) no está entre las 36 decisiones. Quedan como método en `SKILL.md` (`DTP-SAL-dashboard`, `DTP-REG-registro`, `DTP-INT-idioma`), restringidos a lo que ya decía el texto: en la app la cadena la lleva `cadena_dtp`, y como el usuario escribe en español, la entrega va en español.
- **`DTP-FLUJO-consultas`** nombra `fetch_sports_data`, una herramienta de la app de Claude que puede no existir en la corrida de Claude Code.
- **`DTP-M2-condicion-contrario` contra `DTP-CAND-condicion-sostenida`.** Manda la ficha (la línea menos favorable) mientras el candidato no suba.
- **`DTP-M4-via-derivada`.** El skill no fija la vía de cada familia de categorías más allá de la pelota parada y la transición, y la familia «penal» no tiene vía en el enum.
- **`DTP-HIST-minutos-seguro`.** La nota de la v1.1 dice que la regla de minutos compartidos «alimenta el seguro tras la pérdida», pero el cuerpo del skill nunca lo dijo. Queda como nota y no como regla: no se sabe si la pareja nueva baja el seguro.
- **`DTP-HIST-corte-rehacer`.** El historial lista «el corte de ausentes de DTP-REHACER» entre los números que no se mueven; el skill no lo enuncia y vive en el código.
- **`DTP-CHK-origen-p6`.** Los casos que fundaron la pregunta 6 y la trampa del dibujo son CD Moquegua (cinco de cinco del lado estructural, y concedió tres) y Hull City (falso positivo del dibujo). Su corolario, que un precedente sin presión no vale y que nombrar el partido que sí la tuvo convierte la clase en evidencia, ya está en la fila 6 de `DTP-CHK-tabla`.
- **`DTP-MEC-origen`.** El MECANISMO-ABIERTO se trasladó desde el EFE en la v1.1. Su caso de referencia es el Manchester United en el MKM Stadium (F1 2026-27): un gol al 17' por un rechace de córner no atacado y otro al 38' por una marca perdida al segundo palo en un tiro libre, con veintiún minutos sin ajuste del marcaje y la misma línea de fondo para la fecha siguiente.

## Versiones del skill (resumen del historial viejo)

El historial viejo (`docs/skills/diagnostico-tactico/references/HISTORIAL.md`) queda en su lugar, entero; esto es su resumen. Cada revisión salió del dossier de lecciones de la app, contó solo las lecciones `ciega` y `PRE` como acreditables y dejó que la copa nacional enseñara sin acreditar.

**v1.10, 24/11/2026.** Salió de 537 lecciones de 137 partidos (17 al 23/11), de las que 488 eran acreditables: 275 sostuvieron, 128 fueron mal aplicadas y 70 marcaron una regla que falló. La v1.9 se sostuvo y ningún número se movió. Entraron cuatro cosas: el veredicto apoyado en el nivel, la contra o la transición dice cuánto concede mientras espera, con cualquier etiqueta (Vasco–Internacional, Progreso–Torque, IdV–Macará); en el renglón 6, figurar en otro renglón no saca a nadie de este (Juventus–Venezia, NEC–PSV, Querétaro–Necaxa, LDU–Aucas, Israel–Austria, Polonia–Suecia); la pregunta 5 se responde con el DT de hoy y la obligación de tabla no es evidencia (Vitória–Bragantino, Cercle–Westerlo, Liverpool M.–Wanderers); y el rearme del doble pivote o del contenedor pasó de candidato a regla (Liverpool M.–Wanderers, Chelsea–Leeds, Marseille–Le Mans; en contra, Grêmio–Bahía). Quedaron a medición la banda de «parejo» del M5 (50 `regla_fallo` de 119 lecciones) y la vida útil del improvisado como techo.

**v1.9, 17/11/2026.** Salió de 347 lecciones de 81 partidos (10 al 16/11), casi todas de selecciones, con 288 acreditables. «Arriba» pasó a escribirse siempre aparte y el perfil del rival dice de dónde sale (12 mal aplicadas en 11 partidos). Pasaron de candidato a regla el reconvertido que también ataca (Leones del Norte, Telstar–Utrecht, Países Bajos–Grecia, Suecia–Bosnia) y la presión alta con su vuelta (Utrecht–NEC, Bodø–Lille, España–Inglaterra). La pelota parada pasó a leer su materia en el cruce y por rama (Letonia–Armenia, Luxemburgo–Estonia, Nacional–Albion, Llaneros–Chicó), y con la base corta de penales el 9 titular entra en la lista (Cali–Tolima, Bulgaria–Islandia, Italia–Francia). Se armó la lista de salida de `viasGol` y se aplicó el núcleo: las notas viejas pasaron al historial, y subieron al cuerpo el once probable como nivel C y la vía del arquero con dos o más errores con gol en el torneo en curso.

**v1.8, 10/11/2026.** Salió de 1150 lecciones de 265 partidos (1 al 9/11). El M5 pasó a juzgar el veredicto contra lo concedido, sin que viaje la referencia de volumen y con los penales al lado del xG (Groningen, Sunderland–Chelsea, Paderborn–Frankfurt, Sevilla–Alavés). El M2 empezó a citar las vías por renglón, a escribir el contrario de una condición y a no leer la cesión de la pelota como señal (Slavia, Libertad–Guayaquil City). Entraron la pelota parada condicional del que cede, la media distancia de los dos lados con todos sus rematadores, el banco y los penales desde la hoja, el grid copiado de la ficha, el rehacer de todo lo que nombra piezas, la vía de expulsión de los dos lados, quién queda atrás después de los cambios, la corrección y la reserva del MECANISMO-ABIERTO, el mismatch contra un reconvertido como vía a verificar, la vía persiguiendo que sobrevive a los cambios, la lista cerrada de categorías del gol con el protocolo de fuentes, y la herencia del seguro persiguiendo al TDE (incidencia 1056).

**v1.7, 01/11/2026.** Salió de 660 lecciones de 160 partidos (26/10 al 1/11). La razón de cada rama empezó a nombrar su vía entera, una rama sin vía contra el bloque pasó a DESFAVORABLE, y aparecieron la línea con uno menos, la rama jugada con diferencia numérica y los dos FAVORABLE en espejo (Göztepe, GO Ahead, Melgar, Cuenca, Gladbach–Paderborn). En el M5 entraron el volumen contado donde se remata, el «sin stats» y la conversión a favor que no confirma (Kocaelispor, Milan–Inter). El banco ofensivo pasó a ir en todas las ramas, entero y por rol: era la regla más incumplida, con 26 fallos y parciales (Cambuur, Juárez, Talleres). El ejecutor de penales pasó a ser una lista de dos condicionada a quién esté en cancha (Once Caldas, Aston Villa). También entraron la línea del caso de la 6 contra el once, la 6 que mide sostener y no aguantar el arranque, el rearme en cualquier tramo, la referencia de posesión del mismo perfil, el grid del once de hoy, el último once de otra competición que no fija la referencia, la materia de la pelota parada y el conteo de la frecuencia del MECANISMO-ABIERTO.

**v1.6, 26/10/2026.** Salió de 123 lecciones de 30 partidos del 25/10. Entraron el veredicto en dos ramas (Barcelona–Real Madrid, Toulouse–Troyes), el área desde el lado débil y la segunda línea (Nacional–Liverpool, Pumas–Tigres), el M1 desde el último once oficial con su grid y dos excepciones, el ejecutor de penales desde la base, la pregunta 6 con sede y competición, la pregunta 1 como medida del modelo, el repliegue anunciado como plan y el M5 que separa volumen de conversión. Doce «DTP-REHACER sonó y no se rehízo» no eran del skill y se resolvieron en la app con el `momento` de la alerta.

**v1.5, 25/10/2026.** Salió de 183 fallos y parciales de 48 partidos (21 al 24/10). Entraron el error en la salida bajo presión como quinta línea obligatoria, el ejecutor de penales en las dos direcciones, la pelota parada por zona, el banco de los dos lados y por rol, el caso de la 6 completo (con uno más no prueba, el 0-0 solo si el empate servía, el bloque o el arquero, la línea y el caso más reciente), las ramas del estado de marcador, el MECANISMO con mecánica como vía declarada y el de transición condicional al régimen, los dos carriles de cada equipo con ida y vuelta, y el `xiReferencia` obligatorio con las piezas del M2.

**v1.4, 21/10/2026.** Salió de 57 casos ciegos de la cohorte `c3-2026-09-23` y 503 lecciones acreditables; la capa acertaba más de lo que decían sus fallos. Entraron el MECANISMO-ABIERTO «sin mecánica», el mecanismo nombrado por la zona o el rol, el duelo por carril en las dos direcciones, las cuatro líneas obligatorias de vías de gol, las preguntas 6 y 4 más precisas con el caso de la 6 escrito en el cierre, y las dos capas del M2 cuando el once es nivel C.

**v1.3, 13/09/2026.** Nació del caso Alianza Lima 1-2 Universitario (F9 del Clausura de Perú). Entraron la vía de gol por error del arquero, con el umbral de dos o más intervenciones fallidas con gol en el torneo en curso, y el once probable como nivel de dato C aunque converjan cuatro fuentes, porque la convergencia entre redacciones es copia.

**v1.2, 30/08/2026.** Nació del caso CD Moquegua 1-4 Alianza Atlético (F7 del Clausura de Perú). Entraron la sexta pregunta del checklist, con la clase «no probado», y la regla de posesión condicional.

**v1.1, 22/08/2026.** Nació del caso Hull City 2-0 Manchester United. Entraron el checklist de clasificación del bloque, el MECANISMO-ABIERTO trasladado desde el EFE y la regla de minutos compartidos, que bajó del bloque F del EFE.

### Lo que cada versión dejó fuera, sin mover un número

Ninguna revisión movió la vida útil, el 80 % de intérpretes, los dos errores del arquero, los dos goles en 15 minutos ni el corte de ausentes de DTP-REHACER. Tampoco se fijaron la banda de «parejo», un valor de xG por penal, la ventana de minutos del rearme ni la magnitud de la posesión. La herencia del seguro persiguiendo al TDE quedó para una decisión aparte del usuario y entró en la v1.8. `rolesVsGrid` sigue en sombra (incidencia 646).

### El texto de la v1.8 que reemplazó la v1.9

El historial viejo guarda literal ese texto: el candidato del reconvertido, la frase del umbral del arquero, tres frases del banco «pendiente de la app», la enumeración del rehacer, los candidatos del checklist y del MECANISMO-ABIERTO, y la condición de la posesión «arriba» que hoy es `DTP-POS-arriba-condicion`.

## Ajuste del 02/01/2027, aprobado por el usuario

DTP-M6-rotacion: el partido de copa nacional cuenta como rotación posible con cualquier calendario. Base: 9 partidos de copa (`docs/revisiones/estudio_lecciones_2027-01-02`).
