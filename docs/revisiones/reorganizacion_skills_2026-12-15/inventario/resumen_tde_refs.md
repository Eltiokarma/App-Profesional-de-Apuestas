# Inventario TDE — referencias (INDICE_IE, TIPOLOGIA, DETECCION_DATOS, CALIBRACION, PLANTILLA_CASO)

143 entradas en `inventario_tde_refs.json`; cubren todas las líneas con contenido salvo títulos y cabeceras de tabla. HISTORIAL.md no se inventaría.

## Conteo

| tipo | n | chars hoy | chars estimados |
|---|---|---|---|
| ficha | 63 | 34.552 | 28.410 |
| calculo | 41 | 23.067 | 9.469 (a referencia o backend) |
| historial | 21 | 42.500 | 0 |
| retirar | 8 | 4.437 | 0 |
| principio | 7 | 3.553 | 1.336 |
| metodo | 3 | 1.337 | 545 |
| **total** | 143 | **109.446** | **39.760** |

Hoy el analista carga ~109 mil caracteres de referencias. Con la forma nueva cargaría ~32 mil: fichas, más ~1.500 del método y ~1.600 de principios. Los `calculo` salen del contexto y pasan al backend o a una referencia que no se carga, y el 39 % de lo de hoy es historial.

## Método propuesto (lo que estas referencias aportan al SKILL.md)

0. **Paso cero.** Leer `GET …/tde/{id}` y la ficha mínima (TDE-IE-FICHAMIN-campos, -mu-esperado). Aplicar FECHA-1 (TDE-IE-FECHA1-sin-dato, -caja, -proxy). Revisar el nivel de dato (TDE-DET-nivel-dato).
1. **Puntuar.** Puntuar los indicadores con sus rúbricas: F (TDE-IE-F-f3, -f3-procedencia, -f4), C (TDE-IE-C-c1, -c2, -c3, -precedente), P (TDE-IE-P-p1b, -p1c, -p2, -p3, TDE-IE-COMP-3-p4) y S (TDE-IE-S-s1, -s2, -s3). Tomar P1a, F1 y F2 del backend (TDE-IE-P-p1a-input, TDE-IE-F-f1, -f2) y respetar las prohibiciones (TDE-IE-P-proh-*, TDE-IE-P-motor-sin-datos).
2. **Índices.** El backend calcula los índices, las compuertas, los topes y el ISE (TDE-IE-0-formula, TDE-IE-COMP-*, TDE-IE-ISE-formula, -emision). El analista declara la caja (TDE-IE-CAJA-extremos) y las advertencias de escala y de banda 5-7 (TDE-IE-MAP-escala-advertencia, -banda57).
3. **Tipo y ventana.** Leer la ficha del tipo (TDE-TIP-0-leer-ficha, TDE-TIP-VOL…FRACTURA). Elegir el tipo y derivar la ventana (TDE-IE-VEN-tipo-primero, -adelanto-s3, -coherencia-fis, TDE-IE-ISE-ventana-sob). Revisar la asimetría (TDE-IE-ISE-asimetria) y la interacción (TDE-IE-ISE-interaccion).
4. **Salida.** Escribir la salida mínima (TDE-IE-SAL-minima, -mecanismo, -dos-dominantes) y un falsador por vía (TDE-IE-SAL-falsador, TDE-PLA-A-falsador-por-via). Declarar que la ventana no incluye el añadido (TDE-IE-ADD-no-incluye).
5. **Cierre.** Cerrar con la casilla del añadido, roto o rama abandonada y la firma de bloque (TDE-IE-ADD-casilla, TDE-TIP-NOECHADA-*, TDE-DET-firma-bloque, TDE-PLA-B-cierre). La lección se cierra en «nada» salvo evidencia (TDE-PLA-B-leccion).

## Principios propuestos (de estas referencias)

- TDE-IE-P-p1a-numero: el número, no el relato.
- TDE-CAL-suspension: el módulo no emite probabilidad.
- TDE-CAL-antihindsight: solo vale lo escrito antes del partido, y una fila declarada no se reescribe.
- TDE-TIP-SOB-no-hindsight: una vía solo vale si se declaró antes.
- TDE-TIP-VOC-bloque-estructural: un bloque bajo de plan no es una echada.
- TDE-DET-trampa-posesion: la posesión no es control.
- TDE-PLA-B-leccion: la mayoría de los cierres terminan en «nada».
- A promover desde `calculo`: TDE-IE-ISE-emision («un IE bajo no es un tramo seguro; el ISE siempre»).

Sin entrada propia: «mecanismo, no identidad» (CALIBRACION:315, disciplina 6).

## Conflictos, duplicadas y dispersas

**Contradicciones vivas en el texto:**
1. **Localía.** INDICE_IE:191, 206 y la FICHA MÍNIMA (L48) mandan corregir μ por la localía de la liga. SKILL.md (v0.1.18, disciplina 47) y `tde.py` lo prohíben. Se marcan para retirar: TDE-IE-P-localia-correccion y -FICHAMIN-localia-0382. PLANTILLA:37 todavía pide el «margen corregido por localía».
2. **Probabilidades suspendidas que siguen escritas.**
   - INDICE_IE manda «apoyarse en el riesgo compuesto» en las advertencias de escala y de banda (L346, L355).
   - INDICE_IE pide la doble publicación de P(gol|sob) (L437-444; también SKILL.md disciplina 42).
   - Siguen la tabla P(fractura) por C, P(gol|fractura) con el «default alto» y los agravantes que «suben la estimación» (VENTAJA-INESPERADA, ARQUERO-NUEVO).
   - CALIBRACION:153 nombra «las tres probabilidades».
3. **P1a sin motor.**
   - INDICE_IE:270 y PLANTILLA:38 dicen «puntuar cualitativo».
   - INDICE_IE:43 y la disciplina 26 dicen «sin dato + caja», y 0.5 solo si se nombra por qué.
   - En el backend, nivel por defecto → `sinDato`.
4. **«Necesita ganar» en P1a.** La rúbrica y `tde.py` (`puedeBajar`) bajan P1a a 0. La lección mal aplicada de FICHA MÍNIMA dice que la necesidad ya está en SOB1.
5. **F2 sin motor.** INDICE_IE:256 dice «bloque F sin dato». FECHA-1 (L30) dice «F2 del fixture, nivel B».
6. **Ventana.** El paso 2 deriva la ventana del tipo «no del bloque dominante», y el paso 3 (adelanto por S3) la adelanta «respecto de la que sugiere el bloque dominante».
7. **SOB1.** La cláusula «P1c = 1» contradice la disciplina 18; está declarada y no resuelta.
8. **Candidato ya aplicado.** La anulación del ISE por roja según el marcador (L433-435) sigue como «no aplicado», pero es la disciplina 16 desde la v0.1.21 y está en el contrato (`siExpulsion`).
9. **Semáforo.** El skill prohíbe el color. `openapi BloqueTde.ieNivel` y COWORK.md:87 aceptan verde/ámbar/rojo «del skill».
10. **Bandas del ISE.** La referencia usa I-IV con lecturas. El backend etiqueta el ISE con los tramos del IE.
11. **Filtro de calibración.** El texto tiene cuatro exclusiones. `tde.py` exige además `modo_evaluacion = PRE` y caso cerrado.
12. **COLAPSO EN CASCADA.** La regla especial P lo dispara por «recibir el primer gol». El backend lo calcula por D3 ❌ contra D3 superior.

**Duplicadas:**
- FECHA-1 y FICHA MÍNIMA (INDICE_IE ≈ SKILL.md PASO 0-bis).
- Caja (disciplinas 32 y 34), F2 motor (disciplina 21), tope C (disciplina 49), «no probado» (disciplina 48), denominador (disciplina 59), crudo (disciplina 60).
- Interacción (INDICE_IE + TIPOLOGIA:79 + disciplina 14), falsador (INDICE_IE:471 + PLANTILLA:83), cierre (CALIBRACION:157 + PLANTILLA B), filtro (CALIBRACION + PLANTILLA:131 + HISTORIAL + `tde.py`).

**Dispersas:** S1 vigente vive en SKILL.md (titulares del choque, disciplina 16 v0.1.26) y su rúbrica en INDICE_IE. La ventana SOB está en INDICE_IE:450 y en las disciplinas 37, 45 y 56.

**Referencias sin definir:** `R-KT.2` (FECHA-1) solo aparece acá. `fetch_sports_data` no existe en la corrida.

**Solo en HISTORIAL.md (reglas vigentes sin otra casa):**
- El registro canónico vive en el repo y se verifica por sha256 antes de leerlo; si difiere, manda el del repo (L668-674).
- Criterio de `pre_rubrica`: barrer el denominador de 1 al máximo nominal del bloque (L706-731). TDE-001 a 006 no se repuntúan.
- Test de «esquema vigente»: `esquema_P == 6ind` o recomputo no vacío, nunca «tiene recomputo» (L733-742).
- Etiquetas de numeraciones ausentes: hueco declarado / perdida / sin rastro (L744-756).
- Candidatos que solo constan ahí: F2×F4, C3 por magnitud de la ventaja, SOB2 de un M2 contaminado.

**Anclas de `nucleo_reglas.json`:** las 8 del TDE viven en SKILL.md, no en las referencias. Tres quedan atadas a entradas relacionadas (TDE-IE-ISE-sob1, TDE-IE-ISE-ventana-sob, TDE-IE-ISE-expulsion-candidato). Las otras cinco (rama copia la lista, referencia por la fuerza, vía del empate, relevo de la pieza, RELEVANCIA BAJA) son del inventario de SKILL.md.

## Qué conviene que verifique la máquina

Ordenadas por lecciones mal aplicadas:

1. **S1** (mal 8 entre los grupos S1). Calcular faltas y tarjetas de los titulares del choque desde el once oficial y la base (TDE-IE-S-s1).
2. **SOB1 / disciplina 18** (mal 8). Recibo posible: SOB1 = 1 sin condición de sistema ni de posesión en la nota (TDE-IE-ISE-sob1). Pertenece a la ficha de SKILL.md.
3. **Falsadores** (mal 1, más el campo único). `vias[].falsador` y un recibo de presencia por vía. Recibo posible: cláusula de marcador en el falsador (TDE-IE-SAL-falsador, TDE-PLA-A-falsador-por-via).
4. **P1a por necesidad** (mal 1, FICHA MÍNIMA): decidir el conflicto 4 y llevarlo al recibo.
5. **Sin lección mal aplicada, pero deterministas:**
   - **Caja de sensibilidad** combinatoria: `calculado.caja` (TDE-IE-CAJA-extremos, -FECHA1-caja).
   - **Avisos posibles:**
     - banda 5-7 (TDE-IE-MAP-banda57);
     - FIS con ventana antes del 45 (TDE-IE-VEN-coherencia-fis);
     - la misma vía en los dos equipos (TDE-IE-ISE-asimetria);
     - P1a = 1 a quien no es favorito (TDE-IE-P-p1a-no-perdedor);
     - margen cerca de 0.30 (TDE-IE-P-umbral-030; falta la tolerancia).
   - **Datos que el backend podría dar:**
     - FECHA-1 (partidos oficiales del torneo);
     - ARQUERO-NUEVO (arquero del once contra el habitual);
     - P2 desde el D3 del EFE;
     - C3 si la ficha cubriera la temporada;
     - dos indicadores dominantes;
     - contramedida por tipo;
     - VENTAJA-INESPERADA;
     - distribución del ISE (saturación).
   - **Ya calculado:** IE, ISE, compuertas, topes, n/a de S3, denominador, crudo, F1, F2, P1a, amistosos, nivel de dato y riesgo máximo. HERENCIA-DTP, TIPOLOGIA-VS-INDICES, TDE-DUAL-SIN-INDICES, COLAPSO-EN-CASCADA y el rechazo de tipología ya son recibo.

## Preguntas para el usuario

1. ¿Se retira la corrección de μ por localía de INDICE_IE y PLANTILLA? (Contradice la disciplina 47 y el backend.)
2. Doble publicación de P(gol|sob) (disciplina 42 e INDICE_IE): ¿retirar, o reescribirla como dos lecturas cualitativas, con y sin el rival administrando?
3. «Necesita ganar»: ¿baja P1a a 0 (rúbrica y backend) o solo vive en SOB1 (lección)?
4. P1a sin motor: ¿cualitativo con declaración, o `sin dato` + caja?
5. ¿La corrida sigue escribiendo `registro.csv` (PASO 4, vocabularios, lectura previa de F3) o el parte lo reemplazó? Si lo reemplazó, PLANTILLA A/C y medio CALIBRACION pasan a historial.
6. `ieNivel` verde/ámbar/rojo en el contrato: ¿se quita, dado que el skill prohíbe el semáforo?
7. ¿Qué es `R-KT.2`? ¿Se actualiza o se retira la lista de fuentes con `fetch_sports_data`?
8. ¿Los agravantes VENTAJA-INESPERADA y ARQUERO-NUEVO quedan como agravantes cualitativos del mecanismo de fractura, sin la «estimación» suspendida?
