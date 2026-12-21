"""Las condiciones del disparo del skill efe-clasificador (DEUDA 51, etapa 3).

    python -m backend.test_condiciones_efe

Para cada una de las 25, un caso True, uno False y uno None (sin dato), sobre
la DB demo: con filas que el test agrega a la base temporal o con el `Contexto`
armado a mano (un insumo puesto en su caché es lo que la condición lee).
`nada_en_juego` es None a propósito: la ficha no da el corte de la zona.
"""
import copy
import os
import sys
import tempfile

fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'OK ' if cond else 'FALLA'} {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))


def main():
    import contextlib
    import io
    tmp = tempfile.mkdtemp(prefix="sad_cond_efe_")
    from backend.seed_demo import seed
    with contextlib.redirect_stdout(io.StringIO()):
        seed(tmp)
    os.environ["SAD_DATA_DIR"] = tmp
    import backend.db as dbmod
    dbmod.BASE_DIR = tmp
    from backend.analisis import db as efedb
    efedb.saddb.BASE_DIR = tmp

    # disparo primero: es quien suma el módulo (el import al revés deja el dict vacío)
    from backend.analisis import disparo
    from backend.analisis import condiciones_efe as ce
    from backend.analisis import parte as cowork
    from backend.test_cowork import _parte
    import sqlite3

    def sql(q, args=()):
        con = sqlite3.connect(os.path.join(tmp, "sad.db"))
        con.execute(q, args)
        con.commit()
        con.close()

    FX = 900121          # LaLiga, Betis (543) – Sevilla (536), con hoja de 11 + 1 en cada lado
    VACIO = 900600       # Demo Sin Plantilla (599) – Demo Ascendido (598): sin partidos ni hoja

    def ctx(fx=FX, parte=None, **cache):
        c = disparo.Contexto(fx, parte)
        fx_over = cache.pop("fx_over", None)
        if fx_over is not None:
            c._cache["fx"] = None if fx_over is False else {**c.fx, **fx_over}
        c._cache.update(cache)
        return c

    def ev(nombre, c):
        return disparo._evaluar(nombre, c)

    def trio(nombre, c_si, c_no, c_nada):
        v = (ev(nombre, c_si), ev(nombre, c_no), ev(nombre, c_nada))
        check(f"{nombre}: True / False / None", v == (True, False, None),
              f"{v} · errores: {[x._cache.get('_errores') for x in (c_si, c_no, c_nada)]}")

    # ── el registro ──────────────────────────────────────────────────────────
    import yaml
    yml = yaml.safe_load(open(os.path.join(os.path.dirname(__file__), "..", ".claude", "skills", "efe-clasificador",
                                           "condiciones.yaml"), encoding="utf-8"))
    nuestras = set(yml) - {"parejas_nuevas"}          # parejas_nuevas es del DTP
    check("las 25 condiciones del yaml del EFE (menos parejas_nuevas) están en el módulo",
          set(ce.CONDICIONES) == nuestras and len(nuestras) == 25, set(ce.CONDICIONES) ^ nuestras)
    check("disparo las sumó todas y ninguna choca con la semilla",
          all(disparo.CONDICIONES.get(k) is f for k, f in ce.CONDICIONES.items())
          and not [r for r in disparo.REPETIDAS if r[1] == "condiciones_efe"], disparo.REPETIDAS)

    # ── la hoja ──────────────────────────────────────────────────────────────
    tit = lambda n, gk=None: [{"player_id": i, "jugador": f"J{i}", "titular": 1,  # noqa: E731
                               "posicion": "G" if i == (gk or 1) else "M", "formacion": "4-3-3"} for i in range(1, n + 1)]
    trio("hoja_incompleta", ctx(efe_hoja_a=tit(10)), ctx(), ctx(VACIO))

    parte_sis = lambda a, b: {"equipos": {"a": {"perfil": {"sistema": a}}, "b": {"perfil": {"sistema": b}}}}  # noqa: E731
    hoja = {r["team_id"]: r["formacion"] for r in dbmod.query(
        "sad", "SELECT DISTINCT team_id, formacion FROM alineaciones WHERE fixture_id=?", (FX,))}
    ok_a, ok_b = hoja[543], hoja[536]
    otro = "5-3-2" if ok_a != "5-3-2" else "3-5-2"
    trio("sistema_distinto_hoja", ctx(parte=parte_sis(otro, ok_b)), ctx(parte=parte_sis(f"{ok_a} (bloque medio)", ok_b)),
         ctx())

    pit = "2026-07-02 "
    trio("once_tardio", ctx(efe_xi_parte={"a": {"capturadoEn": pit + "20:50:00"}}),
         ctx(efe_xi_parte={"a": {"capturadoEn": pit + "19:00:00"}, "b": {"capturadoEn": pit + "20:00:00"}}),
         ctx(efe_xi_parte={}))

    # ── el arco ──────────────────────────────────────────────────────────────
    gk = lambda *ns: {"onces": 5, "jugadores": {i + 1: {"titular": n, "posicionHabitual": "G"}  # noqa: E731
                                                for i, n in enumerate(ns)}}
    trio("arqueros_alternados",
         ctx(efe_onces_a=gk(3, 2), efe_onces_b=gk(5)),
         ctx(efe_onces_a=gk(5), efe_onces_b=gk(5), efe_hoja_a=tit(11), efe_hoja_b=tit(11)),
         ctx(efe_onces_a={"onces": 0}, efe_onces_b={"onces": 0}))
    check("arqueros_alternados: el titular de hoy no es el que más atajó",
          ev("arqueros_alternados", ctx(efe_onces_a=gk(5), efe_onces_b=gk(5), efe_hoja_a=tit(11, gk=7),
                                        efe_hoja_b=tit(11))) is True)

    # ── bajas, sanciones, banco ──────────────────────────────────────────────
    no_bajas = ctx()        # la demo trae bajas de 543 y 536 con otra fecha
    v_no = ev("bajas_api", no_bajas)
    sql("INSERT OR REPLACE INTO jugador_bajas (player_id, team_id, season, tipo, detalle, fecha) "
        "VALUES (999001, 543, 2025, 'Missing Fixture', 'Lesión', '2026-07-02')")
    check("bajas_api: True / False / None", (ev("bajas_api", ctx()), v_no, ev("bajas_api", ctx(VACIO)))
          == (True, False, None))

    trio("sancionados",
         ctx(sanciones={"a": {"sancionados": [{"nombre": "X", "tipo": "roja"}]}, "b": {"sancionados": []}}),
         ctx(sanciones={"a": {"sancionados": []}, "b": {"sancionados": [], "sinPreviosEnLaFase": "…"}}),
         ctx(sanciones={"a": {"sancionados": [], "conteoParcial": "1 de 3"}, "b": {"sancionados": [], "sinRegla": "…"}}))

    j = lambda g, a=0: {"golesDesdeBanco": g, "asistenciasDesdeBanco": a}  # noqa: E731
    trio("banco_decisivo",
         ctx(efe_banco={"a": {"lista": [j(0, 1)]}, "b": {"lista": []}}),
         ctx(efe_banco={"a": {"lista": [j(0)]}, "b": {"lista": [j(0)]}}),
         ctx(efe_banco=None))

    top = {}
    for t in (543, 536):
        f = dbmod.query_one("sad", "SELECT player_id, SUM(goles) AS g FROM jugador_stats WHERE team_id=? "
                                   "GROUP BY player_id ORDER BY g DESC LIMIT 1", (t,))
        top[t] = f["player_id"]
    banca = lambda *ids: [{"player_id": i, "jugador": f"S{i}", "titular": 0, "posicion": "F"} for i in ids]  # noqa: E731
    con_top = lambda t: [*tit(10), {"player_id": top[t], "jugador": "T", "titular": 1, "posicion": "F"}]  # noqa: E731
    trio("goleador_al_banco",
         ctx(efe_hoja_a=tit(11) + banca(top[543], 70, 71, 72, 73), efe_hoja_b=con_top(536)),
         ctx(efe_hoja_a=con_top(543), efe_hoja_b=tit(11) + banca(70, 71, 72, 73, 74)),
         ctx(efe_hoja_a=tit(5), efe_hoja_b=tit(5)))

    # ── el bloque F y el EFE del parte ───────────────────────────────────────
    with contextlib.redirect_stdout(io.StringIO()):
        cowork.guardar(_parte(VACIO))
    guardado = disparo._parte_guardado(VACIO)
    sin_rojo = copy.deepcopy(guardado)
    con_rojo = copy.deepcopy(guardado)
    con_rojo["equipos"]["a"]["fuera"] = [{"nombre": p["nombre"], "estado": "baja", "motivo": "lesión"}
                                         for p in con_rojo["equipos"]["a"]["plantel"] if p["zona"] == "DEF"]
    sin_plantel = copy.deepcopy(guardado)
    for l in "ab":
        sin_plantel["equipos"][l]["plantel"] = []
    trio("zona_reducida", ctx(VACIO, con_rojo), ctx(VACIO, sin_rojo), ctx(VACIO, sin_plantel))

    formado = copy.deepcopy(guardado)
    formado["equipos"]["b"] = copy.deepcopy(formado["equipos"]["a"])
    sin_puntos = copy.deepcopy(guardado)
    for l in "ab":
        for b in sin_puntos["equipos"][l]["bloques"].values():
            b["declarado"] = False
    trio("sin_formacion", ctx(VACIO, guardado), ctx(VACIO, formado), ctx(VACIO, sin_puntos))

    trio("matchup_no_neutro", ctx(parte={"matchup": {"diagnostico": "DESFAVORABLE"}}),
         ctx(parte={"matchup": {"diagnostico": "NEUTRO"}}), ctx())

    # ── el DT ────────────────────────────────────────────────────────────────
    trio("dt_sin_base", ctx(efe_dt_base_a={}, efe_dt_base_b={"nombre": "B"}),
         ctx(efe_dt_base_a={"nombre": "A"}, efe_dt_base_b={"nombre": "B"}),
         ctx(efe_dt_base_a=None, efe_dt_base_b=None))
    trio("dt_desde_por_confirmar",
         ctx(efe_dt_base_a={"nombre": "A", "desdeConfirmar": True, "fiable": True}, efe_dt_base_b={}),
         ctx(efe_dt_base_a={"nombre": "A", "desdeConfirmar": False, "fiable": True},
             efe_dt_base_b={"nombre": "B", "desdeConfirmar": False, "fiable": True}),
         ctx(efe_dt_base_a={}, efe_dt_base_b={}))

    dts = lambda ma, mb, **extra_a: {"equipos": {  # noqa: E731
        "a": {"dt": {"nombre": "Juan Pérez", "meses": ma, **extra_a}}, "b": {"dt": {"nombre": "Luis Gómez", "meses": mb}}}}
    sin_banco = {"efe_banco_hoy_a": "", "efe_banco_hoy_b": ""}
    trio("dt_semana",
         ctx(parte=dts(18, 0.1), **sin_banco),
         ctx(parte=dts(18, 3), **sin_banco),
         ctx(efe_dt_base_a={}, efe_dt_base_b={}, **sin_banco))
    check("dt_semana: el banco de la hoja distinto del DT de la base",
          ev("dt_semana", ctx(efe_dt_base_a={"nombre": "Juan Pérez"}, efe_banco_hoy_a="Luis Gómez")) is True)
    check("dt_semana: un `dt.banco` declarado (suspendido)",
          ev("dt_semana", ctx(parte=dts(18, 18, banco={"motivo": "suspendido", "quien": "X"}), **sin_banco)) is True)

    # las hojas de los partidos anteriores, con el DT en el banco
    previos = {t: [r["id"] for r in dbmod.query(
        "sad", "SELECT id FROM fixtures WHERE (home_team_id=? OR away_team_id=?) AND status_short='FT' "
               "AND date < '2026-07-02' ORDER BY date DESC LIMIT 3", (t, t))] for t in (543, 536)}

    def bancos(team, nombres):
        sql("DELETE FROM alineaciones WHERE player_id BETWEEN 990000 AND 990099")
        for t, ns in ((543, nombres.get(543, [])), (536, nombres.get(536, []))):
            for fid, n in zip(previos[t], ns):
                sql("INSERT INTO alineaciones (fixture_id, team_id, formacion, entrenador, player_id, jugador, "
                    "posicion, titular) VALUES (?,?,?,?,?,?,?,1)", (fid, t, "4-4-2", n, 990000 + len(n) + fid % 50,
                                                                  "X", "M"))
    bancos(None, {543: ["Juan Nuevo", "Juan Nuevo", "Pedro Viejo"], 536: ["Carlos Largo"] * 3})
    si = ev("dt_dos_partidos", ctx(efe_banco_hoy_a="Juan Nuevo", efe_banco_hoy_b="Carlos Largo"))
    bancos(None, {543: ["Juan Nuevo"] * 3, 536: ["Carlos Largo"] * 3})
    no = ev("dt_dos_partidos", ctx(efe_banco_hoy_a="Juan Nuevo", efe_banco_hoy_b="Carlos Largo"))
    nada = ev("dt_dos_partidos", ctx(efe_banco_hoy_a="", efe_banco_hoy_b="", efe_dt_base_a={}, efe_dt_base_b={}))
    check("dt_dos_partidos: True / False / None", (si, no, nada) == (True, False, None), (si, no, nada))
    sql("DELETE FROM alineaciones WHERE player_id BETWEEN 990000 AND 990099")
    check("dt_dos_partidos: sin hojas, la llegada del parte cuenta si la base la cubre (3 meses: no)",
          ev("dt_dos_partidos", ctx(parte=dts(3, 3), **sin_banco)) is False)
    check("dt_dos_partidos: sin partidos en la base antes de la llegada, sin dato",
          ev("dt_dos_partidos", ctx(VACIO, parte=dts(18, 18), **sin_banco)) is None)

    trio("misma_base",
         ctx(parte=dts(18, 18)),
         ctx(parte=dts(18, 2)),
         ctx(efe_dt_base_a={}, efe_dt_base_b={}))

    # ── competición y etiquetas ──────────────────────────────────────────────
    trio("copa", ctx(fx_over={"league_id": 143, "liga": "Copa del Rey"}), ctx(), ctx(fx_over=False))
    trio("club_peruano", ctx(fx_over={"home_pais": "Peru"}), ctx(),
         ctx(fx_over={"home_pais": None, "away_pais": None, "pais_liga": None}))
    # en producción `teams.country` viene vacío: el país sale de la liga (etapa 5)
    check("club_peruano: sin país del equipo, el de la liga (Liga 1 de Perú → True)",
          ev("club_peruano", ctx(fx_over={"home_pais": None, "away_pais": None, "pais_liga": "Peru"})) is True)
    check("club_peruano: una liga sin país (World) no se adivina",
          ev("club_peruano", ctx(fx_over={"home_pais": None, "away_pais": None, "pais_liga": "World"})) is None)

    et = lambda *cs: [{"codigo": c} for c in cs]  # noqa: E731
    # dos hojas más con el mismo DT: hay formación dominante y la etiqueta ausente es un no
    bancos(None, {543: ["DT demo"] * 2, 536: ["DT demo"] * 2})
    for cond, cod in (("bloque_bajo", "BLOQUE_BAJO"), ("clasico", "CLASICO"), ("equipo_sorpresa", "EQUIPO_SORPRESA")):
        trio(cond, ctx(efe_etiquetas_a=et(cod), efe_etiquetas_b=et()),
             ctx(efe_etiquetas_a=et("LOCAL_FUERTE"), efe_etiquetas_b=et()),
             ctx(efe_etiquetas_a=None, efe_etiquetas_b=None))
    sql("DELETE FROM alineaciones WHERE player_id BETWEEN 990000 AND 990099")
    check("bloque_bajo: sin formación dominante en la base, la etiqueta ausente es sin dato",
          ev("bloque_bajo", ctx(VACIO, efe_etiquetas_a=et(), efe_etiquetas_b=et())) is None)
    check("las etiquetas reales del calendario se leen sin error",
          all(ev(n, ctx()) in (True, False, None) and not (ctx()._cache.get("_errores"))
              for n in ("bloque_bajo", "clasico", "equipo_sorpresa")))

    # ── la serie del equipo (partidos sintéticos de los dos equipos demo) ────
    for i, (gh, ga) in enumerate(((0, 1), (1, 1), (0, 2))):
        sql("INSERT INTO fixtures (id, date, status_long, status_short, league_id, league_season, home_team_id, "
            "away_team_id, goals_home, goals_away, fulltime_home, fulltime_away) "
            "VALUES (?,?, 'Match Finished', 'FT', 140, 2025, 599, 598, ?,?,?,?)",
            (990100 + i, f"2026-11-0{i + 1} 20:00:00", gh, ga, gh, ga))
    # 599 de local, tres sin ganar; 598 de visita, con victorias
    trio("racha_sin_ganar", ctx(VACIO), ctx(VACIO, fx_over={"home_team_id": 598, "away_team_id": 598}),
         ctx(VACIO, fx_over={"home_team_id": 777777, "away_team_id": 777777}))
    trio("tres_en_condicion", ctx(VACIO), ctx(VACIO, fx_over={"home_team_id": 598, "away_team_id": 599}),
         ctx(VACIO, fx_over={"home_team_id": 777777, "away_team_id": 777777}))

    trio("k_insuficientes", ctx(VACIO), ctx(), ctx(fx_over=False))

    # ── nada_en_juego: sin dato a propósito ──────────────────────────────────
    check("nada_en_juego: None siempre (la ficha no da el corte de la zona)",
          ev("nada_en_juego", ctx()) is None and ev("nada_en_juego", ctx(VACIO, guardado)) is None)

    # ── el disparo entero sigue andando con el módulo ────────────────────────
    d = disparo.disparadas(FX)
    mias = set(ce.CONDICIONES)
    check("disparadas: ninguna condición del EFE queda como no implementada",
          not (mias & set(d["condicionesNoImplementadas"])), d["condicionesNoImplementadas"])

    print("\nTODO OK" if not fallos else f"\n{fallos} FALLAS")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
