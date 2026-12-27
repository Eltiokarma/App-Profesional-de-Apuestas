"""Test de las suspensiones que salen de la base (backend/sanciones.py) — sin red.

Neymar vio la roja directa el 25/10 y el parte del 28/10 lo tenía disponible;
Bryan Castillo (Carabobo) se fue por doble amarilla y la tabla F1 no lo decía;
Vitor Hugo cumplía la 3.ª amarilla en el Brasileirão (incidencias 772, 778 y
835). Este test arma esos casos y sus contrarios: la roja de la liga no
suspende en la copa, el que está en la hoja juega, un conteo parcial no afirma
nada y la amarilla de la doble amarilla no suma al ciclo.

    python -m backend.test_sanciones
"""
import os
import sqlite3
import sys
import tempfile

_TMP = tempfile.mkdtemp(prefix="sad-sanc-")
os.environ["SAD_DATA_DIR"] = _TMP
os.environ.setdefault("SAD_SIN_HILOS", "1")

fallos = 0
SAN, VAS, PAL, CAR, LGU, ATL = 128, 133, 121, 2810, 2813, 1062
BRA, VEN, COPA = 71, 299, 73   # 299 = Venezuela (281 es la Liga 1 de Perú, con regla desde la 1067)


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'OK ' if cond else 'FALLA'} {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))


def montar():
    con = sqlite3.connect(os.path.join(_TMP, "sad.db"))
    con.executescript("""
        CREATE TABLE fixtures (id INTEGER PRIMARY KEY, date TEXT, status_short TEXT, status_long TEXT,
            league_id INTEGER, league_season INTEGER, league_round TEXT,
            home_team_id INTEGER, away_team_id INTEGER);
        CREATE TABLE fixture_eventos (id INTEGER PRIMARY KEY AUTOINCREMENT, fixture_id INTEGER NOT NULL,
            minuto INTEGER, extra INTEGER, tipo TEXT, detalle TEXT, equipo_id INTEGER, jugador TEXT,
            jugador_id INTEGER, asistente TEXT, asistente_id INTEGER);
        CREATE TABLE alineaciones (fixture_id INTEGER, team_id INTEGER, formacion TEXT, entrenador TEXT,
            player_id INTEGER, jugador TEXT, numero INTEGER, posicion TEXT, grid TEXT, titular INTEGER);
    """)
    fx = [
        # Santos: la roja de Neymar el 25/10 (31' amarilla, 45' roja: doble amarilla en la API real; aquí directa)
        (10, "2026-10-18 22:00:00", "FT", BRA, "Regular Season - 30", SAN, ATL),
        (11, "2026-10-25 00:00:00", "FT", BRA, "Regular Season - 31", VAS, SAN),
        (12, "2026-10-28 22:30:00", "NS", BRA, "Regular Season - 32", SAN, PAL),
        # Santos en la COPA después de la roja de la liga: no está suspendido ahí
        (13, "2026-10-27 22:00:00", "NS", COPA, "Round of 16", SAN, VAS),
        # Carabobo: doble amarilla de Castillo al 81'
        (20, "2026-10-25 21:30:00", "FT", VEN, "Clausura - 10", CAR, LGU),
        (21, "2026-10-28 23:30:00", "NS", VEN, "Clausura - 11", CAR, LGU),
        # Atlético-MG: Vitor Hugo, amarillas en 30, 31 y 32 → la 3.ª en el último
        (30, "2026-10-12 22:00:00", "FT", BRA, "Regular Season - 30", ATL, PAL),
        (31, "2026-10-19 22:00:00", "FT", BRA, "Regular Season - 31", PAL, ATL),
        (32, "2026-10-26 22:00:00", "FT", BRA, "Regular Season - 32", ATL, VAS),
        (33, "2026-10-30 22:00:00", "NS", BRA, "Regular Season - 33", VAS, ATL),
    ]
    con.executemany("INSERT INTO fixtures VALUES (?,?,?,'',?,2026,?,?,?)", fx)
    ev = [
        (10, 60, "Card", "Yellow Card", SAN, "Neymar", 276),
        (11, 45, "Card", "Red Card", SAN, "Neymar", 276),
        (11, 89, "Card", "Yellow Card", SAN, "João Schmidt", 32901),
        (20, 70, "Card", "Yellow Card", CAR, "Bryan Castillo", 52722),
        (20, 81, "Card", "Red Card", CAR, "Bryan Castillo", 52722),
        (20, 35, "Card", "Yellow Card", CAR, "Alexander González", 2441),
        (30, 20, "Card", "Yellow Card", ATL, "Vitor Hugo", 30398),
        (31, 33, "Card", "Yellow Card", ATL, "Vitor Hugo", 30398),
        (32, 70, "Card", "Yellow Card", ATL, "Vitor Hugo", 30398),
        # Arroyo: dos amarillas, una de ellas en el último: no completa el ciclo de 3
        (31, 10, "Card", "Yellow Card", ATL, "K. Arroyo", 414405),
        (32, 15, "Card", "Yellow Card", ATL, "K. Arroyo", 414405),
        # Hulk: amarilla + roja en el 31 (doble amarilla) y amarilla en el 32: la del 31 no suma
        (30, 50, "Card", "Yellow Card", ATL, "Hulk", 10),
        (31, 60, "Card", "Yellow Card", ATL, "Hulk", 10),
        (31, 80, "Card", "Red Card", ATL, "Hulk", 10),
        (32, 80, "Card", "Yellow Card", ATL, "Hulk", 10),
    ]
    con.executemany("INSERT INTO fixture_eventos (fixture_id, minuto, tipo, detalle, equipo_id, jugador, jugador_id) "
                    "VALUES (?,?,?,?,?,?,?)", ev)
    con.commit()
    return con


con = montar()
from backend import sanciones  # noqa: E402

s12 = sanciones.de_fixture(12)
n12 = {x["jugadorId"]: x for x in s12["a"]["sancionados"]}
check("772: Neymar, roja en el último partido de la liga, se pierde el siguiente de la liga",
      276 in n12 and n12[276]["tipo"] == "roja" and n12[276]["partido"] == 11, s12)
check("…con la advertencia de que una roja directa puede valer más fechas", "más fechas" in n12[276]["detalle"])
check("…y la amarilla suelta de Schmidt no suspende", 32901 not in n12)
check("la roja de la LIGA no suspende en la COPA", not sanciones.de_fixture(13)["a"]["sancionados"])

s21 = sanciones.de_fixture(21)
n21 = {x["jugadorId"]: x for x in s21["a"]["sancionados"]}
check("778: Castillo, doble amarilla (amarilla 70' + roja 81'), se pierde el siguiente",
      52722 in n21 and n21[52722]["tipo"] == "doble_amarilla", s21)
check("Venezuela sin regla de amarillas conocida: no infiere ciclos", s21["a"]["regla"] is None
      and len(n21) == 1)

s33 = sanciones.de_fixture(33)
n33 = {x["jugadorId"]: x for x in s33["b"]["sancionados"]}
check("835: Vitor Hugo, 3.ª amarilla en el Brasileirão (cada 3), se pierde el siguiente",
      30398 in n33 and n33[30398]["tipo"] == "amarillas" and n33[30398]["amarillas"] == 3, s33)
check("Arroyo con 2 amarillas no está sancionado", 414405 not in n33)
check("la amarilla de la doble amarilla no suma al ciclo (Hulk 2, no 3)",
      10 not in n33 and next(a["amarillas"] for a in s33["b"]["amarillas"] if a["jugadorId"] == 10) == 2,
      s33["b"]["amarillas"])
check("la regla de la competición viaja", "cada 3" in (s33["b"]["regla"] or ""))

# conteo parcial: sin los eventos de un partido de la temporada no se afirma un ciclo
con.execute("DELETE FROM fixture_eventos WHERE fixture_id=30")
con.commit()
s33p = sanciones.de_fixture(33)
check("con un partido sin eventos, el ciclo de amarillas no se infiere (conteoParcial)",
      not any(x["tipo"] == "amarillas" for x in s33p["b"]["sancionados"]) and s33p["b"]["conteoParcial"], s33p["b"])
con.execute("INSERT INTO fixture_eventos (fixture_id, minuto, tipo, detalle, equipo_id, jugador, jugador_id) "
            "VALUES (30, 20, 'Card', 'Yellow Card', ?, 'Vitor Hugo', 30398)", (ATL,))
con.commit()

# 1313 (Samsunspor): una amarilla sin jugador no se suma a nadie y se dice
con.execute("INSERT INTO fixture_eventos (fixture_id, minuto, tipo, detalle, equipo_id, jugador, jugador_id) "
            "VALUES (32, 96, 'Card', 'Yellow Card', ?, NULL, NULL)", (ATL,))
con.commit()
s33j = sanciones.de_fixture(33)
check("1313: la amarilla sin jugador no suma a nadie y viaja en `sinJugador`",
      "sinJugador" in s33j["b"] and "1 amarilla" in s33j["b"]["sinJugador"]
      and all(a["nombre"] for a in s33j["b"]["amarillas"]), s33j["b"])
con.execute("DELETE FROM fixture_eventos WHERE fixture_id=32 AND minuto=96")
con.commit()

# 1224 (Kortrijk, M. Fofana 551229 en los eventos y 515771 en la hoja): la
# amarilla con otro id es del jugador de la hoja de ese partido
con.execute("UPDATE fixture_eventos SET jugador_id=99398 WHERE fixture_id=30 AND jugador_id=30398")
con.execute("INSERT INTO alineaciones VALUES (30, ?, '4-4-2', 'DT', 30398, 'Vitor Hugo', 3, 'D', '2:2', 1)", (ATL,))
con.commit()
n33i = {x["jugadorId"]: x for x in sanciones.de_fixture(33)["b"]["sancionados"]}
check("1224: la amarilla con otro id en el evento suma al jugador de la hoja (3.ª, sancionado)",
      30398 in n33i and n33i[30398]["amarillas"] == 3 and 99398 not in n33i, n33i)
con.execute("UPDATE fixture_eventos SET jugador_id=30398 WHERE fixture_id=30 AND jugador_id=99398")
con.execute("DELETE FROM alineaciones WHERE fixture_id=30")
con.commit()

# la hoja de ESTE partido manda: Neymar en el once → no estaba suspendido
con.execute("INSERT INTO alineaciones VALUES (12, ?, '4-3-3', 'DT', 276, 'Neymar', 10, 'F', '4:2', 1)", (SAN,))
con.commit()
check("en la hoja del partido: juega, no se infiere sanción",
      not any(x["jugadorId"] == 276 for x in sanciones.de_fixture(12)["a"]["sancionados"]))
con.execute("DELETE FROM alineaciones")
con.commit()

# la tabla F1 lleva la sanción en la fila y la lista del lado
from backend.analisis import f1_base  # noqa: E402
t = {"candidatos": [{"jugadorId": 276, "nombre": "Neymar"}, {"jugadorId": 32901, "nombre": "João Schmidt"}]}
t = f1_base._con_sanciones(t, sanciones.de_fixture(12)["a"])
check("F1: la fila del sancionado lleva `sancion` y el lado `sancionados`",
      t["candidatos"][0].get("sancion", {}).get("tipo") == "roja" and len(t["sancionados"]) == 1
      and "sancion" not in t["candidatos"][1], t)
check("F1: cada fila lleva sus amarillas en la competición", t["candidatos"][1].get("amarillasEnLaCompeticion") == 1)

# la alerta del parte
fx12 = {"id": 12}
parte = {"equipos": {"a": {"fuera": [], "bloques": {}}, "b": {"fuera": [], "bloques": {}}}}
al = f1_base.alertas_sancion(parte, fx12, {"a": "Santos", "b": "Palmeiras"})
check("SANCION-SIN-DECLARAR: Neymar sancionado y fuera de `fuera`",
      len(al) == 1 and al[0]["codigo"] == "SANCION-SIN-DECLARAR" and "Neymar" in al[0]["detalle"], al)
parte["equipos"]["a"]["fuera"] = [{"nombre": "Neymar", "estado": "baja", "motivo": "sanción", "jugadorId": 276}]
check("declarado en `fuera`: no suena", not f1_base.alertas_sancion(parte, fx12, {"a": "Santos", "b": "Palmeiras"}))
parte["equipos"]["a"]["fuera"] = []
parte["equipos"]["a"]["bloques"] = {"F": {"nota": "Neymar juega: la sanción se apeló y el tribunal la suspendió"}}
check("la nota que trata la sanción: no suena",
      not f1_base.alertas_sancion(parte, fx12, {"a": "Santos", "b": "Palmeiras"}))

# 1615 (ABB–Mineros Potosí 1656987): el sancionado que es el DT del parte no va en `fuera`
_s1615 = {"a": {"sancionados": []}, "b": {"sancionados": [
    {"jugadorId": None, "nombre": "Alberto Illanes", "tipo": "roja", "fecha": "2026-12-16",
     "detalle": "roja directa al 31' el 2026-12-16"}]}}
_p1615 = {"equipos": {"a": {"fuera": []}, "b": {"fuera": [], "dt": {"nombre": "A. Illanes"}}}}
_a1615 = f1_base.alertas_sancion(_p1615, {"id": 1}, {"a": "ABB", "b": "Mineros"}, _s1615)
_p1615b = {"equipos": {"a": {"fuera": []}, "b": {"fuera": [], "dt": {
    "nombre": "Alberto Illanes", "banco": {"motivo": "suspendido", "nombre": "su ayudante", "fuente": "prensa"}}}}}
_p1615c = {"equipos": {"a": {"fuera": []}, "b": {"fuera": [], "dt": {"nombre": "Otro Señor"}}}}
_c1615 = f1_base.alertas_sancion(_p1615c, {"id": 1}, {"a": "ABB", "b": "Mineros"}, _s1615)
check("1615: el DT sancionado pide `dt.banco`, no `fuera`; con el banco declarado no suena; "
      "si no es el DT del parte, sigue pidiendo `fuera`",
      len(_a1615) == 1 and _a1615[0].get("esDt") and "dt.banco" in _a1615[0]["detalle"]
      and f1_base.alertas_sancion(_p1615b, {"id": 1}, {"a": "ABB", "b": "Mineros"}, _s1615) == []
      and len(_c1615) == 1 and not _c1615[0].get("esDt") and "`fuera`" in _c1615[0]["detalle"], (_a1615, _c1615))

# el ejecutor de penales sancionado baja al final de la lista del DTP (772)
from backend.analisis import dtp_cowork  # noqa: E402
lados = {"a": {"penales": {"ejecutores": [{"nombre": "Neymar da Silva Santos Júnior", "jugadorId": 276,
                                           "convertidos": 3, "errados": 0},
                                          {"nombre": "J. Schmidt", "jugadorId": 32901, "convertidos": 1,
                                           "errados": 0}], "nota": "x"}},
         "b": {"penales": {"ejecutores": [], "nota": "y"}}}
dtp_cowork._ejecutor_sancionado(12, lados)
_ej = lados["a"]["penales"]["ejecutores"]
check("772: el ejecutor sancionado (Neymar) lleva `sancionado` y baja al final; la nota lo dice",
      _ej[0]["jugadorId"] == 32901 and "sancionado" in _ej[1] and "sancionados para este partido"
      in lados["a"]["penales"]["nota"], lados)

# ── EL ESCANEO PREVENTIVO (backend/analisis/escaneo.py) ─────────────────────
from datetime import datetime, timezone  # noqa: E402
from backend.analisis import escaneo  # noqa: E402
con.executescript("""
    CREATE TABLE teams (id INTEGER PRIMARY KEY, name TEXT);
    CREATE TABLE alineaciones_versiones (fixture_id INTEGER, team_id INTEGER, formacion TEXT, capturada_en TEXT);
""")
con.executemany("INSERT INTO teams VALUES (?,?)", [(SAN, "Santos"), (VAS, "Vasco"), (PAL, "Palmeiras"),
                (CAR, "Carabobo"), (LGU, "La Guaira"), (ATL, "Atlético-MG")])
con.commit()
check("escaneo: dos filas con el mismo jugador en la tabla F1 son un hallazgo (y las fundidas no)",
      escaneo._duplicados([{"jugadorId": 1, "nombre": "Y. Guzmán"}, {"jugadorId": 2, "nombre": "Y. Guzman"},
                           {"jugadorId": 3, "nombre": "J. Peña", "idsAlternos": [4]},
                           {"jugadorId": 4, "nombre": "J. Pena"}]) == ["«Y. Guzmán» 1 y «Y. Guzman» 2"])
_ahora = datetime(2026, 10, 28, 12, 0, tzinfo=timezone.utc)
# 887 (31/10/2026): lo marcado `posibleMismoQue` ya está cubierto y dos ids que
# compartieron una hoja son dos personas (los dos «T. Palacios» de Estudiantes)
_dos = [{"jugadorId": 311360, "nombre": "T. Palacios"}, {"jugadorId": 206984, "nombre": "T. Palacios"}]
check("887: dos homónimos que compartieron una hoja no son un hallazgo; sin esa prueba, sí",
      escaneo._duplicados(_dos, lambda a, b: True) == [] and len(escaneo._duplicados(_dos, lambda a, b: False)) == 1)
check("887: el par marcado posibleMismoQue por la tabla F1 ya está cubierto",
      escaneo._duplicados([{**_dos[0], "posibleMismoQue": 206984}, {**_dos[1], "posibleMismoQue": 311360}],
                          lambda a, b: False) == [])
_pre = escaneo._pre({"fixtureId": 12, "partido": "Santos vs Palmeiras", "fecha": "2026-10-28", "hora": "22:30",
                     "equipoA": "Santos", "equipoB": "Palmeiras", "conflicto": "Santos también juega el 28/10",
                     "dt": {"a": {"nombre": "X", "fiable": True}, "b": None}}, _ahora)
_ch = {(h["chequeo"], h.get("lado")) for h in _pre}
check("escaneo: el sancionado, el DT sin confirmar y el doble partido salen como hallazgos",
      ("sancion", "a") in _ch and ("dt-sin-confirmar", "b") in _ch and ("dos-partidos", None) in _ch
      and ("dt-sin-confirmar", "a") not in _ch, _pre)
# 1443 (18/11/2026): sin la hoja del último partido del equipo, el banco
# probable lee la anterior (De Miguel, Tenerife). Santos jugó el 11 (25/10) y su
# hoja no está; con la hoja capturada no suena. Informativo: no se deposita.
check("1443: `ultima-sin-hoja` suena para el equipo sin la hoja de su último partido, con el fixture",
      escaneo.CHEQUEOS["ultima-sin-hoja"].get("informativo") and ("ultima-sin-hoja", "a") in _ch
      and any(h["chequeo"] == "ultima-sin-hoja" and "fixture 11 " in h["detalle"] for h in _pre), _pre)
con.execute("INSERT INTO alineaciones VALUES (11, ?, '4-3-3', 'DT', 276, 'Neymar', 10, 'F', NULL, 1)", (SAN,))
con.commit()
_ch1443 = {(h["chequeo"], h.get("lado")) for h in escaneo._pre(
    {"fixtureId": 12, "partido": "Santos vs Palmeiras", "fecha": "2026-10-28", "hora": "22:30",
     "equipoA": "Santos", "equipoB": "Palmeiras"}, _ahora)}
con.execute("DELETE FROM alineaciones WHERE fixture_id=11")
con.commit()
check("1443: con la hoja del último partido capturada, `ultima-sin-hoja` no suena",
      ("ultima-sin-hoja", "a") not in _ch1443, _ch1443)
# 1255: sin cuota es hallazgo solo cuando el refresco (<= SAD_REFRESCO_VENTANA_HORAS) ya pasó
con.execute("CREATE TABLE IF NOT EXISTS odds_history (fixture_id INTEGER, captured_at TEXT)")
con.commit()
_c7 = {h["chequeo"] for h in escaneo._pre({"fixtureId": 13, "partido": "Fortaleza vs Medellín", "fecha": "2026-10-28",
                                          "hora": "19:30", "equipoA": "Fortaleza", "equipoB": "Medellín"}, _ahora)}
_c4 = {h["chequeo"] for h in escaneo._pre({"fixtureId": 13, "partido": "Fortaleza vs Medellín", "fecha": "2026-10-28",
                                          "hora": "16:00", "equipoA": "Fortaleza", "equipoB": "Medellín"}, _ahora)}
from backend import app as _app  # noqa: E402
check("1255: a 7,5 h el refresco de cuotas todavía no lo pidió (no es hallazgo); a 4 h sin cuota, sí",
      "sin-cuotas" not in _c7 and "sin-cuotas" in _c4
      and escaneo.HORAS_CUOTAS < int(_app.REFRESCO_VENTANA_H), (_c7, _c4, escaneo.HORAS_CUOTAS))
# 1333: el clásico con estadio compartido es un chequeo INFORMATIVO (no se deposita);
# sin la sede en la base (esta no tiene venue_id) no se afirma
# 1472 (21/11/2026): `juntos` es una consulta a la base por par; solo se pregunta
# para el par cuyos nombres casan (antes, para todos los pares del plantel)
_pares1472 = []
_dup1472 = escaneo._duplicados([{"jugadorId": 1, "nombre": "Y. Guzmán"}, {"jugadorId": 2, "nombre": "Y. Guzman"},
                                {"jugadorId": 3, "nombre": "K. Silva"}, {"jugadorId": 4, "nombre": "N. Pérez"}],
                               lambda a, b: _pares1472.append((a, b)) or False)
check("1472: _duplicados consulta `juntos` solo para el par que casa por nombre, y el hallazgo es el mismo",
      _pares1472 == [(1, 2)] and len(_dup1472) == 1, (_pares1472, _dup1472))
check("prevención 18/12: `sin-cuotas` es informativo (familia #318, dato_api por la decisión de la #1379) "
      "y la falla general la grita el latido",
      escaneo.CHEQUEOS["sin-cuotas"].get("informativo") is True
      and "cuotasPrepartido" in open("backend/analisis/parte.py", encoding="utf-8").read())
check("prevención 21/11: `ficha-sin-eventos` es informativo (familia #94, dato_api por la decisión de la #1379)",
      escaneo.CHEQUEOS["ficha-sin-eventos"].get("informativo") is True)
check("1333: `sede-compartida` es informativo y sin la sede en la base no suena",
      escaneo.CHEQUEOS["sede-compartida"].get("informativo") and ("sede-compartida", None) not in _ch)
from backend.analisis import ventana_nivel as _vn  # noqa: E402
_sc = _vn.sede_compartida
try:
    _vn.sede_compartida = lambda h, a, antes: "Estadio Víctor Agustín Ugarte" if (h, a) == (SAN, PAL) else None
    _h1333 = [h for h in escaneo._pre({"fixtureId": 12, "partido": "Santos vs Palmeiras", "fecha": "2026-10-28",
                                       "hora": "22:30", "equipoA": "Santos", "equipoB": "Palmeiras"}, _ahora)
              if h["chequeo"] == "sede-compartida"]
finally:
    _vn.sede_compartida = _sc
check("1333: con la sede compartida, el escaneo lo dice una vez por partido (sin lado) con el estadio",
      len(_h1333) == 1 and "Ugarte" in _h1333[0]["detalle"] and "lado" not in _h1333[0], _h1333)
# jugados: el 11 con parte, sin ninguna versión del once antes del pitazo y con eventos
from backend.analisis import parte as _parte  # noqa: E402
with _parte._conectar() as _c:
    _c.execute("INSERT INTO parte_cowork (fixture_id, fecha, parte_json, creado_en, actualizado_en) "
               "VALUES (11, '2026-10-25', '{}', '2026-10-24', '2026-10-24')")
    _c.execute("INSERT INTO parte_cowork (fixture_id, fecha, parte_json, creado_en, actualizado_en) "
               "VALUES (20, '2026-10-25', '{}', '2026-10-24', '2026-10-24')")
con.executemany("INSERT INTO alineaciones_versiones VALUES (20, ?, '4-4-2', '2026-10-25 21:00:00')", [(CAR,), (LGU,)])
con.commit()
_post, _n = escaneo._post(72, datetime(2026, 10, 26, 12, 0, tzinfo=timezone.utc))
_cp = {(h["chequeo"], h["fixtureId"]) for h in _post}
check("escaneo: partido con parte jugado sin once antes del pitazo → once-tarde (y el que lo tuvo, no)",
      ("once-tarde", 11) in _cp and ("once-tarde", 20) not in _cp and _n == 2, (_post, _n))
# 953/941: si la ficha post-partido se selló SIN alineaciones (la API no las dio
# nunca: Copa del Rey con clubes de Tercera), no es un once tarde
con.execute("CREATE TABLE IF NOT EXISTS fichas_meta (fixture_id INTEGER PRIMARY KEY, capturado_en TEXT, "
            "alineaciones INTEGER, eventos INTEGER, stats INTEGER)")
con.execute("INSERT OR REPLACE INTO fichas_meta VALUES (11, '2026-10-26 03:00:00', 0, 12, 0)")
con.commit()
_post2, _ = escaneo._post(72, datetime(2026, 10, 26, 12, 0, tzinfo=timezone.utc))
check("953: con la ficha sellada sin alineaciones el partido no sale como once-tarde",
      ("once-tarde", 11) not in {(h["chequeo"], h["fixtureId"]) for h in _post2}, _post2)
# 1231 (05/11/2026, Cúcuta–Santa Fe): la primera versión del once llegó DENTRO de
# la ventana tardía del ciclo en vivo (el ciclo lo pedía y la API lo publicó
# después del pitazo): causa decidida, no hallazgo. Horas después, sí.
from backend.ingesta.en_vivo import XI_VENTANA_TARDE_MIN as _VT  # noqa: E402
with _parte._conectar() as _c:
    for _fx in (9031, 9032):
        _c.execute("INSERT INTO parte_cowork (fixture_id, fecha, parte_json, creado_en, actualizado_en) "
                   "VALUES (?, '2026-10-25', '{}', '2026-10-24', '2026-10-24')", (_fx,))
_base_fx = con.execute("SELECT * FROM fixtures WHERE id=11").fetchone()
_cols = [d[0] for d in con.execute("SELECT * FROM fixtures LIMIT 0").description]
for _fx in (9031, 9032):
    con.execute(f"INSERT INTO fixtures ({','.join(_cols)}) VALUES ({','.join('?' * len(_cols))})",
                [(_fx if c == "id" else _base_fx[i]) for i, c in enumerate(_cols)])
_pit = datetime.strptime(str(_base_fx[_cols.index("date")])[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S")
from datetime import timedelta as _td  # noqa: E402
# las dos con la ficha post-partido sellada CON alineaciones (1248: sin sellar no se juzga)
con.executemany("INSERT OR REPLACE INTO fichas_meta VALUES (?, '2026-10-26 03:00:00', 22, 12, 1)", [(9031,), (9032,)])
for _eq in (CAR, LGU):
    con.execute("INSERT INTO alineaciones_versiones VALUES (9031, ?, '4-3-3', ?)",
                (_eq, (_pit + _td(minutes=_VT - 10)).strftime("%Y-%m-%d %H:%M:%S")))
    con.execute("INSERT INTO alineaciones_versiones VALUES (9032, ?, '4-3-3', ?)",
                (_eq, (_pit + _td(hours=4)).strftime("%Y-%m-%d %H:%M:%S")))
con.commit()
_post3, _ = escaneo._post(72, datetime(2026, 10, 26, 12, 0, tzinfo=timezone.utc))
_cp3 = {(h["chequeo"], h["fixtureId"]) for h in _post3}
check("1231: el once que la API publicó en la ventana tardía del ciclo no es once-tarde; el de horas después, sí",
      ("once-tarde", 9031) not in _cp3 and ("once-tarde", 9032) in _cp3, _post3)
# 1624 (La Louvière–Beveren 1558723, 26/12/2026): la hoja del local antes del pitazo
# y la del visitante recién con la ficha post-partido es once-tarde, no «lo tuvo»;
# con el visitante en la ventana tardía del ciclo, la causa decidida (1231)
with _parte._conectar() as _c:
    for _fx in (9061, 9062):
        _c.execute("INSERT INTO parte_cowork (fixture_id, fecha, parte_json, creado_en, actualizado_en) "
                   "VALUES (?, '2026-10-25', '{}', '2026-10-24', '2026-10-24')", (_fx,))
for _fx, _tarde in ((9061, _td(hours=4)), (9062, _td(minutes=_VT - 10))):
    con.execute(f"INSERT INTO fixtures ({','.join(_cols)}) VALUES ({','.join('?' * len(_cols))})",
                [(_fx if c == "id" else _base_fx[i]) for i, c in enumerate(_cols)])
    con.execute("INSERT OR REPLACE INTO fichas_meta VALUES (?, '2026-10-26 03:00:00', 22, 12, 1)", (_fx,))
    con.execute("INSERT INTO alineaciones_versiones VALUES (?, ?, '3-4-3', ?)",
                (_fx, CAR, (_pit - _td(minutes=28)).strftime("%Y-%m-%d %H:%M:%S")))
    con.execute("INSERT INTO alineaciones_versiones VALUES (?, ?, '4-3-3', ?)",
                (_fx, LGU, (_pit + _tarde).strftime("%Y-%m-%d %H:%M:%S")))
con.commit()
_cp1624 = {(h["chequeo"], h["fixtureId"]) for h in escaneo._post(72, datetime(2026, 10, 26, 12, 0, tzinfo=timezone.utc))[0]}
check("1624: media hoja antes del pitazo y la otra con la ficha post-partido → once-tarde; en la ventana tardía, no",
      ("once-tarde", 9061) in _cp1624 and ("once-tarde", 9062) not in _cp1624, _cp1624)
# 1248 (Bolívar–Real Potosí): con la ficha post-partido sin sellar no se juzga el once
with _parte._conectar() as _c:
    _c.execute("INSERT INTO parte_cowork (fixture_id, fecha, parte_json, creado_en, actualizado_en) "
               "VALUES (9033, '2026-10-25', '{}', '2026-10-24', '2026-10-24')")
con.execute(f"INSERT INTO fixtures ({','.join(_cols)}) VALUES ({','.join('?' * len(_cols))})",
            [(9033 if c == "id" else _base_fx[i]) for i, c in enumerate(_cols)])
con.commit()
_post4, _ = escaneo._post(72, datetime(2026, 10, 26, 12, 0, tzinfo=timezone.utc))
check("1248: sin la ficha post-partido sellada el once-tarde no se juzga (nunca publicado y tarde no se distinguen)",
      ("once-tarde", 9033) not in {(h["chequeo"], h["fixtureId"]) for h in _post4}
      and ("once-tarde", 9032) in {(h["chequeo"], h["fixtureId"]) for h in _post4}, _post4)
# 22/11/2026 (#1492): con el plan agotado ese día antes del pitazo, el hallazgo
# dice la causa (antes había que cruzarlo a mano con el latido)
_pa = _parte.presupuesto_api
_dia9032 = str(_base_fx[_cols.index("date")])[:10]
_parte.presupuesto_api = lambda: {"hoy": None, "ayer": {"dia": _dia9032, "agotadoEn": f"{_dia9032}T00:00:00Z",
                                                       "agotadoEnLima": "19:00"}}
try:
    _post5, _ = escaneo._post(72, datetime(2026, 10, 26, 12, 0, tzinfo=timezone.utc))
finally:
    _parte.presupuesto_api = _pa
_h5 = [h for h in _post5 if h["chequeo"] == "once-tarde" and h["fixtureId"] == 9032]
check("1492: once-tarde con el plan agotado antes del pitazo dice la causa; sin plan agotado, no",
      _h5 and "plan de API-Football estaba agotado" in _h5[0]["detalle"]
      and all("agotado" not in h["detalle"] for h in _post4 if h["chequeo"] == "once-tarde"), (_h5, _post4))
# 27/11/2026 (#1515, León–Cruz Azul y Pachuca–Chivas): el once-tarde dice qué
# hizo el ciclo en vivo con el once (último intento de xi_intentos). Pedido hasta
# el pitazo o después sin que la API lo diera: causa decidida (1072, 1081, 1145),
# no hallazgo. Último pedido antes del pitazo o ninguno: hallazgo, con la causa.
con.execute("CREATE TABLE IF NOT EXISTS xi_intentos (fixture_id INTEGER PRIMARY KEY, intentada_en TEXT NOT NULL, "
            "con_datos INTEGER NOT NULL DEFAULT 0)")
con.execute("INSERT OR REPLACE INTO xi_intentos VALUES (9032, ?, 0)",
            ((_pit + _td(minutes=_VT - 5)).strftime("%Y-%m-%d %H:%M:%S.%f"),))
con.commit()
_post6, _ = escaneo._post(72, datetime(2026, 10, 26, 12, 0, tzinfo=timezone.utc))
check("1515: el once que el ciclo pidió hasta después del pitazo sin datos de la API no es once-tarde",
      ("once-tarde", 9032) not in {(h["chequeo"], h["fixtureId"]) for h in _post6}, _post6)
con.execute("INSERT OR REPLACE INTO xi_intentos VALUES (9032, ?, 0)",
            ((_pit - _td(minutes=60)).strftime("%Y-%m-%d %H:%M:%S.%f"),))
con.commit()
_post7, _ = escaneo._post(72, datetime(2026, 10, 26, 12, 0, tzinfo=timezone.utc))
_h7 = [h for h in _post7 if h["chequeo"] == "once-tarde" and h["fixtureId"] == 9032]
con.execute("DELETE FROM xi_intentos WHERE fixture_id=9032")
con.commit()
_post8, _ = escaneo._post(72, datetime(2026, 10, 26, 12, 0, tzinfo=timezone.utc))
_h8 = [h for h in _post8 if h["chequeo"] == "once-tarde" and h["fixtureId"] == 9032]
check("1515: el último pedido antes del pitazo es once-tarde y lo dice; sin ningún pedido, también",
      _h7 and "antes del pitazo" in _h7[0]["detalle"] and _h8 and "no lo pidió nunca" in _h8[0]["detalle"],
      (_h7, _h8))
# 09/12/2026 (mantenimiento, DEUDA: Willem II–Feyenoord 1552251, Barcelona–Celta
# 1570476 y Napoli–Lecce 1550225 cerraron el 05/12 con EFE-RECOMPUTO-PENDIENTE
# sonando): un parte jugado con la alerta del recómputo y el once de ese lado a
# tiempo es `recomputo-sin-atender`; con el once a minutos del pitazo, no.
_pit1570476 = datetime(2026, 12, 5, 20, 0)
_d1570476 = {"xi": {"a": {"capturadoEn": "2026-12-05 19:39:10"}, "b": {"capturadoEn": "2026-12-05 19:52:00"}},
             "alertas": [{"codigo": "EFE-RECOMPUTO-PENDIENTE", "equipo": "a",
                          "detalle": "Titulares fijos que no arrancan y el parte no declaró: Gerard Martín, Pedri"},
                         {"codigo": "EFE-RECOMPUTO-PENDIENTE", "equipo": "b", "detalle": "once tarde"},
                         {"codigo": "DTP-REHACER", "equipo": "a", "detalle": "otra"}]}
_hr = escaneo._recomputo_sin_atender({"fixtureId": 1570476, "partido": "Barcelona vs Celta Vigo"},
                                     _d1570476, _pit1570476)
check("09/12: EFE-RECOMPUTO-PENDIENTE con el once 20 min antes → recomputo-sin-atender (el de 8 min, no)",
      [(h["chequeo"], h["lado"]) for h in _hr] == [("recomputo-sin-atender", "a")]
      and "20 min antes" in _hr[0]["detalle"] and "Pedri" in _hr[0]["detalle"]
      and not escaneo.CHEQUEOS["recomputo-sin-atender"].get("informativo"), _hr)
check("09/12: sin la alerta, o sin hora del once, no hay recomputo-sin-atender",
      escaneo._recomputo_sin_atender({"fixtureId": 1}, {"xi": {"a": {}}, "alertas": [
          {"codigo": "EFE-RECOMPUTO-PENDIENTE", "equipo": "a"}]}, _pit1570476) == []
      and escaneo._recomputo_sin_atender({"fixtureId": 1}, {"xi": _d1570476["xi"], "alertas": []},
                                         _pit1570476) == [])
# 17/12/2026 (mantenimiento, prevención; #1576, #1583 y #1586, las tres
# `por_diseno`): Cádiz–Sporting (1654374), once a las 17:31 y el rehacer
# re-depositó a las 17:50 con el tope encima, sin el EFE y diciéndolo en notas.
# El lado con un depósito posterior al once antes del pitazo NO se marca; el
# depósito anterior al once (el rehacer que no corrió) sí.
_pit1654374 = datetime(2026, 12, 17, 18, 0)
_d1654374 = {"xi": {"a": {"capturadoEn": "2026-12-17 17:31:00"}, "b": {"capturadoEn": "2026-12-17 17:31:00"}},
             "alertas": [{"codigo": "EFE-RECOMPUTO-PENDIENTE", "equipo": "a", "detalle": "Javi Castro"},
                         {"codigo": "EFE-RECOMPUTO-PENDIENTE", "equipo": "b", "detalle": "Rubén Yáñez"}]}
_item1654374 = {"fixtureId": 1654374, "partido": "Cadiz vs Sporting Gijon"}
_rehecho = escaneo._recomputo_sin_atender(_item1654374, {**_d1654374, "depositoPrevioEn": "2026-12-17 17:50:12"},
                                          _pit1654374)
_sin_rehacer = escaneo._recomputo_sin_atender(_item1654374, {**_d1654374, "depositoPrevioEn": "2026-12-17 15:04:03"},
                                              _pit1654374)
check("#1586: el rehacer que depositó con el once en mano no es recomputo-sin-atender; el que no corrió, sí",
      _rehecho == [] and [h["lado"] for h in _sin_rehacer] == ["a", "b"], (_rehecho, _sin_rehacer))
# #1607 (19/12/2026, Châteaubriant–Brest 1653652): once a las 16:44 UTC (11:44 Lima), pitazo 17:00;
# el disparo de las 11:52 dejaba 3 min hasta la hora tope: sin disparo útil no se marca, como
# `momento_rehacer` (tardío para la grilla). Lo mismo el once de las 09:10 Lima para las 09:30 (#1594)
_d1607 = {"xi": {"b": {"capturadoEn": "2026-12-19 16:44:18"}},
          "alertas": [{"codigo": "EFE-RECOMPUTO-PENDIENTE", "equipo": "b", "detalle": "Zogbe, Lloris, Locko"}]}
_d1575259 = {"xi": {"b": {"capturadoEn": "2026-12-19 14:10:00"}},
             "alertas": [{"codigo": "EFE-RECOMPUTO-PENDIENTE", "equipo": "b", "detalle": "Atubolu"}]}
check("#1607: el once sin ningún disparo útil antes de la hora tope no es recomputo-sin-atender",
      escaneo._recomputo_sin_atender({"fixtureId": 1653652}, _d1607, datetime(2026, 12, 19, 17, 0)) == []
      and escaneo._recomputo_sin_atender({"fixtureId": 1575259}, _d1575259, datetime(2026, 12, 19, 14, 30)) == [])
_rec_real = _parte.alertas_recomputo
_parte.alertas_recomputo = lambda fid: (
    {"xi": {"a": {"capturadoEn": "2026-10-25 20:00:00"}},
     "alertas": [{"codigo": "EFE-RECOMPUTO-PENDIENTE", "equipo": "a", "detalle": "x"}]}
    if fid == 20 else _rec_real(fid))
try:
    _post9, _ = escaneo._post(72, datetime(2026, 10, 26, 12, 0, tzinfo=timezone.utc))
finally:
    _parte.alertas_recomputo = _rec_real
check("09/12: el escaneo de los jugados lee la alerta del recómputo del parte (y el parte sin ella, no)",
      ("recomputo-sin-atender", 20) in {(h["chequeo"], h["fixtureId"]) for h in _post9}
      and ("recomputo-sin-atender", 11) not in {(h["chequeo"], h["fixtureId"]) for h in _post9}, _post9)
# 28/11/2026 (#1522, Racing–Liverpool de Montevideo): la API dio vuelta el
# fixture después del parte. El parte guarda los nombres del fixture al
# depositarse; con los nombres cruzados el escaneo lo grita, y sin cruzar, no.
_hn, _an = con.execute(
    "SELECT ht.name, at.name FROM fixtures f JOIN teams ht ON ht.id=f.home_team_id "
    "JOIN teams at ON at.id=f.away_team_id WHERE f.id=11").fetchone()
for _fx, (_ea, _eb) in ((9034, (_an, _hn)), (9035, (_hn, _an))):
    con.execute(f"INSERT INTO fixtures ({','.join(_cols)}) VALUES ({','.join('?' * len(_cols))})",
                [(_fx if c == "id" else _base_fx[i]) for i, c in enumerate(_cols)])
    with _parte._conectar() as _c:
        _c.execute("INSERT INTO parte_cowork (fixture_id, fecha, equipo_a, equipo_b, parte_json, creado_en, "
                   "actualizado_en) VALUES (?, '2026-10-25', ?, ?, '{}', '2026-10-24', '2026-10-24')",
                   (_fx, _ea, _eb))
con.commit()
_post9, _ = escaneo._post(72, datetime(2026, 10, 26, 12, 0, tzinfo=timezone.utc))
_cp9 = {(h["chequeo"], h["fixtureId"]) for h in _post9}
check("1522: el parte con local y visitante cruzados contra el fixture sale `local-invertido`; el derecho, no",
      ("local-invertido", 9034) in _cp9 and ("local-invertido", 9035) not in _cp9, _post9)
check("1522: lados_invertidos no afirma nada sin nombres, ni con dos nombres iguales",
      _parte.lados_invertidos(_an, _hn, _hn, _an) and not _parte.lados_invertidos(None, _hn, _hn, _an)
      and not _parte.lados_invertidos("X", "X", "X", "X") and not _parte.lados_invertidos(_hn, _an, _hn, _an))
check("1230: el hallazgo del escaneo trae la hora de Lima al lado de la UTC",
      bool(_post) and all(h.get("horaLima") for h in _post), _post[:1])
check("escaneo: todos los chequeos tienen título, área, severidad y la regla que cuidan",
      all({"titulo", "area", "severidad", "regla"} <= set(v) for v in escaneo.CHEQUEOS.values()))

# ── 1371: EL HOMÓNIMO CON EL ID CRUZADO (backend/partido_ajeno.py) ───────────
# Atlético Nacional (1137) tenía dos partidos de la Copa Perú (503) ante
# Juventud Palmeiras que son de otro club peruano con el mismo id de la API
from backend import partido_ajeno  # noqa: E402
NAC, JPA, ONC, COL, CPERU, LIBERTA = 1137, 20326, 1140, 239, 503, 13
con.executescript("CREATE TABLE IF NOT EXISTS leagues (id INTEGER PRIMARY KEY, name TEXT, country TEXT);")
con.executemany("INSERT OR REPLACE INTO leagues VALUES (?,?,?)",
                [(COL, "Primera A", "Colombia"), (CPERU, "Copa Peru", "Peru"),
                 (LIBERTA, "CONMEBOL Libertadores", "World"), (BRA, "Serie A", "Brazil")])
con.executemany("INSERT INTO teams VALUES (?,?)", [(NAC, "Atletico Nacional"), (JPA, "Juventud Palmeiras"),
                                                    (ONC, "Once Caldas")])
for k in range(4):
    con.execute("INSERT INTO fixtures VALUES (?, ?, 'FT', '', ?, 2026, 'Clausura - 1', ?, ?)",
                (70 + k, f"2026-10-{10 + 5 * k:02d} 23:00:00", COL, NAC if k % 2 else ONC, ONC if k % 2 else NAC))
con.execute("INSERT INTO fixtures VALUES (74, '2026-10-30 23:00:00', 'FT', '', ?, 2026, 'Final', ?, ?)",
            (LIBERTA, NAC, ONC))
con.execute("INSERT INTO fixtures VALUES (75, '2026-11-08 20:00:00', 'FT', '', ?, 2026, 'Etapa Nacional', ?, ?)",
            (CPERU, JPA, NAC))
con.execute("INSERT INTO fixtures VALUES (76, '2099-11-14 20:00:00', 'NS', '', ?, 2026, 'Etapa Nacional', ?, ?)",
            (CPERU, NAC, JPA))
con.execute("INSERT INTO fixtures VALUES (77, '2026-11-10 23:00:00', 'NS', '', ?, 2026, 'Clausura - 5', ?, ?)",
            (COL, ONC, NAC))
con.commit()
partido_ajeno._cache.clear()
check("1371: los partidos de la Copa Perú son ajenos a Nacional (Colombia) y la Libertadores no",
      partido_ajeno.ajenos_del_equipo(NAC) == {75, 76}, partido_ajeno.ajenos_del_equipo(NAC))
check("1371: el club peruano (todo en Perú) no tiene ajenos, y sin mayoría clara no se afirma nada",
      partido_ajeno.ajenos_del_equipo(JPA) == set()
      and partido_ajeno.ajenos([(1, COL, "Colombia"), (2, CPERU, "Peru")], set()) == (None, set()))
check("1371: un club que cruza la frontera de verdad (Toronto: MLS y Campeonato Canadiense) no se marca",
      partido_ajeno.ajenos([(i, 253, "USA") for i in range(10)] + [(99, 952, "Canada")], set())[1] == set())
check("1371/1378: el escaneo lo marca (`partido-ajeno`, informativo desde el 12/11: se cerraba siempre por diseño) en el lado de Nacional",
      escaneo.CHEQUEOS["partido-ajeno"].get("informativo")
      and [(h["chequeo"], h["lado"]) for h in escaneo._pre(
          {"fixtureId": 77, "partido": "Once Caldas vs Atletico Nacional", "fecha": "2026-11-10", "hora": "23:00",
           "equipoA": "Once Caldas", "equipoB": "Atletico Nacional"}, _ahora) if h["chequeo"] == "partido-ajeno"]
      == [("partido-ajeno", "b"), ("partido-ajeno", "b")])
# 1473 (21/11/2026, Once Caldas–Nacional 1650176): el banco probable tomaba el
# partido de Copa Perú del homónimo como «último partido sin hoja» de Nacional
from backend.analisis import banco as _banco1473, f1_base as _f1_1473, arquero as _arq1473  # noqa: E402
partido_ajeno._cache.clear()
_u1473 = _banco1473.ultima_sin_hoja(NAC, "2026-11-10 23:00:00", 77)
check("1473: el último partido del banco no es el del homónimo (fixture 75 de Copa Perú)",
      "fixture 75" not in _u1473 and "fixture 74" in _u1473, _u1473)
check("1473: los partidos de la temporada de la tabla F1 no cuentan el del homónimo",
      _f1_1473._partidos_temporada(NAC, 2026) == 5, _f1_1473._partidos_temporada(NAC, 2026))

# ── EL PESO: la base no se recorre de más ────────────────────────────────────
from backend import db as _dbm  # noqa: E402
_n = {"q": 0}
_q0, _q1 = _dbm.query, _dbm.query_one


def _cq(*a, **k):
    _n["q"] += 1
    return _q0(*a, **k)


_dbm.query = _cq
_n["q"] = 0
sanciones.de_fixture(33)
_antes = _n["q"]
# cinco partidos más de la temporada, con tarjetas: las consultas NO crecen con ellos
for k in range(5):
    con.execute("INSERT INTO fixtures VALUES (?, ?, 'FT', '', ?, 2026, ?, ?, ?)",
                (40 + k, f"2026-09-{10 + k:02d} 20:00:00", BRA, f"Regular Season - {20 + k}", ATL, PAL))
    con.execute("INSERT INTO fixture_eventos (fixture_id, minuto, tipo, detalle, equipo_id, jugador, jugador_id) "
                "VALUES (?, 10, 'Card', 'Yellow Card', ?, 'Otro', 99)", (40 + k, ATL))
con.commit()
_n["q"] = 0
sanciones.de_fixture(33)
check("peso: las consultas de las sanciones no crecen con los partidos de la temporada (sin N+1)",
      _n["q"] == _antes, (_antes, _n["q"]))
_veces = {"n": 0}
_df0 = sanciones.de_fixture


def _df(fid):
    _veces["n"] += 1
    return _df0(fid)


sanciones.de_fixture = _df
escaneo._pre({"fixtureId": 33, "partido": "Vasco vs Atlético-MG", "fecha": "2026-10-30", "hora": "22:00",
              "tieneParte": True, "dt": {}}, _ahora)
check("peso: el escaneo calcula las sanciones UNA vez por partido (la tabla F1 y la alerta las reciben)",
      _veces["n"] == 1, _veces)
sanciones.de_fixture = _df0
_dbm.query = _q0
check("el escaneo se guarda unos minutos (la segunda llamada sale de la caché)",
      escaneo.CACHE_S >= 300 and "fresco" in escaneo.escanear.__code__.co_varnames)

# 919/920 (Almirón, Peirano): la roja al DT —sin id, nombre del banco— no es un
# jugador sancionado: va aparte, en `cuerpoTecnico`, y la agenda lo marca
con.execute("INSERT INTO fixture_eventos (fixture_id, minuto, tipo, detalle, equipo_id, jugador, jugador_id) "
            "VALUES (20, 88, 'Card', 'Red Card', ?, 'Pablo Peirano', NULL)", (CAR,))
con.execute("INSERT INTO alineaciones VALUES (20, ?, '4-4-2', 'Pablo Peirano', 52722, 'Bryan Castillo', 8, 'M', '3:2', 1)",
            (CAR,))
con.commit()
s21b = sanciones.de_fixture(21)["a"]
check("919: la roja al DT no entra en `sancionados` (Castillo sí) y va en `cuerpoTecnico`",
      [x["nombre"] for x in s21b["sancionados"]] == ["Bryan Castillo"]
      and [x["nombre"] for x in s21b.get("cuerpoTecnico") or []] == ["Pablo Peirano"]
      and s21b["cuerpoTecnico"][0]["tipo"] == "expulsion_dt", s21b)
from backend.analisis.parte import _dt_con_expulsion
_dts = _dt_con_expulsion(21, {"a": {"nombre": "Pablo Peirano"}, "b": None})
check("920: el DT de la agenda trae `expulsado` cuando viene de una roja; el otro lado queda igual",
      (_dts["a"].get("expulsado") or {}).get("nombre") == "Pablo Peirano" and _dts["b"] is None, _dts)

# 958 (Cole Palmer): en Inglaterra la roja de la Premier se cumple en la Copa de la Liga
con.executemany("INSERT INTO fixtures VALUES (?,?,?,'',?,2026,?,?,?)", [
    (90, "2026-10-24 14:00:00", "FT", 39, "Regular Season - 9", 49, 50),
    (91, "2026-10-28 19:00:00", "FT", 48, "Round of 16", 49, 51),
    (92, "2026-11-01 14:00:00", "NS", 39, "Regular Season - 10", 49, 52)])
con.execute("INSERT INTO fixture_eventos (fixture_id, minuto, tipo, detalle, equipo_id, jugador, jugador_id) "
            "VALUES (90, 80, 'Card', 'Red Card', 49, 'Cole Palmer', 152982)")
con.commit()
check("958: la roja de la Premier ya cumplida en la Copa de la Liga no suspende el siguiente de la Premier",
      not sanciones.de_fixture(92)["a"]["sancionados"], sanciones.de_fixture(92)["a"])
check("958: sin el partido de copa en medio, sí suspende",
      sanciones.del_equipo(49, {"id": 91, "date": "2026-10-28 19:00:00", "league_id": 48, "league_season": 2026,
                                "league_round": "Round of 16"})["sancionados"])
# 1542 (Sport Huancayo–Universitario, semifinal tras el Clausura): una fase sin
# partidos previos en la base lo dice, en sanciones y en la tabla F1
_s1542 = sanciones.del_equipo(51, {"id": 91, "date": "2026-10-28 19:00:00", "league_id": 48,
                                   "league_season": 2026, "league_round": "Round of 16"})
check("1542: sin partidos previos de la competición o de la fase, `sinPreviosEnLaFase` lo dice",
      "sinPreviosEnLaFase" in _s1542 and not _s1542["amarillas"], _s1542)
check("1542: con partidos previos de la fase, no",
      "sinPreviosEnLaFase" not in sanciones.de_fixture(92)["a"], sanciones.de_fixture(92)["a"])
from backend.analisis.f1_base import _con_sanciones as _cs1542  # noqa: E402
check("1542: la tabla F1 lo lleva en `amarillasSinPrevios`",
      "confirmar en prensa" in _cs1542({"candidatos": []}, _s1542).get("amarillasSinPrevios", ""))
# 971: el mismo evento repetido no es otra amarilla
con.executemany("INSERT INTO fixture_eventos (fixture_id, minuto, tipo, detalle, equipo_id, jugador, jugador_id) "
                "VALUES (?, ?, 'Card', 'Yellow Card', ?, ?, ?)", [(30, 44, ATL, "Dup", 777), (30, 44, ATL, "Dup", 777)])
con.commit()
_am = {a["nombre"]: a["amarillas"] for a in sanciones.de_fixture(33)["b"]["amarillas"]}
check("971: la amarilla duplicada en los eventos cuenta una vez", _am.get("Dup") == 1, _am)
check("1011: sin la regla de la competición lo dice (`sinRegla`)",
      "sinRegla" in sanciones.de_fixture(21)["a"] and "sinRegla" not in sanciones.de_fixture(12)["a"])
# 969/959: la baja sin id casa por la fila de la tabla y la nota se lee de `notas`
from backend.analisis import f1_base as _f969  # noqa: E402
_s969 = {"a": {"sancionados": [{"jugadorId": 449509, "nombre": "Juma Bah", "detalle": "roja", "tipo": "roja"}]}, "b": {}}
_p969 = {"equipos": {"a": {"fuera": [{"nombre": "Abdulay Bah", "estado": "baja"}],
                           "plantel": [{"jugadorId": 449509, "nombre": "Abdulay Bah"}]}, "b": {}}}
_p959 = {"equipos": {"a": {"fuera": [], "plantel": [], "notas": {"B": "Juma Bah juega: la sanción se apeló"}}, "b": {}}}
check("969/959: la baja sin id que nombra la fila del mismo id apaga la alerta; la nota en `notas.B` también",
      _f969.alertas_sancion(_p969, {"id": 1}, {"a": "Augsburg"}, _s969) == []
      and _f969.alertas_sancion(_p959, {"id": 1}, {"a": "Augsburg"}, _s969) == [])

# 1043 (I. Tona): en el umbral se dice si suspende o si ya cumplió
_v33 = next(a for a in sanciones.de_fixture(33)["b"]["amarillas"] if a["jugadorId"] == 30398)
con.execute("UPDATE fixtures SET status_short='FT' WHERE id=33")
con.execute("INSERT INTO fixtures VALUES (34, '2026-11-03 22:00:00', 'NS', '', ?, 2026, 'Regular Season - 34', ?, ?)",
            (BRA, ATL, PAL))
con.execute("INSERT INTO fixture_eventos (fixture_id, minuto, tipo, detalle, equipo_id, jugador, jugador_id) "
            "VALUES (33, 50, 'Card', 'Yellow Card', ?, 'Otro', 999)", (ATL,))
con.commit()
_v34 = next(a for a in sanciones.de_fixture(34)["a"]["amarillas"] if a["jugadorId"] == 30398)
check("1043: la 3.ª amarilla en el último partido suspende; un partido después, ya está cumplida",
      _v33.get("ciclo") == "suspende" and _v34.get("ciclo") == "cumplido"
      and not any(x["jugadorId"] == 30398 for x in sanciones.de_fixture(34)["a"]["sancionados"]), (_v33, _v34))

# 1080 (Monzón, Atlas, 1551020) y 1135 (F. Chamorro, 1505551): la tarjeta se
# verifica con la regla del fútbol y las stats de la ficha
MX, ATS, RIV = 262, 2283, 2314
con.executescript("""
    CREATE TABLE fixture_stats (fixture_id INTEGER NOT NULL, team_id INTEGER NOT NULL, clave TEXT, valor TEXT);
    CREATE TABLE plantel_actual (team_id INTEGER, player_id INTEGER, nombre TEXT);
""")
con.executemany("INSERT INTO fixtures VALUES (?,?,?,'',?,2026,?,?,?)", [
    (101 + k, f"2026-09-{5 + 7 * k:02d} 20:00:00", "FT", MX, f"Apertura - {k + 1}", ATS, RIV) for k in range(4)]
    + [(106, "2026-10-20 20:00:00", "NS", MX, "Apertura - 5", ATS, RIV)])
_ev = [(101 + k, 30, "Card", "Yellow Card", ATS, "Florián Monzón", 196743) for k in range(3)]
_ev += [(104, 90, "Card", "Yellow Card", ATS, "Florián Monzón", 196743),
        (104, 95, "Card", "Yellow Card", ATS, "Florián Monzón", 196743),
        # 1135: amarilla mejorada por el VAR sin su roja y con las stats en contra; Figueroa con upgrade + roja
        (104, 61, "Card", "Yellow Card", ATS, "Felipe Chamorro", 274563),
        (104, 61, "Var", "Card upgrade confirmed", ATS, "Felipe Chamorro", 274563),
        (104, 48, "Var", "Card upgrade confirmed", ATS, "G. Figueroa", 537295),
        (104, 48, "Card", "Red Card", ATS, "G. Figueroa", 537295)]
con.executemany("INSERT INTO fixture_eventos (fixture_id, minuto, tipo, detalle, equipo_id, jugador, jugador_id) "
                "VALUES (?,?,?,?,?,?,?)", _ev)
con.executemany("INSERT INTO fixture_stats VALUES (?,?,?,?)",
                [(101 + k, ATS, "Red Cards", "0") for k in range(3)] + [(104, ATS, "Red Cards", "1")])
con.commit()
_s106 = sanciones.de_fixture(106)["a"]
_am106 = {a["nombre"]: a["amarillas"] for a in _s106["amarillas"]}
_sn = {x["nombre"]: x["tipo"] for x in _s106["sancionados"]}
check("1080: dos amarillas al mismo jugador sin roja (90' y 90+5) cuentan UNA: 4, no 5, y no suspende",
      _am106.get("Florián Monzón") == 4 and "Florián Monzón" not in _sn, (_am106, _sn))
check("1135: el upgrade con su roja es UNA roja; el upgrade sin roja y con las stats en contra no es roja",
      _sn.get("G. Figueroa") == "roja" and "Felipe Chamorro" not in _sn and _am106.get("Felipe Chamorro") == 1,
      (_sn, _am106))
# con las stats que traen una roja de más, la segunda amarilla es la doble amarilla y el upgrade, una roja
con.execute("UPDATE fixture_stats SET valor='3' WHERE fixture_id=104")
con.commit()
_s106 = sanciones.de_fixture(106)["a"]
_sn = {x["nombre"]: x["tipo"] for x in _s106["sancionados"]}
check("1080/1135: con las stats sosteniendo las rojas que faltan, doble amarilla y roja del VAR",
      _sn.get("Florián Monzón") == "doble_amarilla" and _sn.get("Felipe Chamorro") == "roja"
      and _sn.get("G. Figueroa") == "roja", _sn)
con.execute("UPDATE fixture_stats SET valor='1' WHERE fixture_id=104")

# 1101 (Artur William Costa, 1645530): la roja sin id a alguien que no está en
# el plantel ni en la hoja es del cuerpo técnico; con el nombre de un jugador, no
con.executemany("INSERT INTO plantel_actual VALUES (?,?,?)",
                [(ATS, 196743, "Florián Monzón"), (ATS, 2405, "José Vargas")])
con.executemany("INSERT INTO fixture_eventos (fixture_id, minuto, tipo, detalle, equipo_id, jugador, jugador_id) "
                "VALUES (104, ?, 'Card', 'Red Card', ?, ?, NULL)", [(19, ATS, "Artur William Costa"),
                                                                   (70, ATS, "José Vargas")])
con.execute("UPDATE fixture_stats SET valor='3' WHERE fixture_id=104")
con.commit()
_s106 = sanciones.de_fixture(106)["a"]
_sn = {x["nombre"]: x["tipo"] for x in _s106["sancionados"]}
_ct = {x["nombre"]: x["tipo"] for x in _s106.get("cuerpoTecnico") or []}
check("1101: la roja sin id fuera del plantel va en `cuerpoTecnico`; la del jugador sin id sigue en `sancionados`",
      _ct == {"Artur William Costa": "expulsion_cuerpo_tecnico"} and _sn.get("José Vargas") == "roja"
      and "Artur William Costa" not in _sn, (_sn, _ct))
_dts = _dt_con_expulsion(106, {"a": {"nombre": "Benjamín Mora"}, "b": None})
check("1101: el DT de la agenda trae `expulsado` con la roja del cuerpo técnico",
      (_dts["a"].get("expulsado") or {}).get("nombre") == "Artur William Costa", _dts)
# 1126: la tabla F1 dice que no hay regla (y lleva el cuerpo técnico aparte)
_t = _f969._con_sanciones({"candidatos": []}, sanciones.de_fixture(21)["a"])
_t106 = _f969._con_sanciones({"candidatos": []}, _s106)
check("1126: sin regla, la tabla F1 trae `amarillasSinRegla`; con regla, no; y `cuerpoTecnico` viaja",
      "amarillasSinRegla" in _t and "amarillasSinRegla" not in _t106
      and [x["nombre"] for x in _t106.get("cuerpoTecnico") or []] == ["Artur William Costa"], (_t, _t106))

# EFE v1.10 (08/11/2026): la UEFA de la 2026/27 suspende a la 4.ª y a cada par
# siguiente (Škriniar 1635658, Lepinjica 1635745, Marlon Gomes 1635723 jugaron
# con «la 3.ª»); las amarillas de la previa no viajan y vencen tras cuartos
check("UEFA 2026/27: la 3.ª amarilla no suspende, la 4.ª sí, la 5.ª no, la 6.ª sí",
      [sanciones.suspende(2, n, 2026) for n in (3, 4, 5, 6)] == [False, True, False, True])
check("UEFA 2025/26 y antes: la regla vieja, a la 3.ª y a cada impar",
      [sanciones.suspende(3, n, 2025) for n in (3, 4, 5)] == [True, False, True])
check("UEFA: la previa es su propia fase (las rondas de clasificación y el play-off anterior a la fase liga)",
      {sanciones._fase(r, 848) for r in ("1st Qualifying Round", "3rd Qualifying Round", "Play-offs")} == {"previa"})
check("UEFA: la fase liga y la eliminatoria hasta cuartos cuentan juntas; semis y final, aparte",
      {sanciones._fase(r, 2) for r in ("League Stage - 4", "Knockout Round Play-offs", "Round of 16", "Quarter-finals")}
      == {""} and sanciones._fase("Semi-finals", 2) == sanciones._fase("Final", 2) == "semis")
check("fuera de la UEFA, «1st»/«2nd» siguen separando torneos cortos",
      sanciones._fase("Apertura - 3") == "apertura" and sanciones._fase("2nd Phase - 1", 128) == "2nd")

# 1067 (10/11/2026): la UEFA de punta a punta con la base. Las amarillas de la
# previa NO cuentan (P. Previa: 1 en la previa + 3 en la fase liga = 3, no
# suspende) y la 4.ª de la fase liga sí (P. Cuarta)
_UE = 9001
con.executemany("INSERT INTO fixtures VALUES (?,?,?,'',?,2026,?,?,?)", [
    (700, "2026-08-05 19:00:00", "FT", 2, "3rd Qualifying Round", _UE, 9002),
    (701, "2026-08-20 19:00:00", "FT", 2, "Play-offs", 9003, _UE),
    (702, "2026-09-16 19:00:00", "FT", 2, "League Stage - 1", _UE, 9004),
    (703, "2026-09-30 19:00:00", "FT", 2, "League Stage - 2", 9005, _UE),
    (704, "2026-10-21 19:00:00", "FT", 2, "League Stage - 3", _UE, 9006),
    (706, "2026-11-04 19:00:00", "FT", 2, "League Stage - 4", 9007, _UE),
    (707, "2026-11-25 19:00:00", "NS", 2, "League Stage - 5", _UE, 9008)])
con.executemany("INSERT INTO fixture_eventos (fixture_id, minuto, tipo, detalle, equipo_id, jugador, jugador_id) "
                "VALUES (?, ?, 'Card', 'Yellow Card', ?, ?, ?)",
                [(700, 30, _UE, "P. Previa", 501), (703, 30, _UE, "P. Previa", 501), (704, 30, _UE, "P. Previa", 501),
                 (706, 30, _UE, "P. Previa", 501)]
                + [(f, 50, _UE, "P. Cuarta", 502) for f in (702, 703, 704, 706)])
con.commit()
_ue = sanciones.de_fixture(707)["a"]
_ues = {x["jugadorId"] for x in _ue["sancionados"]}
_uea = {a["jugadorId"]: a["amarillas"] for a in _ue["amarillas"]}
check("1067 UEFA: la 4.ª amarilla de la fase liga suspende", 502 in _ues and _uea.get(502) == 4, _ue)
check("1067 UEFA: la amarilla de la previa no cuenta (3 de la fase liga no suspenden)",
      501 not in _ues and _uea.get(501) == 3, _ue)

# 1067: Liga 1 Perú, cada 5 POR ETAPA (art. 185.1 y 185.2). O. Núñez (1549539)
# con la 5.ª del Clausura suspende; con 3 del Apertura + 2 del Clausura, no
_PE = 9101
con.executemany("INSERT INTO fixtures VALUES (?,?,?,'',?,2026,?,?,?)",
                [(720 + i, f"2026-04-{10 + i:02d} 20:00:00", "FT", 281, f"Apertura - {i}", _PE, 9200 + i)
                 for i in (1, 2, 3)]
                + [(730 + i, f"2026-08-{10 + i:02d} 20:00:00", "FT", 281, f"Clausura - {i}", _PE, 9210 + i)
                   for i in range(1, 6)]
                + [(736, "2026-08-20 20:00:00", "NS", 281, "Clausura - 6", _PE, 9216)])
con.executemany("INSERT INTO fixture_eventos (fixture_id, minuto, tipo, detalle, equipo_id, jugador, jugador_id) "
                "VALUES (?, ?, 'Card', 'Yellow Card', ?, ?, ?)",
                [(730 + i, 40, _PE, "O. Núñez", 601) for i in range(1, 6)]
                + [(720 + i, 60, _PE, "Por Etapa", 602) for i in (1, 2, 3)]
                + [(734, 60, _PE, "Por Etapa", 602), (735, 60, _PE, "Por Etapa", 602)])
con.commit()
_pe = sanciones.de_fixture(736)["a"]
_pes = {x["jugadorId"] for x in _pe["sancionados"]}
check("1067 Perú: la 5.ª amarilla del Clausura suspende (cada 5, art. 185.1)", 601 in _pes and _pe["regla"], _pe)
check("1067 Perú: las del Apertura no viajan al Clausura (art. 185.2): 3 + 2 no suspenden", 602 not in _pes, _pe)

# 1067: Eredivisie, KNVB art. 29 lid 2 (julio 2026): la 5.ª, la 10.ª y desde la 11.ª cada una
check("1067 Eredivisie: suspenden la 5.ª, 10.ª, 11.ª y 12.ª; no la 4.ª, 6.ª, 7.ª ni 9.ª",
      [sanciones.suspende(88, n, 2026) for n in (5, 10, 11, 12)] == [True] * 4
      and not any(sanciones.suspende(88, n, 2026) for n in (4, 6, 7, 9)))
check("1067: Ligue 1, Bélgica, Grecia, Süper Lig, Colombia y Ecuador siguen sin regla (no confirmadas)",
      not any(l in sanciones.UMBRALES for l in (61, 144, 197, 203, 239, 242)))

# 1332 (08/11/2026, Santa Fe–Pasto): el 1X2 del mercado salta 25+ puntos en 24 h y la base no lo ve
def _filas1332(*capturas):
    out = []
    for t, (h, d, a) in capturas:
        out += [{"t": t, "v": "Home", "odd": h}, {"t": t, "v": "Draw", "odd": d}, {"t": t, "v": "Away", "odd": a}]
    return out


_q1332 = escaneo.saddb.query
try:
    escaneo.saddb.query = lambda base, sql, args=(): _filas1332(("2026-10-27 13:00:00", (1.66, 3.8, 5.0)),
                                                                ("2026-10-28 11:00:00", (1.08, 9.0, 21.0)))
    _s1332 = escaneo._salto_mercado(1549862, _ahora)
    escaneo.saddb.query = lambda base, sql, args=(): _filas1332(("2026-10-27 13:00:00", (1.66, 3.8, 5.0)),
                                                                ("2026-10-28 11:00:00", (1.55, 4.0, 5.5)))
    _s1332b = escaneo._salto_mercado(1549862, _ahora)
    escaneo.saddb.query = lambda base, sql, args=(): _filas1332(("2026-10-28 11:00:00", (1.08, 9.0, 21.0)))
    _s1332c = escaneo._salto_mercado(1549862, _ahora)
finally:
    escaneo.saddb.query = _q1332
check("1332: local de 1,66 a 1,08 en 24 h es salto del mercado; un movimiento chico o una sola captura, no",
      "1,66".replace(",", ".") in _s1332 and "1.08" in _s1332 and _s1332b == "" and _s1332c == "",
      (_s1332, _s1332b, _s1332c))
check("1332: el chequeo mercado-salto existe y se deposita (no es informativo)",
      "mercado-salto" in escaneo.CHEQUEOS and not escaneo.CHEQUEOS["mercado-salto"].get("informativo"))

# 1398 (13/11/2026): el partido del homónimo a pocas horas no es un choque. Un
# Nacional de Colombia 21 h antes del 76 (Copa Perú, ajeno): sin la regla, choque
from backend.analisis import parte as _pt1398  # noqa: E402
partido_ajeno._cache.clear()
_f1398 = {"id": 999, "date": "2099-11-13 23:00:00", "status_short": "NS", "home_team_id": ONC, "away_team_id": NAC,
          "home_name": "Once Caldas", "away_name": "Atletico Nacional"}
_ch1398 = _pt1398._choques([_f1398])
check("1398: el partido de la Copa Perú del homónimo (21 h después) no es un choque de Nacional",
      76 in partido_ajeno.ajenos_del_equipo(NAC) and NAC not in (_ch1398.get(999) or {}), _ch1398)
# 1414 (14/11/2026, Alianza Atlético–Melgar 1549554): la base guarda la fecha con
# microsegundos y el partido de la Copa de la Liga a 24 h JUSTAS quedaba fuera del
# tope de la consulta; con la agenda filtrada a Perú el conflicto salía vacío
con.execute("INSERT INTO fixtures VALUES (78, '2099-12-02 21:00:00.000000', 'NS', '', ?, 2026, 'Final', ?, ?)",
            (COL, ONC, JPA))
con.commit()
_ch1414 = _pt1398._choques([{"id": 998, "date": "2099-12-01 21:00:00.000000", "status_short": "NS",
                             "home_team_id": ONC, "away_team_id": NAC, "home_name": "Once Caldas",
                             "away_name": "Atletico Nacional"}])
con.execute("DELETE FROM fixtures WHERE id=78")
con.commit()
check("1414: el partido a 24 h justas con la fecha en microsegundos es choque aunque sea el último de la ventana",
      "78" in (_ch1414.get(998) or {}).get(ONC, ""), _ch1414)

# 1371, los lectores (al final: las columnas de goles cambian la forma de la tabla)
for _col in ("goals_home", "goals_away", "fulltime_home", "fulltime_away", "venue_city"):
    con.execute(f"ALTER TABLE fixtures ADD COLUMN {_col}")
con.execute("UPDATE fixtures SET goals_home=1, goals_away=0 WHERE id BETWEEN 70 AND 75")
con.commit()
from backend import jugadores as _jug, calendario as _cal  # noqa: E402
_ant = dtp_cowork._anteriores(NAC, "2026-11-10 23:00:00", 1)
check("1371: el partido anterior del DTP es el de la Libertadores, no el 2-2 de la Copa Perú",
      [r["id"] for r in _ant] == [74], [r["id"] for r in _ant])
check("1371: F2 cuenta el descanso desde el último partido de Nacional (11 días, no 2)",
      _jug._congestion(NAC, "2026-11-10 23:00:00").get("diasDescanso") == 11,
      _jug._congestion(NAC, "2026-11-10 23:00:00"))
# 1552 (Toluca–Cruz Azul 1653454, ida de semifinal de la Liguilla, 02/12/2026): las
# amarillas de la fase regular no viajan a la Liguilla; la roja del último partido sí
_MX, _CRU, _TOL, _OTR = 262, 8801, 8802, 8803
con.executemany("INSERT INTO fixtures (id, date, status_short, status_long, league_id, league_season, league_round, "
                "home_team_id, away_team_id) VALUES (?,?,?,'',?,2026,?,?,?)", [
    (9901, "2026-10-01 02:00:00", "FT", _MX, "Apertura - 14", _CRU, _OTR),
    (9902, "2026-10-08 02:00:00", "FT", _MX, "Apertura - 15", _OTR, _CRU),
    (9903, "2026-10-15 02:00:00", "FT", _MX, "Apertura - 16", _CRU, _OTR),
    (9904, "2026-10-22 02:00:00", "FT", _MX, "Apertura - 17", _OTR, _CRU),
    (9905, "2026-11-26 02:00:00", "NS", _MX, "Apertura - Quarter-finals", _CRU, _OTR),
    (9906, "2026-11-27 02:00:00", "FT", _MX, "Apertura - Quarter-finals", _OTR, _CRU),
    (9907, "2026-11-30 02:00:00", "FT", _MX, "Apertura - Quarter-finals", _CRU, _OTR),
    (9908, "2026-12-03 02:00:00", "NS", _MX, "Apertura - Semi-finals", _TOL, _CRU)])
con.executemany("INSERT INTO fixture_eventos (fixture_id, minuto, tipo, detalle, equipo_id, jugador, jugador_id) "
                "VALUES (?,?,?,?,?,?,?)", [
    *[(f, 30, "Card", "Yellow Card", _CRU, "G. Piovi", 5552) for f in (9901, 9902, 9903, 9904)],
    (9904, 80, "Card", "Red Card", _CRU, "J. Rojo", 5553),
    (9906, 40, "Card", "Yellow Card", _CRU, "Otro", 5554),
    (9907, 50, "Card", "Yellow Card", _CRU, "G. Piovi", 5552)])
con.commit()
_q1552 = sanciones.de_fixture(9908)["b"]
check("1552: en la semifinal de la Liguilla, Piovi (4 de la fase regular + 1 en cuartos) no está sancionado, "
      "el conteo es el de la Liguilla y la regla no se afirma",
      not _q1552["sancionados"]
      and next(a["amarillas"] for a in _q1552["amarillas"] if a["jugadorId"] == 5552) == 1
      and _q1552["regla"] is None and "Liguilla" in (_q1552.get("sinRegla") or ""), _q1552)
# la roja de la última fecha regular suspende el primer partido de la Liguilla
con.execute("UPDATE fixtures SET status_short='NS' WHERE id IN (9906, 9907)")
con.execute("UPDATE fixtures SET date='2026-11-25 02:00:00' WHERE id=9905")
con.commit()
_r1552 = sanciones.de_fixture(9905)["a"]
check("1552: la roja del último partido de la fase regular sigue suspendiendo la ida de cuartos",
      [x["jugadorId"] for x in _r1552["sancionados"]] == [5553] and not _r1552["amarillas"], _r1552)
check("1552: la fase regular de la Liga MX sigue con «cada 5»",
      sanciones.es_fase_final(262, "Apertura - Semi-finals") and not sanciones.es_fase_final(262, "Apertura - 17")
      and not sanciones.es_fase_final(140, "Semi-finals"))
check("1371: la vuelta de la Copa Perú no es un próximo del calendario de Nacional",
      76 not in {p.get("fixtureId") for p in _cal.calendario_de(NAC, 10)}, _cal.calendario_de(NAC, 10))

# 18/12/2026 (#1587, FC Andorra–Tenerife 1654369, Copa del Rey): la API cargó
# roja directa a D. Alende al 4' y él mismo pateó el primer penal de la tanda;
# la prensa da cero rojas. La roja que el mismo partido desmiente no existe:
# ni para los tramos del veredicto (y el objetivo del TDE), ni para las sanciones,
# ni para la F1 de jugadores.
_roja1587 = {"minuto": 4, "jugador_id": 104828, "jugador": "D. Alende"}
_evs1587 = [
    {"minuto": 10, "tipo": "Goal", "detalle": "Normal Goal", "jugador_id": 335335, "jugador": "J. Rijkhoff",
     "asistente_id": 135875, "asistente": "J. Cano"},
    {"minuto": 69, "tipo": "subst", "detalle": "Substitution 1", "jugador_id": 135875, "jugador": "J. Cano",
     "asistente_id": 540292, "asistente": "S. Golubovic"},
    {"minuto": 121, "tipo": "Shootout", "detalle": "Missed Penalty", "jugador_id": 104828, "jugador": "D. Alende"},
]
check("#1587: el expulsado que patea en la tanda desmiente su roja; sin eventos suyos después, la roja vale",
      sanciones.desmiente_roja(_roja1587, _evs1587)
      and not sanciones.desmiente_roja(_roja1587, _evs1587[:2]))
check("#1587: una asistencia o una amarilla posteriores desmienten; una roja repetida o un evento anterior, no",
      sanciones.desmiente_roja(_roja1587, [{**_evs1587[0], "asistente_id": 104828}])
      and sanciones.desmiente_roja(_roja1587, [{"minuto": 50, "tipo": "Card", "detalle": "Yellow Card",
                                                "jugador_id": 104828, "jugador": "D. Alende"}])
      and not sanciones.desmiente_roja(_roja1587, [{"minuto": 6, "tipo": "Card", "detalle": "Red Card",
                                                    "jugador_id": 104828, "jugador": "D. Alende"}])
      and not sanciones.desmiente_roja({**_roja1587, "minuto": 90}, _evs1587[:2])
      and sanciones.desmiente_roja({"minuto": 4, "jugador_id": None, "jugador": "D. Alende"},
                                   [{**_evs1587[2], "jugador_id": None}]))
_AND, _TEN = 98157, 98719
_v1587fx = {"id": 91587, "date": "2030-01-01 18:00:00", "status_short": "PEN", "status_long": "",
            "league_id": 143, "league_season": 2026, "league_round": "Round of 32",
            "home_team_id": _AND, "away_team_id": _TEN}
_c1587 = [c for c in (d[0] for d in con.execute("SELECT * FROM fixtures LIMIT 0").description) if c in _v1587fx]
con.execute(f"INSERT INTO fixtures ({','.join(_c1587)}) VALUES ({','.join('?' * len(_c1587))})",
            [_v1587fx[c] for c in _c1587])
con.executemany("INSERT INTO fixture_eventos (fixture_id, minuto, tipo, detalle, equipo_id, jugador, jugador_id) "
                "VALUES (91587, ?, ?, ?, ?, ?, ?)",
                [(4, "Card", "Red Card", _AND, "D. Alende", 104828),
                 (121, "Shootout", "Missed Penalty", _AND, "D. Alende", 104828),
                 (88, "Card", "Red Card", _TEN, "E. Gallego", 47581)])
con.commit()
from backend.analisis import veredicto as _v1587  # noqa: E402
from backend import jugadores as _j1587  # noqa: E402
_rv1587 = _v1587._rojas(91587, _AND)
_tj1587 = sanciones._tarjetas_de([91587], _AND).get(91587) or []
_tt1587 = sanciones._tarjetas_de([91587], _TEN).get(91587) or []
try:
    _sf1587 = _j1587.sanciones_de_ficha(_AND)
    _sf1587t = _j1587.sanciones_de_ficha(_TEN)
except Exception as _e1587:  # noqa: BLE001 — se informa en el check
    _sf1587, _sf1587t = {"error": str(_e1587)}, {}
con.execute("DELETE FROM fixture_eventos WHERE fixture_id=91587")
con.execute("DELETE FROM fixtures WHERE id=91587")
con.commit()
check("#1587: los tramos del veredicto no ven la roja desmentida y sí la verdadera del rival",
      [(r["lado"], r["jugador"]) for r in _rv1587] == [("b", "E. Gallego")], _rv1587)
check("#1587: las sanciones no cuentan la roja desmentida y sí la verdadera",
      not _tj1587 and [t["jugador"] for t in _tt1587] == ["E. Gallego"], (_tj1587, _tt1587))
check("#1587: la F1 no suspende por la roja desmentida y sí por la verdadera",
      104828 not in _sf1587 and 47581 in _sf1587t, (_sf1587, _sf1587t))

# 1590 (Limonest–Annecy): la roja sin nombre ni id no va a `sancionados` (no hay a quién
# declarar en `fuera`) y viaja en `rojasSinJugador`, también en la tabla F1
con.execute("INSERT INTO fixture_eventos (fixture_id, minuto, tipo, detalle, equipo_id, jugador, jugador_id) "
            "VALUES (11, 70, 'Card', 'Red Card', ?, NULL, NULL)", (SAN,))
con.commit()
_s1590 = sanciones.de_fixture(12)["a"]
con.execute("DELETE FROM fixture_eventos WHERE fixture_id=11 AND minuto=70")
con.commit()
check("#1590: la roja sin nombre ni id no entra en `sancionados` y la de Neymar sí",
      [x["jugadorId"] for x in _s1590["sancionados"]] == [276], _s1590["sancionados"])
check("#1590: viaja en `rojasSinJugador` con el minuto y la fecha",
      any("70'" in r and "2026-10-25" in r for r in _s1590.get("rojasSinJugador") or []), _s1590)
check("#1590: la tabla F1 la lleva en `rojasSinJugador`",
      f1_base._con_sanciones({"candidatos": []}, _s1590).get("rojasSinJugador") == _s1590["rojasSinJugador"])
check("#1590: SANCION-SIN-DECLARAR no pide declarar a «None»",
      all("None" not in a["detalle"] for a in f1_base.alertas_sancion(
          {"equipos": {"a": {"fuera": [{"nombre": "Neymar", "jugadorId": 276}]}, "b": {}}},
          {"id": 12}, {"a": "Santos"}, {"a": _s1590, "b": {}})))

# 1589 (Barcelona–Real Sociedad, Zubeldia): el ciclo que la base da por cumplido desmiente
# la baja «Yellow Cards» de la API que quedó vieja; la roja de la API no se toca
_t1589 = {"candidatos": [
    {"jugadorId": 47314, "nombre": "Zubeldia",
     "baja": {"tipo": "Missing Fixture", "detalle": "Yellow Cards", "lectura": "senal", "sancion": True}},
    {"jugadorId": 405073, "nombre": "Jon Martín",
     "baja": {"tipo": "Missing Fixture", "detalle": "Red Card", "lectura": "senal", "sancion": True}},
    {"jugadorId": 199044, "nombre": "Aramburu",
     "baja": {"tipo": "Missing Fixture", "detalle": "Yellow Cards", "lectura": "senal", "sancion": True}}]}
_s1589 = {"sancionados": [], "amarillas": [
    {"jugadorId": 47314, "nombre": "Zubeldia", "amarillas": 5, "ciclo": "cumplido"},
    {"jugadorId": 405073, "nombre": "Jon Martín", "amarillas": 5, "ciclo": "cumplido"},
    {"jugadorId": 199044, "nombre": "Aramburu", "amarillas": 5, "ciclo": "suspende"}]}
_c1589 = {c["nombre"]: c["baja"] for c in f1_base._con_sanciones(_t1589, _s1589)["candidatos"]}
check("#1589: la baja de amarillas con el ciclo cumplido en la base sale desmentida",
      _c1589["Zubeldia"]["lectura"] == "desmentida" and _c1589["Zubeldia"]["lecturaApi"] == "senal"
      and "cumplidaEnLaBase" in _c1589["Zubeldia"], _c1589["Zubeldia"])
check("#1589: una roja de la API no la desmiente el ciclo de amarillas",
      _c1589["Jon Martín"]["lectura"] == "senal", _c1589["Jon Martín"])
check("#1589: con el ciclo en el último partido (suspende) la baja sigue siendo señal",
      _c1589["Aramburu"]["lectura"] == "senal", _c1589["Aramburu"])

print("\nTODO OK" if not fallos else f"\n{fallos} FALLA(S)")
sys.exit(1 if fallos else 0)
