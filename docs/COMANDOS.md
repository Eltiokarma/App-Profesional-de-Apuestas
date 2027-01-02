# SAD · Comandos

La lista entera de comandos del proyecto. Se sacó de `CLAUDE.md` el 02/12/2026
porque ese archivo se carga en cada paso de cada agente y un analista de partido
no corre ninguno de estos. Quien toca código, la lee acá.

```bash
# web
npm install && npm run dev        # http://localhost:5173
npm run build                     # typecheck + build (SIEMPRE antes de commitear)
npm run test:motor                # motor TS verificado contra docs/MOTOR_SAD_EXTRACCION.md
npm run test:kview                # capa de visualización de las K (3 valores por gráfica)
npm run test:burbuja              # reventón de burbuja: espejo TS vs vectores dorados (docs/REVENTON.md)
npm run test:familias             # otras burbujas (DC, márgenes, goles): espejo TS vs vectores dorados (python -m backend.test_familias)
node scripts/audit-movil.mjs /tmp/capturas 360 2400  # vista de teléfono: captura de cada pantalla + desbordes (instrucciones en el script)

# backend (junto a las 4 .db en la raíz, o SAD_DATA_DIR)
pip install -r backend/requirements.txt
python -m uvicorn backend.app:app --port 8000
python -m backend.test_api        # verificaciones del contrato (305 checks)
python -m backend.test_en_vivo    # ciclo en vivo: cuotas en juego por liga (sin red)
python -m backend.test_cuotas_lote # cuotas prepartido: lote por fecha vs por fixture (presupuesto)
python -m backend.test_jugadores  # presupuesto de jugadores: TTL separado y padrón de ligas
python -m backend.test_despensa   # despensa en bloque: TTL honesto y canonización
python -m backend.test_ficha      # ficha de partido (alineaciones/eventos/stats, fase A del DTP)
python -m backend.test_dtp        # DTP: cadena rodante, anti-hindsight y sin búsqueda web
python -m backend.test_calendario # calendario SAD: bloque G del EFE calculado (sin IA)
python -m backend.test_cronologia  # cronología SAD: los partidos del timeline, calculados
python -m backend.test_eliminatoria # quién pasó una llave (penales, global, prórroga): ficha, timeline, veredicto y ELIMINATORIA-AL-REVES
python -m backend.test_sanciones  # sancionados de la base (roja, doble amarilla, ciclo de amarillas) y el escaneo preventivo
python -m backend.test_ventana_nivel # de qué partidos está hecho el nivel del motor (amistosos, internacionales) y la fiabilidad de μ que baja con 3+ amistosos (860)
python -m backend.test_identidad  # quién es quién (jugador y DT): la regla única de backend/identidad.py, con cada caso real
python -m backend.test_arquitectura # el escaneo preventivo del CÓDIGO: cada clase de falla de docs/FALLAS.md con su guardia (identidad en un lugar, tests en CI, contrato, excepts con motivo, rutas que existen)
python -m backend.test_preflight  # chequeo previo del EFE: qué va a costar antes de gastar
python -m backend.test_cowork    # parte de Cowork: bloque F calculado y cruce del once
python -m backend.test_burbuja   # reventón de burbuja: mismos vectores dorados que el TS
python -m backend.test_jev       # adaptador de Jev (System One): sin clave corre simulado y no decide
python -m backend.test_coherencia # guardrail semántico del parte (Jev): etiqueta la prosa, el código compara con el número
python -m backend.test_simulacion # simulación de apuesta: plana (control), Kelly entero/½/¼ y martingala desde el 28/10/2026, con la versión de cada skill
python -m backend.test_costumbre  # la costumbre de ser favorito (01/12/2026): parte de sus 40 partidos de liga anteriores como favorito por nivel
python -m backend.test_cierre     # cierre de torneo en Sudamérica y México (02/12/2026): lo que le queda al equipo; señal de NO apostar de la Simulación
python -m backend.test_especialista # el especialista por equipo: la historia (02/12/2026, partidos jugados), la ficha y la voz antes del pitazo (05/12/2026)
python -m backend.test_hincha      # el hincha único (02/01/2027, en prueba): las mismas cinco preguntas para cualquier equipo
python -m backend.test_expediente  # el expediente del partido (02/12/2026): una llamada con lo que traían ocho, burbujas recortadas, banco una vez y el ciego respetado; el expediente del cierre se prueba en test_ciego
python -m backend.test_historial  # el historial de cada ficha (lo aprendido, por clase y solo de partidos anteriores) y pronostico.razon (02/01/2027)
python -m backend.test_semaforo   # el semáforo del elegido por las ESPINAS (13/11/2026; antes 11/11): dónde no meter plata, no la cuota; la regla vive en docs/METODO_APUESTA.md y no entra al parte
python -m backend.backtest_semaforo_razones --desde-json partes.json # el semáforo CALIBRADO POR RAZONES hacia atrás: peso de cada razón previa del parte en los verdes perdidos, verde→amarillo y amarillo→verde, comprobado por corte temporal; --tabla da los PESOS de semaforo.py (25/11/2026) · test_backtest_semaforo_razones
python -m backend.test_ciego      # el 1X2 ciego: sellado antes de ver la cuota (las cuotas tapadas a Cowork hasta el sello) y medido contra la casa por acierto (22/11/2026)
python -m backend.backtest_calibracion_lecturas --api --guardar partes.json # las dos lecturas (¿gana el local?, ¿gana el visitante?) calibradas contra los resultados: corte 80/20 por previo, semana a semana y la curva del publicado sobre el ciego (24/11/2026; --desde-json para rehacer) · test_backtest_calibracion_lecturas
python -m backend.test_lista_partidos # la lista de Partidos: DESCONFIAR con la regla del parte, los 3 marcadores más probables y las ligas que analizamos (con parte en 30 días; el resto al desplegable) (13/11/2026)
python -m backend.contacto        # criterio de contacto (acierto tras 3 fallos seguidos) desde la API con el token de Cowork; lo corre la rutina del lunes (docs/METODO_APUESTA.md)
python -m backend.test_velocidad   # Aprendizaje y Simulación con caché: mismos números que sin caché, y solo se rehace lo que cambió (10/11/2026)
python -m backend.test_prensa    # qué veredictos llevan la crónica de prensa: importantes siempre + hasta el 50 % del día con los perdidos primero (13/11/2026)
python -m backend.test_modo_fallo # modo de fallo del veredicto (Jev): etiqueta para el dossier, no toca población ni métricas
python -m backend.backtest_burbuja --padron --calibrar # backtest del reventón en las ligas importantes: tasa por riesgo, lift por señal, regla del nivel, por liga, y la logística que propone los puntos (--horizonte/--liga/--muestra/--json; en el servidor: GET /analisis/burbujas/backtest?calibrar=true, maestro)
python -m backend.test_backtest_burbuja # anti-fuga y conteos del backtest, sobre la demo
python -m backend.backtest_burbuja_1x2 --padron # ¿la burbuja / las K mejoran el 1X2 del motor? M0-M6, corte temporal 80/20 y bootstrap, y el MERCADO sobre los mismos partidos (REVENTON §13; guarda .backtest_1x2.json)
python -m backend.test_backtest_1x2  # el método detecta un efecto real y no inventa uno (sintéticos + demo)
python -m backend.backtest_familias --padron # ¿las burbujas de doble oportunidad, márgenes (1+…4+) y goles predicen el partido siguiente mejor que la frecuencia del equipo? (REVENTON §15; --desde-json para historias bajadas de /constantes)
python -m backend.test_backtest_familias  # detecta un reventón plantado y no inventa uno
python -m backend.backtest_dc_record --padron # ¿el favorito gana MENOS con su racha sin perder de la condición en récord? estandarizado por fuerza y contra la cuota (REVENTON §15.3, 21/11/2026; --desde-dir para c/ y n/ bajados) · test_backtest_dc_record
python -m backend.backtest_forma_cuota --padron # el equipo contra sí mismo: ¿la forma de los últimos 10 oficiales del favorito o del rival avisa algo que la CUOTA no cobra? (METODO_APUESTA, 21/11/2026; --ultimos 5) · test_backtest_forma_cuota
python -m backend.backtest_rival_resiste --padron # ¿el rival que resiste (forma, racha sin perder, récord, perfil DC) le baja la victoria al favorito? contra el nivel en los años sin cuota, contra la casa, por liga y por SEGMENTO (gigantes, casa 70 %+: falla con/sin, cuánto caza; METODO_APUESTA, 21/11/2026) · test_backtest_rival_resiste
python -m backend.backtest_favorito_falla --padron # ¿el favorito que viene fallándole a lo esperado (residuo de sus últimos 5 contra el nivel, y contra la cuota de cada previo) gana menos? 5 años, por época, por liga y por segmento (caso City, 25/11/2026; --desde-dir para c/ n/ ligas.json cuotas.json bajados; medido: no contra el nivel) · test_backtest_favorito_falla
python -m backend.backtest_cierre_torneo --api --cache carpeta # ¿cuándo gana menos el favorito por nivel? cierre y arranque de torneo, Apertura y Clausura, quién no se juega nada, copas a 7 días, fecha FIFA y FAVORITO OCASIONAL, por región, país, año y liga, en 5 años (01/12/2026; --api baja con el token de Cowork; medido en METODO_APUESTA) · test_backtest_cierre_torneo
python -m backend.backtest_nivel_largo --padron # ¿un nivel LARGO (promedio de 1 o 3 años, puntos de 60) o el actual más el de 3 años predice el 1X2 mejor que el de 20 + goles de 5? corte temporal, todos, grandes y donde discrepan (caso City, 25/11/2026; --desde-dir; medido: el combinado sí, los grandes mucho) · test_backtest_nivel_largo
python -m backend.backtest_margen --padron # ¿por cuánto gana el favorito grande? gana por 1/2+/3+ por segmento y por liga, cuota justa del hándicap −1,5/−2,5, y si las burbujas del margen (sequía de goleadas del rival, del favorito) marcan dónde no entrar (REVENTON §15.4, 21/11/2026) · test_backtest_margen
python -m backend.backtest_semaforo_burbujas --padron # ¿las burbujas SOLAS pintan un semáforo que el pasado sostenga? el semáforo con la tarjeta en vez de la espina del analista, el cruce de las dos burbujas (acuerdan / chocan, por cuántas en el extremo) y señales del elegido y del rival, contra el nivel, la casa y por liga (REVENTON §19, 21/11/2026) · test_backtest_semaforo_burbujas
python -m backend.backtest_reventon_cruzado --padron # ¿cuándo revienta una burbuja? lo que el riesgo no mira: los GOLES de la racha (ganar recibiendo, por la mínima, perder sin anotar) y la PERIODICIDAD (el largo contra su típico de toda la historia, la temporada y el último año), en las tres familias y en el favorito que viene ganando: cuándo no apostar (REVENTON §20, 21/11/2026) · test_backtest_reventon_cruzado
python -m backend.backtest_unxdos_motor --padron # el 1X2 del motor desde μ: logística calibrada contra frecuencia y contra el Poisson sobre μ (MOTOR §5.6; --desde-dir para historias bajadas de /constantes y /niveles) · test_backtest_unxdos_motor
python -m backend.seed_demo       # DBs demo con esquemas reales (./demo_data)
python -m backend.backtest_gap    # backtest §5 muestreado (--muestra/--liga/--horizonte/--calibrar/--por-liga)
python -m backend.fase0_ligas      # ¿qué ligas sumar? inventario de datos, μ por liga y reventón por liga, solo lee (29/10/2026; en Railway: nohup … > $SAD_DATA_DIR/fase0.log 2>&1 &, resumen en $SAD_DATA_DIR/fase0/resumen.txt; va en backend/ porque la imagen solo copia esa carpeta)
python -m backend.backtest_goles --padron # ¿las constantes de goles ACOTAN los goles? intervalo de dos goles, marcador acotado, mercado de más/menos 2,5 y ambos marcan, y si el marcador se repite (REVENTON §17, 30/10/2026) · test_backtest_goles
python -m backend.backtest_nivel_ventana --padron --fixture 1584455 # ¿el 1X2 del motor mejora con el nivel SIN amistosos o sin internacionales? actual vs variantes, por subconjunto y contra el mercado (860; --json; medido 30/10: no) · test_backtest_nivel_ventana
python -m backend.backtest_localia_liga --padron --fixture 1584455 # ¿el 1X2 del motor mejora con la LOCALÍA POR LIGA (encogida a la de todas) en vez de la global 0,382? todos, por liga y contra el mercado, y la tabla lista para copiar (860; --json; medido 30/10: −0,0017 en todos, nada con cuota: no) · test_backtest_localia_liga
python -m backend.backtest_forma --desde-dir carpeta  # ¿la forma de 5 SIN amistosos mejora el gap? (MOTOR §5; medido 26/10: no) · test_backtest_forma
python -m backend.medir_brecha_efe --api --cache carpeta # A6 del EFE: ¿el mayor EFE gana con y sin EFE-EMPATE-TECNICO, y la casa en los mismos partidos? (17/11/2026; token de Cowork) · test_medir_brecha_efe
python -m backend.backtest_culebra --api --cache carpeta # ley anticulebras: ¿tras locales/favoritos ganadores de la misma liga-día, el siguiente empata o cae más? (DEUDA 24; medido 07/11: no; --api baja con el token de Cowork, sin --api rehace lo bajado) · test_backtest_culebra

# ingesta (dueña de los datos; el backend HTTP sigue siendo de solo lectura)
python -m backend.ingesta.extractor --probar    # 1 request de prueba (API_FOOTBALL_KEY en .env)
python -m backend.ingesta.extractor --buscar "Copa Chile"  # descubrir IDs de torneos nuevos
python -m backend.ingesta.extractor             # fixtures hoy−3d..+10d (por FECHA, todas las temporadas) + cuotas NS (tope auto por plan)
python -m backend.ingesta.diagnostico --dia 2026-05-31 --api  # auditar huecos (NS/TBD vencidos) y contrastar un día con la API
python -m backend.ingesta.extractor --ventana-horas 6  # refresco ligero: solo cuotas de NS próximos
python -m backend.ingesta.jugadores             # plantillas/bajas/traspasos/DT de equipos con NS próximos (docs/JUGADORES.md)
python -m backend.ingesta.jugadores --solo-dt   # rehacer SOLO el DT vigente (1 request/equipo, sin TTL); en Railway: SAD_JUGADORES_SOLO_DT=1 una corrida
python -m backend.ingesta.jugadores --reintentar-vacios # re-pide YA los equipos sellados «sin datos» (antes del 24/09 un error de la API se sellaba así 30 días)
python -m backend.ingesta.jugadores --sondear 566 # qué devuelve la API de jugadores para un equipo (vigente, anterior, squads; 3 requests, no guarda)
python -m backend.ingesta.jugadores --dt-agenda # DT fresco de los que juegan en <= 2 días: alineación del último partido + /coachs si está viejo (corre en la corrida diaria)
python -m backend.ingesta.en_vivo               # 1 ciclo en vivo: marcador/minuto + odds_live (WAL)
python -m backend.ingesta.diag_vivo --hoy       # por qué un partido no tiene cuotas en juego (--fixture N, --api)
python -m backend.ingesta.diag_vivo --cobertura # qué ligas NO dan cuotas en vivo: capturados/jugados por liga, últimos 21 días (0 requests)
python -m backend.ingesta.diagnostico --interes # equipos de interés (torneos internacionales): ¿calendario, plantel y DT? (0 requests)
python -m backend.ingesta.ficha_partido        # alineaciones+eventos+stats de los partidos anteriores (3 req c/u)
python -m backend.ingesta.ficha_partido --estado  # qué ficha hay capturada y si trae grid/xG (0 requests)
python -m backend.analisis.despensa_bulk --listar  # despensa del repo: qué hay y qué edad tiene
python -m backend.ingesta.adelgazar [--aplicar]  # sad.db ($SAD_DATA_DIR o --db): borra mercados que nadie lee + retención + VACUUM (sin --aplicar solo mide); en Railway con SAD_ADELGAZAR=1 (la consola web mata el proceso)
python -m backend.ingesta.pipeline --out .      # regenera levels/constants/discreto desde sad.db (el mismo partido con dos ids entra una vez; --duplicados los lista)
python -m backend.ingesta.test_paridad          # test dorado vs DBs del pipeline viejo
python -m backend.ingesta.test_pipeline         # el pipeline rehace las derivadas en UNA transacción: quien lee nunca ve «no such table»
```

