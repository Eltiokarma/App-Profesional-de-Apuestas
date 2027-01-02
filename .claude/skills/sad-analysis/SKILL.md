---
name: sad-analysis
description: Síntesis del sistema SAD para el análisis pre-partido. Lee las K y las burbujas de cada equipo (la espina y el reventón), la Regresión al Nivel y el mercado, y arma el 1X2 ciego, el pronóstico con sus tres fuentes, el marcador, el falsador, el juicio de entrar y la conclusión del parte.
---

# sad-analysis

## Qué es

Es el skill de la síntesis. El EFE, el TDE y el DTP describen el partido; este
skill lee las constantes K de cada equipo (la espina y el reventón de su
burbuja), la Regresión al Nivel y el mercado, y con eso escribe la lectura SAD y
el pronóstico del parte: el 1X2 ciego antes de la cuota, las dos lecturas del
1X2 con sus tres fuentes a la vista, el marcador, el falsador, el juicio de
entrar y la conclusión: a dónde ir, dicho en claro y sin porcentaje. Se busca acertar más con el elegido y saber cuándo no apostar, nunca
sacarle valor a la casa. Las reglas están en `reglas.yaml` como fichas con id:
este archivo dice en qué orden se consultan y no repite su texto. Lo que calcula
la app está en `calculos.md`, y `HISTORIAL.md` no se carga para analizar.

## Los principios

Valen en todo partido y no tienen disparador. El texto entero está en `reglas.yaml`.

- **SAD-P-solo-dato**: solo se usa lo que tiene motor o dato en la app.
- **SAD-P-k60-lectura**: las K pesan el 60 % de la lectura de cada equipo, no el número del 1X2.
- **SAD-P-numero-mercado**: el número del 1X2 sigue al mercado salvo un dato de este partido con su cifra; se busca acierto, no valor.
- **SAD-P-disciplina33**: ninguna contradicción se resuelve en silencio; se mueve el número o se publican los dos.
- **SAD-P-hecho-del-partido**: ir contra la tarjeta, el riesgo, el extremo o el mercado pide un hecho de este partido.
- **SAD-P-riesgo-freno**: el riesgo del reventón es una tasa que frena la carga; no elige el lado.
- **SAD-P-confianza-no-numero**: las alertas mueven la confianza y la carga, no el número.
- **SAD-P-ley9**: el nivel decide la dinámica, no el nombre ni la reputación del rival.
- **SAD-P-no-copiar**: lo que calcula la app no se copia ni se cuenta a mano.
- **SAD-P-once-oficial**: lo que dependía del once probable se rehace con el oficial.

## El método

Los pasos siguen la jerarquía de SAD-M-jerarquia: primero el prefiltro de la
Ley 4, después la lectura de cada equipo, el pronóstico con sus tres fuentes y
las excepciones (SAD-J-k-calla, SAD-J-ley3-primaria). Cada paso nombra las
fichas que se consultan; la ficha dice cuándo aplica, qué se escribe y en qué
campo.

1. **Insumos y orden de lectura.** Se leen los datos de la API de la app, nunca
   un CSV (SAD-M-insumos). El orden protege contra el anclaje (SAD-M-orden): las
   K y las burbujas van antes que las cuotas, y si se vieron antes se declara
   SAD-0-anclaje.

2. **El 1X2 ciego.** Antes de ver la cuota se lee todo lo demás
   (CW-3b-leer-sin-cuota), se mira el espejo (CW-3b-espejo) y se sellan las dos
   lecturas una sola vez (CW-3b-dos-lecturas). El ciego es la lectura propia y
   no se acerca a la casa (CW-3b-no-acercar). Sin mercado a la vista rigen los
   pisos de SAD-AUD1-no-victoria y SAD-4-minimo-underdog.

3. **Prefiltro de la Ley 4.** Cada equipo va a su escenario del once
   (SAD-0.5-escenario), con SAD-0.5-mismo-xi, SAD-0.5-rotacion-copa,
   SAD-0.5-bajas-zona y SAD-0.5-rotacion-defensiva.

4. **Las K, con simetría** (SAD-M-paso1). La app entrega las constantes
   fusionadas y la historia anterior al partido (SAD-T-fusion,
   SAD-T-antitautologia, SAD-1A-extraccion en `calculos.md`). Se evalúan los
   gatillos por equipo y por constante (SAD-1B-*), se decide si K habla o calla
   (SAD-1F-k-calla) y se escribe la lectura K (SAD-1G-lectura-k), sin olvidar
   SAD-1A-divergencia-goles, SAD-1C-*, SAD-1H-anti-anclaje, SAD-T-ley9-reventon,
   SAD-T-descriptivas y SAD-PRO-revertir-k. Si el equipo juega una copa cerca,
   se lee la trayectoria (SAD-1.5-activacion, SAD-1.5-fases).

5. **La espina** (SAD-M-paso1.6). Se lee `espina/calibracion` y se escribe
   SAD-1.6-campo con los cuatro pasos: SAD-1.6-p1-tarjeta-fuerte,
   SAD-1.6-p2-hecho, SAD-1.6-p3-debil-skills (y SAD-1.6-p3-debil-condicion) y
   SAD-1.6-p4-pronostico. Las reglas que mandan sobre esos pasos son
   SAD-1.6a-cero-lista, SAD-1.6b-porque-direccion, SAD-1.6c-contra-tarjeta-hecho,
   SAD-1.6d-burbuja-un-partido, SAD-1.6e-*, SAD-1.6f-debiles-no-suman,
   SAD-1.6g-*, SAD-1.6h-* y SAD-1.6i-*. Un hecho vale solo si está en su lista
   cerrada y en su ámbito (SAD-1.6-espina-hecho-*); lo que no es hecho está en
   SAD-1.6-nohecho-*. Ir contra el riesgo se dice (SAD-1.6-contra-riesgo-dicho),
   y la espina puede ir contra el 1X2 (SAD-1.6-espina-contra-1x2).

6. **El reventón** (SAD-M-paso1.7). Se leen las burbujas de los dos y se
   escribe una línea por equipo (SAD-1.7-linea) con SAD-1.7a-* a SAD-1.7k-*.

7. **Auditoría 1 y doble oportunidad.** Se arma la hipótesis de no-victoria del
   favorito (SAD-AUD1-no-victoria, SAD-AUD-inversion) y se mira la doble
   oportunidad trampa (SAD-2-dc-trampa, SAD-2-cuota-inconsistente). Una
   combinada de favoritos se lee con SAD-L5-combinada.

8. **Goles y marcador** (SAD-M-paso3.5). Con la Ley 7 (SAD-3.5-ley7-ciclos) y
   los goles acotados (SAD-3.5-acotado-def), el marcador se elige dentro del
   acotado (SAD-3.5-dentro-acotado) con el resto de las fichas SAD-3.5-*.

9. **No-victoria y regresión** (SAD-M-paso5). Los factores de los dos equipos
   (SAD-4-factores, SAD-4-proporcional, SAD-4-simetria, SAD-4-minimo-underdog),
   la Regresión al Nivel (SAD-5-*, SAD-R-*) y la Ley 3 (SAD-5-ley3-*). El 1X2 del
   motor se copia tal cual (SAD-5-unxdos), y μ nunca es una λ de goles
   (SAD-PRO-poisson-mu, SAD-PRO-motor-suspendido).

10. **La síntesis** (SAD-M-paso6), en este orden:
    - las tres fuentes a la vista (SAD-6A-*, CW-4-vsmercado, CW-5-matriz-cuadra);
    - las dos lecturas del 1X2 (SAD-6B-probabilidades), el número del favorito
      (SAD-6B-favorito-mercado, SAD-6B-favorito-no-recorta), lo que no es dato
      (SAD-6B-nodato-*), los perfiles DC (SAD-6B-dc-*) y el descarte
      (SAD-6B-descarte);
    - el falsador (SAD-6C-*);
    - la lectura integrada (SAD-6D-*), que incluye la espina y el reventón de
      cada equipo (SAD-6D-espina-reventon), y el ensayo (CW-5-ensayo);
    - la copa nacional, si toca (SAD-6E-*);
    - el juicio de entrar (SAD-6F-*), sin usar lo medido que no es motivo
      (SAD-PRO-nomotivo y sus elementos);
    - la conclusión del parte (SAD-6G-*), lo último: gana X (con todo o no),
      X no gana, o no ir. Sin porcentaje, sin salir del número ni atarse a la
      cuota (SAD-6G-no-numero); si va contra el número, quedan los dos
      (SAD-6G-contra-numero). Con ella va la razón: en qué ficha se apoya, por
      qué vale hoy y qué se vería si se cumple (SAD-6G-razon). El historial de la ficha
      sirve para desconfiar de ella, no para elegirla (SAD-6G-historial).

11. **Auditoría 2** (SAD-M-aud2). Antes de concluir se responden sus diez
    preguntas: posición cómoda, todas las constantes, marcador en el acotado,
    mínimos, falsador, favorito en el mercado, espina con lectura propia,
    cláusulas, «sigue» contra el riesgo y entrar. Cuando exista el expediente de
    la etapa 3, la reemplaza la lista de fichas que disparan.

12. **El recibo** (SAD-M-recibo). En cada depósito se leen `faltan`, los
    rechazos y las alertas calculadas, y se corrige antes de cerrar.

13. **El veredicto.** Al cerrar un partido jugado se juzga la matriz
    (CW-VAL-escenario) y se explica cada otra burbuja cortada (CW-VAL-cortes).

Las referencias del skill viejo ya no se consultan (SAD-M-references): las
reglas de `ley_regresion_nivel.md` y `casos_referencia.md` son fichas, y las
suspendidas están en `HISTORIAL.md`.
