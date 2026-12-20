"""Tests del contrato del SAD API contra las DBs de demo.

    python3 -m backend.test_api
"""
import os as _os_cache; _os_cache.environ.setdefault("SAD_CACHE_OBJETIVO_S", "0")  # los tests cambian fichas y veredictos y releen
_os_cache.environ.setdefault("SAD_CACHE_INVENTARIO_S", "0")  # ídem el inventario de lecciones
import os
import json
import math
import sys
import tempfile

fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'✓' if cond else '✗ FALLA'} {nombre}" + (f" — {detalle}" if detalle and not cond else ""))


def main():
    tmp = tempfile.mkdtemp(prefix="sad_demo_")
    from backend.seed_demo import seed

    seed(tmp)
    os.environ["SAD_DATA_DIR"] = tmp

    import backend.db as dbmod

    dbmod.BASE_DIR = tmp  # el módulo pudo importarse antes de fijar el env

    from fastapi.testclient import TestClient
    import backend.app as appmod
    from backend.app import app

    # la suite lanza >120 requests seguidas: sin esto el limitador (120/min) la cortaría
    appmod.RATE_LIMIT = 0

    c = TestClient(app)
    A = "/api/v1"

    # /health
    h = c.get(A + "/health").json()
    check("/health ok + dbOk + lastPipelineRun", h["status"] == "ok" and h["dbOk"] and h["lastPipelineRun"], h)
    check("/health dice si la clave de Jev está (sin exponerla) y el modo del revisor",
          h["jev"]["disponible"] is False and h["jev"]["modo"] in ("off", "sombra", "alertas")
          and "TYPESAFE" not in str(h) and h["jev"]["via"] == "api.typesafe.ai" and h["jev"]["oficial"] is True, h.get("jev"))
    ping = c.get(A + "/analisis/jev/ping").json()
    check("/analisis/jev/ping sin clave no sale a la red y lo dice",
          ping["disponible"] is False and ping["ok"] is False and "TYPESAFE_API_KEY" in ping["error"], ping)
    ret = c.post(A + "/analisis/jev/reetiquetar?aplicar=true").json()
    check("/analisis/jev/reetiquetar sin clave no toca nada y lo dice",
          ret["disponible"] is False and ret["reetiquetados"] == [] and "TYPESAFE_API_KEY" in (ret["cortadoPor"] or ""), ret)
    check("reetiquetar gasta tokens de Jev: nace denegado para Cowork y la web",
          not appmod._cowork_puede("POST", A + "/analisis/jev/reetiquetar")
          and not appmod._web_puede("POST", A + "/analisis/jev/reetiquetar"))
    check("el ping de Jev sale a la red: tampoco con el token de la web (lee, no gasta)",
          not appmod._web_puede("GET", A + "/analisis/jev/ping") and appmod._web_puede("GET", A + "/fixtures"))

    # /fixtures
    check("fixtures acepta limit=500 (días con amistosos globales)",
          c.get(A + "/fixtures?limit=500").status_code == 200)
    fx = c.get(A + "/fixtures?limit=200").json()
    check("/fixtures devuelve 126 (120 terminados + vivo + 5 programados)", len(fx) == 126, len(fx))
    estados = {f["estado"] for f in fx}
    check("estados en_vivo/finalizado/programado presentes", estados == {"en_vivo", "finalizado", "programado"}, estados)
    vivo = next(f for f in fx if f["estado"] == "en_vivo")
    check("vivo: minuto 67 y marcador 1-0", vivo["minuto"] == 67 and vivo["golesLocal"] == 1 and vivo["golesVisitante"] == 0, vivo)
    check("fecha ISO con T", "T" in vivo["fecha"], vivo["fecha"])
    check("liga por nombre", vivo["liga"] == "LaLiga", vivo["liga"])
    check("fixture trae bandera y logo de la liga", vivo["ligaBandera"] and vivo["ligaLogo"], {k: vivo[k] for k in ("ligaBandera", "ligaLogo")})
    check("fixture trae ligaPais (desambigua torneos homónimos)", vivo["ligaPais"] == "Spain", vivo.get("ligaPais"))
    ucl = next(f for f in fx if f["ligaId"] == 2)
    check("copa internacional: ligaBandera null pero ligaLogo presente", ucl["ligaBandera"] is None and ucl["ligaLogo"], ucl["liga"])
    # filtro estado en SQL: se aplica antes del LIMIT (con limit=1 debe encontrar igual)
    fin1 = c.get(A + "/fixtures?estado=finalizado&limit=1").json()
    check("fixtures?estado=finalizado&limit=1 encuentra pese al LIMIT", len(fin1) == 1 and fin1[0]["estado"] == "finalizado", fin1)
    prog = c.get(A + "/fixtures?estado=programado&limit=200").json()
    check("fixtures?estado=programado: solo programados", bool(prog) and all(f["estado"] == "programado" for f in prog), len(prog))
    check("fixtures?estado=inválido → 422", c.get(A + "/fixtures?estado=jugando").status_code == 422)
    asc = c.get(A + "/fixtures?orden=asc&limit=200").json()
    check("fixtures?orden=asc: fechas ascendentes", len(asc) == 126 and all(asc[i]["fecha"] <= asc[i + 1]["fecha"] for i in range(len(asc) - 1)))
    hoy_demo = vivo["fecha"][:10]
    dd = c.get(A + f"/fixtures?desde={hoy_demo}&limit=200").json()
    check("fixtures?desde: solo fechas >= desde", bool(dd) and len(dd) < 126 and all(f["fecha"][:10] >= hoy_demo for f in dd), len(dd))
    check("fixtures?orden=inválido → 422", c.get(A + "/fixtures?orden=random").status_code == 422)
    uno = c.get(A + f"/fixtures/{vivo['id']}").json()
    check("/fixtures/{id} coincide", uno["id"] == vivo["id"] and uno["local"]["nombre"] == vivo["local"]["nombre"])
    check("equipos del fixture traen logo (nullable)", "logo" in uno["local"] and "logo" in uno["visitante"], uno["local"])
    check("/fixtures/999999 → 404", c.get(A + "/fixtures/999999").status_code == 404)

    betis = vivo["local"]["id"]

    # /niveles
    nv = c.get(A + f"/niveles/{betis}?limit=5").json()
    check("/niveles: 5 filas desc con bin/etiqueta", len(nv) == 5 and 0 <= nv[0]["bin"] <= 9 and nv[0]["binEtiqueta"], nv[:1])
    # el desglose P + G (§2.1) se recalcula de la historia y cuadra con el nivel guardado
    check("/niveles: cada fila trae el desglose y P + G + 1 = nivel",
          all(r["desglose"] and abs(r["desglose"]["puntos"] + r["desglose"]["goles"] + 1 - r["nivel"]) < 1e-3
              and r["desglose"]["partidosVentana"] == 20 for r in nv), [r.get("desglose") for r in nv[:2]])
    check("/niveles: el desglose trae los goles de los últimos 5 y los puntos de la ventana",
          all(r["desglose"]["puntosVentana"] == round(r["desglose"]["puntos"] * 20)
              and r["desglose"]["golesFavor5"] >= 0 for r in nv))
    check("niveles orden desc por fecha", nv[0]["fecha"] >= nv[-1]["fecha"])

    # /constantes — invariantes del motor
    ct = c.get(A + f"/constantes/{betis}?limit=50").json()
    check("/constantes: 40 filas (historia completa)", len(ct) == 40, len(ct))
    c0 = ct[0]
    check("constantes: fusión = k⁺ + k⁻", abs(c0["fusion"]["k"] - (c0["k"]["positivo"] + c0["k"]["negativo"])) < 1e-9)
    inv = all(
        not (r["k"]["positivo"] != 0 and r["k"]["negativo"] != 0) and r["k"]["golesRecibido"] >= 0 for r in ct
    )
    check("invariantes: k⁺/k⁻ excluyentes y k_gR ≥ 0", inv)
    check("constantes traen rival y goles", c0["rivalNombre"] and c0["golesFavor"] is not None, c0)
    import sqlite3 as _sq546
    with _sq546.connect(os.path.join(tmp, "discreto.db")) as _cx:
        _bk546 = _cx.execute("SELECT fixture_id, rival_nombre FROM processed_matches WHERE equipo_id=?", (betis,)).fetchall()
        _cx.execute("UPDATE processed_matches SET rival_nombre='' WHERE equipo_id=?", (betis,))
    _ct546 = c.get(A + f"/constantes/{betis}?limit=50").json()
    with _sq546.connect(os.path.join(tmp, "discreto.db")) as _cx:
        _cx.executemany("UPDATE processed_matches SET rival_nombre=? WHERE equipo_id=? AND fixture_id=?",
                        [(n, betis, f) for f, n in _bk546])
    check("546: con rival_nombre vacío en el discretizador, /constantes lo toma de teams",
          all(r["rivalNombre"] for r in _ct546) and _ct546[0]["rivalNombre"] == c0["rivalNombre"], _ct546[:1])
    conds = {r["condicion"] for r in ct}
    check("condicion Local/Visita", conds == {"Local", "Visita"}, conds)

    # Doble Oportunidad (§3.6): familia k_dc servida por el contrato
    check("k_dc: fusion.kDc = k.dc (pasa tal cual, sin ±)", all(abs(r["fusion"]["kDc"] - r["k"]["dc"]) < 1e-9 for r in ct))
    check("k_dc: acumuladores no-negativos", all(r["k"]["dc"] >= 0 and r["k"]["dcLocal"] >= 0 and r["k"]["dcVisita"] >= 0 for r in ct))
    check("k_dc: hay racha activa en algún partido", any(r["k"]["dc"] > 0 for r in ct))
    check("k_dc: la derrota resetea a 0", all(r["k"]["dc"] == 0 for r in ct if r["golesFavor"] < r["golesContra"]))
    check("q_dc: no-negativo y 0 en toda derrota", all(r["q"]["dc"] >= 0 and (r["q"]["dc"] == 0 or r["golesFavor"] >= r["golesContra"]) for r in ct))

    # Márgenes (§3.7): familias por margen exacto de goles
    fam_m = [f"{s}{b}" for s in ("vic", "der") for b in (1, 2, 3)]
    check("márgenes: fusion.kXxx = k.xxx (pasa tal cual)", all(abs(r["fusion"]["k" + m[0].upper() + m[1:]] - r["k"][m]) < 1e-9 for r in ct for m in fam_m))
    check("márgenes: acumuladores no-negativos", all(r["k"][m] >= 0 for r in ct for m in fam_m))
    check("márgenes: máx un bucket del mismo signo activo", all(
        sum(r["k"][f"vic{b}"] > 0 for b in (1, 2, 3)) <= 1 and sum(r["k"][f"der{b}"] > 0 for b in (1, 2, 3)) <= 1 for r in ct))
    check("márgenes: victoria anula derrotas, derrota anula victorias, empate anula todo", all(
        (all(r["k"][f"der{b}"] == 0 for b in (1, 2, 3)) if r["golesFavor"] > r["golesContra"] else all(r["k"][f"vic{b}"] == 0 for b in (1, 2, 3)) if r["golesFavor"] < r["golesContra"] else all(r["k"][f"vic{b}"] == 0 and r["k"][f"der{b}"] == 0 for b in (1, 2, 3)))
        for r in ct))
    check("márgenes: hay racha activa en alguna familia", any(r["k"][m] > 0 for r in ct for m in fam_m))

    # /predicciones — §5
    p = c.get(A + f"/predicciones/{vivo['id']}").json()
    check(
        "prediccion: gap y señal para ambos",
        p["local"]["gap"] is not None and p["local"]["senal"] in ("fuerte", "leve", "equilibrio") and p["visitante"]["gap"] is not None,
        p,
    )
    check("gapDiff = local − visitante", abs(p["gapDiff"] - (p["local"]["gap"] - p["visitante"]["gap"])) < 1e-6)
    check("μ recortado a [0,3]", 0 <= p["local"]["ptsEsperados"] <= 3)
    _vn = p["local"].get("ventanaNivel")
    check("prediccion: cada lado dice de qué partidos está hecho su nivel (860)",
          "ventanaNivel" in p["local"] and "ventanaNivel" in p["visitante"]
          and (_vn is None or {"partidos", "amistosos", "internacionales", "otros"} <= set(_vn))
          and "ventana" in p["fiabilidadMu"], (_vn, p["fiabilidadMu"]))
    check(
        "gap ajustado por calendario para ambos, señal válida",
        p["local"]["gapAjustado"] is not None and p["visitante"]["gapAjustado"] is not None
        and p["local"]["senalAjustada"] in ("fuerte", "leve", "equilibrio"),
        p,
    )
    check(
        "gapAjustado = esperadosAjustados − recientes",
        abs(p["local"]["gapAjustado"] - (p["local"]["ptsEsperadosAjustados"] - p["local"]["ptsRecientes"])) < 1e-3,
        p["local"],
    )
    check("μ ajustado recortado a [0,3]", 0 <= p["local"]["ptsEsperadosAjustados"] <= 3)
    check(
        "gapDiffAjustado = local − visitante",
        abs(p["gapDiffAjustado"] - (p["local"]["gapAjustado"] - p["visitante"]["gapAjustado"])) < 1e-3,
    )
    # camino de recuperación (§5 v2): el vivo es Betis-Sevilla; el seed pone a
    # Betis 2 futuros (Barça en Champions +2d, Villarreal +5d) y a Sevilla 1
    pl, pv = p["local"], p["visitante"]
    check("camino: Betis con 2 próximos, Sevilla con 1", len(pl["proximos"]) == 2 and len(pv["proximos"]) == 1,
          (len(pl["proximos"]), len(pv["proximos"])))
    check("camino: primer próximo de Betis es internacional (+2d de descanso)",
          pl["proximos"][0]["esInternacional"] and pl["proximos"][0]["diasDescanso"] == 2, pl["proximos"])
    check("camino: segundo próximo de Betis descansa 3 días tras el primero",
          not pl["proximos"][1]["esInternacional"] and pl["proximos"][1]["diasDescanso"] == 3, pl["proximos"])
    check("camino: rival con nombre y μ esperada en [0,3]",
          all(x["rival"]["nombre"] and 0 <= x["muEsperado"] <= 3 for x in pl["proximos"] + pv["proximos"]))
    check("camino: recuperabilidad = media de μ esperadas",
          abs(pl["recuperabilidad"] - sum(x["muEsperado"] for x in pl["proximos"]) / 2) < 1e-3, pl)
    check("camino: señal de calendario válida",
          pl["senalCalendario"] in ("blando", "neutro", "duro") and pv["senalCalendario"] in ("blando", "neutro", "duro"))
    # §5.6 el 1X2 del motor desde μ (logística calibrada; μ son puntos, no goles)
    ux = p.get("unXDos")
    check("unXDos: suma 100 y sale de los dos μ del partido",
          ux is not None and abs(ux["local"] + ux["empate"] + ux["visita"] - 100) < 0.11
          and abs(ux["d"] - (pl["muPartido"] - pv["muPartido"])) < 1e-3 and ux["modelo"] == "logistica-mu-v1", ux)
    from backend.analisis import unxdos_motor as _ux
    _vec = json.load(open(os.path.join(os.path.dirname(__file__), "..", "scripts", "casos_unxdos.json")))
    check("unXDos: vectores dorados (espejo de src/lib/unxdos.ts)",
          all(_ux.probabilidades(v["muLocal"], v["muVisita"]) == v["esperado"] for v in _vec["casos"]))
    check("unXDos: el que tiene más μ es más probable, y sin μ no hay número",
          _ux.probabilidades(2.0, 0.8)["local"] > _ux.probabilidades(0.8, 2.0)["local"] and _ux.probabilidades(None, 1) is None)
    check("camino: μ del partido en [0,3] y trampa booleana",
          0 <= pl["muPartido"] <= 3 and isinstance(pl["partidoTrampa"], bool) and isinstance(pv["partidoTrampa"], bool))
    # el programado (Madrid-Barça) va DESPUÉS del vivo: Barça tiene próximo (Betis
    # en Champions al día siguiente) y Madrid ninguno → recuperabilidad null
    prog_fx = min((f for f in fx if f["estado"] == "programado"), key=lambda f: f["fecha"])  # Madrid-Barça (+1d)
    pp = c.get(A + f"/predicciones/{prog_fx['id']}").json()
    check("camino: sin próximos → proximos [], recuperabilidad y señal null",
          pp["local"]["proximos"] == [] and pp["local"]["recuperabilidad"] is None and pp["local"]["senalCalendario"] is None,
          pp["local"])
    check("camino: Barça tiene un próximo internacional al día siguiente",
          len(pp["visitante"]["proximos"]) == 1 and pp["visitante"]["proximos"][0]["esInternacional"]
          and pp["visitante"]["proximos"][0]["diasDescanso"] == 1, pp["visitante"])

    # fiabilidad de μ por liga (calibración por liga 2026-07)
    check("fiabilidadMu: LaLiga → confianza alta con nota", p["fiabilidadMu"]["nivel"] == "alta" and p["fiabilidadMu"]["nota"], p["fiabilidadMu"])
    # 1333: estadio compartido (Nacional Potosí–Real Potosí en el Ugarte) viaja en fiabilidadMu;
    # en la demo cada uno juega en su cancha y la marca no aparece
    from backend.analisis import ventana_nivel as _vn1333
    from backend.app import fiabilidad_mu_fixture, get_fixture
    _sc1333 = _vn1333.sede_compartida
    try:
        _vn1333.sede_compartida = lambda h, a, antes: "Estadio Víctor Agustín Ugarte"
        _f1333 = fiabilidad_mu_fixture(get_fixture(prog_fx["id"]))
    finally:
        _vn1333.sede_compartida = _sc1333
    check("fiabilidadMu: sedeCompartida con el estadio y la nota de la localía; en la demo no aparece (1333)",
          _f1333.get("sedeCompartida") == "Estadio Víctor Agustín Ugarte" and "estadio compartido" in _f1333["nota"]
          and "sedeCompartida" not in p["fiabilidadMu"] and "sedeCompartida" not in pp["fiabilidadMu"], _f1333)
    from backend.app import fiabilidad_mu
    check("fiabilidadMu: amistosos → baja · liga CONMEBOL → media",
          fiabilidad_mu(667)["nivel"] == "baja" and fiabilidad_mu(281)["nivel"] == "media",
          (fiabilidad_mu(667), fiabilidad_mu(281)))
    # dos bases distintas (Atlante con el nivel de la Expansión, 20/10/2026): μ cruza niveles que no comparan
    from backend.app import fiabilidad_mu_partido
    from backend.analisis import escala as _esc
    _bd = _esc.base_de
    _fxm = {"league_id": 140, "date": "2026-10-20", "home_team_id": 1, "away_team_id": 2}
    try:
        _esc.base_de = lambda t, f: {"id": 262 if t == 1 else 263, "pais": "Mexico",
                                     "categoria": "primera" if t == 1 else "segunda", "nombre": "x"}
        _fb = fiabilidad_mu_partido(_fxm)
        _esc.base_de = lambda t, f: {"id": 140, "pais": "Spain", "categoria": "primera", "nombre": "x"}
        _fm = fiabilidad_mu_partido(_fxm)
    finally:
        _esc.base_de = _bd
    check("fiabilidadMu del partido: bases distintas → baja con la relación; misma base → la de la liga",
          _fb["nivel"] == "baja" and _fb["escala"] == "rival de categoría inferior" and _fb["notaLiga"]
          and _fm["nivel"] == "alta" and "escala" not in _fm, (_fb, _fm))

    # regla de los 90': el diagnóstico corre limpio sobre la demo (sin AET/PEN)
    from backend.ingesta.pipeline import diagnostico_90
    check("pipeline --diagnostico-90 corre sobre la demo", diagnostico_90(os.path.join(tmp, "sad.db")) == 0)
    # ... y el detector del auto-sanado encuentra exactamente los torneos rotos
    import sqlite3 as _sq
    from backend.ingesta.extractor import torneos_90_pendientes
    con90 = _sq.connect(":memory:")
    con90.execute("CREATE TABLE fixtures (id INTEGER PRIMARY KEY, status_short TEXT, "
                  "fulltime_home INTEGER, fulltime_away INTEGER, league_id INTEGER, league_season INTEGER)")
    con90.executemany("INSERT INTO fixtures VALUES (?,?,?,?,?,?)", [
        (1, "AET", None, None, 1, 2026),   # roto (sin fulltime)
        (2, "PEN", None, None, 1, 2026),   # roto, mismo torneo
        (3, "AET", 1, 1, 1, 2026),         # sano
        (4, "FT", None, None, 140, 2026),  # FT: los 90' SON el resultado
    ])
    check("sanar 90': detecta el torneo roto y solo ese", torneos_90_pendientes(con90) == [(1, 2026, 2)])
    con90.close()

    # backtest §5 (muestreado, sin fuga): humo sobre la demo
    from backend.backtest_gap import backtest, BUCKETS_SENAL
    bt = backtest(muestra=60, semilla=1)
    check("backtest §5: corre sobre la demo con observaciones", bt["observaciones"] > 0, bt)
    check("backtest §5: buckets completos en clásica y ajustada",
          set(bt["clasica"]) == set(BUCKETS_SENAL) == set(bt["ajustada"]))
    check("backtest §5: residuales acotados a [−3, 3]",
          all(abs(s["residual"]) <= 3 for s in list(bt["clasica"].values()) + list(bt["ajustada"].values()) if s["n"]))
    check("backtest §5: n de la muestra coherente", bt["muestra"] == 60 and bt["universo"] == 120, bt)
    bt2 = backtest(muestra=40, semilla=2, horizonte=3, calibrar=True)
    check("backtest §5: horizonte trae buckets con residual medio de próximos N",
          bt2["horizonte"]["n"] == 3 and set(bt2["horizonte"]["ajustada"]) == set(BUCKETS_SENAL), bt2["horizonte"])
    check("backtest §5: calibración OLS devuelve 4 coeficientes y RMSE",
          bt2["calibracion"]["ols"] and len(bt2["calibracion"]["ols"]["coefs"]) == 4
          and bt2["calibracion"]["ols"]["rmse"] > 0 and bt2["calibracion"]["actual"]["rmse"] > 0, bt2["calibracion"])
    check("backtest §5: sin flags, horizonte/calibración/re-evaluación apagados",
          bt["horizonte"] is None and bt["calibracion"] is None and bt["con_mu_ols"] is None)
    check("backtest §5: con --calibrar re-evalúa las tablas con la μ OLS",
          bt2["con_mu_ols"] and set(bt2["con_mu_ols"]["ajustada"]) == set(BUCKETS_SENAL)
          and bt2["con_mu_ols"]["trampa"].keys() == bt2["trampa"].keys(), bt2["con_mu_ols"] and "ok")
    from backend.backtest_gap import calibracion_por_liga
    pl = calibracion_por_liga(top=3, muestra_por_liga=100, semilla=3)
    check("backtest §5: calibración por liga (demo: LaLiga + Champions, con nombre)",
          len(pl) == 2 and pl[0]["ligaId"] == 140 and "LaLiga" in pl[0]["nombre"]
          and pl[0]["n"] > pl[1]["n"], [(r["ligaId"], r["n"]) for r in pl])
    check("backtest §5: por liga trae OLS y RMSE comparado cuando hay muestra",
          pl[0]["ols"] and len(pl[0]["ols"]["coefs"]) == 4 and pl[0]["rmse_global"] > 0, pl[0])

    # /analisis-prepartido
    an = c.get(A + f"/analisis-prepartido/{vivo['id']}").json()
    check(
        "analisis: niveles + constantes + prediccion + resumen",
        an["niveles"]["local"]["binEtiqueta"] and an["constantes"]["local"] and an["prediccion"]["fixtureId"] == vivo["id"] and "recibe a" in an["resumen"],
    )

    # /equipos/{id}/stats — calculadas de fixtures
    st = c.get(A + f"/equipos/{betis}/stats").json()
    check("stats: 40 PJ y forma de 5", st["partidosJugados"] == 40 and len(st["forma"]) == 5, st)
    check("stats: promedios plausibles", 0 < st["golesFavorProm"] < 4 and 0 < st["golesContraProm"] < 4, st)
    check("stats: puntos coherentes (0–120)", 0 <= st["puntos"] <= 3 * st["partidosJugados"])
    # promedios avanzados desde fixture_stats (seed: 3 partidos, xG en 2, un córner null)
    av = st.get("avanzadas") or {}
    check("stats: avanzadas sobre los 3 partidos con ficha", av.get("partidos") == 3 and av.get("ventana") == 10, av)
    check("stats: xG promedio sobre los 2 que lo traen", st["xgProm"] == 1.4 and av["n"]["xg"] == 2, (st["xgProm"], av))
    check("stats: xG en contra = el del rival", st["xgContraProm"] == 0.9 and av["n"]["xgContra"] == 2, st["xgContraProm"])
    check("stats: posesión '56%' → número (55,56,57 → 56)", st["posesionProm"] == 56.0, st["posesionProm"])
    check("stats: tiros a puerta 4,5,6 → 5", st["tirosPuertaProm"] == 5.0, st["tirosPuertaProm"])
    check("stats: córner null NO cuenta como cero (5,7 → 6 sobre 2)",
          st["cornersProm"] == 6.0 and av["n"]["corners"] == 2, (st["cornersProm"], av))
    sv = c.get(A + "/equipos/599/stats").json()
    check("stats: sin ficha → avanzadas en 0 y todo null (nunca un cero)",
          sv["avanzadas"]["partidos"] == 0 and all(sv[k] is None for k in
          ("xgProm", "xgContraProm", "posesionProm", "tirosPuertaProm", "cornersProm")), sv)
    _tp = st.get("temporada") or {}
    check("520/539: stats trae la temporada de la liga doméstica (PJ ≤ la historia, ppp y posición)",
          _tp.get("ligaId") and 0 < _tp["partidosJugados"] <= st["partidosJugados"]
          and _tp["puntosPorPartido"] == round(_tp["puntos"] / _tp["partidosJugados"], 2), _tp)
    check("/equipos/999999/stats → 404", c.get(A + "/equipos/999999/stats").status_code == 404)

    # /equipos/{id}/plantilla — capa de jugadores (docs/JUGADORES.md)
    pl = c.get(A + f"/equipos/{betis}/plantilla").json()
    check("plantilla: origen de la temporada y plantel sin stats viajan (vigente · [] en la demo)",
          pl.get("origenTemporada") == "vigente" and pl.get("plantelSinStats") == [],
          (pl.get("origenTemporada"), pl.get("plantelSinStats")))
    check("plantilla: 16 jugadores orden minutos desc",
          len(pl["jugadores"]) == 16 and all(pl["jugadores"][i]["minutos"] >= pl["jugadores"][i + 1]["minutos"]
                                            for i in range(len(pl["jugadores"]) - 1)), len(pl.get("jugadores", [])))
    check("plantilla: nombre y temporada", pl["nombre"] and pl["temporada"] == 2025, {k: pl.get(k) for k in ("nombre", "temporada")})
    j0 = pl["jugadores"][0]
    check("jugador: pctMinutos del más usado = 1", j0["pctMinutos"] == 1.0, j0["pctMinutos"])
    check("jugador: confianza A/B/C coherente con minutos (salvo recién llegados)",
          all(j["recienLlegado"] or j["confianza"] == ("A" if j["minutos"] >= 1800 else "B" if j["minutos"] >= 600 else "C")
              for j in pl["jugadores"]))
    gk = next(j for j in pl["jugadores"] if j["posicion"] == "Portero")
    check("portero: paradas/GC por 90 presentes y sin participación ofensiva",
          gk["paradasP90"] is not None and gk["golesEncajadosP90"] is not None and gk["participacionOfensiva"] == 0, gk)
    campo = next(j for j in pl["jugadores"] if j["posicion"] != "Portero" and j["minutos"] > 0)
    check("jugador de campo: gaP90Ajustado encogido presente", campo["gaP90Ajustado"] is not None, campo)
    check("plantilla: participaciones suman <= 1",
          abs(sum(j["participacionOfensiva"] for j in pl["jugadores"])) <= 1.001)
    check("plantilla: HHI en (0, 1]", pl["dependencia"]["hhi"] is not None and 0 < pl["dependencia"]["hhi"] <= 1, pl["dependencia"])
    check("plantilla: top de dependencia <= 3 con nombres", 0 < len(pl["dependencia"]["top"]) <= 3 and pl["dependencia"]["top"][0]["nombre"])
    baja = [j for j in pl["jugadores"] if j["baja"]]
    check("plantilla: la baja demo llega con detalle", len(baja) == 1 and baja[0]["baja"]["detalle"] == "Lesión muscular", baja)
    nuevo = [j for j in pl["jugadores"] if j["recienLlegado"]]
    check("plantilla: recién llegado con origen y confianza degradada",
          len(nuevo) == 1 and nuevo[0]["recienLlegado"]["desde"] == "Deportivo Demo" and nuevo[0]["confianza"] in ("B", "C"), nuevo)
    check("plantilla: DT y revolución de ventana",
          pl["entrenador"]["nombre"] and pl["revolucion"]["llegadas"] == 1, {k: pl.get(k) for k in ("entrenador", "revolucion")})
    check("473: cada jugador de la plantilla trae también jugadorId (= id), como la tabla F1",
          all(j.get("jugadorId") == j["id"] for j in pl["jugadores"]), pl["jugadores"][:1])
    check("/equipos/999999/plantilla → 404", c.get(A + "/equipos/999999/plantilla").status_code == 404)
    # REVOLUCIÓN CON MINUTOS (incidencia 43, 23/10/2026): una vuelta de cesión
    # sin minutos en el club no cuenta; el total en papeles viaja aparte
    import sqlite3 as _sq43
    from datetime import datetime as _dt43, timezone as _tz43
    with _sq43.connect(os.path.join(tmp, "sad.db")) as _c43:
        _c43.execute("INSERT INTO traspasos (player_id, fecha, tipo, team_in, team_in_nombre, team_out, team_out_nombre) "
                     "VALUES (?,?,?,?,?,?,?)", (987654, _dt43.now(_tz43.utc).strftime("%Y-%m-%d"), "Loan",
                                                betis, "x", 998, "Cesión Demo"))
    _rv = c.get(A + f"/equipos/{betis}/plantilla").json()["revolucion"]
    check("43: la vuelta de cesión sin minutos NO cuenta (llegadas sigue en 1); en papeles son 2",
          _rv["llegadas"] == 1 and _rv["enPapeles"]["llegadas"] == 2 and "minutos" in _rv["criterio"], _rv)
    # …y la vuelta de cesión que jugó para el club hace TRES temporadas tampoco
    # (la Juventus salía con 13 llegadas «con minutos», 23/10/2026)
    with _sq43.connect(os.path.join(tmp, "sad.db")) as _c43:
        _temp43 = _c43.execute("SELECT MAX(season) FROM jugador_stats WHERE team_id=?", (betis,)).fetchone()[0]
        _c43.execute("INSERT INTO jugador_stats (player_id, team_id, league_id, season, minutos, partidos) "
                     "VALUES (987654, ?, 140, ?, 900, 10)", (betis, _temp43 - 3))
    _rv2 = c.get(A + f"/equipos/{betis}/plantilla").json()["revolucion"]
    check("43: minutos de hace 3 temporadas no hacen «con minutos» una llegada de hoy",
          _rv2["llegadas"] == 1, _rv2)
    with _sq43.connect(os.path.join(tmp, "sad.db")) as _c43:
        _c43.execute("UPDATE jugador_stats SET season=? WHERE player_id=987654", (_temp43,))
    _rv3 = c.get(A + f"/equipos/{betis}/plantilla").json()["revolucion"]
    check("43: con minutos en la temporada vigente, la misma llegada cuenta", _rv3["llegadas"] == 2, _rv3)
    with _sq43.connect(os.path.join(tmp, "sad.db")) as _c43:
        _c43.execute("DELETE FROM traspasos WHERE player_id=987654")
        _c43.execute("DELETE FROM jugador_stats WHERE player_id=987654")
    check("plantilla con datos: ingestaLanzada=false", pl["ingestaLanzada"] is False, pl.get("ingestaLanzada"))
    # equipo sin plantilla: degradación honesta; on-demand apagada en tests
    # (SAD_PLANTILLA_ONDEMAND=0) para no gastar requests si hubiera clave local
    os.environ["SAD_PLANTILLA_ONDEMAND"] = "0"
    sp = c.get(A + "/equipos/599/plantilla").json()
    check("plantilla vacía: jugadores=[] y temporada null, nada inventado",
          sp["jugadores"] == [] and sp["temporada"] is None and sp["dependencia"]["hhi"] is None, sp)
    check("plantilla vacía: sin on-demand no se lanza ingesta", sp["ingestaLanzada"] is False, sp.get("ingestaLanzada"))

    # /equipos/{id}/calendario — el bloque G del EFE, calculado sin IA
    cal = c.get(A + f"/equipos/{betis}/calendario").json()
    check("calendario: lista con rival, condición y etiquetas",
          isinstance(cal, list) and all(
              x["rival"] and x["condicion"] in ("L", "V") and isinstance(x["etiquetas"], list)
              for x in cal), cal[:1])
    check("calendario: en orden ascendente por fecha",
          [x["fecha"] for x in cal] == sorted(x["fecha"] for x in cal), [x["fecha"] for x in cal])
    check("calendario: toda etiqueta viaja con su dato (nunca una opinión suelta)",
          all(e["codigo"] and e["dato"] for x in cal for e in x["etiquetas"]),
          [e for x in cal for e in x["etiquetas"]])
    check("calendario: n acota el número de partidos",
          len(c.get(A + f"/equipos/{betis}/calendario?n=1").json()) <= 1)
    check("calendario: n fuera de rango → 422",
          c.get(A + f"/equipos/{betis}/calendario?n=0").status_code == 422)
    check("/equipos/999999/calendario → 404",
          c.get(A + "/equipos/999999/calendario").status_code == 404)

    # /constantes: nivelRival es el CONTINUO con el que ponderó el motor, aunque
    # processed_matches guarde el bin 0–9 (como hace el pipeline real). Se
    # simula esa base: se truncan los niveles a entero y el contrato no debe cambiar.
    import sqlite3 as _sq
    antes = c.get(A + f"/constantes/{betis}?limit=500").json()
    with _sq.connect(os.path.join(tmp, "discreto.db")) as _d:
        _d.execute("UPDATE processed_matches SET nivel_rival = CAST(nivel_rival AS INTEGER)")
    despues = c.get(A + f"/constantes/{betis}?limit=500").json()
    check("constantes: nivelRival se recupera de las q (gf·nivel) y no del bin de processed_matches",
          all(abs(x["q"]["golesAnotado"] - x["golesFavor"] * x["nivelRival"]) < 1e-3 for x in despues if x["golesFavor"])
          and any(x["nivelRival"] != int(x["nivelRival"]) for x in despues), [x["nivelRival"] for x in despues[:5]])
    check("constantes: con la base en bins el contrato entrega LOS MISMOS niveles que antes",
          all(abs(a["nivelRival"] - b["nivelRival"]) < 1e-3 for a, b in zip(antes, despues)),
          [(a["nivelRival"], b["nivelRival"]) for a, b in list(zip(antes, despues))[:4]])
    check("constantes: en un 0-0 el nivel sale de levels.db (nunca 0 ni el bin)",
          all(x["nivelRival"] > 0 for x in despues if x["golesFavor"] == 0 and x["golesContra"] == 0))

    # /equipos/{id}/burbujas — reventón de la burbuja, calculado sin IA (docs/REVENTON.md)
    bu = c.get(A + f"/equipos/{betis}/burbujas").json()
    of = bu.get("otrasFamilias") or {}
    check("burbujas: trae las otras familias contadas (descripción, no riesgo) con su perfil de doble oportunidad",
          "descripción, no riesgo" in of.get("nota", "") and isinstance(of.get("lineas"), list)
          and isinstance(of.get("familias"), list) and of["familias"]
          and (of.get("condicion") is None or "perfilDc" in of), {k: of.get(k) for k in ("condicion", "lineas")})
    check("burbujas: cabecera con nivel, bin, mandan, estabilidad y las tres familias",
          bu["equipoId"] == betis and bu["nombre"] and isinstance(bu["bin"], int)
          and bu["mandan"]["tipo"] in ("globales", "especificas")
          and set(bu["familias"]) == {"total", "local", "visita"}
          and bu["estabilidad"]["grado"] in ("estable", "en transición", "inestable", "sin dato"), {k: bu.get(k) for k in ("equipoId", "bin", "mandan")})
    check("burbujas: procesa toda la historia de constantes del equipo",
          bu["partidos"] == len(c.get(A + f"/constantes/{betis}?limit=500").json()), bu["partidos"])
    fam = bu["familias"]["total"]
    check("burbujas: cada reventón viaja con el rival, su nivel, el resultado y la K pico",
          all(r["rival"] and r["nivelRival"] >= 0 and "-" in r["resultado"] and r["kPico"] > 0 and r["partidos"] >= 1
              for r in fam["reventones"]), fam["reventones"][:1])
    check("burbujas: local + visita = total en partidos en condición",
          bu["familias"]["local"]["partidosEnCondicion"] + bu["familias"]["visita"]["partidosEnCondicion"]
          == fam["partidosEnCondicion"])
    ult = c.get(A + f"/constantes/{betis}?limit=1").json()[0]["fusion"]["k"]
    check("burbujas: la burbuja abierta coincide con la última K fusionada del contrato (o no hay si es 0)",
          (fam["actual"] is None) == (ult == 0) and (fam["actual"] is None or abs(fam["actual"]["k"] - ult) < 0.01),
          (fam["actual"], ult))
    check("burbujas: con burbuja abierta hay riesgo con motivos y confianza; sin ella, riesgo null",
          (fam["actual"] is None and fam["riesgo"] is None)
          or (fam["riesgo"]["nivel"] in ("bajo", "medio", "alto", "muy alto", "sin base")
              and fam["riesgo"]["motivos"] and fam["riesgo"]["confianza"] in ("baja", "media", "alta")), fam["riesgo"])
    check("burbujas: el próximo rival viaja con su nivel (o no hay próximo)",
          bu["proximo"] is None or (bu["proximo"]["condicion"] in ("L", "V") and bu["proximo"]["nivelRival"] > 0), bu["proximo"])
    check("burbujas: dueños/organización declarado sin dato, jamás rellenado",
          any("dueños" in s for s in bu["estabilidad"]["sinDato"]))
    check("burbujas: el aviso dice que es guía, no probabilidad", "no probabilidad" in bu["aviso"])
    # cuánto separa el riesgo en SU liga (29/10/2026, REVENTON §16): el Betis es de LaLiga
    sl = bu.get("separacionLiga") or {}
    check("/burbujas trae separacionLiga de LaLiga: AUC 0.648, nivel alta, con nota",
          sl.get("ligaId") == 140 and sl.get("auc") == 0.648 and sl.get("nivel") == "alta" and sl.get("nota"), sl)
    import backend.app as _app837
    check("837: el Brasileirão desempata por victorias antes que por diferencia de gol",
          71 in _app837.DESEMPATE_VICTORIAS and 140 not in _app837.DESEMPATE_VICTORIAS)
    from backend.analisis import escala as _esc974
    _f974 = [{"ligaId": 145}] * 14 + [{"ligaId": 144}] * 6
    check("974/975: con la mitad o más de los últimos partidos de liga en otra categoría, se marca; si no, no",
          (_esc974.historia_otra_categoria(_f974, 144) or {}).get("partidos") == 14
          and _esc974.historia_otra_categoria(_f974, 145) is None)
    # 1034 (Atlante): 14 de los últimos 20 en la base de hoy, pero 130 de 150 de liga de la de abajo
    _f1034 = [{"ligaId": 263}] * 130 + [{"ligaId": 262}] * 6 + [{"ligaId": 263}] * 0 + [{"ligaId": 262}] * 14
    _h1034 = _esc974.historia_otra_categoria(_f1034, 262) or {}
    check("1034: el ascendido con la historia casi entera de la categoría de abajo se marca (enTodaLaHistoria)",
          _h1034.get("enTodaLaHistoria") is True and _h1034.get("partidos") == 130 and _h1034.get("de") == 150
          and _esc974.historia_otra_categoria([{"ligaId": 262}] * 150, 262) is None, _h1034)
    from backend.analisis import separacion_liga as _sep
    check("los cortes de la separación: 0.64 alta · 0.60 media · debajo baja · sin dato sin medir",
          [_sep.nivel_de(x) for x in (0.68, 0.64, 0.63, 0.60, 0.58, None)]
          == ["alta", "alta", "media", "media", "baja", "sin medir"])
    check("990: la Coupe de France entra a la agenda desde la ronda de 64; el 7.º tour (ultramar) no",
          _sep.copa_en_agenda(66, "7th Round", "Coupe de France")[0] == 0
          and _sep.copa_en_agenda(66, "Round of 64", "Coupe de France")[0] == 8)
    # 1200 (04/11/2026): la API escribe «1/128-finals» y casaba con «final»
    check("1200: la Coupe de France con la ronda «1/N-finals» entra por el número, no por la palabra final",
          _sep.copa_en_agenda(66, "1/128-finals", "Coupe de France")[0] == 0
          and _sep.copa_en_agenda(66, "1/64-finals", "Coupe de France")[0] == 0
          and _sep.copa_en_agenda(66, "1/32-finals", "Coupe de France")[0] == 8
          and _sep.copa_en_agenda(66, "Final", "Coupe de France")[0] == 8)
    check("1200: «1/4-finals» es desde cuartos y «1/16-finals» no; la final sigue siéndolo",
          _sep.es_desde_cuartos("1/4-finals") and _sep.es_desde_cuartos("1/2-finals")
          and not _sep.es_desde_cuartos("1/16-finals") and _sep.es_desde_cuartos("Final")
          and _sep.es_desde_cuartos("Quarter-finals"))
    from backend.analisis import parte as _p1200, tde as _t1200
    check("1200: la fase decisiva internacional lee «1/N-finals» por el número; la semifinal «1/2-finals» también",
          _p1200.es_fase_decisiva("1/8-finals") and not _p1200.es_fase_decisiva("1/16-finals")
          and not _p1200.es_fase_decisiva("1/128-finals") and _p1200.es_fase_decisiva("Quarter-finals")
          and _p1200.es_fase_decisiva("Round of 16") and not _p1200.es_fase_decisiva("League Stage - 4")
          and _t1200._semi_o_final("1/2-finals") and not _t1200._semi_o_final("1/8-finals"))
    sc = _sep.de_liga(143, "Copa del Rey")
    check("una copa medida da su separación como copa, con la nota del 1X2 del mercado",
          sc["competicion"] == "copa" and sc["auc"] == 0.727 and sc["nivel"] == "alta"
          and "no del motor" in sc["nota"], sc)
    check("la EFL Cup separa poco: nivel baja", _sep.de_liga(48)["nivel"] == "baja")
    _bl, _b2 = next(iter(k for k in _sep.SEPARACION if _sep.SEPARACION[k][0] >= 0.64)), \
        next(iter(k for k in _sep.SEPARACION if _sep.SEPARACION[k][0] < 0.60))
    check("869: el ascendido lleva la separación de la liga del PARTIDO si está medida, no la de su base vieja",
          _sep.del_partido(_b2, "base vieja", _bl)["ligaId"] == _bl
          and _sep.del_partido(_b2, "base", 999999)["ligaId"] == _b2
          and _sep.del_partido(_b2, "base", None)["ligaId"] == _b2)
    check("una liga sin medir no inventa un AUC", _sep.de_liga(999)["auc"] is None
          and _sep.de_liga(999)["nivel"] == "sin medir")
    # SELECCIONES (12/11/2026, REVENTON §16.2): un torneo medido da lo suyo; la
    # Liga de las Naciones, sin historia en la base, la de TODAS las selecciones
    _s32, _s5 = _sep.de_liga(32, "Eliminatorias UEFA"), _sep.de_liga(5, "UEFA Nations League")
    check("selecciones: las eliminatorias UEFA dan su separación medida, fechada el 12/11",
          _s32["auc"] == 0.743 and _s32["nivel"] == "alta" and _s32["medidoEn"] == _sep.MEDIDO_SELECCIONES, _s32)
    check("selecciones: la Liga de las Naciones va con la de todas las selecciones y lo dice",
          (_s5["auc"], _s5["n"]) == _sep.SELECCIONES_TODAS and "sin medir por sí sola" in _s5["nota"], _s5)
    check("selecciones: manda el torneo del PARTIDO, no la base (eliminatorias → Liga de las Naciones)",
          _sep.del_partido(32, "Eliminatorias UEFA", 5)["ligaId"] == 5)
    # NINGÚN TORNEO DE SELECCIONES ES UNA COPA: «World Cup», «Copa America» y
    # «Africa Cup of Nations» casaban con la expresión de copas y salían de las métricas
    from backend.analisis import escala as _esc_sel
    check("selecciones: el Mundial, las eliminatorias, la Copa América y la Copa Africana no son copa nacional",
          not any(_esc_sel.es_copa_nacional(lid, nom, set()) for lid, nom in (
              (1, "World Cup"), (32, "World Cup - Qualification Europe"), (9, "Copa America"),
              (6, "Africa Cup of Nations"), (7, "Asian Cup")))
          and _esc_sel.es_copa_nacional(143, "Copa del Rey", set()))
    check("selecciones: ni copa en la escala, y de «primera» en cualquier torneo (también los menores)",
          not _esc_sel.es_copa(32, "World Cup - Qualification Europe")
          and _esc_sel.categoria(536, "CONCACAF Nations League") == "primera"
          and 10 in _esc_sel.AMISTOSOS)
    from backend.ingesta import extractor as _ext_sel
    _amis = lambda liga, a, b: {"league": {"id": liga}, "teams": {"home": {"name": a}, "away": {"name": b}}}
    check("selecciones: de los amistosos se guardan las absolutas (fuera sub-XX y femeninas)",
          _ext_sel._amistoso_juvenil(_amis(10, "Brazil U17", "USA U17"))
          and _ext_sel._amistoso_juvenil(_amis(10, "England W", "Spain W"))
          and not _ext_sel._amistoso_juvenil(_amis(10, "Peru", "Bolivia"))
          and not _ext_sel._amistoso_juvenil(_amis(32, "Spain U21", "Malta U21")))
    check("selecciones: todos los torneos están en la ingesta; los amistosos, Oceanía y la Concacaf NL son menores",
          set(_ext_sel.TORNEOS_SELECCIONES) <= set(_ext_sel.LIGAS)
          and {10, 33, 536} <= _ext_sel.LIGAS_MENORES and 5 in _ext_sel.ligas_vivo())
    check("/equipos/999999/burbujas → 404", c.get(A + "/equipos/999999/burbujas").status_code == 404)
    # LOS GOLES ACOTADOS (REVENTON §17): sin modelo calibrado lo dice; con uno, intervalo y marcador acotado
    from backend.analisis import goles as _gol
    _fx_ga = c.get(A + f"/constantes/{betis}?limit=1").json()[0]["fixtureId"]
    bu = c.get(A + f"/equipos/{betis}/burbujas?proximo={_fx_ga}").json()
    if bu.get("proximo"):
        _orig_m = _gol.MODELO_GOLES
        _gol.MODELO_GOLES = None
        try:
            _sin = c.get(A + f"/equipos/{betis}/burbujas?proximo={_fx_ga}").json().get("golesAcotados") or {}
        finally:
            _gol.MODELO_GOLES = _orig_m
        check("/burbujas: sin modelo calibrado, golesAcotados dice sinDato (no inventa)", "sinDato" in _sin, _sin)
        _m = _gol.MODELO_GOLES
        check("el modelo calibrado es coherente: las 10 variables con media, desvío > 0 y beta, y su tasa medida",
              _m and _m["vars"] == list(_gol.VARIABLES) and all(_m["desvio"][v] > 0 for v in _m["vars"])
              and set(_m["beta"]) == set(_m["vars"]) and 0.5 < _m["intervaloAcierta"] < 0.8, _m)
        _x0 = {v: _m["media"][v] for v in _m["vars"]}
        check("con un equipo promedio el modelo espera ~1,3 goles (la media de la base es 1,35)",
              1.1 < _gol.lambda_de(_x0) < 1.5, _gol.lambda_de(_x0))
        _gol.MODELO_GOLES = {"vars": list(_gol.VARIABLES), "intercepto": math.log(1.3),
                             "media": {v: 0.0 for v in _gol.VARIABLES}, "desvio": {v: 1.0 for v in _gol.VARIABLES},
                             "beta": {v: (0.3 if v == "lnAtaque" else 0.0) for v in _gol.VARIABLES},
                             "calibradoEn": "2026-10-30", "partidos": 1, "intervaloAcierta": 0.64,
                             "marcadorAcotadoAcierta": 0.41}
        try:
            ga = c.get(A + f"/equipos/{betis}/burbujas?proximo={bu['proximo']['fixtureId']}").json().get("golesAcotados") or {}
        finally:
            _gol.MODELO_GOLES = _orig_m
        mete = ga.get("mete") or {}
        check("/burbujas: con modelo, mete y recibe con intervalo de dos y de tres goles, y el marcador acotado",
              mete.get("intervalo", {}).get("hasta") == mete.get("intervalo", {}).get("desde", -9) + 1
              and mete.get("intervaloAmplio", {}).get("hasta") == mete.get("intervaloAmplio", {}).get("desde", -9) + 2
              and 0 < mete["intervalo"]["prob"] <= mete["intervaloAmplio"]["prob"] <= 1
              and len(ga.get("marcadorAcotado", {}).get("marcadores") or []) == 4
              and ga.get("modelo", {}).get("intervaloAcierta") == 0.64, ga)
        _lam = _gol.acotar_lambdas(1.6, 0.9, "A", "B")
        check("acotar: con 1,6 contra 0,9 goles esperados, local 1-2 y visita 0-1, marcadores 1-0 1-1 2-0 2-1",
              (_lam["local"]["intervalo"]["desde"], _lam["visita"]["intervalo"]["desde"]) == (1, 0)
              and _lam["marcadorAcotado"]["marcadores"] == ["1-0", "1-1", "2-0", "2-1"], _lam)
        check("objetivo: 2-1 cae en el marcador acotado; 3-0 no", _gol.objetivo(_lam, 2, 1)["marcadorAcotado"]
              and not _gol.objetivo(_lam, 3, 0)["marcadorAcotado"])

    # vista «al día del partido» (antesDe): la historia se corta ANTES del fixture
    # y ese fixture hace de próximo — releer un análisis pasado sin el resultado
    fin = c.get(A + f"/fixtures?estado=finalizado&equipoId={betis}&orden=desc&limit=1").json()[0]
    todas = c.get(A + f"/constantes/{betis}?limit=500").json()
    antes = c.get(A + f"/constantes/{betis}?limit=500&antesDe={fin['id']}").json()
    check("antesDe: excluye el propio partido y todo lo posterior (corte estricto por fecha)",
          antes and len(antes) < len(todas) and all(x["fixtureId"] != fin["id"] and x["fecha"] < fin["fecha"] for x in antes),
          (len(antes), len(todas), fin["fecha"], antes[:1]))
    nva = c.get(A + f"/niveles/{betis}?limit=1&antesDe={fin['id']}").json()
    check("antesDe en niveles: el último nivel es anterior al partido", nva and nva[0]["fecha"] < fin["fecha"], nva)
    bu2 = c.get(A + f"/equipos/{betis}/burbujas?antesDe={fin['id']}").json()
    check("burbujas antesDe: ese partido es el próximo (rival, condición, nivel) y la historia es la previa",
          bu2["proximo"]["fixtureId"] == fin["id"] and bu2["proximo"]["condicion"] in ("L", "V")
          and bu2["proximo"]["nivelRival"] > 0 and bu2["partidos"] == len(antes), (bu2["proximo"], bu2["partidos"]))
    check("burbujas antesDe: la plantilla de HOY no se usa → estabilidad sin dato, confianza ≤ media",
          bu2["estabilidad"]["grado"] == "sin dato"
          and (bu2["familias"]["total"]["riesgo"] is None or bu2["familias"]["total"]["riesgo"]["confianza"] != "alta"), bu2["estabilidad"])
    check("burbujas antesDe: es exactamente la construcción del backtest (rival real, historia previa)",
          bu2["familias"]["total"]["actual"] is None or bu2["familias"]["total"]["actual"]["aplicaAlProximo"] is True)
    check("antesDe de un fixture inexistente → 404", c.get(A + f"/constantes/{betis}?antesDe=999999").status_code == 404)
    ajeno = next(f for f in fx if betis not in (f["local"]["id"], f["visitante"]["id"]))
    check("burbujas antesDe con un fixture que el equipo no juega → 400",
          c.get(A + f"/equipos/{betis}/burbujas?antesDe={ajeno['id']}").status_code == 400)
    # proximo=<fixtureId>: ESE partido hace de próximo, con la historia ENTERA
    # (al Betis le salía un rival que no era el del partido: un fixture viejo del calendario)
    bu3 = c.get(A + f"/equipos/{betis}/burbujas?proximo={fin['id']}").json()
    check("burbujas proximo=: ese partido es el próximo y la historia NO se corta",
          bu3["proximo"]["fixtureId"] == fin["id"] and bu3["partidos"] == len(todas) and "vistaAlDia" not in bu3,
          (bu3["proximo"], bu3["partidos"], len(todas)))
    check("burbujas proximo= con un fixture que el equipo no juega → 400; inexistente → 404",
          c.get(A + f"/equipos/{betis}/burbujas?proximo={ajeno['id']}").status_code == 400
          and c.get(A + f"/equipos/{betis}/burbujas?proximo=999999").status_code == 404)

    # /analisis/burbujas/backtest — calibración sobre las .db del servidor (maestro, no Cowork)
    bk = c.get(A + "/analisis/burbujas/backtest?padron=false&muestra=3").json()
    check("backtest: resumen con tasas por nivel, señales, por liga y ligas evaluadas",
          set(bk["porNivel"]) == {"bajo", "medio", "alto", "muy alto"} and "senales" in bk and isinstance(bk["porLiga"], list)
          and bk["ligasEvaluadas"] == ["todas"] and bk["equipos"] == 3, {k: bk.get(k) for k in ("ligasEvaluadas", "equipos")})
    check("backtest: horizonte fuera de rango → 422", c.get(A + "/analisis/burbujas/backtest?horizonte=9").status_code == 422)
    check("backtest: NO está en la lista de permitidos de Cowork (es calibración, no un dato del parte)",
          not appmod._cowork_puede("GET", A + "/analisis/burbujas/backtest"))
    check("burbujas del equipo SÍ está abierto a Cowork (GET /equipos/*)",
          appmod._cowork_puede("GET", A + f"/equipos/{betis}/burbujas"))
    check("corregir el DT de un parte SÍ está abierto a Cowork; la cuarentena NO",
          appmod._cowork_puede("POST", A + "/analisis/cowork/123/dt")
          and not appmod._cowork_puede("POST", A + "/analisis/cowork/123/cuarentena"))

    # /fixtures/{id}/ficha — puente con los skills
    fi = c.get(A + f"/fixtures/{vivo['id']}/ficha").json()
    check("ficha: ambos lados con plantilla y congestión",
          fi["local"]["jugadores"] and fi["visitante"]["jugadores"]
          and "diasDescanso" in fi["local"]["congestion"] and fi["local"]["congestion"]["partidos21d"] >= 0, fi["local"].get("congestion"))
    check("ficha: nombres de los equipos", fi["local"]["nombre"] and fi["visitante"]["nombre"])
    check("/fixtures/999999/ficha → 404", c.get(A + "/fixtures/999999/ficha").status_code == 404)
    check("ficha: trae `eliminatoria` (null en un partido de liga; incidencia 774)",
          "eliminatoria" in fi and fi["eliminatoria"] is None, fi.get("eliminatoria"))
    # ficha TÁCTICA (fase A del DTP): XI con carriles, goles con asistente, stats
    t = fi.get("tactica") or {}
    check("ficha táctica: capturada", t.get("capturada") is True, t.get("capturada"))
    ali = (t.get("alineaciones") or {}).get("local") or {}
    check("ficha táctica: XI del local con formación", len(ali.get("titulares", [])) == 11 and ali.get("formacion"), ali.get("formacion"))
    check("ficha táctica: conGrid y carriles de M2",
          ali.get("conGrid") is True and all(j["carril"] for j in ali.get("titulares", [])),
          [j.get("carril") for j in ali.get("titulares", [])][:4])
    check("ficha táctica: suplentes sin carril (no están en el campo)",
          all(j["carril"] is None for j in ali.get("suplentes", [])), ali.get("suplentes"))
    gol = next((e for e in t.get("eventos", []) if e["tipo"] == "Goal" and e["asistente"]), None)
    check("ficha táctica: el gol trae autor y asistente (M4)", bool(gol and gol["jugador"]), gol)
    check("ficha táctica: estadísticas por equipo",
          (t.get("estadisticas") or {}).get("local", {}).get("Ball Possession") == "58%", t.get("estadisticas"))
    # un partido sin ficha capturada NO inventa nada
    otro = next(f for f in fx if f["id"] != vivo["id"])
    t2 = c.get(A + f"/fixtures/{otro['id']}/ficha").json().get("tactica") or {}
    check("ficha táctica: sin capturar → capturada=false y sin alineaciones",
          t2.get("capturada") is False and not t2.get("eventos"), t2)

    # resúmenes para el cruce con los skills (motor EFE/timeline)
    from backend import jugadores as jugcapa
    rs = jugcapa.resumen_para_skills(betis)
    check("resumen skills: plantel/dt/bajas presentes",
          "plantel" in rs and "dt" in rs and "bajas" in rs, sorted(rs))
    check("resumen skills: la baja lleva su peso (% de minutos)", "% de minutos" in rs.get("bajas", ""), rs.get("bajas"))
    check("resumen skills: fuente citada", "[fuente: sad.db" in rs.get("plantel", ""))
    mv = jugcapa.movimientos_para_timeline(betis)
    check("movimientos timeline: traspaso y DT con fechas", "llega de" in mv and "DT vigente" in mv, mv)

    # ── el flag Missing Fixture como señal CON UMBRAL (deuda 6, corrida del 16/09) ──
    # Betis: 1 marcado de 16 (6%) → señal; la baja cuenta y viaja con su lectura
    check("Missing Fixture: 1 de 16 marcados es señal (bajo el umbral del 25%)",
          pl["missingFixture"] and pl["missingFixture"]["lectura"] == "senal"
          and pl["missingFixture"]["marcados"] == 1 and pl["missingFixture"]["plantilla"] == 16
          and baja[0]["baja"]["lectura"] == "senal", pl.get("missingFixture"))
    # Sevilla: la API marca a 9 de 16 (56%) → ruido: ninguna cuenta como baja
    import sqlite3 as _sq
    sevilla = 536
    con_mf = _sq.connect(os.path.join(tmp, "sad.db"))
    con_mf.executemany(
        "INSERT OR REPLACE INTO jugador_bajas (player_id, team_id, season, tipo, detalle, fecha) "
        "VALUES (?, ?, 2025, 'Missing Fixture', 'Coach''s decision', '2026-09-10')",
        [(sevilla * 1000 + i, sevilla) for i in range(8)],
    )
    con_mf.commit()
    con_mf.close()
    pl_r = c.get(A + f"/equipos/{sevilla}/plantilla").json()
    marc = [j for j in pl_r["jugadores"] if j["baja"]]
    check("Missing Fixture: 9 de 16 marcados (56%) → ruido, y cada baja lo dice",
          pl_r["missingFixture"]["lectura"] == "ruido" and pl_r["missingFixture"]["marcados"] == 9
          and len(marc) == 9 and all(j["baja"]["lectura"] == "ruido" for j in marc), pl_r.get("missingFixture"))
    # 415/71 (24/10/2026): una SANCIÓN es señal aunque el equipo pase el umbral
    _c415 = _sq.connect(os.path.join(tmp, "sad.db"))
    _c415.execute("UPDATE jugador_bajas SET detalle='Red Card' WHERE player_id=? AND team_id=?",
                  (sevilla * 1000 + 0, sevilla))
    _c415.commit()
    _pl415 = c.get(A + f"/equipos/{sevilla}/plantilla").json()
    _roja = next(j for j in _pl415["jugadores"] if j["id"] == sevilla * 1000 + 0)["baja"]
    check("415: con el equipo en ruido (56 %), la roja (Vinícius) sale SEÑAL y marcada sanción",
          _pl415["missingFixture"]["lectura"] == "ruido" and _roja["lectura"] == "senal" and _roja.get("sancion"), _roja)
    # …y las marcas que el once ya desmintió NO cuentan para la densidad
    _c415.execute("INSERT INTO fixtures (id, date, home_team_id, away_team_id, status_short, status_long, "
                  "goals_home, goals_away) VALUES (990415, '2026-09-20 20:00:00', ?, 599, 'FT', 'Match Finished', 1, 0)",
                  (sevilla,))
    _c415.executemany("INSERT INTO alineaciones (fixture_id, team_id, player_id, jugador, titular) VALUES (990415, ?, ?, 'x', 1)",
                      [(sevilla, sevilla * 1000 + i) for i in range(1, 8)])
    _c415.commit()
    _pl415b = c.get(A + f"/equipos/{sevilla}/plantilla").json()
    _mf = _pl415b["missingFixture"]
    check("415: 7 de las 9 marcas ya desmentidas por el once → vigentes 2 de 16 (12,5 %) → SEÑAL",
          _mf["marcados"] == 2 and _mf["desmentidas"] == 7 and _mf["lectura"] == "senal", _mf)
    _c415.execute("DELETE FROM alineaciones WHERE fixture_id=990415")
    _c415.execute("DELETE FROM fixtures WHERE id=990415")
    _c415.execute("UPDATE jugador_bajas SET detalle='Coach''s decision' WHERE player_id=? AND team_id=?",
                  (sevilla * 1000 + 0, sevilla))
    _c415.commit()
    _c415.close()
    from backend.jugadores import es_sancion as _es_s
    check("415: qué es sanción", all(_es_s(x) for x in ("Red Card", "Yellow Cards", "Suspended", "Suspension"))
          and not any(_es_s(x) for x in ("Knee Injury", "Coach's decision", "Inactive", "Off the roster", None)))
    rs_r = jugcapa.resumen_para_skills(sevilla)
    check("resumen skills con ruido: no lista bajas y avisa la densidad para confirmar en prensa",
          "densidad de ruido" in rs_r.get("bajas", "") and "% de minutos" not in rs_r.get("bajas", ""), rs_r.get("bajas"))
    check("la línea del plantel no marca BAJA a los de ruido",
          "BAJA:" not in rs_r.get("plantel", ""), rs_r.get("plantel", "")[:200])
    from backend.analisis.burbuja import estabilidad_de
    est_r = estabilidad_de(pl_r, "2026-09-16")
    check("estabilidad de la burbuja: las bajas de ruido no cuentan (0, no 9)", est_r["bajas"] == 0, est_r)
    est_s = estabilidad_de(pl, "2026-09-16")
    check("y la de señal sí (Betis: 1)", est_s["bajas"] == 1, est_s)
    # LA BAJA QUE EL ONCE DESMIENTE (22/10/2026, incidencias 2, 132, 142, 143, 149, 167, 312): el de baja
    # fue titular en un partido posterior a la fecha de la baja → `desmentida`, no cuenta en ningún lado
    _jb = baja[0]["id"]
    _c_d = _sq.connect(os.path.join(tmp, "sad.db"))
    _c_d.execute("UPDATE jugador_bajas SET fecha='2026-09-01' WHERE player_id=? AND team_id=?", (_jb, betis))
    _c_d.execute("INSERT INTO fixtures (id, date, home_team_id, away_team_id, status_short, status_long, "
                 "goals_home, goals_away) VALUES (990991, '2026-09-20 20:00:00', ?, 599, 'FT', 'Match Finished', 1, 0)",
                 (betis,))
    _c_d.execute("INSERT INTO alineaciones (fixture_id, team_id, player_id, jugador, titular) VALUES (990991, ?, ?, 'x', 1)",
                 (betis, _jb))
    _c_d.commit()
    _pl_d = c.get(A + f"/equipos/{betis}/plantilla").json()
    _bd = next(j for j in _pl_d["jugadores"] if j["id"] == _jb)["baja"]
    check("baja desmentida: titular el 20/09 con la baja del 01/09 → lectura «desmentida», con las dos fechas",
          _bd["lectura"] == "desmentida" and _bd["desmentidaPorOnce"] == {"fechaBaja": "2026-09-01", "jugoEl": "2026-09-20"}
          and _bd["lecturaApi"] == "senal", _bd)
    check("y ya no cuenta: ni en la estabilidad ni en el resumen del skill",
          estabilidad_de(_pl_d, "2026-09-25")["bajas"] == 0
          and "% de minutos" not in jugcapa.resumen_para_skills(betis).get("bajas", ""),
          (estabilidad_de(_pl_d, "2026-09-25"), jugcapa.resumen_para_skills(betis).get("bajas")))
    _c_d.execute("UPDATE jugador_bajas SET fecha='2026-09-25' WHERE player_id=? AND team_id=?", (_jb, betis))
    _c_d.commit()
    _bd2 = next(j for j in c.get(A + f"/equipos/{betis}/plantilla").json()["jugadores"] if j["id"] == _jb)["baja"]
    check("una baja posterior al último partido que jugó sigue siendo baja", _bd2["lectura"] == "senal", _bd2)
    _c_d.execute("DELETE FROM alineaciones WHERE fixture_id=990991")
    _c_d.execute("DELETE FROM fixtures WHERE id=990991")
    _c_d.commit()
    _c_d.close()
    check("un equipo sin bajas marcadas viaja con missingFixture null",
          c.get(A + "/equipos/599/plantilla").json().get("missingFixture") is None)

    # /analisis/despensa — carga manual desde el Claude de escritorio
    carga = c.post(A + "/analisis/despensa", json={
        "equipos": [
            {"equipo": "Real Betis", "datos": {"dt": "DT investigado en desktop",
                                               "bajas": "Sin bajas", "invalido": "x", "plantel": ""}},
            {"equipo": "Sevilla FC", "datos": {"xi_reciente": "XI del último partido"}},
        ],
        "fuentes": ["https://ejemplo.com"],
    }).json()
    check("despensa: deposita los válidos y reporta ignorados",
          carga["depositados"] == 3 and carga["tiposIgnorados"] == ["invalido"], carga)
    from backend.analisis import db as efedb2
    frescos_d, _falt_d = efedb2.investigacion_de("Real Betis")
    check("despensa: lo depositado queda fresco para el próximo EFE",
          frescos_d.get("dt") == "DT investigado en desktop" and frescos_d.get("bajas") == "Sin bajas",
          {k: frescos_d.get(k) for k in ("dt", "bajas")})
    # canonización: el barrido de liga puede traer variantes del nombre
    carga2 = c.post(A + "/analisis/despensa", json={
        "equipos": [{"equipo": "Betis", "datos": {"dt": "DT vía nombre corto"}}],
    }).json()
    check("despensa: nombre canonizado al de la app (Betis → Real Betis)",
          carga2.get("canonizados", {}).get("Betis") == "Real Betis"
          and carga2["equipos"] == ["Real Betis"], carga2)
    frescos_d2, _ = efedb2.investigacion_de("Real Betis")
    check("despensa: el depósito canonizado queda bajo teams.name",
          frescos_d2.get("dt") == "DT vía nombre corto", frescos_d2.get("dt"))
    # tokens sin orden / añadidos ("Betis Real" → "Real Betis"; caso FC Cajamarca vs Cajamarca FC)
    carga3 = c.post(A + "/analisis/despensa", json={
        "equipos": [{"equipo": "Club Betis Real", "datos": {"dt": "DT por tokens"}}],
    }).json()
    check("despensa: canonización por tokens sin orden",
          carga3.get("canonizados", {}).get("Club Betis Real") == "Real Betis", carga3)
    # cronología del timeline: lista de eventos cargable desde el escritorio
    carga_tl = c.post(A + "/analisis/despensa", json={
        "equipos": [{"equipo": "Real Betis", "datos": {"timeline_eventos": [
            {"fecha": "2026-03-01", "aproximada": False, "tipo": "tecnico",
             "titulo": "Cambio de DT", "detalle": "Llega el nuevo técnico", "fuente": "prensa"},
        ]}}],
    }).json()
    frescos_tl, falt_tl = efedb2.investigacion_de("Real Betis")
    check("despensa: timeline_eventos se deposita como lista",
          carga_tl["depositados"] == 1 and isinstance(frescos_tl.get("timeline_eventos"), list)
          and frescos_tl["timeline_eventos"][0]["tipo"] == "tecnico", carga_tl)
    check("despensa: timeline_eventos NO cuenta como faltante del EFE",
          "timeline_eventos" not in efedb2.TIPOS and "timeline_eventos" not in falt_tl)
    check("despensa: equipos vacío → 422",
          c.post(A + "/analisis/despensa", json={"equipos": []}).status_code == 422)
    check("despensa: cuerpo inválido → 422",
          c.post(A + "/analisis/despensa", json={"equipos": [{"equipo": "X"}]}).status_code == 422)

    # /ligas/{id}
    lg = c.get(A + "/ligas/140").json()
    check("/ligas/140: nombre, país y bandera", lg["nombre"] == "LaLiga" and lg["pais"] == "Spain" and lg["bandera"], lg)
    check("/ligas/140: temporadas capturadas desc", lg["temporadas"] == [2025], lg.get("temporadas"))
    lg2 = c.get(A + "/ligas/2").json()
    check("/ligas/2 (copa): bandera null, logo presente", lg2["bandera"] is None and lg2["logo"], lg2)
    check("/ligas/999999 → 404", c.get(A + "/ligas/999999").status_code == 404)

    # /fixtures?temporada
    ft = c.get(A + "/fixtures?ligaId=140&temporada=2025&limit=200").json()
    check("fixtures?temporada: filtra por temporada de la liga", ft and all(f["temporada"] == 2025 for f in ft), len(ft))
    check("fixtures?temporada sin datos → lista vacía", c.get(A + "/fixtures?ligaId=140&temporada=1999").json() == [])

    # /ligas/{id}/standings
    tb = c.get(A + "/ligas/140/standings").json()
    # 1440 (17/11/2026): grupos que nunca se cruzan son tablas aparte; una liga, no
    from backend.app import grupos_de_pares as _gdp
    _g2 = _gdp([(1, 2), (2, 3), (3, 1), (4, 5), (5, 6), (6, 4)])
    check("1440: dos grupos de 3 que no se cruzan salen como dos grupos",
          len(set(_g2.values())) == 2 and _g2[1] == _g2[2] == _g2[3] != _g2[4], _g2)
    check("1440: con un cruce entre grupos es una sola tabla (sin `grupo`)",
          _gdp([(1, 2), (2, 3), (3, 1), (4, 5), (5, 6), (6, 4), (3, 4)]) == {})
    check("1440: un cruce suelto de 2 equipos no parte la tabla", _gdp([(1, 2), (2, 3), (3, 1), (7, 8)]) == {})
    check("1440: una liga normal no trae `grupo`", all("grupo" not in t for t in tb), tb[:2])
    check("standings: liga COMPLETA (6 con partidos + 2 sin jugar)", len(tb) == 8 and tb[0]["posicion"] == 1 and tb[-1]["posicion"] == 8, [t["nombre"] for t in tb])
    check("standings: orden por puntos desc", all(tb[i]["puntos"] >= tb[i + 1]["puntos"] for i in range(len(tb) - 1)))
    sin_jugar = next((t for t in tb if t["nombre"] == "Demo Sin Plantilla"), None)
    check("standings: equipo sin partidos terminados entra con ceros (los prompts barren la liga entera)",
          sin_jugar is not None and sin_jugar["partidosJugados"] == 0 and sin_jugar["puntos"] == 0, sin_jugar)
    check("standings: Real Madrid arriba de Sevilla", next(t["posicion"] for t in tb if "Madrid" in t["nombre"]) < next(t["posicion"] for t in tb if "Sevilla" in t["nombre"]))
    suma_pj = sum(t["partidosJugados"] for t in tb)
    check("standings: 216 participaciones (108 de liga × 2; 12 son UCL)", suma_pj == 216, suma_pj)
    # FASES (Apertura/Clausura): liga europea sin torneo partido → sin fases
    check("/ligas/140: sin fases (no parte el año)", lg["fases"] == [], lg.get("fases"))
    # liga sintética partida (Apertura/Clausura, como Liga MX/Uruguay): las
    # fases se derivan de league_round y cada torneo corto arranca de cero
    import sqlite3 as _sqlf
    with _sqlf.connect(os.path.join(tmp, "sad.db")) as _sf:
        _sf.execute("INSERT INTO leagues (id, name, country, season) VALUES (7777, 'Liga Partida Demo', 'Mexico', 2025)")
        _sf.executemany("INSERT INTO teams (id, name, country) VALUES (?,?, 'Mexico')", [(7001, "Águilas"), (7002, "Pumas")])
        _sf.executemany(
            """INSERT INTO fixtures (id, date, status_long, status_short, league_id, league_season,
               league_round, home_team_id, away_team_id, goals_home, goals_away, fulltime_home, fulltime_away)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            [(970001, "2025-01-10", "Match Finished", "FT", 7777, 2025, "Apertura - 1", 7001, 7002, 3, 0, 3, 0),
             (970002, "2025-06-10", "Match Finished", "FT", 7777, 2025, "Clausura - 1", 7002, 7001, 2, 1, 2, 1)],
        )
        _sf.commit()
    lgp = c.get(A + "/ligas/7777").json()
    check("/ligas/7777: fases ordenadas por fecha (Apertura antes que Clausura)",
          lgp["fases"] == ["Apertura", "Clausura"], lgp.get("fases"))
    gen = c.get(A + "/ligas/7777/standings").json()
    check("standings general: tabla del año suma ambas fases (2 PJ por equipo)",
          len(gen) == 2 and all(t["partidosJugados"] == 2 and t["puntos"] == 3 for t in gen), gen)
    check("standings general: desempata por diferencia de gol (Águilas +2 sobre Pumas)",
          gen[0]["nombre"] == "Águilas" and gen[0]["posicion"] == 1, [t["nombre"] for t in gen])
    ap = c.get(A + "/ligas/7777/standings?fase=Apertura").json()
    check("standings Apertura: solo su partido, arranca de cero (Águilas 3, Pumas 0)",
          {t["nombre"]: (t["partidosJugados"], t["puntos"]) for t in ap} == {"Águilas": (1, 3), "Pumas": (1, 0)}, ap)
    cl = c.get(A + "/ligas/7777/standings?fase=Clausura").json()
    check("standings Clausura: torneo aparte (Pumas 3, Águilas 0)",
          cl[0]["nombre"] == "Pumas" and cl[0]["puntos"] == 3 and cl[1]["puntos"] == 0, [t["nombre"] for t in cl])
    check("standings fase inexistente → tabla vacía", c.get(A + "/ligas/7777/standings?fase=Repechaje").json() == [])
    # 1532 (Primera de Chile, 29/11/2026): el partido adjudicado por mesa (AWD, 3-0
    # sin tiempo reglamentario) suma en la tabla como en el reglamento
    with _sqlf.connect(os.path.join(tmp, "sad.db")) as _sf:
        _sf.execute("""INSERT INTO fixtures (id, date, status_long, status_short, league_id, league_season,
                       league_round, home_team_id, away_team_id, goals_home, goals_away, fulltime_home, fulltime_away)
                       VALUES (970003, '2025-02-10', 'Technical loss', 'AWD', 7777, 2025, 'Apertura - 2',
                               7002, 7001, 0, 3, NULL, NULL)""")
        _sf.commit()
    awd = {t["nombre"]: (t["partidosJugados"], t["puntos"]) for t in c.get(A + "/ligas/7777/standings").json()}
    check("1532: el 0-3 adjudicado (AWD) cuenta en la tabla (Águilas 3 PJ y 6 pts, Pumas 3 PJ y 3 pts)",
          awd == {"Águilas": (3, 6), "Pumas": (3, 3)}, awd)
    with _sqlf.connect(os.path.join(tmp, "sad.db")) as _sf:
        _sf.execute("DELETE FROM fixtures WHERE id=970003")
        _sf.commit()
    # 1571 (08/12/2026, Napoli–Brujas de la Champions): sin `fase`, la tabla de un
    # torneo internacional de clubes es la de su fase liga, no la mezcla con las
    # clasificatorias (81 equipos, el Brujas 20.º; con la fase liga, 13.º). Las ligas
    # nacionales siguen con la del año (7777 arriba). Libertadores (13) y Sudamericana
    # (11) sintéticas: la demo no las trae.
    with _sqlf.connect(os.path.join(tmp, "sad.db")) as _sf:
        _sf.execute("INSERT INTO leagues (id, name, country, season) VALUES (13, 'CONMEBOL Libertadores', 'World', 2025)")
        _sf.execute("INSERT INTO leagues (id, name, country, season) VALUES (11, 'CONMEBOL Sudamericana', 'World', 2025)")
        _sf.executemany("INSERT INTO teams (id, name, country) VALUES (?,?, 'World')",
                        [(7003, "Previa FC"), (7004, "Repesca FC"), (7005, "Liga FC"), (7006, "Grupo FC")])
        _sf.executemany(
            """INSERT INTO fixtures (id, date, status_long, status_short, league_id, league_season,
               league_round, home_team_id, away_team_id, goals_home, goals_away, fulltime_home, fulltime_away)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            [(970010, "2025-02-10", "Match Finished", "FT", 13, 2025, "2nd Qualifying Round", 7003, 7004, 3, 0, 3, 0),
             (970011, "2025-04-10", "Match Finished", "FT", 13, 2025, "League Stage - 1", 7003, 7005, 0, 1, 0, 1),
             (970012, "2025-04-10", "Match Finished", "FT", 13, 2025, "League Stage - 1", 7004, 7006, 1, 1, 1, 1),
             (970013, "2025-02-10", "Match Finished", "FT", 11, 2025, "1st Round", 7003, 7004, 2, 0, 2, 0),
             (970014, "2025-04-10", "Match Finished", "FT", 11, 2025, "Group A - 1", 7003, 7005, 1, 0, 1, 0),
             (970015, "2025-04-10", "Match Finished", "FT", 11, 2025, "Group B - 1", 7004, 7006, 0, 0, 0, 0)],
        )
        _sf.commit()
    lgi = c.get(A + "/ligas/13?temporada=2025").json()
    check("1571: /ligas/13 dice de qué fase sale su tabla (League Stage)", lgi.get("faseTabla") == "League Stage", lgi)
    check("1571: una liga nacional partida no tiene faseTabla (la del año)", lgp.get("faseTabla") is None, lgp)
    ti = {t["nombre"]: (t["partidosJugados"], t["puntos"]) for t in c.get(A + "/ligas/13/standings?temporada=2025").json()}
    check("1571: sin fase, la Libertadores cuenta solo la fase liga (sin el 3-0 de la previa)",
          ti == {"Liga FC": (1, 3), "Repesca FC": (1, 1), "Grupo FC": (1, 1), "Previa FC": (1, 0)}, ti)
    tq = {t["nombre"]: (t["partidosJugados"], t["puntos"]) for t in
          c.get(A + "/ligas/13/standings?temporada=2025&fase=2nd Qualifying Round").json()}
    check("1571: la previa se sigue pidiendo por su fase", tq == {"Previa FC": (1, 3), "Repesca FC": (1, 0)}, tq)
    from backend.app import fase_tabla_defecto as _ftd, fases_tabla_defecto as _fstd
    check("1571: con varios grupos la tabla sin fase son TODOS los grupos («Fase de grupos»)",
          _fstd(11, 2025) == ["Group A", "Group B"] and _ftd(11, 2025) == "Fase de grupos", (_fstd(11, 2025), _ftd(11, 2025)))
    tg = c.get(A + "/ligas/11/standings?temporada=2025").json()
    check("1571: la Sudamericana sin fase suma los dos grupos, sin la previa (Previa FC 1 PJ y 3 pts del 1-0)",
          {t["nombre"]: (t["partidosJugados"], t["puntos"]) for t in tg}
          == {"Previa FC": (1, 3), "Liga FC": (1, 0), "Repesca FC": (1, 1), "Grupo FC": (1, 1)}, tg)
    from backend import calendario as _cal
    _, _de = _cal.posiciones_y_tabla(13, 2025, 0, "Round of 16")
    check("1571: en los cruces el calendario dice que la posición sale de la fase liga", _de == "League Stage", _de)
    with _sqlf.connect(os.path.join(tmp, "sad.db")) as _sf:
        _sf.execute("DELETE FROM fixtures WHERE id BETWEEN 970010 AND 970015")
        _sf.execute("DELETE FROM leagues WHERE id IN (11, 13)")
        _sf.commit()

    # /constantes-cuota (k_cuota §3.8) — la tabla no la escribe el seed sino el
    # pipeline: se construye aquí para probar la cadena odds → motor → contrato
    check("sin constants_cuota el endpoint no rompe (lista vacía)",
          c.get(A + "/constantes-cuota/529").json() == [])
    from backend.backfill_cuota import construir_constants_cuota

    construir_constants_cuota(tmp)
    cq = c.get(A + "/constantes-cuota/529").json()
    check("constantes-cuota: hay filas y van en orden cronológico",
          len(cq) > 0 and [r["fecha"] for r in cq] == sorted(r["fecha"] for r in cq), len(cq))
    fam1x2 = ("victoria", "empate", "derrota")
    famdc = ("dc1x", "dc12", "dcX2")
    famft = ("favorito", "tapado")
    check("constantes-cuota: 24 acumuladores (1X2 + doble oportunidad + favorito/tapado × total/local/visita)",
          set(cq[0]["k"]) == {f + suf for f in fam1x2 + famdc + famft for suf in ("", "Local", "Visita")}, sorted(cq[0]["k"]))
    con_rol = [r for r in cq if r.get("favorito") is not None]
    check("constantes-cuota: cada fila dice si cerró favorito (true), tapado (false) o sin rol (null)",
          con_rol and all(isinstance(r["favorito"], bool) for r in con_rol)
          and all((r["cuota"]["victoria"] < r["cuota"]["derrota"]) == r["favorito"] for r in con_rol), len(con_rol))
    ok_fav = True
    for prev, r in zip(cq, cq[1:]):
        if r.get("favorito") is True and r.get("nivelRival") is not None:
            if r["resultado"] != 1 and r["k"]["favorito"] != 0:
                ok_fav = False
            if r["resultado"] == 1 and r["k"]["favorito"] <= prev["k"]["favorito"]:
                ok_fav = False
        elif r.get("favorito") is None and r["k"]["favorito"] != prev["k"]["favorito"]:
            ok_fav = False
    check("constantes-cuota: la racha favorito crece si gana siendo favorito, revienta si no, y se salta sin rol", ok_fav)
    check("constantes-cuota: la cuota de los 6 mercados viaja con su fila",
          set(cq[0]["cuota"]) == set(fam1x2 + famdc), sorted(cq[0]["cuota"]))
    con_dc = [r for r in cq if r["cuota"]["dc1x"] is not None]
    check("constantes-cuota: partidos con doble oportunidad capturada", len(con_dc) > 0, len(con_dc))
    check("constantes-cuota: la doble oportunidad paga menos que su 1X2",
          all(r["cuota"]["dc1x"] < r["cuota"]["victoria"] and r["cuota"]["dcX2"] < r["cuota"]["derrota"] for r in con_dc),
          con_dc[:1])
    # regla: 1X vive mientras no pierde, X2 mientras no gana, 12 mientras no empata
    check("constantes-cuota: 1X en 0 exactamente en las derrotas",
          all((r["k"]["dc1x"] == 0) == (r["resultado"] == -1) for r in con_dc), [(r["resultado"], r["k"]["dc1x"]) for r in con_dc])
    check("constantes-cuota: X2 en 0 exactamente en las victorias",
          all((r["k"]["dcX2"] == 0) == (r["resultado"] == 1) for r in con_dc), [(r["resultado"], r["k"]["dcX2"]) for r in con_dc])
    check("constantes-cuota: 12 en 0 exactamente en los empates",
          all((r["k"]["dc12"] == 0) == (r["resultado"] == 0) for r in con_dc), [(r["resultado"], r["k"]["dc12"]) for r in con_dc])
    check("constantes-cuota: la racha 1X nunca es menor que la de victorias (evento contenido)",
          all(r["k"]["dc1x"] > 0 or r["k"]["victoria"] == 0 for r in con_dc))
    check("constantes-cuota: equipo sin partidos → lista vacía", c.get(A + "/constantes-cuota/999999").json() == [])

    # /cuotas — mapeo API-Football → contrato y media entre bookmakers
    q = c.get(A + f"/cuotas/{vivo['id']}").json()
    mercados = {r["mercado"] for r in q}
    check("cuotas: 5 mercados mapeados", mercados == {"1x2", "dc", "ou", "ah", "btts"}, mercados)
    check("cuotas: 12 selecciones (3+3+2+2+2)", len(q) == 12, len(q))
    check("cuotas plausibles (1.0–20)", all(1.0 < r["cuota"] < 20 for r in q))
    sin = c.get(A + "/cuotas/900001").json()
    check("fixture sin odds → lista vacía", sin == [], sin)
    # incidencia 363: actualizadoEn es la última captura del historial, no la hora del pedido
    _cap = dbmod.query("sad", "SELECT MAX(captured_at) AS t FROM odds_history WHERE fixture_id=?", (vivo["id"],))[0]["t"]
    check("cuotas: actualizadoEn = última captura (no la hora del pedido)",
          bool(_cap) and {r["actualizadoEn"] for r in q} == {appmod.iso(_cap)}, ({r["actualizadoEn"] for r in q}, _cap))

    # /fixtures/{id}/live — en vivo real (fase 3): marcador, minuto y odds_live
    lv = c.get(A + f"/fixtures/{vivo['id']}/live").json()
    check("live: estado en_vivo + minuto 67", lv["estado"] == "en_vivo" and lv["minuto"] == 67, lv)
    check("live: marcador presente", lv["golesLocal"] is not None and lv["golesVisitante"] is not None, lv)
    check("live: cuotas de la última captura (1X2 + O/U del catálogo live)",
          len(lv["cuotas"]) == 5 and {(q2["mercado"], q2["seleccion"]) for q2 in lv["cuotas"]}
          == {("1x2", "1"), ("1x2", "X"), ("1x2", "2"), ("ou", "O"), ("ou", "U")}, lv["cuotas"])
    check("live: la suspendida viene marcada", any(q2["suspendida"] for q2 in lv["cuotas"]), lv["cuotas"])
    check("live: serie con minutos asc y sin suspendidas",
          len(lv["serie"]) > 6 and all(not any(p["minuto"] == 67 and p["seleccion"] == "2" for p in lv["serie"]) for _ in [0])
          and [p["minuto"] for p in lv["serie"]] == sorted(p["minuto"] for p in lv["serie"]), len(lv["serie"]))
    check("live: actualizadoEn presente", bool(lv["actualizadoEn"]), lv["actualizadoEn"])
    check("live: coberturaLive con_datos + cuándo se consultó la liga",
          lv["coberturaLive"] == "con_datos" and bool(lv["coberturaConsultadaEn"]),
          (lv["coberturaLive"], lv["coberturaConsultadaEn"]))
    # VIP "sí o sí": el POST escribe .vip_fixtures.json (no las .db) y /live lo refleja
    check("live: sin marca, vip=false", lv["vip"] is False, lv["vip"])
    rv = c.post(A + f"/fixtures/{vivo['id']}/vip", json={"activo": True}).json()
    check("POST vip activa la marca", rv == {"fixtureId": vivo["id"], "vip": True}, rv)
    check("live: con marca, vip=true",
          c.get(A + f"/fixtures/{vivo['id']}/live").json()["vip"] is True)
    rv = c.post(A + f"/fixtures/{vivo['id']}/vip", json={"activo": False}).json()
    check("POST vip desactiva la marca",
          rv["vip"] is False and c.get(A + f"/fixtures/{vivo['id']}/live").json()["vip"] is False, rv)
    check("POST vip de fixture inexistente → 404",
          c.post(A + "/fixtures/999999999/vip", json={"activo": True}).status_code == 404)
    # refresco forzado de liga (el ⟳ de Partidos): escribe el pedido para el ciclo
    rr = c.post(A + f"/ligas/{vivo['ligaId']}/refrescar").json()
    check("POST refrescar liga → pedido anotado", rr["ligaId"] == vivo["ligaId"] and rr["pedido"], rr)
    # el conteo evita el ✓ mentiroso: con 0 la app dice "nada que refrescar".
    # Aquí sale 0 porque los fixtures del seed tienen fecha fija (jul-2026) y
    # caen fuera de la ventana ±12 h del forzado; la ventana en sí la prueba
    # test_en_vivo con fechas relativas al reloj.
    check("POST refrescar liga informa cuántos partidos va a tocar (entero >= 0)",
          isinstance(rr["fixtures"], int) and rr["fixtures"] >= 0, rr)
    # LA COSTURA: el POST escribe en BASE_DIR y el ciclo lee una ruta RELATIVA
    # (corre con cwd=BASE_DIR). Si los nombres se separan, el click se pierde
    # sin que nada falle — el bug más difícil de ver de todo el flujo.
    from backend.ingesta.en_vivo import REFRESCO_PATH as _RP
    check("el nombre del archivo del POST es el que lee el ciclo en vivo",
          _RP == ".refresco_ligas.json", _RP)
    import json as _json

    import backend.db as _db
    with open(os.path.join(_db.BASE_DIR, ".refresco_ligas.json"), encoding="utf-8") as _f:
        check("el pedido queda en .refresco_ligas.json (lo consume el ciclo en vivo)",
              str(vivo["ligaId"]) in _json.load(_f))
    check("POST refrescar liga inexistente → 404",
          c.post(A + "/ligas/999999/refrescar").status_code == 404)
    check("live: eventos mapeados (gol/amarilla/roja; subst y penal fallado fuera)",
          [(e["tipo"], e["minuto"]) for e in lv["eventos"]]
          == [("amarilla", 12), ("gol", 34), ("gol", 51), ("roja", 60)], lv["eventos"])
    check("live: eventos con jugador y equipo", all(e["jugador"] and e["equipoId"] for e in lv["eventos"]))
    fin = next(f for f in fx if f["estado"] == "finalizado")
    lv0 = c.get(A + f"/fixtures/{fin['id']}/live").json()
    check("live de fixture sin odds_live → cuotas y serie vacías",
          lv0["cuotas"] == [] and lv0["serie"] == [], lv0)
    # el porqué de las cuotas vacías: la pantalla decía "sin cobertura en esta
    # liga" siempre, y en el caso de "no le tocó turno" eso era mentira
    ch = next(f for f in fx if f["ligaId"] == 2)
    lvc = c.get(A + f"/fixtures/{ch['id']}/live").json()
    check("live: feed con partidos ajenos → coberturaLive feed_ajeno (no 'sin cobertura')",
          lvc["coberturaLive"] == "feed_ajeno" and bool(lvc["coberturaConsultadaEn"]),
          (lvc["coberturaLive"], lvc["coberturaConsultadaEn"]))
    check("live de fixture inexistente → 404", c.get(A + "/fixtures/999999/live").status_code == 404)
    # descuento del 1T / descanso: elapsed=45 repetido, un retroceso a 44 y
    # nulls (seed) deben salir como minutos EFECTIVOS 45.x monótonos
    mins_1 = [p["minuto"] for p in lv["serie"] if p["mercado"] == "1x2" and p["seleccion"] == "1"]
    check("live: descuento repartido en fracciones 45.x (sin pila vertical)",
          any(45 <= mv < 46 for mv in mins_1) and sum(1 for mv in mins_1 if 45 <= mv < 46) == 5, mins_1[:8])
    check("live: la X siempre avanza (sin nulls, retrocesos ni lazos)",
          all(m is not None for m in mins_1)
          and all(mins_1[i] < mins_1[i + 1] for i in range(len(mins_1) - 1)), mins_1[:8])

    # /cuotas/{id}/casas — comparador: cuota de cada casa, la mejor marcada
    cc = c.get(A + f"/cuotas/{vivo['id']}/casas").json()
    check("casas: 36 filas (12 selecciones × 3 casas)", len(cc) == 36, len(cc))
    check("casas: claves del contrato", cc and all(
        k in cc[0] for k in ("fixtureId", "mercado", "seleccion", "casaId", "casa", "cuota", "mejor")), cc[:1])
    unos = [r for r in cc if r["mercado"] == "1x2" and r["seleccion"] == "1"]
    check("casas: 3 casas por selección, orden cuota desc",
          len(unos) == 3 and unos[0]["cuota"] >= unos[1]["cuota"] >= unos[2]["cuota"], unos)
    check("casas: mejor = la cuota más alta", unos[0]["mejor"] and all(
        r["mejor"] == (r["cuota"] >= unos[0]["cuota"] - 1e-9) for r in unos), unos)
    check("casas de fixture sin odds → lista vacía", c.get(A + "/cuotas/900001/casas").json() == [])

    # /cuotas/{id}/historial — snapshots prepartido (fase 1 tiempo real)
    h = c.get(A + f"/cuotas/{vivo['id']}/historial").json()
    check("historial: 36 puntos (12 selecciones × 3 capturas)", len(h) == 36, len(h))
    check("historial: claves del contrato", h and all(
        k in h[0] for k in ("fixtureId", "mercado", "seleccion", "cuota", "casas", "capturadoEn")), h[:1])
    capturas = [r["capturadoEn"] for r in h]
    check("historial: asc por captura", capturas == sorted(capturas))
    serie_1 = [r["cuota"] for r in h if r["mercado"] == "1x2" and r["seleccion"] == "1"]
    q_1 = next(r["cuota"] for r in q if r["mercado"] == "1x2" and r["seleccion"] == "1")
    check("historial: 3 capturas por selección", len(serie_1) == 3, serie_1)
    check("historial: última captura ≈ cuota base de /cuotas", abs(serie_1[-1] - q_1) < 0.35, (serie_1[-1], q_1))
    hsin = c.get(A + "/cuotas/900001/historial").json()
    check("historial de fixture sin odds → lista vacía", hsin == [], hsin)

    # historial por casa de referencia
    fu = c.get(A + f"/cuotas/{vivo['id']}/historial/fuentes").json()
    check("fuentes del historial: las 3 casas del seed", fu == ["1xBet", "Bet365", "Pinnacle"], fu)
    hb = c.get(A + f"/cuotas/{vivo['id']}/historial?casa=bet365").json()
    check("historial?casa= (case-insensitive): 36 puntos propios", len(hb) == 36, len(hb))
    check("historial por casa distinto de la media",
          [r["cuota"] for r in hb] != [r["cuota"] for r in h])
    check("fuentes de fixture sin historial → []", c.get(A + "/cuotas/900001/historial/fuentes").json() == [])

    # mercados de 1er tiempo (trampas del seed, cuota 9.99): si cuota_key los
    # dejara pasar, la serie alternaría partido/medio tiempo (zigzag)
    check("1er tiempo fuera de /cuotas", all(r["cuota"] != 9.99 for r in q))
    check("1er tiempo fuera de /casas", all(r["cuota"] != 9.99 for r in cc))
    check("1er tiempo fuera del historial (media y por casa)",
          all(r["cuota"] != 9.99 for r in h + hb))
    check("1er tiempo fuera del live (cuotas y serie)",
          all(p["cuota"] != 9.99 for p in lv["cuotas"] + lv["serie"]))

    # CASAS DUPLICADAS (el zigzag real del 14/07): el upsert viejo acumulaba
    # filas de la misma casa (ids nulos / variantes '1X' vs 'Home/Draw')
    import sqlite3 as _sql
    with _sql.connect(os.path.join(tmp, "sad.db")) as _sd:
        # fila fantasma: 1xBet duplicada con otra cuota para la misma selección
        _sd.execute(
            "INSERT INTO odds (fixture_id, league_id, bookmaker_id, bookmaker_name, "
            "bet_id, bet_name, value, odd) VALUES (?, 140, 8, '1xBet', NULL, 'Match Winner', '1', 9.5)",
            (vivo["id"],))
        _sd.commit()
    cc_dup = c.get(A + f"/cuotas/{vivo['id']}/casas").json()
    unos_dup = [r for r in cc_dup if r["mercado"] == "1x2" and r["seleccion"] == "1"]
    check("casas: la casa duplicada sale UNA sola vez (última fila gana)",
          len(unos_dup) == 3 and sum(1 for r in unos_dup if r["casa"].lower() == "1xbet") == 1
          and next(r["cuota"] for r in unos_dup if r["casa"].lower() == "1xbet") == 9.5,
          unos_dup)
    # limpiar_odds_duplicadas purga la fila vieja del volumen (queda la nueva)
    from backend.ingesta.extractor import guardar_odds, limpiar_odds_duplicadas
    with _sql.connect(os.path.join(tmp, "sad.db")) as _sd:
        antes = _sd.execute("SELECT COUNT(*) FROM odds WHERE fixture_id=?", (vivo["id"],)).fetchone()[0]
        borradas = limpiar_odds_duplicadas(_sd)
        despues = _sd.execute("SELECT COUNT(*) FROM odds WHERE fixture_id=?", (vivo["id"],)).fetchone()[0]
    check("limpiar_odds_duplicadas: purga la gemela y conserva la reciente",
          borradas >= 1 and despues == antes - 1, (antes, borradas, despues))
    # guardar_odds ya no acumula: ids nulos + variante del valor → misma fila
    with _sql.connect(os.path.join(tmp, "sad.db")) as _sd:
        item_a = {"league": {"id": 140}, "bookmakers": [{"id": None, "name": "1xBet", "bets": [
            {"id": None, "name": "Double Chance", "values": [{"value": "Home/Draw", "odd": "1.40"}]}]}]}
        item_b = {"league": {"id": 140}, "bookmakers": [{"id": None, "name": "1xBet", "bets": [
            {"id": None, "name": "Double Chance", "values": [{"value": "1X", "odd": "1.55"}]}]}]}
        guardar_odds(_sd, 900777, [item_a])
        guardar_odds(_sd, 900777, [item_b])
        filas_dc = _sd.execute(
            "SELECT value, odd FROM odds WHERE fixture_id=900777").fetchall()
        _sd.execute("DELETE FROM odds WHERE fixture_id=900777")
        _sd.execute("DELETE FROM odds_history WHERE fixture_id=900777")
        _sd.commit()
    check("guardar_odds: ids nulos + variante '1X' NO acumulan filas (1 fila, cuota nueva)",
          len(filas_dc) == 1 and filas_dc[0][0] == "Home/Draw" and filas_dc[0][1] == 1.55,
          filas_dc)

    # análisis EFE (capa backend/analisis/, modo demo: sin API ni créditos)
    os.environ["SAD_EFE_DEMO"] = "1"
    from backend.analisis import db as efedb
    if os.path.exists(efedb.ruta()):
        os.remove(efedb.ruta())  # corrida limpia: sin restos de tests previos
    gen = c.post(A + "/analisis/efe", json={"fixtureId": vivo["id"]}).json()
    check("efe: POST responde estado listo (demo síncrono)", gen["estado"] == "listo", gen.get("estado"))
    ae = gen["registro"]
    check("efe: registro con claves del contrato",
          all(k in ae for k in ("tipo", "fixtureId", "estado", "versionEfe", "creadoEn", "resultado")), ae.keys())
    check("efe: tipo/estado/versión", ae["tipo"] == "efe" and ae["estado"] == "preliminar"
          and ae["versionEfe"] == "1.5", ae)
    # ── DTP (fase B): cadena rodante por equipo foco ──────────────────────
    # en modo demo el análisis es síncrono, así que la respuesta ya viene lista
    dtp = c.post(A + "/analisis/dtp", json={"fixtureId": vivo["id"], "equipoFoco": vivo["local"]["id"]}).json()
    check("dtp: se genera y queda listo", dtp["estado"] == "listo", dtp.get("estado"))
    esl = (dtp.get("registro") or {}).get("resultado") or {}
    check("dtp: el registro ES el eslabón de la cadena",
          esl.get("equipoFoco") and esl.get("partidoN"), esl)
    check("dtp: apertura con duelos por carril (M2)",
          len(esl.get("apertura", {}).get("m2", {}).get("duelos_carril", [])) > 0, esl.get("apertura"))
    check("dtp: apertura con plan por tramos (M3)",
          len(esl.get("apertura", {}).get("m3_fases", [])) == 3, esl.get("apertura", {}).get("m3_fases"))
    check("dtp: cierre con autopsia de goles (M4)",
          len(esl.get("cierre", {}).get("m4_goles", [])) > 0, esl.get("cierre"))
    est = c.get(A + f"/analisis/dtp/estado/{vivo['id']}", params={"equipoFoco": vivo["local"]["id"]}).json()
    check("dtp: el sondeo lo encuentra", est["estado"] == "listo", est)
    cad = c.get(A + f"/equipos/{vivo['local']['id']}/cadena").json()
    check("cadena: el partido aparece en la película del equipo",
          any(e["partidoN"] == esl["partidoN"] for e in cad), cad)
    check("cadena: cada eslabón trae veredicto y lección",
          all("veredicto" in (e.get("registro") or {"veredicto": ""}) for e in cad), cad)
    check("cadena de equipo inexistente → 404",
          c.get(A + "/equipos/999999/cadena").status_code == 404)
    fuera = c.post(A + "/analisis/dtp", json={"fixtureId": vivo["id"], "equipoFoco": 999999})
    check("dtp: equipo que no juega el partido → 404", fuera.status_code == 404, fuera.status_code)

    r_efe = ae["resultado"]
    check("efe: comparativo con ambos equipos y clasificación",
          r_efe["equipos"]["a"]["clasificacion"] in ("FORMADO", "EN_FORMACION", "SIN_FORMACION")
          and r_efe["equipos"]["b"]["porcentaje"] > 0, r_efe["equipos"]["b"]["clasificacion"])
    check("efe: matchup y alertas presentes",
          r_efe["matchup_h"]["diagnostico"] in ("FAVORABLE", "NEUTRO", "DESFAVORABLE")
          and isinstance(r_efe["alertas"], list))
    ae2 = c.post(A + "/analisis/efe", json={"fixtureId": vivo["id"]}).json()
    check("efe repetido → el mismo (caché, 0 créditos)",
          ae2["estado"] == "listo" and ae2["registro"]["creadoEn"] == ae["creadoEn"])
    est = c.get(A + f"/analisis/efe/estado/{vivo['id']}").json()
    check("efe/estado con análisis → listo con registro",
          est["estado"] == "listo" and est["registro"]["creadoEn"] == ae["creadoEn"], est.get("estado"))
    check("efe/estado sin trabajo ni análisis → nada",
          c.get(A + "/analisis/efe/estado/900001").json()["estado"] == "nada")
    ap = c.get(A + f"/analisis/partido/{vivo['id']}").json()
    check("analisis/partido lista el efe", len(ap) == 1 and ap[0]["tipo"] == "efe", len(ap))
    check("analisis/partido sin análisis → []",
          c.get(A + "/analisis/partido/900001").json() == [])
    # normalizador: el JSON del modelo (por instrucción) se ajusta al contrato
    from backend.analisis.cliente import _extraer_json
    from backend.analisis.esquemas import EFE_COMPARATIVO, ajustar
    aj = ajustar({"partido": {"equipo_a": "X", "torneo": None},
                  "alertas": [{"codigo": "T.54", "equipo": None}]}, EFE_COMPARATIVO)
    check("ajustar: rellena huecos y corrige nulls al contrato",
          aj["partido"]["equipo_a"] == "X" and aj["partido"]["torneo"] == ""
          and aj["equipos"]["a"]["bloques"]["A"]["score"] == 0.0
          and aj["alertas"][0]["tipo"] == "estructural" and aj["lectura_sad"]["paradoja"] == "")
    check("extraer JSON tolera envoltorios markdown",
          _extraer_json('```json\n{"a": 1}\n```') == {"a": 1})
    # el modelo a veces emite cifras como texto: "3.5"/"75%" NO deben volverse 0
    aj2 = ajustar({"equipos": {"a": {"total": "21,25", "porcentaje": "79%",
                                     "bloques": {"A": {"score": "3.5"}}}}}, EFE_COMPARATIVO)
    check("ajustar: strings numéricos se convierten, no se anulan",
          aj2["equipos"]["a"]["total"] == 21.25 and aj2["equipos"]["a"]["porcentaje"] == 79.0
          and aj2["equipos"]["a"]["bloques"]["A"]["score"] == 3.5,
          aj2["equipos"]["a"]["total"])
    # análisis vacíos (ambos equipos en 0) se detectan y no valen como caché
    from backend.analisis.esquemas import analisis_vacio
    vacio = ajustar({}, EFE_COMPARATIVO)
    check("analisis_vacio detecta el comparativo en ceros",
          analisis_vacio(vacio) and not analisis_vacio(ae["resultado"]))
    # autocuración: un vacío guardado (bug antiguo) se purga y deja regenerar
    efedb.guardar_analisis("efe", 900002, "X", "Y", "2026-01-01", "preliminar", vacio, "1.5")
    check("análisis vacío guardado → purgado al leer (regenerable)",
          efedb.analisis_existente("efe", 900002, "preliminar") is None)
    # ...también por la ruta del dashboard (/analisis/partido), que es otra función
    efedb.guardar_analisis("efe", 900003, "X", "Y", "2026-01-01", "preliminar", vacio, "1.5")
    check("análisis vacío → /analisis/partido lo purga y devuelve []",
          c.get(A + "/analisis/partido/900003").json() == [])
    # REGLA DE 90': la matemática usa fulltime_* (un AET con 2-2 en los 90 y
    # 3-2 tras prórroga cuenta como EMPATE), y el filtro incluye AET/PEN
    import sqlite3 as _sql
    import tempfile as _tmp
    from backend.ingesta import pipeline as _pipe
    _f90 = os.path.join(_tmp.mkdtemp(), "sad90.db")
    with _sql.connect(_f90) as _c90:
        _c90.execute("""CREATE TABLE fixtures (id INTEGER PRIMARY KEY, date DATETIME,
            home_team_id INTEGER, away_team_id INTEGER, goals_home INTEGER, goals_away INTEGER,
            fulltime_home INTEGER, fulltime_away INTEGER, status_short TEXT, status_long TEXT,
            league_id INTEGER, league_season INTEGER)""")
        _c90.executemany(
            "INSERT INTO fixtures VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            [(1, "2026-07-01", 10, 20, 3, 2, 2, 2, "AET", "Match Finished After Extra Time", 1, 2026),
             (2, "2026-07-02", 10, 20, 1, 0, 1, 0, "FT", "Match Finished", 1, 2026)])
        _c90.commit()
    _fx90 = _pipe.leer_fixtures(_f90)
    check("K de 90': el AET entra al motor con su marcador de los 90 (2-2)",
          len(_fx90) == 2 and (_fx90[0][4], _fx90[0][5]) == (2, 2)
          and (_fx90[1][4], _fx90[1][5]) == (1, 0),
          [(f[4], f[5]) for f in _fx90])
    # incidencias 19 y 74: el mismo partido con dos ids (Trujillanos 2-4 Rayo Zuliano, 16/09) se cuenta una vez
    _fxd = [(1638767, "2026-09-16 20:00:00", 2815, 16847, 2, 4), (1638871, "2026-09-16 23:00:00", 2815, 16847, 2, 4),
            (1638900, "2026-09-16 20:00:00", 2815, 16847, 1, 0), (1639000, "2026-09-23 20:00:00", 2815, 16847, 2, 4)]
    _vivos, _dups = _pipe.sin_duplicados(_fxd)
    check("pipeline: el mismo partido (local, visitante, día y marcador) con dos ids entra UNA vez; otro marcador u otro día no",
          [f[0] for f in _vivos] == [1638767, 1638900, 1639000] and _dups == [(1638871, 1638767)], (_vivos, _dups))
    # datos locales: tabla/resultados/próximos salen de sad.db (costo cero,
    # sin búsqueda web) y entran al análisis como datos_cacheados
    from backend.analisis import motor as efemotor
    loc = efemotor._datos_locales(efemotor._fixture(vivo["id"]))
    check("datos locales desde sad.db: resultados y tabla sin búsqueda web",
          loc["equipo_a"]["resultados"] != "" and loc["equipo_a"]["tabla"] != ""
          and loc["equipo_b"]["resultados"] != "",
          {k: v[:40] for k, v in loc["equipo_a"].items()})
    # la despensa: el esquema del EFE exige el bloque investigacion (mismos
    # tipos que la tabla con TTL) y lo depositado vuelve como dato fresco
    from backend.analisis.esquemas import DESPENSA_EQUIPO
    check("despensa: esquema en sintonía con TIPOS de la db",
          tuple(DESPENSA_EQUIPO["properties"]) == efedb.TIPOS
          and "investigacion" in EFE_COMPARATIVO["properties"])
    efedb.guardar_investigacion("Equipo Despensa", "dt", "DT X, asumió 2024-05, 18 partidos")
    frescos_t, faltan_t = efedb.investigacion_de("Equipo Despensa")
    check("despensa: lo depositado vuelve fresco y ya no se re-busca",
          frescos_t.get("dt") == "DT X, asumió 2024-05, 18 partidos"
          and "dt" not in faltan_t and "tabla" in faltan_t)
    # regenerar (botón): forzar descarta el guardado y emite uno nuevo
    gen3 = c.post(A + "/analisis/efe", json={"fixtureId": vivo["id"], "forzar": True}).json()
    check("efe con forzar → regenera y responde listo",
          gen3["estado"] == "listo" and gen3["registro"]["fixtureId"] == vivo["id"],
          gen3.get("estado"))
    check("tras forzar sigue habiendo UN solo análisis del fixture",
          len(c.get(A + f"/analisis/partido/{vivo['id']}").json()) == 1)
    # timeline comparativo (modo futbol-timeline): mismo patrón asíncrono
    gtl = c.post(A + "/analisis/timeline", json={"fixtureId": vivo["id"]}).json()
    check("timeline: POST responde listo (demo) con tipo timeline",
          gtl["estado"] == "listo" and gtl["registro"]["tipo"] == "timeline",
          gtl.get("estado"))
    rtl = gtl["registro"]["resultado"]
    check("timeline: contrato (2 equipos, eventos en orden, agrupación)",
          len(rtl["equipos"]) == 2 and len(rtl["eventos"]) >= 3
          and rtl["agrupacion"] in ("mes", "trimestre")
          and [e["fecha"] for e in rtl["eventos"]] == sorted(e["fecha"] for e in rtl["eventos"]))
    check("timeline/estado → listo con registro",
          c.get(A + f"/analisis/timeline/estado/{vivo['id']}").json()["estado"] == "listo")
    check("analisis/partido lista efe + timeline",
          sorted(x["tipo"] for x in c.get(A + f"/analisis/partido/{vivo['id']}").json())
          == ["efe", "timeline"])
    check("timeline con forzar → regenera y responde listo",
          c.post(A + "/analisis/timeline", json={"fixtureId": vivo["id"], "forzar": True}).json()["estado"] == "listo")
    from backend.analisis.esquemas import TIMELINE, timeline_vacio
    check("timeline_vacio detecta un timeline sin eventos",
          timeline_vacio(ajustar({}, TIMELINE)) and not timeline_vacio(rtl))
    check("efe de fixture inexistente → 404",
          c.post(A + "/analisis/efe", json={"fixtureId": 999999}).status_code == 404)
    # preflight: el chequeo previo del costo es una LECTURA (no gasta nada)
    pf = c.get(A + f"/analisis/efe/preflight/{vivo['id']}").json()
    check("preflight: contrato completo",
          {"fixtureId", "nivel", "faltantes", "dudosos", "busquedasPrevistas", "bloqueado",
           "umbralFrio", "costo", "yaExiste", "demo", "equipos", "recomendaciones"} <= set(pf),
          sorted(pf))
    check("preflight: en demo dice que no se gasta y no inventa un semáforo",
          pf["demo"] is True and pf["costo"]["max"] == 0.0 and pf["nivel"] == "caliente", pf)
    check("preflight: ve el análisis ya emitido (verlo cuesta 0)", pf["yaExiste"] is True, pf)
    check("preflight de fixture inexistente → 404",
          c.get(A + "/analisis/efe/preflight/999999").status_code == 404)
    del os.environ["SAD_EFE_DEMO"]
    pf2 = c.get(A + f"/analisis/efe/preflight/{vivo['id']}").json()
    check("preflight fuera de demo: un origen por cada tipo del protocolo",
          all(len(e["datos"]) == len(efedb.TIPOS) for e in pf2["equipos"])
          and all(d["origen"] in ("despensa", "anejo", "local", "api", "falta")
                  for e in pf2["equipos"] for d in e["datos"]), pf2["equipos"][:1])
    check("preflight: las búsquedas previstas son 3 + 2 × faltantes (0 si no falta nada)",
          pf2["busquedasPrevistas"] == (min(3 + 2 * pf2["faltantes"], 18) if pf2["faltantes"] else 0),
          (pf2["faltantes"], pf2["busquedasPrevistas"]))
    check("preflight: siempre dice qué hacer, aunque no falte nada",
          len(pf2["recomendaciones"]) > 0, pf2["recomendaciones"])

    # candado de análisis FRÍO: sin despensa suficiente se bloquea ANTES de
    # gastar (la llamada a la API jamás debe ejecutarse)
    import backend.analisis.motor as efemotor2
    os.environ["SAD_EFE_MAX_FALTANTES"] = "0"
    _hay_clave = efemotor2.cliente.hay_clave
    _analizar = efemotor2.cliente.analizar
    efemotor2.cliente.hay_clave = lambda: True
    efemotor2.cliente.analizar = lambda *a, **k: (_ for _ in ()).throw(AssertionError("no debió llamar a la API"))
    try:
        fin_frio = next(f for f in fx if f["estado"] == "finalizado" and f["id"] != vivo["id"])
        try:
            efemotor2.generar_efe(fin_frio["id"])
            check("candado frío: bloquea el análisis caro", False, "no lanzó")
        except RuntimeError as e:
            check("candado frío: bloquea antes de gastar y guía a la despensa",
                  "FRÍO" in str(e) and "despensa" in str(e), str(e)[:100])
    finally:
        efemotor2.cliente.hay_clave = _hay_clave
        efemotor2.cliente.analizar = _analizar
        os.environ.pop("SAD_EFE_MAX_FALTANTES", None)

    if not os.environ.get("ANTHROPIC_API_KEY"):
        # sin demo y sin clave: 503 honesto (fixture distinto para no chocar con la caché)
        fin_efe = next(f for f in fx if f["estado"] == "finalizado")
        check("efe sin ANTHROPIC_API_KEY → 503",
              c.post(A + "/analisis/efe", json={"fixtureId": fin_efe["id"]}).status_code == 503)
    # preflight CORS del POST: con solo GET el navegador bloqueaba /analisis/efe
    pre = c.options(A + "/analisis/efe", headers={
        "Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST",
    })
    check("CORS: preflight de POST /analisis/efe permitido",
          pre.status_code == 200 and "POST" in pre.headers.get("access-control-allow-methods", ""),
          (pre.status_code, pre.headers.get("access-control-allow-methods")))

    # cuotas prepartido guardadas en partidos PASADOS
    pasados = [f for f in fx if f["estado"] == "finalizado"]
    con_odds = [f for f in pasados if c.get(A + f"/cuotas/{f['id']}").json()]
    check("hay pasados con cuotas capturadas (≥8)", len(con_odds) >= 8, len(con_odds))

    # /equipos?buscar= — búsqueda inteligente
    b1 = c.get(A + "/equipos?buscar=bet").json()
    check("buscar 'bet' → Real Betis primero", b1 and "Betis" in b1[0]["nombre"], b1[:1])
    check("buscar: DTO incluye logo (nullable)", "logo" in b1[0], b1[:1])
    b2 = c.get(A + "/equipos?buscar=atletico").json()
    check("buscar sin tilde 'atletico' → Atlético", b2 and "Atlético" in b2[0]["nombre"], b2[:1])
    check("buscar corto (1 char) → 422", c.get(A + "/equipos?buscar=a").status_code == 422)
    check("buscar demasiado largo (>60) → 422", c.get(A + "/equipos?buscar=" + "a" * 61).status_code == 422)

    # /fixtures?equipoId=
    fxb = c.get(A + f"/fixtures?equipoId={betis}&limit=200").json()
    ok_eq = all(f["local"]["id"] == betis or f["visitante"]["id"] == betis for f in fxb)
    check("fixtures?equipoId: todos incluyen al equipo (43: 40+vivo+2 futuros)", ok_eq and len(fxb) == 43, len(fxb))

    # /fixtures?equipoId&rivalId — enfrentamientos directos (H2H)
    rival = next(f["visitante"]["id"] if f["local"]["id"] == betis else f["local"]["id"] for f in fxb if f["estado"] == "finalizado")
    h2h = c.get(A + f"/fixtures?equipoId={betis}&rivalId={rival}&limit=200").json()
    ok_h2h = h2h and all({f["local"]["id"], f["visitante"]["id"]} == {betis, rival} for f in h2h)
    check("fixtures?rivalId: todas las filas son entre ambos equipos", ok_h2h, len(h2h))
    h2h_inv = c.get(A + f"/fixtures?equipoId={rival}&rivalId={betis}&limit=200").json()
    check("fixtures?rivalId: simétrico al invertir equipoId↔rivalId", [f["id"] for f in h2h] == [f["id"] for f in h2h_inv])
    h2h_fin = c.get(A + f"/fixtures?equipoId={betis}&rivalId={rival}&estado=finalizado&limit=200").json()
    check("fixtures?rivalId+finalizado: solo finalizados", h2h_fin and all(f["estado"] == "finalizado" for f in h2h_fin), len(h2h_fin))
    check("fixtures?rivalId sin equipoId → 422", c.get(A + f"/fixtures?rivalId={rival}").status_code == 422)

    # constantes: flag de torneo internacional presente y con casos True
    intl = [r for r in ct if r.get("esInternacional")]
    check("constantes traen ligaId/esInternacional (hay UCL)", "ligaId" in c0 and len(intl) >= 3, len(intl))

    # auth bearer opcional (SAD_API_TOKEN)
    appmod.API_TOKEN = "token-de-prueba"
    check("auth: sin token → 401", c.get(A + "/fixtures?limit=1").status_code == 401)
    check("auth: token incorrecto → 401", c.get(A + "/fixtures?limit=1", headers={"Authorization": "Bearer malo"}).status_code == 401)
    ok_auth = c.get(A + "/fixtures?limit=1", headers={"Authorization": "Bearer token-de-prueba"})
    check("auth: token correcto → 200", ok_auth.status_code == 200 and ok_auth.json())
    check("auth: /health queda libre", c.get(A + "/health").status_code == 200)

    # token ACOTADO de Cowork (SAD_TOKEN_COWORK): lista de permitidos
    appmod.TOKEN_COWORK = "token-cowork"
    cw = {"Authorization": "Bearer token-cowork"}
    fx = dbmod.query_one("sad", "SELECT id FROM fixtures ORDER BY date DESC LIMIT 1")["id"]

    check("cowork: puede leer la agenda",
          c.get(A + "/analisis/cowork/agenda", headers=cw).status_code == 200)
    check("cowork: puede depositar el parte (422 del cuerpo, NO 403)",
          c.post(A + "/analisis/cowork", json={"equipos": {}}, headers=cw).status_code == 422)
    check("cowork: puede mandar el once",
          c.post(A + f"/analisis/cowork/{fx}/xi", json={"desdeFicha": True}, headers=cw).status_code != 403)
    check("cowork: puede cerrar el veredicto",
          c.post(A + f"/analisis/cowork/{fx}/veredicto",
                 json={"seleccion": "ciega", "modoEvaluacion": "PRE",
                       "porLado": {"a": {"veredicto": "acierto"}}}, headers=cw).status_code != 403)
    # APERTURA DELIBERADA: cerrar bloques F desde alineaciones ya ingestadas no
    # gasta tokens ni cuota, es idempotente, y es lo que el batch tiene que
    # poder disparar solo cuando salen los onces.
    check("cowork: puede disparar el cierre automático del once",
          c.post(A + "/analisis/cowork/xi/auto", headers=cw).status_code == 200)
    _fch = c.get(A + f"/analisis/cowork/{fx}/fichas", headers=cw)
    check("cowork: lee las fichas que disparan (DEUDA 51), antes del parte, con principios, índice y condiciones "
          "(sin veredicto-sad antes del final)",
          _fch.status_code == 200 and [s["skill"] for s in _fch.json()["skills"]]
          == ["teorema-del-echado", "diagnostico-tactico", "efe-clasificador", "sad-analysis"]
          and all(s["principios"] and isinstance(s.get("aMedioSaber"), list) for s in _fch.json()["skills"])
          and isinstance(_fch.json()["condiciones"], dict), _fch.text[:300])
    _idx = [f["id"] for s in _fch.json()["skills"] for f in s["aMedioSaber"]][:2] or ["VER-leer-antes"]
    _abre = c.get(A + f"/analisis/cowork/{fx}/fichas?ids={','.join(_idx)}", headers=cw)
    check("fichas: ?ids= abre las pedidas enteras, y un id que no existe da 422",
          _abre.status_code == 200
          and sorted(f["id"] for s in _abre.json()["skills"] for f in s["fichas"]) == sorted(_idx)
          and c.get(A + f"/analisis/cowork/{fx}/fichas?ids=NO-EXISTE", headers=cw).status_code == 422, _abre.text[:300])
    _fch1 = c.get(A + f"/analisis/cowork/{fx}/fichas?skill=veredicto-sad", headers=cw).json()
    check("fichas: ?skill= filtra a un skill, y uno desconocido da 422 y un fixture ausente 404",
          [s["skill"] for s in _fch1["skills"]] == ["veredicto-sad"]
          and c.get(A + f"/analisis/cowork/{fx}/fichas?skill=nada", headers=cw).status_code == 422
          and c.get(A + "/analisis/cowork/999999999/fichas", headers=cw).status_code == 404)
    _breve = _fch.json()["skills"][0]["fichas"]
    _compl = c.get(A + f"/analisis/cowork/{fx}/fichas?detalle=completo", headers=cw).json()["skills"][0]["fichas"]
    check("fichas: por defecto van breves (regla, cuándo aplica, dónde se escribe; sin ejemplo ni chequeo) "
          "y ?detalle=completo trae todo; otro detalle da 422",
          _breve and all("regla" in f and "ejemplo" not in f and "chequeo" not in f for f in _breve)
          and any("ejemplo" in f for f in _compl)
          and c.get(A + f"/analisis/cowork/{fx}/fichas?detalle=largo", headers=cw).status_code == 422)
    check("cowork: puede leer el latido del pipeline",
          c.get(A + "/analisis/cowork/latido", headers=cw).status_code == 200)
    _esc = c.get(A + "/analisis/cowork/escaneo", headers=cw)
    check("cowork: lee el escaneo preventivo, con sus chequeos y hallazgos agrupados",
          _esc.status_code == 200 and {"porChequeo", "hallazgos", "chequeos", "partidosRevisados"} <= set(_esc.json())
          and "sancion" in _esc.json()["chequeos"], _esc.text[:300])
    check("cowork: puede LEER sus lecciones",
          c.get(A + "/analisis/cowork/lecciones", headers=cw).status_code == 200)
    check("Cowork lee la calibración de la espina de la tarjeta",
          c.get(A + "/analisis/cowork/espina/calibracion", headers=cw).status_code == 200)
    check("cowork: la simulación NO está abierta a su token (nace denegada)",
          c.get(A + "/analisis/simulacion", headers=cw).status_code == 403)
    # QUIEN ESCRIBE LA LECCIÓN NO DECLARA APLICADA LA SUYA. El agente propone;
    # mover el estado —y con él el disparador de la revisión— es del usuario.
    check("cowork: NO puede mover una lección de estado",
          c.post(A + "/analisis/cowork/lecciones/1:a",
                 json={"estado": "descartada"}, headers=cw).status_code == 403)
    check("cowork: puede leer fixtures y equipos",
          c.get(A + "/fixtures?limit=1", headers=cw).status_code == 200
          and c.get(A + f"/equipos/{dbmod.query_one('sad', 'SELECT id FROM teams LIMIT 1')['id']}/calendario",
                    headers=cw).status_code == 200)

    # lo que NO puede: gastar dinero, gastar cuota, o borrar
    caro = [
        ("POST", "/analisis/efe", {"fixtureId": fx}),
        ("POST", "/analisis/timeline", {"fixtureId": fx}),
        ("POST", "/analisis/dtp", {"fixtureId": fx, "equipoFoco": 1}),
        ("POST", "/analisis/despensa", {"equipos": []}),
        ("POST", f"/fixtures/{fx}/vip", {"activo": True}),
        ("POST", "/ligas/140/refrescar", {}),
    ]
    negados = [ruta for metodo, ruta, cuerpo in caro
               if c.post(A + ruta, json=cuerpo, headers=cw).status_code == 403]
    check("cowork: NO puede llamar a lo que gasta créditos ni cuota",
          len(negados) == len(caro), f"pasaron: {[r for _, r, _ in caro if r not in negados]}")
    check("cowork: NO puede borrar el parte",
          c.delete(A + f"/analisis/cowork/{fx}", headers=cw).status_code == 403)
    check("cowork: el 403 explica qué token hace falta",
          "SAD_API_TOKEN" in c.post(A + "/analisis/efe", json={"fixtureId": fx}, headers=cw).json()["detail"])
    check("cowork: un endpoint nuevo nace denegado (lista de permitidos)",
          c.get(A + f"/analisis/efe/preflight/{fx}", headers=cw).status_code == 403)

    # la llave maestra sigue abriendo todo
    check("maestro: sí puede borrar",
          c.delete(A + f"/analisis/cowork/{fx}",
                   headers={"Authorization": "Bearer token-de-prueba"}).status_code in (200, 404))
    # un token de Cowork idéntico al maestro no recorta nada: se ignora
    appmod.TOKEN_COWORK = "token-de-prueba"
    check("cowork: si es idéntico al maestro se ignora (y entonces abre todo)",
          c.delete(A + f"/analisis/cowork/{fx}",
                   headers={"Authorization": "Bearer token-de-prueba"}).status_code in (200, 404))
    appmod.TOKEN_COWORK = ""
    check("sin SAD_TOKEN_COWORK ese token deja de valer",
          c.get(A + "/analisis/cowork/agenda", headers=cw).status_code == 401)

    # token de la WEB (SAD_TOKEN_WEB, deuda 1): viaja en el bundle → solo lee
    appmod.TOKEN_WEB = "token-web"
    wb = {"Authorization": "Bearer token-web"}
    check("web: lee (GET de partidos, partes y burbujas)",
          c.get(A + "/fixtures?limit=1", headers=wb).status_code == 200
          and c.get(A + "/analisis/cowork/agenda", headers=wb).status_code == 200)
    r_w = c.post(A + "/analisis/efe", json={"fixtureId": fx}, headers=wb)
    check("web: NO gasta ni escribe (POST de EFE → 403 que pide el modo administrador)",
          r_w.status_code == 403 and r_w.json().get("necesitaAdmin") is True, r_w.text[:200])
    check("web: NO borra ni pone cuarentenas",
          c.delete(A + f"/analisis/cowork/{fx}", headers=wb).status_code == 403
          and c.post(A + f"/analisis/cowork/{fx}/cuarentena", json={"motivo": "x" * 20}, headers=wb).status_code == 403)
    r_sim = c.get(A + "/analisis/simulacion", headers=wb)
    check("web: lee la simulación de apuesta (veintiséis estrategias, con la plana por la conclusión, con las cuatro verde sin alertas, el método 55 %+ con y sin alertas y más de 2,5 goles, desde el 28/10)",
          r_sim.status_code == 200 and len(r_sim.json()["estrategias"]) == 26
          and {"metodo55", "metodo55SinAlertas"} <= {e["clave"] for e in r_sim.json()["estrategias"]}
          and r_sim.json()["desde"].startswith("2026-10-28"), r_sim.text[:200])
    # 13/11/2026: la página y el gzip (usuario: «esa página demora mucho en cargarse»)
    r_pag = c.get(A + "/analisis/simulacion", params={"pagina": 1, "porPagina": 20}, headers=wb)
    check("web: la simulación paginada trae `paginacion` y `linea`, y sin porPagina todo como antes",
          r_pag.status_code == 200 and r_pag.json()["paginacion"]["porPagina"] == 20
          and isinstance(r_pag.json()["linea"], list) and "paginacion" not in r_sim.json(), r_pag.text[:200])
    r_hist = c.get(A + "/analisis/simulacion", params={"soloApuestas": True, "q": "sin-partido-987654"}, headers=wb)
    check("web: el historial filtrado trae solo la página de apuestas",
          r_hist.status_code == 200 and set(r_hist.json()) == {"apuestas", "paginacion"}
          and r_hist.json()["apuestas"] == [] and r_hist.json()["paginacion"]["total"] == 0, r_hist.text[:200])
    r_res = c.get(A + "/analisis/simulacion", params={"soloResumen": True}, headers=wb)
    check("web: el resumen conserva las series y la línea sin las apuestas",
          r_res.status_code == 200 and r_res.json()["estrategias"] == r_sim.json()["estrategias"]
          and r_res.json()["linea"] == r_pag.json()["linea"] and "apuestas" not in r_res.json(), r_res.text[:200])
    check("web: rechaza un intervalo invertido o dos vistas pedidas a la vez",
          c.get(A + "/analisis/simulacion", params={"soloApuestas": True, "desde": "2026-11-02", "hasta": "2026-11-01"},
                headers=wb).status_code == 422
          and c.get(A + "/analisis/simulacion", params={"soloApuestas": True, "soloResumen": True},
                    headers=wb).status_code == 422)
    r_gz = c.get(A + "/analisis/simulacion", headers={**wb, "Accept-Encoding": "gzip"})
    check("las respuestas grandes van comprimidas con gzip si el cliente lo acepta",
          r_gz.status_code == 200 and r_gz.headers.get("content-encoding") == "gzip", dict(r_gz.headers))
    check("web: el backtest (calibración pesada) tampoco", 
          c.get(A + "/analisis/burbujas/backtest", headers=wb).status_code == 403)
    eq_w = c.get(A + "/fixtures?limit=1", headers=wb).json()[0]["local"]["id"]
    check("web: la plantilla se lee pero NO lanza la ingesta que gasta cuota",
          c.get(A + f"/equipos/{eq_w}/plantilla", headers=wb).json().get("ingestaLanzada") is False)
    appmod.TOKEN_WEB = "token-de-prueba"
    check("web: si es idéntico al maestro no recorta (se avisa al arrancar)",
          c.post(A + "/analisis/efe", json={"fixtureId": fx}, headers={"Authorization": "Bearer token-de-prueba"}).status_code != 403)
    appmod.TOKEN_WEB = ""
    check("sin SAD_TOKEN_WEB ese token deja de valer", c.get(A + "/fixtures?limit=1", headers=wb).status_code == 401)

    appmod.API_TOKEN = ""
    check("auth: sin SAD_API_TOKEN la API queda abierta", c.get(A + "/fixtures?limit=1").status_code == 200)

    # rate limit por IP (SAD_RATE_LIMIT)
    appmod.RATE_LIMIT = 3
    appmod._hits.clear()
    codes = [c.get(A + "/health").status_code for _ in range(4)]
    check("rate limit: 3 pasan y la 4ª → 429", codes == [200, 200, 200, 429], codes)
    r = c.get(A + "/health")
    check("rate limit: 429 con Retry-After: 60", r.status_code == 429 and r.headers.get("retry-after") == "60", dict(r.headers))
    appmod.RATE_LIMIT = 0
    appmod._hits.clear()
    check("rate limit: con 0 queda apagado", c.get(A + "/health").status_code == 200)

    print("\n" + ("TODO OK" if fallos == 0 else f"{fallos} FALLAS"))
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
