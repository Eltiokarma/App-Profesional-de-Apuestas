"""Test del DTP (backend/analisis/motor.py, fase B) — sin red y sin API.

Blinda las dos reglas que le dan valor a la cadena y que son fáciles de romper
sin que salte ningún error:

1. **Anti-hindsight**: el cierre de N−1 solo contrasta contra un pronóstico
   escrito ANTES de que N−1 se jugara. Sin él, veredicto vacío.
2. **Sin búsqueda web**: el DTP razona sobre la ficha de partido; lo que falte
   se declara. Si un día alguien pone con_busqueda=True, esto lo caza.

    python -m backend.test_dtp
"""
import os
import sqlite3
import sys
import tempfile

_TMP = tempfile.mkdtemp(prefix="sad-dtp-")
os.environ["SAD_DATA_DIR"] = _TMP

from backend.analisis import db as efedb  # noqa: E402
from backend.analisis import motor  # noqa: E402
from backend.analisis.esquemas import DTP, ajustar  # noqa: E402
from backend.ingesta.ficha_partido import guardar_alineaciones, guardar_eventos, preparar_tablas  # noqa: E402

fallos = 0
FOCO, RIVAL, OTRO = 100, 200, 300


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'OK ' if cond else 'FALLA'} {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))


LINEUPS = [
    {"team": {"id": FOCO}, "coach": {"name": "DT Foco"}, "formation": "4-3-3",
     "startXI": [{"player": {"id": 1 + i, "name": f"J{i}", "number": i + 1,
                             "pos": "G" if i == 0 else "D" if i < 5 else "M" if i < 8 else "F",
                             "grid": f"{1 if i == 0 else 2 if i < 5 else 3 if i < 8 else 4}:{(i % 4) + 1}"}}
                 for i in range(11)],
     "substitutes": []},
    {"team": {"id": RIVAL}, "coach": {"name": "DT Rival"}, "formation": "3-5-2",
     "startXI": [{"player": {"id": 51, "name": "R1", "number": 1, "pos": "G", "grid": "1:1"}}],
     "substitutes": []},
]
EVENTOS = [{"time": {"elapsed": 34, "extra": None}, "team": {"id": RIVAL},
            "player": {"id": 51, "name": "R1"}, "assist": {"id": None, "name": None},
            "type": "Goal", "detail": "Normal Goal"}]


def sad() -> sqlite3.Connection:
    con = sqlite3.connect(os.path.join(_TMP, "sad.db"))
    con.executescript("""
        CREATE TABLE IF NOT EXISTS teams (id INTEGER PRIMARY KEY, name TEXT);
        CREATE TABLE IF NOT EXISTS leagues (id INTEGER PRIMARY KEY, name TEXT);
        CREATE TABLE IF NOT EXISTS fixtures (id INTEGER PRIMARY KEY, date TEXT, status_short TEXT,
            status_long TEXT, league_id INTEGER, league_season INTEGER, home_team_id INTEGER,
            away_team_id INTEGER, goals_home INTEGER, goals_away INTEGER);
    """)
    preparar_tablas(con)
    return con


def montar():
    con = sad()
    con.executemany("INSERT OR REPLACE INTO teams (id, name) VALUES (?,?)",
                    [(FOCO, "Equipo Foco"), (RIVAL, "Equipo Rival"), (OTRO, "Otro Equipo")])
    con.execute("INSERT OR REPLACE INTO leagues (id, name) VALUES (1,'Liga Test')")
    con.executemany(
        "INSERT OR REPLACE INTO fixtures (id, date, status_short, status_long, league_id, "
        "league_season, home_team_id, away_team_id, goals_home, goals_away) VALUES (?,?,?,?,?,?,?,?,?,?)",
        [(10, "2026-07-05 20:00:00", "FT", "Match Finished", 1, 2026, FOCO, OTRO, 2, 0),
         (11, "2026-07-12 20:00:00", "FT", "Match Finished", 1, 2026, OTRO, FOCO, 1, 1),  # el N−1
         (12, "2026-07-19 20:00:00", "NS", "Not Started", 1, 2026, FOCO, RIVAL, None, None)],  # el N
    )
    guardar_alineaciones(con, 11, LINEUPS)
    guardar_eventos(con, {"fixture_id": 11, "eventos": EVENTOS})
    con.commit()
    con.close()


def main():
    montar()

    # ── cronología de la cadena ────────────────────────────────────────────
    check("N = posición cronológica del equipo en la temporada",
          motor._partido_n(FOCO, "2026-07-19 20:00:00") == 3, motor._partido_n(FOCO, "2026-07-19 20:00:00"))
    ant = motor._anterior_de(FOCO, "2026-07-19 20:00:00")
    check("N−1 = último TERMINADO antes de la fecha", ant and ant["id"] == 11, ant and ant["id"])

    # ── el payload: sin web, con la ficha, y avisando de lo que falta ──────
    capturado = {}

    def falso_analizar(payload, esquema, con_busqueda, **kw):
        capturado.update(payload=payload, con_busqueda=con_busqueda, salida=kw.get("salida"))
        return ajustar({"apertura": {"m1": {"sistema": "4-3-3"},
                                     "m2": {"choque_sistemas": "4-3-3 vs 3-5-2"}},
                        "cierre": {"m4_goles": [{"gol": "0-1", "minuto": 34}],
                                   "m5": {"peligro_real": "dos llegadas"},
                                   "registro": {"veredicto": "parcial", "leccion": "x"}}}, DTP), {}

    motor.cliente.analizar = falso_analizar
    motor.cliente.hay_clave = lambda: True

    dto = motor.generar_dtp(12, FOCO)
    check("nunca busca en la web", capturado["con_busqueda"] is False, capturado["con_busqueda"])
    p = capturado["payload"]
    check("sin apertura previa → modo dtp_apertura", p["modo"] == "dtp_apertura", p["modo"])
    check("avisa de que no puede haber veredicto (anti-hindsight)",
          "aviso_cadena" in p, sorted(p))
    check("declara lo que falta en vez de inventarlo",
          "apertura_previa" in p["campos_faltantes"] and "xi_oficial_n" in p["campos_faltantes"],
          p["campos_faltantes"])
    check("lleva la ficha del partido anterior (M4)",
          p["datos_cacheados"]["anterior"]["ficha"]["capturada"] is True,
          p["datos_cacheados"]["anterior"])
    check("y su marcador real", p["datos_cacheados"]["anterior"]["partido"]["marcador"] == "1-1",
          p["datos_cacheados"]["anterior"]["partido"])
    check("con grid, no avisa de carriles aproximados", "aviso_carriles" not in p, sorted(p))

    # ── qué quedó escrito en la cadena ─────────────────────────────────────
    check("el DTO trae la apertura del partido N", bool(dto["resultado"]["apertura"]), dto)
    esl_n = efedb.eslabon("Equipo Foco", 3)
    check("la apertura se escribe en el eslabón N", bool(esl_n and esl_n["apertura"]), esl_n)
    esl_ant = efedb.eslabon("Equipo Foco", 2)
    check("el CIERRE se escribe en el eslabón N−1, no en el de N",
          bool(esl_ant and esl_ant["cierre"]) and not (esl_n or {}).get("cierre"),
          {"n-1": bool(esl_ant and esl_ant["cierre"]), "n": bool((esl_n or {}).get("cierre"))})
    check("un eslabón con cierre pero sin apertura NO cuenta como DTP listo",
          motor._dto_dtp(esl_ant) is None, esl_ant)

    # ── anti-hindsight: una apertura escrita antes NO se pisa ──────────────
    efedb.guardar_cadena("Equipo Foco", 2, "Otro Equipo", "2026-07-12", 11,
                         {"m1": {"sistema": "PRONÓSTICO ORIGINAL"}})
    efedb.guardar_cadena("Equipo Foco", 2, "Otro Equipo", "2026-07-12", 11,
                         {"m1": {"sistema": "REESCRITO DESPUÉS DEL PARTIDO"}})
    esl = efedb.eslabon("Equipo Foco", 2)
    check("la apertura previa no se puede reescribir a posteriori",
          esl["apertura"]["m1"]["sistema"] == "PRONÓSTICO ORIGINAL", esl["apertura"])

    # ── con apertura previa, el modo cambia a completo ─────────────────────
    capturado.clear()
    motor.generar_dtp(12, FOCO)
    p = capturado["payload"]
    check("con apertura previa → modo dtp_completo", p["modo"] == "dtp_completo", p["modo"])
    check("y la lleva en datos_cacheados para M5",
          p["datos_cacheados"]["apertura_previa"]["m1"]["sistema"] == "PRONÓSTICO ORIGINAL",
          p["datos_cacheados"]["apertura_previa"])
    check("ya no avisa de la cadena rota", "aviso_cadena" not in p, sorted(p))

    # ── sin grid: M2 no puede hablar de carriles y se le dice ──────────────
    con = sad()
    con.execute("UPDATE alineaciones SET grid=NULL WHERE fixture_id=11")
    con.commit()
    con.close()
    capturado.clear()
    motor.generar_dtp(12, FOCO)
    check("sin grid, ordena no inventar duelos por carril",
          "aviso_carriles" in capturado["payload"], sorted(capturado["payload"]))

    # ── sin ficha ninguna: se niega en vez de pagar por inventar ───────────
    con = sad()
    con.execute("DELETE FROM alineaciones")
    con.execute("DELETE FROM fixture_eventos")
    con.commit()
    con.close()
    try:
        motor.generar_dtp(12, FOCO)
        check("sin ficha del anterior ni XI, se niega a abrir", False, "no lanzó excepción")
    except RuntimeError as e:
        check("sin ficha del anterior ni XI, se niega a abrir", "ficha_partido" in str(e), str(e))

    # ── el equipo tiene que jugar el partido ───────────────────────────────
    try:
        motor.generar_dtp(12, OTRO)
        check("un equipo que no juega el fixture → error", False, "no lanzó excepción")
    except motor.FixtureNoExiste:
        check("un equipo que no juega el fixture → error", True)

    # EJE-DEBUTANTE del EFE v1.7: la pareja con UNA titularidad junta también es nueva
    from backend.analisis.dtp_cowork import parejas_nuevas_de
    _xi = [{"jugadorId": 1, "nombre": "A", "posicion": "D"}, {"jugadorId": 2, "nombre": "B", "posicion": "D"},
           {"jugadorId": 3, "nombre": "C", "posicion": "D"}, {"jugadorId": 9, "nombre": "Z", "posicion": "F"}]
    _pn = parejas_nuevas_de(_xi, [{1, 2, 3}, {1, 2}, {2, 3}, {5, 6}])
    check("EJE-DEBUTANTE v1.7: ≤ 1 vez juntos es pareja nueva, 2+ no; otras líneas no cuentan",
          sorted((tuple(x["jugadores"]), x["vecesJuntos"]) for x in _pn) == [(("A", "C"), 1)], _pn)
    check("sin onces previos no se inventa una pareja nueva", parejas_nuevas_de(_xi, []) == [])
    # 623: el último once (el XI de referencia) cuenta como partido juntos
    import backend.analisis.dtp_cowork as _dc623
    _onces623 = {10: {1, 2, 3}, 11: {1, 3}, 12: {1, 3}}
    _ant623, _tit623 = _dc623._anteriores, _dc623._titulares
    _dc623._anteriores = lambda t, f, n: [{"id": i} for i in (10, 11, 12)][:n]
    _dc623._titulares = lambda fx, t: [{"player_id": p} for p in _onces623[fx]]
    try:
        _pn623 = {tuple(x["jugadores"]): x["vecesJuntos"] for x in _dc623._parejas_nuevas(1, "2026-10-25", _xi)}
    finally:
        _dc623._anteriores, _dc623._titulares = _ant623, _tit623
    check("623: la pareja que debutó en el último once tiene 1 partido juntos; la de 3 no es nueva",
          _pn623 == {("A", "B"): 1, ("B", "C"): 1}, _pn623)
    # 777 (Carabobo): de los últimos partidos solo uno tiene hoja → no se juzga;
    # los onces se buscan entre más partidos hasta juntar los que hacen falta
    _onces777 = {10: {1, 2, 3}, 11: set(), 12: set(), 13: set(), 14: set(), 15: {1, 2, 3}, 16: {1, 2, 3}}
    _dc623._anteriores = lambda t, f, n: [{"id": i} for i in range(10, 17)][:n]
    _dc623._titulares = lambda fx, t: [{"player_id": p} for p in _onces777[fx]]
    try:
        _dc623._anteriores = lambda t, f, n: [{"id": i} for i in range(10, 15)][:n]
        _pn777a = _dc623._parejas_nuevas(1, "2026-10-25", _xi)
        _dc623._anteriores = lambda t, f, n: [{"id": i} for i in range(10, 17)][:n]
        _pn777b = _dc623._parejas_nuevas(1, "2026-10-25", _xi)
    finally:
        _dc623._anteriores, _dc623._titulares = _ant623, _tit623
    check("777: con un solo once con hoja no se marca ninguna pareja nueva (Carabobo)", _pn777a == [], _pn777a)
    check("777: los onces sin hoja no cuentan; con 3 onces de 7 partidos, los fijos no son pareja nueva",
          _pn777b == [], _pn777b)
    # 540: un partido reprogramado no pierde su apertura en la cadena
    efedb.guardar_cadena("Reprogramado FC", 5, "Rival A", "2026-10-14", 9001, {"m1": {"sistema": "4-4-2"}})
    efedb.guardar_cadena("Reprogramado FC", 5, "Rival B", "2026-10-18", 9002, {"m1": {"sistema": "3-5-2"}})
    _e1, _e2 = efedb.eslabon_de_fixture("Reprogramado FC", 9001), efedb.eslabon_de_fixture("Reprogramado FC", 9002)
    check("540: el partido que toma el número de uno reprogramado no hereda ni borra su apertura",
          (_e1 or {}).get("apertura", {}).get("m1", {}).get("sistema") == "4-4-2"
          and (_e2 or {}).get("apertura", {}).get("m1", {}).get("sistema") == "3-5-2"
          and _e2["partidoN"] == 5, (_e1, _e2))
    efedb.guardar_cadena("Reprogramado FC", 7, "Rival A", "2026-10-21", 9001, {"m1": {"sistema": "5-4-1"}})
    _e1b = efedb.eslabon_de_fixture("Reprogramado FC", 9001)
    check("540: re-guardar el reprogramado con su número nuevo conserva la primera apertura y se mueve",
          _e1b["partidoN"] == 7 and _e1b["apertura"]["m1"]["sistema"] == "4-4-2"
          and [x["fixtureId"] for x in efedb.cadena_de("Reprogramado FC")] == [9001, 9002], _e1b)
    from backend.analisis.dtp_cowork import rehacer as _reh
    _b559 = {"equipo": "a", "apertura": {"m1": {"sistema": "4-2-3-1", "xiReferencia": ""}}}
    _r559 = _reh(_b559, {"a": {"formacion": "3-4-3", "formacionAlCerrar": "4-2-3-1", "titulares": [], "defensores": 3}})
    _r559b = _reh(_b559, {"a": {"formacion": "3-4-3", "titulares": [], "defensores": 3}})
    check("735: si la API corrigió la formación después del cierre, igual pide rehacer y dice la corrección",
          any(m.startswith("sistema") and "corrigió" in m for m in _r559["motivos"])
          and _r559.get("formacionCorregidaPorLaApi")
          and any(m.startswith("sistema") for m in _r559b["motivos"]), (_r559, _r559b))
    # 734: la línea de tres con carrileros es una forma, cuenten como cuenten las puntas
    from backend.analisis.dtp_cowork import _sistemas
    _r734 = [_reh({"equipo": "a", "apertura": {"m1": {"sistema": d, "xiReferencia": ""}}},
                  {"a": {"formacion": "3-4-1-2", "titulares": [], "defensores": 3}}) for d in ("5-4-1", "3-4-3")]
    _r734b = _reh({"equipo": "a", "apertura": {"m1": {"sistema": "4-3-3", "xiReferencia": ""}}},
                  {"a": {"formacion": "4-4-2", "titulares": [], "defensores": 4}})
    check("734: 5-4-1 y 3-4-3 contra 3-4-1-2 no piden rehacer; 4-3-3 contra 4-4-2 sí",
          all(not r["rehacer"] for r in _r734) and _r734b["rehacer"], (_r734, _r734b))
    # 706: un sistema citado como partido anterior no es una opción declarada
    _d706 = "4-3-3 (probable sin Vásquez; el 20/10 jugó 3-4-3)"
    _r706 = _reh({"equipo": "b", "apertura": {"m1": {"sistema": _d706, "xiReferencia": ""}}},
                 {"b": {"formacion": "3-4-3", "titulares": [], "defensores": 3}})
    check("706: «el 20/10 jugó 3-4-3» es antecedente; salir 3-4-3 contra un 4-3-3 pide rehacer",
          _sistemas(_d706) == {"433"} and _sistemas(_d706, True) == {"433", "343"}
          and _sistemas("4-2-3-1 / 4-3-3") == {"4231", "433"} and _sistemas("jugó 3-5-2") == {"352"}
          and _r706["rehacer"], (_sistemas(_d706), _r706))
    # 648: otro arquero en el once oficial es un cambio aunque sea el único
    _ref648 = "Rey; Barreto, Valdez, Zabala, Isla; Marcone, Fernández; Ávalos, Cabral, Montiel; Ávalos B"
    _of648 = ["Mele", "Barreto", "Valdez", "Zabala", "Isla", "Marcone", "Fernández", "Ávalos", "Cabral",
              "Montiel", "Ávalos B"]
    _b648 = {"equipo": "a", "apertura": {"m1": {"sistema": "4-2-3-1", "xiReferencia": _ref648}}}
    _r648 = _reh(_b648, {"a": {"formacion": "4-2-3-1", "titulares": _of648, "arquero": "Mele", "defensores": 4}})
    _r648b = _reh(_b648, {"a": {"formacion": "4-2-3-1", "titulares": ["Rey", *_of648[1:]], "arquero": "Rey",
                                "defensores": 4}})
    check("648: el arquero que no estaba en el XI de referencia pide rehacer (revisar B6); el mismo arquero no",
          _r648["rehacer"] and any(m.startswith("arquero: Mele") for m in _r648["motivos"])
          and not _r648b["rehacer"], (_r648, _r648b))
    # 646: el rol de rolesReasignados contra la casilla del grid, EN SOMBRA
    from backend.analisis import dtp_cowork as _dc646
    _cas = [("A. Kinský", "1:1"), ("A. Robertson", "2:1"), ("M. van de Ven", "2:2"), ("J. van Hecke", "2:3"),
            ("A. Gray", "2:4"), ("S. Tonali", "3:1"), ("Mateus Fernandes", "3:2"), ("M. Tel", "4:1"),
            ("J. Maddison", "4:2"), ("M. Kudus", "4:3"), ("Omar Marmoush", "5:1")]
    _carr = {"2:1": "izquierda", "2:4": "derecha", "4:1": "izquierda", "4:3": "derecha", "3:1": "izquierda",
             "3:2": "derecha", "2:2": "centro", "2:3": "centro", "4:2": "centro", "5:1": "centro", "1:1": "centro"}
    _of646 = {"a": {"formacion": "4-2-3-1", "titulares": [n for n, _ in _cas], "defensores": 4,
                    "casillas": [{"nombre": n, "grid": g, "carril": _carr[g]} for n, g in _cas]}}
    _b646 = {"equipo": "a", "apertura": {"m1": {"sistema": "4-2-3-1", "xiReferencia": "", "rolesReasignados": [
        "Gray de pivote siendo lateral/medio",            # pivote → jugó en la defensa
        "Robertson de lateral derecho",                   # banda cambiada
        "Kudus de extremo derecho",                       # cuadra
        "Marmoush de 9 sin Solanke",                      # cuadra
        "Maddison de referencia",                         # un 9 en la fila de la mediapunta: frontera, no cuenta
        "Tel de lateral izquierdo si no está Udogie",     # condicional: no es una afirmación
        "Tonali de central a pivote",                     # vale el destino (pivote, 3:1): cuadra
        "Kevin Fernandes de pivote"]}}}                   # «Kevin» no es «Mateus»: otro jugador
    _r646 = _reh(_b646, _of646)
    _rg = {r["jugador"]: r["motivo"] for r in _r646["rolesVsGrid"]}
    check("646: pivote en la defensa y lateral cambiado de banda salen en rolesVsGrid; lo demás no",
          set(_rg) == {"A. Gray", "A. Robertson"} and "defensa (2:4)" in _rg["A. Gray"]
          and "por la derecha y el grid, por la izquierda" in _rg["A. Robertson"], _r646["rolesVsGrid"])
    # 1232 (10/11/2026): promovida tras medirla (9 reales, 0 falsos entre 9 decididos)
    check("1232: promovida, cada rol contradicho es un motivo de rehacer",
          _dc646.ROLES_GRID_REHACE and _r646["rehacer"]
          and sum(m.startswith("rol:") for m in _r646["motivos"]) == 2, _r646["motivos"])
    _dc646.ROLES_GRID_REHACE = False
    try:
        _r646b = _reh(_b646, _of646)
    finally:
        _dc646.ROLES_GRID_REHACE = True
    check("646: con la bandera apagada vuelve a la sombra (viaja, no pide rehacer)",
          not _r646b["rehacer"] and len(_r646b["rolesVsGrid"]) == 2, _r646b["motivos"])
    # 1391 (Pasto–Junior 1549868): la casilla escrita entre paréntesis contra la del grid oficial
    _cas1391 = [("M. Silveira", "1:1"), ("F. Correa", "2:1"), ("J. Pestaña", "2:2"), ("C. Pérez", "2:3"),
                ("A. Schmalbach", "2:4"), ("D. Villareal", "3:1"), ("H. Rivera", "3:2"), ("G. Celis", "3:3"),
                ("K. Pérez", "4:1"), ("L. Muriel", "4:2"), ("C. Barrios", "4:3")]
    _por1391 = {1: 1, 2: 4, 3: 3, 4: 3}
    from backend.ficha_tactica import _carril as _car1391
    _of1391 = {"b": {"formacion": "4-3-3", "titulares": [n for n, _ in _cas1391], "defensores": 4,
                     "casillas": [{"nombre": n, "grid": g, "carril": _car1391(g, _por1391)} for n, g in _cas1391]}}
    _b1391 = {"equipo": "b", "apertura": {
        "m1": {"sistema": "4-2-3-1", "xiReferencia": "", "rolesReasignados": [
            "Harold Rivera (3:2) y Guillermo Celis (3:3) de doble pivote",
            "Cristian Barrios (4:3) por derecha y Fabian Correa (4:1) por izquierda detrás de Luis Muriel"]},
        "m2": {"duelosCarril": [
            {"carril": "izquierda", "duelo": "Dilan Villareal (2:1) y Fabian Correa (4:1) contra Édgar García (2:4)"},
            {"carril": "derecha", "duelo": "Andrés Schmalbach (2:4) contra Hervin Goyes (2:1)"}]}}}
    _r1391 = {r["jugador"]: r["motivo"] for r in _dc646.roles_vs_grid(_b1391, _of1391["b"])}
    check("1391: Correa escrito en 4:1 (salió lateral, 2:1) y Villareal en 2:1 (salió 3:1) salen en rolesVsGrid; "
          "las casillas que cuadran (Rivera, Celis, Barrios, Schmalbach) y las del rival, no",
          set(_r1391) == {"F. Correa", "D. Villareal"} and "otra línea" in _r1391["F. Correa"]
          and "4:1" in _r1391["F. Correa"] and "3:1" in _r1391["D. Villareal"], _r1391)
    _dc646.ROLES_GRID_REHACE = True
    check("1391: con la bandera prendida, la casilla contradicha pide rehacer",
          sum(m.startswith("rol:") for m in _reh(_b1391, _of1391)["motivos"]) == 2)
    _of_cuadra = {"b": {**_of1391["b"], "casillas": [{"nombre": n, "grid": g, "carril": _car1391(g, _por1391)} for n, g in
                  [("M. Silveira", "1:1"), ("J. Pestaña", "2:2"), ("D. Villareal", "2:1"), ("C. Pérez", "2:3"),
                   ("A. Schmalbach", "2:4"), ("H. Rivera", "3:2"), ("G. Celis", "3:3"), ("F. Correa", "4:1"),
                   ("K. Pérez", "3:1"), ("L. Muriel", "4:2"), ("C. Barrios", "4:3")]]}}
    check("1391: con el grid que el parte escribió, nada", _dc646.roles_vs_grid(_b1391, _of_cuadra["b"]) == [])
    # 1411 (14/11/2026, Austria–Irlanda 1528976): «Idah de segundo punta junto a Parrott (4:1)»: el 4:1
    # es la casilla de Idah (nombrado sin casilla propia) y se le cobraba a Parrott (4:2)
    _cas1411 = [("C. Kelleher", "1:1"), ("J. O'Brien", "2:1"), ("D. O'Shea", "2:2"), ("N. Collins", "2:3"),
                ("A. Scales", "2:4"), ("R. Manning", "3:1"), ("J. Molumby", "3:2"), ("F. Azaz", "3:3"),
                ("J. Moylan", "3:4"), ("A. Idah", "4:1"), ("T. Parrott", "4:2")]
    _por1411 = {1: 1, 2: 4, 3: 4, 4: 2}
    _of1411 = {"formacion": "4-4-2", "titulares": [n for n, _ in _cas1411], "defensores": 4,
               "casillas": [{"nombre": n, "grid": g, "carril": _car1391(g, _por1411)} for n, g in _cas1411]}
    _b1411 = {"equipo": "b", "apertura": {"m1": {"sistema": "4-4-2", "xiReferencia": "", "rolesReasignados": [
        "Idah de segundo punta junto a Parrott (4:1)", "Molumby (2:2) de pivote"]}}}
    _r1411 = {r["jugador"]: r["motivo"] for r in _dc646.roles_vs_grid(_b1411, _of1411)}
    check("1411: la casilla de otro de la frase sin casilla propia (Idah, 4:1) no se le cobra a Parrott; "
          "Molumby escrito en 2:2 (salió 3:2, otra línea) sí",
          "T. Parrott" not in _r1411 and "J. Molumby" in _r1411, _r1411)
    # 1419 (15/11/2026, Georgia 1528973): «Tsitaishvili (extremo izquierdo, 4:1)» con el rol delante de la
    # casilla en el mismo paréntesis: no se leía y la banda invertida (grid 4:3) no salía
    _cas1419 = [("G. Mamardashvili", "1:1"), ("L. Lochoshvili", "2:1"), ("L. Dvali", "2:2"),
                ("S. Goglichidze", "2:3"), ("O. Kakabadze", "2:4"), ("G. Mekvabishvili", "3:1"),
                ("G. Chakvetadze", "3:2"), ("G. Kvernadze", "4:1"), ("N. Gagnidze", "4:2"),
                ("G. Tsitaishvili", "4:3"), ("G. Mikautadze", "5:1")]
    _por1419 = {1: 1, 2: 4, 3: 2, 4: 3, 5: 1}
    _of1419 = {"formacion": "4-2-3-1", "titulares": [n for n, _ in _cas1419], "defensores": 4,
               "casillas": [{"nombre": n, "grid": g, "carril": _car1391(g, _por1419)} for n, g in _cas1419]}
    _b1419 = {"equipo": "a", "apertura": {"m1": {"sistema": "4-2-3-1", "xiReferencia": ""}, "m2": {"duelosCarril": [
        {"carril": "izquierda", "duelo": "Tsitaishvili (extremo izquierdo, 4:1) contra Osváth (lateral derecho, 2:4)"},
        {"carril": "derecha", "duelo": "Kvernadze (4:3) y Kakabadze (2:4) contra Kerkez (2:1)"}]}}}
    _r1419 = {r["jugador"]: r["motivo"] for r in _dc646.roles_vs_grid(_b1419, _of1419)}
    check("1419: la casilla con el rol delante en el paréntesis se lee (Tsitaishvili 4:1 contra el grid 4:3) "
          "y la de Kvernadze sigue",
          set(_r1419) == {"G. Tsitaishvili", "G. Kvernadze"} and "4:1" in _r1419["G. Tsitaishvili"], _r1419)
    # 1519 (28/11/2026, Luqueño–Olimpia 1632072): «S. Quintana y R. Lezcano, centrales del alternativo»,
    # el rol en aposición y en plural; el grid oficial (4-1-4-1) los dio en el medio, 4:2 y 4:3
    _cas1519 = [("S. Lentinelly", "1:1"), ("R. Sánchez", "2:1"), ("M. Gamarra", "2:2"), ("G. Vargas", "2:3"),
                ("T. Payne", "2:4"), ("R. Benitez", "3:1"), ("E. Matus", "4:1"), ("S. Quintana", "4:2"),
                ("R. Lezcano", "4:3"), ("R. Redes", "4:4"), ("S. Ferreira", "5:1")]
    _por1519 = {1: 1, 2: 4, 3: 1, 4: 4, 5: 1}
    _of1519 = {"formacion": "4-1-4-1", "titulares": [n for n, _ in _cas1519], "defensores": 4,
               "casillas": [{"nombre": n, "grid": g, "carril": _car1391(g, _por1519)} for n, g in _cas1519]}
    _b1519 = {"equipo": "b", "apertura": {"m1": {"sistema": "4-1-3-2", "xiReferencia": "", "rolesReasignados": [
        "R. Benitez, de pivote único del 4-1-3-2", "S. Quintana y R. Lezcano, centrales del alternativo"]}}}
    _r1519 = {r["jugador"]: r["motivo"] for r in _dc646.roles_vs_grid(_b1519, _of1519)}
    check("1519: el rol en aposición y en plural («X y Y, centrales») se lee contra el grid (4:2 y 4:3, el medio); "
          "el pivote que cuadra, no",
          set(_r1519) == {"S. Quintana", "R. Lezcano"} and "el medio" in _r1519["S. Quintana"], _r1519)
    # 1633 (02/01/2027, Liverpool–Coventry 1557553): «junto a Mac Allister (no de lateral)» niega el rol;
    # el grid lo dio pivote (3:1) y quedaba DTP-REHACER con ese único motivo
    _cas1633 = [("Alisson", "1:1"), ("M. Kerkez", "2:1"), ("I. Konaté", "2:2"), ("V. van Dijk", "2:3"),
                ("J. Frimpong", "2:4"), ("A. Mac Allister", "3:1"), ("D. Szoboszlai", "3:2"), ("R. Ngumoha", "4:1"),
                ("F. Wirtz", "4:2"), ("B. Barcola", "4:3"), ("H. Ekitiké", "5:1")]
    _por1633 = {1: 1, 2: 4, 3: 2, 4: 3, 5: 1}
    _of1633 = {"formacion": "4-2-3-1", "titulares": [n for n, _ in _cas1633], "defensores": 4,
               "casillas": [{"nombre": n, "grid": g, "carril": _car1391(g, _por1633)} for n, g in _cas1633]}
    _b1633 = {"equipo": "a", "apertura": {"m1": {"sistema": "4-2-3-1", "xiReferencia": "", "rolesReasignados": [
        "Frimpong de lateral derecho, su puesto de origen (no de extremo)",
        "Szoboszlai vuelve al doble pivote junto a Mac Allister (no de lateral)"]}}}
    check("1633: el rol negado («(no de lateral)», «ni de extremo») no es un rol contra el grid",
          _dc646.roles_vs_grid(_b1633, _of1633) == []
          and _dc646._roles_declarados("Frimpong de lateral derecho, su puesto de origen (no de extremo)")
          == [(["frimpong"], "lateral", "derecha")],
          _dc646.roles_vs_grid(_b1633, _of1633))
    # la negación no se come el rol afirmado de la misma línea
    _b1633b = {**_b1633, "apertura": {"m1": {**_b1633["apertura"]["m1"], "rolesReasignados": [
        "Mac Allister de lateral izquierdo (no de pivote)"]}}}
    check("1633: «X de lateral (no de pivote)» sigue leyendo el lateral contra el grid",
          [r["jugador"] for r in _dc646.roles_vs_grid(_b1633b, _of1633)] == ["A. Mac Allister"],
          _dc646.roles_vs_grid(_b1633b, _of1633))
    # 1438 (17/11/2026, Croacia–Chequia 1528985): sin casillas escritas, el duelo del carril
    # izquierdo junta a Perišić (grid 4:3, derecha) con Gvardiol (2:1, izquierda)
    _cas1438 = [("D. Livaković", "1:1"), ("J. Gvardiol", "2:1"), ("L. Vušković", "2:2"), ("D. Ćaleta-Car", "2:3"),
                ("J. Stanišić", "2:4"), ("M. Kovačić", "3:1"), ("L. Modrić", "3:2"), ("M. Baturina", "4:1"),
                ("P. Sučić", "4:2"), ("I. Perišić", "4:3"), ("D. Beljo", "5:1")]
    _por1438 = {1: 1, 2: 4, 3: 2, 4: 3, 5: 1}
    _of1438 = {"formacion": "4-2-3-1", "titulares": [n for n, _ in _cas1438], "defensores": 4,
               "casillas": [{"nombre": n, "grid": g, "carril": _car1391(g, _por1438)} for n, g in _cas1438]}
    _duelos = lambda d1, d2: {"equipo": "a", "apertura": {"m1": {"sistema": "4-2-3-1", "xiReferencia": ""},
                                                          "m2": {"duelosCarril": [
        {"carril": "izquierdo croata", "duelo": d1}, {"carril": "derecho croata", "duelo": d2}]}}}
    _rr1438 = _dc646.roles_vs_grid(
        _duelos("Perišić y Gvardiol contra Coufal y Hopi", "Stanišić y Baturina contra Sláma y Kabongo"), _of1438)
    _r1438 = {j: r["motivo"] for r in _rr1438 for j in r.get("jugadores") or [r["jugador"]]}
    check("1438: el duelo con dos del equipo en bandas opuestas del grid sale en rolesVsGrid (los cuatro)",
          set(_r1438) == {"I. Perišić", "J. Gvardiol", "J. Stanišić", "M. Baturina"}
          and "bandas" in _r1438["I. Perišić"], _r1438)
    # 1555 (03/12/2026, Paranaense–São Paulo 1492480): «Ferreira» (4:1, izquierda) y «D. Ferreira»
    # (3:3, derecha) en el mismo equipo: el duelo que dice «Ferreira» no es de los dos
    _cas1555 = [(n if n not in ("M. Baturina", "L. Modrić") else {"M. Baturina": "Ferreira", "L. Modrić": "D. Ferreira"}[n], g)
                for n, g in _cas1438]
    _cas1555 = [(n, "3:3" if n == "D. Ferreira" else g) for n, g in _cas1555]
    _por1555 = {1: 1, 2: 4, 3: 3, 4: 3, 5: 1}
    _of1555 = {**_of1438, "casillas": [{"nombre": n, "grid": g, "carril": _car1391(g, _por1555)} for n, g in _cas1555]}
    check("1555: «Ferreira» con dos Ferreira en el grid (4:1 y 3:3) no junta a los dos en el duelo",
          _dc646.roles_vs_grid(_duelos("Gvardiol y Ferreira contra Coufal y Hopi", "Sučić contra Sláma"), _of1555) == [],
          _dc646.roles_vs_grid(_duelos("Gvardiol y Ferreira contra Coufal y Hopi", "Sučić contra Sláma"), _of1555))
    # 1560 (03/12/2026, Vasco–Vitória 1492489): la banda de ORIGEN en la aposición no es la de hoy
    _b1560 = lambda linea: {"equipo": "a", "apertura": {"m1": {"sistema": "4-2-3-1", "xiReferencia": "",
                                                               "rolesReasignados": [linea]}}}
    check("1560: «Gvardiol, lateral derecho en la base, por la izquierda» con Gvardiol en 2:1 (izquierda) no sale; "
          "«Gvardiol, de lateral derecho» sí",
          _dc646.roles_vs_grid(_b1560("J. Gvardiol, lateral derecho en la base, por la izquierda"), _of1438) == []
          and len(_dc646.roles_vs_grid(_b1560("J. Gvardiol, de lateral derecho"), _of1438)) == 1)
    # 1458 (21/11/2026, 1650505): UN motivo por duelo, con los jugadores en `jugadores`
    check("1458: dos duelos cruzados dan dos motivos, no cuatro", len(_rr1438) == 2
          and _rr1438[0]["jugadores"] == ["J. Gvardiol", "I. Perišić"], _rr1438)
    # 1457 (21/11/2026, 1650505/1650502): el duelo del carril CENTRO junta siempre
    # a los dos lados del grid: no se juzga
    _b1457 = {"equipo": "a", "apertura": {"m1": {"sistema": "4-2-3-1", "xiReferencia": ""}, "m2": {"duelosCarril": [
        {"carril": "centro", "duelo": "Gvardiol y Stanišić contra los dos puntas"}]}}}
    check("1457: el duelo del carril centro con un central de cada lado no sale", _dc646.roles_vs_grid(_b1457, _of1438) == [],
          _dc646.roles_vs_grid(_b1457, _of1438))
    # 1459 (21/11/2026, 1650504): «A. Gvardiol» (otra inicial, fuera de la hoja) no es J. Gvardiol
    check("1459: la mención con otra inicial no casa con el titular del grid",
          _dc646.roles_vs_grid(_duelos("Perišić y A. Gvardiol contra Coufal y Hopi", "Sučić contra Sláma"),
                               _of1438) == [],
          _dc646.roles_vs_grid(_duelos("Perišić y A. Gvardiol contra Coufal y Hopi", "Sučić contra Sláma"), _of1438))
    check("1438: con el grid que el parte escribió (Baturina y Gvardiol, Perišić y Stanišić) y un central, nada",
          _dc646.roles_vs_grid(_duelos("Baturina y Gvardiol contra Coufal y Hopi",
                                       "Stanišić, Perišić y Modrić contra Sláma y Kabongo"), _of1438) == [])
    # la API que solo re-etiqueta 4-2-3-1 → 4-3-3 corre los números de fila: el
    # mediapunta escrito 4:2 que el grid da 3:2 (medio) no es otra línea
    _b1391r = {"equipo": "b", "apertura": {"m1": {"sistema": "4-2-3-1", "xiReferencia": "",
                                                  "rolesReasignados": ["Harold Rivera (4:2) de enganche"]}}}
    check("1391: medio contra ataque por una re-etiqueta de la formación es frontera: nada",
          _dc646.roles_vs_grid(_b1391r, _of1391["b"]) == [])
    # 1348: «Lewis-Potter» (apellido compuesto que empieza como una pila) es «K. Lewis-Potter» del grid
    _cas1348 = [(n if n != "M. Tel" else "K. Lewis-Potter", g) for n, g in _cas]
    _of1348 = {"a": {**_of646["a"], "titulares": [n for n, _ in _cas1348],
                     "casillas": [{"nombre": n, "grid": g, "carril": _carr[g]} for n, g in _cas1348]}}
    _r1348 = _reh({"equipo": "a", "apertura": {"m1": {"sistema": "4-2-3-1", "xiReferencia": "", "rolesReasignados": [
        "Lewis-Potter, extremo de origen, de lateral izquierdo"]}}}, _of1348)
    check("1348: «Lewis-Potter» de lateral y el grid lo pone de medio (4:1): sale en rolesVsGrid",
          {r["jugador"] for r in _r1348["rolesVsGrid"]} == {"K. Lewis-Potter"}, _r1348["rolesVsGrid"])
    # 1074: la aposición entre comas no es parte del nombre (Cercle Brugge 1558664, grid corregido)
    _cas1074 = [("G. Coucke", "1:1", "centro"), ("T. Adaramola", "2:1", "izquierda"), ("R. Caicedo", "2:2", "izquierda"),
                ("G. Kondo", "2:3", "derecha"), ("I. Diakite", "2:4", "derecha"), ("H. van der Bruggen", "3:1", "izquierda"),
                ("L. Le Roux", "3:2", "derecha"), ("Erick Nunes", "4:1", "izquierda"), ("A. Manneh", "4:2", "centro"),
                ("T. Akinsola", "4:3", "derecha"), ("S. Ngoura", "5:1", "centro")]
    _of1074 = {"a": {"formacion": "4-2-3-1", "titulares": [n for n, _, _ in _cas1074], "defensores": 4,
                     "casillas": [{"nombre": n, "grid": g, "carril": c} for n, g, c in _cas1074]}}
    _r1074 = _reh({"equipo": "a", "apertura": {"m1": {"sistema": "4-2-3-1", "xiReferencia": "", "rolesReasignados": [
        "Erick Nunes, mediocampista de origen, de lateral derecho (grid 2:4)",
        "Diakité de central derecho (2:3) junto a Caicedo",
        "Kondo, defensa de oficio, de lateral izquierdo (2:1): el carril izquierdo deja de ser reconvertido",
        "Adaramola, con 2 partidos y ninguna titularidad en la base, de extremo izquierdo (4:1)"]}}}, _of1074)
    check("1074: con la aposición entre comas el rol se lee contra la casilla (Nunes, Kondo y Adaramola; Diakité cuadra)",
          {r["jugador"] for r in _r1074["rolesVsGrid"]} == {"Erick Nunes", "G. Kondo", "T. Adaramola"}
          and sum(m.startswith("rol:") for m in _r1074["motivos"]) == 3, _r1074["rolesVsGrid"])
    # 1075: lo rotulado «Alternativas:» o «En el banco…:» en senalXi no es un cambio anunciado
    _of1075 = {"b": {"formacion": "4-2-3-1", "defensores": 4, "titulares": [
        "David Raya", "Gabriel Magalhães", "M. Ødegaard", "J. Timber", "E. Konsa", "C. Tzolis", "N. Madueke",
        "K. Havertz", "R. Calafiori", "Bruno Guimarães", "D. Rice"]}}
    _r1075 = _reh({"equipo": "b", "apertura": {"m1": {
        "sistema": "4-2-3-1",
        "xiReferencia": "David Raya, Ben White, Ezri Konsa, Gabriel Magalhães, Myles Lewis-Skelly, Declan Rice, "
                        "Mikel Merino, Noni Madueke, Martin Ødegaard, Eberechi Eze, Viktor Gyökeres",
        "senalXi": "Último once de LIGA (Everton, 24/10, ficha con grid). Previas nivel C: futboltotal 31/10 (Raya; "
                   "Calafiori, Konsa, Gabriel, Timber; Rice, Guimarães, Ødegaard; Eze, Madueke, Havertz). Alternativas: "
                   "entra Zubimendi por Rice si no llega; entra Calafiori por Lewis-Skelly; entra Havertz por "
                   "Gyökeres; entra Timber por White; entra Guimarães por Merino.",
        "rolesReasignados": ["Madueke por la derecha en lugar de Saka", "Lewis-Skelly de lateral izquierdo"]}}},
        _of1075)
    _ref1075b = ("G. Napa, Y. Rodríguez, R. Caicedo, R. Arias, E. Ladines, D. Arroyo, J. Ayovi, P. Mancilla, "
                 "P. González, D. Dorregaray, E. Mero")
    _tit1075b = ["G. Napa", "Y. Rodríguez", "E. Ladines", "R. Arias", "E. Mero", "D. Arroyo", "J. Ayovi",
                 "D. Dorregaray", "M. Bolaños", "P. Mancilla", "P. González"]
    _r1075b = _reh({"equipo": "a", "apertura": {"m1": {
        "sistema": "4-3-1-2", "xiReferencia": _ref1075b,
        "senalXi": "XI de referencia = último once oficial. Sin previa publicada: nivel C. En el banco del 25/10: "
                   "Pinos, Laurino, J. Quiñónez, Cabezas, Bolaños y Naula"}}},
        {"a": {"formacion": "4-1-3-2", "defensores": 4, "titulares": _tit1075b}})
    check("1075: las «Alternativas:» no anuncian (Arsenal: cinco titulares nuevos, rehacer) y el banco de la señal tampoco (Bolaños)",
          set(_r1075["ausentesDeLaReferencia"]) == {"J. Timber", "C. Tzolis", "K. Havertz", "R. Calafiori",
                                                     "Bruno Guimarães"} and _r1075["rehacer"]
          and _r1075b["ausentesDeLaReferencia"] == ["M. Bolaños"],
          (_r1075["ausentesDeLaReferencia"], _r1075b["ausentesDeLaReferencia"]))
    # 1157 (Galatasaray–Stuttgart): con el bloque ya marcado por otra cosa, el
    # cambio propio por debajo del corte encabeza los motivos
    _r1157 = _reh({"equipo": "a", "apertura": {"m1": {"sistema": "3-5-2", "xiReferencia": _ref1075b}}},
                  {"a": {"formacion": "4-1-3-2", "defensores": 4, "titulares": _tit1075b}})
    check("1157: el cambio propio (Bolaños) va primero en los motivos cuando el bloque ya se rehace",
          _r1157["rehacer"] and _r1157["motivos"][0].startswith("once propio: M. Bolaños")
          and any(m.startswith("sistema") for m in _r1157["motivos"]), _r1157["motivos"])
    check("1157: sin otro motivo, un ausente solo no pide rehacer",
          not _reh({"equipo": "a", "apertura": {"m1": {"sistema": "4-1-3-2", "xiReferencia": _ref1075b}}},
                   {"a": {"formacion": "4-1-3-2", "defensores": 4, "titulares": _tit1075b}})["rehacer"])
    # 1239 (Botafogo–Atlético MG 1492441): la referencia cuadraba con el once y
    # los duelos del M2 nombraban a cuatro que arrancaron en el banco
    _tit1239a = ["John", "Vitinho", "Barboza", "Cuiabano", "Marçal", "Marlon Freitas", "Gregore",
                 "Savarino", "Artur", "Igor Jesus", "Santiago Rodríguez"]
    _tit1239b = ["Everson", "Natanael", "Lyanco", "Junior Alonso", "Guilherme Arana", "Alan Franco", "Gustavo Scarpa",
                 "Bernard", "Rony", "Hulk", "Dudu"]
    _of1239 = {"a": {"formacion": "4-2-3-1", "defensores": 4, "titulares": _tit1239a,
                     "banca": ["Léo Linck", "Alex Telles", "Montoro", "Ziyech", "Matheus Martins", "Kauã Pascini"]},
               "b": {"formacion": "4-2-3-1", "defensores": 4, "titulares": _tit1239b,
                     "banca": ["Gabriel Delfim", "Igor Gomes", "Cuello", "Rubens"]}}
    _ref1239 = ", ".join(_tit1239a)

    def _b1239(duelos):
        return {"equipo": "a", "apertura": {"m1": {"sistema": "4-2-3-1", "xiReferencia": _ref1239},
                                            "m2": {"duelosCarril": duelos}}}
    _r1239 = _reh(_b1239([
        {"carril": "izquierdo", "duelo": "Alex Telles contra Natanael"},
        {"carril": "derecho", "duelo": "Matheus Martins y Ziyech contra Guilherme Arana"},
        {"carril": "centro", "duelo": "Montoro entre líneas contra Alan Franco"},
        {"carril": "centro", "duelo": "Igor Jesus contra Lyanco y Junior Alonso"}]), _of1239)
    _m1239 = [m for m in _r1239["motivos"] if m.startswith("duelo del M2")]
    check("1239: un protagonista de un duelo del M2 en el banco pide rehacer y el motivo dice «duelo del M2»",
          _r1239["rehacer"] and len(_m1239) == 1
          and all(n in _m1239[0] for n in ("Alex Telles", "Matheus Martins", "Ziyech", "Montoro"))
          and _r1239["ausentesDeLaReferencia"] == [], _r1239["motivos"])
    check("1239: los duelos con titulares, «desde el banco» o del suplente rival como entrada no piden rehacer",
          not _reh(_b1239([{"carril": "izquierdo", "duelo": "Cuiabano contra Natanael"},
                           {"carril": "derecho", "duelo": "Ziyech desde el banco contra Arana"},
                           {"carril": "centro", "duelo": "Igor Jesus contra Lyanco (o Cuello si entra)"}]),
                   _of1239)["rehacer"])
    check("1239: el suplente del RIVAL nombrado en un duelo también pide rehacer",
          any(m.startswith("duelo del M2: Cuello") for m in
              _reh(_b1239([{"carril": "derecho", "duelo": "Savarino contra Cuello"}]), _of1239)["motivos"]))
    # 1390 (Chequia–España 1528961): «Pedro Porro» (titular) casaba con Pedri,
    # del banco, por una letra de la pila, y el duelo pedía rehacer
    _tit1390b = ["Unai Simón", "Pedro Porro", "Le Normand", "Laporte", "Cucurella", "Rodri", "Fabián Ruiz",
                 "Lamine Yamal", "Dani Olmo", "Nico Williams", "Morata"]
    _of1390 = {"a": {"formacion": "4-2-3-1", "defensores": 4, "titulares": _tit1239a, "banca": []},
               "b": {"formacion": "4-3-3", "defensores": 4, "titulares": _tit1390b,
                     "banca": ["Pedri", "Fermín López", "Zubimendi"]}}
    check("1390: «Pedro Porro» en un duelo no nombra a Pedri, del banco; «Pedri» sí",
          not any(m.startswith("duelo del M2") for m in _reh(_b1239(
              [{"carril": "izquierdo", "duelo": "Cuiabano contra Pedro Porro"}]), _of1390)["motivos"])
          and any(m.startswith("duelo del M2: Pedri") for m in _reh(_b1239(
              [{"carril": "centro", "duelo": "Gregore contra Pedri"}]), _of1390)["motivos"]))
    # 1170 (Nacional Asunción): una pieza del M2 que el mismo parte tiene en `fuera`
    from backend.analisis.dtp_cowork import avisos_piezas_fuera
    _dtp1170 = {"bloques": [{"equipo": "a", "apertura": {"m2": {"piezas": [
        {"nombre": "Á. Cardozo Lucena", "rol": "pivote, seguro de atrás", "lado": "foco"},
        {"nombre": "Espínola", "rol": "lateral", "lado": "foco"},
        {"nombre": "I. Valdez", "rol": "segundo palo", "lado": "foco"},
        {"nombre": "R. Insúa", "rol": "ejecutor desde el banco", "lado": "foco"},
        {"nombre": "L. Franco", "rol": "arquero", "lado": "rival"}]}}}]}
    _eq1170 = {"a": {"fuera": [{"nombre": "Cardozo Lucena", "estado": "baja", "motivo": "lesión"},
                               {"nombre": "C. Espínola", "estado": "baja"},
                               {"nombre": "R. Insúa", "estado": "baja"},
                               {"nombre": "I. Valdez", "estado": "duda"}]},
               "b": {"fuera": [{"nombre": "L. Franco", "estado": "baja", "motivo": "roja"}]}}
    _av1170 = avisos_piezas_fuera(_dtp1170, _eq1170, {"a": "Nacional", "b": "San Lorenzo"})
    _txt1170 = " | ".join(a["costara"] for a in _av1170)
    check("1170/1173: las piezas en `fuera` (propia con y sin inicial, la rival y la que entra desde el banco) "
          "avisan; la duda no",
          len(_av1170) == 4 and "Cardozo Lucena" in _txt1170 and "Espínola" in _txt1170 and "L. Franco" in _txt1170
          and "Insúa" in _txt1170 and "Valdez" not in _txt1170, _av1170)
    # 1256 (Fortaleza–Medellín): «D. Moreno» es Didier (convocado) y en `fuera` está Diego (sancionado)
    _dtp1256 = {"bloques": [{"equipo": "a", "apertura": {"m2": {"piezas": [
        {"nombre": "D. Moreno", "rol": "pivote", "lado": "rival"}]}}}]}
    _fz1256 = [{"nombre": "Diego Moreno", "estado": "baja", "motivo": "roja", "jugadorId": 13259}]
    _pl1256 = [{"nombre": "Didier Moreno", "jugadorId": 46804}, {"nombre": "Diego Moreno", "jugadorId": 13259}]
    check("1256: con otro del plantel (otro id) que también es la pieza, no se afirma que esté fuera; sin él, sí",
          avisos_piezas_fuera(_dtp1256, {"b": {"fuera": _fz1256, "plantel": _pl1256}}, {}) == []
          and len(avisos_piezas_fuera(_dtp1256, {"b": {"fuera": _fz1256, "plantel": _pl1256[1:]}}, {})) == 1)
    check("646: sin grid completo no se compara nada",
          _reh(_b646, {"a": {**_of646["a"], "casillas": []}})["rolesVsGrid"] == [])
    from backend.analisis.dtp_cowork import sin_referencia
    check("527: una nota entre paréntesis con «sin dato» no anula el XI de referencia",
          not sin_referencia("A, B, C, D, E, F, G, H, I, J (el undécimo titular no viene en la ficha: sin dato)")
          and sin_referencia("sin XI de referencia") and sin_referencia("(sin dato)"))

    # 997: la apertura previa es la del último partido CON parte (Pokal sin parte en medio)
    from backend.analisis import dtp_cowork as _dc997
    _ant, _ap = _dc997._anteriores, _dc997._apertura_previa
    try:
        _dc997._anteriores = lambda tid, fecha, n: [{"id": 11, "date": "2026-10-28"}, {"id": 10, "date": "2026-10-25"}]
        _dc997._apertura_previa = lambda nombre, fid: {"apertura": {"m1": {}}} if fid == 10 else None
        _r997 = _dc997._apertura_previa_reciente(1, "Bayern", "2026-10-31")
    finally:
        _dc997._anteriores, _dc997._apertura_previa = _ant, _ap
    check("997: con el último partido (copa) sin parte, la apertura previa es la del anterior con parte",
          _r997 and _r997["fixtureId"] == 10, _r997)
    # 1035: y entonces viaja el partido contra el que se valida el cierre (marcador y goles)
    _cc = _dc997._cierre_contra
    try:
        _dc997._anteriores = lambda tid, fecha, n: [
            {"id": 11, "date": "2026-10-27", "home_team_id": 1, "away_team_id": 3, "gh": 0, "ga": 0,
             "home_name": "Libertad", "away_name": "Otro", "liga": "Copa Paraguay"},
            {"id": 10, "date": "2026-10-23", "home_team_id": 2, "away_team_id": 1, "gh": 1, "ga": 2,
             "home_name": "Cerro", "away_name": "Libertad", "liga": "Primera División"}]
        _dc997._apertura_previa = lambda nombre, fid: {"apertura": {"m1": {}}} if fid == 10 else None
        _r1035 = _dc997._apertura_previa_reciente(1, "Libertad", "2026-10-31")
        _dc997._apertura_previa = lambda nombre, fid: {"apertura": {"m1": {}}}
        _r1035b = _dc997._apertura_previa_reciente(1, "Libertad", "2026-10-31")
    finally:
        _dc997._anteriores, _dc997._apertura_previa = _ant, _ap
    _c1035 = (_r1035 or {}).get("cierreContra") or {}
    check("1035: la apertura de un partido anterior al último trae `cierreContra` con ese marcador; la del último no",
          _c1035.get("fixtureId") == 10 and _c1035.get("marcador") == {"favor": 2, "contra": 1}
          and _c1035.get("rival") == "Cerro" and "cierreContra" not in (_r1035b or {}), (_r1035, _r1035b))
    # 966: si el último fue de copa, viaja el último once de LIGA
    import backend.ficha_tactica as _ft966
    _td = _ft966.tactica_de
    try:
        _dc997._anteriores = lambda tid, fecha, n: [{"id": 20, "date": "2026-10-24", "league_id": 88, "liga": "Eredivisie",
                                                     "home_team_id": 1, "away_team_id": 2}]
        _ft966.tactica_de = lambda fid, h, a: {"alineaciones": {"local": {"formacion": "4-2-3-1", "conGrid": True,
                                               "titulares": [{"nombre": "X", "posicion": "G", "carril": ""}]}}}
        _u966 = _dc997._ultimo_de_liga(1, "2026-10-31", {"league_id": 90, "liga": "KNVB Beker", "date": "2026-10-28"})
        _u966b = _dc997._ultimo_de_liga(1, "2026-10-31", {"league_id": 88, "liga": "Eredivisie", "date": "2026-10-28"})
        # 1283 (Man City): el último fue la Champions y hoy es la liga → viaja el de liga;
        # si hoy también es Champions, nada
        _u1283 = _dc997._ultimo_de_liga(1, "2026-10-31", {"league_id": 2, "liga": "UEFA Champions League",
                                                          "date": "2026-10-28"}, fx={"league_id": 39})
        _u1283b = _dc997._ultimo_de_liga(1, "2026-10-31", {"league_id": 2, "liga": "UEFA Champions League",
                                                           "date": "2026-10-28"}, fx={"league_id": 2})
        _u1117 = _dc997._ultimo_de_liga(1, "2026-10-31", {"league_id": 88, "liga": "Eredivisie", "date": "2026-10-28"},
                                        sin_xi=True)
        # 1125: el último (copa) sin once y el de liga con once: `faltan` no dice «M1 sin XI de referencia»
        _dc997._anteriores = lambda tid, fecha, n: (
            [{"id": 30, "date": "2026-10-28", "league_id": 90, "liga": "KNVB Beker", "league_round": "",
              "home_team_id": 1, "away_team_id": 3, "gh": 0, "ga": 0, "home_name": "Foco", "away_name": "Copero"}]
            if fecha > "2026-10-29" else
            [{"id": 20, "date": "2026-10-24", "league_id": 88, "liga": "Eredivisie", "home_team_id": 1, "away_team_id": 2}])
        _ft966.tactica_de = lambda fid, h, a: ({} if fid == 30 else {"alineaciones": {"local": {
            "formacion": "4-2-3-1", "conGrid": True, "titulares": [{"nombre": "X", "posicion": "G", "carril": ""}]}}})
        _orig1125 = (_dc997._apertura_previa_reciente, _dc997.casos_bloque, _dc997.penales_temporada)
        _dc997._apertura_previa_reciente = lambda *a, **k: None
        _dc997.casos_bloque = lambda *a, **k: []
        _dc997.penales_temporada = lambda *a, **k: {}
        try:
            _i1125 = _dc997.insumos_equipo(1, "Foco", {"date": "2026-10-31 18:00:00", "league_round": "Round 9"})
        finally:
            _dc997._apertura_previa_reciente, _dc997.casos_bloque, _dc997.penales_temporada = _orig1125
    finally:
        _dc997._anteriores, _ft966.tactica_de = _ant, _td
    check("1117: el último de liga sin once capturado también trae el último once de liga, con la nota de que no es el del último",
          (_u1117.get("ultimoOnceDeLiga") or {}).get("fixtureId") == 20
          and "NO el del último partido" in _u1117["ultimoOnceDeLiga"]["nota"], _u1117)
    check("1125: con `ultimoOnceDeLiga`, `faltan` dice en qué se apoya el M1, no «M1 sin XI de referencia»",
          (_i1125.get("ultimoOnceDeLiga") or {}).get("fixtureId") == 20
          and not any("M1 sin XI de referencia" in f for f in _i1125["faltan"])
          and any("ultimoOnceDeLiga" in f and "fixture 20" in f for f in _i1125["faltan"]), _i1125.get("faltan"))
    # 1308 (Always Ready–ABB): el bloque del DTP vacío tras un rehacer se avisa en el recibo
    _vac = _dc997.avisos_vacios({"bloques": [
        {"equipo": "a", "apertura": {"m1": {"sistema": "4-4-2"}, "m2": {"restDefense": {"foco": ""}, "posesion": {}}}},
        {"equipo": "b", "apertura": {"m1": {}, "m3Fases": [{"fase": "x"}], "m2": {
            "veredicto": "gana", "restDefense": {"nivelFoco": "fijo"}, "posesion": {"valor": "50"}}}}]},
        {"a": "Local", "b": "Visita"})
    check("1308: DTP-INCOMPLETO para el bloque sin veredicto, rest defense, posesión ni M3; el completo, nada",
          [x["bloque"] for x in _vac] == ["dtp.a"] and _vac[0]["codigo"] == "DTP-INCOMPLETO"
          and "veredicto" in _vac[0]["costara"], _vac)
    # 1504 (Galatasaray–Aston Villa 1635667): veredicto FAVORABLE con las dos ramas NEUTRO
    _nr = {"veredicto": "NEUTRO", "razon": "x"}
    _vr = _dc997.avisos_veredicto_ramas({"bloques": [
        {"equipo": "a", "apertura": {"m2": {"veredicto": "NEUTRO",
                                            "veredictoRamas": {"igualadoOArriba": _nr, "persiguiendo": _nr}}}},
        {"equipo": "b", "apertura": {"m2": {"veredicto": "FAVORABLE",
                                            "veredictoRamas": {"igualadoOArriba": _nr, "persiguiendo": _nr}}}}]},
        {"a": "Galatasaray", "b": "Aston Villa"})
    _vr2 = _dc997.avisos_veredicto_ramas({"bloques": [
        {"equipo": "b", "apertura": {"m2": {"veredicto": "FAVORABLE", "veredictoRamas": {
            "igualadoOArriba": {"veredicto": "FAVORABLE"}, "persiguiendo": _nr}}}},
        {"equipo": "a", "apertura": {"m2": {"veredicto": "", "veredictoRamas": {
            "igualadoOArriba": _nr, "persiguiendo": _nr}}}}]}, {"a": "L", "b": "V"})
    check("1504: M2-VEREDICTO-VS-RAMAS para el único que contradice a sus dos ramas iguales; ramas distintas o "
          "sin único, nada",
          [x["bloque"] for x in _vr] == ["dtp.b"] and _vr[0]["codigo"] == "M2-VEREDICTO-VS-RAMAS"
          and "FAVORABLE" in _vr[0]["costara"] and _vr2 == [], (_vr, _vr2))
    check("1283: con el último partido de Champions y hoy la liga viaja el último once de liga; hoy Champions, nada",
          (_u1283.get("ultimoOnceDeLiga") or {}).get("fixtureId") == 20
          and "internacional" in _u1283["ultimoOnceDeLiga"]["nota"] and _u1283b == {}, (_u1283, _u1283b))
    check("966: con el último partido de copa viaja el último once de liga (4-2-3-1 con grid); de liga, nada",
          (_u966.get("ultimoOnceDeLiga") or {}).get("formacion") == "4-2-3-1" and _u966b == {}, (_u966, _u966b))
    # 1121: «sin penales» no se afirma del año si hay partidos jugados sin eventos (Boca, River 0-1 del 19/04 sin ficha)
    _q, _q1, _ipl1121 = _dc997.saddb.query, _dc997.saddb.query_one, _dc997._ids_plantel
    try:
        _dc997.saddb.query = lambda db, sql, args=(): []
        _dc997._ids_plantel = lambda tid: set()
        _dc997.saddb.query_one = lambda db, sql, args=(): {"n": 26 if "fixture_eventos" in sql else 41}
        _p1121 = _dc997.penales_temporada(451, "2026-11-01 18:00:00")
        _dc997.saddb.query_one = lambda db, sql, args=(): {"n": 26}
        _p1121b = _dc997.penales_temporada(451, "2026-11-01 18:00:00")
    finally:
        _dc997.saddb.query, _dc997.saddb.query_one, _dc997._ids_plantel = _q, _q1, _ipl1121
    check("1121: con 15 de 41 partidos sin eventos, «sin penales» va con la reserva; con todos cubiertos, se afirma",
          _p1121["partidosJugados"] == 41 and "15 de los 41" in _p1121["nota"] and "prensa" in _p1121["nota"]
          and "decilo así" in _p1121b["nota"], (_p1121, _p1121b))
    # 1040: dos «T. Palacios» distintos se separan con el nombre largo (o el id)
    _q = _dc997.saddb.query
    try:
        _dc997.saddb.query = lambda db, sql, args=(): [{"id": 206984, "nombre": "Tiago Palacios"},
                                                       {"id": 311360, "nombre": "Tomás Palacios"}]
        _d1040 = _dc997.desambiguar({206984: "T. Palacios", 311360: "T. Palacios", 5: "J. Uno"})
        _dc997.saddb.query = lambda db, sql, args=(): []
        _d1040b = _dc997.desambiguar({206984: "T. Palacios", 311360: "T. Palacios"})
    finally:
        _dc997.saddb.query = _q
    check("1040: dos jugadores con la misma abreviatura salen con el nombre largo; sin él, con el id; el único no se toca",
          _d1040 == {206984: "Tiago Palacios", 311360: "Tomás Palacios", 5: "J. Uno"}
          and _d1040b == {206984: "T. Palacios (206984)", 311360: "T. Palacios (311360)"}, (_d1040, _d1040b))

    print("\n" + ("TODO OK" if fallos == 0 else f"{fallos} FALLAS"))
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
