"""Las condiciones del disparo del Teorema del Echado (DEUDA 51, etapa 3).

    python -m backend.test_condiciones_tde

Para cada una de las 28 condiciones de
`.claude/skills/teorema-del-echado/condiciones.yaml`: un caso True, uno False
y uno None (sin dato), sobre la DB demo y con `Contexto` armados a mano (el
parte, el TDE calculado o el banco puestos en la caché del contexto).
"""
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
    tmp = tempfile.mkdtemp(prefix="sad_cond_tde_")
    from backend.seed_demo import seed
    seed(tmp)
    os.environ["SAD_DATA_DIR"] = tmp
    import backend.db as dbmod
    dbmod.BASE_DIR = tmp
    from backend.analisis import db as efedb
    efedb.saddb.BASE_DIR = tmp

    from backend.analisis import condiciones_tde as ct
    from backend.analisis import disparo

    def ctx(fx, parte=None, **cache):
        c = disparo.Contexto(fx, parte)
        c._cache.update(cache)
        return c

    def ev(nombre, c):
        return ct.CONDICIONES[nombre](c)

    def tres(nombre, si, no, nada):
        vs = (ev(nombre, si), ev(nombre, no), ev(nombre, nada))
        check(f"{nombre}: True / False / None", vs == (True, False, None), vs)

    ns = dbmod.query_one("sad", "SELECT id FROM fixtures WHERE status_short='NS' ORDER BY date DESC LIMIT 1")["id"]
    vivo = dbmod.query_one("sad", "SELECT id FROM fixtures WHERE status_short='2H' LIMIT 1")["id"]
    ft = dbmod.query("sad", "SELECT id, home_team_id, away_team_id FROM fixtures WHERE status_short='FT' "
                            "AND league_id=140 ORDER BY date DESC LIMIT 6")
    NADA = 99999999   # un fixture que no está en la base

    # ── el catálogo ──────────────────────────────────────────────────────────
    yaml_tde = os.path.join(os.path.dirname(__file__), "..", ".claude", "skills", "teorema-del-echado",
                            "condiciones.yaml")
    if os.path.exists(yaml_tde):
        import yaml
        nombres = set(yaml.safe_load(open(yaml_tde, encoding="utf-8")) or {})
        check("las 28 del condiciones.yaml del TDE están implementadas", nombres == set(ct.CONDICIONES),
              sorted(nombres ^ set(ct.CONDICIONES)))
        # 1584: CIERRE (en código, Railway no lleva .claude/) es la sección «el cierre» del yaml
        _sec, _cierre = None, set()
        for _l in open(yaml_tde, encoding="utf-8"):
            if _l.startswith("# ──"):
                _sec = "cierre" if "el cierre" in _l else None
            elif _sec and _l[:1].isalpha() and ":" in _l:
                _cierre.add(_l.split(":", 1)[0].strip())
        check("1584: condiciones_tde.CIERRE es la sección «el cierre» del condiciones.yaml",
              _cierre and _cierre == set(ct.CIERRE), sorted(_cierre ^ set(ct.CIERRE)))
    check("disparo suma el módulo del TDE sin repetir nombres",
          set(ct.CONDICIONES) <= set(disparo.CONDICIONES) and not [r for r in disparo.REPETIDAS if r[1] == "condiciones_tde"],
          disparo.REPETIDAS)

    # ── el partido, antes ────────────────────────────────────────────────────
    import sqlite3
    sad = sqlite3.connect(os.path.join(tmp, "sad.db"))
    copa, ucl, liga = ft[0]["id"], ft[1]["id"], ft[2]["id"]
    sad.execute("UPDATE fixtures SET league_id=143, league_round='Round of 16' WHERE id=?", (copa,))
    sad.execute("UPDATE fixtures SET league_id=2, league_round='Round of 16' WHERE id=?", (ucl,))
    sad.commit()
    check("partido_unico_eliminatorio: Copa del Rey a partido único es True", ev("partido_unico_eliminatorio", ctx(copa)) is True)
    check("partido_unico_eliminatorio: una liga sin ronda es False", ev("partido_unico_eliminatorio", ctx(liga)) is False)
    check("partido_unico_eliminatorio: llave de UCL sin ida a la vista no se afirma (None)",
          ev("partido_unico_eliminatorio", ctx(ucl)) is None)
    check("partido_unico_eliminatorio: sin fixture es None", ev("partido_unico_eliminatorio", ctx(NADA)) is None)

    f1 = lambda a, b: {"f1": {"a": a, "b": b}}  # noqa: E731
    tres("rotacion_tres_o_mas",
         ctx(ns, tde=f1({"rotadosPromedio": 3.0}, {"rotadosPromedio": 1.0})),
         ctx(ns, tde=f1({"rotadosPromedio": 2.5}, {"rotadosPromedio": 0.0})),
         ctx(ns, tde=f1({"sinDato": True}, {"rotadosPromedio": 1.0})))

    der = {p: "der" for p in ("p1", "p2", "p3", "p4", "p5")}
    izq = {p: "izq" for p in ("p1", "p2", "p3", "p4", "p5")}
    bloque_dtp = lambda eq, chk: {"equipo": eq, "apertura": {"m2": {"checklistBloqueRival": chk}}}  # noqa: E731
    probado = {**der, "p6": "der", "casoP6": "sostuvo el 1-0 contra el líder obligado"}
    no_probado = {**der, "p6": "izq"}
    p_prob = {"dtp": {"bloques": [bloque_dtp("a", probado), bloque_dtp("b", izq)]}}
    p_noprob = {"dtp": {"bloques": [bloque_dtp("a", no_probado), bloque_dtp("b", izq)]}}
    p_vacio = {"dtp": {"bloques": [bloque_dtp("a", {})]}}
    tres("bloque_no_probado", ctx(ns, p_noprob), ctx(ns, p_prob), ctx(ns, p_vacio))
    tres("bloque_rival_estructural", ctx(ns, p_prob), ctx(ns, p_noprob), ctx(ns, None))

    banco = lambda *pos, fuente="hoja": {"fuente": fuente, "lista": [{"nombre": f"J{i}", "posicion": p}  # noqa: E731
                                                                     for i, p in enumerate(pos)]}
    tres("banco_ofensivo_probable",
         ctx(ns, **{"tde:banco": {"a": banco("D", "F"), "b": banco("G")}}),
         ctx(ns, **{"tde:banco": {"a": banco("D", "G"), "b": banco("D")}}),
         ctx(ns, **{"tde:banco": {"a": banco("M", "D"), "b": banco(fuente="probable")}}))
    check("banco_ofensivo_probable: sobre la demo devuelve True/False/None sin romper",
          ev("banco_ofensivo_probable", ctx(vivo)) in (True, False, None))

    # ── el TDE depositado ────────────────────────────────────────────────────
    def tde(*bloques):
        return {"tde": {"bloques": list(bloques)}}

    def b(eq, ind=None, tip="", ramas=None, **kw):
        return {"equipo": eq, "indicadores": ind or {}, "tipologia": tip, "reasignacion": ramas or {}, **kw}

    tres("sob1_uno",
         ctx(ns, tde(b("a", {"SOB1": 0}, ramas={"siRecibePrimero": {"sob1": 1}}), b("b", {"SOB1": 0.5}))),
         ctx(ns, tde(b("a", {"SOB1": 0}), b("b", {"SOB1": 0.5}))),
         ctx(ns, tde(b("a", {"S3": 1}))))
    tres("s3_uno", ctx(ns, tde(b("a", {"S3": 1}), b("b", {"S3": 0}))),
         ctx(ns, tde(b("a", {"S3": 0}))), ctx(ns, tde(b("a", {"SOB1": 1}))))

    # indicadores enteros: IE e ISE altos (dual) y bajos
    alto = {k: 1 for k in ("F1", "F2", "F3", "F4", "C1", "C2", "C3", "P1a", "P1b", "P1c", "P2", "P3", "P4",
                           "S1", "S2", "S3", "SOB1", "SOB2", "SOB3")}
    bajo = {k: 0 for k in alto}
    tres("tde_dual", ctx(ns, tde(b("a", alto), b("b", bajo))), ctx(ns, tde(b("a", bajo), b("b", bajo))),
         ctx(ns, tde(b("a", bajo), b("b", ie=7, ise=7))))
    check("tde_dual: el declarado no cuenta (ie/ise 9 sin indicadores es None)",
          ev("tde_dual", ctx(ns, tde(b("a", ie=9, ise=9)))) is None)
    tres("ie_alto", ctx(ns, tde(b("a", bajo, ieNivel="rojo"))), ctx(ns, tde(b("a", bajo), b("b", bajo))),
         ctx(ns, tde(b("a", ie=8))))
    check("ie_alto: el tramo ordinal «alto» del IE calculado basta", ev("ie_alto", ctx(ns, tde(b("a", alto)))) is True)

    rel = lambda p1a, sob1: {"P1a": p1a, "SOB1": sob1}  # noqa: E731
    tres("relevancia_baja", ctx(ns, tde(b("a", rel(0.5, 0)), b("b", rel(0, 0.5)))),
         ctx(ns, tde(b("a", rel(0.5, 0)), b("b", rel(1, 0)))), ctx(ns, tde(b("a", rel(0, 0)))))

    tres("misma_via_dos_bloques", ctx(ns, tde(b("a", tip="ECHADA-FIS"), b("b", tip="ECHADA-PSI"))),
         ctx(ns, tde(b("a", tip="ECHADA-FIS"), b("b", tip="SOB"))), ctx(ns, tde(b("a", tip="SOB"))))

    for cod in ("VOL", "FIS", "SUP", "PSI", "NUM"):
        otro = "FIS" if cod != "FIS" else "VOL"
        tres(f"tipologia_echada_{cod.lower()}",
             ctx(ns, tde(b("a", tip="SOB", ramas={"siMarcaPrimero": {"tipologia": f"ECHADA-{cod}"}}))),
             ctx(ns, tde(b("a", tip=f"ECHADA-{otro}"), b("b", tip="SOB"))),
             ctx(ns, None))
    tres("tipologia_sob", ctx(ns, tde(b("a", tip="ECHADA-VOL"), b("b", tip="SOB-TRANSICION"))),
         ctx(ns, tde(b("a", tip="ECHADA-VOL"))), ctx(ns, tde(b("a", {"SOB1": 1}))))

    tres("rama_sigue_atacando",
         ctx(ns, tde(b("a", ramas={"siMarcaPrimero": {"nota": "Sigue atacando por la banda"}}))),
         ctx(ns, tde(b("a", ramas={"siMarcaPrimero": {"nota": "administra con bloque bajo"}}))),
         ctx(ns, tde(b("a"))))
    tres("desenlace_rescata",
         ctx(ns, tde(b("a", ramas={"siRecibePrimero": {"desenlace": "rescata"}}))),
         ctx(ns, tde(b("a", ramas={"siRecibePrimero": {"desenlace": "se_rompe"},
                                   "siMarcaPrimero": {"desenlace": "rescata"}}))),
         ctx(ns, tde(b("a", ramas={"siMarcaPrimero": {"nota": "administra"}}))))

    # ── el momento del análisis ──────────────────────────────────────────────
    tres("partido_empezado", ctx(vivo), ctx(ns), ctx(NADA))
    check("partido_empezado: un parte depositado ahora de un partido ya jugado es True",
          ev("partido_empezado", ctx(liga, {"tde": {}})) is True)
    check("partido_empezado: un parte depositado ahora de uno por jugarse es False",
          ev("partido_empezado", ctx(ns, {"tde": {}})) is False)
    tres("modo_retro", ctx(liga), ctx(ns), ctx(NADA))
    check("modo_retro: con estudio de reventón del partido es True",
          ev("modo_retro", ctx(ns, **{"tde:estudio_reventon": True})) is True)

    # ── el cierre: eventos ───────────────────────────────────────────────────
    tres("partido_jugado", ctx(liga), ctx(vivo), ctx(NADA))

    sin_ficha, cero, con_ev = ft[3], ft[4], ft[5]
    sad.execute("UPDATE fixtures SET goals_home=0, goals_away=0, fulltime_home=0, fulltime_away=0 WHERE id=?",
                (cero["id"],))
    sad.execute("UPDATE fixtures SET goals_home=1, goals_away=2, fulltime_home=1, fulltime_away=2 WHERE id=?",
                (sin_ficha["id"],))
    sad.execute("UPDATE fixtures SET goals_home=1, goals_away=2, fulltime_home=1, fulltime_away=2 WHERE id=?",
                (con_ev["id"],))
    h, a = con_ev["home_team_id"], con_ev["away_team_id"]
    sad.executemany("INSERT INTO fixture_eventos (fixture_id, minuto, extra, tipo, detalle, equipo_id, jugador, "
                    "jugador_id) VALUES (?,?,?,?,?,?,?,?)",
                    [(con_ev["id"], 20, 0, "Goal", "Normal Goal", h, "L1", 71001),
                     (con_ev["id"], 55, 0, "Goal", "Normal Goal", a, "V1", 72001),
                     (con_ev["id"], 93, 3, "Goal", "Normal Goal", a, "V2", 72002),
                     (con_ev["id"], 40, 0, "Card", "Red Card", h, "L5", 71005),
                     (con_ev["id"], 80, 0, "Card", "Second Yellow card", a, "V5", 72005)])
    sad.commit()
    CE, SF, CERO = ctx(con_ev["id"]), ctx(sin_ficha["id"]), ctx(cero["id"])

    tres("partido_con_goles", CE, CERO, ctx(NADA))
    check("partido_con_goles: un partido sin terminar es False", ev("partido_con_goles", ctx(ns)) is False)
    tres("gol_en_el_tramo_final", CE, CERO, SF)
    check("gol_en_el_tramo_final: el 90+3 cuenta (añadido del segundo tiempo)",
          ct._en_el_tramo_final({"minuto": 93, "enAnadido": True, "baseAnadido": 90}))
    check("gol_en_el_tramo_final: la prórroga no cuenta",
          not ct._en_el_tramo_final({"minuto": 105, "enAnadido": False, "baseAnadido": None}))
    tres("recibe_dos_o_mas", CE, CERO, ctx(NADA))
    check("recibe_dos_o_mas: por el marcador, sin ficha de eventos", ev("recibe_dos_o_mas", SF) is True)
    tres("roja_en_el_partido", CE, ctx(ns), SF)
    # la doble amarilla de la demo es de un jugador que la hoja pone en el otro equipo: veredicto._rojas no la cuenta
    check("roja_en_el_partido: en juego y sin roja vista no se niega (None)", ev("roja_en_el_partido", ctx(vivo)) is None)
    tres("segunda_roja", CE, ctx(ns), SF)
    check("segunda_roja: una sola roja en juego no niega (None)", ev("segunda_roja", ctx(vivo)) is None)

    p_dos = tde(b("a", tip="ECHADA-VOL"), b("b", tip="SOB"))
    p_solo_a = tde(b("a", tip="ECHADA-VOL"))
    tres("rama_persigue_jugada", ctx(con_ev["id"], p_dos), ctx(cero["id"], p_dos), ctx(sin_ficha["id"], p_dos))
    check("rama_persigue_jugada: sin parte es None", ev("rama_persigue_jugada", CE) is None)
    check("rama_persigue_jugada: el que marcó primero y recibe el empate vuelve a empujar (siLeEmpatan)",
          ev("rama_persigue_jugada", ctx(con_ev["id"], p_solo_a)) is True)
    p_echada_le = tde(b("a", tip="ECHADA-VOL", ramas={"siLeEmpatan": {"tipologia": "ECHADA-PSI"}}))
    check("rama_persigue_jugada: siLeEmpatan que se cierra con el empate (ECHADA) no persigue: False",
          ev("rama_persigue_jugada", ctx(con_ev["id"], p_echada_le)) is False)

    # ── de punta a punta: el disparo con estas condiciones ───────────────────
    d = disparo.disparadas(ns)
    tde_ids = d["skills"].get("teorema-del-echado") or []
    check("sin parte, ninguna condición del TDE queda «no implementada»",
          not set(d["condicionesNoImplementadas"]) & set(ct.CONDICIONES), d["condicionesNoImplementadas"])
    check("antes del partido, las fichas del cierre no disparan (TDE-PLA-B-cierre)", "TDE-PLA-B-cierre" not in tde_ids)

    print("\nTODO OK" if not fallos else f"\n{fallos} FALLAS")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
