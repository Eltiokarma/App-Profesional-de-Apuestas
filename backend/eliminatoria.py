"""QUIÉN PASÓ UNA ELIMINATORIA, calculado de NUESTRA base (29/10/2026, incidencia 774).

Palmeiras pasó a la final de la Libertadores por penales (0-1 en casa, 2-2 en
el global, 5-3 en la tanda) y el parte del Palmeiras–Bragantino lo dio por
ELIMINADO: el D3, el C4, la caja de sensibilidad y el ensayo se escribieron
sobre la «resaca de la eliminación». El dato estaba en la base —la ficha traía
los nueve `Shootout`— pero ninguna salida calculada lo resumía: el timeline
decía «Derrota 0-1 ante Fluminense» y el veredicto «ganador b» (el 1X2 se juzga
a 90', y eso está bien). Quien lee «derrota 0-1, 2-2 global, penales» sin contar
la tanda completa lo que falta, y lo completó al revés.

Regla: QUIÉN AVANZA NO SE INFIERE DEL MARCADOR. Sale de acá:
- la tanda de penales (`penalty_*` del fixture o, si la ingesta no la trae,
  los `Shootout` convertidos de la ficha);
- el global con el partido de ida (misma liga, temporada y ronda, los mismos
  dos equipos con la localía invertida, terminado y a ≤ 45 días), con goles de
  prórroga incluidos;
- a partido único, el ganador del partido con su prórroga; una ronda de una
  copa que se juega a partido único (`PARTIDO_UNICO`) cierra con el ganador
  a 90' (846).
Sin una de esas tres cosas no se afirma nada: `avanza` queda en None.

Solo lectura y cero requests: lee `fixtures` y `fixture_eventos` como estén
(las bases viejas sin columnas de penales caen a los eventos).
"""
from __future__ import annotations

import re
from datetime import datetime

from backend import db

FIN = ("FT", "AET", "PEN")
# rondas de eliminación directa (inglés de la API y castellano)
_RONDA_KO = re.compile(r"final|semi|quarter|cuartos|octavos|round of|8th|16th|32nd|knockout|play-?offs?\b|"
                       r"preliminary|qualifying|eliminat|1/8|1/4|1/2|repechaje|dieciseisavos", re.I)
# una «fase» de grupos o de liga NO es eliminatoria aunque la ronda tenga número
_RONDA_GRUPOS = re.compile(r"group|grupo|league stage|fase liga|regular season", re.I)


def _q1(sql: str, params: tuple):
    try:
        return db.query_one("sad", sql, params)
    except Exception:  # noqa: BLE001 — base sin la tabla
        return None


def _q(sql: str, params: tuple) -> list:
    try:
        return db.query("sad", sql, params)
    except Exception:  # noqa: BLE001
        return []


def es_eliminatoria(ronda: str | None) -> bool:
    r = ronda or ""
    return bool(_RONDA_KO.search(r)) and not _RONDA_GRUPOS.search(r)


def _g(fila, clave):
    try:
        return fila[clave]
    except (IndexError, KeyError):
        return None


def _penales(f) -> tuple[int, int] | None:
    """(local, visita) de la tanda; None si no hubo o no se sabe."""
    ph, pa = _g(f, "penalty_home"), _g(f, "penalty_away")
    if ph is not None and pa is not None:
        return int(ph), int(pa)
    if (_g(f, "status_short") or "") != "PEN":
        return None
    # la ingesta no trajo la tanda: se cuenta en la ficha, solo los convertidos
    filas = _q("SELECT equipo_id, detalle FROM fixture_eventos WHERE fixture_id=? AND tipo='Shootout'", (f["id"],))
    if not filas:
        return None
    goles = {f["home_team_id"]: 0, f["away_team_id"]: 0}
    for e in filas:
        if (e["detalle"] or "").strip().lower() == "penalty" and e["equipo_id"] in goles:
            goles[e["equipo_id"]] += 1
    return goles[f["home_team_id"]], goles[f["away_team_id"]]


def _goles_totales(f) -> tuple[int, int] | None:
    """Goles con prórroga (`goals_*`); sin ellos, los de 90'."""
    gh = _g(f, "goals_home") if _g(f, "goals_home") is not None else _g(f, "fulltime_home")
    ga = _g(f, "goals_away") if _g(f, "goals_away") is not None else _g(f, "fulltime_away")
    return (int(gh), int(ga)) if gh is not None and ga is not None else None


def _ida(f):
    """El otro partido de la llave: misma liga, temporada y ronda, localía invertida."""
    filas = _q("SELECT * FROM fixtures WHERE league_id=? AND home_team_id=? AND away_team_id=? AND id<>? "
               "AND status_short IN ('FT','AET','PEN') AND date < ?",
               (_g(f, "league_id"), f["away_team_id"], f["home_team_id"], f["id"], str(f["date"])))
    def _dias(x):
        try:
            return (datetime.fromisoformat(str(f["date"])[:19]) - datetime.fromisoformat(str(x["date"])[:19])).days
        except ValueError:
            return 999
    cand = [x for x in filas if _g(x, "league_round") == _g(f, "league_round")
            and _g(x, "league_season") == _g(f, "league_season") and 0 <= _dias(x) <= 45]
    return max(cand, key=lambda x: str(x["date"])) if cand else None


def _vuelta(f) -> bool:
    """¿Hay un partido POSTERIOR de la misma llave (este es la ida)?"""
    return bool(_q("SELECT id FROM fixtures WHERE league_id=? AND home_team_id=? AND away_team_id=? AND id<>? "
                   "AND date > ? AND COALESCE(league_round,'')=? LIMIT 1",
                   (_g(f, "league_id"), f["away_team_id"], f["home_team_id"], f["id"], str(f["date"]),
                    _g(f, "league_round") or "")))


def _final_unica(ronda: str | None) -> bool:
    return (ronda or "").strip().lower() in ("final", "finals", "grand final", "gran final")


# COPAS QUE SE JUEGAN A PARTIDO ÚNICO (incidencia 846, Copa del Rey del 29/10/2026:
# 0-6, 1-2, 0-1… resueltos en los 90' salían sin `avanza`, porque una ronda que
# no sabemos si es a uno o a dos partidos no se afirma). En estas copas cada
# ronda es un partido —salvo las semifinales de las que se juegan a ida y
# vuelta—, así que quien gana a 90' pasa. Lista por id de API-Football.
PARTIDO_UNICO = {143: "Copa del Rey", 45: "FA Cup", 81: "DFB Pokal", 66: "Coupe de France",
                 96: "Taça de Portugal", 137: "Coppa Italia", 48: "EFL Cup",
                 # 1017: Luqueño 0-2 Recoleta, cuartos a partido único
                 501: "Copa Paraguay",
                 # 1106: Groningen 0-2 Emmen (1641972, ronda de 64) salía sin
                 # `avanza`; la KNVB Beker es a partido único hasta la final, y la
                 # copa de Bélgica también, salvo las semifinales (ida y vuelta)
                 90: "KNVB Beker", 147: "Copa de Bélgica",
                 # 1383 (11/11/2026): la Copa AUF Uruguay es a partido único en
                 # todas sus rondas (cuartos: Boston River 1-2 Torque y Liverpool
                 # 1-1 Juventud, directo a penales; sin ida ni vuelta en la base)
                 930: "Copa AUF Uruguay"}
SEMIS_IDA_Y_VUELTA = {143, 96, 137, 48, 147}
# LAS COPAS DE LIGAS CUYO FORMATO NO AFIRMAMOS (1106): una ronda de estas que no
# trae la tanda, el global ni la prórroga queda con `avanza` null a propósito.
# Toda copa nacional de `extractor.LIGAS` va en PARTIDO_UNICO o acá con su
# motivo (lo exige backend/test_arquitectura.py): una copa nueva en la base
# obliga a decidir, en vez de quedar callada en null como la KNVB Beker.
FORMATO_SIN_AFIRMAR = {
    73: "Copa do Brasil: las primeras fases a partido único y desde la tercera a ida y vuelta",
    241: "Copa Colombia: llaves a ida y vuelta (la ida sola no cierra nada)",
    267: "Copa Chile: fases a ida y vuelta según la edición",
    1220: "Copa de la Liga de Chile: fase de grupos y llaves según la edición",
    502: "Copa Bicentenario (Perú): grupos y llaves según la edición",
    1232: "Copa de la Liga (Perú): formato sin confirmar",
    917: "Copa Ecuador: llaves a ida y vuelta en algunas rondas",
    1113: "Copa Venezuela: formato sin confirmar por ronda",
    130: "Copa Argentina: a partido único, sin confirmar contra la base todavía",
    199: "Copa de Grecia: cambió de formato en 2024-25 (fase liga y llaves a ida y vuelta)",
    206: "Copa de Turquía: fase de grupos desde 2024-25; las llaves, sin confirmar",
}
# LIGAS CON FASE FINAL A PARTIDO ÚNICO (22/11/2026, incidencia 1485, Defensa y
# Justicia 0-1 Barracas, octavos del Clausura de la Liga Profesional Argentina:
# `avanza` salía null 7 h después). No son copas (no van a PARTIDO_UNICO ni a la
# regla de las copas nacionales): sus rondas de eliminación (octavos, cuartos,
# semis, final) son un partido, con penales si empatan. Solo las verificadas.
FASE_FINAL_UNICA = {128: "Liga Profesional Argentina: octavos a final a partido único (Apertura y Clausura)"}
# EL GLOBAL EMPATADO LO PASA EL MEJOR UBICADO (30/11/2026, incidencia 1535, Atlas
# 2-2 Toluca, vuelta de cuartos de la Liga MX con 0-2 en la ida: con el 2-0 del
# 45+1 el global quedaba 2-2 y pasaba Atlas, 4.º; la rama jugada del DTP daba a
# Toluca «igualado o arriba» los 90'). En estas ligas, en las llaves a ida y
# vuelta que no son la final, el empate en el global no va a prórroga ni a
# penales: pasa el mejor ubicado de la fase regular, que juega la vuelta de
# local. Solo las verificadas; la final va a prórroga y penales.
GLOBAL_EMPATADO_PASA_LOCAL = {262: "Liga MX: liguilla (cuartos y semis), el mejor ubicado juega la vuelta de "
                                   "local y pasa con el global empatado; la final, a prórroga y penales"}


def pasa_si_empata(fixture_id: int) -> int | None:
    """`pasa_con_global_empatado` por id, para la vuelta de una llave con la ida
    en la base (la rama jugada del veredicto, 1535)."""
    f = _q1("SELECT * FROM fixtures WHERE id=?", (fixture_id,))
    if not f or _ida(f) is None:
        return None
    return pasa_con_global_empatado(f)


def pasa_con_global_empatado(f) -> int | None:
    """El id del que pasa si el global de ESTA vuelta queda empatado sin prórroga
    ni penales (el local, mejor ubicado), o None si la regla no aplica."""
    if _g(f, "league_id") not in GLOBAL_EMPATADO_PASA_LOCAL or _final_unica(_g(f, "league_round")):
        return None
    if "final" == (_g(f, "league_round") or "").strip().lower().split(" - ")[-1]:
        return None
    return f["home_team_id"]
_SEMI = re.compile(r"semi", re.I)


def _ronda_unica(f) -> bool:
    liga = _g(f, "league_id")
    if liga in FASE_FINAL_UNICA:
        return es_eliminatoria(_g(f, "league_round"))
    if liga not in PARTIDO_UNICO:
        return False
    return not (liga in SEMIS_IDA_Y_VUELTA and _SEMI.search(_g(f, "league_round") or ""))


# COPAS SIN PRÓRROGA: EL EMPATE VA DIRECTO A PENALES, SALVO LA FINAL (20/12/2026,
# incidencia 1608, Coupe de France de 32avos del 19/12: St-Pryvé 1-1 Orléans,
# Limonest 1-1 Annecy y Union Cosnoise 0-0 Auxerre salían `prorroga: true` y
# fueron directo a penales, confirmado en France 3, el sitio del FC Annecy y
# Ouest-France). La API rellena el alargue y un 0-0 copiado no se distingue de
# uno jugado (`_alargue_copiado`): la regla de la competición manda.
SIN_PRORROGA = {66: "Coupe de France: el empate a 90' va directo a penales, salvo en la final"}


def _alargue_copiado(f, et) -> bool:
    """EL «MARCADOR DEL ALARGUE» QUE ES EL DE LOS 90 (11/11/2026, incidencia
    1384, Liverpool 1-1 Juventud de la Copa AUF: fue directo a penales y la API
    rellenó `score.extratime` con el 1-1 de los 90). Con prórroga de verdad, los
    goles del partido son los de los 90 MÁS los del alargue; si el alargue
    repite el marcador de los 90, no es cero y el total no lo suma, es una copia.
    Un 0-0 en el alargue no se distingue de una copia de un 0-0: se deja como
    prórroga (lo que la API dice)."""
    ft = (_g(f, "fulltime_home"), _g(f, "fulltime_away"))
    tot = (_g(f, "goals_home"), _g(f, "goals_away"))
    return None not in ft and tuple(et) == ft and sum(et) > 0 and tot == ft


def desenlace(fixture_id: int) -> dict | None:
    """La llave que cerró este partido. None si no es de eliminación directa o
    no terminó. `avanza`/`eliminado` son ids de equipo, o None si no se sabe."""
    f = _q1("SELECT f.*, l.name AS liga FROM fixtures f LEFT JOIN leagues l ON l.id=f.league_id "
            "WHERE f.id=?", (fixture_id,))
    if not f or (_g(f, "status_short") or "") not in FIN:
        return None
    pen = _penales(f)
    if not pen and not es_eliminatoria(_g(f, "league_round")):
        return None
    tot = _goles_totales(f)
    if not tot:
        return None
    h, a = f["home_team_id"], f["away_team_id"]
    ida = _ida(f)
    glob = None
    if ida is not None and _goles_totales(ida):
        gi = _goles_totales(ida)          # en la ida, el local de hoy jugó de visita
        glob = (tot[0] + gi[1], tot[1] + gi[0])
    avanza = None
    et = (_g(f, "extratime_home"), _g(f, "extratime_away"))
    if pen and pen[0] != pen[1]:
        avanza = h if pen[0] > pen[1] else a
    elif glob and glob[0] != glob[1]:
        avanza = h if glob[0] > glob[1] else a
    elif glob and _g(f, "status_short") == "FT" and pasa_con_global_empatado(f):
        avanza = pasa_con_global_empatado(f)   # 1535: el mejor ubicado (local de la vuelta)
    elif ida is None and not _vuelta(f):
        if _g(f, "status_short") == "AET" and None not in et and et[0] != et[1]:
            # la prórroga la decide quien la gana (con ida perdida, el partido entero engaña)
            avanza = h if et[0] > et[1] else a
        elif (_final_unica(_g(f, "league_round")) or _ronda_unica(f)) and tot[0] != tot[1]:
            avanza = h if tot[0] > tot[1] else a
    # el partido de IDA no cierra nada, y una ronda que no sabemos si es a uno o
    # dos partidos tampoco se afirma: `avanza` None, nunca adivinado
    return {
        "fixtureId": fixture_id, "competicion": _g(f, "liga") or "", "ronda": _g(f, "league_round") or "",
        # LA PRÓRROGA SE JUGÓ SI HAY SU MARCADOR (incidencia 977, City–Brighton de
        # la EFL Cup: va directo a penales y salía «prorroga: true» por el PEN)
        "marcador": f"{tot[0]}-{tot[1]}",
        "prorroga": (_g(f, "status_short") == "AET"
                     or (_g(f, "status_short") == "PEN" and None not in et and not _alargue_copiado(f, et)
                         and not (_g(f, "league_id") in SIN_PRORROGA
                                  and not _final_unica(_g(f, "league_round"))))),
        "penales": f"{pen[0]}-{pen[1]}" if pen else None,
        "global": f"{glob[0]}-{glob[1]}" if glob else None,
        "ida": ida["id"] if ida is not None else None,
        "avanza": avanza, "eliminado": (a if avanza == h else h) if avanza else None,
    }


def previa(fixture_id: int) -> dict | None:
    """La llave ANTES de la vuelta: la ida ya jugada y el global con el que se
    arranca (03/11/2026, incidencia 1166: Aurora–Independiente Petrolero, vuelta
    de cuartos con un 0-4 en la ida que estaba en la base, y ni la ficha ni la
    agenda lo decían; el subagente lo sacó de la prensa). No dice quién pasa:
    eso se sabe al terminar (`desenlace`). None si el partido ya terminó, no es
    de eliminación directa o no tiene ida jugada en la base."""
    f = _q1("SELECT f.*, l.name AS liga FROM fixtures f LEFT JOIN leagues l ON l.id=f.league_id "
            "WHERE f.id=?", (fixture_id,))
    if not f or (_g(f, "status_short") or "") in FIN or not es_eliminatoria(_g(f, "league_round")):
        return None
    ida = _ida(f)
    gi = _goles_totales(ida) if ida is not None else None
    if not gi:
        return None
    return {
        "competicion": _g(f, "liga") or "", "ronda": _g(f, "league_round") or "",
        "ida": ida["id"], "fechaIda": str(ida["date"])[:10],
        # en la ida el local de hoy jugó de visita: el marcador va como se jugó
        "marcadorIda": f"{gi[0]}-{gi[1]}",
        "global": f"{gi[1]}-{gi[0]}",
        "nota": ("vuelta de una llave a ida y vuelta: `global` es local-visita de ESTE partido antes de jugarlo; "
                 "quién pasa lo dice `eliminatoria` cuando termine (penales, global o prórroga)"),
    }


def texto_para(d: dict, team_id: int) -> str:
    """«pasa por penales (5-3) tras 2-2 en el global» desde el lado de `team_id`."""
    if not d or not d.get("avanza"):
        return ""
    pasa = d["avanza"] == team_id
    # la tanda y el global, vistos desde este equipo
    def _desde(par: str | None) -> str:
        if not par:
            return ""
        x, y = par.split("-")
        return par if team_id == _local(d) else f"{y}-{x}"
    pen, glob = _desde(d.get("penales")), _desde(d.get("global"))
    verbo = "PASA" if pasa else "ELIMINADO"
    como = (f" por penales ({pen})" if pen else (" en la prórroga" if d.get("prorroga") else ""))
    tras = f" tras {glob} en el global" if glob else ""
    ronda = f" ({d['ronda']})" if d.get("ronda") else ""
    return f"{verbo}{como}{tras}{ronda}"


def _local(d: dict) -> int | None:
    f = _q1("SELECT home_team_id FROM fixtures WHERE id=?", (d["fixtureId"],))
    return f["home_team_id"] if f else None


def recientes(team_id: int, antes: str, dias: int = 30) -> list[dict]:
    """Las llaves cerradas por el equipo en los `dias` anteriores a `antes`
    (sin incluir ese día): lo que un parte puede citar como «eliminado» o
    «clasificado»."""
    try:
        hasta = datetime.fromisoformat(str(antes)[:19])
    except ValueError:
        return []
    from datetime import timedelta
    desde = (hasta - timedelta(days=dias)).strftime("%Y-%m-%d")
    filas = _q("SELECT id FROM fixtures WHERE (home_team_id=? OR away_team_id=?) AND date >= ? AND date < ? "
               "AND status_short IN ('FT','AET','PEN') ORDER BY date",
               (team_id, team_id, desde, hasta.strftime("%Y-%m-%d %H:%M:%S")))
    out = []
    for r in filas:
        d = desenlace(r["id"])
        if d and d.get("avanza"):
            otro = d["eliminado"] if d["avanza"] == team_id else d["avanza"]
            fila = _q1("SELECT name FROM teams WHERE id=?", (otro,))
            out.append({**d, "pasa": d["avanza"] == team_id, "texto": texto_para(d, team_id),
                        "rival": (fila["name"] if fila else "") or "", "rivalId": otro})
    return out
