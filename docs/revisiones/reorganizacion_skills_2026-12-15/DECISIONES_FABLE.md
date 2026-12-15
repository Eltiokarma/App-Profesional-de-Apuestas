# Las 36 decisiones del §6, resueltas (DEUDA 51, punto de freno)

15/12/2026. El usuario delegó el arbitraje de las decisiones del §6 de
`README.md`. Este archivo las resuelve una por una para que la etapa 2 pueda
arrancar. No cambia ninguna regla, ningún número ni ningún archivo de la app:
solo dice qué va a escribir la etapa 2 y qué queda para medir.

## Con qué criterio se decidió

Se usaron cuatro reglas del proyecto, en este orden:

1. **Apostamos por acierto, no por valor.** Ninguna ficha concluye «la casa ya
   lo cobra», y toda medición pendiente se plantea como acierto del elegido.
2. **La matemática del motor es sagrada.** Lo que toca la fórmula del nivel se
   retira.
3. **Un número calibrado solo se cambia con el backtest a la vista.** Donde el
   texto y el código difieren en un umbral, la etapa 2 escribe lo que el código
   mide hoy, y el cambio de umbral queda para la etapa 3 con su medición.
4. **La espina de sad y la TDE 65 quedan fuera de la máquina hasta medirlas.**
   En esas dos zonas no se funde ni se amplía ninguna regla.

Lo que se leyó para decidir: el `README.md`, los seis `resumen_*.md` en las
partes que tocan las decisiones abiertas, las entradas del inventario de las
fichas en conflicto y tres comprobaciones en el código (`veredicto.py` corta
`roto` con 3 goles recibidos, `tde.py` trae `puedeBajar`, y Perú está en el
padrón de `extractor.py`). No se corrió ningún backtest ni ningún test.

## Resumen

- Se acepta la recomendación en 28 de las 30 decisiones que la traían, y en
  dos se acepta con un ajuste: la 5 y la 26.
- Las seis abiertas quedan resueltas con una opción concreta: 11, 14, 23 (sus
  dos partes abiertas), 30, 31 y 35.
- Cuatro de las abiertas (11, 14, 30 y 31) llevan además una medición, que no
  bloquea la etapa 2: mientras no se mida, rige la regla que se indica en cada
  una.
- Fuera de las 36 apareció un hallazgo que la etapa 2 tiene que atender. Está
  al final, en «Lo que no estaba en la lista».

## Generales

**1. Estructura del §3 y skill `veredicto-sad`: sí.**
Es la base de todo lo demás, y el ahorro de carga sale de la estructura (no
cargar historia, no cargar fichas que no disparan, no copiar), no de recortar
reglas.

**2. Las 27 retiradas del §4.3 y las fusiones de duplicados: sí, en bloque.**
Lo retirado está suspendido, derogado o choca con CLAUDE.md, y nada se borra:
pasa a `HISTORIAL.md`. La única condición es que cada ficha fundida conserve
los ids de origen, para que las lecciones viejas sigan encontrando su regla.

**3. efe-dashboard sale de la corrida: sí.**
Hoy no se carga, así que sus reglas no se aplican. Las que sirven entran como
fichas del EFE según la decisión 23.

**4. Listas cerradas de sad: una ficha por elemento.**
El veredicto necesita señalar el id exacto del hecho que se usó, y esa
precisión es lo que después permite medir la espina. El costo de unos 11 mil
caracteres solo se paga cuando la ficha dispara.

**5. Cuando el texto y la app miden distinto: la ficha dice lo que la app mide
y anota la diferencia. Sí, con un ajuste.**
El ajuste es que la diferencia se anota además como pendiente en
`docs/DEUDA.md`, con la medición que la cerraría, para que no quede enterrada
en una ficha. Cambiar el umbral en el código es asunto de la etapa 3 y lleva
backtest.

## TDE

**6. Se retira la corrección de μ por localía: sí.**
La prohíben la disciplina 47 y `tde.py`, y corregir μ a mano es tocar la
salida del motor.

**7. Entre la 33 y la 47 manda la 47: sí.**
μ_partido se publica en una sola versión. Dos números con «su origen» dejan
al analista elegir el que le conviene.

**8. La 51 y la 54 salen del TDE y van al historial: sí.**
Tratan el mercado en clave de valor, contra «apostamos por acierto», y además
no hablan del tramo final.

**9. «Probabilidades de ambas vías» (PASO 4) y «8-10 casos» (PASO 6) son
erratas: sí.**
Las probabilidades están suspendidas desde la v0.1.20, y la disciplina 22 ya
dice que se cuentan positivos y no declaraciones.

**10. Se retiran las reglas del `registro.csv` (11, 15 y 58): sí.**
El registro es hoy la base de partes. Si el usuario sigue usando el CSV, las
tres reglas se recuperan del historial sin pérdida.

**11. «Necesita ganar» (era abierta): baja P1a a 0, como dicen la rúbrica y el
backend.**
P1a se toma del backend, y `tde.py` ya trae `puedeBajar`. Cambiarlo movería un
indicador puntuado del IE sin backtest. Enfrente hay una sola lección mal
aplicada. Además no hay doble conteo dentro de un mismo índice: P1a pesa en el
IE y SOB1 en el ISE, y que la necesidad baje la echada y suba la
sobreexposición es coherente.

- *Regla mientras tanto:* la ficha dice que «necesita ganar» lleva P1a a 0 solo
  con el hecho nombrado, porque no sale de la base, y que la misma necesidad
  puntúa SOB1. La lección de FICHA MÍNIMA se anota como duda en la ficha.
- *Medición que la cierra:* sobre los partes cerrados donde P1a bajó por
  necesidad, recalcular el IE sin la baja y comparar cuál de los dos acierta
  más la vía del tramo final (echada o sobreexposición). Si gana «sin la
  baja», se cambian `tde.py` y la rúbrica juntos en la etapa 3.

**12. P1a sin motor: `sin dato` + caja.**
Es lo que hace el backend y lo que pide la disciplina 26. Un cualitativo
declarado sería un número inventado, y un bloque sin puntuar no es un cero.

**13. La copia renglón por renglón (66) se exige también en `siIguala` y
`siLeEmpatan`: sí.**
La 66 tiene 23 lecciones mal aplicadas, y las ramas son donde más se pierde la
vía del DTP. Se escribe «ver `ventajaPorMinuto`» en lugar de copiar las
cifras, como manda la misma 66.

**14. La echada (era abierta): termina con el 3.er gol recibido, que es lo que
mide el veredicto.**
`veredicto.py` marca `roto` con `recibidos >= 3`, y ese corte decide qué
tramos cuentan como prueba de la regla. Bajarlo a 2 cambiaría la clase de
veredictos ya cerrados y las métricas de Aprendizaje, y eso no se hace sin
medir. Además el texto del skill no es un umbral limpio, porque pide «segundo
gol y partido abierto», y la segunda mitad es criterio.

- *Regla mientras tanto:* la ficha TDE-D3 dice «roto con 3 recibidos», que es lo
  que calcula la app. Con el segundo gol y el partido abierto, el cierre puede
  decirlo en prosa, pero la clase no cambia.
- *Medición que la cierra:* recontar los veredictos cerrados con exactamente
  dos goles recibidos por el foco y ver en cuántos el tramo posterior se
  contó como prueba de echada sin serlo. Si son mayoría, el corte se baja a 2
  en la etapa 3, con ese recuento a la vista.

## DTP

**15. Penales sin base: «nunca vacía», con el lanzador de pelota parada.**
Es lo último que se decidió (v1.7 y v1.8). El recibo se alinea en la etapa 3
y deja de aceptar «sin ejecutor» (incidencia 802).

**16. Se retira «degradar las K» de MECANISMO-ABIERTO: sí.**
El DTP no usa K, así que la orden no se puede cumplir.

**17. El veredicto por rama gana la rama «arriba»: sí, con campo nuevo en la
etapa 3.**
M3 y M5 son lo peor aplicado del DTP, y sin la rama «arriba» el rearme del
que va ganando no se puede juzgar. Hasta que exista el campo, la ficha lo
pide en prosa.

**18. `viasGol` estructurado por renglón: sí (etapa 3).**
Sin ese campo, once fichas del DTP quedan en `criterio`, y la TDE 66 no
tiene contra qué compararse.

**19. `sinCarriles` sube a ficha del DTP: sí.**
Hoy vive solo en COWORK.md, y una regla del método tiene que estar en el
skill.

**20. Los candidatos van a un `candidatos.yaml` aparte del HISTORIAL: sí.**
El historial no se carga y los candidatos tienen que seguir sumando casos en
cada cierre. La condición es que el archivo no se cargue en los partes, solo
en el veredicto.

## EFE

**21. Amarillas de la base: duda, como dice la rúbrica v1.10.**
Las bajas de la base pueden estar viejas y la hoja manda
(`backend/sanciones.py`). Se corrige el encargo de partes, que hoy las pone
como baja.

**22. Caja de sensibilidad: los dos, el porcentaje de la app y los extremos
calculados por el backend.**
El porcentaje solo esconde cuánto podría moverse el EFE con lo que falta. Los
extremos los calcula el backend, no el analista, porque lo que está en la base
no se le pregunta al modelo.

**23. Las diez reglas que solo viven en el dashboard.**

- *Entran como fichas:* GOLEADOR-AL-BANCO, FECHA-1, E-CUARENTENA, TRAMO TRAMPA y
  la rebaja de confianza en copa. Se acepta la recomendación. GOLEADOR-AL-BANCO
  es urgente, porque sad la usa sin que esté definida en ningún skill cargado.
- *Se retiran:* COLAPSO POR VENTAJA PERDIDA, K-INV, CRISIS-EX y la banda de
  goleada del 8-15 %. Se acepta la recomendación. La primera contradice la
  v1.6 y la última es una probabilidad suspendida.
- *T.54-E (era abierta): la regla entra y el código de alerta no.* «Un interino
  promovido a permanente no reinicia A1 ni A2» pasa a ser una regla de cálculo
  del bloque A: `dt.desde` cuenta desde el inicio del interinato. No se crea la
  alerta T.54-E, porque no existe en el clasificador ni en la lista de códigos,
  y un código nuevo necesitaría contrato y recibo. La regla es de pura
  aritmética de fechas y encaja en la decisión 25.
- *GK-SIN-CATEGORÍA (era abierta): se retira como alerta y su contenido queda
  dentro de GK-DOWNGRADE.* La ficha de GK-DOWNGRADE gana un contraejemplo
  explícito: un reemplazo de nivel igual o superior sin minutos en la liga no
  dispara GK-DOWNGRADE, y el dato ARQUERO-NUEVO (campo `NUEVO` de la etapa 3)
  lo deja a la vista. Así se evita un segundo código sin lecciones ni
  mediciones para un caso que ya tiene dónde escribirse.

**24. G-CLÁSICO, T.6 y «formación fraccionada»: se retiran, al historial.**
Usan módulos que la app no tiene, y una regla que nadie puede calcular no se
aplica. Si el usuario las usa a mano, vuelven desde el historial.

**25. La app calcula B6, D1, E2-E4, A1-A2 y el diagnóstico H3: sí (etapa 3).**
Son fórmulas ya definidas, y lo que sale de la base se calcula. La condición es
que cada una entre con su vector dorado y sin cambiar el número que da hoy la
rúbrica.

**26. `EFE_v1_5_prompt.md`: se revisa en la etapa 3, y no se borra antes. Con
un ajuste.**
El ajuste es fijar ya el criterio. Si `cliente.py` lo sigue cargando, no se
borra: se reemplaza por la rúbrica vigente generada desde las fichas. Solo se
borra si ningún camino lo lee. Una copia v1.5 viva en la vía API es la misma
clase de falla que las copias viejas de COWORK.

**27. COLAPSO EN CASCADA: solo la app, sin la condición «sigue atacando»:
sí.**
La condición agregada por el encargo no existe en la rúbrica, y la alerta ya
la calcula el recibo.

## sad-analysis

**28. Se retiran «prevalece el delta», la tabla del mercado y «el value no
cura el reset»: sí.**
Las tres hablan en clave de valor, contra CLAUDE.md, y «prevalece el delta»
además contradice a 6-A.

**29. Con `pronostico.lecturas` se retira la regla del empate 6-B: sí.**
El empate sale de 100 menos las dos lecturas, y lo calcula el backend. Dejar
las dos reglas le da al analista dos órdenes para el mismo número. La
medición que fundó 6-B (231 partes ciegos) se conserva en el historial.

**30. `probabilidades` y el margen de μ (era abierta).**

- *Qué número va:* en las lecturas va un solo número, el de la regla del
  favorito de 6-B. Parte de las tres fuentes y se aparta del mercado solo con
  un dato de este partido escrito con su cifra. Es la única de las dos reglas
  con medición por acierto: en 231 partes ciegos, 66 de 78 picks de 50 % o más
  quedaron 7,4 puntos por debajo, y en el tramo de 60 o más se dijo 67 y
  acertó el 90 %. Los pisos no tienen ninguna medición, solo el caso
  Bologna–Verona.
- *Qué pasa con los pisos:* no se borran, cambian de lugar. La Auditoría 1 y
  el mínimo del underdog dejan de ser pisos porcentuales del 1X2 cuando hay
  mercado. Siguen como severidad declarada (alta, media o baja, con sus
  gatillos K) y como obligación sobre la matriz: la no-victoria no puede
  quedar de escenario terciario. Los porcentajes (25 y 15; 5, 10 y 15) rigen
  tal cual solo cuando no hay mercado a la vista, que incluye el 1X2 ciego
  antes del sello. Se mantiene un chequeo posible en el recibo: el underdog
  nunca va en 0 % con un gatillo activo.
- *Con margen de μ < 0,30:* con mercado manda el número de 6-B. Sin mercado, el
  1X2 queda cerca de `unXDos`. De SAD-5-margen-030 sobreviven sus dos
  prohibiciones: un margen bajo no vuelve pick al empate, y una localía
  cualitativa no alcanza para apartarse. La ficha SAD-6B-nodato-motor-bajo ya
  dice que el motor más bajo no es dato para bajar al favorito (12 partes;
  siguiendo al otro número ganaron 8).
- *Medición que la cierra:* con n ≥ 30 partes cerrados de margen < 0,30,
  comparar el acierto del elegido y el Brier usando el número del motor contra
  el de 6-B. Se lee solo como acierto, nunca como «leemos mejor o peor que la
  casa». Si el motor acierta más en ese tramo, se invierte la regla para el
  margen bajo. Para los pisos, la medición es la misma sobre los partes con
  severidad alta de la Auditoría 1: cuántas veces no ganó el favorito frente
  al 25 % declarado.

**31. Listas de hechos de 1.6 (g) e (i) (era abierta): no se unifican, y la
rotación o el descanso confirmados no valen en el extremo.**
La espina está fuera de la máquina hasta medirla. Unificar las listas
ampliaría la regla del extremo sin ninguna medición, justo en la regla con 76
fallos de 143. La decisión 4 resuelve la forma sin tocar el contenido: cada
hecho es una ficha con su ámbito. «Nivel a favor» y «baja rival confirmada»
llevan ámbito extremo y riesgo. «Rotación o descanso corto confirmados» lleva
solo riesgo. La única fusión que se acepta es la de las dos fichas gemelas
«se rehace con el once oficial», que dicen lo mismo.

- *Regla mientras tanto:* las dos listas quedan como están hoy en la v4.8.
- *Medición que la cierra:* se puede hacer hacia atrás con la base, sin
  esperar partes nuevos. Sobre los partidos con K-EXTREMO o K-CERCA-EXTREMO
  donde el rival tuvo rotación o descanso corto confirmados por el once
  oficial y el calendario, contar cuántas rachas siguieron, contra los
  extremos sin ningún hecho. Con n ≥ 20 y una diferencia que se repita por
  liga, la rotación entra a la lista (g). Si no, queda fuera con el número
  escrito.

**32. La viñeta «leer el corte en el extremo sin hecho no funcionó» pasa a
historial: sí.**
Es la medición que justifica la regla vecina, pero se lee como una regla
contraria. Los dos casos (Medellín y Querétaro) se conservan como
contraejemplo de la ficha SAD-1.6g-extremo-sin-hecho.

**33. Entran al skill las reglas que viven solo en `casos_referencia` y en
`ley_regresion_nivel`, salvo «truncar la ventana», que se retira: sí.**
Una regla que el analista no lee no se aplica. Truncar la ventana toca la
fórmula del nivel, que es sagrada. Lo que hace falta ver ya lo muestran
`ventanaNivel` y `fiabilidadMu`.

**34. La Auditoría 2 se reemplaza por la lista de fichas que disparan: sí.**
La lista sale del expediente y es determinista. La Auditoría 2 depende de que
el analista recuerde revisarse. Hasta que el expediente exista (etapa 3), la
Auditoría 2 sigue vigente: no se retira antes de tener el reemplazo.

## Copias y corrida

**35. Fuentes peruanas (era abierta): siguen vigentes, como ficha de operación
que dispara por dato.**
Perú está en el padrón (`extractor.py`: Primera, Liga 2, Copa Bicentenario y
Copa de la Liga), y muchos de los casos que fundan las fichas son de la Liga 1
(Atlético Grau, Sporting Cristal, UTC, Universitario, Sport Boys). La ficha
CW-9-fuentes-peru se carga solo cuando el partido es de una competencia
peruana o juega un club peruano, así que no pesa en los demás partes. Si Perú
sale de `ligas_vivo()`, la ficha pasa al historial. No se verificó si cada
fuente de la lista sigue publicando: eso lo revisa la etapa 2 al escribir la
ficha.

**36. Los arreglos que no esperan a la etapa 2: sí, ya y en un PR aparte.**
El `comoSeArregla` de ESPINA-SIGUE-EN-EXTREMO, el de
`tde.reasignacion.desenlace`, el «a cero» de `parte.py` y las copias viejas de
COWORK orientan mal cada parte que se escribe hoy. El PR toca solo textos de
ayuda y copias, no umbrales ni cálculos, y tiene que salir **después** de
medir la línea de base de la etapa 2 o dejarla registrada antes. Si no, la
comparación de la etapa 5 mezcla el efecto del arreglo con el de la
reorganización.

## Las que difieren de la recomendación

| N.º | Recomendación | Decisión | Por qué |
|---|---|---|---|
| 5 | La ficha dice lo que la app mide y anota la diferencia. | Lo mismo, y cada diferencia se anota también en `docs/DEUDA.md` con su medición. | Una diferencia anotada solo en la ficha no la retoma nadie. |
| 11 | Abierta. | P1a baja a 0 (rúbrica y backend), con la medición definida. | No se cambia un indicador puntuado por una sola lección y sin backtest. |
| 14 | Abierta. | 3.er gol recibido, que es lo que mide `veredicto.py`. | El corte decide la clase de veredictos ya cerrados; bajarlo pide un recuento antes. |
| 23 | T.54-E y GK-SIN-CATEGORÍA abiertas. | T.54-E entra como cálculo del bloque A sin código de alerta; GK-SIN-CATEGORÍA se retira y queda como contraejemplo de GK-DOWNGRADE. | Ninguno de los dos códigos existe en el clasificador, pero el contenido de los dos es útil y tiene dónde vivir. |
| 26 | Revisarlo en la etapa 3. | Lo mismo, con el criterio fijado: si `cliente.py` lo usa, se reemplaza por la rúbrica vigente, no se borra. | Evita que la etapa 3 herede otra pregunta abierta. |
| 30 | Abierta. | Con mercado, el número de 6-B; los pisos pasan a severidad y a la matriz, y rigen como porcentaje solo sin mercado. Con μ < 0,30 pasa lo mismo: 6-B con mercado y `unXDos` sin él. | 6-B es la única de las dos con medición por acierto; los pisos no tienen ninguna. |
| 31 | Abierta. | No se unifican, y la rotación no vale en el extremo hasta medirla. | La espina está fuera de la máquina; unificar sería ampliar una regla sin medición. |
| 35 | Abierta. | Vigentes, como ficha que dispara por dato. | Perú está en el padrón y la ficha no cuesta nada cuando no dispara. |
| 36 | Sí, en un PR aparte. | Lo mismo, pero ordenado respecto de la línea de base. | Si no, la etapa 5 no puede separar los dos efectos. |

La 34 se acepta con una precisión de calendario: la Auditoría 2 no se retira
hasta que exista el expediente.

## Lo que no estaba en la lista

- **Una ficha vigente de sad concluye «el mercado ya lo cobra».** Es
  SAD-6B-dc-no-restan (SKILL.md:416): «los perfiles alineados no restan a la
  visita bajo el mercado ni suben al local sobre él: el mercado ya lo cobra».
  Esa frase es justo la conclusión que CLAUDE.md prohíbe escribir. La parte
  operativa de la regla puede quedar: los perfiles alineados no mueven el
  número del 1X2, y si el empate se aparta por ellos, sale del local. La
  etapa 2 tiene que reescribir la ficha sin esa justificación y con su
  medición contada como acierto (n 195: la visita no ganó el 80 %). Conviene
  que la etapa 2 busque la misma frase en el resto de 6-B, por ejemplo en
  SAD-6B-nodato-bajas-publicadas («ya están en la cuota»).
- **SAD-6B-reapertura** es una regla del método de apuesta
  (`docs/METODO_APUESTA.md`), no del parte. El inventario ya la marca como
  candidata a salir del skill, y esta decisión lo confirma: sale y queda citada
  por id.
- **SAD-6B-descarte** trae una instrucción vencida («hasta que la app tenga el
  campo…»), porque `pronostico.descarte` ya existe en el openapi. Se corrige al
  escribir la ficha. Es la regla con 13 mal aplicadas de 14.
