# Inventario DTP (`diagnostico-tactico` v1.10): resumen

Fuente: `docs/skills/diagnostico-tactico/SKILL.md` (429 líneas, 86.013 caracteres). El historial (`references/HISTORIAL.md`, 36 K) solo se leyó para buscar reglas que vivan allí. Hay 165 entradas en `inventario_dtp.json`. Los ids son únicos y las 10 anclas de `nucleo_reglas.json` tienen su ficha.

## Conteo

| tipo | n | chars hoy | chars estimados |
|---|---|---|---|
| ficha | 104 | 66.541 | 56.387 |
| principio | 10 | 2.468 | 3.486 |
| metodo | 14 | 4.301 | 2.124 |
| calculo | 9 | 6.297 | 2.238 (a referencia o backend) |
| historial | 27 | 5.368 | 0 (no se carga) |
| retirar | 1 | 0 | 0 |
| **total** | **165** | **84.975** (98,8 % del archivo) | **64.235** |

Las fichas por disparo son 25 `siempre` (13,3 K), 51 `dato` (26,8 K) y 28 `parte` (16,3 K). Lo que se carga siempre (principios, método y fichas `siempre`) suma unos 19 K, frente a los 86 K de hoy. El resto entra solo si el expediente dispara la ficha. Por verificación, hay 17 con `recibo`, 30 con `recibo_posible`, 30 con `dato` y 36 con `criterio`.

El ahorro no sale de condensar cada regla: los casos ya son cortos, y cada ficha conserva un ejemplo y un contraejemplo. Sale de no cargar las fichas que no disparan y de fundir las capas. Seis reglas crecieron por capas y se fundieron en una ficha cada una, con las capas como `historial`:

- `DTP-M3-rearme` (v1.6, v1.7, v1.8 y v1.10);
- `DTP-M1-sistema-del-grid` (v1.6, v1.7 y v1.8);
- `DTP-M1-via-expulsion` (v1.6, v1.7 y v1.8);
- el banco, `DTP-M2-viasGol-renglon9` (de la v1.4 a la v1.9);
- los penales, `renglon10-fuente` y `renglon10-lista`;
- la media distancia, `renglon7`, y la posesión, `DTP-POS-*`.

## Método propuesto

1. Investigar: `DTP-FLUJO-investigar`, `DTP-FLUJO-consultas`.
2. Cierre del anterior. Primero `DTP-CAD-sin-anterior`, `DTP-CAD-validar` y `DTP-M6-amistoso`.
   - M4: `DTP-M4-autopsia`, `-categoria`, `-disparador-decide`, `-sin-fuente`, `-fuentes`, `-reclasificar` y `DTP-RESP-metodo`.
   - M5: `DTP-M5-plan`, `-peligro`, `-cronologia`, `-contraste`, `-rama-jugada`, `-rama-diferencia-numerica`, `-volumen-conversion`, `-volumen-en-area`, `-contra-lo-concedido`, `-penales-xg`, `-sin-stats`, `-rearme`, `-rehacer-tardio` y `-pregunta-fallida`.
   - MECANISMO-ABIERTO (`DTP-M5-chequeo-mecanismo`): `DTP-MEC-activacion`, `-nombrar`, `-linea-repite`, `-correccion`, `-sin-mecanica`, `-regimen` y `-reserva`.
   - El caso de la 6: `DTP-CHK-p6-caso-cierre` con `-numerica`, `-tipo` y `-arquero`, y además `DTP-CHK-p6-sostener-no-arranque` y `DTP-CHK-improvisado-no-atacado`.
   - Candidatos: `DTP-CAND-bloque`.
3. M1: `DTP-M1-que-senala`, `-xi-referencia`, `-once-probable-nivelC`, `-sistema-del-grid`, `-dos-variantes`, `-referencia-competicion`, `-roles-reasignados`, `-reconvertido-ataca`, `-via-expulsion`, `-vulnerabilidad`, `-forma-sin-balon`, `-minutos-compartidos` y `DTP-INT-efe`.
4. M2, el mapa:
   - `DTP-M2-choque-sistemas`, `-carriles`, `-mismatch-reconvertido`, `-piezas`, `-dos-capas` y `-rest-defense`.
   - Las vías: la lista `DTP-M2-viasGol-lista` (renglones 1 a 10, `-arquero`, `-banco-no-en-xi`, `-banco-sin-minuto` y `-forma`) y `DTP-MEC-efecto`, que trae el mecanismo heredado.
5. M2, el checklist del bloque rival: `DTP-CHK-tabla`, `-p1-modelo`, `-p4-cambios`, `-p5-plan`, `-p6-linea`, `-p6-reciente`, `-p6-sede` y `-vida-util-techo`. La clase la calcula el backend (`DTP-CHK-recuento`).
6. Posesión por rama: `DTP-POS-nunca-suelto`, `-ramas`, `-referencia`, `-perfil-rival`, `-sin-referencia` y `-organizador`.
7. Veredicto por rama: `DTP-M2-veredicto-ramas`, `-rama-cita-renglones`, `-rama-sin-via`, `-favorable-quien-remata`, `-ceder-no-es-senal`, `-cuanto-concede`, `-condicion-contrario`, `-via-sobrevive-cambios`, `-rama-uno-menos`, `-espejo-favorable` y `DTP-M5-referencia-volumen`.
8. M3: `DTP-M3-tramos` y `DTP-M3-rearme` (la matriz, `DTP-M3-matriz`, solo a pedido).
9. M6: `DTP-M6-rotacion`, `-fatiga`, `-ausencias`, `-reconstruccion` y `-primera-fecha`.
10. Con el once oficial: `DTP-M2-rehacer`.
11. Herencia y entrega: `DTP-INT-tde` (lo calcula el backend), `DTP-SAL-reporte` y `DTP-SAL-dashboard`.

## Principios propuestos

- `DTP-P-capas`: el DTP es fútbol, sin K ni estabilidad.
- `DTP-P-cadena`: abrir cerrando el anterior, sin reescribir el pasado.
- `DTP-P-hecho-interpretacion`.
- `DTP-P-varianza`: mecanismos, no causas.
- `DTP-P-anti-hindsight`.
- `DTP-P-no-fabricar`.
- `DTP-P-clasificar-antes`: ninguna alerta sin checklist.
- `DTP-P-contaminacion`.
- `DTP-P-via-no-certeza`: hoy está dispersa en cuatro reglas.
- `DTP-P-sin-numero-nuevo`: sin umbral que no se pueda calibrar; dispersa en tres reglas.

## Conflictos, duplicados y reglas dispersas

**Contradicciones**

- Penales. La v1.5 (l. 120) dice que el ejecutor «solo queda vacío si el equipo no tiró ningún penal en el año, dicho así». La v1.7 y la v1.8 (l. 103-104) dicen «sin penales va el lanzador de pelota parada» y «nunca vacía». El recibo todavía acepta «sin ejecutor» (incidencia 802).
- K. `DTP-MEC-efecto` (l. 312) manda «degradar las K defensivas», y `DTP-P-capas` (l. 20) dice que el DTP no usa K. Ninguna capa la aplica.
- La línea menos favorable. `DTP-M2-condicion-contrario` choca con el candidato `DTP-CAND-condicion-sostenida`.
- Las ramas no coinciden: la posesión va en 3 (igualado, arriba, persiguiendo) y el veredicto en 2.
- `DTP-CHK-p6-tipo`: un caso `cero_cero` no promueve solo, pero `clasificar_bloque` lo da como probado si p6 es «sí» y `casoP6` tiene texto.

**El texto se quedó atrás de la app**

- `DTP-M2-viasGol-renglon9` dice que el aviso por un lado sin banco está «pendiente», pero `VIAS-SIN-BANCO` existe (tipo dato) y solo mira el foco.
- Sobre el once oficial, `DTP-M1-sistema-del-grid` dice «aviso pendiente», pero `M1-VS-ULTIMO-ONCE` ya lo mira para callarse (no para avisar).

**Copias en COWORK.md y en otros skills**

- `docs/COWORK.md:1448-1451` sigue con «cuatro líneas obligatorias» (v1.4), y el skill tiene 11 renglones.
- COWORK formula la p6 como «¿sostuvo un resultado estando empatado o abajo…?», distinto del skill.
- La regla de `sinCarriles` (carril «sin dato», nunca deducido de la posición) solo vive en COWORK.
- El TDE (l. 474) cita un campo `bancoOfensivo` del DTP que el parte no tiene.
- Copias de herencia, rest defense, banco y viasGol: `teorema-del-echado` (l. 116, 410, 459-474 y 482), `sad-analysis` (l. 448 y 451) y COWORK (l. 1336-1462 y 1556-1566).

**Reglas repetidas dentro del skill**

- Rotación: l. 135 y 360.
- Quién remata: M2 l. 143 y M5 l. 334.
- Cuánto concede: l. 147 y 335.
- Reclasificar: l. 282, 299 y 316.
- Referencia de posesión y de volumen: l. 206 y 337.
- Amistoso: l. 48 y 359.

**Reglas que solo viven en el historial**

- «Los minutos compartidos alimentan el seguro» (`DTP-HIST-minutos-seguro`).
- El corte de ausentes de DTP-REHACER, que vive en el código (`DTP-HIST-corte-rehacer`).
- La condición de «arriba» de la v1.8 se inventarió como `retirar`.

**Sin campo en el parte** (marcados `NUEVO`)

- La categoría del gol y sus marcas.
- La posesión «arriba».
- La línea contraria de la condición.
- El veredicto con uno menos.
- Quién queda atrás por rama.
- La reserva del mecanismo.
- Lo que viaja en prosa por campos de texto libre. `viasGol` es una lista de texto sin renglón, y por eso ningún renglón se puede comprobar hoy.

## Qué conviene que verifique la máquina

Orden por lecciones `mal_aplicada`: primero las del grupo propio y, entre paréntesis, las del grupo de módulo. Los grupos de lecciones son por módulo: M2 tiene 411 lecciones sin separar por regla, así que este orden es aproximado.

1. `DTP-M3-rearme` (M3: 48 mal aplicadas). Pide un campo «quién queda atrás» por rama y la lista de rearmes como dato del cierre.
2. `DTP-M5-contra-lo-concedido` (M5: 37 mal aplicadas y 131 que fallaron), junto con `-volumen-en-area`, `-penales-xg` y `-sin-stats`. Los datos que tiene que entregar el backend: volumen por bloque, dentro y fuera del área, penales y rama jugada.
3. La posesión: `DTP-POS-ramas`, `-referencia` y `-perfil-rival` (12 de 13 mal aplicadas). El dato es la posesión del rival por sede, DT y `n`. Para el recibo: un campo «arriba» y un número que no traiga perfil.
4. El M2 (141 mal aplicadas): `DTP-M2-rama-cita-renglones` (recibo posible si `viasGol` pasa a tener renglones), `DTP-M2-espejo-favorable`, `DTP-M2-rama-uno-menos` y el banco (`renglon9`, que ya está en el recibo).
5. El M1 (35): `DTP-M1-via-expulsion`, con las tarjetas, la roja reciente y la suspensión en los insumos, y `DTP-M1-sistema-del-grid`, con el aviso contra el grid de hoy y la coordenada inexistente.
6. `DTP-M2-viasGol-*` (14): renglones 2, 6, 7 y 10 (penales: último errado, primer nombre en el banco).
7. `DTP-CHK-p6-linea` y `DTP-CHK-tabla` (6): el aviso de la línea del caso contra el once, y P1 y P2 calculadas.
8. `DTP-MEC-contar`, `-activacion` y `-umbrales`: los pares ≤ 15', la corrección y el asistidor, todo calculable.

## Preguntas para el usuario

1. Penales sin base: ¿«nunca vacía», con el lanzador de pelota parada (v1.7-v1.8), o «sin ejecutor, dicho así» (v1.5 y el recibo)?
2. ¿Se retira «degradar las K defensivas» del MECANISMO-ABIERTO?
3. ¿El veredicto pasa a tener la rama «arriba», como la posesión?
4. Salida A (JSX en `/mnt/user-data/outputs`), registro manual de la cadena e idioma inglés para la Premier: ¿se retiran, ahora que la app dibuja la pizarra, lleva la cadena y trabaja todo en español?
5. ¿`viasGol` pasa a ser estructurado por renglón? Sin eso, 11 fichas quedan en `criterio`.
6. Los candidatos van al historial. ¿Dónde suma casos el cierre, si ya no edita el skill?
7. La regla de `sinCarriles`, que hoy solo está en COWORK, ¿sube a ficha del skill?
