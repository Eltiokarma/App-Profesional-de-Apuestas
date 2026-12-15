# Inventario TDE (teorema-del-echado v0.1.28) — resumen

Fuente: SKILL.md del TDE (490 líneas, 111.580 caracteres).
Detalle: `inventario_tde_skill.json` (146 entradas, todas las líneas cubiertas).

## Conteo

| tipo | n | chars_hoy | chars_ficha |
|---|---|---|---|
| ficha | 99 | 82.054 | 47.186 |
| calculo | 15 | 9.530 | 3.673 |
| principio | 10 | 5.349 | 2.145 |
| metodo | 11 | 4.561 | 1.248 |
| historial | 7 | 5.770 | 0 |
| retirar | 4 | 3.246 | 0 |
| **total** | **146** | **110.510** | **54.252** |

El analista pasa de ~110 mil caracteres a ~54 mil (método ~3 mil reales,
principios ~2 mil, fichas ~47 mil). Fundiendo duplicados quedan ~85 fichas.
La mitad de `chars_hoy` está en las disciplinas 16, 44, 65 y 66. Disparo: 57 `dato`, 44 `siempre`,
27 `parte` y 18 sin disparo. Verifica: 22 `recibo`, 30 `recibo_posible`,
40 `dato` y 45 `criterio`.

## El método propuesto (esqueleto)

1. **Entrada.** Leer `GET …/tde/{id}` y declarar lo que falta antes de investigar:
   TDE-P0-referencias, TDE-P0b-ficha-minima, TDE-P0b-trampas-motor,
   TDE-P0b-fecha1 (= D40), TDE-D30-cambio-dt, TDE-D28-evento-plantel y
   TDE-D55-once-probable-nivel-c.
2. **Investigar y heredar.** TDE-P1-investigar, TDE-P1-heredar-efe-dtp
   (= INT-herencia), TDE-D16-s1-titulares-base, TDE-D18-objetivo-por-tabla,
   TDE-D21-f2-motor, TDE-D25-d3-contexto, TDE-INT-mu-partido-unica-via,
   TDE-D48-bloque-no-probado y TDE-INT-gbloque-ise.
3. **Puntuar, sin rellenar.** Los indicadores van en 0/0.5/1 y el backend
   calcula el IE, el ISE, las compuertas y las bandas: TDE-P2-formula-ie,
   TDE-P2-compuertas, TDE-D49-tope-c, TDE-D59-denominador, TDE-D60-celda-cruda
   y TDE-P2-ise-misma-pasada. Con huecos: TDE-D26-p1a-punto-medio,
   TDE-D32-caja-sensibilidad y TDE-D34-rango-conjunto. Lectura: TDE-D43-dual-anula,
   TDE-P2-banda-5-7, TDE-P2-advertencia-f, TDE-P2-fractura-cualitativa y
   TDE-D36-rotacion-coordinacion.
4. **Tipo y ventana.** TDE-P3-tipo-modal-ventana, TDE-D37,
   TDE-P3-mecanismo-antes-ventana, TDE-P3-regla-60-65,
   TDE-D56-inicio-regimen, TDE-D18-sob1-necesidad,
   TDE-D45-regimen-dual, TDE-D50-relevancia-baja, TDE-D23-anadido,
   TDE-D23-prorroga y TDE-D24-rama-abandonada (qué escenario asume).
5. **Ramas.** Primero las ramas obligatorias: TDE-D44-reasignacion-declarada y
   TDE-D44-cinco-ramas. Luego el empate y la ventaja: D44a, D66-ventaja-temprana-tardia,
   D66-sileempatan-numero, D44b-administra-no-defecto, D44b-en-su-plan,
   D44b-amenaza-no-pelota, D44b-rama-y-dtp, D44b-antecedente-cinco,
   D44b-antecedente-bloque, D44b-echada-psi, D44b-ventaja-inesperada,
   D66-referencia-minuto, D66-referencia-fuerza, D66-desenlace-por-fuerza,
   D66-via-empate-dtp, D66-banco-rival-lista (ancla) y
   D66-lo-que-no-se-hace. Después el que persigue: D62-ise-de-rama,
   D63-seguro-por-rama, D63-sob2-desde-dtp, D63-pieza-nombrada,
   D63-pieza-ramas-no-persiguen, D63-relevo-pieza, D65-desenlace,
   D65-hecho-del-partido, D65-banco-condicionado y
   D65-rival-sigue-atacando. El que iguala: D44f-si-iguala. Cada rama lleva su
   ventana: D44c-ventana-relativa. La expulsión: D16-expulsion-desdoble,
   D16-cuenta-jugadores, D16-plantilla-siexpulsion,
   D16-roja-temprana-larga y D16-prorroga-ramas.
6. **Declarar y depositar.** TDE-P4-declarar-antes, TDE-P4-falsador-observable,
   TDE-D27-abandono-por-via, TDE-D13-cond-no-es-pre, TDE-D53-fila-mismo-turno,
   TDE-P5-salida-inline y TDE-INT-m3-contramedidas.
7. **Rehacer con el once.** TDE-D55, TDE-D65-hecho-del-once,
   TDE-D16-arquero-nuevo y las piezas y el banco que la hoja cambia
   (D63-pieza-ramas-no-persiguen y D66-banco-rival-lista).
8. **Cierre.** TDE-P6-cierre, D64-rama-del-tramo, D61-salidas-rama,
   D61-cobro-por-salida, D61-via-del-gol, D24-via-del-gol-ventana,
   D3-echada-no-es-derrota, D17-acierto-no-testeado, D19-poblaciones,
   D31-post-resultado, D9-ise-no-excusa, D4-posesion-no-control,
   D52-posesion-interaccion, D46-fallo-de-objeto, D57-hueco-que-decide,
   D7-cierre-honesto y D39-retro-traza-pre (modo reventones).

## Principios propuestos (10)

TDE-T-echada-no-es-bloque-bajo · TDE-D8-dos-vias-siempre ·
TDE-D20-sin-probabilidad · TDE-D1-hipotesis-fechada · TDE-D5-varianza ·
TDE-D6-no-identidad · TDE-D10-numero-manda · TDE-D2-anti-hindsight ·
TDE-D14-interaccion-sin-coeficiente · TDE-D29-gol-del-partido.

## Conflictos, duplicados y dispersión

**Contradicciones dentro del SKILL**
- El PASO 4 pide escribir «las probabilidades de ambas vías», que están suspendidas desde la v0.1.20.
- El PASO 6 dice «con 8-10 casos declarados se revisan los pesos». La disciplina 22 dice que se cuentan positivos, no declaraciones.
- La 33 admite «publicar los dos números con su origen». La 47 y la línea 103 lo prohíben para μ_partido.
- La 26 dice que P1a no puede ir sin dato. La ficha mínima y el PASO 2 sí lo admiten («P se promedia sobre cinco»).
- La 66 pide escribir la nota con las dos columnas de la referencia. La misma 66 (línea 475) manda no copiar cifras y escribir «ver `ventajaPorMinuto`».
- Siguen hablando de probabilidades pese a la suspensión: la 5 («probabilidades de ventana»), la 42 (P(gol|SOB) en dos versiones; propuesta `retirar`), la 46 (la cadena) y COLAPSO EN CASCADA («fractura de probabilidad alta», «goleada 8-15 %»).
- La 51 y la 54 (el mercado como información) chocan con CLAUDE.md («apostamos por acierto», nunca «si leemos mejor que la casa») y con el 1X2 ciego. Además no son del tramo final.
- El idioma («inglés para Premier League») choca con CLAUDE.md.

**Entre el SKILL y el código**
- La 3 corta la echada en el segundo gol; el veredicto marca `roto` con tres goles recibidos.
- La 50 dice SOB1 = P1a = 0.5; `relevancia_tde` usa ≤ 0.5.
- La 65 dice que «el rival sigue atacando» NO es hecho para `rescata`. El `comoSeArregla` de `faltan:tde.reasignacion.desenlace` en parte.py lo propone como hecho válido.
- Reglas que viven solo en el backend: el IE sin bloque S (divisor 7.0, `sinS`), el umbral de P1a en 0.30 (`UMBRAL_PROTECTOR`) y el aviso `dosVentanas` (|IE−ISE| < 0.5).
- openapi.yaml:4821 dice que el nivel persiguiendo «no se hereda al TDE». Quedó viejo frente a 4787 y a la 63.

**Copias viejas en otros archivos**
- docs/COWORK.md:1515 todavía manda la **disciplina 35, derogada por la 55** («el bloque F no se puntúa sin XI confirmado»).
- docs/COWORK.md:1524 conserva el «antes del 75» de `siLeEmpatan`, que se quitó en la v0.1.23.
- COWORK §6 (1519-1555) resume las disciplinas 44, 61, 62, 65 y 66 sin la plantilla de `siExpulsion`, sin la pieza y su relevo y sin `ventajaPorFuerza`.

**Reglas escritas dos o tres veces en el SKILL**
- FECHA-1 = la 40.
- FICHA MÍNIMA = la 41.
- Lo de μ sin localía está en tres lugares: la línea 97, la línea 103 y la 47.
- PASO 2 dual = la 43; tope de C = la 49.
- PASO 3: relevancia = la 50, régimen = la 45 e inicio = la 56.
- PASO 4: la fila en el mismo turno = la 53.
- D44 (d) = 16; INT-herencia = PASO 1; 65 «sin peso» = 14; la vía propia con diez está en la plantilla.

**Solo en una referencia** (citadas, no enunciadas):
- `INDICE_IE.md`: las compuertas, el adelanto por S3, el test de coherencia, la doble ventana, GK-FALLA-ACTIVA y los candidatos de 90+. `TIPOLOGIA.md`: tipos y FRACTURA. `CALIBRACION.md`: chequeo de cierre y anti-hindsight. `DETECCION_DATOS.md`: proxies.

**De registro o revisión** (a CALIBRACION o historial): 11, 15, 22, 38, 58 y el alta del semáforo.

**Sin campo en el parte**
- El perfil por las seis ventanas.
- La caja de sensibilidad.
- El falsador por vía (el parte tiene un `falsador` por bloque).
- La vía de cada gol en el cierre.
- ARQUERO-NUEVO.

## Qué conviene que verifique la máquina (ordenado por lecciones mal aplicadas)

1. **TDE-D65-desenlace / D65-banco-condicionado** (43 mal aplicadas y 6 fallos). Hay `recibo` de forma, pero falta el de contenido. Si la rama nombra un banco de `bancoProbable` condicionado a los cambios y deja `abierto`, que avise. Y que el recibo deje de sugerir «rival que no administra» como hecho.
2. **TDE-D66-via-empate-dtp** (23). `recibo_posible`: comparar los intérpretes de `viasGol` del DTP rival con la nota de `siMarcaPrimero`.
3. **TDE-D44-*** (20 mal aplicadas y 20 fallos). `recibo_posible`: el defecto «sigue atacando» del favorito por μ con margen ≥ 0.30, del obligado (SOB1 = 1) y del que juega con uno más. `p1a.margen` ya está en la ficha.
4. **TDE-D63-relevo-pieza** (11 y 9). Un campo estructurado `{pieza, amarillas, relevo}` contra `bancoProbable` y `amarillasEnLaCompeticion`.
5. **TDE-D18-sob1-necesidad** (8). Es criterio. Lo único que la máquina puede ver: con SOB1 = 1 y la nota sin condición del sistema o de la pelota, avisar.
6. **TDE-D16-s1-titulares-base** (8, junto con el grupo S1). `dato`: S1 sin dato con `amarillasEnLaCompeticion` a la vista, o S1 calculado por el backend.
7. **TDE-D16-plantilla-siexpulsion** (2 y 1). `recibo_posible`: `propia` y `rival` presentes con `ventana`.
8. Que lo entregue el backend: caja (D32/D34), fecha 1, cambio de DT (D30, calculado sin aviso), rotación (D36), `regimen` en dual (D45), banda 5-7, ARQUERO-NUEVO y vía de cada gol (D61).

## Preguntas para el usuario

1. ¿Se retiran el PASO 5 en JSX, el «ofrecer el siguiente paso» y la regla de idioma (uso manual)?
2. ¿La 42 (P(gol|SOB) en dos versiones) queda retirada por la suspensión de la v0.1.20?
3. ¿La 51 y la 54 (el mercado) se retiran del TDE, se mueven a sad-analysis o se dejan como historial?
4. Entre la 33 y la 47, ¿cuál manda? ¿Se pueden publicar dos números con su origen, o μ_partido nunca va en dos versiones?
5. ¿Son erratas las «probabilidades de ambas vías» (PASO 4) y los «8-10 casos» (PASO 6)?
6. ¿Siguen vivas las reglas del `registro.csv` (11, 15, 58) ahora que el registro es la base de partes?
7. ¿La echada termina con el 2.º gol (SKILL) o con el 3.º (veredicto)?
8. ¿Se fuerza la copia renglón por renglón (D66) también en `siIguala` y `siLeEmpatan`, como piden las lecciones? Hoy el texto la pide solo en `siMarcaPrimero`.
9. ¿Se aceptan las fusiones de duplicados que reducen el inventario a unas 85 fichas?
