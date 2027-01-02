# sad-analysis · Historial

Versión vigente: **v5.2 (02.01.2027)**, la razón declarada y su historial (SAD-6G-razon, SAD-6G-historial). Rige desde que llega a `main` (la hora va en `simulacion.SUBIDA_VERSION`); la corrida la carga del repo, sin zip. Las anteriores: v5.1 (20.12.2026), la conclusión del parte; v5.0 (15.12.2026), la reorganización en fichas (DEUDA 51).

Este archivo no se carga en los partes. Guarda las versiones, los casos que
fundaron las reglas, las mediciones y lo que se retiró con su motivo. Las notas
completas de cada versión hasta la v4.8 siguen en
`docs/skills/sad-analysis/references/HISTORIAL.md`.

## Versiones

- **v5.2, ajuste del 02.01.2027 (aprobado por el usuario, «Publica y programa»).** SAD-1.6i-riesgo-sigue-hecho: el «sigue» contra riesgo alto no sostiene un «gana» del elegido. SAD-1.6-espina-hecho-nivel-a-favor: el riesgo ya descuenta el nivel. Base: 36 partidos, ganó 12 con 18 previstos (`docs/revisiones/estudio_lecciones_2027-01-02`).
- **v5.2 (02/01/2027).** La razón de la conclusión (`pronostico.razon`, SAD-6G-razon) y el historial de cada ficha (SAD-6G-historial). Usuario, 02/01: «el ensayo debe apoyarse en lo que aprende de los skills». Sale del estudio `docs/revisiones/estudio_ensayos_2027-01-01`: en 8 de 15 aciertos el partido no se dio por la razón del ensayo.
- **v5.1 (20/12/2026).** Entra la conclusión del parte (`pronostico.conclusion`, fichas SAD-6G-*): a dónde ir en claro (gana X con todo o no, X no gana, no ir), sin porcentaje. Usuario, 20/12: «muchas veces el parte al final, como no puede sacar un porcentaje, se acomoda a lo que dice la cuota… la cosa no era indicar un porcentaje, sino que el parte nos diga él gana o él no gana, o no sé por quién apostar, así en claro… una conclusión así fija». El número del 1X2 queda como estaba (sigue al mercado y sirve a la simulación). Se mide por acierto solo desde el 20/12/2026, sin partes de antes («los skills han cambiado mucho y la narrativa a veces pudo haber estado bugueada»), en la tabla de la conclusión y la serie «Plana por la conclusión» de la Simulación.
- **v4.8 (21/11/2026).** Entra el juicio de entrar (`pronostico.entrar`) y el cierre de las otras burbujas en el veredicto.
- **v4.7 (21/11/2026).** El perfil del rival, el margen apretado y la lista de lo medido que no es motivo, desde el caso Bayern 1-1 Köln (1575221).
- **v4.6 (17/11/2026).** DESCONFIAR, el falsador dice qué hace imposible el pronóstico, y las notas de versión salen del cuerpo del skill.
- **v4.5 (10/11/2026).** Contra el riesgo alto hace falta un hecho, cada cláusula del falsador dice qué refuta y el parte deja de buscar valor contra la casa (usuario, 03/11).
- **v4.4 (01/11/2026).** Se suspende la espina `neutra`, el número del favorito queda en el del mercado con la lista de lo que no es dato, y el falsador se escribe sobre la ficha.
- **v4.3 (30/10/2026).** El marcador sale de los goles acotados.
- **v4.2 (28/10/2026).** El delta, la razón que cae y los perfiles DC alineados.
- **v4.1 (25/10/2026).** Cómo sale el número del 1X2, desde 231 partes ciegos con el mercado capturado.
- **v4.0 (21/10/2026).** El skill pasa a ser dueño de la síntesis sobre lo que la app tiene; se suspenden la Ley 5, la Fe Perdida, los canales opuestos y el Poisson v6.
- **Reorganización (15/12/2026, DEUDA 51, etapa 2).** El texto pasa a fichas con id (`reglas.yaml`), principios, método corto (`SKILL.md`) y cálculos (`calculos.md`). No cambia ninguna regla ni ningún número, salvo lo que mandan las decisiones de `docs/revisiones/reorganizacion_skills_2026-12-15/DECISIONES_FABLE.md` que se citan abajo.

## Casos fundadores

- **Real Madrid–Getafe** (`casos_referencia.md`, caso 1): la convergencia de K en techo, doble oportunidad trampa y Tensión del Favorito. Con la Ley 5 suspendida, queda como historia.
- **Newcastle–City, FA Cup (07/03/2026)** (caso 2): con bajas estructurales se esperó el estallido sin el XI que lo había acumulado. Funda SAD-0.5-escenario, SAD-0.5-mismo-xi y SAD-0.5-rotacion-defensiva.
- **Bologna–Verona** (caso de la v3.1): la convergencia se exigió como «muchas K en techo», el patrón de tres subidas no se activó, se eligió «alimentación» sin mirar el gatillo y Verona quedó en 0 % con cuatro factores. Funda SAD-1B-convergencia, SAD-1B-n-subidas, SAD-5-ley3-bidireccional, SAD-4-minimo-underdog y SAD-1B-recibido-posterior.

## Mediciones que justifican reglas (no son reglas)

- **SAD-1.6-medido-c3.** Cohorte c3: la espina positiva y la negativa acertaron el 57 %, la cero el 19 %, la tarjeta fuerte el 58 % y la débil el 40 %.
- **SAD-1.7a-medido.** Con riesgo alto o muy alto, apostar a que la racha sigue acertó el 49 % (169 lados) y al corte el 53 % (244).
- **SAD-1.6g-corte-sin-hecho** (decisión 32). «Leer el corte en el extremo sin hecho tampoco funcionó»: Medellín 1549728 fue a cero y siguió a cuatro, y Querétaro 1551021 siguió. Es la medición que justifica SAD-1.6g-extremo-sin-hecho, pero se leía como una regla contraria; sus dos casos quedan como contraejemplo de esa ficha.
- **SAD-H-mediciones-sin-regla.** La distancia a la casa y el marcador contra el elegido (mediciones h e i del 11/11) son observaciones, no reglas, y no entran al cuerpo del skill.
- **El empate de 6-B** (decisión 29). La regla del empate se fundó en 231 partes ciegos con el mercado capturado antes del depósito; la medición se conserva aquí aunque la regla se retiró.

## Decisiones del usuario que viven solo aquí

- **SAD-H-no-sigue-3mas (17/11/2026).** «Con tres o más partidos la espina puede leer "sigue" con la tarjeta» no entra: aflojaba SAD-1.6i-riesgo-sigue-hecho. La ficha lo dice en su `aplica_cuando` y su contraejemplo.
- **SAD-H-carga-guardia.** El cumplimiento de «no cargar con riesgo alto» lo vigila la alerta 1X2-CARGA-CONTRA-RIESGO de la app, que ahora nombra la ficha SAD-1.7a-cargar.

## Reglas retiradas

| Id | Qué decía | Motivo | Decisión |
|---|---|---|---|
| SAD-1.6-neutra | La espina «neutra» como lectura válida. | Suspendida en la v4.4: acertó 0 de 17 y no puede acertar, porque la K siempre se mueve. El `docs/openapi.yaml` (LecturaSadParte.espina) todavía la describe. | 2 |
| SAD-L5-tension | La Tensión del Favorito y su motor (ICF, Random Forest, tensión acumulada, convergencia crítica). | Suspendida en la v4.0: sin motor en la app, ICF con r = 0,10 y el backtest del 19/10/2026 (63.475 partidos) no encontró culebra. | 2 |
| SAD-C1-convergencia-tension | La lección del caso Real Madrid–Getafe sobre la convergencia con la Tensión. | Depende de la Ley 5 suspendida. | 2 |
| SAD-FP-fe-perdida | El péndulo de la hinchada y sus flags. | Suspendida en la v4.0: sin motor; dos partes la invocaron sin dato. La presión va como contexto con fuente (SAD-6D-contexto). | 2 |
| SAD-L8-canales | La Ley 8 de canales opuestos. | Suspendida en la v4.0: sin dato de audiencia y sin usos. | 2 |
| SAD-L7-poisson-v6 | El predictor Poisson v6 y sus umbrales de over y BTTS. | Suspendido en la v4.0: no existe en la app y se improvisó con μ en 78 partes, un error de unidad. Lo reemplazan `unXDos` y los goles acotados. | 2 |
| SAD-IN-csv | Las entradas por CSV y screenshot. | La corrida lee la API (SAD-M-insumos). | 2 |
| SAD-AUD-audit-protocol | Correr `scripts/audit_protocol.py`. | Revisaba el formato viejo; lo reemplaza el recibo del parte. | 2 |
| SAD-R-mercado-delta-manda | La tabla del mercado de `ley_regresion_nivel.md`: el delta de apertura a cierre «prevalece» sobre el nivel, el escalón y el goteo, la casa afilada. | Habla en clave de valor y contradice SAD-6A-delta-ya-esta: el mercado que se publica es el de cierre. | 28 |
| SAD-R-value-reset | «El value no cura el reset»: con señal de regresión, una cuota atractiva no justifica ir en contra. | Está formulada en clave de valor, y el parte no busca valor. | 28 |
| SAD-6B-empate-mercado | El empate arranca en el del mercado sin margen y se aparta más de 2 puntos solo con un hecho de este partido. | Con `pronostico.lecturas`, el empate es 100 menos las dos lecturas y lo calcula el backend; dos reglas para el mismo número sobraban. | 29 |
| SAD-R-corte-contexto | Truncar la ventana de 20 en un cambio de categoría, un desmantelamiento o un cambio de sede, o publicar los dos niveles. | Truncar la ventana toca la fórmula del nivel, que es sagrada. Lo que hace falta ver ya lo muestran `ventanaNivel` y `fiabilidadMu` (SAD-R-composicion-ventana). | 33 |
| SAD-6B-reapertura | Cuándo se reabre la subida sobre el mercado (un tramo con n ≥ 30 y el intervalo del win rate entero sobre lo que pide la cuota). | Es una regla del método de apuesta, no del parte: vive en `docs/METODO_APUESTA.md` y se cita por este id. | Hallazgo fuera de las 36 |
| CW-4-pron-vs-motor | Con μ de fiabilidad baja y el favorito más de 8 puntos sobre el motor, acercarlo al motor o decir qué dato lo sostiene. | Contradice la decisión 30 y SAD-6B-nodato-motor-bajo: con mercado manda el número de 6-B, y un motor más bajo no es dato para bajar al favorito. El aviso `pronosticoVsMotor` del recibo sigue existiendo y queda como diferencia (abajo). | 30 |

## Cambios de texto que mandan las decisiones

- **Decisión 4.** Las cuatro listas cerradas (hechos de la espina, lo que no es hecho, lo medido que no es motivo y lo que no es dato) van como una ficha por elemento.
- **Decisión 30.** SAD-AUD1-no-victoria y SAD-4-minimo-underdog dejan de ser pisos del 1X2 cuando hay mercado: siguen como severidad declarada y como obligación sobre la matriz, y los porcentajes rigen solo sin mercado, también en el ciego antes del sello. SAD-4-proporcional pasa a la matriz. SAD-5-margen-030 deja que con mercado mande SAD-6B-favorito-mercado y conserva sus dos prohibiciones.
- **Decisión 31.** Las listas de 1.6 (g) e (i) no se unifican: SAD-1.6-espina-hecho-rotacion-descanso lleva solo el ámbito del riesgo. Se funden las gemelas «se rehace con el once oficial»: SAD-1.6i-once-oficial entra en SAD-1.6g-once-oficial.
- **Decisión 33.** Entran como fichas las reglas que vivían solo en `casos_referencia.md` y `ley_regresion_nivel.md`.
- **Decisión 34.** La Auditoría 2 (SAD-M-aud2) sigue en el método hasta que exista el expediente de la etapa 3.
- **Hallazgo fuera de las 36.** SAD-6B-dc-no-restan y SAD-6B-nodato-bajas-publicadas se reescriben sin justificar la regla por lo que la casa ya sabe; la primera conserva su medición como acierto (n 195: la visita no ganó el 80 %). SAD-6B-descarte pierde la instrucción vencida («hasta que la app tenga el campo…»), porque `pronostico.descarte` ya existe. Por la misma razón se reescribieron SAD-0.5-bajas-zona, SAD-6A-descuento-dato y SAD-6A-perfil-dc-motor.
- **CLAUDE.md, «apostamos por acierto».** SAD-L5-combinada pierde la frase «paga el margen de la casa k veces», que hablaba en clave de valor; queda la probabilidad baja de la combinada y la prohibición de «el siguiente favorito va a caer».
- **Decisión 29.** SAD-6B-probabilidades pasa a `pronostico.lecturas`, y CW-3b-dos-lecturas entra como ficha del ciego.
- **Exclusivas de COWORK y de los encargos.** Entran como fichas CW-3b-leer-sin-cuota, CW-3b-dos-lecturas (con CW-9-ciego fundida), CW-3b-espejo, CW-3b-no-acercar, CW-4-vsmercado, CW-5-matriz-cuadra, CW-5-ensayo, CW-VAL-escenario y CW-VAL-cortes (con ENC-V-cortes fundida). CW-3b-prioridad se funde en el principio SAD-P-numero-mercado.

## Diferencias entre el texto y la app (decisión 5, para `docs/DEUDA.md`)

Cada ficha dice lo que la app mide hoy. Estas diferencias van como pendiente a
`docs/DEUDA.md`, con la medición o el desarrollo que las cerraría:

- `pronosticoVsMotor` (recibo) pide acercar al motor un favorito que queda más de 8 puntos sobre él con μ poco fiable, contra la decisión 30. Se cierra alineando el aviso en la etapa 3.
- DIV-MOTOR-MERCADO (SAD-6A-div-motor-mercado) y DC-TRAMPA (SAD-2-dc-trampa) son umbrales sobre la cuota que ningún código calcula.
- RIVAL-RESISTE (SAD-6A-perfil-dc-motor) y HANDICAP-APRETADO (SAD-3.5-margen-apretado) están pedidas desde la v4.7 y no existen.
- El `comoSeArregla` de ESPINA-SIGUE-EN-EXTREMO repite la versión vieja («cero o al corte»); lo corrige el PR de la decisión 36.
- `docs/openapi.yaml` (LecturaSadParte.espina) todavía describe la espina `neutra`.
- `pronostico.descarte` no tiene chequeo en el recibo, y es la regla con 13 lecciones mal aplicadas de 14.

## Referencias suspendidas

Se distribuían con el skill y ya no se copian. Las tres quedan en `docs/skills/sad-analysis/references/` como historia.

- **Poisson v6** (`ley_marcador.md`): el predictor de goles del sistema anterior, con sus umbrales de over y BTTS; retirado en la v4.0 porque la app no lo tiene.
- **Fe Perdida** (`ley_fe_perdida.md`): el péndulo de la hinchada con sus flags de presión y de gol; retirada en la v4.0 por falta de motor.
- **Tensión del Favorito** (`motor_tension_favorito.md`): el ICF, la tensión acumulada y la «culebra» con Random Forest; retirada en la v4.0 tras el backtest de 63.475 partidos.
