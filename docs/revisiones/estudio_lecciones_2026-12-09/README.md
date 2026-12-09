# Estudio de las lecciones pendientes — 09/12/2026 (paso 1 de la revisión)

> **Estado: DIAGNÓSTICO. No se modificó ningún skill.** Base: las 3.208
> lecciones `pendiente` de `GET /analisis/cowork/lecciones` (cohorte vigente
> c3-2026-09-23) bajadas el 09/12/2026 hacia las 13:00 UTC. TDE, DTP y EFE:
> partidos del 24/11 al 08/12, todos posteriores a TDE v0.1.28, DTP v1.10 y
> EFE v1.12. sad-analysis: del 21/11 al 08/12, con v4.7/v4.8 (no tuvo estudio
> el 24/11). Todas ciegas PRE (`acredita`); ninguna anterior al corte.

Mismo método que el 17/11 y el 24/11: cada lección se leyó entera y se
clasificó por su prosa, no por el veredicto del lado ni por la etiqueta de Jev.
Clases: `regla_sostuvo`, `mal_aplicada`, `regla_fallo`, `insumo`, `imprevisto`,
`otro_skill`, `no_dice`. La lectura se repartió en 20 tramos por fecha (sin
partir un partido); cada tramo tiene su detalle en
`estudio_<skill>.parteN.md` y la clasificación por lección está en
`clasif_<skill>.json` (en el orden de entrada; `regla`, `clase`,
`propuesta_corta`). Las cuentas de este README salen de esos JSON.

## 1. Por clase

| Skill | Lecciones | Partidos | sostuvo | mal aplicada | regla falló | insumo | imprevisto | no dice | otro skill |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| TDE v0.1.28 | 1.044 | 311 | 811 (78 %) | 125 | 58 | 4 | 1 | 43 | 2 |
| DTP v1.10 | 1.258 | 311 | 709 (56 %) | 328 | 186 | 20 | 1 | 14 | 0 |
| EFE v1.12 | 531 | 305 | 323 (61 %) | 104 | 41 | 6 | 2 | 51 | 4 |
| sad-analysis v4.8 | 375 | 258 | 184 (49 %) | 67 | 113 | 1 | 7 | 2 | 1 |

Sin copa nacional: TDE 726 / 107 / 47 / 4 / 1 / 39 / 2 · DTP 626 / 285 / 169 /
18 / 1 / 12 / 0 · EFE 287 / 88 / 40 / 4 / 1 / 47 / 4 · sad 155 / 58 / 98 / 1 /
7 / 2 / 0.

Contra el 24/11: TDE 75 → 78 % sostuvo, DTP 55 → 56 %, EFE 61 → 61 %. En el
DTP sigue habiendo casi 2 mal aplicadas por cada regla que falla (328 contra
186). **sad-analysis es el único skill donde la regla falla más de lo que se
aplica mal** (113 contra 67), y casi todo es la espina.

## 2. Por regla (las que más lecciones tienen)

Columnas: lecciones · partidos · sostuvo · mal aplicada · regla falló · resto.

**DTP**: M2 411 · 236 · 235 · 141 · 27 · 8 — M5 357 · 245 · 184 · 37 · **131** ·
5 — M3 101 · 94 · 46 · **48** · 2 · 5 — MECANISMO-ABIERTO 67 · 66 · 62 · 3 · 0 ·
2 — checklist del bloque 62 · 59 · 54 · 6 · 0 · 2 — M1 54 · 51 · 11 · **35** · 5 ·
3 — viasGol (todas sus formas) 69 · 49 · 40 · 24 · 3 · 2 — regla del estado de
marcador 13 · 12 · 1 · 12 · 0 · 0.

**TDE**: disciplina 44 197 · 174 · 158 · 19 · 17 · 3 — 61 175 · 158 · 170 · 0 ·
2 · 3 — 66 159 · 127 · 133 · 23 · 0 · 3 — 63 136 · 124 · 110 · 11 · 9 · 6 —
**65** 90 · 88 · 40 · **43** · 5 · 2 — 16 76 · 43 · 58 · 5 · 6 · 7 — 18 19 · 19 ·
10 · 8 · 1 · 0 — S1 14 · 13 · 6 · 7 · 0 · 1.

**EFE**: EJE-DEBUTANTE 145 · 132 · 77 · 20 · 9 · 39 — F3 (y «alerta F3») 98 · 96 ·
66 · 19 · 8 · 5 — B5 43 · 41 · 30 · 9 · 3 · 1 — B6 28 · 28 · 22 · 4 · 0 · 2 —
bloque B 26 · 23 · 19 · 5 · 2 · 0 — D3 19 · 18 · 10 · 1 · 4 · 4 — C4 11 · 10 · 9 ·
0 · 0 · 2 — rehacer con el once (varias formas) ~35 partidos, casi todo mal
aplicada.

**sad-analysis**: espina 143 · 124 · 49 · 16 · **76** · 2 — K 49 · 48 · 29 · 3 · 15 ·
2 — reventón 32 · 32 · 23 · 3 · 5 · 1 — DESCONFIAR 22 · 22 · 20 · 0 · 2 · 0 —
`entrar` 20 · 20 · 17 · 2 · 0 · 1 — marcador 17 · 17 · 3 · 9 · 5 · 0 — FAMILIA
16 · 16 · 11 · 3 · 0 · 2 — **descarte 14 · 14 · 0 · 13 · 1 · 0** — falsador 12 ·
12 · 4 · 8 · 0 · 0.

## 3. Lo que se aplicó el 24/11: ¿funcionó?

- **TDE v0.1.28, sí.** La vía del empate copiada del DTP rival renglón por
  renglón (66) se cumplió en casi todos los partidos de los siete tramos (19 de
  19, 11 de 11, 13 de 16, 14 de 15, 15 de 19, 19 de 20, ~15); lo que falla es la
  copia parcial, y en 3 partidos el empate fue justo del intérprete omitido. El
  relevo de la pieza del seguro (63) se sostuvo ~80 % (17/20, 12, 18/21, 17/21,
  18/24, 11/13). RELEVANCIA BAJA (50): 14 de 16. La disciplina 61 no tiene
  ninguna mal aplicada en 175.
- **DTP v1.10, el texto es correcto pero no se cumple.** «Figurar en otro renglón
  no saca a nadie de este» (renglón 6): mal aplicada en 6-7 partidos por tramo
  en los primeros tramos (PSV 1552240:a:4 la incumplió con el mismo Kostić del
  ejemplo); funcionó en el tramo 6 (Angeliño, Capixaba). El rearme del doble
  pivote / contenedor: **donde se escribió, se cumplió**; donde no (Fortuna,
  Osasuna, Atromitos, The Strongest, Once Caldas y otros), hubo gol en contra 3
  a 11 minutos después del cambio en la mayoría. «Cuánto concede mientras
  espera» casi no se escribe, y cuando se escribe dice qué concede, no cuánto.
- **EFE v1.12, a medias.** EJE-DEBUTANTE leída como volumen concedido (no como
  vía) ya se lee bien, y C4 con su condición se sostuvo 11 de 12. La nota
  «cubierta» de la F3 de ataque o medio casi no se escribe (9 + 5 partidos con
  la zona cubierta y la F3 sonando igual).
- **sad-analysis v4.7/v4.8.** `entrar` («dudo» / «noEntraria») y DESCONFIAR se
  cumplen y avisan: el elegido no ganó en ~34 de 38 lados donde la lección los
  nombra (muestra sesgada hacia los fallos: la tasa la mide el semáforo, no
  esto). Lo demás de la v4.7 (margen apretado, Sudamérica, perfil DC del rival,
  `separacionLiga`) casi no aparece en las lecciones: no se puso a prueba.

## 4. Lo que se repite (≥ 3 partidos)

### Transversal — para la app antes que para el texto

Por tercera revisión seguida, lo que más se repite es **no cumplir una regla
ya escrita**, y lo que lo arregló antes fue darle el dato a la corrida, no
repetir el texto.

1. **El rehacer con el once sigue a medias y empeoró en el EFE**: 15 + 20 + 5
   partidos (14 el 24/11) con B y F sin recomputar, EJE-DEBUTANTE sin cerrar,
   B5 y H sin releer, rehacer de un solo lado; en el TDE, titulares nombrados
   como banco o relevo (5 partidos); en el DTP, piezas fuera de la hoja que
   siguen en duelos y checklist. **El freno del recibo decidido el 24/11 (§5.2
   de aquel README) no se hizo**: EFE-RECOMPUTO-PENDIENTE y FUERA-EN-LA-HOJA
   siguen como `tipo: dato` en `backend/analisis/parte.py` y el depósito entra
   igual.
2. **`parejasNuevas` sobre el once oficial** (EFE EJE-DEBUTANTE): 7 + 5 + 8
   partidos con la línea nueva a la vista y sin alerta;
   `alertas_condicionales_con_once` solo relee las declaradas.
3. **TDE 65, el hecho del desenlace**: 43 mal aplicadas en ~40 partidos (la
   regla más incumplida del TDE). La rama queda `abierto` con el hecho ya en el
   parte (banco con cambios por hacer → `rescata`; DTP desfavorable, seguro
   «sin» o bloque improvisado → `se_rompe`). Propuesto: un aviso en el recibo
   (el A4 de la v0.1.28, pendiente). Ojo: la lección ve el desenlace; antes de
   volverlo defecto, medir el condicional contra `abierto` (Real Madrid: el
   banco no rescató).
4. **DTP M3, quién queda de seguro tras el rearme**: 48 mal aplicadas en ~40
   partidos. Pide un campo por rama y cruzarlo con la caja del EFE.
5. **Vía de expulsión con toda la línea y sus amarillas** (DTP M1 35 mal
   aplicadas; TDE S1 7): en Palestino, dos partes seguidos. Mismo pedido que el
   24/11.
6. **Referencias de volumen y posesión por sede, con DT y `n`** (DTP, 7 + 9 + 5
   partidos): mismo pedido que el 24/11, sin hacer.
7. **El veredicto que contradice su propia condición** (DTP «regla del estado
   de marcador» 12 de 13 mal aplicadas, 7 + 5 partidos): que el recibo frene.
8. **Eliminatorias**: las ramas del TDE no leen el global de la llave (6
   partidos: Atlas, Toluca, Monterrey, Universitario, Cartagena…). `tde/{id}`
   podría traer el estado de la llave (`backend/eliminatoria.py`).
9. **El renglón de `viasGol` cruzado con el grid** (DTP, ~20 partidos entre
   renglón 6 y los demás): la app puede avisar cuando un titular de ataque o
   medio no figura en ningún renglón.

### DTP v1.11 (texto)

- **M5 sigue siendo la única regla que falla en volumen**: 131 `regla_fallo`
  de 357 (24/11: 50 de 119; misma proporción). Mayoría NEUTRO que el volumen
  resolvió, pero en la segunda mitad aparece la subestimación (12 contra 8 en un
  tramo) y los dos lados NEUTRO con uno que dominó (4 partidos, espejo de «dos
  FAVORABLE se contradicen»). **La banda de «parejo» es un número: va a medir.**
- Extender «figurar en otro renglón no saca a nadie de este» a **toda la lista
  de salida** (centradores, media distancia, penales, pelota sucia; 5-6
  partidos con el autor fuera de su renglón).
- La media distancia como «vía principal» choca con «el volumen se cuenta donde
  se remata» (4 partidos): aclarar.
- Penales: con el primero en cancha pateó otro (3); lanzador de pelota parada
  distinto del escrito (3).
- «Manda la condición si el parte la sostiene con un hecho nombrado»: llega a 3
  casos (Fluminense, Once Caldas…). La línea menos favorable sigue partida.
- La vía que depende de una pieza que sale necesita su heredero también con el
  partido igualado (Bologna, Kortrijk, Köln).
- Copas: las corridas de copa incumplen el doble (36 % mal aplicadas contra 19
  % en liga, tramo 5).

### TDE v0.1.29 (texto)

- **65**: aclarar si el hecho obliga a salir de `abierto` o solo lo permite, y
  que el desenlace se escribe «rescata si…» con la condición.
- **63**: el seguro es más que el pivote (lateral, centrales, doble pivote
  rotado: 4 partidos); el cierre lee la línea entera del cambio y nombra un
  segundo relevo si el primero ya se usó; la zaga rearmada rompe el seguro (3).
- **44 (b)**: el antecedente que no coincide sigue eligiendo tipología (3); la
  rama contra el M3 del DTP del mismo equipo sin decir cuál manda (3, y pasó lo
  del M3); «sigue atacando» por defecto: 8 a favor, 4 en contra (dos son
  obligados de tabla, no favoritos) → medir por tipo de equipo.
- **61**: equipos que concedieron sin que se disparara el gatillo escrito (3):
  la 61 lo cobra contra la rama; aclarar.
- `sob1` 0,5 subestimó al que persigue con el banco ofensivo (3) y ventajas de
  dos goles perdidas (3): candidatos a medir.

### EFE v1.13 (texto)

- **COLAPSO**: la rúbrica se contradice (línea ~585 «no romperse» contra ~595
  «no lo afirma»): alinear sin tocar números.
- **F3 de ATK/MID con la zona cubierta**: la cláusula existe y no se escribe;
  más que texto, que la app la sugiera.
- D3 ❌ que recuperó el empate o remontó (3 partidos); la reducción por zona
  que exagera la pérdida cuando el relevo ya tenía rodaje (3).
- EJE-DEBUTANTE: la condición «3 de 4» dejó pasar una pareja central nueva
  (Colo Colo); 7 partidos con la línea confirmada atacada que concedió poco →
  candidato a medir, no a cambiar.

### sad-analysis v4.9 (texto)

- **La espina** (76 `regla_fallo` de 143): no falla la regla, falla el
  **hecho**. «Sigue» con un hecho de la lista acertó 5 de 15: funciona con
  reserva, rotación o baja de nivel A confirmadas; falla con 0,6-0,9 de nivel o
  con bajas genéricas. La diferencia de nivel como hecho para «sigue» en el
  extremo: 7 fallaron, 3 se sostuvieron. Los dos perfiles DC alineados como
  hecho para `cero`: 5 partidos, en 4 ganó la visita, y (a) contradice a 6-B.
  El premio al empate de la llave como hecho para `cero`: 4 de 4 fallaron. La
  espina que lee el corte y la racha siguió (19 lecciones, 17 partidos) choca
  con 1.7 (a) («el riesgo es freno, no lado»). **Todo esto es la lista de
  hechos y sus umbrales: va a medir con backtest, no se cambia por lecciones.**
- **Coherencia entre las dos espinas**: en 5 de 5 partidos se leyó «al otro
  signo» en los dos lados (se excluyen): regla de texto y chequeo del recibo.
- **Descarte** (13 de 14 mal aplicadas): el empate se descarta por intención o
  por volumen, razones que no son hechos (8 partidos). Aclarar y que el recibo
  pida el hecho.
- **Falsador** (8 de 12 mal aplicadas): falta la vía propia del favorito (no
  convierte, error en la salida); sigue escribiéndose como lista de nombres.
- Choque `entrar` contra 6-F en PSG 1635703:a:7 (nombrar las alertas contra no
  repetirlas como motivo): aclarar.

## 5. Incidencias de la app

1. **El freno del recibo (24/11) no está hecho** (§4.1): verificado en el código
   (`tipo: "dato"` en FUERA-EN-LA-HOJA y EFE-RECOMPUTO-PENDIENTE).
2. **ESPINA-SIGUE-EN-EXTREMO**: el texto del aviso en `backend/analisis/parte.py`
   ofrece «cero» como salida y, según el tramo 1 de sad, la regla (g) lo
   prohíbe; Rubio Ñu 1632067:a:4 fue a cero así. A verificar contra el SKILL.
3. **Identidad**: Tomás y Tiago Palacios fundidos en uno (1647178) →
   `backend/identidad.py` con su test.
4. **DT cruzado o equivocado**: Racing–Liverpool Montevideo 1651250 (DT de los
   dos lados invertidos), ADO–Utrecht, Real Ávila 1651676, Atlético Paso–Sevilla
   1651661 (la cuarentena cae en los dos lados aunque el aviso nombra uno).
5. **Grid corregido después del pitazo**: sigue siendo el insumo dominante del
   DTP (6 partidos en un tramo). El veredicto no lo distingue.
6. **Jev volvió a etiquetar** (el crédito se recargó), pero poco y mal: 4 de 87
   lados fallados en sad, 8 de 160 en un tramo del DTP; y la mitad de sus
   `lectura` caen en lecciones donde la regla se sostuvo (10 de 19 en el TDE
   tramo 4). Se mantiene la propuesta del 24/11: que el veredicto declare su
   clase.
7. Táchira–Carabobo cerró el M5 con xG de prensa y la ficha sin estadísticas;
   dos partidos del 06/12 sin rehacer con el once oficial.

## 6. Candidatos a medir (números: sin backtest no entran)

Banda de «parejo» del M5 · espina: umbral de nivel para «sigue» en el extremo,
perfiles DC alineados y premio de la llave como hechos para `cero` · TDE 65:
condicional contra `abierto` · `sob1` 0,5 del que persigue con banco ofensivo ·
«sigue atacando» por tipo de equipo · doble golpe (7 partidos con los del 24/11)
· defecto por quien persigue (4 a 0) · «seguro roto» anuncia concesión (5 a 4) ·
EJE-DEBUTANTE confirmada que concede poco · los cinco candidatos del semáforo
(DEUDA 41) siguen su propio conteo.

## 7. Decisiones para el usuario

1. **El recibo que frena** (por tercera vez): pasar EFE-RECOMPUTO-PENDIENTE y
   FUERA-EN-LA-HOJA a bloqueo del depósito rehecho; sumar el veredicto del DTP
   que contradice su condición, el descarte sin hecho y las dos espinas «al otro
   signo». Es lo que más lecciones evitaría.
2. **Los datos para la corrida**: `parejasNuevas` sobre el once oficial, la
   llave en `tde/{id}`, volumen y posesión por sede, la línea con sus
   amarillas, el aviso de la 65 y el cruce renglón–grid.
3. **Paso 2**: redactar TDE v0.1.29, DTP v1.11, EFE v1.13 y sad-analysis v4.9
   con lo del §4. Son aclaraciones; ningún número se mueve sin backtest.
4. **Paso 3**: con lo aprobado, cerrar con 🔑 las 3.208 lecciones
   (`cerrar-anteriores` tras subir las versiones nuevas y mover `CORTE_VERSION`).
