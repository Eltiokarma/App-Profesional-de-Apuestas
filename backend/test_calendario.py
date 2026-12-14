"""Test del calendario SAD (backend/calendario.py) — sin red y sin IA.

Cada etiqueta del bloque G2 tiene un criterio NUMÉRICO en el protocolo. Este
test comprueba que se aplica ese criterio y no una impresión: si una etiqueta
se dispara sin el dato que la sostiene, el análisis hereda una mentira barata.

    python -m backend.test_calendario
"""
import os
import sqlite3
import sys
import tempfile
from datetime import datetime, timedelta, timezone

_TMP = tempfile.mkdtemp(prefix="sad-cal-")
os.environ["SAD_DATA_DIR"] = _TMP

from backend import calendario  # noqa: E402

fallos = 0
FOCO, ASCENDIDO, CRISIS, LOCALON, VISITANTE_MALO, BLOQUE, VECINO = 1, 2, 3, 4, 5, 6, 7
JAEN, CADIZ, JAEN_HOY, MIXTO = 8, 9, 10, 11   # 1362
COPA, AMISTOSOS = 143, 667
LIGA, TEMP = 281, 2026


def dia(n: int) -> str:
    """Fecha a N días de HOY. Los partidos del calendario van relativos al
    reloj: con fechas fijas el test caducaba solo (el 30/07/2026 a las 00:00
    UTC, el 'próximo' del 29/07 pasó a ser ayer y 6 checks murieron en verde
    ajeno — una bomba de tiempo, no un test)."""
    return (datetime.now(timezone.utc) + timedelta(days=n)).strftime("%Y-%m-%d 20:00:00")


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'OK ' if cond else 'FALLA'} {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))


def montar():
    con = sqlite3.connect(os.path.join(_TMP, "sad.db"))
    con.executescript("""
        CREATE TABLE teams (id INTEGER PRIMARY KEY, name TEXT);
        CREATE TABLE leagues (id INTEGER PRIMARY KEY, name TEXT);
        CREATE TABLE fixtures (id INTEGER PRIMARY KEY, date TEXT, status_short TEXT, status_long TEXT,
            league_id INTEGER, league_season INTEGER, league_round TEXT, venue_city TEXT,
            home_team_id INTEGER, away_team_id INTEGER, goals_home INTEGER, goals_away INTEGER,
            fulltime_home INTEGER, fulltime_away INTEGER);
        CREATE TABLE entrenadores (team_id INTEGER, coach_id INTEGER, nombre TEXT, desde TEXT);
        CREATE TABLE alineaciones (fixture_id INTEGER, team_id INTEGER, formacion TEXT,
            player_id INTEGER, titular INTEGER, entrenador TEXT);
    """)
    con.executemany("INSERT INTO teams (id, name) VALUES (?,?)", [
        (FOCO, "Equipo Foco"), (ASCENDIDO, "Recién Subido"), (CRISIS, "En Caída"),
        (LOCALON, "Fortín"), (VISITANTE_MALO, "Malo Fuera"), (BLOQUE, "Muro FC"), (VECINO, "Vecino CF"),
        (JAEN, "Real Jaén"), (CADIZ, "Cadiz"), (JAEN_HOY, "Jaén Hoy"), (MIXTO, "Mixto CF")])
    con.execute("INSERT INTO leagues (id, name) VALUES (?, 'Liga Test')", (LIGA,))
    con.execute("INSERT INTO leagues (id, name) VALUES (?, 'Copa del Rey')", (COPA,))
    con.execute("INSERT INTO leagues (id, name) VALUES (?, 'Friendlies Clubs')", (AMISTOSOS,))

    fid = 1000

    def jugado(local, visita, gh, ga, fecha, ciudad="Ciudad A", temporada=TEMP, liga=LIGA):
        nonlocal fid
        fid += 1
        con.execute("INSERT INTO fixtures (id, date, status_short, status_long, league_id, league_season, "
                    "venue_city, home_team_id, away_team_id, goals_home, goals_away, fulltime_home, fulltime_away) "
                    "VALUES (?,?, 'FT','Match Finished', ?,?,?,?,?,?,?,?,?)",
                    (fid, fecha, liga, temporada, ciudad, local, visita, gh, ga, gh, ga))

    def programado(local, visita, fecha, ciudad="Ciudad A"):
        nonlocal fid
        fid += 1
        con.execute("INSERT INTO fixtures (id, date, status_short, status_long, league_id, league_season, "
                    "venue_city, home_team_id, away_team_id) VALUES (?,?, 'NS','Not Started', ?,?,?,?,?)",
                    (fid, fecha, LIGA, TEMP, ciudad, local, visita))
        return fid

    # historia del foco (para el descanso) y de cada rival
    jugado(FOCO, VECINO, 1, 1, dia(-8))

    # ASCENDIDO: sin partidos en esta liga la temporada pasada, pero con historia
    jugado(ASCENDIDO, VECINO, 0, 0, "2025-05-01 20:00:00", temporada=TEMP - 1)
    con.execute("UPDATE fixtures SET league_id=999 WHERE home_team_id=? AND league_season=?",
                (ASCENDIDO, TEMP - 1))  # jugó, pero en OTRA categoría
    # (antes de la racha de CRISIS: un empate en medio la cortaría, y con razón)
    jugado(ASCENDIDO, CRISIS, 1, 1, dia(-30))

    # CRISIS: 3 derrotas seguidas, RECIENTES (1362: la racha cuenta dentro de
    # CRISIS_VENTANA_DIAS; con fechas fijas de julio este caso caducaba solo)
    for n in (-25, -18, -11):
        jugado(VECINO, CRISIS, 2, 0, dia(n))

    # 1362, Real Jaén: tres eliminatorias de copa perdidas con uno de arriba,
    # años atrás, y un amistoso de agosto. No es crisis.
    jugado(CADIZ, VECINO, 1, 0, dia(-40))   # Cádiz tiene liga: categoría «primera»
    for fecha in ("2023-11-01 20:00:00", "2024-10-29 20:00:00", "2025-10-29 20:00:00"):
        jugado(JAEN, CADIZ, 0, 3, fecha, liga=COPA, temporada=int(fecha[:4]))
    jugado(JAEN, VECINO, 1, 2, dia(-96), liga=AMISTOSOS)
    # …y la misma copa perdida tres veces DENTRO de la ventana: con uno de
    # categoría superior perder es lo esperado, tampoco hace crisis
    for n in (-30, -20, -10):
        jugado(JAEN_HOY, CADIZ, 0, 3, dia(n), liga=COPA)
    # MIXTO: tres derrotas de liga con un amistoso GANADO en medio: el amistoso
    # ni corta ni suma
    jugado(VECINO, MIXTO, 2, 0, dia(-20))
    jugado(MIXTO, VECINO, 3, 0, dia(-15), liga=AMISTOSOS)
    jugado(VECINO, MIXTO, 2, 0, dia(-10))
    jugado(VECINO, MIXTO, 1, 0, dia(-5))

    # 1227 (c): el foco ya recibió a Fortín (hoy de zona alta) y le ganó
    jugado(FOCO, LOCALON, 2, 1, dia(-20))

    # LOCAL FUERTE: 5 de local, 4 ganados (80%)
    for i, f in enumerate(["2026-05-01", "2026-05-08", "2026-05-15", "2026-05-22", "2026-05-29"]):
        jugado(LOCALON, VECINO, 1 if i < 4 else 0, 0 if i < 4 else 1, f + " 20:00:00", "Ciudad F")

    # VISITA DÉBIL: 5 de visita, 0 ganados
    for f in ["2026-05-02", "2026-05-09", "2026-05-16", "2026-05-23", "2026-05-30"]:
        jugado(VECINO, VISITANTE_MALO, 2, 0, f + " 20:00:00")

    # BLOQUE BAJO: formación 5-3-2 dominante
    for i in range(3):
        fid += 1
        con.execute("INSERT INTO fixtures (id, date, status_short, status_long, league_id, league_season, "
                    "home_team_id, away_team_id, goals_home, goals_away, fulltime_home, fulltime_away) "
                    "VALUES (?,?, 'FT','Match Finished', ?,?,?,?,1,1,1,1)",
                    (fid, f"2026-06-0{i + 1} 20:00:00", LIGA, TEMP, BLOQUE, VECINO))
        con.execute("INSERT INTO alineaciones (fixture_id, team_id, formacion, player_id, titular) "
                    "VALUES (?,?, '5-3-2', ?, 1)", (fid, BLOQUE, 900 + i))

    # próximos del foco, uno por rival a etiquetar
    programado(FOCO, ASCENDIDO, dia(1))
    programado(FOCO, CRISIS, dia(5))
    programado(LOCALON, FOCO, dia(12), "Ciudad F")
    programado(FOCO, VISITANTE_MALO, dia(19))
    con.commit()
    con.close()


def etiquetas(cal, rival):
    for c in cal:
        if c["rival"] == rival:
            return {e["codigo"]: e for e in c["etiquetas"]}
    return {}


def main():
    montar()
    cal = calendario.calendario_de(FOCO, n=4)
    check("devuelve los próximos partidos en orden", [c["rival"] for c in cal] ==
          ["Recién Subido", "En Caída", "Fortín", "Malo Fuera"], [c["rival"] for c in cal])
    check("marca local y visitante", [c["condicion"] for c in cal] == ["L", "L", "V", "L"],
          [c["condicion"] for c in cal])
    check("calcula los días entre partidos", cal[1]["diasDescanso"] == 4, cal[1]["diasDescanso"])

    e = etiquetas(cal, "Recién Subido")
    check("RECIÉN ASCENDIDO: sin partidos en esta liga la temporada pasada",
          "RECIEN_ASCENDIDO" in e, list(e))
    check("y avisa de la cuarentena de sus K", "R-KT.2" in e.get("RECIEN_ASCENDIDO", {}).get("nota", ""), e)

    # UNA COPA NO TIENE ASCENSO. No haber jugado la edición anterior es lo
    # normal —se clasifica o no—, y la regla vieja marcaba como «recién
    # ascendidos» a los cuatro equipos de una llave de Sudamericana, con la
    # cuarentena R-KT.2 puesta sin motivo.
    for copa in (11, 13, 2, 3, 848, 130, 930):
        check(f"en la copa {copa} no se etiqueta ascenso",
              not calendario._es_ascendido(ASCENDIDO, copa, TEMP), copa)
    # 1396 (13/11/2026): un torneo de selecciones tampoco tiene ascenso (la
    # Nations League marcaba «recién ascendidas» a casi todas)
    from backend.analisis.escala import torneos_selecciones
    for sel in (5, 1, 32):
        check(f"1396: en el torneo de selecciones {sel} no se etiqueta ascenso",
              sel in torneos_selecciones() and not calendario._es_ascendido(ASCENDIDO, sel, TEMP), sel)
    check("y sin evidencia de haber jugado en OTRA liga tampoco se etiqueta",
          not calendario._es_ascendido(9999, LIGA, TEMP), "equipo sin histórico")

    e = etiquetas(cal, "En Caída")
    check("EN CRISIS con 3 derrotas seguidas", "EN_CRISIS" in e, list(e))
    check("y el dato que lo sostiene", "3 derrotas" in e.get("EN_CRISIS", {}).get("dato", ""), e)

    e = etiquetas(cal, "Fortín")
    check("LOCAL FUERTE solo cuando el rival juega en casa", "LOCAL_FUERTE" in e, list(e))
    check("con su porcentaje real (80%)", "80%" in e.get("LOCAL_FUERTE", {}).get("dato", ""), e)

    e = etiquetas(cal, "Malo Fuera")
    check("VISITA DÉBIL cuando el rival viene de visita", "VISITA_DEBIL" in e, list(e))
    check("y NO se le cuelga LOCAL FUERTE", "LOCAL_FUERTE" not in e, list(e))

    # incidencia 404: en una copa la posición del rival no sale de la tabla de la copa
    con = sqlite3.connect(os.path.join(_TMP, "sad.db"))
    con.execute("INSERT INTO leagues (id, name) VALUES (96, 'Taça de Portugal')")
    con.execute("INSERT INTO fixtures (id, date, status_short, status_long, league_id, league_season, venue_city, "
                "home_team_id, away_team_id) VALUES (5001, ?, 'NS', 'Not Started', 96, ?, 'Ciudad A', ?, ?)",
                (dia(25), TEMP, FOCO, VECINO))
    con.commit()
    con.close()
    _pos_orig = calendario._posiciones
    try:
        calendario._posiciones = lambda liga, temp, bucket, fase=None: {VECINO: 8, ASCENDIDO: 2, CRISIS: 5,
                                                                        LOCALON: 3, VISITANTE_MALO: 7}
        cal_copa = calendario.calendario_de(FOCO, n=6)
    finally:
        calendario._posiciones = _pos_orig
    en_copa = next((c for c in cal_copa if c["fixtureId"] == 5001), {})
    en_liga = next((c for c in cal_copa if c["rival"] == "Recién Subido"), {})
    check("en la copa la posición del rival va vacía; en la liga sale de la tabla",
          en_copa.get("posicionRival") is None and en_copa.get("zonaRival") is None
          and en_liga.get("posicionRival") == 2, (en_copa, en_liga))
    check("y en la copa nadie es «recién ascendido» (la copa no tiene ascenso)",
          all(e["codigo"] != "RECIEN_ASCENDIDO" for e in en_copa.get("etiquetas", [])), en_copa.get("etiquetas"))

    # 1227 (c): ÚLTIMO RIVAL FUERTE DE LOCAL, de local contra uno de zona alta (sin peso)
    ult = next((e for e in en_liga.get("etiquetas", []) if e["codigo"] == "ULTIMO_RIVAL_FUERTE_LOCAL"), None)
    check("1227: de local contra uno de arriba (2.º) trae el último de local contra un fuerte, con fecha y resultado",
          bool(ult) and "Fortín" in ult["dato"] and "2-1" in ult["dato"] and "ganó" in ult["dato"]
          and dia(-20)[:10] in ult["dato"], ult)
    check("1227: y se declara sin peso", bool(ult) and "sin peso" in ult.get("nota", ""), ult)
    otros = [c for c in cal_copa if c["rival"] in ("Malo Fuera", "Fortín", "En Caída")]
    check("1227: no se cuelga contra uno de abajo ni cuando el foco juega de visita",
          len(otros) == 3 and all(e["codigo"] != "ULTIMO_RIVAL_FUERTE_LOCAL" for c in otros for e in c["etiquetas"]),
          [(c["rival"], [e["codigo"] for e in c["etiquetas"]]) for c in otros])

    # 1362: EN CRISIS con derrotas recientes, sin amistosos ni copa contra uno de arriba
    hoy = dia(1)[:10]
    _cod = lambda t: {x["codigo"] for x in calendario.etiquetas_de_rival(t, False, COPA, TEMP, hoy, None)}  # noqa: E731
    check("1362: Real Jaén no está EN CRISIS por copas de 2023-2025 y un amistoso de agosto",
          "EN_CRISIS" not in _cod(JAEN), _cod(JAEN))
    check("1362: perder la copa con uno de categoría superior, aunque sea reciente, no hace crisis",
          "EN_CRISIS" not in _cod(JAEN_HOY), _cod(JAEN_HOY))
    check("1362: un amistoso ganado en medio no corta la racha de liga (3 derrotas → EN CRISIS)",
          "EN_CRISIS" in _cod(MIXTO), _cod(MIXTO))
    check("1362: la misma racha fuera de la ventana ya no es crisis",
          calendario._derrotas_para_crisis(CRISIS, dia(1 + calendario.CRISIS_VENTANA_DIAS)[:10]) == 0
          and calendario._derrotas_para_crisis(CRISIS, hoy) == 3)

    # el criterio manda: sin muestra suficiente no se etiqueta
    cal_pocos = calendario.calendario_de(FOCO, n=1)
    check("con un solo partido pedido, devuelve uno", len(cal_pocos) == 1, len(cal_pocos))

    # BLOQUE BAJO se calcula de la formación real capturada
    et_bloque = calendario.etiquetas_de_rival(BLOQUE, True, 281, 2026, "2026-08-20", None)
    codigos = {x["codigo"] for x in et_bloque}
    check("BLOQUE BAJO desde la formación dominante (5-3-2)", "BLOQUE_BAJO" in codigos, codigos)
    # incidencia 173: un solo partido con 5-3-2 no es formación dominante
    _q_orig = calendario._q
    try:
        calendario._q = lambda sql, args: [{"formacion": "5-3-2", "n": 11}]
        _una = calendario._formacion_dominante(BLOQUE)
        calendario._q = lambda sql, args: [{"formacion": "5-3-2", "n": 11}, {"formacion": "5-3-2", "n": 11},
                                           {"formacion": "4-2-3-1", "n": 11}]
        _dos = calendario._formacion_dominante(BLOQUE)
    finally:
        calendario._q = _q_orig
    check("un solo partido con 5-3-2 no hace formación dominante; dos de tres sí", _una is None and _dos == "5-3-2",
          (_una, _dos))
    # 665 (Osasuna): el 5-4-1 de Ramis no es la formación del DT de hoy (Arrasate, 4-3-3)
    try:
        calendario._q = lambda sql, args: [{"formacion": "4-3-3", "n": 11, "entrenador": "Jagoba Arrasate"},
                                           {"formacion": "5-4-1", "n": 11, "entrenador": "Iñigo Ramis"},
                                           {"formacion": "5-4-1", "n": 11, "entrenador": "Iñigo Ramis"},
                                           {"formacion": "4-3-3", "n": 11, "entrenador": "J. Arrasate"}]
        _dt665 = calendario._formacion_dominante(BLOQUE)
    finally:
        calendario._q = _q_orig
    check("665: la formación dominante es la del DT del último partido, no la del anterior", _dt665 == "4-3-3", _dt665)

    # 493/547 (31/10/2026, decisión del usuario): EQUIPO SORPRESA con el gap de LIGA y
    # nunca para el tercio alto por nivel de su liga
    import backend.app as _app493
    _q493, _niv493, _nl493, _gap493 = (calendario._q, _app493.nivel_a_fecha, calendario._niveles_liga,
                                       calendario._gap)
    _filas493 = [{"league_id": 143, "home_team_id": 7, "gh": 3, "ga": 0}] * 4 + [
        {"league_id": 281, "home_team_id": 7, "gh": 0, "ga": 1}] * 5
    try:
        calendario._q = lambda sql, args=(): _filas493
        _app493.nivel_a_fecha = lambda t, f=None, fallback=0.5: 2.0
        _g493 = calendario._gap(7, "2026-10-20")
        calendario._q, _app493.nivel_a_fecha = _q493, _niv493
        calendario._gap = lambda t, f: {"gap": -0.8, "nivel": 3.23}
        calendario._niveles_liga = lambda l, tmp, d: (3.5, 3.3, 3.2, 3.0, 2.8, 2.6, 2.4, 2.2, 2.0)
        _alto = {x["codigo"] for x in calendario.etiquetas_de_rival(BLOQUE, True, 281, 2026, "2026-08-20", None)}
        calendario._gap = lambda t, f: {"gap": -0.8, "nivel": 2.2}
        _bajo = {x["codigo"] for x in calendario.etiquetas_de_rival(BLOQUE, True, 281, 2026, "2026-08-20", None)}
    finally:
        calendario._q, _app493.nivel_a_fecha, calendario._niveles_liga, calendario._gap = (
            _q493, _niv493, _nl493, _gap493)
    check("493: el gap de la etiqueta sale de los últimos 5 de LIGA (las copas ganadas no inflan la forma)",
          _g493 is not None and _g493["gap"] > 0, _g493)
    check("493: un equipo del tercio alto por nivel de su liga no es EQUIPO SORPRESA (Lanús); uno de abajo, sí",
          "EQUIPO_SORPRESA" not in _alto and "EQUIPO_SORPRESA" in _bajo, (_alto, _bajo))

    # CLÁSICO: mismo municipio, y se declara parcial
    et_vecino = calendario.etiquetas_de_rival(LOCALON, True, 281, 2026, "2026-08-20", "Ciudad F")
    cl = next((x for x in et_vecino if x["codigo"] == "CLASICO"), None)
    check("CLÁSICO por derbi de ciudad", cl is not None, [x["codigo"] for x in et_vecino])
    check("y se marca PARCIAL (una rivalidad nacional no sale de los datos)",
          bool(cl and cl.get("parcial")), cl)
    # CIUDAD DENSA (11/10/2026: Central Español–Nacional y Libertad–Guaraní
    # salían «clásico» por compartir Montevideo / Asunción con media liga)
    densa = calendario.CIUDAD_DENSA
    try:
        calendario.CIUDAD_DENSA = 1
        calendario._clubes_en_ciudad.cache_clear()
        et_densa = calendario.etiquetas_de_rival(LOCALON, True, 281, 2026, "2026-08-20", "Ciudad F")
        check("en una ciudad densa, compartir ciudad ya NO hace clásico",
              all(x["codigo"] != "CLASICO" for x in et_densa), [x["codigo"] for x in et_densa])
    finally:
        calendario.CIUDAD_DENSA = densa
        calendario._clubes_en_ciudad.cache_clear()
    # 1287: en una COPA, la misma ciudad entre ligas distintas no es derbi (Valencia–Tavernes)
    from backend.analisis import escala as _esc1287
    _lv, _ec = _esc1287.liga_vigente, _esc1287.es_copa
    try:
        _esc1287.es_copa = lambda lid, nombre=None: lid == 143
        _esc1287.liga_vigente = lambda tid, f: {1: 140}.get(tid)
        _c1287 = calendario.etiquetas_de_rival(LOCALON, True, 143, 2026, "2026-08-20", "Ciudad F", equipo_id=1)
        _esc1287.liga_vigente = lambda tid, f: 140
        _c1287b = calendario.etiquetas_de_rival(LOCALON, True, 143, 2026, "2026-08-20", "Ciudad F", equipo_id=1)
    finally:
        _esc1287.liga_vigente, _esc1287.es_copa = _lv, _ec
    check("1287: cruce de copa con el modesto de la misma ciudad sin su liga → no es CLÁSICO; "
          "los dos de la misma liga en la copa → sí",
          all(x["codigo"] != "CLASICO" for x in _c1287) and any(x["codigo"] == "CLASICO" for x in _c1287b),
          ([x["codigo"] for x in _c1287], [x["codigo"] for x in _c1287b]))
    check("los clásicos documentados casan por nombre, en cualquier orden y con acentos",
          calendario.clasico_documentado("Peñarol", "Club Nacional")
          and calendario.clasico_documentado("Cerro Porteño", "Olimpia")
          and calendario.clasico_documentado("Boca Juniors", "River Plate"))
    check("y un partido de capital cualquiera no es clásico",
          not calendario.clasico_documentado("Central Espanol", "Club Nacional")
          and not calendario.clasico_documentado("Sportivo Ameliano", "Tacuary"))
    check("480/549: clásicos nacionales sin vecindad (Derby del Sole, Clássico da Saudade); 422: Luqueño–Recoleta no es derbi",
          calendario.clasico_nacional("Napoli", "AS Roma") and calendario.clasico_nacional("Palmeiras", "Santos")
          and not calendario.clasico_nacional("Napoli", "Lazio")
          and calendario.no_clasico("Sportivo Luqueno", "Deportivo Recoleta"))

    # el bloque G del EFE relleno por código: lo que antes copiaba el modelo
    items = calendario.items_para_efe(FOCO)
    check("items_para_efe: un item por partido con la forma del esquema",
          len(items) == 4 and all(set(i) == {"rival", "fecha", "condicion", "etiquetas", "posicion", "nota"}
                                  for i in items), items[:1])
    crisis = next((i for i in items if i["rival"] == "En Caída"), {})
    check("items_para_efe: la etiqueta lleva su dato entre paréntesis",
          any("3 derrotas" in e for e in crisis.get("etiquetas", [])), crisis)
    check("items_para_efe: posición desconocida va 0, no null (lo pide el esquema)",
          all(isinstance(i["posicion"], int) for i in items), [i["posicion"] for i in items])

    # el texto para los skills: sin él, el modelo pagaría por deducir esto
    txt = calendario.texto_para_skills(FOCO)
    check("el texto para skills trae las etiquetas con su dato",
          "NO lo investigues" in txt and "EN CRISIS" in txt and "3 derrotas" in txt, txt[:200])
    check("un equipo sin fixtures da texto vacío (no se inventa)",
          calendario.texto_para_skills(99999) == "", calendario.texto_para_skills(99999))
    # incidencia 293: en la fase liga / de grupos la posición es la de ESA fase
    check("fase con tabla propia: League Stage y Group A sí; previa, Clausura y Regular Season no",
          calendario.fase_con_tabla("League Stage - 3") == "League Stage" and calendario.fase_con_tabla("Group A - 2") == "Group A"
          and calendario.fase_con_tabla("3rd Qualifying Round") is None and calendario.fase_con_tabla("Clausura - 12") is None
          and calendario.fase_con_tabla("Regular Season - 10") is None)

    # 441: el torneo corto en curso con 5+ fechas manda; al arrancar, el año
    _orig_pj, _orig_pos = calendario._max_pj_fase, calendario._posiciones
    try:
        calendario._posiciones = lambda l, t, b, f=None: ({7: 3} if f == "Clausura" else {7: 9})
        calendario._max_pj_fase = lambda l, t, b, f: 6
        _p6 = calendario.posiciones_y_tabla(1, 2026, 0, "Clausura - 7")
        calendario._max_pj_fase = lambda l, t, b, f: 2
        _p2 = calendario.posiciones_y_tabla(1, 2026, 0, "Clausura - 3")
        _pr = calendario.posiciones_y_tabla(1, 2026, 0, "Regular Season - 10")
    finally:
        calendario._max_pj_fase, calendario._posiciones = _orig_pj, _orig_pos
    check("441: con el Clausura andando (6 fechas) la posición sale de su tabla; con 2, del año; sin fases, del año",
          _p6 == ({7: 3}, "Clausura") and _p2 == ({7: 9}, "año") and _pr == ({7: 9}, "año"), (_p6, _p2, _pr))

    from backend.jugadores import choque as _choque  # noqa: E402
    check("843/892: dos saques del mismo equipo a menos de 24 h chocan (Santa Fe, 22 h); a 47 h no",
          _choque("2026-11-02 01:15:00", "2026-11-02 23:10:00") and _choque("2026-11-04 22:00", "2026-11-04 22:00")
          and not _choque("2026-11-02 01:15:00", "2026-11-04 00:15:00"))
    check("1288: 24 h justas también es choque (Cristal el 14/11 21:00 y el 15/11 21:00)",
          _choque("2026-11-14 21:00:00", "2026-11-15 21:00:00") and _choque("2026-11-14 21:00:00", "2026-11-15 22:00:00"))
    # 1574 (14/12/2026, SC Braga): la Taça en Gil Vicente el 16/12 a las 15:00 UTC
    # (hora provisoria, sin estadio) y la Conference con Egnatia el 17/12 a las
    # 20:00 son 29 h: con el umbral de 24 h el calendario los daba como «1 día de
    # descanso» sin conflicto. 36 h justas chocan; 37 h y el Boxing Day (45 h) no.
    from backend.jugadores import HORAS_CHOQUE as _HC  # noqa: E402
    check("1574: 29 h entre dos partidos del mismo equipo es choque (Braga, Taça 16/12 15:00 y Conference 17/12 20:00)",
          _HC == 36 and _choque("2026-12-16 15:00:00", "2026-12-17 20:00:00")
          and _choque("2026-12-16 08:00:00", "2026-12-17 20:00:00")
          and not _choque("2026-12-16 07:00:00", "2026-12-17 20:00:00")
          and not _choque("2026-12-26 15:00:00", "2026-12-28 12:00:00"))
    print("\n" + ("TODO OK" if fallos == 0 else f"{fallos} FALLAS"))
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
