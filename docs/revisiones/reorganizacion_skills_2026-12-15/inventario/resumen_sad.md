# Inventario sad-analysis (v4.8): resumen

Fuentes: `SKILL.md` entero, `references/` (ley_regresion_nivel, ley_marcador, ley_fe_perdida, motor_tension_favorito, casos_referencia) y `HISTORIAL.md` (solo para buscar reglas que vivan únicamente ahí). Archivo: `inventario_sad.json`, 264 entradas, prefijo `SAD-`.

## Conteo

| tipo | n | chars_hoy | chars_ficha |
|---|---|---|---|
| ficha | 214 | 67.400 | 86.500 |
| calculo | 11 | 7.600 | 3.400 |
| metodo | 13 | 5.000 | 2.000 |
| principio | 10 | 2.200 | 2.200 |
| retirar | 10 | 15.600 | 0 |
| historial | 6 | 4.300 | 0 |
| **total** | **264** | **102.200** | **94.100** |

- `chars_hoy` reparte cada línea entre las entradas que la citan, casos incluidos (las fuentes sin HISTORIAL suman 107 K; lo que falta son títulos, filas del glosario y líneas en blanco).
- `chars_ficha` es generoso: cuenta la regla, «aplica cuando», el campo, un ejemplo, un contraejemplo y ~140 de claves YAML por ficha. Las fichas de cuatro listas (41 en total: hechos de la espina, lo que no es hecho, lo medido que no es motivo, lo que no es dato) ocupan 16 K si van una por elemento y **~5 K si cada lista es una ficha con sus elementos**: con listas agrupadas, el total baja a ~83 K.
- **Lo que el analista cargaría**: método (~2 K) + principios (~2,2 K) + las fichas que disparan. Con 113 fichas de disparo `dato`, el expediente puede filtrar; las 25 `siempre` (~9 K) van en todos los partidos. Estimado por partido: **~25-35 K** contra los ~100 K de hoy (SKILL 76 K + la referencia vigente).
- Retiradas: 15,6 K de referencias suspendidas (Poisson v6, Fe Perdida, Tensión) que hoy se distribuyen con el skill.

## El método propuesto

1. **Insumos y orden**: leer la API (SAD-M-insumos); K y burbujas antes que las cuotas (SAD-M-orden, SAD-0-anclaje).
2. **Prefiltro Ley 4**: escenario del XI por equipo (SAD-0.5-escenario, -mismo-xi, -rotacion-copa, -bajas-zona, -rotacion-defensiva).
3. **Las K**: extracción y fusión (SAD-T-fusion, SAD-T-antitautologia, SAD-1A-*); 6 gatillos (SAD-1B-*); K habla o calla (SAD-1F-k-calla, SAD-J-k-calla); lectura K (SAD-1G, SAD-1H).
4. **Trayectoria** (SAD-1.5-fases, -activacion) y **Ley 3** (SAD-J-ley3-primaria, SAD-5-ley3-*).
5. **Espina**: calibración y tarjeta → cuatro pasos (SAD-1.6-p1 … p4) → reglas (a)-(i) con la lista de hechos (SAD-1.6-espina-hecho-*) y la de lo que no lo es (SAD-1.6-nohecho-*).
6. **Reventón**: una línea por equipo (SAD-1.7-linea, SAD-1.7a … k).
7. **Auditoría 1** (SAD-AUD1-no-victoria, SAD-AUD-inversion) y **DC trampa** (SAD-2-*).
8. **Marcador** dentro del acotado (SAD-3.5-*).
9. **No-victoria** (SAD-4-*) y **regresión** (SAD-5-*, SAD-R-*).
10. **Síntesis**: tres fuentes (SAD-6A-*), probabilidades y descarte (SAD-6B-*), falsador (SAD-6C-*), lectura integrada (SAD-6D-*), copa nacional (SAD-6E-*), entrar (SAD-6F-*).
11. **Auditoría 2** (SAD-M-aud2) y **recibo** (SAD-M-recibo).

## Los principios propuestos

SAD-P-solo-dato · SAD-P-k60-lectura · SAD-P-numero-mercado · SAD-P-disciplina33 · SAD-P-hecho-del-partido · SAD-P-riesgo-freno · SAD-P-confianza-no-numero · SAD-P-ley9 · SAD-P-no-copiar · SAD-P-once-oficial. Dos más tenían forma de principio y quedaron como ficha para no pasar de 10: SAD-T-descriptivas y SAD-1C-constante-no-resultado. SAD-P-confianza-no-numero y SAD-P-once-oficial resumen varias viñetas y no tienen una frase propia en el texto.

## Conflictos, duplicados, reglas dispersas y reglas fuera del SKILL

**En conflicto**
- **El empate**: SAD-6B-empate-mercado (el empate parte del mercado) frente a `pronostico.lecturas` (COWORK.md:1274-1280: el empate sale de 100 − las dos lecturas y «la regla del empate no aplica»). El SKILL no menciona las lecturas.
- **El delta**: SAD-R-mercado-delta-manda («cuando contradice al nivel, prevalece el delta», en la referencia vigente) frente a SAD-6A-delta-ya-esta / -delta-sin-noticia. Lo marqué `retirar`; falta confirmarlo.
- **«El value no cura el reset»** (SAD-R-value-reset) habla en clave de valor, y el parte no busca valor. Lo marqué `retirar`.
- **El extremo sin hecho**: SAD-1.6g-extremo-sin-hecho manda ir al corte más frecuente; la viñeta siguiente (SKILL:266) dice que leer el corte sin hecho no funcionó. Propongo pasar la 266 a historial.
- **Pisos de no-victoria**: SAD-AUD1 (≥ 25 % / ≥ 15 %), SAD-4-minimo-underdog y SAD-4-proporcional chocan con el número del mercado (6-B). 6-B lo salva publicando los dos números, pero no dice cuál va en `probabilidades`.
- **Margen de μ < 0,30**: SAD-5-margen-030 deja el 1X2 «cerca de unXDos»; 6-B lo deja en el mercado.
- **Truncar la ventana** (SAD-R-corte-contexto) contradice que la fórmula no se toca (CLAUDE.md, `ventanaNivel`).
- **Hechos del extremo y del riesgo**: la (g) y la (i) de 1.6 tienen listas distintas. La rotación o el descanso confirmados valen en la (i) y en la (g) no figuran.

**Duplicados**
- 1.6 g y 1.6 i: los dos «se rehace con el once oficial». Propongo una sola ficha.
- Las Prohibiciones (SKILL:509-520) repiten fichas casi una por una.
- La Auditoría 2 repite diez fichas.
- El falsador, la espina y el 1X2 están copiados en COWORK.md.
- La tabla de bins está igual en ley_marcador (suspendida) y en ley_regresion_nivel.

**Contrato y texto viejos**
- `openapi.yaml` (LecturaSadParte.espina) todavía describe la espina «neutra».
- 6-B dice «hasta que la app tenga el campo, el descarte va en unXDos.texto», pero `pronostico.descarte` ya existe.

**Reglas que solo viven en una referencia**
- casos_referencia: SAD-0.5-rotacion-defensiva y SAD-1B-recibido-posterior (este gatillo no está entre los 6 del SKILL).
- ley_regresion_nivel: SAD-R-signo-etiqueta, -sin-datos, -nivel-inflado, -copa-deprime, -corte-contexto, -composicion-ventana, -h2-h3, -posesion y -camino-trampa.

**Reglas que solo viven en el historial o en el código**
- El nombre `1X2-CARGA-CONTRA-RIESGO` está solo en HISTORIAL y en el código (SAD-H-carga-guardia).
- La decisión «con 3+ partidos no se afloja la (i)» está solo en HISTORIAL (SAD-H-no-sigue-3mas).
- El aviso `ensayo.espina` (el ensayo cuenta la espina) existe en parte.py y COWORK, no en el skill.
- `RIVAL-RESISTE` y `HANDICAP-APRETADO` están pedidas y no existen.

## Qué conviene que verifique la máquina

Inventario: 25 con recibo, 85 `recibo_posible`, 45 `dato` y 70 de criterio. Van ordenadas por lecciones mal aplicadas:

1. **El descarte** (SAD-6B-descarte), 13 mal aplicadas de 14. Hoy no hay ningún chequeo. Recibo posible: un `faltan` si falta `pronostico.descarte`, y COHERENCIA (Jev) cuando la frase excluye un resultado distinto del que calcula la app.
2. **El marcador** (SAD-3.5-dentro-acotado), 9 mal aplicadas de 17. Determinista: el marcador declarado contra los cuatro del acotado, y si sale de ahí, el falsador debe tener vía (SAD-6C-fuera-acotado). Lo mismo para el ganador del marcador contra el elegido del 1X2 (SAD-1.6h-marcador-1x2) y para el margen apretado o Sudamérica (SAD-3.5-margen-apretado, SAD-3.5-sudamerica-apretado, como dato `HANDICAP-APRETADO`).
3. **El falsador** (SAD-6C-*), 8 mal aplicadas de 12. Hoy solo se controla que exista. Recibo posible: que cada cláusula traiga «(1X2)» o «(marcador)», que no haya «A y B» y que no use palabras de volumen (xG, remates, posesión) en una cláusula del 1X2.
4. **La espina** (SAD-1.6c y sus listas), 16 mal aplicadas y 76 fallos de 143. ESPINA-VS-RIESGO y ESPINA-SIGUE-EN-EXTREMO solo controlan que se diga, no que el hecho sea de la lista. Recibo posible: la guía `condicion` con T.54/ESCALA o con el extremo de la condición (SAD-1.6e-*), la coherencia entre espina y marcador (1.6 h) y la guía `pronostico` contra el riesgo alto (1.6 i). DEUDA 51 deja la espina fuera de la máquina hasta medirla.
5. **K y extremo, reventón y FAMILIA** (3 mal aplicadas cada uno). Ya tienen alerta `dato`. Faltan como dato DIV-MOTOR-MERCADO (SAD-6A-div) y la doble oportunidad trampa (SAD-2-dc-trampa), que son umbrales sobre la cuota.
6. **Entrar** (2-3 mal aplicadas). El recibo ya pide el motivo. Recibo posible: rechazar F3, el riesgo o DESCONFIAR como único porqué (SAD-6F-no-repetir-app).
7. **Datos que el backend debería entregar calculados**: gatillos 1B (resets, desaceleraciones, sequías, N subidas), la composición de la ventana, la hora de la baja contra la última captura (SAD-6B-nodato-bajas-publicadas) y el delta con su dirección (SAD-6A-delta-*).

## Preguntas para el usuario

1. ¿Se retiran la tabla del mercado de ley_regresion_nivel («prevalece el delta», escalón/goteo, casa afilada) y «el value no cura el reset»?
2. Con `pronostico.lecturas`, ¿la regla del empate (6-B) sigue viva sobre el empate que resulta, o se retira?
3. ¿En `probabilidades` van los pisos de no-victoria (Auditoría 1, mínimo del underdog) o el número del mercado? ¿Y con μ < 0,30 manda el motor o el mercado?
4. ¿Unificamos las listas de hechos de 1.6 (g) e (i) en una sola? La rotación o el descanso confirmados, ¿valen también en el extremo?
5. ¿La viñeta «leer el corte en el extremo sin hecho tampoco funcionó» pasa a historial?
6. ¿Las cuatro listas cerradas van como una ficha cada una o una ficha por elemento? Una ficha por elemento deja que el veredicto elija el id exacto; una por lista ahorra unos 11 K.
7. ¿Entran al skill las reglas que hoy viven solo en casos_referencia (rotación solo defensiva, gatillo del estallido posterior de k_goles_recibido) y en ley_regresion_nivel (corte de contexto, composición de la ventana, sin datos)? ¿Y el aviso `ensayo.espina`?
8. ¿La Auditoría 2 se reemplaza por la lista de fichas que disparan?
