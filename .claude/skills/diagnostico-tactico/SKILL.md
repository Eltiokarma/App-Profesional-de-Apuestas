---
name: diagnostico-tactico
description: Diagnóstico Táctico de Partido (DTP), la capa de juego del sistema SAD. Lee la alineación, clasifica el bloque rival, arma el mapa de duelos por carril con las vías de gol, el plan por fases, la autopsia de goles con responsables y el MECANISMO-ABIERTO, abriendo cada análisis con el cierre del partido anterior.
disable-model-invocation: true
---

# Diagnóstico Táctico de Partido (DTP)

## Qué es

El DTP responde cómo se juega y cómo se decide este partido con lo que se ve en cancha: sistemas, perfiles, duelos, fases y contexto. Funciona como una cadena rodante, porque cada DTP es pre-partido y abre cerrando el anterior del mismo equipo foco: el cierre (M4 y M5) valida lo que se declaró, y la apertura (M1, M2, M3 y M6) proyecta el partido de hoy. Las reglas están en `reglas.yaml`, cada una en una ficha con su id; este archivo dice en qué orden se aplican. Lo que calcula la app está en `calculos.md`, los candidatos en `candidatos.yaml`, que se carga en el veredicto y no en los partes, y la historia de cada regla en `HISTORIAL.md`, que no se carga para analizar.

## Principios

Valen en cualquier partido y no tienen disparador. El texto entero está en `reglas.yaml`.

- `DTP-P-capas`: el DTP es fútbol, sin constantes K ni estabilidad.
- `DTP-P-cadena`: cada DTP abre cerrando el anterior, y el pasado no se reescribe.
- `DTP-P-hecho-interpretacion`: lo observado va separado de lo interpretado.
- `DTP-P-varianza`: se describen mecanismos, no se decretan causas.
- `DTP-P-anti-hindsight`: el cierre usa solo lo reportado, y un fallo se registra como fallo.
- `DTP-P-no-fabricar`: sin fuente de la jugada, la jugada no se deduce.
- `DTP-P-clasificar-antes`: ninguna alerta de vida útil sin el checklist del bloque.
- `DTP-P-contaminacion`: si el resultado aparece al investigar, se declara antes de escribir.
- `DTP-P-via-no-certeza`: una vía declara frecuencia, no predice.
- `DTP-P-sin-numero-nuevo`: donde el skill no da un número, no se inventa uno.

## El método

El orden de trabajo es el de `DTP-FLUJO-orden`: el cierre del partido anterior, después M1, M2, M3 y M6, el Método de Responsables y la entrega. Una ficha con `disparo: dato` se aplica cuando el expediente trae su dato, y una con `disparo: parte`, cuando lo que el parte ya dice la dispara.

1. **Investigar.** Para los dos equipos se busca el XI confirmado o probable, el sistema, las bajas, los minutos compartidos de las líneas clave y el contexto (`DTP-FLUJO-investigar`), con las consultas de `DTP-FLUJO-consultas`. Lo que ya está en los insumos del DTP (`GET …/dtp/{id}`) se toma de ahí y no se vuelve a investigar.

2. **Cierre del partido anterior.** Sin partido anterior se aplica `DTP-CAD-sin-anterior`; con él, `DTP-CAD-validar`, y si fue amistoso, `DTP-M6-amistoso`. Qué es «partido anterior» lo calcula la app (`DTP-CAD-anterior`).
   - M4, la autopsia de cada gol: `DTP-M4-autopsia`, `DTP-M4-categoria`, `DTP-M4-disparador-decide`, `DTP-M4-sin-fuente`, `DTP-M4-fuentes` (con la tabla de fuentes de `calculos.md`), `DTP-M4-reclasificar` y `DTP-RESP-metodo`.
   - M5, el diagnóstico de fases: `DTP-M5-plan`, `DTP-M5-peligro`, `DTP-M5-cronologia`, `DTP-M5-contraste`, `DTP-M5-rama-jugada`, `DTP-M5-rama-diferencia-numerica`, `DTP-M5-volumen-conversion`, `DTP-M5-volumen-en-area`, `DTP-M5-contra-lo-concedido`, `DTP-M5-penales-xg`, `DTP-M5-sin-stats`, `DTP-M5-rearme`, `DTP-M5-rehacer-tardio` y `DTP-M5-pregunta-fallida`.
   - El chequeo de MECANISMO-ABIERTO (`DTP-M5-chequeo-mecanismo`) pregunta si hubo dos goles del mismo mecanismo y aplica `DTP-MEC-activacion`, `DTP-MEC-nombrar`, `DTP-MEC-linea-repite`, `DTP-MEC-correccion`, `DTP-MEC-sin-mecanica`, `DTP-MEC-regimen` y `DTP-MEC-reserva`.
   - El caso de la pregunta 6 se escribe con `DTP-CHK-p6-caso-cierre`, `DTP-CHK-p6-numerica`, `DTP-CHK-p6-tipo` y `DTP-CHK-p6-arquero`, y el cierre aplica además `DTP-CHK-p6-sostener-no-arranque` y `DTP-CHK-improvisado-no-atacado`.
   - Los candidatos abiertos no se tocan en el parte (`DTP-CAND-bloque`).

3. **M1, la lectura del XI.** El once se lee como declaración de intenciones (`DTP-M1-que-senala`), con `DTP-M1-xi-referencia`, `DTP-M1-once-probable-nivelC`, `DTP-M1-sistema-del-grid`, `DTP-M1-dos-variantes`, `DTP-M1-referencia-competicion`, `DTP-M1-roles-reasignados`, `DTP-M1-reconvertido-ataca`, `DTP-M1-via-expulsion`, `DTP-M1-vulnerabilidad`, `DTP-M1-forma-sin-balon`, `DTP-M1-minutos-compartidos` y la herencia del EFE (`DTP-INT-efe`).

4. **M2, el mapa de enfrentamiento.** Primero el choque de sistemas (`DTP-M2-choque-sistemas`) y los duelos: `DTP-M2-carriles`, `DTP-M2-sin-carriles`, `DTP-M2-mismatch-reconvertido`, `DTP-M2-piezas`, `DTP-M2-dos-capas` y `DTP-M2-rest-defense`. Después las vías de gol de los dos lados, que se recorren con los renglones de la lista de salida (`DTP-M2-viasGol-lista`) antes de depositar:
   - `DTP-M2-viasGol-renglon1`, `-renglon2-origen`, `-renglon2-materia`, `-renglon3`, `-renglon4`, `-renglon4-presion`, `-renglon5`, `-renglon6`, `-renglon7`, `-renglon8`, `-renglon9`, `-renglon10-fuente` y `-renglon10-lista`; el renglón 11, la vía de expulsión, sale de `DTP-M1-via-expulsion`.
   - Junto a ellos van `DTP-M2-viasGol-arquero`, `DTP-M2-banco-no-en-xi`, `DTP-M2-banco-sin-minuto`, `DTP-M2-viasGol-forma` y el mecanismo heredado del rival (`DTP-MEC-efecto`).

5. **El checklist del bloque rival.** Se responden las seis preguntas de `DTP-CHK-tabla` (en `calculos.md`) con `DTP-CHK-p1-modelo`, `DTP-CHK-p4-cambios`, `DTP-CHK-p5-plan`, `DTP-CHK-p6-linea`, `DTP-CHK-p6-reciente` y `DTP-CHK-p6-sede`. La clase y la vida útil las calcula el backend (`DTP-CHK-recuento`); `DTP-CHK-vida-util-techo` dice cómo se lee la del improvisado.

6. **La posesión por rama.** `DTP-POS-nunca-suelto`, `DTP-POS-ramas`, `DTP-POS-referencia`, `DTP-POS-perfil-rival`, `DTP-POS-sin-referencia` y `DTP-POS-organizador`.

7. **El veredicto por rama.** `DTP-M2-veredicto-ramas`, con `DTP-M2-rama-cita-renglones`, `DTP-M2-rama-sin-via`, `DTP-M2-favorable-quien-remata`, `DTP-M2-ceder-no-es-senal`, `DTP-M2-cuanto-concede`, `DTP-M2-condicion-contrario`, `DTP-M2-via-sobrevive-cambios`, `DTP-M2-rama-uno-menos` y `DTP-M2-espejo-favorable`.

8. **M3, el plan por fases.** `DTP-M3-tramos` y `DTP-M3-rearme`. La matriz clásica se arma solo si el usuario la pide (`DTP-M3-matriz`).

9. **M6, los moduladores.** `DTP-M6-rotacion`, `DTP-M6-fatiga`, `DTP-M6-ausencias`, `DTP-M6-reconstruccion` y `DTP-M6-primera-fecha`.

10. **Con el once oficial.** El modo `rehacer` aplica `DTP-M2-rehacer`, `ENC-R-nombre`, `ENC-R-banco-hoja` y `ENC-R-cierre-intacto`, en el bloque marcado y siempre también en el del rival.

11. **Herencia y entrega.** Lo que el TDE hereda del DTP lo calcula el backend (`DTP-INT-tde`). En la app, el DTP se deposita como `dtp.bloques[]` en el parte, en español (`DTP-INT-idioma`), y la cadena la lleva la app (`DTP-REG-registro`). Fuera de la corrida rigen el reporte escrito (`DTP-SAL-reporte`), el dashboard (`DTP-SAL-dashboard`) y el ofrecimiento del paso siguiente (`DTP-INT-matriz-timeline`).
