"""Las 24 condiciones del disparo de diagnostico-tactico (DEUDA 51, etapa 3).

    python -m backend.test_condiciones_dtp

Para cada condición, un caso True, uno False y uno None. Las que leen los
insumos del DTP o el parte van con un `Contexto` armado a mano; las que
consultan la base (eventos, alineaciones, fixtures, partes anteriores), con un
mundo chico agregado a la DB demo: los equipos A, B, C y D y sus partidos.
"""
import json
import os
import sqlite3
import tempfile

fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'OK ' if cond else 'FALLA'} {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))


A, B, C, D = 9901, 9902, 9903, 9904
HOY1, HOY2, COPA = 990010, 990011, 990020          # A–B y B–C por jugarse; A–D eliminatoria
SIN_HISTORIA = 900600                                # de la demo: equipos sin partido anterior


def _mundo(dbmod):
    con = sqlite3.connect(dbmod.db_path("sad"))
    con.executemany("INSERT INTO teams (id, name, country) VALUES (?, ?, 'Spain')",
                    [(A, "Equipo A"), (B, "Equipo B"), (C, "Equipo C"), (D, "Equipo D")])
    fx = [  # id, fecha, local, visita, gl, gv, estado, ronda
        (990000, "2026-10-25 20:00:00", A, C, 0, 0, "FT", "Regular Season - 8"),
        (990001, "2026-11-01 20:00:00", A, C, 1, 1, "FT", "Regular Season - 9"),
        (990003, "2026-11-02 20:00:00", B, C, 2, 0, "FT", "Regular Season - 9"),
        (990002, "2026-11-08 20:00:00", C, A, 2, 0, "FT", "Regular Season - 10"),
        (990004, "2026-11-09 20:00:00", C, B, 0, 1, "FT", "Regular Season - 10"),
        (HOY1, "2026-11-15 20:00:00", A, B, None, None, "NS", "Regular Season - 11"),
        (HOY2, "2026-11-15 22:00:00", B, C, None, None, "NS", "Regular Season - 11"),
        (COPA, "2026-11-19 20:00:00", A, D, None, None, "NS", "Quarter-finals"),
    ]
    con.executemany("INSERT INTO fixtures (id, date, league_id, league_season, league_round, home_team_id, "
                    "away_team_id, goals_home, goals_away, fulltime_home, fulltime_away, status_short) "
                    "VALUES (?, ?, 140, 2026, ?, ?, ?, ?, ?, ?, ?, ?)",
                    [(i, d, r, h, a, gh, ga, gh, ga, e) for i, d, h, a, gh, ga, e, r in fx])

    def once(fid, tid, base, cambiados=0):
        pos = ["G", "D", "D", "D", "D", "M", "M", "M", "F", "F", "F"]
        return [(fid, tid, "4-3-3", base + k + (100 if k >= 11 - cambiados else 0), f"J{base + k}"
                 if k < 11 - cambiados else f"N{base + k}", pos[k], 1) for k in range(11)]
    filas = []
    for fid in (990000, 990001, 990002):
        filas += once(fid, A, 1000)                  # A: el mismo once tres veces
    filas += once(990004, B, 2000) + once(990004, C, 3000)
    con.executemany("INSERT INTO alineaciones (fixture_id, team_id, formacion, player_id, jugador, posicion, "
                    "titular) VALUES (?, ?, ?, ?, ?, ?, ?)", filas)
    con.executemany("INSERT INTO fixture_eventos (fixture_id, minuto, extra, tipo, detalle, equipo_id, jugador, "
                    "jugador_id, asistente, asistente_id) VALUES (?, ?, 0, ?, ?, ?, ?, ?, ?, ?)", [
        # 990002 (C 2-0 A): penal de C y sale un defensor titular de A (1001)
        (990002, 30, "Goal", "Penalty", C, "X", 3999, None, None),
        (990002, 70, "Goal", "Normal Goal", C, "Y", 3998, None, None),
        (990002, 60, "subst", "Substitution 1", A, "J1001", 1001, "S1", 1500),
        # 990004 (C 0-1 B): gol de jugada, cambian un medio de B y un delantero de C
        (990004, 40, "Goal", "Normal Goal", B, "J2009", 2009, None, None),
        (990004, 65, "subst", "Substitution 1", B, "J2006", 2006, "S2", 2500),
        (990004, 75, "subst", "Substitution 1", C, "J3009", 3009, "S3", 3500),
    ])
    con.commit()
    con.close()


def _partes(cowork):
    """Partes ya depositados de los partidos anteriores: el cierre que cada uno escribió."""
    def bloque(lado, via, activo):
        return {"equipo": lado, "cierre": {"m4Goles": [{"gol": "0-1", "via": via}],
                                           "mecanismoAbierto": {"activo": activo}}}
    partes = {
        990002: {"fixtureId": 990002, "dtp": {"bloques": [bloque("b", "", True)]}},          # A: sin fuente, activo
        990004: {"fixtureId": 990004, "dtp": {"bloques": [bloque("a", "pelota_parada", False),  # C
                                                          bloque("b", "transicion", False)]}},  # B
    }
    with cowork._conectar() as con:
        for fid, p in partes.items():
            con.execute("INSERT INTO parte_cowork (fixture_id, fecha, estado, parte_json, creado_en, actualizado_en) "
                        "VALUES (?, '2026-11-08', 'completo', ?, '2026-11-08', '2026-11-08')",
                        (fid, json.dumps(p)))


def main():
    tmp = tempfile.mkdtemp(prefix="sad_conddtp_")
    from backend.seed_demo import seed
    seed(tmp)
    os.environ["SAD_DATA_DIR"] = tmp
    import backend.db as dbmod
    dbmod.BASE_DIR = tmp
    from backend.analisis import db as efedb
    efedb.saddb.BASE_DIR = tmp

    from backend.analisis import condiciones_dtp as cd
    from backend.analisis import disparo
    from backend.analisis import parte as cowork

    _mundo(dbmod)
    _partes(cowork)

    def ctx(fid=HOY1, dtp="calc", parte=None, once=None, fx=None):
        c = disparo.Contexto(fid, parte)
        if dtp != "calc":
            c._cache["dtp"] = dtp
        if fx is not None:
            c._cache["fx"] = fx
        for l, v in (once or {}).items():
            c._cache[f"once_{l}"] = v
        return c

    def ev(nombre, c):
        return disparo._evaluar(nombre, c)

    def trio(nombre, c_si, c_no, c_nada):
        v = (ev(nombre, c_si), ev(nombre, c_no), ev(nombre, c_nada))
        check(f"{nombre}: True / False / None", v == (True, False, None), str(v))

    # ── el registro ──────────────────────────────────────────────────────────
    nombres = {"anterior_amistoso", "anterior_con_goles", "anterior_con_penal", "anterior_con_stats",
               "anterior_otra_competicion", "anterior_sin_stats", "bloque_improvisado", "cambio_atras_anterior",
               "cambio_de_dibujo", "casos_bloque_mixtos", "con_apertura_previa", "copa_o_eliminacion_cerca",
               "dtp_favorable", "favorable_en_espejo", "gol_recibido_igualado", "goles_sin_fuente_en_cadena",
               "mecanismo_abierto_rival", "mecanismo_activo", "mecanismo_candidato", "once_de_un_lado",
               "parejas_nuevas", "recibio_en_dos_seguidos", "sin_apertura_previa", "xi_rotado"}
    check("las 24 condiciones del skill están en el módulo", set(cd.CONDICIONES) == nombres,
          str(set(cd.CONDICIONES) ^ nombres))
    check("y el disparo las suma (ninguna repetida con la semilla ni con otro módulo)",
          nombres <= set(disparo.CONDICIONES)
          and not [r for r in disparo.REPETIDAS if r[0] in nombres], str(disparo.REPETIDAS))
    import yaml
    del_yaml = set(yaml.safe_load(open(os.path.join(os.path.dirname(__file__), "..", ".claude", "skills",
                                                    "diagnostico-tactico", "condiciones.yaml"), encoding="utf-8")))
    check("son exactamente las de condiciones.yaml del skill", del_yaml == nombres, str(del_yaml ^ nombres))

    # ── insumos a mano ───────────────────────────────────────────────────────
    def ant(**kw):
        base = {"fixtureId": 990002, "competicion": "LaLiga", "amistoso": False, "marcador": {"favor": 0, "contra": 0},
                "goles": [], "golesCuadran": True, "stats": {"tiros": "", "tirosAlArco": "", "xg": "", "pases": ""},
                "xi": {"formacion": "4-3-3", "titulares": [{"nombre": "X", "posicion": "D"}]}}
        return {**base, **kw}

    def ins(**kw):
        return {"partidoAnterior": ant(), "aperturaPrevia": None, "cambiosXi": None, "parejasNuevas": [],
                "casosBloque": [], **kw}

    def dos(a, b=None):
        return {"a": a, "b": b if b is not None else a}

    fx_liga = {"id": HOY1, "date": "2026-11-15 20:00:00", "liga": "LaLiga", "home_team_id": A, "away_team_id": B}
    sin_dtp = ctx(dtp=None)

    # la cadena: apertura previa
    con_ap = ins(aperturaPrevia={"pronosticoClave": "x", "fixtureId": 990002})
    trio("sin_apertura_previa", ctx(dtp=dos(ins(), con_ap)), ctx(dtp=dos(con_ap)), sin_dtp)
    trio("con_apertura_previa", ctx(dtp=dos(ins(), con_ap)), ctx(dtp=dos(ins())), sin_dtp)
    check("sin partido anterior: la apertura previa no existe",
          ev("sin_apertura_previa", ctx(dtp=dos({"partidoAnterior": None, "aperturaPrevia": None}))) is True)

    trio("casos_bloque_mixtos",
         ctx(dtp=dos(ins(casosBloque=[{"sostuvo": True}, {"sostuvo": False}]), ins())),
         ctx(dtp=dos(ins(casosBloque=[{"sostuvo": True}]), ins())),
         ctx(dtp=dos({"partidoAnterior": None})))

    # el partido que se cierra
    trio("anterior_amistoso", ctx(dtp=dos(ins(partidoAnterior=ant(amistoso=True)))), ctx(dtp=dos(ins())),
         ctx(dtp=dos({"partidoAnterior": None})))
    trio("anterior_otra_competicion",
         ctx(dtp=dos(ins(partidoAnterior=ant(competicion="Copa del Rey"))), fx=fx_liga),
         ctx(dtp=dos(ins()), fx=fx_liga), ctx(dtp=dos({"partidoAnterior": None}), fx=fx_liga))
    check("anterior_otra_competicion: `ultimoOnceDeLiga` porque fue de copa",
          ev("anterior_otra_competicion", ctx(dtp=dos(ins(ultimoOnceDeLiga={
              "nota": "el último partido fue de copa: si el once fue alternativo, el M1 se apoya en este"})),
              fx={**fx_liga, "liga": ""})) is True)
    check("anterior_otra_competicion: `ultimoOnceDeLiga` por falta de once no es otra competición",
          ev("anterior_otra_competicion", ctx(dtp=dos(ins(ultimoOnceDeLiga={
              "nota": "el último partido no tiene once capturado: …"})), fx=fx_liga)) is False)
    trio("anterior_con_goles", ctx(dtp=dos(ins(partidoAnterior=ant(goles=[{"minuto": 5, "aFavor": True}],
                                                                     marcador={"favor": 1, "contra": 0})))),
         ctx(dtp=dos(ins())), ctx(dtp=dos(ins(partidoAnterior=ant(marcador={"favor": None, "contra": None})))))
    con_st = ins(partidoAnterior=ant(stats={"tiros": "12", "tirosAlArco": "4", "xg": "", "pases": ""}))
    trio("anterior_con_stats", ctx(dtp=dos(con_st)), ctx(dtp=dos(ins())), ctx(dtp=dos({"partidoAnterior": None})))
    trio("anterior_sin_stats", ctx(dtp=dos(ins())), ctx(dtp=dos(con_st)), ctx(dtp=dos({"partidoAnterior": None})))

    igualado = ant(goles=[{"minuto": 10, "aFavor": False}], marcador={"favor": 0, "contra": 1})
    arriba = ant(goles=[{"minuto": 20, "aFavor": False}, {"minuto": 10, "aFavor": True}],
                 marcador={"favor": 1, "contra": 1})
    trio("gol_recibido_igualado", ctx(dtp=dos(ins(partidoAnterior=igualado))),
         ctx(dtp=dos(ins(partidoAnterior=arriba))),
         ctx(dtp=dos(ins(partidoAnterior={**igualado, "golesCuadran": False}))))
    check("gol_recibido_igualado: 0-0 sin goles es un no", ev("gol_recibido_igualado", ctx(dtp=dos(ins()))) is False)
    trio("mecanismo_candidato", ctx(dtp=dos(ins(partidoAnterior=ant(marcador={"favor": 0, "contra": 2})))),
         ctx(dtp=dos(ins(partidoAnterior=ant(marcador={"favor": 3, "contra": 1})))),
         ctx(dtp=dos(ins(partidoAnterior=ant(marcador={})))))

    # los eventos del partido que se cierra (base): A cerró 990002, B y C cerraron 990004
    trio("anterior_con_penal", ctx(HOY1), ctx(HOY2), ctx(SIN_HISTORIA))
    trio("cambio_atras_anterior", ctx(HOY1), ctx(HOY2), ctx(SIN_HISTORIA))
    trio("recibio_en_dos_seguidos", ctx(HOY1), ctx(HOY2), ctx(SIN_HISTORIA))

    # el once
    trio("xi_rotado", ctx(dtp=dos(ins(cambiosXi={"entraron": ["a", "b", "c", "d"]}))),
         ctx(dtp=dos(ins(cambiosXi={"entraron": ["a", "b", "c"]}))), ctx(dtp=dos(ins())))
    check("xi_rotado: el umbral es 4 y está anotado como no calibrado",
          cd.XI_ROTADO_MIN == 4 and "NO CALIBRADO" in (cd.__doc__ or "") + open(cd.__file__, encoding="utf-8").read())
    trio("cambio_de_dibujo",
         ctx(dtp=dos(ins(cambiosXi={"formacionAntes": "4-4-2", "formacionAhora": "4-3-3"}))),
         ctx(dtp=dos(ins(cambiosXi={"formacionAntes": "4-3-3", "formacionAhora": "4-3-3"}))),
         ctx(dtp=dos(ins(cambiosXi={"formacionAntes": "", "formacionAhora": "4-3-3"}), {"partidoAnterior": None})))
    con_xi = lambda p: ins(parejasNuevas=p)  # noqa: E731 — el XI de referencia viene en partidoAnterior.xi
    trio("parejas_nuevas",
         ctx(dtp=dos(con_xi([{"linea": "defensa", "jugadores": ["X", "Y"], "vecesJuntos": 0}]), con_xi([]))),
         # los dos lados son A, que tiene tres onces capturados: el vacío es un no
         ctx(dtp=dos(con_xi([])), fx={**fx_liga, "away_team_id": A}),
         ctx(dtp=dos(ins(partidoAnterior=ant(xi={"titulares": []})))))
    check("parejas_nuevas: B tiene un solo once previo, el vacío no es un no",
          ev("parejas_nuevas", ctx(dtp=dos(con_xi([])), fx={**fx_liga, "home_team_id": B})) is None)
    trio("once_de_un_lado", ctx(once={"a": [{"player_id": 1}] * 11, "b": None}),
         ctx(once={"a": None, "b": None}), ctx(fid=1))

    # el calendario: A juega una eliminatoria el 19/11, a cuatro días
    trio("copa_o_eliminacion_cerca", ctx(HOY1), ctx(HOY2), ctx(fid=1))

    # la cadena: los cierres de los partes anteriores
    trio("goles_sin_fuente_en_cadena", ctx(HOY1), ctx(HOY2), ctx(SIN_HISTORIA))
    trio("mecanismo_abierto_rival", ctx(HOY1), ctx(HOY2), ctx(SIN_HISTORIA))
    hoy_con_mec = {"fixtureId": HOY2, "dtp": {"bloques": [
        {"equipo": "a", "cierre": {"m4Goles": [{"gol": "1-0", "via": "transicion"}], "mecanismoAbierto": {"activo": True}}}]}}
    check("mecanismo_abierto_rival: el cierre del rival en el parte de hoy manda",
          ev("mecanismo_abierto_rival", ctx(HOY2, parte=hoy_con_mec)) is True)

    # ── del parte ────────────────────────────────────────────────────────────
    def bloque(lado, ramas=None, chk=None, activo=False, veredicto=""):
        return {"equipo": lado,
                "apertura": {"m2": {"veredicto": veredicto, "checklistBloqueRival": chk or {},
                                    "veredictoRamas": {r: {"veredicto": v} for r, v in (ramas or {}).items()}}},
                "cierre": {"mecanismoAbierto": {"activo": activo}}}

    def parte(*bs):
        return {"fixtureId": HOY1, "dtp": {"bloques": list(bs)}}

    trio("mecanismo_activo", ctx(parte=parte(bloque("a", activo=True), bloque("b"))),
         ctx(parte=parte(bloque("a"), bloque("b"))), ctx(parte=None))
    check("mecanismo_activo: un parte sin DTP no dice nada", ev("mecanismo_activo", ctx(parte={"dtp": {}})) is None)
    izq = {p: "izquierda" for p in ("p1", "p2", "p3")}
    der = {p: "derecha" for p in ("p1", "p2", "p3", "p4", "p5")}
    trio("bloque_improvisado", ctx(parte=parte(bloque("a", chk=izq), bloque("b", chk=der))),
         ctx(parte=parte(bloque("a", chk=der))), ctx(parte=parte(bloque("a"))))   # checklist sin responder
    check("bloque_improvisado: sin parte, sin dato", ev("bloque_improvisado", ctx(parte=None)) is None)
    trio("dtp_favorable", ctx(parte=parte(bloque("a", ramas={"persiguiendo": "FAVORABLE"}))),
         ctx(parte=parte(bloque("a", ramas={"persiguiendo": "NEUTRO"}, veredicto="DESFAVORABLE"))),
         ctx(parte=None))
    check("dtp_favorable: también el veredicto suelto",
          ev("dtp_favorable", ctx(parte=parte(bloque("b", veredicto="FAVORABLE")))) is True)
    trio("favorable_en_espejo",
         ctx(parte=parte(bloque("a", ramas={"igualadoOArriba": "FAVORABLE"}),
                         bloque("b", ramas={"igualadoOArriba": "FAVORABLE"}))),
         ctx(parte=parte(bloque("a", ramas={"igualadoOArriba": "FAVORABLE"}),
                         bloque("b", ramas={"persiguiendo": "FAVORABLE", "igualadoOArriba": "NEUTRO"}))),
         ctx(parte=None))

    # ── con el once oficial de hoy (A con cuatro titulares nuevos) ────────────
    con = sqlite3.connect(dbmod.db_path("sad"))
    pos = ["G", "D", "D", "D", "D", "M", "M", "M", "F", "F", "F"]
    con.executemany("INSERT INTO alineaciones (fixture_id, team_id, formacion, player_id, jugador, posicion, titular) "
                    "VALUES (?, ?, ?, ?, ?, ?, 1)",
                    [(HOY1, A, "3-5-2", (1000 + k) if k < 7 else (1900 + k), f"J{1000 + k}" if k < 7 else f"Z{k}",
                      pos[k]) for k in range(11)])
    con.commit()
    con.close()
    c1 = ctx(HOY1)
    check("con once oficial: xi_rotado cuenta los titulares fuera del once de referencia (4 nuevos)",
          ev("xi_rotado", c1) is True, str(c1._cache.get("_errores")))
    check("con once oficial: cambio_de_dibujo contra la formación del partido anterior (3-5-2 vs 4-3-3)",
          ev("cambio_de_dibujo", c1) is True)
    check("con once oficial: parejas_nuevas corre `_parejas_nuevas` sobre la hoja (un medio nuevo)",
          ev("parejas_nuevas", c1) is True)
    check("con once oficial de un solo lado: once_de_un_lado", ev("once_de_un_lado", c1) is True)
    check("ninguna condición falló por excepción", not (c1._cache.get("_errores") or {}),
          str(c1._cache.get("_errores")))

    # ── el disparo las usa ───────────────────────────────────────────────────
    d = disparo.disparadas(HOY1, None, None)
    check("disparo: ninguna condición del skill queda como no implementada",
          not (set(d["condicionesNoImplementadas"]) & nombres), str(d["condicionesNoImplementadas"]))
    check("disparo: DTP-M5-penales-xg dispara por anterior_con_penal",
          "condición anterior_con_penal" in (d["porQue"].get("DTP-M5-penales-xg") or []),
          str(d["porQue"].get("DTP-M5-penales-xg")))

    print(f"\n{fallos} fallo(s)")
    raise SystemExit(1 if fallos else 0)


if __name__ == "__main__":
    main()
