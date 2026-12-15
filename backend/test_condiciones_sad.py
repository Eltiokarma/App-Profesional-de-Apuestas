"""Las condiciones del disparo de sad-analysis y veredicto-sad (DEUDA 51, etapa 3).

    python -m backend.test_condiciones_sad

Para cada condición de `backend/analisis/condiciones_sad.py`, un caso True, uno
False y uno None: con la DB demo (`seed_demo`) o con un `Contexto` armado a
mano (los insumos ya calculados se ponen en su caché). Además: las 57 están y
son las de los `condiciones.yaml`; ninguna choca con otro módulo; y, sin el 1X2
ciego sellado, ninguna condición de cuota da True ni False aunque la cuota
esté en la base.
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


_SIN = object()


def main():
    tmp = tempfile.mkdtemp(prefix="sad_cond_sad_")
    from backend.seed_demo import seed
    seed(tmp)
    os.environ["SAD_DATA_DIR"] = tmp
    import backend.db as dbmod
    dbmod.BASE_DIR = tmp
    from backend.analisis import db as efedb
    efedb.saddb.BASE_DIR = tmp

    from backend.analisis import ciego, disparo
    from backend.analisis import condiciones_sad as cs

    FX = 900124            # Real Betis–Villarreal, LaLiga (con UCL tres días antes)
    FX_H2H = 900125        # Sevilla–Atlético: el último cruce lo ganó el mismo dos veces
    FX_VACIO = 900600      # Demo Sin Plantilla–Demo Ascendido: sin historia
    FX_CUOTA = 900111      # con cuotas 1X2 y doble oportunidad
    fx_base = dict(disparo.Contexto(FX).fx)

    def C(fid=FX, parte=None, fx=_SIN, **cache):
        c = disparo.Contexto(fid, parte)
        if fx is not _SIN:
            c._cache["fx"] = fx
        c._cache.update(cache)
        return c

    def ev(nombre, c):
        return disparo._evaluar(nombre, c)

    def tres(nombre, c_si, c_no, c_nada):
        vs = (ev(nombre, c_si), ev(nombre, c_no), ev(nombre, c_nada))
        check(f"{nombre}: True / False / None", vs == (True, False, None), vs)

    # ── el catálogo ──────────────────────────────────────────────────────────
    import yaml
    nombres = set()
    for skill in ("sad-analysis", "veredicto-sad"):
        p = os.path.join(os.path.dirname(__file__), "..", ".claude", "skills", skill, "condiciones.yaml")
        nombres |= set(yaml.safe_load(open(p, encoding="utf-8")) or {})
    check("las condiciones son las de los dos condiciones.yaml (57)",
          set(cs.CONDICIONES) == nombres and len(nombres) == 57, sorted(nombres ^ set(cs.CONDICIONES)))
    check("ninguna choca con la semilla ni con otro módulo", not disparo.REPETIDAS, disparo.REPETIDAS)
    check("todas quedan sumadas al disparo", all(disparo.CONDICIONES.get(n) is cs.CONDICIONES[n] for n in nombres))
    check("las de cuota y las del parte son condiciones del módulo",
          cs.DE_CUOTA <= set(cs.CONDICIONES) and cs.DEL_PARTE <= set(cs.CONDICIONES))

    # ── competición y sede ───────────────────────────────────────────────────
    tres("liga_argentina", C(fx={**fx_base, "league_id": 128, "pais_liga": "Argentina", "liga": "Liga Profesional"}),
         C(), C(fx={**fx_base, "pais_liga": None}))
    tres("liga_mx", C(fx={**fx_base, "league_id": 262, "liga": "Liga MX", "pais_liga": "Mexico"}), C(), C(fx=None))
    tres("liga_sudamericana", C(fx={**fx_base, "league_id": 13, "liga": "CONMEBOL Libertadores"}), C(),
         C(fx={**fx_base, "league_id": 99999, "pais_liga": None}))
    check("liga_sudamericana: la liga peruana también",
          ev("liga_sudamericana", C(fx={**fx_base, "league_id": 281, "pais_liga": "Peru"})) is True)
    tres("partido_unico", C(fx={**fx_base, "league_id": 143, "league_round": "Round of 32"}),
         C(fx={**fx_base, "league_round": "Regular Season - 10"}),
         C(fx={**fx_base, "league_id": 99999, "league_round": "Round of 16"}))

    # sede prestada: un partido de Champions del Betis en un estadio que no es el suyo
    FX_NEUTRAL = 990001
    with _con(tmp) as con:
        con.execute("INSERT INTO fixtures (id, date, venue_name, status_long, status_short, league_id, league_season, "
                    "league_round, home_team_id, away_team_id) VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (FX_NEUTRAL, "2026-07-20 21:00:00", "Estadio Neutral de Prueba", "Not Started", "NS", 2, 2025,
                     "Quarter-finals", 543, 533))
    tres("sede_prestada", C(FX_NEUTRAL), C(),
         C(990099, fx={**fx_base, "id": 990099, "venue_id": None, "venue_name": None}))

    tres("continental_cerca", C(), C(FX_H2H), C(fx=None))
    tres("rival_otra_categoria", C(fx={**fx_base, "away_team_id": 599}), C(), C(FX_VACIO))
    tres("con_separacion_liga", C(),
         C(FX_VACIO, fx={**dict(disparo.Contexto(FX_VACIO).fx), "league_id": 99999, "liga": None}), C(fx=None))

    # ── historia en la base ──────────────────────────────────────────────────
    tres("historia_corta", C(FX_VACIO), C(), C(fx=None))
    tres("rival_sin_historia", C(FX_VACIO), C(), C(fx=None))
    tres("h2h_racha", C(FX_H2H), C(), C(fx=None))

    # ── el motor ─────────────────────────────────────────────────────────────
    def pred(gl=0.1, gv=0.1, gal=None, gav=None, fia=None, vl=None, vv=None, uxd=None):
        return {"local": {"gap": gl, "gapAjustado": gl if gal is None else gal, "ventanaNivel": vl},
                "visitante": {"gap": gv, "gapAjustado": gv if gav is None else gav, "ventanaNivel": vv},
                "fiabilidadMu": fia, "unXDos": uxd}
    tres("gap_alto", C(prediccion=pred(gl=-0.85)), C(prediccion=pred()), C(prediccion=None))
    tres("gap_ajustado_distinto", C(prediccion=pred(gl=0.3, gal=-0.2)), C(prediccion=pred(gl=0.3, gal=0.1)),
         C(prediccion=None))
    tres("fiabilidad_mu_baja", C(prediccion=pred(fia={"nivel": "baja"})),
         C(prediccion=pred(fia={"nivel": "alta"})), C(prediccion=pred(fia=None)))
    check("fiabilidad_mu_baja: «media» por la ventana también cuenta",
          ev("fiabilidad_mu_baja", C(prediccion=pred(fia={"nivel": "media", "porVentana": True}))) is True)
    v0 = {"partidos": 20, "amistosos": 0, "internacionales": 0}
    tres("ventana_con_amistosos", C(prediccion=pred(vl={**v0, "amistosos": 3}, vv=v0)),
         C(prediccion=pred(vl=v0, vv=v0)), C(prediccion=pred()))
    tres("ventana_con_copa", C(prediccion=pred(vl=v0, vv={**v0, "internacionales": 2})),
         C(prediccion=pred(vl=v0, vv=v0)), C(prediccion=pred()))

    # ── las constantes K ─────────────────────────────────────────────────────
    def kf(**k):
        return {"k": k}
    tres("con_constantes", C(), C(FX_VACIO), C(fx=None))
    tres("divergencia_k_goles",
         C(constantes_a=[kf(golesAnotado=2.0, golesLocalAnotado=0.0)], constantes_b=[kf()]),
         C(constantes_a=[kf(golesAnotado=2.0, golesLocalAnotado=1.0)], constantes_b=[kf()]),
         C(constantes_a=None, constantes_b=None))
    tres("estallido_k_recibido",
         C(constantes_a=[kf(golesRecibido=3.0), kf(golesRecibido=0.0)], constantes_b=[]),
         C(constantes_a=[kf(golesRecibido=0.0), kf(golesRecibido=0.0)], constantes_b=[]),
         C(constantes_a=None, constantes_b=None))
    serie = lambda *v: [kf(positivo=x) for x in v]  # noqa: E731
    tres("k_ciclos_previos", C(constantes_a=serie(1, 2, 0, 1, 2, 3, 0, 1, 2), constantes_b=[]),
         C(constantes_a=serie(1, 0, 1, 0), constantes_b=[]), C(constantes_a=None, constantes_b=None))

    # ── el reventón y las otras familias ─────────────────────────────────────
    def rv(partidos=3, nivel="medio", fuerza="debil", lectura="positiva", fav="no", extremo=None,
           cond_fuerza="debil", cond_lectura="positiva", perfil=None, familias=None):
        return {"actual": {"signo": "+", "partidos": partidos}, "partidos": 40,
                "riesgo": {"nivel": nivel}, "rival": {"favorito": fav}, "extremo": extremo or {},
                "espinaTarjeta": {"lectura": lectura, "fuerza": fuerza},
                "condicion": {"espinaTarjeta": {"lectura": cond_lectura, "fuerza": cond_fuerza}},
                "otrasFamilias": {"perfilDc": perfil, "familias": familias or []}}

    def R(a=None, b=None):
        return {"a": a or rv(), "b": b or rv()}
    tres("burbuja_un_partido", C(reventon=R(rv(partidos=1))), C(reventon=R()), C(reventon=None))
    tres("riesgo_reventon_bajo", C(reventon=R(rv(nivel="bajo"))), C(reventon=R(rv(nivel="alto"), rv(nivel="alto"))),
         C(reventon=None))
    tres("riesgo_alto_dos_lados", C(reventon=R(rv(nivel="alto"), rv(nivel="bajo", extremo={"activo": True}))),
         C(reventon=R(rv(nivel="alto"), rv(nivel="bajo"))), C(reventon=None))
    tres("tarjeta_debil", C(reventon=R(rv(fuerza="debil"), rv(fuerza="fuerte"))),
         C(reventon=R(rv(fuerza="fuerte"), rv(fuerza="fuerte"))), C(reventon=None))
    tres("tarjeta_fuerte", C(reventon=R(rv(fuerza="fuerte"))), C(reventon=R()), C(reventon=None))
    tres("dos_tarjetas_debiles", C(reventon=R(rv(lectura="positiva"), rv(lectura="negativa"))),
         C(reventon=R(rv(lectura="positiva"), rv(lectura="positiva"))), C(reventon=None))
    tres("nivel_a_favor", C(reventon=R(rv(fav="muy favorito"))), C(reventon=R()), C(reventon=None))

    def pdc(np_, ng):
        return {"partidos": 20, "noPierde": np_, "noGana": ng}
    tres("dc_alineados", C(reventon=R(rv(perfil=pdc(0.7, 0.4)), rv(perfil=pdc(0.3, 0.7)))),
         C(reventon=R(rv(perfil=pdc(0.5, 0.4)), rv(perfil=pdc(0.3, 0.7)))), C(reventon=R()))
    tres("dc_extremo_un_lado", C(reventon=R(rv(perfil=pdc(0.7, 0.4)), rv(perfil=pdc(0.5, 0.5)))),
         C(reventon=R(rv(perfil=pdc(0.7, 0.4)), rv(perfil=pdc(0.3, 0.7)))), C(reventon=R()))
    motor_local = {"local": 55.0, "empate": 25.0, "visita": 20.0}
    tres("rival_no_pierde", C(prediccion=pred(uxd=motor_local), reventon=R(b=rv(perfil=pdc(0.65, 0.5)))),
         C(prediccion=pred(uxd=motor_local), reventon=R(b=rv(perfil=pdc(0.5, 0.5)))),
         C(prediccion=None, reventon=R(b=rv(perfil=pdc(0.65, 0.5)))))

    # margen apretado: el rival pierde por 2+ en su condición (visita) y el
    # favorito (Barcelona, del motor) con diez goleadas en la base
    def p2(frec):
        return [{"familia": "pierde2+", "ambito": "visita", "frecuencia": frec, "valor": False, "partidos": 1}]
    with _con(tmp) as con:
        for i in range(10):
            con.execute("INSERT INTO fixtures (id, date, status_long, status_short, league_id, league_season, "
                        "home_team_id, away_team_id, goals_home, goals_away, fulltime_home, fulltime_away) "
                        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                        (990100 + i, f"2027-01-{i + 1:02d} 20:00:00", "Match Finished", "FT", 140, 2026,
                         529, 530, 4, 0, 4, 0))
    fx_fut = {**fx_base, "id": 990200, "date": "2027-02-01 20:00:00", "home_team_id": 529, "away_team_id": 541}
    tres("margen_apretado", C(prediccion=pred(uxd=motor_local), reventon=R(b=rv(familias=p2(0.10)))),
         C(990200, fx=fx_fut, prediccion=pred(uxd=motor_local), reventon=R(b=rv(familias=p2(0.30)))),
         C(prediccion=None, reventon=R(b=rv(familias=p2(0.10)))))

    np_total = lambda n, valor=True: [{"familia": "noPierde", "ambito": "total", "valor": valor,  # noqa: E731
                                        "partidos": n}]
    tres("origen_burbuja", C(reventon=R(rv(familias=np_total(12)), rv(familias=np_total(1)))),
         C(reventon=R(rv(familias=np_total(2)), rv(familias=np_total(1)))),
         C(990200, fx=fx_fut, reventon=R(rv(familias=np_total(2)), rv(familias=np_total(1)))))
    check("origen_burbuja: la inflada lee la cuota de los dos partidos YA jugados (Betis, sin sorpresas: no)",
          cs._inflada(C(), "a") is False)

    # ── goles acotados ───────────────────────────────────────────────────────
    def acot(p1, p2_, dist_local=None):
        return {"masProbables": [{"marcador": "1-1", "prob": p1}, {"marcador": "1-0", "prob": p2_}],
                "marcadorAcotado": {"marcadores": ["0-1", "0-2", "1-1", "1-2"]},
                "local": {"distribucion": dist_local or {"0": 0.3, "1": 0.35, "2": 0.2, "3+": 0.15}},
                "visita": {"distribucion": {"0": 0.4, "1": 0.35, "2": 0.15, "3+": 0.1}}}
    tres("celdas_empatadas", C(goles_acotados=acot(0.119, 0.111)), C(goles_acotados=acot(0.15, 0.10)),
         C(goles_acotados=None))
    tres("tramo3_favorito",
         C(prediccion=pred(uxd=motor_local), goles_acotados=acot(0.1, 0.1, {"0": 0.1, "1": 0.2, "2": 0.25, "3+": 0.45})),
         C(prediccion=pred(uxd=motor_local), goles_acotados=acot(0.1, 0.1)),
         C(prediccion=None, goles_acotados=acot(0.1, 0.1)))

    # ── F1, banco, antecedentes ──────────────────────────────────────────────
    tres("con_f1", C(f1={"a": {"candidatos": [{"jugadorId": 1}]}, "b": {"candidatos": []}}),
         C(f1={"a": {"candidatos": []}, "b": {"candidatos": []}}), C(f1=None))
    check("con_f1: la tabla real de la demo trae filas", ev("con_f1", C()) is True)
    tres("con_banco_probable", C(banco={"a": {"lista": [{"nombre": "X"}]}, "b": {"lista": []}}),
         C(banco={"a": {"lista": []}, "b": {"lista": []}}), C(banco=None))
    tres("con_antecedentes", C(antecedentes={"a": {"partes": [{"fixtureId": 1}]}, "b": {"partes": []}}),
         C(), C(antecedentes=None))

    # ── el parte ─────────────────────────────────────────────────────────────
    def parte(a=("positiva", "total"), b=("negativa", "total"), probs=(52, 26, 22), marcador="2-1", motivos=(),
              desenlace="abierto", lecturas=None):
        p = {"lecturaSad": {"espina": {"a": {"lectura": a[0], "guia": a[1]}, "b": {"lectura": b[0], "guia": b[1]}}},
             "pronostico": {"probabilidades": dict(zip(("local", "empate", "visita"), probs)),
                            "marcador": marcador, "entrar": {"decision": "entraria", "motivos": list(motivos)}},
             "tde": {"bloques": [{"equipo": "b", "reasignacion": {"siRecibePrimero": {"sob1": 1, "desenlace": desenlace}}}]}}
        if lecturas:
            p["pronostico"]["lecturas"] = lecturas
        return p
    tres("espina_cero", C(parte=parte(b=("se reinicia", "total"))), C(parte=parte()), C())
    tres("guia_pronostico", C(parte=parte(a=("positiva", "pronostico"))), C(parte=parte()), C())
    tres("guia_condicion_debil", C(parte=parte(a=("positiva", "condicion")), reventon=R()),
         C(parte=parte(a=("positiva", "condicion")), reventon=R(rv(cond_fuerza="fuerte"))), C(reventon=R()))
    tres("espina_contra_tarjeta", C(parte=parte(), reventon=R(rv(lectura="cero"))),
         C(parte=parte(), reventon=R(rv(lectura="positiva"), rv(lectura="negativa"))), C(reventon=R()))
    tres("espina_contra_elegido", C(parte=parte(a=("cero", "total"))), C(parte=parte()), C())
    check("espina_contra_elegido: la guía pronostico no es lectura propia",
          ev("espina_contra_elegido", C(parte=parte(a=("cero", "pronostico")))) is False)
    tres("marcador_empate", C(parte=parte(marcador="1-1")), C(parte=parte()), C())
    tres("marcador_fuera_acotado", C(parte=parte(marcador="4-0"), goles_acotados=acot(0.1, 0.1)),
         C(parte=parte(marcador="1-1"), goles_acotados=acot(0.1, 0.1)), C(goles_acotados=acot(0.1, 0.1)))
    once11 = [{"player_id": i, "posicion": "M"} for i in range(11)]
    tres("once_incierto_con_oficial", C(parte=parte(motivos=["ONCE-INCIERTO"]), once_a=once11, once_b=once11),
         C(parte=parte(motivos=["ONCE-INCIERTO"]), once_a=None, once_b=None), C())
    tres("tde_se_rompe", C(parte=parte(desenlace="se_rompe")), C(parte=parte()), C())

    # ── la cuota: solo con el 1X2 ciego sellado ──────────────────────────────
    ci = {"local": 50.0, "empate": 28.0, "visita": 22.0, "elegido": "local", "ganaLocal": 50.0, "ganaVisita": 22.0}
    m_loc = {"local": 60.0, "empate": 24.0, "visita": 16.0}

    def Q(fid=FX, parte_=None, ciego_=ci, **cache):
        return C(fid, parte=parte_, ciego_vigente=ciego_, **cache)
    tres("div_motor_mercado", Q(mercado=m_loc, prediccion=pred(uxd={"local": 35.0, "empate": 30.0, "visita": 35.0})),
         Q(mercado=m_loc, prediccion=pred(uxd=motor_local)),
         Q(ciego_=None, mercado=m_loc, prediccion=pred(uxd={"local": 35.0, "empate": 30.0, "visita": 35.0})))
    tres("dc_trampa", Q(mercado=m_loc, dc_cuotas={"1X": 1.10, "X2": 1.6}), Q(mercado=m_loc, dc_cuotas={"1X": 1.03}),
         Q(ciego_=None, mercado=m_loc, dc_cuotas={"1X": 1.10}))
    # una casa con la doble oportunidad que no cuadra con su 1X2 (1X a 3,0 con el 1 a 2,42)
    with _con(tmp) as con:
        con.execute("INSERT INTO odds (fixture_id, league_id, bookmaker_id, bookmaker_name, bet_id, bet_name, value, odd) "
                    "VALUES (?,?,?,?,?,?,?,?)", (900112, 140, 99, "CasaRara", 12, "Double Chance", "Home/Draw", 9.0))
        con.execute("INSERT INTO odds (fixture_id, league_id, bookmaker_id, bookmaker_name, bet_id, bet_name, value, odd) "
                    "VALUES (?,?,?,?,?,?,?,?)", (900112, 140, 99, "CasaRara", 1, "Match Winner", "Home", 2.4))
    tres("cuota_inconsistente", Q(900112), Q(FX_CUOTA), Q(900112, ciego_=None))
    h_igual = ({"1": 2.0, "X": 3.3, "2": 3.8}, {"1": 2.0, "X": 3.3, "2": 3.8})
    tres("delta_cuota", Q(historial_1x2=({"1": 2.0, "X": 3.3, "2": 3.8}, {"1": 1.9, "X": 3.4, "2": 4.0})),
         Q(historial_1x2=h_igual), Q(ciego_=None, historial_1x2=({"1": 2.0, "X": 3.3, "2": 3.8}, {"1": 1.9, "X": 3.4, "2": 4.0})))
    cambia = ({"1": 2.4, "X": 3.3, "2": 2.6}, {"1": 2.7, "X": 3.3, "2": 2.3})
    tres("delta_cambia_favorito", Q(historial_1x2=cambia), Q(historial_1x2=h_igual), Q(ciego_=None, historial_1x2=cambia))
    tres("aparta_del_mercado", Q(parte_=parte(probs=(55, 25, 20)), mercado=m_loc),
         Q(parte_=parte(probs=(60, 24, 16)), mercado=m_loc), Q(parte_=parte(probs=(55, 25, 20)), ciego_=None, mercado=m_loc))
    tres("favorito_50", Q(parte_=parte(probs=(58, 24, 18)), mercado=m_loc),
         Q(parte_=parte(probs=(30, 40, 30)), mercado=m_loc), Q(parte_=parte(probs=(58, 24, 18)), ciego_=None, mercado=m_loc))
    tres("favorito_bajo_mercado", Q(parte_=parte(probs=(55, 25, 20)), mercado=m_loc),
         Q(parte_=parte(probs=(62, 22, 16)), mercado=m_loc), Q(parte_=parte(probs=(55, 25, 20)), ciego_=None, mercado=m_loc))
    m_parejo = {"local": 42.0, "empate": 28.0, "visita": 30.0}
    motor_visita = {"local": 30.0, "empate": 28.0, "visita": 42.0}
    tres("motor_mercado_lados_distintos", Q(mercado=m_parejo, prediccion=pred(uxd=motor_visita)),
         Q(mercado=m_parejo, prediccion=pred(uxd=motor_local)),
         Q(ciego_=None, mercado=m_parejo, prediccion=pred(uxd=motor_visita)))
    tres("pronostico_aparta_ciego", Q(parte_=parte(probs=(30, 28, 42))),
         Q(parte_=parte(probs=(50, 28, 22), lecturas={"ganaLocal": 50, "ganaVisita": 22})),
         Q(parte_=parte(probs=(30, 28, 42)), ciego_=None))
    check("pronostico_aparta_ciego: el mismo elegido con otras lecturas se aparta",
          ev("pronostico_aparta_ciego", Q(parte_=parte(probs=(55, 25, 20), lecturas={"ganaLocal": 55, "ganaVisita": 20})))
          is True)

    # ── sin umbral escrito ───────────────────────────────────────────────────
    check("rotacion_por_copa: None (el texto no dice cuántos días ni cuántos titulares)",
          ev("rotacion_por_copa", C()) is None and "rotacion_por_copa" in cs.SIN_UMBRAL)

    # ── sin ciego sellado, la cuota no sale: ninguna condición de cuota afirma ni niega ──
    check("la demo no tiene ciego sellado para el partido con cuotas", ciego.vigente(FX_CUOTA) is None)
    p_real = parte(probs=(30, 28, 42), lecturas={"ganaLocal": 30, "ganaVisita": 42})
    for fid in (FX_CUOTA, 900112, FX):
        c = disparo.Contexto(fid, p_real)
        vs = {n: ev(n, c) for n in sorted(cs.DE_CUOTA)}
        check(f"sin ciego sellado ({fid}): las {len(vs)} condiciones de cuota dan None",
              all(v is None for v in vs.values()), {k: v for k, v in vs.items() if v is not None})
        check(f"sin ciego sellado ({fid}): no se leyó la cuota", "mercado" not in c._cache
              and "historial_1x2" not in c._cache and "dc_cuotas" not in c._cache)
    # con el ciego sellado (de esta fecha) las de cuota ya leen la base
    pit = dbmod.query_one("sad", "SELECT date FROM fixtures WHERE id=?", (FX_CUOTA,))["date"]
    with ciego._conectar() as con:
        con.execute("INSERT INTO parte_ciego (fixture_id, local, empate, visita, porque, pitazo, sellado_en, gana_local, "
                    "gana_visita, cruzadas, empate_motor) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (FX_CUOTA, 30, 28, 42, "lectura de prueba sin la casa", pit, "2026-01-01 00:00:00", 30, 42, 0, None))
    c = disparo.Contexto(FX_CUOTA, p_real)
    check("con ciego sellado: la cuota del partido se lee (mercado sin margen)", cs._mercado(c) is not None)
    vs = {n: ev(n, c) for n in ("aparta_del_mercado", "favorito_50", "favorito_bajo_mercado", "cuota_inconsistente",
                                "pronostico_aparta_ciego")}
    check("con ciego sellado: las de cuota afirman o niegan", all(v in (True, False) for v in vs.values()), vs)
    check("con ciego sellado: el 1X2 publicado igual al ciego no se aparta", vs["pronostico_aparta_ciego"] is False, vs)

    # ── el disparo real sobre la demo, sin parte ─────────────────────────────
    d = disparo.disparadas(FX)
    pend = [n for n in d["condicionesNoImplementadas"] if n in nombres]
    check("disparo: ninguna condición de sad-analysis ni de veredicto-sad queda sin implementar", not pend, pend)

    print("\nTODO OK" if not fallos else f"\n{fallos} FALLAS")
    sys.exit(1 if fallos else 0)


def _con(tmp):
    """Una conexión de escritura a la sad.db demo (los tests arman sus filas)."""
    import sqlite3
    con = sqlite3.connect(os.path.join(tmp, "sad.db"))
    return con


if __name__ == "__main__":
    main()
