# Copias de las reglas fuera de los skills y chequeos del recibo

Fuentes: `docs/COWORK.md` desde la línea 746 hasta el final (el prompt del analista, 746-1818, y los anexos y prompts cortos, 1819-2206), los seis archivos de la corrida (`SKILL.md`, `modos/partes.md`, `veredictos.md`, `encargo-partes.md`, `encargo-veredicto.md` y `rehacer.md`) y los códigos de `backend/analisis/parte.py`. Hay 196 entradas en `inventario_copias.json` y 73 en `inventario_recibo.json`. Los caracteres se contaron por rango de líneas, y unas diez líneas compartidas entre dos entradas suman unos 1.100 de más.

## 1. Caracteres por tipo

| Fuente | copia | exclusiva | contrato | operación | total |
|---|---:|---:|---:|---:|---:|
| Prompt del analista (746-1818) | 35.176 | 8.762 | 15.379 | 9.707 | 69.024 |
| Anexos y prompts cortos (1819-2206) | 3.077 | 4.058 | 1.289 | 12.831 | 21.255 |
| Encargos y modos de la corrida | 9.980 | 11.111 | 403 | 26.937 | 48.431 |
| **Total** | **48.233** | **23.931** | **17.071** | **49.475** | **138.710** |

Por entradas hay 92 copias, 42 exclusivas, 18 de contrato y 44 de operación. La mitad del prompt del analista (51 %) repite reglas de los skills, y otro 22 % es contrato.

## 2. Las reglas exclusivas (42 entradas)

Son reglas de análisis que hoy no están en ningún skill.

**SAD: el ciego y el 1X2**
- CW-3b-prioridad: el 1X2 busca acertar, no sacarle margen a la casa.
- CW-3b-leer-sin-cuota: antes del sello no se buscan cuotas ni pronósticos de casas en la prensa.
- CW-3b-dos-lecturas: dos lecturas; el empate sale de la intersección; si se cruzan, decide el motor; se sella una sola vez.
- CW-3b-espejo: el espejo es una guía, y el porqué dice si movió el número.
- CW-3b-no-acercar: el ciego no se acerca a la casa; si el pronóstico publicado se aparta, se dice qué lo movió. CW-9-ciego lo repite.
- CW-4-vsmercado: la ventaja sobre el mercado no se escribe, y quedarse en el mercado no es «valor».
- CW-4-pron-vs-motor: con μ poco fiable, más de 8 puntos sobre el motor se acercan o se justifican.
- CW-5-matriz-cuadra: la matriz cuadra con el 1X2 a ±5 puntos; las filas vacías no se inventan.
- CW-5-ensayo: el ensayo lleva un párrafo de las burbujas y cierra con la probabilidad del marcador y del ganador.
- CW-VAL-escenario y CW-VAL-cortes: el cierre de la matriz y de las otras burbujas.
- ENC-V-cortes: sin un hecho, el corte es «varianza».

**EFE: DT, identidad y fuentes**
- CW-4-dt-red-manda: manda la prensa de la semana, no la base.
- CW-4-dt-base-fiable: con `desdeConfirmar`, la fecha no puntúa; sin fuente, `desde` va vacío.
- CW-4-dt-sin-establecer: el bloque A queda fuera y el parte entra en cuarentena.
- CW-4-f1-una-fila: un jugador, una fila; `posibleMismoQue`; `jueganEnOtroEquipo`.
- ENC-P-bajas-viejas: las bajas de la base pueden ser viejas; manda el parte médico.
- ENC-V-empate-tecnico: no se escribe una lección por un empate técnico «cumplido».
- ENC-V-banco-dt: el DT equivocado no se tapa.
- CW-9-fuentes-peru: las fuentes peruanas. ¿Sigue vigente?

**TDE**
- CW-4-tde-nocalculables: manda la definición que viaja en `porque`.
- ENC-R-herencia: al rehacer se mueve el TDE y nunca el DTP.
- ENC-R-tipologia: con TIPOLOGIA-VS-INDICES, la tipología se re-juzga con el skill.

**DTP**
- ENC-R-banco-hoja: un lado sin hoja escribe su banco como «probable».
- ENC-R-nombre: cambiar el nombre no es reescribir.
- ENC-R-cierre-intacto: el cierre no entra en el reemplazo de nombres.

**Corrida, sin skill dueño**
- CW-5-antecedentes: citar, corregir, aplicar la lección abierta y no citar los partes en cuarentena.
- CW-5-matriz-fantasmas: el «checklist de 9 puntos» y la «Ficha de Mecanismo» no existen.
- CW-PC-no-recortar: lo que no se recorta con el pitazo encima.
- CW-VAL-seleccion, CW-VAL-mancha, CW-VAL-modo y CW-VAL-leccion: la disciplina del veredicto.
- ENC-V-por-skill: una confirmación también es lección.
- ENC-V-no-hacia-atras: una regla no se cobra hacia atrás.
- ENC-V-prensa: el reporte de prensa del veredicto.
- ENC-P-alertas-existentes: no se inventan códigos de alerta.
- ENC-P-estilo y ENC-P-especialista: cómo se escribe y la voz del especialista.
- ENC-R-todo-once y ENC-R-listar: todo lo que nombra al once viejo se reescribe; reemplazar no es pegar un nombre encima.

Las del veredicto (`CW-VAL-*`, `ENC-V-*`) no tienen skill dueño. Piden una ficha de «cierre de caso» común o un skill de veredicto, porque DEUDA 51 hace que el veredicto lea fichas.

## 3. Copias que contradicen al skill o al propio prompt

1. **El riesgo bajo** (CW-4-reventon-bajo y el ejemplo de CW-4-reventon-linea). El prompt dice «sin señal de reventón; seis de cada diez revientan». sad-analysis 1.7 (h), de la v4.7, dice que la racha suele seguir, que esa frase no se escribe y que revienta una de cada tres.
2. **La espina en el extremo** (CW-4-cerca-extremo). El prompt dice que va «cero» o al corte. sad 1.6 (g), de la v4.4, dice que no va a cero por prudencia, sino con la tarjeta o al otro signo. El `comoSeArregla` del recibo (`parte.py`:4396) repite la versión vieja.
3. **COLAPSO EN CASCADA** (ENC-P-colapso, CW-4-alertas y CW-4-no-escribas). Una parte dice que la calcula la app con `d3` y no se escribe. Otra la pone entre las alertas que se declaran. El encargo, además, le agrega una condición («si el rival con D3 superior va a seguir atacando») que no está en la rúbrica v1.6.
4. **`ieNivel`** (CW-4-tde-indicadores frente a CW-6-cinco-ramas). Un pasaje dice que el analista pone el nivel. Otro, que el IE no lleva color y el nivel puede ir vacío. El TDE dice que no lleva semáforo, y el ejemplo del punto 7 manda `ieNivel`.
5. **«Administra»** (CW-6-administra). Al prompt le falta la v0.1.26 del TDE: para los demás equipos la rama va «en su plan», y «sigue atacando» describe la amenaza, no la pelota.
6. **La F1 de 14-16** (CW-4-f1-tabla). El número es fijo, pero la rúbrica v1.11 pide una fila por titular, sin umbral.
7. **EJE-DEBUTANTE** (CW-4-eje). Al prompt le falta que, sin el once, va condicional sobre la línea (v1.9, que es ancla).
8. **GK-FALLA-ACTIVA** (CW-4-alertas). El prompt dice «en los últimos 5»; el ancla del DTP dice «en el torneo en curso».
9. **`momento: tardio`** (CW-5-dtp-v14-capas y DTP:342). Los dos dicen 15 minutos; el encargo del veredicto dice que el piso es de 5 minutos desde el 31/10.
10. **`pronostico.motor`**. El texto dice que va el `unXDos` tal cual; el ejemplo del punto 7 pone una frase sobre el gap.
11. **El empate desde el mercado** (CW-4-empate-favorito). Quedó sin objeto con las lecturas, porque el empate ya no se escribe, y sad 6-B no lo aclara.
12. **ENC-P-lecturas**. Las líneas 129-130, sobre la pelota parada y el gatillo, son de la matriz y quedaron pegadas a las lecturas.

## 4. El recibo

Ningún código de alerta bloquea.

- **Bloquea** solo `ParteInvalido`, con 422. Salta si el fixtureId está ausente o fuera de la base, o si los equipos vienen vacíos. En `…/dt`, si no hay fuente o el lado es inválido. En el veredicto, si es PRE sobre un partido sin terminar, si `porLado` viene vacío o si una cuarentena no trae motivo.
- **Rechazo de campo**: hay 78 `rechazos.append`. El campo no entra, pero el parte sí. Ejemplos: un valor fuera de rango (se guarda topeado), un número en `ieNivel`, la espina «neutra», `notas.F`, una clave extra en `matchup`, `xiReferencia` vacío o en prosa, una alerta calculada inyectada.
- **Avisos de tipo dato**: los otros 70 de 73.
  - 29 códigos de `parte.py`. T.54 aparece aparte, solo como ejemplo de forma.
  - 11 que `parte.py` lista y calculan otros módulos. Los 4 `COHERENCIA-*` son de Jev y **no son deterministas**: se guardan sellados.
  - 5 avisos del DTP con código.
  - 25 avisos de `faltan` sin código, que se identifican por su `bloque`.
- **Disparan el modo rehacer** siete códigos: DTP-REHACER, DT-VS-BANCO, FUERA-EN-LA-HOJA, ONCE-SIN-FILA-F1, EFE-RECOMPUTO-PENDIENTE, ALERTA-CONDICIONAL-AL-ONCE y PARTE-OTRA-FECHA.
- **Deterministas pero frágiles**, porque buscan frases en la prosa: ESPINA-VS-RIESGO, ESPINA-SIGUE-EN-EXTREMO, EFE-EMPATE-TECNICO («empate técnico»), TDE-RELEVANCIA-SIN-DECLARAR, TDE-DUAL-SIN-INDICES, ELIMINATORIA-AL-REVES, ALERTA-CONDICIONAL-AL-ONCE, NOMBRE-REPETIDO, `ensayo.espina` y «contra la tarjeta». Con fichas por id, la frase pasaría a ser un campo.

## 5. Qué quedaría si las reglas se citan por id y el contrato sale del openapi

- **El prompt del analista** baja de unos 69.000 caracteres a unos 13.000.
  - Quedan 9.700 de operación: rol, expediente, contrato, sesión limpia, cómo se deposita, cómo se lee el recibo y el once.
  - Se suman unos 3.000 a 4.000 de citas por id, en el orden de trabajo: ciego, EFE, reventón y espina, TDE, DTP, pronóstico, matriz y ensayo.
  - Las copias (35.000) se reemplazan por esas citas. El contrato (15.000) pasa al openapi y al `GET …/contrato`, que ya existe. Las exclusivas (8.800) se van a las fichas de su skill.
- **Los anexos** conservan 12.800 de operación, que lee el orquestador. Las exclusivas del veredicto (4.000) pasan a fichas de cierre. Las copias del prompt «retomar hoy» desaparecen.
- **Los encargos** conservan unos 27.000 de operación. Las exclusivas (11.000) van a fichas. El más grande es `rehacer.md`, con unos 5.000 de reglas sobre cómo reescribir con el once, que podrían ser una ficha del DTP más una del EFE. Las copias (10.000) pasan a ids.
- **En total**, los 138.700 caracteres actuales quedan en unos 55.000 de operación más unos 6.000 de citas. La carga de cada subagente de partes baja unos 60.000 caracteres, porque deja de leer el anexo y las copias.

## 6. Preguntas

1. ¿Las reglas del veredicto (`CW-VAL-*`, `ENC-V-*`) van a un skill propio o a una ficha común de cierre?
2. ¿Las fuentes peruanas siguen vigentes?
3. Sobre COLAPSO EN CASCADA: ¿la declara el analista o solo la app? ¿Vale la condición «sigue atacando»?
4. ¿Se corrige ya el `comoSeArregla` de ESPINA-SIGUE-EN-EXTREMO a la versión v4.4?
