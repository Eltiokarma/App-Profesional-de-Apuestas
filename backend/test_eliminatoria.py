"""Test de quién pasó una llave (backend/eliminatoria.py, incidencia 774) — sin red.

Palmeiras pasó a la final de la Libertadores por penales (2-1 de visita en la
ida, 0-1 en casa en la vuelta, 5-3 en la tanda) y un parte lo dio por
eliminado. Este test arma esa llave y comprueba que la base diga quién pasó en
la ficha, el timeline y el veredicto, y que el parte que lo contradice suene.

    python -m backend.test_eliminatoria
"""
import os
import sqlite3
import sys
import tempfile

_TMP = tempfile.mkdtemp(prefix="sad-elim-")
os.environ["SAD_DATA_DIR"] = _TMP
os.environ.setdefault("SAD_SIN_HILOS", "1")

fallos = 0
PAL, FLU, BRA, OTRO, X, Y = 121, 124, 794, 900, 901, 902
LIB, BRA_LIGA, COPA = 13, 71, 73


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'OK ' if cond else 'FALLA'} {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))


def montar():
    con = sqlite3.connect(os.path.join(_TMP, "sad.db"))
    con.executescript("""
        CREATE TABLE teams (id INTEGER PRIMARY KEY, name TEXT);
        CREATE TABLE leagues (id INTEGER PRIMARY KEY, name TEXT, country TEXT);
        CREATE TABLE fixtures (id INTEGER PRIMARY KEY, date TEXT, status_short TEXT, status_long TEXT,
            league_id INTEGER, league_season INTEGER, league_round TEXT,
            home_team_id INTEGER, away_team_id INTEGER, goals_home INTEGER, goals_away INTEGER,
            fulltime_home INTEGER, fulltime_away INTEGER, extratime_home INTEGER, extratime_away INTEGER,
            penalty_home INTEGER, penalty_away INTEGER);
        CREATE TABLE fixture_eventos (id INTEGER PRIMARY KEY AUTOINCREMENT, fixture_id INTEGER NOT NULL,
            minuto INTEGER, extra INTEGER, tipo TEXT, detalle TEXT, equipo_id INTEGER, jugador TEXT,
            jugador_id INTEGER, asistente TEXT, asistente_id INTEGER);
    """)
    con.executemany("INSERT INTO teams VALUES (?,?)", [(PAL, "Palmeiras"), (FLU, "Fluminense"),
                    (BRA, "Bragantino"), (OTRO, "Otro FC"), (X, "Equis"), (Y, "Ye")])
    con.executemany("INSERT INTO leagues VALUES (?,?,?)", [(LIB, "CONMEBOL Libertadores", "World"),
                    (BRA_LIGA, "Serie A", "Brazil"), (COPA, "Copa do Brasil", "Brazil")])
    filas = [
        # la llave de Palmeiras: ida 1-2 en Río, vuelta 0-1 en São Paulo, 5-3 en la tanda
        (1001, "2026-10-15 00:30:00", "FT", LIB, "Semi-finals", FLU, PAL, 1, 2, 1, 2, None, None, None, None),
        (1002, "2026-10-22 00:30:00", "PEN", LIB, "Semi-finals", PAL, FLU, 0, 1, 0, 1, None, None, 5, 3),
        # el partido del parte
        (1003, "2026-10-24 22:00:00", "NS", BRA_LIGA, "Regular Season - 31", PAL, BRA, None, None, None, None,
         None, None, None, None),
        # tanda SIN columnas de penales: se cuenta en los Shootout (gana la visita 4-2)
        (1004, "2026-10-10 20:00:00", "PEN", COPA, "Quarter-finals", X, Y, 1, 1, 1, 1, 0, 0, None, None),
        # ida de una llave con la vuelta programada: no cierra nada
        (1005, "2026-10-20 20:00:00", "FT", COPA, "Semi-finals", X, OTRO, 3, 0, 3, 0, None, None, None, None),
        (1006, "2026-10-29 20:00:00", "NS", COPA, "Semi-finals", OTRO, X, None, None, None, None,
         None, None, None, None),
        # partido único con prórroga: 1-1 a 90', 2-1 en el alargue para la visita
        (1007, "2026-10-12 20:00:00", "AET", COPA, "Round of 16", OTRO, Y, 1, 2, 1, 1, 0, 1, None, None),
        # final única
        (1008, "2026-10-18 20:00:00", "FT", COPA, "Final", Y, OTRO, 0, 2, 0, 2, None, None, None, None),
        # 846: Copa del Rey (143) a partido único, resuelta a 90'; y su semifinal (ida y vuelta) no
        (1010, "2026-10-29 19:00:00", "FT", 143, "Round of 128", X, OTRO, 0, 6, 0, 6, None, None, None, None),
        (1011, "2026-10-29 19:00:00", "FT", 143, "Semi-finals", Y, OTRO, 2, 1, 2, 1, None, None, None, None),
        (1012, "2026-10-29 19:00:00", "FT", COPA, "Round of 32", X, Y, 1, 0, 1, 0, None, None, None, None),
        # 977: EFL Cup, directo a penales sin prórroga (sin marcador de alargue)
        (1013, "2026-10-28 20:00:00", "PEN", 48, "Round of 16", X, Y, 2, 2, 2, 2, None, None, 4, 3),
        # 1017: Copa Paraguay (501), cuartos a partido único resueltos a 90'
        (1014, "2026-10-28 20:00:00", "FT", 501, "Quarter-finals", X, Y, 0, 2, 0, 2, None, None, None, None),
        # 1106: KNVB Beker (90), ronda de 64 a partido único: Groningen 0-2 Emmen
        (1015, "2026-10-29 20:00:00", "FT", 90, "Round of 64", X, Y, 0, 2, 0, 2, None, None, None, None),
        # 1106: la semifinal de la copa de Bélgica (147) es a ida y vuelta: no se afirma a 90'
        (1016, "2026-10-29 20:00:00", "FT", 147, "Semi-finals", X, Y, 1, 0, 1, 0, None, None, None, None),
        # 1384: Copa AUF (930), cuartos 1-1 directo a penales y la API copió el 1-1 en el alargue
        (1017, "2026-11-10 23:00:00", "PEN", 930, "Quarter-finals", X, Y, 1, 1, 1, 1, 1, 1, 0, 3),
        # 1383: Copa AUF a partido único, cuartos resueltos a 90' (Boston River 1-2 Torque)
        (1018, "2026-11-10 19:30:00", "FT", 930, "Quarter-finals", X, Y, 1, 2, 1, 2, None, None, None, None),
        # 1485: Liga Profesional Argentina (128), octavos del Clausura a partido único (0-1 a 90')
        (1485, "2026-11-21 20:00:00", "FT", 128, "Round of 16", X, Y, 0, 1, 0, 1, None, None, None, None),
        # …y una fecha de la fase regular de la misma liga no es eliminatoria
        (1486, "2026-11-01 20:00:00", "FT", 128, "Clausura - 14", X, Y, 0, 1, 0, 1, None, None, None, None),
        # 1384: prórroga real con goles: 1-1 a 90', 1-1 en el alargue (2-2 en total), penales
        (1019, "2026-11-10 23:00:00", "PEN", 143, "Round of 32", X, Y, 2, 2, 1, 1, 1, 1, 4, 2),
        # 1535: Liga MX (262), cuartos a ida y vuelta: con el global empatado pasa el
        # local de la vuelta (mejor ubicado); la final, no (va a prórroga y penales)
        (15351, "2026-11-26 01:00:00", "FT", 262, "Quarter-finals", Y, X, 2, 0, 2, 0, None, None, None, None),
        (15352, "2026-11-29 01:00:00", "FT", 262, "Quarter-finals", X, Y, 2, 0, 2, 0, None, None, None, None),
        (15353, "2026-12-10 01:00:00", "FT", 262, "Final", OTRO, PAL, 1, 0, 1, 0, None, None, None, None),
        (15354, "2026-12-14 01:00:00", "FT", 262, "Final", PAL, OTRO, 1, 0, 1, 0, None, None, None, None),
        # 1608: Coupe de France (66), 32avos 1-1 directo a penales con el alargue rellenado 0-0 por la API;
        # y la final de la misma copa sí va a prórroga
        (1608, "2026-12-19 17:00:00", "PEN", 66, "Round of 64", X, Y, 1, 1, 1, 1, 0, 0, 3, 1),
        (16081, "2027-05-20 19:00:00", "PEN", 66, "Final", X, Y, 1, 1, 1, 1, 0, 0, 3, 1),
        # fase de grupos: nunca es una llave
        (1009, "2026-10-05 20:00:00", "FT", LIB, "Group Stage - 3", PAL, OTRO, 2, 0, 2, 0, None, None, None, None),
    ]
    con.executemany("INSERT INTO fixtures (id, date, status_short, league_id, league_season, league_round, "
                    "home_team_id, away_team_id, goals_home, goals_away, fulltime_home, fulltime_away, "
                    "extratime_home, extratime_away, penalty_home, penalty_away) "
                    "VALUES (?,?,?,?,2026,?,?,?,?,?,?,?,?,?,?,?)", filas)
    tanda = [(X, "Penalty"), (Y, "Penalty"), (X, "Missed Penalty"), (Y, "Penalty"), (X, "Penalty"),
             (Y, "Penalty"), (X, "Missed Penalty"), (Y, "Penalty")]
    con.executemany("INSERT INTO fixture_eventos (fixture_id, minuto, tipo, detalle, equipo_id) "
                    "VALUES (1004, 91, 'Shootout', ?, ?)", [(d, e) for e, d in tanda])
    con.commit()
    con.close()


montar()
from backend import cronologia, eliminatoria  # noqa: E402

d = eliminatoria.desenlace(1002)
check("774: la vuelta 0-1 con 2-2 en el global y 5-3 en la tanda la pasa Palmeiras",
      d and d["avanza"] == PAL and d["eliminado"] == FLU and d["penales"] == "5-3" and d["global"] == "2-2"
      and d["ida"] == 1001 and d["marcador"] == "0-1", d)
check("774: el texto desde Palmeiras dice PASA y desde Fluminense ELIMINADO, con la tanda de su lado",
      eliminatoria.texto_para(d, PAL).startswith("PASA por penales (5-3) tras 2-2")
      and eliminatoria.texto_para(d, FLU).startswith("ELIMINADO por penales (3-5) tras 2-2"),
      (eliminatoria.texto_para(d, PAL), eliminatoria.texto_para(d, FLU)))
d4 = eliminatoria.desenlace(1004)
check("sin columnas de penales, la tanda se cuenta en los Shootout convertidos (2-4, pasa la visita)",
      d4 and d4["penales"] == "2-4" and d4["avanza"] == Y, d4)
check("la ida con la vuelta programada no cierra la llave (avanza None, nunca adivinado)",
      eliminatoria.desenlace(1005)["avanza"] is None, eliminatoria.desenlace(1005))
d7 = eliminatoria.desenlace(1007)
check("partido único con prórroga: pasa quien ganó el alargue", d7 and d7["avanza"] == Y and d7["prorroga"], d7)
check("final única: pasa el ganador", eliminatoria.desenlace(1008)["avanza"] == OTRO)
check("la fase de grupos no es una llave", eliminatoria.desenlace(1009) is None)
check("846: Copa del Rey a partido único resuelta a 90' (0-6): pasa la visita",
      eliminatoria.desenlace(1010)["avanza"] == OTRO, eliminatoria.desenlace(1010))
check("846: la semifinal de la Copa del Rey es a ida y vuelta: a 90' no se afirma",
      eliminatoria.desenlace(1011)["avanza"] is None, eliminatoria.desenlace(1011))
check("846: una copa fuera de la lista sigue sin afirmar a 90'",
      eliminatoria.desenlace(1012)["avanza"] is None, eliminatoria.desenlace(1012))
check("un partido sin terminar no es una llave", eliminatoria.desenlace(1003) is None)
# 1166 (Aurora–Independiente Petrolero): la vuelta por jugar trae la ida y el global
_pv = eliminatoria.previa(1006)
check("1166: la vuelta sin jugar trae la ida (3-0) y el global desde el local de hoy (0-3), sin quién pasa",
      _pv and _pv["ida"] == 1005 and _pv["marcadorIda"] == "3-0" and _pv["global"] == "0-3" and "avanza" not in _pv, _pv)
check("1166: un partido de liga, una ida o uno terminado no traen llave previa",
      eliminatoria.previa(1003) is None and eliminatoria.previa(1005) is None and eliminatoria.previa(1002) is None)
check("977: la EFL Cup que va directo a penales no tuvo prórroga; la tanda la gana el local",
      eliminatoria.desenlace(1013)["prorroga"] is False and eliminatoria.desenlace(1013)["avanza"] == X,
      eliminatoria.desenlace(1013))
check("977: con marcador de alargue (1004) sí hubo prórroga", eliminatoria.desenlace(1004)["prorroga"] is True)
check("1384: el «alargue» que copia el 1-1 de los 90 sin sumarlo al total no es prórroga; la tanda la gana la visita",
      eliminatoria.desenlace(1017)["prorroga"] is False and eliminatoria.desenlace(1017)["avanza"] == Y,
      eliminatoria.desenlace(1017))
check("1384: un 1-1 en el alargue que SÍ suma al total (2-2) es prórroga de verdad",
      eliminatoria.desenlace(1019)["prorroga"] is True, eliminatoria.desenlace(1019))
check("1608: Coupe de France, el empate de 32avos va directo a penales (sin prórroga) aunque la API rellene el alargue",
      eliminatoria.desenlace(1608)["prorroga"] is False and eliminatoria.desenlace(1608)["avanza"] == X,
      eliminatoria.desenlace(1608))
check("1608: la final de la Coupe de France sí tiene prórroga",
      eliminatoria.desenlace(16081)["prorroga"] is True, eliminatoria.desenlace(16081))
check("1485: Liga Profesional Argentina, octavos a partido único resueltos a 90': avanza Barracas (la visita)",
      eliminatoria.desenlace(1485)["avanza"] == Y, eliminatoria.desenlace(1485))
check("1485: una fecha de la fase regular de la misma liga no es una llave",
      eliminatoria.desenlace(1486) is None, eliminatoria.desenlace(1486))
check("1535: Liga MX, cuartos con el global empatado (2-2) sin prórroga: pasa el local de la vuelta",
      eliminatoria.desenlace(15352)["avanza"] == X and eliminatoria.pasa_si_empata(15352) == X,
      eliminatoria.desenlace(15352))
check("1535: en la final de la Liga MX el global empatado no se afirma (prórroga y penales); la ida tampoco",
      eliminatoria.desenlace(15354)["avanza"] is None and eliminatoria.pasa_si_empata(15354) is None
      and eliminatoria.pasa_si_empata(15351) is None, eliminatoria.desenlace(15354))
check("1383: la Copa AUF es a partido único: cuartos 1-2 a 90' → avanza la visita",
      eliminatoria.desenlace(1018)["avanza"] == Y, eliminatoria.desenlace(1018))
check("1017: Copa Paraguay a partido único resuelta a 90': pasa la visita",
      eliminatoria.desenlace(1014)["avanza"] == Y, eliminatoria.desenlace(1014))
check("1106: KNVB Beker a partido único resuelta a 90': pasa Emmen (la visita)",
      eliminatoria.desenlace(1015)["avanza"] == Y, eliminatoria.desenlace(1015))
check("1106: la semifinal de la copa de Bélgica (ida y vuelta) no se afirma con la ida",
      eliminatoria.desenlace(1016)["avanza"] is None, eliminatoria.desenlace(1016))
rec = eliminatoria.recientes(PAL, "2026-10-24 22:00:00")
check("las llaves recientes de Palmeiras antes del Bragantino: la semifinal, pasada",
      [(r["fixtureId"], r["pasa"]) for r in rec] == [(1002, True)], rec)

# el timeline: el marcador sigue siendo el de 90', la llave va en el título
ev = cronologia.eventos_de(PAL, "Palmeiras", "2026-10-01", "2026-10-23")
vuelta = [e for e in ev if e["fecha"] == "2026-10-22"]
check("774: el timeline dice «Derrota 0-1 ante Fluminense · PASA por penales (5-3)…» y lo destaca",
      vuelta and vuelta[0]["tipo"] == "derrota" and "PASA por penales (5-3)" in vuelta[0]["titulo"]
      and vuelta[0]["marcador"] == "0-1" and vuelta[0]["destacado"], vuelta)
ev_flu = cronologia.eventos_de(FLU, "Fluminense", "2026-10-01", "2026-10-23")
check("desde Fluminense la misma noche es una victoria a 90' y ELIMINADO",
      any("ELIMINADO por penales (3-5)" in e["titulo"] and e["tipo"] == "resultado" for e in ev_flu), ev_flu)
directo = cronologia.eventos_de(PAL, "Palmeiras", "2026-10-01", "2026-10-23", rival_id=FLU)
check("el enfrentamiento directo dice quién pasa", any("pasa Palmeiras por penales (5-3)" in e["titulo"]
                                                       for e in directo if e["equipo"] == "ambos"), directo)

# el parte que lo contradice
from backend.analisis import parte  # noqa: E402

fx = {"id": 1003, "date": "2026-10-24 22:00:00", "home_team_id": PAL, "away_team_id": BRA}
nombres = {"a": "Palmeiras", "b": "Bragantino"}
malo = {"equipos": {"a": {"bloques": {"C": {"nota": "C4 🔶: la racha se cortó el 22/10 con la eliminación en "
                                                    "semifinales de Libertadores (0-1, 2-2 global, penales)."}}},
                    "b": {}},
        "lecturaSad": {"contextoEmocional": "Palmeiras quedó eliminado de la Libertadores por penales hace 48 h."}}
al = parte.alertas_eliminatoria(malo, fx, nombres)
check("774: el parte que da a Palmeiras eliminado suena ELIMINATORIA-AL-REVES (una por lado)",
      [a["codigo"] for a in al] == ["ELIMINATORIA-AL-REVES"] and al[0]["equipo"] == "a"
      and "PASA por penales" in al[0]["detalle"], al)
bueno = {"equipos": {"a": {"bloques": {"D": {"nota": "pasó a la final de la Libertadores por penales hace 48 h; "
                                                     "evitó la eliminación en la tanda"}}}, "b": {}},
         "documentos": [{"id": "ensayo", "cuerpo": "Bragantino quedó eliminado de la Copa do Brasil en agosto."}]}
check("lo correcto, la negación («evitó la eliminación») y la eliminación de OTRO equipo no suenan",
      parte.alertas_eliminatoria(bueno, fx, nombres) == [], parte.alertas_eliminatoria(bueno, fx, nombres))
activa = {"equipos": {"a": {"bloques": {"D": {"nota": "eliminó a Fluminense en la Libertadores por penales."}}},
                      "b": {}},
          "lecturaSad": {"contextoEmocional": "Palmeiras clasificó a la final eliminando a Fluminense por "
                                             "penales en la Libertadores; Fluminense quedó eliminado."}}
check("«eliminó a Fluminense» y la frase que nombra a los dos equipos no suenan",
      parte.alertas_eliminatoria(activa, fx, nombres) == [], parte.alertas_eliminatoria(activa, fx, nombres))
fx_flu = {"id": 1010, "date": "2026-10-25 22:00:00", "home_team_id": FLU, "away_team_id": BRA}
al_flu = parte.alertas_eliminatoria({"equipos": {"a": {"bloques": {"D": {"nota": "llega finalista de la "
                                                                                  "Libertadores, con la moral alta."}}},
                                                 "b": {}}}, fx_flu, {"a": "Fluminense", "b": "Bragantino"})
check("al revés también: dar por finalista al eliminado suena", [a["equipo"] for a in al_flu] == ["a"], al_flu)

# 1031 (Luqueño): pasó octavos por penales y cayó en cuartos en la misma copa;
# «eliminado de la Copa Paraguay» es la llave de cuartos
_rec_orig = eliminatoria.recientes
_ll1031 = [{"fixtureId": 1639172, "competicion": "Copa Paraguay", "penales": "2-4", "pasa": True,
            "texto": "pasó por penales", "rival": "Nacional Asunción"},
           {"fixtureId": 1644000, "competicion": "Copa Paraguay", "penales": None, "pasa": False,
            "texto": "quedó eliminado", "rival": "Deportivo Recoleta"}]
try:
    eliminatoria.recientes = lambda tid, antes, dias=30: _ll1031 if tid == 1 else []
    _fx1031 = {"home_team_id": 1, "away_team_id": 9, "date": "2026-10-31 20:00:00"}
    _nom1031 = {"a": "Sportivo Luqueño", "b": "Nacional"}
    _al1031 = parte.alertas_eliminatoria({"equipos": {"a": {"nota": "Luqueño: cuatro derrotas en cinco, eliminado "
                                                                    "de la Copa Paraguay y su DT pidiendo apoyo."}}},
                                         _fx1031, _nom1031)
    _al1031b = parte.alertas_eliminatoria({"equipos": {"a": {"nota": "En octavos quedó eliminado por Nacional "
                                                                     "Asunción en la Copa Paraguay."}}},
                                          _fx1031, _nom1031)
finally:
    eliminatoria.recientes = _rec_orig
check("1031: con una llave posterior de la misma copa que lo eliminó, «eliminado de la Copa» no suena; "
      "nombrar al rival de la llave que pasó, sí",
      _al1031 == [] and [a["equipo"] for a in _al1031b] == ["a"], (_al1031, _al1031b))

# 1130 (1632044/1632043, Cerro): pasó a San Lorenzo por penales 5-3 en la copa y
# la apertura del DTP de Cerro decía «eliminado de la copa por este rival»; la
# frase no nombra la copa ni a Cerro y vivía en el DTP, que se leía suelto
_ll1130 = [{"fixtureId": 1644260, "competicion": "Copa Paraguay", "penales": "5-3", "pasa": True,
            "texto": "pasó por penales (5-3)", "rival": "San Lorenzo", "rivalId": 9}]
try:
    eliminatoria.recientes = lambda tid, antes, dias=30: _ll1130 if tid == 1 else []
    _fx1130 = {"home_team_id": 1, "away_team_id": 9, "date": "2026-11-02 20:00:00"}
    _nom1130 = {"a": "Cerro Porteño", "b": "San Lorenzo"}
    _dtp1130 = {"dtp": {"bloques": [{"equipo": "a", "apertura": {"m6": {
        "otros": "Revancha: eliminado de la copa por este rival el 14/10, viene herido."}}}]}}
    _al1130 = parte.alertas_eliminatoria(_dtp1130, _fx1130, _nom1130)
    _al1130b = parte.alertas_eliminatoria({"dtp": {"bloques": [{"equipo": "b", "apertura": {"m6": {
        "otros": "Revancha: eliminado de la copa por este rival el 14/10."}}}]}}, _fx1130, _nom1130)
    _al1130c = parte.alertas_eliminatoria(_dtp1130, {**_fx1130, "away_team_id": 77}, _nom1130)
finally:
    eliminatoria.recientes = _rec_orig
check("1130: la prosa del bloque DTP de Cerro («eliminado por este rival») suena ELIMINATORIA-AL-REVES",
      [a["equipo"] for a in _al1130] == ["a"], _al1130)
check("1130: la misma frase en el bloque del otro equipo, o con otro rival hoy, no se le carga a Cerro",
      _al1130b == [] and _al1130c == [], (_al1130b, _al1130c))

# 1426 (1649062, Defensor–Peñarol, Clausura uruguayo): Peñarol cayó en la Copa
# Uruguay y el parte decía «finalista del Uruguayo» (la LIGA): «uruguay» no se
# busca como pedazo de «uruguayo». Nombrar la copa entera sigue sonando.
_ll1426 = [{"fixtureId": 1640001, "competicion": "Copa Uruguay", "penales": None, "pasa": False,
            "texto": "quedó eliminado", "rival": "Racing Montevideo", "rivalId": 55}]
try:
    eliminatoria.recientes = lambda tid, antes, dias=30: _ll1426 if tid == 2 else []
    _fx1426 = {"home_team_id": 1, "away_team_id": 2, "date": "2026-11-15 23:00:00"}
    _nom1426 = {"a": "Defensor Sporting", "b": "Penarol"}
    _al1426 = parte.alertas_eliminatoria({"equipos": {"b": {"nota": "Peñarol, finalista del Uruguayo el año "
                                                                    "pasado, llega con su once titular."}}},
                                         _fx1426, _nom1426)
    _al1426b = parte.alertas_eliminatoria({"equipos": {"b": {"nota": "Peñarol llega finalista de la Copa "
                                                                     "Uruguay y con la moral alta."}}},
                                          _fx1426, _nom1426)
finally:
    eliminatoria.recientes = _rec_orig
check("1426: «finalista del Uruguayo» (la liga) no suena por la Copa Uruguay; «finalista de la Copa Uruguay» sí",
      _al1426 == [] and [a["equipo"] for a in _al1426b] == ["b"], (_al1426, _al1426b))

# 1456 (20/11/2026, Recoleta–Guaraní 1632066): Recoleta pasó a Libertad por penales
# y la nota del parte citaba el error de La Nación. Citar el error de una fuente no
# es afirmarlo; decirlo sin la fuente equivocada sigue sonando.
_ll1456 = [{"fixtureId": 1632001, "competicion": "Copa Paraguay", "penales": "5-4", "pasa": True,
            "texto": "pasó por penales", "rival": "Libertad", "rivalId": 66}]
try:
    eliminatoria.recientes = lambda tid, antes, dias=30: _ll1456 if tid == 1 else []
    _fx1456 = {"home_team_id": 1, "away_team_id": 2, "date": "2026-11-20 23:00:00"}
    _nom1456 = {"a": "Deportivo Recoleta", "b": "Club Guarani"}
    _al1456 = parte.alertas_eliminatoria({"equipos": {"a": {"nota": "Ojo: La Nación (20/11) publicó por error "
                                                                    "que Recoleta quedó afuera ante Libertad por penales; "
                                                                    "la ficha y ABC dan que pasó Recoleta."}}},
                                         _fx1456, _nom1456)
    _al1456b = parte.alertas_eliminatoria({"equipos": {"a": {"nota": "Recoleta quedó afuera ante Libertad "
                                                                     "por penales."}}}, _fx1456, _nom1456)
    _al1456c = parte.alertas_eliminatoria({"equipos": {"a": {"nota": "Recoleta quedó afuera por penales por un "
                                                                     "error del arquero."}}}, _fx1456, _nom1456)
finally:
    eliminatoria.recientes = _rec_orig
check("1456: la nota que cita el error de La Nación no suena; afirmarlo, con o sin «error del arquero», sí",
      _al1456 == [] and [a["equipo"] for a in _al1456b] == ["a"] and [a["equipo"] for a in _al1456c] == ["a"],
      (_al1456, _al1456b, _al1456c))

# 1524 (28/11/2026, Vélez–Independiente 1651632): cuartos del Clausura a partido
# único; «eliminación directa» es el formato del torneo, no que Vélez quedó afuera.
# Decirlo de verdad («Vélez quedó eliminado en el Clausura») sigue sonando.
_ll1524 = [{"fixtureId": 1651600, "competicion": "Liga Profesional Argentina", "penales": None, "pasa": True,
            "texto": "pasó en los 90", "rival": "Talleres", "rivalId": 77}]
try:
    eliminatoria.recientes = lambda tid, antes, dias=30: _ll1524 if tid == 1 else []
    _fx1524 = {"home_team_id": 1, "away_team_id": 2, "date": "2026-11-28 20:00:00"}
    _nom1524 = {"a": "Velez Sarsfield", "b": "Independiente"}
    _al1524 = parte.alertas_eliminatoria({"equipos": {"a": {"nota": "Cuartos de la Liga Profesional a eliminación "
                                                                    "directa: Vélez llega tras pasar a Talleres."}}},
                                         _fx1524, _nom1524)
    _al1524b = parte.alertas_eliminatoria({"equipos": {"a": {"nota": "Fase de eliminación de la Liga Profesional, "
                                                                     "partido único en el Amalfitani."}}},
                                          _fx1524, _nom1524)
    _al1524c = parte.alertas_eliminatoria({"equipos": {"a": {"nota": "Vélez quedó eliminado de la Liga Profesional "
                                                                     "ante Talleres."}}}, _fx1524, _nom1524)
finally:
    eliminatoria.recientes = _rec_orig
check("1524: «eliminación directa» y «fase de eliminación» (el formato) no suenan; afirmar la eliminación, sí",
      _al1524 == [] and _al1524b == [] and [a["equipo"] for a in _al1524c] == ["a"],
      (_al1524, _al1524b, _al1524c))

# 1499 (24/11/2026, Feyenoord–Porto 1635663): Porto pasó la llave por penales 3-1 y
# el parte lo decía bien, pero «eliminatoria» (el sustantivo) casaba con «elimin».
_ll1499 = [{"fixtureId": 1635600, "competicion": "UEFA Europa League", "penales": "3-1", "pasa": True,
            "texto": "pasó por penales (3-1)", "rival": "Feyenoord", "rivalId": 2}]
try:
    eliminatoria.recientes = lambda tid, antes, dias=30: _ll1499 if tid == 1 else []
    _fx1499 = {"home_team_id": 2, "away_team_id": 1, "date": "2026-11-24 20:00:00"}
    _nom1499 = {"a": "Feyenoord", "b": "FC Porto"}
    _al1499 = parte.alertas_eliminatoria({"equipos": {"b": {"nota": "Porto pasó la eliminatoria del 20/11 por "
                                                                    "penales 3-1 ante Feyenoord; las eliminatorias "
                                                                    "a doble partido le sientan."}}},
                                         _fx1499, _nom1499)
    _al1499b = parte.alertas_eliminatoria({"equipos": {"b": {"nota": "Porto quedó eliminado por penales ante "
                                                                     "Feyenoord."}}}, _fx1499, _nom1499)
finally:
    eliminatoria.recientes = _rec_orig
check("1499: «pasó la eliminatoria» (el sustantivo) no suena; «quedó eliminado» sí",
      _al1499 == [] and [a["equipo"] for a in _al1499b] == ["b"], (_al1499, _al1499b))

# 1580 (16/12/2026, Copa del Rey y Taça): «eliminó al Celta» (Arosa 1654370), «ya
# eliminó al Eibar» (Sant Andreu 1654373), «elimina a» y la URL de Flashscore
# «vianense-elimina-rio-ave» (Vianense 1651285) son lo que el equipo HIZO: no
# suenan. Decir que quedó eliminado sigue sonando.
_ll1580 = [{"fixtureId": 1654300, "competicion": "Copa del Rey", "penales": None, "pasa": True,
            "texto": "pasó en los 90", "rival": "Celta Vigo", "rivalId": 77}]
try:
    eliminatoria.recientes = lambda tid, antes, dias=30: _ll1580 if tid == 1 else []
    _fx1580 = {"home_team_id": 1, "away_team_id": 2, "date": "2026-12-16 20:00:00"}
    _nom1580 = {"a": "Arosa", "b": "Atletico Madrid"}
    _txt1580 = ["El Arosa repite el once que eliminó al Celta en la Copa del Rey.",
                "Arosa ya eliminó al Celta y al Ourense en la Copa del Rey.",
                "En la Copa del Rey el Arosa elimina a un Primera por segunda vez.",
                "Arosa y su rival eliminaron equipos de Primera en la Copa del Rey.",
                "Fuente: https://www.flashscore.es/noticias/arosa-elimina-celta-copa-del-rey/abc/",
                "Fuente: arosa-elimina-al-celta-copa-del-rey (Copa del Rey)."]
    _al1580 = [parte.alertas_eliminatoria({"equipos": {"a": {"nota": x}}}, _fx1580, _nom1580) for x in _txt1580]
    _al1580b = parte.alertas_eliminatoria({"equipos": {"a": {"nota": "Arosa quedó eliminado de la Copa del Rey "
                                                                     "ante el Celta."}}}, _fx1580, _nom1580)
    _al1580c = parte.alertas_eliminatoria({"equipos": {"a": {"nota": "El Celta eliminó al Arosa en la Copa del "
                                                                     "Rey."}}}, _fx1580, _nom1580)
finally:
    eliminatoria.recientes = _rec_orig
check("1580: «eliminó al», «elimina a», «eliminaron equipos» y una URL/slug no suenan; «quedó eliminado» sí",
      all(x == [] for x in _al1580) and [a["equipo"] for a in _al1580b] == ["a"], (_al1580, _al1580b))
# y la forma activa con el equipo de OBJETO sí afirma que lo eliminaron
check("1580: «el Celta eliminó al Arosa» (el eliminado es él) suena", [a["equipo"] for a in _al1580c] == ["a"],
      _al1580c)

print()
print("TODO OK" if not fallos else f"{fallos} FALLA(S)")
sys.exit(1 if fallos else 0)
