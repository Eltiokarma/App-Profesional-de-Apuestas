---
name: efe-clasificador
description: Rúbrica del EFE (Estado de Formación de Equipo) del sistema SAD, en fichas con id. Se usa en cada parte pre-partido para puntuar los bloques A a E, leer la tabla F1, el bloque F, el calendario G y el matchup H de los dos equipos, declarar las alertas y escribir la caja de sensibilidad, y en el veredicto para citar la ficha que se aplicó.
disable-model-invocation: true
---

# EFE: el estado de formación de cada equipo

El EFE mide cuánto creerle a la K de cada equipo en este partido. Puntúa cinco bloques
estructurales (A, el DT; B, el plantel; C, las K; D, el sistema y la reacción; E, los
resultados), y la app los pondera en un porcentaje que clasifica al equipo como FORMADO, EN
FORMACIÓN o SIN FORMACIÓN. Tres bloques más no suman, pero cambian la lectura de la fecha:
F, la disponibilidad del día; G, el calendario, y H, el matchup táctico. Las alertas bajan
al DTP, al TDE y a la matriz.

Las reglas viven en `reglas.yaml`, una por ficha. Este archivo da los principios y el orden
de trabajo, y nombra las fichas por id sin repetir su texto. Lo que calcula la app está en
`calculos.md` y no se rehace a mano; las versiones y lo retirado están en `HISTORIAL.md`, que
no se carga para analizar, y los candidatos abiertos, en `candidatos.yaml`, que solo lee el
veredicto.

## Los principios

- `EFE-P-pre-ciego`: todo se declara antes del pitazo; lo de después va marcado y no calibra.
- `EFE-P-sin-dato`: «sin dato» es una respuesta válida y abre la caja; nada se estima para rellenar.
- `EFE-P-contradicciones`: dos fuentes que no coinciden se escriben las dos.
- `EFE-P-no-sobreescribir`: lo declarado no se reescribe para que cuadre.
- `EFE-P-confianza-no-ganador`: el porcentaje dice cuánto creerle a la K, no quién gana.
- `EFE-P-amplia-rango`: lo que la K no ve amplía el rango y no mueve el centro.
- `EFE-P-continuidad-no-via`: continuidad o ausencia no es vía de gol; la vía la fija el DTP.
- `EFE-P-condicion`: toda serie se lee en la condición del partido y dice sus casos.
- `EFE-P-rol-temporada`: el rol sale de la temporada, no de la fama ni de la última fecha.
- `EFE-P-once-manda`: con el once oficial, todo lo condicionado se rehace sobre la hoja.

## El método

1. **Reunir el insumo.** Primero se lee el expediente de la app: `f1`, `bancoProbable`,
   `dt`, el calendario y lo que ya calculan el TDE y el DTP. Después se busca en la prensa
   solo lo que la base no tiene, que es el DT de esta semana, las bajas, el once probable,
   el contrato y el mercado de pases. En un partido peruano se usan las fuentes de
   `CW-9-fuentes-peru`. No se puntúa de memoria: se consultan las fichas que el partido
   dispara.

2. **Mirar la categoría antes de puntuar.** Cada equipo responde las cuatro preguntas de
   `EFEDASH-0bis-categoria`. Según lo que salga, entran `EFE-AL-RKT2`,
   `EFEDASH-2-E-cuarentena`, `EFE-C-excluir` y `EFEDASH-0bis-fecha-1`.

3. **Fijar el DT y puntuar el bloque A.** Quién dirige sale de `CW-4-dt-red-manda`,
   `CW-4-dt-base-fiable` y `CW-4-dt-sin-establecer`, y se puntúa sobre el banco que dirige
   (`EFE-A-banco-que-dirige`), con la fecha de `EFEDASH-1-asuncion-efectiva`. T.54 se revisa
   en los dos lados (`EFE-AL-T54`, `EFE-AL-T54B`); si está activa, rigen
   `EFE-AL-T54-heredado`, `EFE-AL-T54-corte`, `EFE-AL-T54-no-derrota`,
   `EFE-AL-T54-interino-repite` y `EFE-AL-T54-serie-corta`, y con un DT de dos partidos o
   menos, `EFE-F4-t54-nivel-c` y `EFE-F4-d1-condicionado`.

4. **Armar la tabla F1.** La tabla parte de `GET …/f1/{id}` (`EFE-F1-decisivo`,
   `CW-4-f1-una-fila`) y lleva a los candidatos al puesto, a los rotables y a todo nombre de
   la prosa (`EFE-F1-candidatos-puesto`, `EFE-F1-rotables-rama`, `EFE-F1-nombrados-prosa`,
   `EFE-F1-banco-probable`). El estado de cada baja sigue la jerarquía de fuentes:
   `EFE-F1-jerarquia-fuentes`, `EFE-F1-fuentes-fecha`, `EFE-F1-vuelta-agregador`,
   `EFE-F1-api-nivel4`, `EFE-F1-roja-base`, `EFE-F1-amarillas`,
   `EFE-F1-convocatoria-prensa` y `EFE-F1-redaccion`. Los roles y los pesos los sugiere la
   app (`calculos.md`, EFE-F1-tabla).

5. **Si todavía no hay once.** El bloque F queda congelado con sus ramas
   (`EFE-F-sin-xi`, `EFE-F-congelado`), y se carga el XI de referencia
   (`EFE-F-xi-referencia`) con su nivel de dato (`EFEDASH-0bis-once-nivel-c`,
   `EFE-F4-once-api-nivel-b`). Si el calendario es exigente o hay un hecho, se abre la rama
   «once alternativo»: `EFE-F4-rama-calendario`, `EFE-F4-rama-dos-lados-copa`,
   `EFE-F4-rama-por-hecho`, `EFE-F4-rama-tres-cosas`, `EFE-F4-rotables-lineas` y
   `EFE-F4-contraargumento`.

6. **Puntuar B a E.** El banco se lee con `EFE-B5-por-lo-que-entra`, `EFE-B5-por-rol`,
   `EFE-B5-F4-separados`, `EFE-B5-dt-nuevo-rota`, `EFE-B5-un-partido`,
   `EFE-B5-banco-corto`, `EFE-B5-condicionado` y `EFE-B5-no-compensa-F3`. El arco, con las
   fichas `EFE-B6-*`. Las series de C, D y E se leen en su condición, con `EFE-C4-condicion`,
   `EFE-C4-nota-casos`, las fichas `EFE-D3-*` y las fichas `EFE-E-*`. Se mandan los
   sub-scores crudos y `d3`: el ponderado, el porcentaje y la clasificación los calcula la
   app (`calculos.md`, EFE-PUNT-formula).

7. **Leer el bloque F que calcula la app.** El IP, las zonas, la F3 y F4 vienen calculados.
   El analista escribe la lectura: `EFE-F2a-cualitativo`, `EFE-F2b-recambio`,
   `EFE-F2b-zona-rol`, `EFE-F3-genera`, `EFE-F3-mid-eje`, `EFE-F3-anuncia-zona`,
   `EFE-F3-cubierta-oficio`, `EFE-F3-segunda-linea`, `EFE-F3-quien-cubre`,
   `EFE-F3-rol-del-dia`, `EFE-F3-otra-base` y `EFE-F4-rotacion-elegida`. Después recorre F5
   (`EFE-F5-factor-x`, `EFE-F5-barrido`).

8. **Recorrer todas las alertas, en los dos equipos y solo con códigos que existen.** Del
   arco, `EFE-AL-GK-DOWNGRADE` y `EFE-AL-GK-FALLA-ACTIVA`; de la línea,
   `EFE-AL-EJE-DEBUTANTE`, `EFE-AL-EJE-condicional` y `EFE-AL-EJE-anuncia`; de los
   emergentes, `EFE-AL-FACTOR-X` y `EFEDASH-1-GOLEADOR-AL-BANCO`, y del rival,
   `EFE-AL-G-ASCENDIDO`, `EFE-AL-G-SORPRESA`, `EFE-AL-G-BLOQUE`, `EFEDASH-1-H2c-bloque` y
   `EFEDASH-4-bloque-no-probado`. COLAPSO EN CASCADA la calcula la app desde `d3`.

9. **Escribir G y H.** El mapa y las etiquetas del calendario vienen de la app; el analista
   agrega `EFE-G3-diagnostico`, `EFE-G-modificador`, `EFEDASH-1-tramo-trampa` y, en copa,
   `EFEDASH-N-copa-confianza`. El matchup sigue `EFE-H1-perfil`, `EFE-H2-indicadores`,
   `EFE-H-caja-rama`, `EFE-H-zona-critica` y `EFE-H-modificador`.

10. **Cerrar.** La caja de sensibilidad se arma con `EFE-CAJA-sensibilidad`. La brecha entre
    los dos se lee con `EFE-PUNT-misma-base` y `EFE-PUNT-brecha-ordena`, y el cierre es el
    párrafo de `EFE-DN-parrafo`. Lo que el EFE entrega a la lectura y a la matriz sigue
    `EFEDASH-5-lectura`, `EFEDASH-6-matriz`, `EFEDASH-6-goleada`, `EFEDASH-6-principios`,
    `EFEDASH-6-sesgos` y `EFEDASH-6-disciplina-33`.

11. **Con el once oficial, rehacer en orden fijo.** El orden es el de
    `EFE-F1-orden-rehacer`: primero `EFE-F1-once-titulares-fila`, después las bajas de la
    hoja, B6 (`EFE-B6-rehace-con-once`), EJE-DEBUTANTE sobre el grid (`EFE-AL-EJE-grid`), B y
    F (`EFE-F1-recomputo`) y al final D1 y H. Se aplican también `EFE-F1-grid`,
    `EFE-F1-once-tardio`, `EFE-F1-hoja-incompleta` y `EFE-F1-tf-sin-parte`.

12. **En el veredicto.** Se citan las fichas que dispararon. Además rigen
    `EFE-AL-COLAPSO-cuando`, `EFE-F4-h-no-verificado` (el empate técnico cumplido en el veredicto: `ENC-V-empate-tecnico` de veredicto-sad),
    `ENC-V-banco-dt` y `EFEDASH-candidatos`. Una lección «mal aplicada» no cambia el texto
    de la ficha: va a un campo, a un dato o al recibo.

Las alertas emitidas bajan al diagnóstico táctico y al Teorema del Echado, y el bloque H
condiciona la lectura táctica. El EFE dice cuánto creerle a cada K; no elige ganador ni
mueve el 1X2 por su cuenta.

Los pasos vienen de estas entradas del inventario: `EFE-MET-1-rubrica`, `EFE-MET-2-investigar`
y `EFEDASH-1-recopilar` (paso 1), `EFE-MET-3-bloques` y `EFE-MET-4-porcentaje` (paso 6),
`EFE-MET-5-alertas` (paso 8), `EFE-MET-6-diagnostico` (paso 10), `EFE-MET-8-sin-xi`
(paso 5), `EFE-MET-9-rehacer` (paso 11) y `EFE-MET-7-arrastre` (el párrafo final).
