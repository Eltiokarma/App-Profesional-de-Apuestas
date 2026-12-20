# Etapa 5: los skills nuevos contra la línea de base (DEUDA 51)

Medido el 20/12/2026, entre las 12:30 y las 13:30 UTC, contra la API de
producción (`/health` → commit `67f62e7`) con el token acotado de Cowork. Los
números crudos están en `VERIFICACION.json`. El método es el de
`LINEA_DE_BASE.md`, con los mismos scripts (`medicion/`, que ahora corren
desde cualquier carpeta). Lo que la línea de base no podía medir porque no
existía —las fichas disparadas, la lección por `reglaId`, el GET de fichas— se
midió aparte, y está en las secciones 2 y 3.

## 0. La muestra, y por qué todavía no alcanza

Los skills nuevos rigen desde el 15/12 a las 03:18 UTC (`SUBIDA_VERSION`). La
ventana es la de los partidos del 15/12 al 20/12 por fecha UTC. El primer
parte es del 15/12 a las 15:02, así que ninguno se escribió con los skills
viejos.

| | Línea de base | Etapa 5 |
|---|---:|---:|
| Partes | 533 (30 días) | 112 (6 días) |
| Con veredicto | 525 | 74 |
| De copa nacional | 62 (11,6 %) | 48 (42,9 %) |
| Con ciego y resultado | 356 | 83 |
| Sin copas nacionales | 316 | 41 |

Hay dos problemas con la muestra. Es la quinta parte de la de base, y casi la
mitad son copas nacionales, porque en diciembre las ligas paran. Sin copas
quedan 41 partidos con ciego. Con eso, una diferencia de 10 puntos en una tasa
no se distingue del azar.

Hay además una confusión que la muestra no puede separar. Entre el 15/12 y hoy
entraron unos 30 PRs del mantenimiento que tocan el recibo, el escaneo y el
modo rehacer. Lo que cambió en los avisos es la suma de los skills nuevos y de
esos arreglos.

## 1. Lo que se repite de la línea de base

### 1.1 Las alertas `dato` del GET

Hay 4,36 alertas por parte (antes 4,21), y 5 partes sin ninguna (antes 11 de
533).

| Código | Base | Etapa 5 |
|---|---:|---:|
| EFE-EMPATE-TECNICO | 67,4 % | 66,1 % |
| DTP-REHACER | 58,9 % | 44,6 % |
| FAMILIA-RECORD | 46,5 % | 44,6 % |
| FUERA-EN-LA-HOJA | 45,4 % | 20,5 % |
| ESCALA-LIGAS | 14,8 % | 39,3 % |
| K-CERCA-EXTREMO | 22,1 % | 22,3 % |
| DT-DISCREPANCIA | 9,9 % | 18,8 % |
| EFE-RECOMPUTO-PENDIENTE | 11,8 % | 17,9 % |
| HUECO-DOBLE | 2,8 % | 11,6 % |
| VIAS-SIN-BANCO | 0,9 % | 9,8 % |
| DT-VS-BANCO | 1,5 % | 6,2 % |

ESCALA-LIGAS y DT-DISCREPANCIA suben por las copas: cruzan ligas de distinta
escala y equipos que rotan el banco. FUERA-EN-LA-HOJA y DTP-REHACER bajan.
Las dos tuvieron arreglos del mantenimiento esta semana (PRs 758, 763 y 766),
así que la baja no se le puede atribuir a los skills.

### 1.2 El recibo sellado

| | Base (526) | Etapa 5 (112) |
|---|---:|---:|
| Sin ninguna marca | 85,7 % | 42,9 % |
| Con algún `faltan` | 13,7 % | 54,5 % |
| Con algún `faltan` de un código que ya existía | — | 31,3 % |
| Con algún `faltan` de un código nuevo | — | 41,1 % |
| Con algún rechazo | 1,5 % | 10,7 % |

La mayor parte de la suba son avisos que nacieron en la etapa 3 y después:
FALSADOR-VOLUMEN-1X2 (17,9 %), DC-TRAMPA (10,7 %),
EJE-DEBUTANTE-SIN-DECLARAR (8,9 %), FALSADOR-SIN-ETIQUETA (6,2 %) y
TDE-RELEVO-FUERA-DEL-BANCO (5,4 %). Eso lo esperaba el plan.

Lo que no esperaba es que los códigos que ya existían también suban, del
13,7 % a lo sumo a un 31,3 %. Encabezan `tde.reasignacion.ventana` (8 %),
FUERA-EN-LA-HOJA (8 %) y DT-SIN-ANTIGUEDAD (4,5 %). Puede ser que los skills
nuevos escriban peor esos campos, o que el recibo se haya vuelto más exigente
con los arreglos de esta semana. Con esta medición no se sabe cuál de las dos.

DC-TRAMPA quedó medido: suena en el 10,7 % de los partes como `faltan`, y la
condición `dc_trampa` da verdadero en 90 de 112. El aviso de DEUDA 51 («va a
sonar en casi todos») se cumple para la condición, no para el aviso.

### 1.3 El rehacer

El 50,9 % de los partes tiene algún código que lo dispara (antes 75 %).
DTP-REHACER está en el 44,6 % (antes 58,9 %), y FUERA-EN-LA-HOJA en el 20,5 %
(antes 45,4 %). Vale la misma salvedad que en la sección 1.1.

### 1.4 El 1X2 ciego

| | n | El ciego | La casa | Ciego − casa |
|---|---:|---:|---:|---:|
| Base, todos | 353 | 51,3 % | 52,4 % | −1,1 |
| Etapa 5, todos | 81 | 54,3 % | 55,6 % | −1,3 |
| Base, sin copas nacionales | 313 | 50,5 % | 52,4 % | −1,9 |
| Etapa 5, sin copas nacionales | 40 | 45,0 % | 50,0 % | −5,0 |

El ciego eligió lo mismo que la casa en 76 de 81 partidos, y nunca eligió el
empate. Sigue pegado a la casa, como antes. La fila sin copas tiene 40
partidos y no dice nada todavía.

## 2. Las lecciones, ahora por ficha

La línea de base clasificó las lecciones leyendo la prosa: lo hicieron los
agentes del estudio del 09/12. Ahora la clase la pone el propio veredicto, de
una lista cerrada y citando el `reglaId`. **El instrumento cambió**, y las dos
columnas no se comparan como si fueran la misma medida.

| Skill | Lecciones por partido (base → ahora) | sostuvo | mal aplicada | regla falló | insumo | no dice |
|---|---|---|---|---|---|---|
| TDE | 3,4 → 3,1 | 78 → 66 % | 12 → 14 % | 5,6 → 1,7 % | 0,4 → 4,8 % | 4,1 → 12,7 % |
| DTP | 4,0 → 4,5 | 56 → 60 % | 26 → 15 % | 14,8 → 1,8 % | 1,6 → 16,1 % | 1,1 → 4,8 % |
| EFE | 1,7 → 3,7 | 61 → 71 % | 20 → 12 % | 7,7 → 1,8 % | 1,1 → 4,7 % | 9,6 → 9,5 % |
| sad | 1,5 → 0,7 | 49 → 58 % | 18 → 23 % | 30,1 → 9,6 % | 0,3 → 0 % | 0,5 → 5,8 % |

Lo que se puede leer con esa salvedad:

- **«Regla falló» se desplomó en los cuatro skills**, y en el DTP y en sad es
  una caída de un orden de magnitud. Tiene dos lecturas, y las dos son
  posibles. Una: las reglas nuevas, más precisas, fallan menos. La otra: al
  tener que nombrar una ficha de una lista, el veredicto se inclina por
  «sostuvo» o «mal aplicada» antes que acusar a la regla. Para separarlas,
  hace falta que un lector ciego clasifique una muestra de las lecciones
  nuevas con el método del 09/12.
- **El insumo del DTP sube por diseño.** 37 de sus 53 lecciones de insumo son
  de DTP-M5-rehacer-tardio: el once tardío se cuenta como «apertura caída», no
  como fallo. Es lo que dice la ficha.
- **El EFE escribe el doble de lecciones**, y sad la mitad. En sad son 52
  lecciones sobre 74 partidos, pese a que es el skill con más fichas
  disparadas (160 por parte). El veredicto casi no juzga a sad.
- **«No dice» sube en el TDE** (de 4 a 13 %): son partidos donde no había
  ficha para lo que pasó. Hay 2 lecciones con `reglaId: nueva`.
- **Las fichas con «regla falló»** son pocas, y ninguna llega a abrir
  revisión: EFE-AL-EJE-anuncia tiene 3 de 33 disparos,
  SAD-1.6-espina-hecho-nivel-a-favor 2 de 25, y otras 13 fichas tienen 1
  cada una.

## 3. La carga por partido: el hallazgo principal

La etapa 4 estimó unos 230 K caracteres por partido, con 158 K de fichas
medidos en la demo. En producción las fichas pesan más:

| GET `…/{id}/fichas` (breve) | Fichas | Caracteres |
|---|---:|---:|
| Estimado en la demo (etapa 3) | 540 | 158 K |
| Partido sin parte (lo que lee el modo partes) | 539 | **306 K** (mediana de 8) |
| Partido con parte (lo que lee el veredicto) | 472 | 248 K (mediana de 15) |
| Con `detalle=completo` | — | 353 K |

Con el prompt (~32 K), los cuatro SKILL.md (~30 K) y el encargo (~11 K), la
carga queda en **unos 380 K por partido, contra unos 500 K antes**. Es un
ahorro de alrededor de un cuarto, cuando se esperaba más de la mitad. El
`reglas.yaml` filtra mal, por tres motivos medidos sobre los 112 partes, con
la media por parte:

1. **Fichas sin `dispara`, que valen siempre: 184 de 472 (39 %).** En el DTP
   son 55 de 89. Ningún filtro las toca.
2. **Fichas que disparan por un campo del parte: 82.** Antes del depósito no
   hay parte, así que todas disparan «sin dato». Ese disparador nunca filtra
   en el modo partes, que es el más caro.
3. **Condiciones que no discriminan.** Hay 13 que dan verdadero en el 95 % o
   más de los partidos: `sob1_uno`, `tipologia_sob`, `tres_en_condicion`,
   `ventana_con_copa`, `con_constantes`, `anterior_con_goles`,
   `k_ciclos_previos`, `con_cuota`, `con_f1`, `delta_cuota`,
   `pronostico_aparta_ciego` y las dos de banco probable. Unas 25 fichas por
   partido entran solo por ellas, 16 de ellas de sad. Otras 4 condiciones dan
   «sin dato» en los 112 partidos: `club_peruano`, `nada_en_juego`,
   `rival_internacional` y `rotacion_por_copa`. Las dos primeras están así a
   propósito (DEUDA 51). En cambio, `rival_internacional` y `club_peruano`
   deberían salir de la base.

La regla del medio saber (decisión del usuario del 15/12) pesa poco: son 30
fichas por parte. El problema son las fichas sin disparo y los disparadores
que no filtran, no esa regla.

## 4. Veredicto de la etapa 5

- **Funciona de punta a punta.** Los 112 partes sellaron `fichasDisparadas`,
  y las lecciones citan `reglaId` de la lista cerrada: 886 lecciones
  repartidas en 177 fichas, con solo 2 `nueva`.
- **No empeoró lo que se puede medir.** El ciego sigue en la distancia de
  antes respecto de la casa, y las alertas del GET están en su nivel. La
  muestra no alcanza para decir que mejoró.
- **El ahorro de carga es la mitad del prometido.** Para llegar al objetivo,
  hay que trabajar sobre los tres motivos de la sección 3.
- **Queda abierto**:
  - la suba de los avisos viejos en el recibo, del 14 % al 31 %;
  - la caída de «regla falló», que puede ser un efecto del instrumento;
  - sad, que casi no recibe lecciones.
  Las tres cosas se resuelven repitiendo la medición con unos 300 partes
  cerrados sin copa nacional (a la cadencia de hoy, mediados de enero) y con
  una muestra de lecciones nuevas clasificada a ciegas.

## 5. Lo que se hizo con la carga (20/12/2026, usuario: «atacá la carga de las fichas»)

Antes de recortar se midió qué fracción de los partes llena cada campo que
dispara fichas. Casi todos están entre el 90 y el 100 %: esas fichas aplican
de verdad en todo partido, y mandarlas como índice no ahorraría nada, porque
el analista las pediría igual. El recorte, entonces, va sobre lo que no
aplica o no aporta. No se tocó el texto de ninguna regla:

- **Índice `aMedioSaber`.** Una ficha que dispara solo un «sin dato» de
  condición o de alerta viaja con id, título y cuándo aplica. Antes del parte,
  la mayoría de esas fichas dependen de alertas que recién calcula el recibo,
  y cada aviso del recibo ya trae los ids de sus fichas. Se abren con
  `?ids=<id>,<id>`, un parámetro nuevo del GET. La ficha a medio saber se
  sigue mandando (decisión del 15/12); lo que cambia es que se manda su
  índice, no la regla entera.
- **veredicto-sad**, solo con el partido jugado o pedido por `skill`.
- **El `porQue`** que no dice nada («siempre», un campo, una ficha sin
  `dispara`) queda fuera de la forma breve. `detalle=completo` lo sigue
  trayendo.
- **Un campo `veredicto.*` antes del final** cuenta como «no».
- **El país de cada equipo** sale de la liga cuando la base no lo trae, salvo
  en los torneos internacionales y en las ligas sin país.
  `rival_internacional` y `club_peruano` dejan de dar siempre «sin dato».
- **Las 61 fichas condicionales sin `dispara`**: 10 recibieron su disparo.
  Las otras 51 valen de verdad en cualquier partido: su `aplica_cuando` dice
  «siempre», o depende de algo que no está en la base (prensa, errores del
  arquero, el vocabulario de un aviso).

**El efecto, medido** sobre el GET de producción de 12 partidos sin parte,
transformado con las reglas nuevas: la mediana baja de 298 K a 221 K
caracteres (−26 %), con 373 fichas enteras y 140 en el índice. Con el
prompt, los SKILL.md y el encargo, la carga por partido queda en unos 295 K,
contra ~500 K antes de la reorganización.

**El piso.** Bajar más ya no se consigue filtrando: unas 370 fichas aplican de
verdad en cada partido. Hace falta acortar su texto (por ejemplo, una
«regla corta» de una línea para la forma breve), y eso es una decisión sobre
el contenido de los skills.
