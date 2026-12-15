---
name: teorema-del-echado
description: Rúbrica del Teorema del Echado (TDE) del sistema SAD, en fichas con id. Se usa en cada parte pre-partido para leer el riesgo del tramo final de cada equipo por sus dos vías, la echada y la sobreexposición, con el IE, el ISE, la causa modal, la ventana de 15 minutos y las ramas por marcador, y en el veredicto para citar la ficha que se aplicó.
disable-model-invocation: true
---

# TDE: el riesgo del tramo final por sus dos vías

El TDE lee cómo puede caerse un equipo en el tramo final de un partido. La echada es replegar
las líneas sin controlar el repliegue, con riesgo de partirse y conceder; la sobreexposición
es no replegar cuando correspondía y conceder de contragolpe. La app calcula el Índice de
Echada (IE) sobre cuatro bloques ponderados con tres compuertas, y en paralelo el Índice de
Sobreexposición (ISE); el analista investiga lo que la base no tiene, declara la causa modal
entre seis tipos, la ventana de 15 minutos y las ramas por marcador, y fija el falsador antes
del pitazo. El TDE no da probabilidades ni dice quién gana: avisa por dónde puede caerse cada
equipo y cuándo no conviene apostar por él.

Las reglas viven en `reglas.yaml`, una por ficha. Este archivo da los principios y el orden
de trabajo, y nombra las fichas por id sin repetir su texto. Lo que calcula la app está en
`calculos.md` y no se rehace a mano; las versiones y lo retirado están en `HISTORIAL.md`, que
no se carga para analizar, y los candidatos abiertos, en `candidatos.yaml`, que solo lee el
veredicto.

## Los principios

- `TDE-T-echada-no-es-bloque-bajo`: replegarse con orden es un plan; la echada es perder el control del repliegue.
- `TDE-D8-dos-vias-siempre`: el IE y el ISE se emiten siempre juntos, para los dos equipos.
- `TDE-D20-sin-probabilidad`: el TDE da índices, bandas y ventanas, nunca un porcentaje de que ocurra.
- `TDE-D1-hipotesis-fechada`: cada lectura es una hipótesis con fecha, falsable por un hecho observable.
- `TDE-D5-varianza`: un gol tardío aislado no prueba ni tumba el método; se juzga en la serie.
- `TDE-D6-no-identidad`: la fama de «equipo que se echa» no puntúa; puntúa lo de esta fecha.
- `TDE-D10-numero-manda`: si el texto y el número dicen cosas distintas, se corrige el texto o se declara el desacuerdo.
- `TDE-D2-anti-hindsight`: lo declarado antes del partido no se reescribe para que cuadre con el resultado.
- `TDE-D14-interaccion-sin-coeficiente`: lo que interactúa se escribe en palabras; no se inventa un coeficiente.
- `TDE-D29-gol-del-partido`: el veredicto mira el gol que decidió el tramo, no el marcador final.
- `TDE-PLA-B-leccion`: cada cierre deja una lección con su ficha y su caso, o dice que no la hubo.

## El método

1. **Leer las referencias y la ficha mínima.** Antes de investigar se leen las referencias
   de `TDE-P0-referencias` y el expediente que arma la app con los campos de
   `TDE-IE-FICHAMIN-campos`. Rigen `TDE-P0b-ficha-minima`, `TDE-P0b-trampas-motor`,
   `TDE-D47-mu-sin-localia` y `TDE-D33-contradiccion-mueve-numero`. En la primera fecha de
   un torneo entran `TDE-P0b-fecha1` y `TDE-IE-FECHA1-proxy`. Un cambio de DT, un evento del
   plantel o un once que todavía no es oficial se tratan con `TDE-D30-cambio-dt`,
   `TDE-D28-evento-plantel`, `TDE-D55-once-probable-nivel-c` y `TDE-D13-cond-no-es-pre`.

2. **Heredar del EFE y del DTP.** Lo que ya fijaron los otros skills no se vuelve a
   investigar: `TDE-P1-heredar-efe-dtp`, `ENC-R-herencia` y `ENC-R-tipologia`. Lo que no se
   puede calcular se declara con `CW-4-tde-nocalculables`, y el μ del partido entra solo por
   la vía de `TDE-INT-mu-partido-unica-via`.

3. **Investigar y puntuar el IE.** La búsqueda sigue `TDE-P1-investigar`. El bloque F se
   lee con `TDE-D12-tendencia-gap`, `TDE-D18-objetivo-por-tabla`, `TDE-D25-d3-contexto`,
   `TDE-D48-bloque-no-probado`, `TDE-INT-gbloque-ise`, `TDE-D21-f2-motor`,
   `TDE-D36-rotacion-coordinacion`, `TDE-IE-F-f3` y `TDE-IE-F-f4`. El bloque C, con
   `TDE-IE-C-c1`, `TDE-IE-C-c2`, `TDE-IE-C-c3` y `TDE-IE-C-arquero-nuevo`. El bloque P, con
   `TDE-IE-P-p1a-no-perdedor`, `TDE-P1a-necesita-ganar`, `TDE-IE-P-p1b`, `TDE-IE-P-p1c`,
   `TDE-IE-P-p2`, `TDE-IE-P-p3`, `TDE-IE-COMP-3-p4`, `TDE-IE-P-motor-sin-datos`,
   `TDE-IE-P-umbral-030`, `TDE-IE-P-ventaja-inesperada` y `TDE-IE-P-especial-colapso`. El
   bloque S, con `TDE-D16-s1-titulares-base`, `TDE-IE-S-s1`, `TDE-IE-S-s2` y
   `TDE-IE-S-s3`. La caja de sensibilidad la arma la app (`TDE-D32-caja-sensibilidad`).

4. **Leer el ISE en la misma pasada.** Por `TDE-P2-ise-misma-pasada`, el ISE se lee con
   los mismos insumos: `TDE-IE-ISE-sob1`, `TDE-IE-ISE-sob2`, `TDE-IE-ISE-sob3`,
   `TDE-D18-sob1-necesidad`, `TDE-IE-ISE-asimetria` y `TDE-IE-ISE-interaccion`. La lectura
   conjunta pasa por `TDE-IE-ISE-advertencia-contaminacion`, `TDE-P2-advertencia-f`,
   `TDE-P2-fractura-cualitativa`, `TDE-P2-banda-5-7`, `TDE-D43-dual-anula` y
   `TDE-D50-relevancia-baja`.

5. **Fijar el tipo modal y la ventana.** Según `TDE-P3-tipo-modal-ventana` y
   `TDE-TIP-0-leer-ficha`, primero se elige el tipo y después la ventana
   (`TDE-IE-VEN-tipo-primero`, `TDE-IE-VEN-adelanto-s3`, `TDE-D37-ventana-via-que-manda`,
   `TDE-IE-ISE-ventana-sob`, `TDE-D56-inicio-regimen`, `TDE-D45-regimen-dual` y
   `TDE-PLA-A-tipo-ventana-perfil`). Cada tipo tiene su ficha: `TDE-TIP-VOL`, `TDE-TIP-FIS`,
   `TDE-TIP-SUP`, `TDE-TIP-PSI`, `TDE-TIP-NUM`, `TDE-TIP-SOB` y `TDE-TIP-FRACTURA`, con el
   vocabulario de `TDE-TIP-VOC-echarse-al-piso`. El añadido y la prórroga se leen con
   `TDE-D23-anadido`, `TDE-IE-ADD-sesgo-arbitral` y `TDE-D23-prorroga`.

6. **Declarar las ramas antes del pitazo.** Por `TDE-P4-declarar-antes`, cada rama queda
   escrita antes del partido y su fila se sella en el mismo turno
   (`TDE-D53-fila-mismo-turno`). Las ramas por marcador siguen `TDE-D44-cinco-ramas`,
   `TDE-D44-reasignacion-declarada`, `TDE-D44a-empate-posterior`, las fichas
   `TDE-D44b-…`, `TDE-D44c-ventana-relativa` y `TDE-D44f-si-iguala`. Una expulsión abre
   `TDE-D16-expulsion-desdoble`, `TDE-D16-cuenta-jugadores`,
   `TDE-D16-plantilla-siexpulsion`, `TDE-D16-roja-temprana-larga` y
   `TDE-D16-prorroga-ramas`. El ISE de cada rama y su pieza van con `TDE-D62-ise-de-rama`
   y las fichas `TDE-D63-…`; el desenlace, con las `TDE-D65-…` y las `TDE-D66-…`; el tramo,
   con `TDE-D64-rama-del-tramo`. Una rama que el partido deja sin uso se trata con
   `TDE-D24-rama-abandonada` y `TDE-D27-abandono-por-via`. El falsador sale de
   `TDE-P4-falsador-observable` y `TDE-PLA-A-falsador-por-via`. La salida mínima del parte
   es la de `TDE-IE-SAL-minima` y `TDE-P5-salida-inline`, y las contramedidas del rival se
   escriben según `TDE-INT-m3-contramedidas`.

7. **Cerrar en el veredicto.** El cierre sigue `TDE-P6-cierre` y `TDE-PLA-0-dos-bloques`:
   lo de después va marcado (`TDE-D31-post-resultado`), se separan las poblaciones
   (`TDE-D19-poblaciones`) y la retro se apoya en lo declarado (`TDE-D39-retro-traza-pre`).
   Rigen `TDE-D7-cierre-honesto`, `TDE-D9-ise-no-excusa`, `TDE-D4-posesion-no-control`,
   `TDE-D52-posesion-interaccion`, `TDE-D3-echada-no-es-derrota` y
   `TDE-D17-acierto-no-testeado`. Cómo salió el partido de la rama y por dónde llegó el gol
   se escribe con `TDE-D61-salidas-rama`, `TDE-D61-cobro-por-salida` y
   `TDE-D61-via-del-gol`; un fallo se clasifica con `TDE-D46-fallo-de-objeto`,
   `TDE-D57-hueco-que-decide` y `TDE-DET-firma-bloque`. La lección se deja con
   `TDE-PLA-B-cierre`, y la revisión de umbrales, con `TDE-CAL-umbrales-revision`.
