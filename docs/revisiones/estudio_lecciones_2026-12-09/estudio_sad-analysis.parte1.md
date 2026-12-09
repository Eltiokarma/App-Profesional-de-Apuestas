# Estudio de lecciones · sad-analysis v4.8 · tramo 1

189 lecciones, 123 partidos (21-28/11/2026). Lados: 92 aciertos, 87 fallos, 10 parciales. 31 de copa nacional. Por la prosa, criterio del 17/11. Ninguna de insumo, imprevisto ni otro_skill.

## 1. Conteo

| | total | sin copa | copa |
|---|---:|---:|---:|
| regla_sostuvo | 83 | 68 | 15 |
| regla_fallo | 63 | 53 | 10 |
| mal_aplicada | 42 | 36 | 6 |
| no_dice | 1 | 1 | 0 |

Contra el 17/11, `regla_fallo` sube de 29 a 33 %, casi todo por un grupo (§3.1).

| regla normalizada | n | partidos | sostuvo | falló | mal aplicada |
|---|---:|---:|---:|---:|---:|
| reventón: riesgo alto/muy alto, no cargar | 23 | 22 | 19 | 2 | 2 |
| espina: corte sin hecho con riesgo alto/extremo | 19 | 17 | – | 19 | – |
| entrar (6-F) | 14 | 14 | 11 | 1 | 2 |
| espina extremo: «sigue» con diferencia de nivel | 10 | 10 | 3 | 7 | – |
| K-EXTREMO / K-CERCA-EXTREMO, no cargar | 10 | 10 | 10 | – | – |
| descarte | 8 | 8 | – | 2 | 6 |
| falsador | 8 | 8 | 2 | – | 6 |
| espina: tarjeta débil, deciden los skills | 8 | 8 | 3 | 2 | 3 |
| espina: tarjeta fuerte | 8 | 8 | 7 | 1 | – |
| espina cero por dos perfiles DC alineados | 7 | 6 | 1 | 6 | – |
| 6-E copa nacional | 7 | 5 | 3 | 4 | – |
| DESCONFIAR | 6 | 6 | 6 | – | – |
| espina contra la tarjeta con un hecho | 6 | 6 | 4 | 1 | 1 |
| marcador: gol del débil | 5 | 5 | – | – | 5 |
| espina: signo del corte (cero o el otro signo) | 5 | 5 | – | 5 | – |
| espina cero por el premio al empate de la llave | 5 | 5 | – | 4 | 1 |
| marcador con FAMILIA-RECORD | 4 | 4 | – | – | 4 |
| rama de goleada atada al minuto | 3 | 3 | – | 3 | – |

Resto (21, de 1-2 casos): entre las mal aplicadas, 5 por no rehacer con el once o la hoja (Defensa 1649566, Sport Huancayo 1549561, Chapecoense 1492472, Lorient 1552821, La Guaira 1646938), 2 por ESCALA-LIGAS en el riesgo (Arouca 1647586:b:5, Liverpool 1635642:b:6) y 2 por cero o corte por prudencia en el extremo (Rubio Ñu 1632067:a:4, Mechelen 1558690:b).

## 2. Lo nuevo de la v4.6-v4.8: ¿se cumplió? ¿funcionó?

- **`entrar` (v4.8, 6-F): se cumple y funciona.** En 12 de las 14 lecciones que lo nombran, «dudo» o «noEntraria» cayó en un lado que no ganó. Ejemplos: ABB 1645543:a:6, Carabobo 1646939:a:4, Marseille 1552822:b:4, Levante 1570468:a:6, United 1557484:a:4, Stuttgart 1575231:a:6. Los dos «dudo» errados se apoyaron en lo que 6-F y la lista de la v4.7 excluyen: una baja del medio con heredero (Inter 1635673:a:6, que es F3) y el xG de todas las sedes (Excelsior 1552236:a:7). Muestra sesgada: la tasa la mide el quinto candidato del semáforo. **Choque de texto:** PSG 1635703:a:7 salió «entraría» sin motivos, con K-CERCA-EXTREMO y 1X2-CARGA-CONTRA-RIESGO sonando, y empató. La lección pide nombrar las alertas, y 6-F prohíbe repetirlas como motivo. Mantener 6-F y aclarar que «entraria» no niega la alerta.
- **DESCONFIAR · BURBUJA-DE-UN-PARTIDO (v4.6): 6 de 6**, el elegido no ganó (Go Ahead 1552227:a, Lille 1552832:b:6, Real Potosí 1650231:a). La lectura restringida cayó en la Real (dos burbujas de un partido en riesgo: tres salidas abiertas).
- **Descarte (v4.6): es lo peor aplicado de la versión.** 8 lecciones en 8 partidos, ninguna sostuvo, y 5 descartan el empate con algo que no es un hecho. Intención: Huachipato 1505566:a:5, Venezia 1550216:a (0-0), Real Potosí 1650231:a:2. Volumen: Cambuur 1552234:a:5 (1-1), Stuttgart 1575231:a:5 (2-2). Además: el hecho que el falsador nombra como refutación (Mafra 1647586:a:2, copa), una alerta de formación (Santa Clara 1575552:b:3) y el empate que el parte nombraba como salida de las dos burbujas (Rennes 1552821:b:6).
- **Falsador (v4.5-v4.6): no se cumple en 6 de 8.** El «gol suelto del débil como (1X2)» del 17/11 ya no aparece. Falta la **vía propia** (no convierte: Cali 1650174:a:2, Charleroi 1558691:a:7; error en la salida: Groningen 1552238:a:5, Real Madrid 1570470:a:6) y sigue la **lista de nombres** (Fluminense 1492466:a:6, Limache 1505567:b:4). Funcionó por intérprete y vía (Racing 1570459:b:3).
- **Espina (reglas g e i):** se cumple; los fallos son de texto (§3.1-3.4). Las alertas de prudencia se sostienen: K-EXTREMO/K-CERCA como freno 10 de 10, FAMILIA-RECORD como burbuja 4 de 4 y el riesgo respetado en el 1X2 19 de 23.
- **v4.7:** no hay lecciones sobre «riesgo bajo», sobre el perfil DC con sus dos mitades ni sobre el perfil del rival en el motor. El **margen apretado** se aplicó con una sola condición (Atlético 1570456:b:5: 0-1, terminó 0-3). **La lista de lo que no es motivo se incumplió en 3 partidos:** la racha del favorito (Casa Pia 1647580:b:3, copa), el récord de la defensa rival (Real Sociedad 1570459:b:2) y las bajas en el elegido como «dudo» (Inter). Choca con FAMILIA-RECORD del rival (Hull–Brighton 1557472:b:5: el récord se sostuvo): aclarar cuál manda.
- **v4.8 (i)-(k):** `separacionLiga` aparece una sola vez (Betis 1570463:a:5). La regla «la racha de un partido es la frágil» tiene apoyo mixto (§3.1).

## 3. Patrones con material (≥ 3 partidos)

### Para el texto del skill

1. **La espina lee el corte con riesgo alto o en el extremo, sin hecho, y la racha sigue: 19 lecciones, 17 partidos.** Ejemplos: Argentinos 1649564:b:7, Barracas 1649566:b:3, Atlético–Viking 1635625:a:4, Brest 1552830:a:5, Racing 1570468:b, Alanyaspor 1584475:a:6. Es la regla aplicada al pie de la letra: (g) e (i) mandan la espina sin hecho «al corte más frecuente». En la tanda el corte leído así acertó ~17 veces (Venezia 1550201:b:7, Villarreal 1570455:b:7) y falló 19, más 5 que cortaron a cero. Diez lecciones repiten «el riesgo avisa no apostar a favor, no autoriza a apostar en contra». **Contradicción:** 1.7 (a) dice que el riesgo es freno y no lado, y 1.6 (g)/(i) lo convierten en lado para la espina. No se cambia por lecciones: va a medir (§4.1). **Caso que el texto no cubre:** tarjeta fuerte con riesgo bajo cerca del extremo (Galatasaray 1635667:a:7). El paso 1 dice seguir la tarjeta y (g) dice no decir «sigue» sin hecho, pero el corte más frecuente solo está definido con riesgo alto.
2. **«Sigue» en el extremo con la diferencia de nivel como hecho: 7 fallaron y 3 se sostuvieron, en 10 partidos.** Fallaron Amed 1584466:a:6, Bologna 1550199:a:5, Tigres 1551044:a:5, United 1635735:b:7, Bologna 1550216:b:2, Paris FC 1552830:b:2 y Rio Ave 1575546:b:5; 4 cortaron a cero. Se sostuvieron Samsunspor 1584469:b:5, Alanyaspor 1584471:b:6 y Real Madrid 1635715:a:7 (con baja confirmada). Dos de los fallos tenían el nivel con reserva por amistosos. *Aclarar:* el nivel vale como hecho si su `fiabilidadMu` no es baja; con reserva escrita no vale.
3. **Cero por los dos perfiles DC alineados: 6 fallaron en 5 partidos.** Real Tomayapo 1645542 (los dos lados), Aucas 1639807:b:7, Konyaspor 1584475:b:5, Orense 1639839:b:3 y Real Oruro 1645551:b. Se sostuvo en Bucaramanga 1651151:b:5. En 4 de los 5 **ganó la visita**. **Contradicción interna:** 1.6 (a) admite los dos perfiles como hecho para `cero`, y 6-B dice que lo que dicen juntos es «la visita no gana», no el empate. *Aclarar:* los dos perfiles no dan `cero` al visitante. Su peso, a medir.
4. **El premio al empate de la llave como hecho para `cero`: 4 fallaron en 4 partidos** (Vitória SC 1647593:a:2 en copa, River 1649569:a:6, Vila Nova 1650250:a:4, Pachuca 1651504:a:2). El premio mueve al que administra, no al que persigue; en 1650231 (copa) el premio era del favorito, se ignoró y salió el empate. *Aclarar en (a):* el hecho de la llave es del lado al que le sirve el empate.
5. **El descarte (§2):** 6-B dice qué es el descarte pero no qué **no** lo sostiene. *Aclarar:* no lo sostienen la intención o la conveniencia de tabla, el volumen (que predice goles, no excluye el empate), una alerta de formación ni el hecho que el falsador nombra como refutación. En una llave con premio al empate, ese premio va a favor del empate.
6. **Marcador: el gol del débil, en 5 partidos y las 5 mal aplicadas.** Negado con su vía en el falsador o por una sequía (1584469:b:4, 1584473:a:6, 1570466:a:4); regalado con F3 ATK o contra otra escala (1635724:a:6, 1647594:a:2). La regla 3.5 alcanza.
7. **El marcador con FAMILIA-RECORD, en 4 partidos y las 4 mal aplicadas**: 1570458:a:7, 1647584:a, 1651505:b:6, 1575546:a:4. Es cumplimiento de la v4.5.
8. **La rama de goleada atada al minuto falló en 3 de 3** (Sporting 1647591:a:7 en copa, Paris FC 1552825:a:6, Olympiakos 1593362:b:7). Llegó por la vida útil del bloque o el régimen del que persigue (TDE); ya era el patrón 4 del 17/11. *Cambiar el ejemplo de 3.5* («4-0 si abre antes del 20'»), que contradice a 6-C («no sobre un minuto»): la rama se ata al mecanismo.
9. **Falsador (§2):** *aclarar 6-C.5.* La cláusula «(1X2)» del favorito incluye la vía propia: no marca, o un error en la salida. Hoy el texto solo habla de la vía del rival.

### Para la app

- **La alerta ESPINA-SIGUE-EN-EXTREMO contradice la regla.** Su `detalle` (`backend/analisis/parte.py`, `alertas_espina_extremo`) dice «se dice «cero» o el corte», y la regla (g) prohíbe el `cero` por prudencia. Rubio Ñu 1632067:a:4 fue a `cero` así. Corregir el texto.
- **`HANDICAP-APRETADO` y `RIVAL-RESISTE` (v4.7 §7) siguen sin hacerse.** El margen apretado contado a mano se aplicó con una sola condición (Atlético).
- **Recibo:** un `dato` cuando el marcador depende de una familia en récord, o cuando el descarte no es el menor del número.
- **El hecho que depende del once** (5 partidos, §1) no se rehace con la hoja ya capturada: darle el dato a la corrida, como en el 24/11.

## 4. Candidatos a medir (sin tocar números)

1. **La espina en riesgo alto/muy alto o en el extremo sin hecho:** comparar el acierto de «corte» con el de «sigue» y con la frecuencia de la guía calibrada, por largo de la racha (1 partido o más). Se mide en `acreditables.espina` por lectura y riesgo. Si el corte no le gana a la frecuencia, (g)/(i) pasan a «guía `pronostico`» o a no leer, y la espina deja de ser lado.
2. **El signo del corte**, a cero o al otro signo (5 regla_fallo más 6 cortes a cero entre las sostuvo: Kocaelispor 1584472:a:4, Dortmund 1635611:b:6, Bayern 1575235:b:6, Beveren 1558691:b:4). Pendiente desde el 17/11, con `backtest_burbuja` por signo y en los dos lados.
3. **La diferencia de nivel como hecho de (g)/(i)**, por tramo de `fiabilidadMu` y de la propia diferencia.
4. **Los dos perfiles DC alineados como hecho para `cero` del visitante** (el umbral «dos de cada tres» no se toca sin esto).
5. **La llave con premio al empate:** la frecuencia del empate a los 90, según a quién le sirve.
6. **El acotado con ESCALA-LIGAS, fiabilidad baja o volumen cruzado alto** (1647584:b:2, 1635718:b:7, 1557485:a:5).
7. **Series que siguen contando:** DIV-MOTOR-MERCADO (1584472:b:5 contra, 1593360:a:4 a favor); publicado al mercado contra motor y ciego del mismo lado (1552830:b contra, 1584482:b:6 a favor). Por acierto.

## 5. Casos sueltos a seguir (< 3 partidos)

- **Copa, categoría contra la tarjeta:** falló en 1647580:a:3 y 1647581 (roja al 35'); funcionó en 1647579:a:2 y 1647588:b:3.
- **Sudamérica gana apretado (v4.7):** goleadas en 1549562 (4-1, con rama), 1645547 (0-3) y 1645551 (1-4); no alcanza para juzgar.
- **Cruzar las dos espinas antes de sellar:** 1552831:a:4 (dos «positiva»), 1651151.
- **Espina por skills con el EFE degradado (F3):** América 1551044:b:5, Le Mans 1552832:a:4. **Rama SOB del TDE en el marcador:** Técnico U. 1639838:a:4.

## 6. Incidencias de la app

1. **Jev sigue casi callado:** etiquetó `modoFallo` en 4 de los 87 lados que fallaron (Go Ahead, Venezia, Paris FC, Racing). Sigue la incidencia 1 del 24/11.
2. **DT cruzado entre lados:** 1651250 en cuarentena (Chambian y Fossati invertidos en el parte). Revisar de dónde sale `dt`.
3. **La alerta ESPINA-SIGUE-EN-EXTREMO** propone «cero», contra la regla (g) (§3, app).
4. **El SKILL dice «hasta que la app tenga el campo»** del descarte, pero `backend/analisis/desconfianza.py` ya calcula `descarte`. Hay que actualizar 6-B.
5. **Población copa:** verificar que la «Copa de la División Profesional» boliviana (1650231) deba contar como copa nacional.
