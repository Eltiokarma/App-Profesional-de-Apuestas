"""El DTP (skill `diagnostico-tactico`) por el camino de Cowork.

Dos piezas, con la misma regla que el TDE: **lo que está en nuestra base se
calcula; lo que es juicio lo escribe quien analiza, estructurado.**

1. `ficha(fixture_id)` — los insumos que salen de la ficha de partido ya
   ingestada (`GET /analisis/cowork/dtp/{id}`): el partido anterior de cada
   equipo (marcador, goles con minuto/autor/asistente, posesión con el
   marcador que la produjo), el XI de referencia con sus carriles, qué cambió
   contra el XI anterior, qué parejas de la misma línea nunca arrancaron
   juntas, los días de descanso, si es primera fecha y —lo que hace girar la
   cadena rodante— la APERTURA que se declaró antes de ese partido anterior,
   para que el cierre se valide contra ella y no contra la memoria.

2. `normalizar_dtp(x, rechazos)` / `leer_dtp(dtp)` — el DTP estructurado del
   parte, UN bloque por equipo foco (como el TDE). Cowork responde las seis
   preguntas del checklist de clasificación del bloque rival; la CLASE
   (improvisado · estructural · estructural no probado · ambiguo) y la vida
   útil las calcula `clasificar_bloque`, con la regla del skill v1.2. Antes el
   DTP era un documento en prosa más una frase: la pizarra salía vacía, la
   cadena no tenía qué cerrar y la clase del bloque no llegaba al TDE.
"""
from __future__ import annotations

import json
import re
import unicodedata
from datetime import datetime, timedelta
from itertools import combinations

from backend import identidad as _identidad
from backend import db as saddb
from backend.analisis import sitio_reglas as _sitio

LADOS = ("a", "b")
_FIN = "(status_short IN ('FT','AET','PEN') OR status_long='Match Finished')"
FICHAS_PAREJAS = 5          # onces capturados que se miran para «≤ 1 vez juntos» (EFE v1.7)
PARTIDOS_PAREJAS = 15       # hasta cuántos partidos atrás se buscan esos onces
ONCES_PAREJAS_MIN = 3       # con menos onces con hoja, «≤ 1 vez juntos» no dice nada
TRAMOS = ("0-25", "25-65", "65-80+")
VIAS = ("pelota_parada", "transicion", "juego_abierto")
NIVELES_RESP = ("principal", "secundario", "estructural")

# ── 1 · insumos calculados ───────────────────────────────────────────────────


def _fixture(fixture_id: int):
    return saddb.query_one(
        "sad",
        "SELECT f.id, f.date, f.league_id, f.league_round, f.home_team_id, f.away_team_id, "
        "ht.name AS home_name, at.name AS away_name "
        "FROM fixtures f JOIN teams ht ON ht.id=f.home_team_id "
        "JOIN teams at ON at.id=f.away_team_id WHERE f.id=?",
        (fixture_id,),
    )


def _anteriores(team_id: int, fecha: str, cuantos: int) -> list:
    """Sin los del homónimo con el id cruzado: el 2-2 de Copa Perú dejaba a
    Atlético Nacional sin partido anterior (1371, backend/partido_ajeno.py)."""
    from backend.partido_ajeno import sql_fuera
    ajeno, p_ajeno = sql_fuera(team_id)
    return saddb.query(
        "sad",
        f"""SELECT f.id, f.date, f.league_id, f.league_round, f.home_team_id, f.away_team_id,
                   COALESCE(f.fulltime_home, f.goals_home) AS gh,
                   COALESCE(f.fulltime_away, f.goals_away) AS ga,
                   ht.name AS home_name, at.name AS away_name, l.name AS liga
            FROM fixtures f JOIN teams ht ON ht.id=f.home_team_id
            JOIN teams at ON at.id=f.away_team_id
            LEFT JOIN leagues l ON l.id=f.league_id
            WHERE (f.home_team_id=? OR f.away_team_id=?) AND f.date < ? AND {_FIN}{ajeno}
            ORDER BY f.date DESC LIMIT ?""",
        (team_id, team_id, fecha, *p_ajeno, cuantos),
    )


def _dias(a: str, b: str) -> int | None:
    try:
        return (datetime.strptime(str(a)[:10], "%Y-%m-%d") - datetime.strptime(str(b)[:10], "%Y-%m-%d")).days
    except ValueError:
        return None


def _titulares(fixture_id: int, team_id: int) -> list[dict]:
    try:
        from backend.nombres import limpiar_nombre
        return [{**dict(f), "jugador": limpiar_nombre(f["jugador"])} for f in saddb.query(
            "sad", "SELECT player_id, jugador, posicion, grid FROM alineaciones "
                   "WHERE fixture_id=? AND team_id=? AND titular=1", (fixture_id, team_id))]
    except Exception:  # noqa: BLE001 — DB anterior a la fase A del DTP
        return []


def _banca(fixture_id: int, team_id: int) -> list[str]:
    try:
        from backend.nombres import limpiar_nombre
        return [limpiar_nombre(f["jugador"]) or "" for f in saddb.query(
            "sad", "SELECT jugador FROM alineaciones WHERE fixture_id=? AND team_id=? AND titular=0",
            (fixture_id, team_id))]
    except Exception:  # noqa: BLE001
        return []


def _goles(tac: dict, team_id: int) -> list[dict]:
    """Los goles del partido con el lado que los recibió. Solo `Goal` (la tanda
    de penales va como `Shootout`) y sin los penales errados."""
    out = []
    for e in tac.get("eventos") or []:
        if (e.get("tipo") or "") != "Goal" or "Missed" in (e.get("detalle") or ""):
            continue
        out.append({"minuto": e.get("minuto"), "extra": e.get("extra") or 0,
                    "aFavor": e.get("equipoId") == team_id, "autor": e.get("jugador") or "",
                    "asistente": e.get("asistente") or "", "detalle": e.get("detalle") or ""})
    return out


def _estado_por_tiempo(goles: list[dict], eventos: list[dict] | None = None) -> dict:
    """Minutos jugados ganando / empatando / perdiendo, desde los minutos de
    gol. Es lo que la regla de posesión condicional (skill v1.2) pide declarar
    junto al porcentaje: el marcador que lo produjo.

    EL AÑADIDO SE JUEGA (incidencia 1113, reaparece de la 572: la ida de UC
    Ecuador 1639721 daba «perdiendo 0» y perdió 1-2 del 90+6 al 90+13). Los
    minutos van sobre el tiempo JUGADO: el añadido del primer tiempo corre el
    segundo, y el partido termina en el último evento del añadido final (de
    `eventos`, la ficha entera; sin ella, de los goles). La prórroga sigue
    fuera: el gol sin `extra` pasado el 90 se queda en el final."""
    def base_extra(e: dict) -> tuple[int, int]:
        m, x = int(e.get("minuto") or 0), int(e.get("extra") or 0)
        return (m - x, x) if x else (m, 0)
    todos = [base_extra(e) for e in (eventos if eventos else goles)]
    e1 = max((x for b, x in todos if b == 45), default=0)
    e2 = max((x for b, x in todos if b == 90), default=0)
    fin = 90 + e1 + e2

    def jugado(g: dict) -> int:
        b, x = base_extra(g)
        if x:
            return 45 + x if b == 45 else b + e1 + x
        return min(b + e1 if b > 45 else b, fin)

    t, dif, acc = 0, 0, {"ganando": 0, "empatando": 0, "perdiendo": 0}
    for g in sorted(goles, key=jugado):
        m = min(max(jugado(g), t), fin)
        acc["ganando" if dif > 0 else "perdiendo" if dif < 0 else "empatando"] += m - t
        t, dif = m, dif + (1 if g["aFavor"] else -1)
    acc["ganando" if dif > 0 else "perdiendo" if dif < 0 else "empatando"] += fin - t
    dominante = max(acc, key=acc.get)
    return {**acc, "dominante": dominante}


def _stat(st: dict, *claves) -> str:
    for c in claves:
        if st.get(c) not in (None, ""):
            return str(st[c])
    return ""


# EJE-DEBUTANTE del EFE v1.7 (25/10/2026): la pareja que arrancó junta UNA vez
# también es nueva (Mainz: los dos penales de la pareja con un partido junta;
# Bolívar: línea de fondo con un partido). Antes era «nunca juntos».
PAREJA_MAX_JUNTOS = 1


def parejas_nuevas_de(xi: list[dict], previos: list[set]) -> list[dict]:
    """Parejas de la misma línea del XI que arrancaron juntas ≤ PAREJA_MAX_JUNTOS
    veces en los onces previos (cada uno, el conjunto de ids titulares)."""
    if not previos:
        return []
    out = []
    for linea in ("D", "M"):
        de_linea = [j for j in xi if (j.get("posicion") or "") == linea and j.get("jugadorId")]
        for x, y in combinations(de_linea, 2):
            juntos = sum(1 for p in previos if x["jugadorId"] in p and y["jugadorId"] in p)
            if juntos <= PAREJA_MAX_JUNTOS:
                out.append({"linea": "defensa" if linea == "D" else "medio",
                            "jugadores": [x["nombre"], y["nombre"]], "vecesJuntos": juntos})
    return out


def _parejas_nuevas(team_id: int, fecha: str, xi: list[dict]) -> list[dict]:
    """Parejas de la MISMA línea del XI de referencia con ≤ 1 titularidad juntas
    en los onces capturados antes (minutos compartidos; el `EJE-DEBUTANTE` del
    EFE v1.7). Es un proxy: mira titularidades en las fichas que hay, no minutos.

    EL ÚLTIMO ONCE CUENTA: el XI de referencia ES ese once, así que la pareja
    ya arrancó junta ahí. Saltarlo daba «0 juntos» a la que debutó en él
    (Barracas, Taborda–Rolón en 1493195, incidencia 623) y marcaba como nueva
    a la que tenía DOS partidos juntos, contra el «≤ 1» del EFE v1.7."""
    # LOS ONCES QUE HAY, NO LOS PARTIDOS (incidencia 777, Carabobo y La Guaira:
    # de los últimos 5 partidos solo uno tenía hoja —la liga venezolana publica
    # pocas— y cada pareja de titulares fijos salía «1 vez juntos», un
    # EJE-DEBUTANTE falso). Se buscan FICHAS_PAREJAS onces con hoja entre los
    # últimos PARTIDOS_PAREJAS; con menos de ONCES_PAREJAS_MIN no se juzga.
    previos = []
    hoy = {j["jugadorId"]: j.get("nombre") for j in xi if j.get("jugadorId")}
    for f in _anteriores(team_id, fecha, PARTIDOS_PAREJAS):
        hoja = {j["player_id"]: j.get("jugador") for j in _titulares(f["id"], team_id) if j["player_id"]}
        # el mismo titular con otro id en esa hoja es el mismo (899, 914)
        equiv = _identidad.ids_equivalentes(hoja, hoy)
        ids = {equiv.get(i, i) for i in hoja}
        if ids:
            previos.append(ids)
        if len(previos) >= FICHAS_PAREJAS:
            break
    if len(previos) < ONCES_PAREJAS_MIN:
        return []
    return parejas_nuevas_de(xi, previos)


def _apertura_previa_reciente(team_id: int, nombre: str, fecha: str, cuantos: int = 5) -> dict | None:
    for k, f in enumerate(_anteriores(team_id, fecha, cuantos)):
        ap = _apertura_previa(nombre, f["id"])
        if ap:
            out = {**ap, "fixtureId": f["id"]}
            if k:
                out["cierreContra"] = _cierre_contra(team_id, f)
            return out
    return None


def _cierre_contra(team_id: int, f) -> dict:
    """EL CIERRE SE VALIDA CONTRA EL PARTIDO DE LA APERTURA, NO CONTRA EL ÚLTIMO
    (incidencia 1035, Libertad: apertura del 23/10 de liga y `partidoAnterior`
    del 27/10 de copa; el cierre no tenía los goles del partido que validaba).
    Con la apertura de un partido anterior al último, viajan su marcador y sus
    goles, y la nota lo dice."""
    from backend.ficha_tactica import tactica_de
    f = dict(f)
    local = f.get("home_team_id") == team_id
    gf, gc = (f.get("gh"), f.get("ga")) if local else (f.get("ga"), f.get("gh"))
    try:
        goles = _goles(tactica_de(f["id"], f.get("home_team_id"), f.get("away_team_id")), team_id)
    except Exception:  # noqa: BLE001 — sin ficha: el marcador alcanza, los goles van vacíos
        goles = []
    return {"fixtureId": f["id"], "fecha": str(f["date"])[:10],
            "rival": (f.get("away_name") if local else f.get("home_name")) or "", "condicion": "L" if local else "V",
            "competicion": f.get("liga") or "", "marcador": {"favor": gf, "contra": gc}, "goles": goles,
            "nota": ("la apertura previa es de un partido ANTERIOR al último (el último no tuvo parte): el "
                     "CIERRE se valida contra ESTE partido, con este marcador y estos goles; "
                     "`partidoAnterior` es otro partido y sirve para el M1 de hoy, no para el cierre")}


def _es_internacional(liga_id, nombre) -> bool:
    from backend.analisis.escala import _INTERNACIONAL_RE
    from backend.jugadores import _ligas_internacionales
    return liga_id in _ligas_internacionales() or bool(_INTERNACIONAL_RE.search(nombre or ""))


def _ultimo_de_liga(team_id: int, fecha: str, a, sin_xi: bool = False, fx=None) -> dict:
    """{"ultimoOnceDeLiga": …} si el último partido fue de copa —o de un torneo
    internacional y hoy se juega la liga, o no tiene once capturado
    (`sin_xi`)— y antes hay uno de liga con once en la base (los 3
    anteriores); si no, {}."""
    from backend.analisis.escala import es_copa
    from backend.ficha_tactica import tactica_de
    # EL ONCE DE LA CHAMPIONS TAMPOCO ES EL DE LA LIGA (07/11/2026, incidencia
    # 1283, Man City 1557465: el último partido fue la Champions con once
    # rotado y hubo que armar a mano el XI de referencia con el de liga del
    # 31/10). Si hoy NO es internacional y el último sí, viaja el de liga.
    _hoy = dict(fx) if fx is not None else {}
    hoy_inter = _es_internacional(_hoy.get("league_id"), _hoy.get("liga") or _hoy.get("league_name"))
    inter = not hoy_inter and _es_internacional(a["league_id"], a["liga"])
    copa = es_copa(a["league_id"], a["liga"]) or inter
    # EL ÚLTIMO DE LIGA SIN ONCE CAPTURADO TAMBIÉN DEJA AL M1 SIN BASE
    # (incidencia 1117, Venezia 1550180: sin el once del 28/10 contra el Inter
    # la referencia salió del de dos partidos atrás, armado a mano, y
    # DTP-REHACER sonó por Helgason y Lauberbach): viaja el último once de liga
    if not copa and not sin_xi:
        return {}
    for f in _anteriores(team_id, str(a["date"]), 3):
        if es_copa(f["league_id"], f["liga"]) or (not hoy_inter and _es_internacional(f["league_id"], f["liga"])):
            continue
        local = f["home_team_id"] == team_id
        ali = ((tactica_de(f["id"], f["home_team_id"], f["away_team_id"]).get("alineaciones") or {})
               .get("local" if local else "visitante")) or {}
        if not ali.get("titulares"):
            continue
        return {"ultimoOnceDeLiga": {
            "fixtureId": f["id"], "fecha": str(f["date"])[:10], "competicion": f["liga"] or "",
            "formacion": ali.get("formacion") or "", "conGrid": bool(ali.get("conGrid")),
            "titulares": [{"nombre": j["nombre"], "posicion": j["posicion"], "carril": j["carril"]}
                          for j in ali.get("titulares") or []],
            "nota": (("el último partido fue internacional" if inter else "el último partido fue de copa")
                     + ": si el once fue alternativo, el M1 se apoya en este"
                     if copa else "el último partido no tiene once capturado: este es el último once de liga en la "
                                  "base, NO el del último partido; el once de ese partido se busca en la prensa "
                                  "antes de tomarlo de referencia")}}
    return {}


def _apertura_previa(nombre: str, fixture_id: int) -> dict | None:
    from backend.analisis import db as efedb
    e = efedb.eslabon_de_fixture(nombre, fixture_id)
    if not e:
        return None
    reg = e.get("registro") or {}
    return {"pronosticoClave": reg.get("pronostico_clave", ""), "apertura": e.get("apertura"),
            "veredicto": reg.get("veredicto", ""), "leccion": reg.get("leccion", "")}


def _primera_fecha(fx) -> bool:
    ronda = str(fx["league_round"] or "")
    return ronda.rstrip().endswith("- 1") or ronda.strip() in ("1", "Round 1", "Matchday 1")


def goles_cuadran(goles: list[dict], gf, gc) -> bool:
    """¿Los eventos de gol dan el marcador de los 90'? El marcador es el de
    `fulltime`, así que los goles de la prórroga (minuto pasado el 90 sin ser
    añadido: 102' de Keita en Mons) no cuentan: Charleroi 0-0 a los 90 salía
    «no cuadran» (incidencia 458; también Alverca y Arouca, 488)."""
    if gf is None or gc is None:
        return False
    en_90 = [g for g in goles if (g.get("minuto") or 0) - (g.get("extra") or 0) <= 90]
    return sum(1 for g in en_90 if g["aFavor"]) == gf and sum(1 for g in en_90 if not g["aFavor"]) == gc


def desambiguar(nombres: dict) -> dict:
    """{id: nombre} con los HOMÓNIMOS separados (incidencia 1040, Estudiantes:
    Tiago y Tomás Palacios salían los dos «T. Palacios» en el XI y en los
    cambios, y el DTP no sabía cuál jugó). Dos ids distintos con el mismo
    nombre visible toman el nombre largo de `jugadores`; si también coincide,
    llevan el id entre paréntesis. Un nombre único no se toca."""
    por_nombre: dict[str, list] = {}
    for i, n in nombres.items():
        por_nombre.setdefault(_plano(n or "").strip(), []).append(i)
    dup = [i for ids in por_nombre.values() if len(ids) > 1 for i in ids if i]
    if not dup:
        return dict(nombres)
    largos = {}
    try:
        largos = {f["id"]: f["nombre"] for f in saddb.query(
            "sad", f"SELECT id, nombre FROM jugadores WHERE id IN ({','.join('?' * len(dup))})", tuple(dup))}
    except Exception:  # noqa: BLE001 — sin la tabla de jugadores, el id separa igual
        largos = {}
    out = dict(nombres)
    for ids in por_nombre.values():
        if len(ids) < 2:
            continue
        cand = {i: largos.get(i) or "" for i in ids}
        distintos = len({_plano(v) for v in cand.values() if v}) == len(ids)
        for i in ids:
            out[i] = cand[i] if distintos else f"{nombres[i]} ({i})"
    return out


def _descanso(team_id: int, anterior: str, fecha: str) -> dict:
    from backend.jugadores import sin_liga_en_la_base
    from backend.analisis.tde import F2_DESCANSO_MAX_DIAS
    motivo = sin_liga_en_la_base(team_id, fecha)
    if motivo:
        return {"diasDescanso": None, "descansoSinDato": motivo}
    dias = jug_dias_descanso(anterior, fecha)
    if dias is not None and dias > F2_DESCANSO_MAX_DIAS:
        return {"diasDescanso": None,
                "descansoSinDato": (f"el último partido oficial en nuestra base es de hace {dias} días: "
                                    "lo que jugó entre medio no se ve; descanso desconocido")}
    return {"diasDescanso": dias}


def insumos_equipo(team_id: int, nombre: str, fx) -> dict:
    from backend.ficha_tactica import tactica_de

    fecha = str(fx["date"])
    ants = _anteriores(team_id, fecha, 2)
    faltan = []
    base = {"equipoId": team_id, "equipo": nombre, "primeraFecha": _primera_fecha(fx)}
    if not ants:
        return {**base, "partidoAnterior": None, "aperturaPrevia": None, "nivelDeDato": "C",
                "faltan": ["sin partido anterior terminado en la base: el DTP abre sin CIERRE "
                           "(«Sin partido anterior en la cadena»)"]}
    a = ants[0]
    local = a["home_team_id"] == team_id
    rival = a["away_name"] if local else a["home_name"]
    gf, gc = (a["gh"], a["ga"]) if local else (a["ga"], a["gh"])
    tac = tactica_de(a["id"], a["home_team_id"], a["away_team_id"])
    ali = (tac.get("alineaciones") or {}).get("local" if local else "visitante") or {}
    xi = ali.get("titulares") or []
    _nom = desambiguar({j.get("jugadorId") or -k: j["nombre"] for k, j in enumerate(xi, 1)})
    xi = [{**j, "nombre": _nom[j.get("jugadorId") or -k]} for k, j in enumerate(xi, 1)]
    goles = _goles(tac, team_id)
    st = ((tac.get("estadisticas") or {}).get("local" if local else "visitante")) or {}
    st_r = ((tac.get("estadisticas") or {}).get("visitante" if local else "local")) or {}
    recibidos = [g for g in goles if not g["aFavor"]]
    cuadran = goles_cuadran(goles, gf, gc)
    ult_liga = _ultimo_de_liga(team_id, fecha, a, sin_xi=not xi, fx=fx)
    if not xi and ult_liga:
        # CON EL ÚLTIMO ONCE DE LIGA, EL M1 SÍ TIENE REFERENCIA (incidencia
        # 1125, Viseu 1575527: la Taça da Liga sin once y `ultimoOnceDeLiga`
        # presente, y `faltan` decía «M1 sin XI de referencia»)
        u = ult_liga["ultimoOnceDeLiga"]
        faltan.append(f"sin alineación capturada del partido anterior: el M1 se apoya en `ultimoOnceDeLiga` "
                      f"(fixture {u['fixtureId']}, {u['fecha']}, {u['competicion']})")
    elif not xi:
        faltan.append("sin alineación capturada del partido anterior: M1 sin XI de referencia "
                      "(`ficha_partido` no la trajo o la liga no da onces)")
    if not goles and (gf or gc):
        faltan.append("hay goles en el marcador pero no eventos: M4 sin minutos ni autores")
    elif goles and not cuadran:
        faltan.append("los eventos de gol no cuadran con el marcador (autogoles mal acreditados "
                      "o eventos incompletos): contrastar con la prensa antes de la autopsia")

    anterior = {
        "fixtureId": a["id"], "fecha": str(a["date"])[:10], "rival": rival,
        "condicion": "L" if local else "V", "competicion": a["liga"] or "",
        "amistoso": "friendl" in (a["liga"] or "").lower(),
        "marcador": {"favor": gf, "contra": gc},
        "goles": goles, "golesCuadran": cuadran,
        "estadoPorTiempo": _estado_por_tiempo(goles, tac.get("eventos") or []) if cuadran else None,
        "posesion": {"valor": _stat(st, "Ball Possession"), "rival": rival,
                     "marcadorFinal": f"{gf}-{gc}",
                     "nota": "regla de posesión condicional (v1.2): el porcentaje vale contra "
                             "ESTE rival y con ESTE marcador; no se importa como rasgo del equipo"},
        "stats": {"tiros": _stat(st, "Total Shots"), "tirosAlArco": _stat(st, "Shots on Goal"),
                  "xg": _stat(st, "expected_goals"), "pases": _stat(st, "Total passes"),
                  "tirosRival": _stat(st_r, "Total Shots"), "xgRival": _stat(st_r, "expected_goals")},
        "xi": {"formacion": ali.get("formacion") or "",
               "entrenador": (ali.get("entrenador") or "") if jug_es_dt(ali.get("entrenador")) else "",
               "conGrid": bool(ali.get("conGrid")),
               "titulares": [{"nombre": j["nombre"], "posicion": j["posicion"], "carril": j["carril"]}
                             for j in xi]},
    }
    # un tercio de los onces capturados no trae grid (24/09: Primera Nacional
    # de Argentina, Liga de Expansión, las Primera B…). Sin grid la posición
    # dice la LÍNEA (D/M/F) pero no el lado: el carril no se deduce de ella.
    if xi and not ali.get("conGrid"):
        anterior["xi"]["sinCarriles"] = (
            "la ficha no trae grid: la posición da la línea (G/D/M/F) pero no el lado. "
            "M2 por carril solo con fuente externa (citala); si no, duelos por línea y "
            "carril «sin dato»")
    # ≥2 recibidos: el skill manda chequear MECANISMO-ABIERTO. El mecanismo en
    # sí (centro y cabezazo, rechace…) NO está en nuestros datos: se señala,
    # no se decide.
    if len(recibidos) >= 2:
        anterior["mecanismoAbiertoCandidato"] = {
            "recibidos": [{"minuto": g["minuto"], "autor": g["autor"], "detalle": g["detalle"]} for g in recibidos],
            "porque": "≥2 goles recibidos en el partido anterior: chequear si comparten mecanismo "
                      "(el mecanismo no está en nuestros datos; lo nombra quien analiza)",
        }
    cambios = None
    if len(ants) > 1 and xi:
        prev = {j["player_id"]: j["jugador"] for j in _titulares(ants[1]["id"], team_id) if j["player_id"]}
        ahora = {j["jugadorId"]: j["nombre"] for j in xi if j.get("jugadorId")}
        if prev and ahora:
            # el mismo jugador con otro id en la hoja anterior no entró ni salió (899)
            prev = {equiv.get(i, i): n for equiv in [_identidad.ids_equivalentes(prev, ahora)] for i, n in prev.items()}
            _uno = desambiguar({**prev, **ahora})
            prev, ahora = {i: _uno[i] for i in prev}, {i: _uno[i] for i in ahora}
            prev_ali = ((tactica_de(ants[1]["id"], ants[1]["home_team_id"], ants[1]["away_team_id"])
                         .get("alineaciones") or {}).get("local" if ants[1]["home_team_id"] == team_id
                                                          else "visitante") or {})
            cambios = {"vsFixtureId": ants[1]["id"], "vsFecha": str(ants[1]["date"])[:10],
                       "entraron": [ahora[i] for i in ahora if i not in prev],
                       "salieron": [prev[i] for i in prev if i not in ahora],
                       "formacionAntes": prev_ali.get("formacion") or "",
                       "formacionAhora": ali.get("formacion") or ""}
    return {
        **base,
        # por horas (769); sin su liga en la base o con el último oficial de hace
        # más de F2_DESCANSO_MAX_DIAS, sin dato: la MISMA regla que el F2 del TDE
        # (1357, Anaitasuna «38 días» con la regional cada semana)
        **_descanso(team_id, str(a["date"]), str(fecha)),
        "partidoAnterior": anterior,
        "cambiosXi": cambios,
        "parejasNuevas": _parejas_nuevas(team_id, fecha, xi) if xi else [],
        # LA APERTURA PREVIA ES LA DEL ÚLTIMO PARTIDO CON PARTE (incidencia 997:
        # Bayern y Dortmund jugaron Pokal sin parte y la cadena se cortaba con
        # las aperturas de liga guardadas): se busca hacia atrás
        "aperturaPrevia": _apertura_previa_reciente(team_id, nombre, fecha),
        # EL ÚLTIMO ONCE DE LIGA, SI EL ÚLTIMO PARTIDO FUE DE COPA (966:
        # Heerenveen con el once rotado de la KNVB Beker sin grid como base del M1)
        **ult_liga,
        # DTP v1.4: para responder la pregunta 6 sobre ESTE bloque (la apertura
        # del rival la lee de acá)
        "casosBloque": casos_bloque(team_id, fecha),
        # DTP v1.6 (cambio 4): el ejecutor de penales sale de la base, no de la
        # «jerarquía»: los penales de la temporada con convertidos y errados
        "penales": penales_temporada(team_id, fecha, competicion=competicion_de(fx["league_id"] if "league_id" in fx.keys() else None)),
        "nivelDeDato": "C" if anterior["amistoso"] or not xi else "B",
        "faltan": faltan,
    }


PENALES_DIAS = 365
PENALES_MUESTRA_MIN = 20   # con menos partidos con eventos en el año, «sin penales» no se afirma


def competicion_de(league_id) -> str:
    """«internacional» (torneo de clubes de la lista de la ingesta) o «nacional»:
    contra esto se lee la `soloCompeticion` de una sanción (1178, 1193)."""
    from backend.jugadores import _ligas_internacionales
    return "internacional" if league_id in _ligas_internacionales() else "nacional"


def penales_temporada(team_id: int, antes: str, dias: int = PENALES_DIAS, competicion: str | None = None) -> dict:
    """Quién tiró los penales del equipo en el último año ANTES de `antes`
    (eventos de la ficha: `Goal` con «Penalty» = convertido, «Missed Penalty» =
    errado; la tanda va como `Shootout` y no cuenta). Solo cubre los partidos
    con ficha capturada: lo dice `partidosConEventos`."""
    try:
        desde = (datetime.strptime(str(antes)[:10], "%Y-%m-%d") - timedelta(days=dias)).strftime("%Y-%m-%d")
        filas = saddb.query(
            "sad",
            "SELECT e.jugador, e.jugador_id, e.detalle FROM fixture_eventos e JOIN fixtures f ON f.id = e.fixture_id "
            "WHERE e.equipo_id = ? AND e.tipo = 'Goal' AND lower(e.detalle) LIKE '%penalty%' "
            "AND lower(e.detalle) NOT LIKE '%own%' AND f.date >= ? AND f.date < ?",
            (team_id, desde, str(antes)[:19]))
        con_ev = saddb.query_one(
            "sad",
            "SELECT COUNT(DISTINCT e.fixture_id) n FROM fixture_eventos e JOIN fixtures f ON f.id = e.fixture_id "
            "WHERE (f.home_team_id = ? OR f.away_team_id = ?) AND f.date >= ? AND f.date < ?",
            (team_id, team_id, desde, str(antes)[:19]))
        jugados = saddb.query_one(
            "sad", f"SELECT COUNT(*) n FROM fixtures WHERE (home_team_id = ? OR away_team_id = ?) AND date >= ? "
                   f"AND date < ? AND {_FIN}", (team_id, team_id, desde, str(antes)[:19]))
    except Exception:  # noqa: BLE001 — base sin eventos: sin dato, no cero
        return {"ejecutores": [], "partidosConEventos": 0, "nota": "sin eventos en la base"}
    # EL AÑO CRUZA EL MERCADO (incidencia 718, 27/10/2026): Sassuolo salía con
    # Pinamonti de ejecutor, que hoy juega en la Lazio, y la Lazio con
    # Artistico, que ya no está en su plantel. Cada ejecutor dice si sigue en
    # la plantilla de hoy (`enPlantilla`; None = sin id o sin plantilla
    # ingestada, no se juzga) y el que se fue no encabeza la lista.
    plantel = _ids_plantel(team_id)
    por = {}
    for f in filas:
        nombre = (f["jugador"] or "").strip()
        if not nombre:
            continue
        jid = f["jugador_id"] if "jugador_id" in f.keys() else None
        # EL MISMO ID ES EL MISMO JUGADOR (incidencia 872: «Esteban Lepaul» 4 y
        # «E. Lepaul» 2, id 163004): se agrupa por id y queda el nombre más largo
        e = por.setdefault(jid or nombre, {"nombre": nombre, "convertidos": 0, "errados": 0, "enPlantilla": None})
        if len(nombre) > len(e["nombre"]):
            e["nombre"] = nombre
        if jid and not e.get("jugadorId"):
            e["jugadorId"] = jid
        if plantel and jid:
            e["enPlantilla"] = jid in plantel
        e["errados" if "missed" in (f["detalle"] or "").lower() else "convertidos"] += 1
    # LA HOJA CON OTRO CLUB MANDA SOBRE LA PLANTILLA (incidencia 1029, Táchira:
    # «L. Gonzalez» enPlantilla true para los penales y en `jueganEnOtroEquipo`
    # de la tabla F1). Una sola regla de «se fue»: `f1_base.juegan_en_otro`.
    try:
        from backend.analisis.f1_base import juegan_en_otro
        otro = juegan_en_otro(team_id, [e.get("jugadorId") for e in por.values() if e.get("jugadorId")], antes)
    except Exception:  # noqa: BLE001 — sin alineaciones nadie se afirma ido
        otro = {}
    for e in por.values():
        if e.get("jugadorId") in otro:
            e["enPlantilla"] = False
            e["juegaEn"] = otro[e["jugadorId"]]["equipo"]
    # EL MISMO JUGADOR CON OTRO ID EN LA PLANTILLA (29/11/2026, incidencia 1528,
    # Antwerp–Anderlecht 1558689: el penal de «M. Cvetkovic» vino con el id
    # 544636 y en la plantilla y las hojas juega con el 398190; salía «ya no
    # están en el plantel» siendo titular). El que el id da ido y ninguna hoja
    # pone en otro club se busca por nombre en el plantel de hoy: con UN solo
    # candidato por la regla de identidad, es él y toma su id.
    sueltos = [e for e in por.values() if e.get("enPlantilla") is False and not e.get("juegaEn")]
    if sueltos:
        nombres = _nombres_plantel(team_id)
        for e in sueltos:
            cand = [pid for pid, ns in nombres.items()
                    if pid != e.get("jugadorId") and any(_identidad.mismo_jugador(e["nombre"], n) for n in ns)]
            if len(cand) == 1:
                e["idEnLosEventos"] = e.get("jugadorId")
                e["jugadorId"] = cand[0]
                e["enPlantilla"] = True
    # EL MISMO JUGADOR CON DOS IDS Y DOS GRAFÍAS (895: «Luis Alí» y «L. Alí» en
    # Potosí): se funde por la regla de identidad
    lista = []
    for e in por.values():
        gem = next((x for x in lista if _identidad.mismo_jugador(x["nombre"], e["nombre"])), None)
        if gem is None:
            lista.append(e)
            continue
        gem["convertidos"] += e["convertidos"]
        gem["errados"] += e["errados"]
        if len(e["nombre"]) > len(gem["nombre"]):
            gem["nombre"] = e["nombre"]
        if gem.get("enPlantilla") is not True and e.get("enPlantilla") is not None:
            gem["enPlantilla"] = e["enPlantilla"]
    # QUIÉN TIRA HOY VA PRIMERO (895: Potosí con S. Plaza, 0 de 10 titular;
    # Querétaro con Homenchenko de baja y operado): la baja vigente de la base y
    # no haber sido titular en los últimos onces bajan al ejecutor; se dicen
    hoy = _estado_ejecutores(team_id, antes, competicion)
    for e in lista:
        x = hoy.get(e.get("jugadorId")) or {}
        if x.get("baja"):
            e["deBaja"] = x["baja"]
        if x.get("titularEnUltimos") is not None:
            e["titularEnUltimos"] = x["titularEnUltimos"]
        # EL TITULAR DE LOS ÚLTIMOS ONCES ESTÁ EN EL CLUB (21/11/2026, incidencia
        # 1465, Cerro 1650503: «E. Rodriguez» 674948, titular 5 de los últimos 10
        # y autor del 2-0, salía «ya no están en el plantel» porque la plantilla de
        # la API lo trae con otro id —354077—). La plantilla no manda sobre las
        # hojas de ESTE equipo; solo la hoja con otro club (`juegaEn`) lo da ido.
        if e.get("enPlantilla") is False and not e.get("juegaEn") and \
                not str(e.get("titularEnUltimos") or "0/").startswith("0/"):
            e["enPlantilla"] = True
    # …y con los mismos penales, el titular antes que el suplente (956, Feyenoord:
    # Ueda suplente 1/1 delante de Valente titular 8 de 9)
    def _tit(e) -> int:
        try:
            return int(str(e.get("titularEnUltimos") or "0/").split("/")[0])
        except ValueError:
            return 0
    ejecutores = sorted(lista, key=lambda e: (e["enPlantilla"] is False, bool(e.get("deBaja")),
                                              str(e.get("titularEnUltimos", "1")).startswith("0/"),
                                              -(e["convertidos"] + e["errados"]), -e["convertidos"], -_tit(e)))
    idos = [e["nombre"] for e in ejecutores if e["enPlantilla"] is False]
    n_ev = (con_ev or {"n": 0})["n"]
    n_jug = max((jugados or {"n": 0})["n"] or 0, n_ev)
    if not ejecutores and n_ev < PENALES_MUESTRA_MIN:
        # CON MUESTRA CORTA NO SE AFIRMA (942: Nice con 13 partidos con eventos
        # en el año «sin penales» y Wahi había convertido dos)
        nota = (f"solo {n_ev} partidos con eventos en la base en el último año: muestra corta, no se afirma "
                "que no tenga penales; el ejecutor sale de la prensa")
    elif not ejecutores and n_jug > n_ev:
        # LOS PARTIDOS SIN FICHA NO SON «SIN PENALES» (incidencia 1121, Boca
        # 1493214: 26 con eventos y «sin penales», pero el River 0-1 Boca del
        # 19/04 —penal de Paredes— no tiene ficha capturada)
        nota = (f"sin penales en los {n_ev} partidos con eventos del último año, pero {n_jug - n_ev} de los "
                f"{n_jug} jugados no tienen eventos en la base: un penal de esos no se ve; el ejecutor se "
                "confirma en la prensa antes de escribir «sin penales»")
    elif not ejecutores:
        nota = "sin penales en los partidos con eventos del último año: decilo así, no «sin dato»"
    elif len(idos) == len(ejecutores):
        nota = (f"ninguno de los que tiraron penales en el año sigue en el plantel ({', '.join(idos)}): "
                "el ejecutor de hoy sale de la prensa, o se dice «sin ejecutor conocido»")
    else:
        nota = "el primero es el que más tiró: va como ejecutor salvo fuente del partido que diga otro"
        if idos:
            nota += f"; ya no están en el plantel: {', '.join(idos)}"
    if ejecutores and n_ev < PENALES_MUESTRA_MIN:
        nota += f" (muestra corta: {n_ev} partidos con eventos; otro ejecutor de la prensa puede tirar)"
    return {"ejecutores": ejecutores, "partidosConEventos": n_ev, "partidosJugados": n_jug, "nota": nota}


def _estado_ejecutores(team_id: int, antes: str, competicion: str | None = None) -> dict:
    """{jugadorId: {baja, titularEnUltimos}}: la baja vigente de la plantilla
    (señal y no desmentida) y las titularidades en los últimos onces."""
    out: dict = {}
    try:
        from backend.jugadores import plantilla_de
        for j in plantilla_de(team_id).get("jugadores") or []:
            b = j.get("baja") or {}
            # la sanción de OTRA competición no baja al ejecutor (1193, Vinícius:
            # la roja de LaLiga no lo saca del penal de la Champions)
            if competicion and b.get("soloCompeticion") and b["soloCompeticion"] != competicion:
                continue
            if b and b.get("lectura") == "senal" and not b.get("desmentida"):
                out.setdefault(j["id"], {})["baja"] = b.get("detalle") or b.get("tipo") or "baja"
    except Exception:  # noqa: BLE001 — sin la capa de jugadores no se marca la baja
        pass
    try:
        from backend.analisis.f1_base import onces_recientes
        rec = onces_recientes(team_id, str(antes)[:19])
        if rec["onces"] >= 5:
            for pid, r in rec["jugadores"].items():
                out.setdefault(pid, {})["titularEnUltimos"] = f"{r['titular']}/{rec['onces']}"
    except Exception:  # noqa: BLE001 — sin alineaciones no se juzga la titularidad
        pass
    return out


def _ejecutor_sancionado(fixture_id: int, lados: dict) -> None:
    """EL EJECUTOR SANCIONADO NO TIRA (incidencia 772, Neymar: roja el 25/10 y
    primer ejecutor del Santos–Palmeiras del 28/10). Cada ejecutor que la base
    da por suspendido para este partido lleva `sancionado` y baja al final."""
    try:
        from backend import sanciones
        sanc = sanciones.de_fixture(fixture_id)
    except Exception:  # noqa: BLE001 — sin eventos no hay inferencia
        return
    for lado, ins in lados.items():
        pen = ins.get("penales") or {}
        sus = (sanc.get(lado) or {}).get("sancionados") or []
        if not pen.get("ejecutores") or not sus:
            continue
        marcados = []
        for e in pen["ejecutores"]:
            x = next((x for x in sus if (x.get("jugadorId") and x["jugadorId"] == e.get("jugadorId"))
                      or _casa_nombre(x.get("nombre") or "", e["nombre"])), None)
            if x:
                e["sancionado"] = x["detalle"]
                marcados.append(e["nombre"])
        if marcados:
            pen["ejecutores"] = sorted(pen["ejecutores"], key=lambda e: "sancionado" in e)
            pen["nota"] = (pen.get("nota") or "") + f"; sancionados para este partido: {', '.join(marcados)}"


def _casa_nombre(uno: str, otro: str) -> bool:
    from backend.analisis.f1_base import mismo_jugador
    return mismo_jugador(uno, otro) or _plano(uno) == _plano(otro)


def _ejecutores_hoy(team_id, fecha: str, fixture_id=None) -> dict:
    """Los ejecutores de la base que pueden tirar HOY: `hay` (alguno sigue en el
    plantel y, con el once oficial ya capturado, es titular) y `nombres` (todos
    los de la base, para reconocer la línea que nombra a uno). Ante la duda
    (base que no responde), `hay` es sí.
    · Incidencia 885 (Konyaspor–Galatasaray): el único ejecutor arrancó en el
      banco; «sin ejecutor entre los titulares» es entonces la respuesta, no un
      hueco.
    · Incidencia 864 (Lille): la línea que nombra a Giroud y agrega «si no está,
      sin ejecutor documentado» NOMBRA al ejecutor."""
    try:
        ej = penales_temporada(team_id, fecha)["ejecutores"]
    except Exception:  # noqa: BLE001 — sin base no se puede dar por bueno «sin ejecutor»
        return {"hay": True, "nombres": []}
    vivos = [e for e in ej if e.get("enPlantilla") is not False and not e.get("deBaja") and not e.get("sancionado")]
    xi = {j["player_id"] for j in _titulares(fixture_id, team_id)} - {None} if fixture_id else set()
    if xi:
        vivos = [e for e in vivos if not e.get("jugadorId") or e["jugadorId"] in xi]
    return {"hay": bool(vivos), "nombres": [e["nombre"] for e in ej]}


def _nombra_ejecutor(linea: str, nombres: list[str]) -> bool:
    """¿La línea nombra a alguno de los ejecutores de la base (por apellido)?"""
    txt = f" {_plano_num(linea)} "
    for n in nombres:
        ap = _plano_num(n).split()
        if ap and len(ap[-1]) >= 3 and f" {ap[-1]} " in txt:
            return True
    return False


def _ids_plantel(team_id: int) -> set[int]:
    """Los ids de la plantilla de HOY (con stats o solo en la lista actual).
    Vacío si no hay ingesta: entonces no se juzga quién sigue."""
    try:
        from backend.jugadores import plantilla_de
        p = plantilla_de(team_id)
    except Exception:  # noqa: BLE001
        return set()
    ids = ({j.get("id") for j in p.get("jugadores") or []}
           | {j.get("jugadorId") for j in p.get("plantelSinStats") or []}) - {None}
    if not ids:
        return ids
    # …Y QUIEN FIGURA EN LAS HOJAS RECIENTES (incidencia 767, Metropolitanos:
    # Riasco convirtió un penal el 25/10 y Ferro fue titular, y salían
    # «enPlantilla: false» porque las stats de la API van atrasadas). Jugó hace
    # días: está en el club.
    try:
        from backend.analisis.f1_base import onces_recientes
        ids |= {pid for pid in onces_recientes(team_id, "9999")["jugadores"] if pid}
    except Exception:  # noqa: BLE001 — sin hojas queda la plantilla
        pass
    return ids


def _nombres_plantel(team_id: int) -> dict[int, set[str]]:
    """Los nombres con que figura cada id del plantel de HOY (plantilla de la
    API y hojas recientes, como `_ids_plantel`). Vacío sin ingesta (1528)."""
    out: dict[int, set[str]] = {}
    try:
        from backend.jugadores import plantilla_de
        p = plantilla_de(team_id)
        for j in (p.get("jugadores") or []) + (p.get("plantelSinStats") or []):
            pid = j.get("id") or j.get("jugadorId")
            if pid and j.get("nombre"):
                out.setdefault(pid, set()).add(j["nombre"])
    except Exception:  # noqa: BLE001 — sin plantilla no se cruza por nombre
        pass
    try:
        from backend.analisis.f1_base import onces_recientes
        for pid, j in (onces_recientes(team_id, "9999")["jugadores"] or {}).items():
            if pid:
                out.setdefault(pid, set()).update(j.get("nombres") or {j.get("nombre") or ""} - {""})
    except Exception:  # noqa: BLE001 — sin hojas queda la plantilla
        pass
    return out


NO_CALCULABLES = [
    {"modulo": "M1", "que": "señal del XI, roles reasignados, vulnerabilidad propia, forma sin balón",
     "porque": "lectura del XI: el XI y sus carriles van arriba, la interpretación es tuya"},
    {"modulo": "M2", "que": "duelos por carril, mismatches, vías de gol, rest defense",
     "porque": "cruce táctico de los dos perfiles"},
    {"modulo": "M2", "que": "las 6 preguntas del checklist del bloque rival",
     "porque": "meses con el modelo, minutos de la línea, oficio de los centrales, banco, plan de "
               "repliegue y si el bloque fue probado bajo presión: investigación. La CLASE la "
               "calcula el backend a partir de tus respuestas"},
    {"modulo": "M4", "que": "disparador, secuencia y responsables de cada gol",
     "porque": "los eventos dan minuto, autor y asistente; la mecánica no (no fabricarla)"},
    {"modulo": "M5", "que": "hasta qué minuto funcionó el plan, peligro real, cronología del giro",
     "porque": "juicio contra la apertura previa que viaja en `aperturaPrevia`"},
]


def ficha(fixture_id: int) -> dict | None:
    fx = _fixture(fixture_id)
    if not fx:
        return None
    lados = {"a": insumos_equipo(fx["home_team_id"], fx["home_name"], fx),
             "b": insumos_equipo(fx["away_team_id"], fx["away_name"], fx)}
    _ejecutor_sancionado(fixture_id, lados)
    return {
        "fixtureId": fixture_id,
        "partido": {"equipoA": fx["home_name"], "equipoB": fx["away_name"], "fecha": str(fx["date"])[:10]},
        **lados,
        "noCalculables": NO_CALCULABLES,
        "nota": "esto NO es el DTP: son los insumos que salen de la ficha ya ingestada. El CIERRE "
                "se valida contra `aperturaPrevia` (lo que se declaró ANTES del partido anterior), "
                "nunca contra la memoria; sin apertura previa, el cierre no emite veredicto.",
    }


# ── 2 · el DTP estructurado del parte ────────────────────────────────────────

_IZQ = {"improvisado", "izq", "izquierda", "no", "reaccion", "reacción"}
_DER = {"estructural", "der", "derecha", "si", "sí", "plan"}
PREGUNTAS = ("p1", "p2", "p3", "p4", "p5", "p6")


def _txt(v) -> str:
    return (v or "").strip() if isinstance(v, str) else ""


def _lista_txt(v) -> list[str]:
    if isinstance(v, str):
        v = [v]
    return [_txt(x) for x in (v or []) if _txt(x)] if isinstance(v, list) else []


def _dict(v) -> dict:
    return v if isinstance(v, dict) else {}


def _col(v) -> str:
    t = _txt(v).lower() if isinstance(v, str) else ("der" if v is True else "izq" if v is False else "")
    return "izq" if t in _IZQ else "der" if t in _DER else "sin dato"


# …y «banco del que persigue», «el banco» a secas: el rol ya dice que arranca
# suplente (Barracas, S. Rosané, incidencia 704)
_DESDE_BANCO = re.compile(r"desde el banco|de suplente|suplente|revulsivo|de cambio|ingresa|entra desde|\bbanco\b",
                          re.I)


def _suplentes_nombrados(banca: list[str], titulares: list[str], texto: str, crudo: str = "") -> list[str]:
    """Los de la banca que el texto nombra, sin los que el texto nombra por un
    titular. Un suplente que casa SOLO por la letra de tolerancia no cuenta si
    un titular casa exacto con esa palabra: Freiburg–Bayern (incidencia 605)
    nombraba a M. Ginter, titular, y la tolerancia lo casaba con C. Günter, del
    banco, y saltaba DTP-REHACER."""
    def exacto(n: str) -> set:
        return {a for a in _apellidos(n) if f" {a} " in f" {texto} "}
    tit_exactos = set().union(*(exacto(t) for t in titulares)) if titulares else set()
    out = []
    ap_tit = set().union(*(set(_apellidos(t)) for t in titulares)) if titulares else set()
    for n in banca:
        if not _apellidos(n) or not _en_referencia(n, texto, crudo):
            continue
        # el titular del mismo apellido tapa al suplente solo si TAMBIÉN casa
        # con la inicial: «J. Castillo» en el texto es el suplente aunque E.
        # Castillo sea titular (Alianza, incidencia 709)
        if any(_en_referencia(t, texto, crudo) and set(_apellidos(t)) & set(_apellidos(n)) for t in titulares):
            continue
        # un nombre de pila compartido no nombra al suplente: «Andrés Rentería»
        # (titular) no es «Faber Andrés Gil» (banco) (Jaguares, incidencia 686)
        if crudo and _solo_como_pila(n, crudo, ap_tit):
            continue
        # …ni el de OTRO que no es titular de este lado: «Gabriel Justino» no es
        # «João Gabriel Castro Santos» del banco (incidencia 1241; la regla vive
        # en identidad.py)
        if crudo and _identidad.solo_como_pila_de_otro(n, crudo):
            continue
        # …ni la pila de un TITULAR que casa por una letra: «Pedro Porro» no es
        # Pedri, del banco (incidencia 1390; la regla vive en identidad.py)
        if crudo and _identidad.casi_solo_como_pila_de(n, crudo, titulares):
            continue
        if not exacto(n) and any(_casi(a, w) for a in _apellidos(n) for w in tit_exactos):
            continue
        # la inicial también nombra: «A. Terrazas» no es J. Terrazas, el arquero
        # suplente (incidencia 638)
        if _inicial_choca(n, crudo):
            continue
        out.append(n)
    return out


def _solo_como_pila(n: str, crudo: str, apellidos_titulares: set) -> bool:
    """Cada mención en el texto de las palabras de `n` va seguida (sin coma)
    del apellido de un titular: es el nombre de pila de ese titular."""
    vistas = 0
    for a in _apellidos(n):
        for m in re.finditer(r"(?:^|[\s,;:/(])([^\s,;:/()]+)", crudo):
            if _plano(m.group(1)).strip() != a:
                continue
            vistas += 1
            sig = re.match(r"\s+([^\s,;:/()]+)", crudo[m.end(1):])
            if not sig or _plano(sig.group(1)).strip() not in apellidos_titulares:
                return False
    return vistas > 0


def _xi_texto(v) -> str:
    """El XI de referencia como texto: el prompt pide «la lista de los 11» y
    varios partes la mandaron como LISTA, que `_txt` dejaba vacía y se
    rechazaba como «vacío o en prosa» (Freiburg–Bayern, Torque–Cerro, Real
    Sociedad–Levante: incidencia 574). Una lista de nombres o de `{nombre}`
    se une con comas."""
    if isinstance(v, (list, tuple)):
        nombres = [_txt(x.get("nombre") if isinstance(x, dict) else x) for x in v]
        return ", ".join(n for n in nombres if n)
    return _txt(v)


def clasificar_bloque(check: dict) -> dict:
    """La clase del bloque con la regla del skill (v1.2).

    3+ respuestas de la columna izquierda en p1-p5 → improvisado (55-65');
    3+ de la derecha → estructural (80-90'). La p6 no cuenta en el recuento:
    es una llave. Un estructural con la p6 en «no» —o sin un caso concreto
    nombrado— es `estructural no probado`: conserva la vida útil, pero la
    alerta de degradación NO se suprime y en el TDE `C1` vale 0.5. Sin 3 de un
    lado (faltan respuestas) → ambiguo: se publican las dos lecturas."""
    r = {p: _col((check or {}).get(p)) for p in PREGUNTAS}
    izq = sum(r[p] == "izq" for p in PREGUNTAS[:5])
    der = sum(r[p] == "der" for p in PREGUNTAS[:5])
    sin = 5 - izq - der
    conteo = {"izquierda": izq, "derecha": der, "sinDato": sin}
    caso = _txt((check or {}).get("casoP6"))
    if not any(v != "sin dato" for v in r.values()):
        return {"clase": "", "vidaUtilMin": "", "alertaDegradacion": None, "conteo": conteo,
                "respuestas": r, "c1Tde": None,
                "motivo": "checklist sin responder: el skill prohíbe dar minutos de vida útil sin clasificar"}
    if izq >= 3:
        return {"clase": "improvisado", "vidaUtilMin": "55-65", "alertaDegradacion": True,
                "conteo": conteo, "respuestas": r, "c1Tde": 1.0,
                "motivo": f"{izq} de 5 insumos del lado improvisado"}
    if der >= 3:
        probado = r["p6"] == "der" and bool(caso)
        motivo = (f"{der} de 5 insumos del lado estructural y probado bajo presión ({caso})" if probado else
                  f"{der} de 5 insumos del lado estructural, pero " +
                  ("la pregunta 6 dice que nunca sostuvo un resultado contra un rival obligado"
                   if r["p6"] == "izq" else
                   "sin caso concreto nombrado en la pregunta 6: sin prueba no se suprime la alerta"))
        return {"clase": "estructural" if probado else "estructural no probado", "vidaUtilMin": "80-90",
                "alertaDegradacion": not probado, "conteo": conteo, "respuestas": r,
                "c1Tde": 0.0 if probado else 0.5, "motivo": motivo}
    return {"clase": "ambiguo", "vidaUtilMin": "55-65 o 80-90", "alertaDegradacion": True,
            "conteo": conteo, "respuestas": r, "c1Tde": None,
            "motivo": f"{izq} a la izquierda, {der} a la derecha y {sin} sin dato: publicar las dos "
                      "lecturas, no elegir la que conviene a la narrativa"}


def _gol(g: dict) -> dict:
    g = _dict(g)
    via = _txt(g.get("via")).lower().replace(" ", "_")
    resp = []
    for x in g.get("responsablesError") or g.get("responsables_error") or []:
        x = _dict(x)
        nivel = _txt(x.get("nivel")).lower()
        if _txt(x.get("jugador")):
            resp.append({"jugador": _txt(x.get("jugador")),
                         "nivel": nivel if nivel in NIVELES_RESP else "",
                         "detalle": _txt(x.get("detalle"))})
    return {"gol": _txt(g.get("gol")), "minuto": g.get("minuto") if isinstance(g.get("minuto"), (int, float)) else None,
            "via": via if via in VIAS else "", "disparador": _txt(g.get("disparador")),
            "secuencia": _txt(g.get("secuencia")), "definicion": _txt(g.get("definicion")),
            "responsablesMerito": _lista_txt(g.get("responsablesMerito") or g.get("responsables_merito")),
            "responsablesError": resp, "absolucion": _txt(g.get("absolucion"))}


def _caso_bloque(x) -> dict | None:
    x = _dict(x)
    caso = _txt(x.get("caso"))
    if not caso:
        return None
    sostuvo = x.get("sostuvo") if isinstance(x.get("sostuvo"), bool) else None
    tipo = _txt(x.get("tipo")).lower().replace(" ", "_").replace("-", "_")
    # DTP v1.5 (cambio 2): el caso completo — con uno más no prueba, un 0-0
    # cuenta solo si el empate le servía al que defendía, quién sostuvo
    # (bloque o arquero) y con qué línea
    return {"sostuvo": sostuvo, "caso": caso,
            "conUnoMenos": x.get("conUnoMenos") is True,
            "conUnoMas": x.get("conUnoMas") is True,
            "tipo": tipo if tipo in TIPOS_CASO else "",
            "sostuvoArquero": x.get("sostuvoArquero") if isinstance(x.get("sostuvoArquero"), bool) else None,
            "linea": _txt(x.get("linea")),
            # DTP v1.6 (cambio 5): sede y competición del caso; si no vienen, la
            # app las toma del partido que se cierra al leer (`casos_bloque`)
            "sede": _sede(x.get("sede")), "competicion": _txt(x.get("competicion"))}


SEDES = ("local", "visita", "neutral")


def _sede(v) -> str:
    t = _txt(v).lower()
    t = {"l": "local", "v": "visita", "visitante": "visita", "de local": "local", "de visita": "visita",
         "neutro": "neutral", "neutra": "neutral"}.get(t, t)
    return t if t in SEDES else ""


TIPOS_CASO = ("ventaja", "empate_que_sirve", "cero_cero")
REGIMENES = ("cualquiera", "persiguiendo")


VEREDICTOS = ("FAVORABLE", "NEUTRO", "DESFAVORABLE")
RAMAS_VEREDICTO = ("igualadoOArriba", "persiguiendo")


def _veredicto(v) -> str:
    t = _txt(v).upper().replace("MATCHUP ", "").strip()
    return t if t in VEREDICTOS else ""


def _veredicto_ramas(x) -> dict:
    x = _dict(x)
    out = {r: {"veredicto": _veredicto(_dict(x.get(r)).get("veredicto")), "razon": _txt(_dict(x.get(r)).get("razon"))}
           for r in RAMAS_VEREDICTO}
    # decisión 17 (DEUDA 51, etapa 3): la rama «arriba», opcional; solo si llega
    arriba = {"veredicto": _veredicto(_dict(x.get("arriba")).get("veredicto")),
              "razon": _txt(_dict(x.get("arriba")).get("razon"))}
    return out | ({"arriba": arriba} if arriba["veredicto"] or arriba["razon"] else {})


def _rama_posesion(x) -> dict:
    x = _dict(x)
    return {"valor": _txt(x.get("valor")), "contraQuien": _txt(x.get("contraQuien")),
            "marcador": _txt(x.get("marcador")), "sede": _txt(x.get("sede"))}


def _posesion(pos: dict) -> dict:
    """DTP v1.5 (cambio 3): la posesión en dos ramas, igualado o arriba y
    persiguiendo. Un parte viejo con la forma plana sigue leyéndose: la plana
    queda arriba y las ramas vacías."""
    return {**_rama_posesion(pos),
            "igualadoOArriba": _rama_posesion(pos.get("igualadoOArriba")),
            "persiguiendo": _rama_posesion(pos.get("persiguiendo"))}


def _piezas(v) -> list[dict]:
    """DTP v1.5 (cambio 6): de quién depende la capa de nombres del M2 —
    duelos con nombre, contenedor del seguro, ejecutor de penales—, con su
    lado. Si una pieza arranca en el banco, el bloque se rehace (rehacer())."""
    out = []
    for x in v or []:
        if isinstance(x, str):
            x = {"nombre": x}
        x = _dict(x)
        nombre = _txt(x.get("nombre"))
        if not nombre:
            continue
        lado = _txt(x.get("lado")).lower()
        out.append({"nombre": nombre, "lado": lado if lado in ("foco", "rival") else "foco",
                    "rol": _txt(x.get("rol"))})
    return out


def _anterior_con_parte(team_id: int, fecha: str, cuantos: int = 5) -> list:
    """[el último partido del equipo antes de `fecha` que tiene parte], o el
    último a secas si ninguno de los `cuantos` anteriores lo tiene."""
    from backend.analisis.parte import _conectar
    ants = _anteriores(team_id, fecha, cuantos)
    if not ants:
        return []
    try:
        with _conectar() as con:
            con_parte = {r[0] for r in con.execute(
                f"SELECT fixture_id FROM parte_cowork WHERE fixture_id IN ({','.join('?' * len(ants))})",
                tuple(a["id"] for a in ants))}
    except Exception:  # noqa: BLE001 — sin la tabla de partes, el último a secas
        con_parte = set()
    return [next((a for a in ants if a["id"] in con_parte), ants[0])]


_GENERICAS_EQUIPO = {"club", "real", "deportivo", "atletico", "sporting", "united", "city", "sport", "athletic",
                     "union", "racing", "olympique", "borussia", "football", "calcio", "futbol"}


def _partido_del_caso(team_id: int, fecha_parte: str, caso: str) -> list:
    """[el partido del que habla el caso]: el anterior (de los 5) cuyo RIVAL
    nombra el texto del caso; si no nombra a ninguno, el último con parte
    (1016). Incidencia 1116, Frankfurt y HSV (1575205): «1-0 sostenido 13'
    ante Köln» (16/10) y «0-0 sostenido 88' ante Stuttgart» (17/10) viajaban
    con el 19/09 de la última apertura con parte, que no era el partido
    cerrado: el cierre se escribió sobre `partidoAnterior`, sin parte."""
    texto = f" {_plano(caso or '')} "
    for a in _anteriores(team_id, fecha_parte, 5) if texto.strip() else []:
        rival = a["away_name"] if a["home_team_id"] == team_id else a["home_name"]
        claves = [t for t in _plano(rival or "").split() if len(t) > 3 and t not in _GENERICAS_EQUIPO]
        if claves and any(f" {t} " in texto for t in claves):
            return [a]
    return _anterior_con_parte(team_id, fecha_parte)


def casos_bloque(team_id: int, antes: str, dias: int = 180) -> list[dict]:
    """Los casos de la pregunta 6 que dejaron los cierres sobre el bloque de
    ESTE equipo (DTP v1.4): en la cohorte c3 el propio partido fue «el caso que
    le faltaba a la 6» unas quince veces, y la apertura siguiente lo volvía a
    buscar a mano. Solo partes anteriores a `antes`, del bloque propio del foco."""
    from backend.analisis.parte import _conectar
    try:
        desde = (datetime.strptime(antes[:10], "%Y-%m-%d") - timedelta(days=dias)).strftime("%Y-%m-%d")
    except ValueError:
        return []
    with _conectar() as con:
        filas = con.execute("SELECT fixture_id, fecha, parte_json FROM parte_cowork WHERE fecha >= ? AND fecha < ? "
                            "ORDER BY fecha DESC", (desde, antes[:10])).fetchall()
    out = []
    for f in filas:
        try:
            bloques = (json.loads(f["parte_json"]).get("dtp") or {}).get("bloques") or []
        except ValueError:
            continue
        con_caso = [b for b in bloques if ((b.get("cierre") or {}).get("casoBloque") or {}).get("caso")]
        if not con_caso:
            continue
        fx = saddb.query_one("sad", "SELECT home_team_id, away_team_id FROM fixtures WHERE id=?", (f["fixture_id"],))
        if not fx:
            continue
        for b in con_caso:
            tid = fx["home_team_id"] if b.get("equipo") == "a" else fx["away_team_id"]
            if tid == team_id:
                caso = {**b["cierre"]["casoBloque"], "deParte": f["fixture_id"], "fecha": (f["fecha"] or "")[:10],
                        "fechaParte": (f["fecha"] or "")[:10]}
                # DTP v1.6: el caso es del partido que ese cierre cerró —el anterior
                # del equipo a la fecha del parte—; de ahí salen la sede y la
                # competición cuando no se escribieron, y la FECHA es la de ese
                # partido, no la del parte (incidencia 762: Rennes jugado el 22/10
                # viajaba con el 25/10 del parte que lo cerró)
                # …y el partido que el cierre cerró es el último CON parte (incidencia
                # 1016, Porto: el cierre del 1575521 cerró la apertura de liga y el caso
                # salía con la fecha y la Champions del PSV, que no tenía parte; la
                # misma regla que `aperturaPrevia`, 997)
                # …salvo que el caso NOMBRE al rival de otro partido (1116)
                ant = _partido_del_caso(team_id, str(f["fecha"] or ""), caso.get("caso") or "")
                if ant:
                    caso["fecha"] = str(ant[0]["date"] or "")[:10] or caso["fecha"]
                if not caso.get("sede") or not caso.get("competicion"):
                    if ant:
                        caso.setdefault("sede", "")
                        caso["sede"] = caso["sede"] or ("local" if ant[0]["home_team_id"] == team_id else "visita")
                        caso["competicion"] = caso.get("competicion") or (ant[0]["liga"] or "")
                        caso["sedeCalculada"] = True
                out.append(caso)
    return out[:6]


def _bloque(x: dict, lado: str) -> dict:
    ap, ci = _dict(x.get("apertura")), _dict(x.get("cierre"))
    m1, m2, m6 = _dict(ap.get("m1")), _dict(ap.get("m2")), _dict(ap.get("m6"))
    vias, rest, pos = _dict(m2.get("viasGol")), _dict(m2.get("restDefense")), _dict(m2.get("posesion"))
    chk = _dict(m2.get("checklistBloqueRival"))
    m5, mec = _dict(ci.get("m5")), _dict(ci.get("mecanismoAbierto"))
    contraste = _dict(m5.get("contraste"))
    fases = []
    for f in ap.get("m3Fases") or []:
        f = _dict(f)
        if _txt(f.get("tramo")) in TRAMOS:
            fases.append({"tramo": _txt(f.get("tramo")), "plan": _txt(f.get("plan")),
                          "palancas": _lista_txt(f.get("palancas")),
                          **_sitio.quien_queda_atras(f.get("quienQuedaAtras"))})
    return {
        "equipo": lado,
        "apertura": {
            "m1": {"sistema": _txt(m1.get("sistema")), "xiReferencia": _xi_texto(m1.get("xiReferencia")),
                   "senalXi": _txt(m1.get("senalXi")), "rolesReasignados": _lista_txt(m1.get("rolesReasignados")),
                   "vulnerabilidad": _txt(m1.get("vulnerabilidad")), "formaSinBalon": _txt(m1.get("formaSinBalon")),
                   "minutosCompartidos": _txt(m1.get("minutosCompartidos"))},
            "m2": {"choqueSistemas": _txt(m2.get("choqueSistemas")),
                   # DTP v1.4: el carril en las dos direcciones (`vuelta`) y el duelo
                   # con nombre propio marcado condicional al once (`condicional`)
                   "duelosCarril": [{"carril": _txt(_dict(d).get("carril")), "duelo": _txt(_dict(d).get("duelo")),
                                     "mismatch": _txt(_dict(d).get("mismatch")),
                                     "vuelta": _txt(_dict(d).get("vuelta")),
                                     "condicional": _dict(d).get("condicional") is True}
                                    for d in (m2.get("duelosCarril") or []) if _txt(_dict(d).get("duelo"))],
                   "checklistBloqueRival": {**{p: _col(chk.get(p)) for p in PREGUNTAS},
                                            "casoP6": _txt(chk.get("casoP6")), "notas": _txt(chk.get("notas"))},
                   # decisión 18: texto o {renglon, texto, jugadores?} (backend/analisis/sitio_reglas.py)
                   "viasGol": _sitio.vias_gol(vias),
                   "restDefense": {"foco": _txt(rest.get("foco")), "rival": _txt(rest.get("rival")),
                                   "nivelFoco": _nivel_seguro(rest.get("nivelFoco")),
                                   "nivelRival": _nivel_seguro(rest.get("nivelRival")),
                                   # v1.5: la rama persiguiendo. El SOB2 del BLOQUE del TDE
                                   # hereda nivelFoco/nivelRival (el de hoy) y las RAMAS del
                                   # que persigue heredan estos (incidencia 1056, 10/11/2026)
                                   "nivelFocoPersiguiendo": _nivel_seguro(rest.get("nivelFocoPersiguiendo")),
                                   "nivelRivalPersiguiendo": _nivel_seguro(rest.get("nivelRivalPersiguiendo"))},
                   "posesion": _posesion(pos),
                   "piezas": _piezas(m2.get("piezas")),
                   "veredicto": _txt(m2.get("veredicto")).upper().replace("MATCHUP ", ""),
                   "razon": _txt(m2.get("razon")),
                   # DTP v1.6 (cambio 1): un veredicto por rama del estado de marcador
                   "veredictoRamas": _veredicto_ramas(m2.get("veredictoRamas"))},
            "m3Fases": fases,
            "m6": {"competitivo": m6.get("competitivo") if isinstance(m6.get("competitivo"), bool) else None,
                   "rotacion": _txt(m6.get("rotacion")), "fatiga": _txt(m6.get("fatiga")),
                   "ausencias": _txt(m6.get("ausencias")), "otros": _txt(m6.get("otros"))},
        },
        "cierre": {
            "sinAnterior": bool(ci.get("sinAnterior")),
            "m4Goles": [_gol(g) for g in (ci.get("m4Goles") or [])],
            "m5": {"planFuncionoHastaMin": m5.get("planFuncionoHastaMin")
                   if isinstance(m5.get("planFuncionoHastaMin"), (int, float)) else None,
                   "peligroReal": _txt(m5.get("peligroReal")), "cronologiaGiro": _txt(m5.get("cronologiaGiro")),
                   "contraste": {"aciertos": _lista_txt(contraste.get("aciertos")),
                                 "fallos": _lista_txt(contraste.get("fallos"))},
                   "preguntaChecklistFallida": _txt(m5.get("preguntaChecklistFallida"))},
            "mecanismoAbierto": {"activo": bool(mec.get("activo")), "mecanismo": _txt(mec.get("mecanismo")),
                                 "lineaRepite": mec.get("lineaRepite") if isinstance(mec.get("lineaRepite"), bool) else None,
                                 "correccionEnVivo": mec.get("correccionEnVivo")
                                 if isinstance(mec.get("correccionEnVivo"), bool) else None,
                                 # DTP v1.4: la frecuencia se cumplió y ninguna fuente nombra
                                 # la jugada → vía a verificar, nivel C, no degrada K
                                 "sinMecanica": mec.get("sinMecanica") is True,
                                 # v1.5: el de transición vale si el equipo vuelve a perseguir
                                 "regimen": (_txt(mec.get("regimen")).lower()
                                             if _txt(mec.get("regimen")).lower() in REGIMENES else "")},
            # DTP v1.4: el caso de la pregunta 6 del bloque PROPIO del foco en el
            # partido que se cierra (¿sostuvo contra un obligado?). La apertura del
            # rival siguiente lo lee de `casosBloque` en los insumos.
            "casoBloque": _caso_bloque(ci.get("casoBloque")),
        },
    }


# SOB2 del TDE («seguro tras la pérdida») con la rúbrica de INDICE_IE.md:
# 0 pivote fijo por delante de los centrales · 0.5 depende del intérprete o
# del marcador · 1 sin contención con los dos laterales arriba. El skill manda
# que el rest defense del M2 del DTP viaje DIRECTO a SOB2, sin re-estimarlo.
SOB2_DE_NIVEL = {"fijo": 0.0, "depende": 0.5, "sin": 1.0}
_SINONIMOS_SEGURO = {"fijo": "fijo", "pivote fijo": "fijo", "con seguro": "fijo", "0": "fijo",
                     "depende": "depende", "parcial": "depende", "0.5": "depende",
                     "sin": "sin", "sin seguro": "sin", "sin contencion": "sin", "sin contención": "sin", "1": "sin"}


def _nivel_seguro(v) -> str:
    t = _txt(v).lower() if isinstance(v, str) else (str(v) if isinstance(v, (int, float)) else "")
    return _SINONIMOS_SEGURO.get(t, "")


def herencia_tde(dtp: dict) -> dict:
    """Lo que el TDE de cada equipo HEREDA del DTP, por lado.

    - C1 (repliegue entrenado) del equipo X sale de la clase del bloque de X
      que calculó el DTP del RIVAL (el checklist mira el bloque rival).
    - SOB2 (seguro tras la pérdida) de X sale del rest defense: primero del
      DTP del propio X (`nivelFoco`), si no del DTP del rival (`nivelRival`).
    - SOB2persiguiendo: el SOB2 de las RAMAS del TDE en que X persigue
      (`siRecibePrimero`, y `siLeEmpatan`/`siIguala` cuando vuelve a empujar),
      del rest defense PERSIGUIENDO: `nivelFocoPersiguiendo` del propio X, si
      no `nivelRivalPersiguiendo` del rival; sin ninguno de los dos, no se
      hereda nada (no se inventa). Incidencia 1056 (Westerlo, aprobada el
      10/11/2026): la rama siRecibePrimero declaraba sob2 0,5 con el DTP «sin»
      persiguiendo, el ISE de la rama quedaba bajo y ninguna alerta lo decía.
    """
    out: dict[str, dict] = {l: {} for l in LADOS}
    bloques = {b["equipo"]: b for b in (dtp or {}).get("bloques") or []}
    for foco, b in bloques.items():
        rival = "b" if foco == "a" else "a"
        clase = clasificar_bloque(b["apertura"]["m2"]["checklistBloqueRival"])
        if clase["c1Tde"] is not None:
            out[rival]["C1"] = {"valor": clase["c1Tde"],
                                "de": f"checklist del DTP con foco en el lado {foco}, que evalúa el bloque del "
                                      f"lado {rival}: bloque {clase['clase']}"}
        elif clase["clase"] == "ambiguo":
            # AMBIGUO NO HEREDA, Y SE DICE. Slovan (20/10/2026, incidencia 302):
            # heredadoDtp listaba solo SOB2 y nadie veía por qué C1 era el declarado
            out[rival]["C1"] = {"valor": None,
                                "de": f"checklist del DTP con foco en el lado {foco}: bloque del lado {rival} "
                                      f"ambiguo ({clase['motivo']}) — C1 NO se hereda, queda el declarado"}
    for lado in LADOS:
        rd_propio = ((bloques.get(lado) or {}).get("apertura") or {}).get("m2", {}).get("restDefense") or {}
        otro = bloques.get("b" if lado == "a" else "a") or {}
        rd_rival = (otro.get("apertura") or {}).get("m2", {}).get("restDefense") or {}
        if rd_propio.get("nivelFoco"):
            out[lado]["SOB2"] = {"valor": SOB2_DE_NIVEL[rd_propio["nivelFoco"]],
                                 "de": f"rest defense del DTP del lado {lado} ({rd_propio['nivelFoco']})"}
        elif rd_rival.get("nivelRival"):
            out[lado]["SOB2"] = {"valor": SOB2_DE_NIVEL[rd_rival["nivelRival"]],
                                 "de": f"rest defense leído desde el DTP del rival ({rd_rival['nivelRival']})"}
        if rd_propio.get("nivelFocoPersiguiendo"):
            out[lado]["SOB2persiguiendo"] = {
                "valor": SOB2_DE_NIVEL[rd_propio["nivelFocoPersiguiendo"]],
                "de": f"rest defense persiguiendo del DTP del lado {lado} ({rd_propio['nivelFocoPersiguiendo']})"}
        elif rd_rival.get("nivelRivalPersiguiendo"):
            out[lado]["SOB2persiguiendo"] = {
                "valor": SOB2_DE_NIVEL[rd_rival["nivelRivalPersiguiendo"]],
                "de": f"rest defense persiguiendo leído desde el DTP del rival ({rd_rival['nivelRivalPersiguiendo']})"}
    return out


_SIN_DATO = {"", "sin dato", "sin_dato", "sd", "?", "n/a", "na", "-"}


def _checklist_raros(y: dict, i, rechazos: list) -> None:
    """Un valor del checklist fuera de la lista se guardaba como «sin dato» en
    silencio y bajaba el recuento sin que nadie lo viera (incidencia 321,
    20/10/2026). Se sigue guardando así —no se adivina—, pero se DICE."""
    chk = _dict(_dict(_dict(y.get("apertura")).get("m2")).get("checklistBloqueRival"))
    for p in PREGUNTAS:
        v = chk.get(p)
        if v is None or isinstance(v, bool):
            continue
        t = _txt(v).lower() if isinstance(v, str) else repr(v)
        if t in _IZQ or t in _DER or t in _SIN_DATO:
            continue
        rechazos.append({
            "donde": f"dtp.bloques[{i}].apertura.m2.checklistBloqueRival.{p}",
            "porque": f"valor fuera de la lista: {v!r} — se guardó «sin dato» y no cuenta para la clase",
            "esperado": ('"si" | "no" | "sin dato" (la p6 es la llave: ¿sostuvo un resultado contra un rival '
                         'obligado?)' if p == "p6" else
                         '"improvisado" | "estructural" | "sin dato" (se guardan como "izq" / "der")')})


def normalizar_dtp(x, rechazos: list) -> dict:
    """`{"bloques": [...]}`, `{"a": …, "b": …}` o una lista; uno por equipo foco."""
    if x is None:
        return {}
    if isinstance(x, list):
        crudos = list(enumerate(x))
    elif isinstance(x, dict) and isinstance(x.get("bloques"), list):
        crudos = list(enumerate(x["bloques"]))
    elif isinstance(x, dict) and set(x) & set(LADOS):
        crudos = [(l, {**_dict(x[l]), "equipo": l}) for l in LADOS if x.get(l) is not None]
    else:
        rechazos.append({"donde": "dtp", "porque": "forma no reconocida",
                         "esperado": '{"bloques": [{"equipo": "a", "apertura": {…}, "cierre": {…}}]}'})
        return {}
    bloques, vistos = [], set()
    for i, y in crudos:
        y = _dict(y)
        lado = _txt(y.get("equipo")).lower()
        if lado not in LADOS:
            rechazos.append({"donde": f"dtp.bloques[{i}].equipo",
                             "porque": "cada bloque es de UN equipo foco: `equipo` tiene que ser \"a\" o \"b\"",
                             "esperado": '"a" | "b"'})
            continue
        if lado in vistos:
            rechazos.append({"donde": f"dtp.bloques[{i}]", "porque": f"bloque repetido para el lado {lado}: "
                             "manda el primero", "esperado": "un bloque por equipo foco"})
            continue
        vistos.add(lado)
        _checklist_raros(y, i, rechazos)
        rechazos.extend(_sitio.rechazos_vias(y, i) + _sitio.rechazos_m3(y, i))
        # v1.5 (cambio 6): sin XI de referencia el once oficial no se puede
        # comparar (Chapecoense, incidencia 525) — se dice al depositar
        xi_ref = _xi_texto(_dict(_dict(y.get("apertura")).get("m1")).get("xiReferencia"))
        # …salvo que diga POR QUÉ no hay ninguno (incidencia 813, Laredo: sin once
        # en la base ni en la prensa, no había forma de declararlo sin dato)
        if (sin_referencia(xi_ref) or len(_plano(xi_ref).split()) < 8) and not _SIN_REF_MOTIVO.search(xi_ref):
            rechazos.append({"donde": f"dtp.bloques[{i}].apertura.m1.xiReferencia",
                             "porque": "XI de referencia vacío o en prosa: el once oficial no se va a poder "
                                       "comparar y DTP-REHACER no saltará (DTP v1.5)",
                             "esperado": "lista de los 11 titulares; sin previa, el último once oficial, "
                                         "dicho en `senalXi`; sin ningún once en ninguna fuente, «sin dato: "
                                         "no hay once en la base ni en la prensa»"})
        bloques.append(_bloque(y, lado))
    return {"bloques": bloques} if bloques else {}


# ── el DTP a rehacer: el once oficial contradice la apertura ───────────────
#
# En la autopsia del 11/10/2026, en 9 de 24 partidos el sistema o el once que
# salió no era el de la previa, y el mapa de duelos se quedó escrito sobre un
# equipo que no jugó (el M2 de Botafogo–Cienciano en TDE-026 ya lo había
# hecho: un mismatch contra un lateral que no fue titular). Cuando la ficha
# trae el once, la comparación es aritmética: el sistema por sus cifras y el
# XI de referencia por apellido. No reescribe nada; marca el bloque.

REHACER_AUSENTES = 3   # titulares oficiales que no figuran en el XI de referencia


def _cifras_sistema(texto: str) -> str:
    m = re.search(r"\d(?:\s*[-–]\s*\d){2,4}", texto or "")
    return re.sub(r"\D", "", m.group(0)) if m else ""


# UN SISTEMA CITADO COMO ANTECEDENTE NO ES UNA OPCIÓN DECLARADA. Inter de
# Bogotá (incidencia 706): «4-3-3 (probable sin Vásquez; el 20/10 jugó 3-4-3)»
# daba {433, 343}; salió 3-4-3 y no sonó nada con el M2 escrito sobre línea de
# cuatro. Lo que va después de «jugó», «usó», «venía», «el último», una fecha…
# en la misma cláusula es historia, no la apuesta de hoy.
_ANTECEDENTE = re.compile(r"jug[oóa]|jugaba|us[oó]\b|usaba|ven[ií]a|anterior|[uú]ltim|pasad|antes\b|"
                          r"\b\d{1,2}/\d{1,2}\b|fecha \d|jornada \d", re.I)


def _sistemas(texto: str, antecedentes: bool = False) -> set[str]:
    """TODOS los sistemas que nombra la apertura: «4-2-3-1 / 4-3-3» son dos
    opciones declaradas, y salir con cualquiera de ellas no contradice nada
    (Boca–Vasco, 15/10/2026: el aviso DTP-REHACER salía falso). Sin
    `antecedentes`, deja fuera los citados como partido anterior (706); si
    todos lo son, quedan todos (la apertura no declaró otro)."""
    texto = texto or ""
    todos, hoy = set(), set()
    for m in re.finditer(r"\d(?:\s*[-–]\s*\d){2,4}", texto):
        cifras = re.sub(r"\D", "", m.group(0))
        todos.add(cifras)
        clausula = re.split(r"[;(),.]", texto[:m.start()])[-1]
        if not _ANTECEDENTE.search(clausula):
            hoy.add(cifras)
    return todos if antecedentes or not hoy else hoy


def _forma(cifras: str) -> str:
    """Línea de atrás (4 · 3/5) y, con línea de cuatro, puntas (2 · 1/3):
    «4-3-3», «4-2-3-1» y «4-1-4-1» son una forma; «4-4-2» y «4-2-2-2» otra.
    Con línea de tres/cinco las puntas no cuentan: «3-4-3», «3-4-2-1»,
    «3-4-1-2» y «5-4-1» son la misma línea de tres con carrileros (Riestra y
    La Serena, incidencia 734: el motivo «sistema» salía con 5-4-1 contra
    3-4-1-2)."""
    if len(cifras) < 3:
        return cifras
    linea = _linea(cifras[0])
    return linea if linea != "4" else linea + ("·2" if cifras[-1] == "2" else "·1/3")


def _linea(d: str) -> str:
    """Línea de cuatro contra línea de tres/cinco. Por la POSICIÓN de los
    titulares (sin formación en la ficha) un carrilero sale a veces como D y a
    veces como M: un 5-3-2 cuenta 3 o 5 defensores según la planilla, y eso
    no es un cambio de sistema; pasar de cuatro a tres/cinco sí lo es."""
    return "4" if d == "4" else "3/5"


# la identidad vive en backend/identidad.py (30/10/2026)
_plano = _identidad.plano
_PARTICULAS = _identidad.PARTICULAS


def _apellidos(nombre: str) -> list[str]:
    """Todo lo que puede ser apellido: sin iniciales ni partículas. Con dos
    apellidos la ficha y la referencia eligen distinto —«B. Gallego» contra
    «Baltasar Gallego Rodríguez» (Estudiantes–Flamengo, 16/10/2026)— y mirar
    solo el último dejaba al jugador fuera de la referencia."""
    partes = [p for p in _plano(nombre).split() if len(p) > 1 and p not in _PARTICULAS]
    # la primera palabra de un apellido con guion no es la pila (1623, la
    # regla vive en identidad.py)
    return _identidad.sin_pila(partes, nombre)


def _sz(t: str) -> str:
    """Seseo: «Quirós» y «Quiroz» son el mismo apellido escrito por dos
    fuentes (Atlas, 17/10/2026)."""
    return t.replace("z", "s")


_casi = _identidad.apellido_casi


def _pila_en(nombre: str, ref: str) -> bool:
    """LA PRIMERA PALABRA TAMBIÉN NOMBRA. La API escribe a veces el apellido
    primero («Nunes Cesar» por C. Nunes) y la referencia nombra por el nombre
    de pila o el apodo de una palabra («Gabriel» por Gabriel Magalhães,
    «Otávio» por Otávio Eleodoro…): cuatro contraElOnce falsos del 18-19/10.
    Solo palabras de 5 letras o más, para no casar un «Juan» con otro."""
    partes = [p for p in _plano(nombre).split() if len(p) > 1 and p not in _PARTICULAS]
    return bool(partes) and len(partes[0]) >= 5 and f" {partes[0]} " in f" {ref} "


def _previas(nombre: str, crudo: str) -> list[str]:
    """Por cada mención de un apellido del jugador en el texto crudo, la
    palabra con mayúscula pegada antes (sin coma), saltando las del propio
    nombre: en «Alexis Mac Allister» la previa de Allister es «alexis», no
    «mac». '' si la mención va suelta («Rossano, Álvarez»)."""
    propias = set(_plano(nombre).split()[1:])   # el nombre de pila no se salta: es la previa que vale
    out = []
    for a in _apellidos(nombre):
        for m in re.finditer(r"(?:^|[\s,;:/(])([^\s,;:/()]+)", crudo or ""):
            if _plano(m.group(1)).strip() != a:
                continue
            fin, previa = m.start(1), ""
            while True:
                antes = re.search(r"([A-ZÁÉÍÓÚÑÜ][\wÀ-ÿ'’-]*\.?)\s+$", crudo[:fin])
                previa = _plano(antes.group(1)).strip() if antes else ""
                if previa and previa in propias and len(previa) > 1:
                    fin = antes.start(1)
                    continue
                break
            out.append("" if previa in _PARTICULAS else previa)
    return out


def _anclado(nombre: str, crudo: str) -> bool:
    """El texto nombra a ESTE jugador con su nombre o su inicial pegados al
    apellido («Carlos Álvarez», «C. Álvarez»)."""
    pila = (_plano(nombre).split() or [""])[0]
    return bool(pila) and any(p and (p == pila or (len(p) == 1 and p == pila[0])) for p in _previas(nombre, crudo))


def _inicial_choca(nombre: str, crudo: str, estricto: bool = False) -> bool:
    """LA INICIAL TAMBIÉN NOMBRA. El oficial «K. Álvarez» (lateral) no es el
    «Carlos Álvarez» (enganche) de la referencia (América, incidencia 390):
    casar solo por apellido lo daba por anunciado. Choca si el oficial trae
    inicial y TODA mención de su apellido en el texto va pegada (sin coma) a
    un nombre o inicial con otra letra. Sobre el texto crudo, porque en el
    plano «Rossano, Álvarez» y «Rossano Álvarez» se ven igual. `estricto`:
    otro titular con el mismo apellido está nombrado con su inicial en el
    texto, así que los «Álvarez» sueltos son suyos («Álvarez de enganche» era
    Carlos). Sin eso (dos Parra y un «Parra» suelto) no se sabe y casa."""
    partes = _plano(nombre).split()
    if len(partes) < 2 or len(partes[0]) != 1 or not crudo:
        return False
    previas = _previas(nombre, crudo)
    for p in previas:
        if p and p[0] == partes[0]:
            return False
        if not p and not estricto:
            return False
    # DOS NOMBRES DE PILA: «Víctor Felipe Méndez» es el «V. Méndez» del oficial
    # (Colo Colo, incidencia 607). La previa pegada es «Felipe»; la inicial
    # puede ser la de cualquier nombre de la cadena pegada al apellido.
    if previas and any(partes[0] in ini for ini in _iniciales_previas(nombre, crudo)):
        return False
    return bool(previas)


def _iniciales_previas(nombre: str, crudo: str):
    """Por cada mención del apellido, las iniciales de hasta tres palabras con
    mayúscula pegadas antes (sin coma), saltando las del propio nombre."""
    propias = set(_plano(nombre).split()[1:])
    for a in _apellidos(nombre):
        for m in re.finditer(r"(?:^|[\s,;:/(])([^\s,;:/()]+)", crudo or ""):
            if _plano(m.group(1)).strip() != a:
                continue
            fin, ini = m.start(1), set()
            for _ in range(4):
                antes = re.search(r"([A-ZÁÉÍÓÚÑÜ][\wÀ-ÿ'’-]*\.?)\s+$", crudo[:fin])
                if not antes:
                    break
                w = _plano(antes.group(1)).strip()
                fin = antes.start(1)
                if not w or w in propias or w in _PARTICULAS:
                    continue
                ini.add(w[0])
                if len(ini) >= 3:
                    break
            yield ini


def _en_referencia(nombre: str, ref: str, crudo: str = "", estricto: bool = False) -> bool:
    if _inicial_choca(nombre, crudo, estricto):
        return False
    # la tolerancia de una letra no casa con el NOMBRE DE PILA de otro: «A.
    # Alfonzo» no es el «Alfonso» de «Alfonso Parot» (Limache, incidencia 713)
    pilas = {_plano(w).strip() for w in re.findall(
        r"(?:^|[,;:/(])\s*([A-ZÁÉÍÓÚÑÜ][\wÀ-ÿ'’-]+)\s+[A-ZÁÉÍÓÚÑÜ]", crudo or "")}
    # …y un SEGUNDO NOMBRE del titular tampoco casa con el nombre de pila de
    # otro (incidencia 1171, Jaguares: «Faber Andrés Gil» quedaba tapado por
    # «Andrés Rentería» de la referencia y contraElOnce contaba 3 nuevos en vez
    # de 4). El apellido final sí puede estar en primer lugar («C. Nunes» /
    # «Nunes Cesar»).
    aps = _apellidos(nombre)
    if any(f" {a} " in f" {ref} " and (a == aps[-1] or a not in pilas) for a in aps):
        return True
    # la tolerancia, solo con la palabra que el texto escribe con mayúscula: «queda»
    # no es Quenda (1618; la regla vive en identidad.py)
    nombres = _identidad.con_mayuscula(crudo)
    palabras = [p for p in ref.split() if p not in pilas and (nombres is None or p in nombres)]
    return any(_casi(a, p) for a in _apellidos(nombre) for p in palabras)


_SIN_REF_MOTIVO = re.compile(r"ninguna fuente|ni en (la )?prensa|sin once (capturado|en la base|en ninguna)|"
                             r"no hay (ningún|ningun) once|no existe (ningún|ningun|un) once", re.I)
_SIN_REF = re.compile(r"^\s*(sin|no hay|ninguno|n/?a\b)|sin (dato|xi|once|referencia)|no (hay|existe|tenemos) (xi|once)", re.I)


_ALTERNATIVAS = re.compile(r"\balternativas?\s*:\s*(?:(?<![\wÀ-ÿ])[A-ZÁÉÍÓÚÑÜ]\.|[^.])+", re.I)


def sin_alternativas(texto: str) -> str:
    """El texto sin lo que va entre paréntesis o corchetes. «Kerkez (o
    Tsimikas)», «Barcola (o Gakpo/Ngumoha)»: una alternativa NO es el once
    anunciado. Liverpool (20/10/2026) salió con seis titulares fuera del XI de
    referencia y contraElOnce contó dos, porque daba por anunciado a cualquiera
    nombrado entre paréntesis en `senalXi` (incidencia 334)."""
    t = texto or ""
    for _ in range(3):   # paréntesis anidados
        t = re.sub(r"\([^()]*\)|\[[^\[\]]*\]", " ", t)
    # …y la alternativa SIN paréntesis: «B. Duarte o Villanueva» (Querétaro,
    # incidencia 260) anunciaba a los dos. Solo con mayúscula después de la «o»
    t = re.sub(r"\s[oóu]\s+(?:[A-ZÁÉÍÓÚÑÜ]\.\s*)?[A-ZÁÉÍÓÚÑÜ][\wÀ-ÿ'’-]*(?:\s+[A-ZÁÉÍÓÚÑÜ][\wÀ-ÿ'’-]*)?", " ", t)
    # …y la lista rotulada «Alternativas: entra Calafiori por Lewis-Skelly; entra
    # Havertz por Gyökeres» (incidencia 1075, Arsenal 1557453: cinco titulares
    # fuera del XI de referencia y contaba uno, porque los demás iban como
    # alternativas). Hasta el punto que cierra la frase (no el de una inicial).
    t = _ALTERNATIVAS.sub(" ", t)
    return t


# el punto de una inicial («por C. Fuentes») no corta la frase (incidencia 714)
# …hasta el signo que corta la frase o hasta la coma que abre OTRO par «X por
# Y» (04/11/2026, incidencia 1212, Lens: «entra Ivanović por Hazard o Sotoca,
# Antonio por Baidoo, Skóraś por Abdulhamid» se tragaba a Antonio y a Skóraś)
_SALIENTES = re.compile(r"\b(?:por|en lugar de|en vez de|reemplaz\w*(?:\s+a)?|sale[n]?|salieron|fuera)\s+"
                        r"(?:(?<![\wÀ-ÿ])[A-ZÁÉÍÓÚÑÜ]\.|(?!,[^,.;:()]*\b(?:por|en lugar de|en vez de)\b)[^.;:()])+",
                        re.I)


def sin_salientes(texto: str) -> str:
    """Lo que sale no es lo que se anuncia: «entraron Bambú y Meraz por Mora y
    Galindo» daba por anunciado a Mora, que salió titular (San Luis,
    incidencia 260). Se quita lo que viene detrás de «por», «en lugar de»,
    «sale(n)», «fuera»… hasta el signo que corta la frase."""
    return _SALIENTES.sub(" ", texto or "")


# «sin Lynen», «ausente Berge»: el jugador nombrado detrás NO sostiene el
# seguro. Solo con mayúscula después (un nombre), para no comerse «sin balón».
_AUSENTES = re.compile(r"\b(?i:sin|ausente[s]?|sin contar con|baja de)\s+(?:[A-ZÁÉÍÓÚÑÜ]\.\s*)?[A-ZÁÉÍÓÚÑÜ][\wÀ-ÿ'’-]*"
                       r"(?:\s+(?:y|ni)\s+(?:[A-ZÁÉÍÓÚÑÜ]\.\s*)?[A-ZÁÉÍÓÚÑÜ][\wÀ-ÿ'’-]*)*")


# «con Araújo en el banco el seguro es Gorriarán» (incidencia 1047, Pachuca–
# Tigres): el nombre pegado a «en el banco» dice dónde NO está el seguro
# …y las otras formas de decirlo (incidencia 1172, Puerto Cabello: el rehacer
# escribió que Marchán no arrancaba y el seguro siguió «apoyado» en él):
# «Marchán (banco)», «Marchán arranca en el banco», «Marchán, suplente»,
# «Marchán fuera del once»
_EN_BANCO = re.compile(r"(?:[A-ZÁÉÍÓÚÑÜ]\.\s*)?[A-ZÁÉÍÓÚÑÜ][\wÀ-ÿ'’-]*"
                       r"(?:\s+(?:y|e)\s+(?:[A-ZÁÉÍÓÚÑÜ]\.\s*)?[A-ZÁÉÍÓÚÑÜ][\wÀ-ÿ'’-]*)*"
                       r"(?:\s+(?:(?:arranca|empieza|inicia|comienza|queda|sale|va|parte)\s+)?"
                       # «del banco» (1434, Kazajistán: «persigue con Islamkhan y Kenzhebek del banco»,
                       # titulares los dos en la hoja)
                       r"(?:en el banco|en la banca|al banco|desde el banco|del banco|de suplentes?|como suplentes?|"
                       r"fuera del once|fuera del xi)"
                       # «relevo del rol: Nyoni, del banco probable» (26/11/2026, incidencia 1508,
                       # Brujas–Liverpool 1635642: Nyoni titular en la hoja y la rama del TDE lo
                       # daba de banco; con la coma no casaba y FUERA-EN-LA-HOJA no sonó). Solo
                       # «del» y «desde el»: «Rosario, en el banco Varela» nombra a dos
                       r"|\s*,\s*(?:del banco|desde el banco|desde la banca)"
                       # «Sow, suplente DE Genard» es el que lo reemplaza y juega (1616), no el banco
                       r"|\s*\((?:en el )?banco\)|\s*,\s*suplente\b(?!\s+de\s+[A-ZÁÉÍÓÚÑÜ]))", re.I)


# «En el banco del 25/10: Pinos, Laurino, J. Quiñónez, Cabezas, Bolaños y Naula»
# (incidencia 1075, Emelec 1639857): la lista va DESPUÉS del rótulo
_BANCO_LISTA = re.compile(r"\b(?:en el banco|en la banca|suplentes?|banco)\b[^:.;()]{0,30}:\s*"
                          r"(?:(?<![\wÀ-ÿ])[A-ZÁÉÍÓÚÑÜ]\.|[^.;()])+", re.I)


def sin_en_banco(texto: str) -> str:
    """El texto sin los nombres que él mismo pone en el banco: no son el
    seguro y no pueden tumbarlo por arrancar suplentes (1047). Es la misma
    excepción que las piezas del M2 tienen con `_DESDE_BANCO`. Tampoco son
    un cambio anunciado del once (1075)."""
    # primero «X en el banco» y después las listas «en el banco: A, B»: al revés,
    # «Marchán arranca en el banco: el seguro pasa a Saggiomo» leía todo lo que
    # sigue a los dos puntos como lista y dejaba a Marchán (1172)
    return _BANCO_LISTA.sub(" ", _EN_BANCO.sub(" ", texto or ""))


# Las tres formas en que el M2 pone a alguien en el banco además de «X en el
# banco» (_EN_BANCO): la lista tras los dos puntos, con iniciales y paréntesis
# («banco: Moreira (5 goles) y R. Torales (3)»), el paréntesis («el banco
# (Cherki, Ndiaye)») y «el banco de García».
_BANCO_DOS_PUNTOS = re.compile(r"\b(?i:banco|banca|suplentes?|recambios?)\b[^:.;()]{0,40}:\s*"
                               r"((?:(?<![\wÀ-ÿ])[A-ZÁÉÍÓÚÑÜ]\.|[^.;])+)")
_BANCO_PARENTESIS = re.compile(r"\b(?i:banco|banca|suplentes?|recambios?)\b[^().;:]{0,30}\(([^)]*)\)")
_BANCO_DE = re.compile(r"\b(?i:banco) de ((?:[A-ZÁÉÍÓÚÑÜ]\.\s*)?[A-ZÁÉÍÓÚÑÜ][\wÀ-ÿ'’-]*)")
_CONDICIONAL = re.compile(r"\bsi\b", re.I)
# «SUPLENTE DE Genard» NO ES EL ROTULO DEL BANCO (20/12/2026, incidencia 1616,
# Sablé–Rennes 1653671: «pelota sucia del área: Lepaul y Dia al rebote ante Sow,
# suplente de Genard (E. Lepaul, B. Dia)»; Sow es el arquero que reemplaza a
# Genard y el paréntesis, los jugadores de la vía: Lepaul, titular, salía de
# banco con FUERA-EN-LA-HOJA). «suplente de» + un nombre dice a quién reemplaza
_SUPLENTE_DE = re.compile(r"(?i:suplentes?)\s+de\s+(?:[A-ZÁÉÍÓÚÑÜ]\.\s*)?[A-ZÁÉÍÓÚÑÜ]")
_NOMBRE_PROPIO = re.compile(r"(?<![\wÀ-ÿ])[A-ZÁÉÍÓÚÑÜ][\wÀ-ÿ'’-]{2,}")
_FIN_RENGLON = re.compile(r"\s[·|•]\s|\n")
_BANCO_DE_ANTES = re.compile(r"\b\w{3,}(?:ó|aron|ieron)\b", re.I)   # 1558: un verbo en pasado
_SIN_EN_LISTA = re.compile(r"\s[—–]\s|(?<![\wÀ-ÿ])(?i:sin)\b")                 # 1556
_ARRANCA = re.compile(r"\b(?:arranca|titular)\b(?!\s+(?:en\s+el\s+banco|en\s+la\s+banca|de\s+suplente))", re.I)  # 1557
# 1566: la lista entera dice que arrancan («(Gyökeres, Eze y Merino arrancan de titulares)»)
_ARRANCAN_TODOS = re.compile(r"\b(?:arrancan|son\s+titulares|de\s+titulares|"
                             # 1606: «(… van en el XI de referencia)», «están en el once»
                             r"(?:van|est[áa]n|siguen|quedan)\s+en\s+el\s+(?:xi|once)|"
                             r"en\s+el\s+(?:xi|once)\s+de\s+referencia)\b", re.I)
# 1611: «recambio de oficio: Hickey, Henry, Collins y Schuster están fuera»: la
# cláusula (desde el último punto, punto y coma, dos puntos o paréntesis) dice quiénes NO están
_ESTAN_FUERA = re.compile(r"[^.;:()]*\b(?:est[áa]n|quedan|siguen|van)\s+(?:fuera|afuera|de\s+baja|lesionados?)\b",
                          re.I)
# 21/12/2026 (prevención): «banco, Makengo y Cadiou (…)» trae la lista ANTES del
# paréntesis, y «banco (renglón 9), y concede…» sigue con la frase, no con la lista
_LISTA_ANTES = re.compile(r",\s*(?:[A-ZÁÉÍÓÚÑÜ]\.\s*)?[A-ZÁÉÍÓÚÑÜ]")
_VERBO_SINGULAR = re.compile(r"\s(?:arranca|empieza|inicia|comienza|queda|sale|va|parte)\s", re.I)
_SOLO_EL_ULTIMO = re.compile(r"\s+(?:y|e)\s+")
_PROSA_SIGUE = re.compile(r"\s*,\s*[a-záéíóúñü]")
_RENGLON = re.compile(r"\s*(?:(?:rival|renglón|renglon|vía|via)\s+)?\d{1,2}(?:\s+del\s+rival)?\s*", re.I)
# la nota de cada jugador de la lista («Zeqiri (delantero, 1 g entrando, asistió a
# Abid)»): sus comas no separan jugadores y su «sin» no cierra la lista
_NOTA = re.compile(r"\([^()]*\)|\([^()]*$")
# la lista que sigue a un paréntesis que no es la lista (iniciales «A.» incluidas)
_LISTA_QUE_SIGUE = re.compile(r"\s*:?\s*((?:(?<![\wÀ-ÿ])[A-ZÁÉÍÓÚÑÜ]\.|[^.;])+)")
# 1566: la cláusula que abre la lista dice que FALTAN («faltan los recambios de lateral (Hickey, Henry)»)
_FALTAN = re.compile(r"\b(?:faltan?|no\s+est[áa]n?|ausentes?|no\s+viaj\w*|no\s+convocad\w*)\b", re.I)


def _clausula_falta(texto: str, inicio: int) -> bool:
    """¿La cláusula que abre la lista (desde el último punto, punto y coma o
    « · » hasta la lista) dice que esos jugadores faltan? (1566)"""
    previo = re.split(r"[.;]|\s[·|•]\s|\n", texto[:inicio])[-1]
    return bool(_FALTAN.search(previo))


def _hasta_fin_de_renglon(lista: str) -> str:
    """La lista hasta « · », « | », «•» o un salto, y hasta el «)» que no abrió
    ella (el que cierra el paréntesis donde empezó «banco: …»). 1547."""
    lista = _FIN_RENGLON.split(lista, maxsplit=1)[0]
    nivel = 0
    for i, c in enumerate(lista):
        if c == "(":
            nivel += 1
        elif c == ")":
            nivel -= 1
            if nivel < 0:
                return lista[:i]
    return lista


def nombrados_de_banco(texto: str) -> list[str]:
    """Los trozos del texto que ponen a alguien EN EL BANCO, uno por nombre
    («Gomis (4 g y 3 a)», «R. Torales (3) en todas las ramas»). Sin los
    condicionales («Nkunku si no arranca», «Ocampos si arranca en el banco»:
    el texto no afirma dónde está) ni el que sale («entra X por Y»). Quién es
    cada trozo lo decide `identidad.menciona` (incidencia 1225: Leipzig–City
    nombraba «banco ofensivo: Ndiaye, Anderson, O'Reilly», titulares los tres)."""
    # lo que la cláusula dice que está fuera no es el banco (1611); se borra
    # antes de `sin_salientes`, que corta en «fuera» y dejaba los nombres
    texto = sin_salientes(_ESTAN_FUERA.sub(" ", texto or ""))
    # la lista de «banco: …» termina donde termina su renglón: en « · », « | » o
    # un salto, y en el «)» que cierra el paréntesis que la abrió (02/12/2026,
    # incidencia 1547, Barcelona–Atlético 1570555: tras «(banco: …)» de una vía
    # del TDE el detector siguió con «· 7. media distancia: Raphinha, Olmo y
    # Pedri» y los dio de suplentes, titulares los tres)
    trozos = [_hasta_fin_de_renglon(m.group(1)) for m in _BANCO_DOS_PUNTOS.finditer(texto)
              if not _BANCO_DE_ANTES.search(texto[m.start():m.start(1)]) and not _clausula_falta(texto, m.start(1))
              and not _SUPLENTE_DE.match(texto, m.start())]
    for m in _BANCO_PARENTESIS.finditer(texto):
        if _SUPLENTE_DE.match(texto, m.start()):
            continue        # 1616: «suplente de Genard (…)» dice a quién reemplaza
        # lo que FALTA no es el banco (04/12/2026, incidencia 1566, Brentford–Arsenal
        # 1557489: «en defensa faltan los recambios de lateral (Hickey, Henry)» los
        # daba de suplentes, y noConvocado pedía rehacer por dos que nadie contaba)
        if _clausula_falta(texto, m.start(1)):
            continue
        # el banco de OTRO partido, con el verbo en pasado (03/12/2026, incidencia
        # 1558, Toluca–Cruz Azul: «en la vuelta ante Atlas el banco de la hoja
        # decidió (Vega penal, Paulinho asistió…)», titulares hoy los dos)
        if _BANCO_DE_ANTES.search(texto[m.start():m.start(1)]):
            continue
        # EL PARÉNTESIS QUE DICE QUIÉNES VAN EN EL ONCE NO ES LA LISTA (19/12/2026,
        # incidencia 1606, Utrecht–Heerenveen 1552269: «banco de Utrecht (…; Rivera,
        # Hilgers, Amrabat, van den Berg y van Duijn van en el XI de referencia):
        # Ángel Alarcón, A. Blake…» daba de suplentes a cinco titulares y perdía la
        # lista de verdad): va la lista que sigue
        if _ARRANCAN_TODOS.search(m.group(1)):
            sigue = _LISTA_QUE_SIGUE.match(texto[m.end():])
            if sigue and _NOMBRE_PROPIO.search(sigue.group(1)):
                trozos.append(_hasta_fin_de_renglon(sigue.group(1)))
            continue
        # un paréntesis sin un solo nombre es una nota sobre la lista, no la
        # lista: va la que sigue (1548, Liverpool: «banco probable por rol
        # (bancoProbable, fuente probable) Ngumoha (extremo, …), Isak (9, …)»)
        if _NOMBRE_PROPIO.search(m.group(1)):
            # LA LISTA YA ESTABA ANTES DEL PARÉNTESIS (21/12/2026, prevención,
            # Lorient–Bastia 1653675: «Bernardeau, Mbamba y Jensen desde la
            # medialuna; con el banco, Makengo y Cadiou (G. Bernardeau, N. Mbamba,
            # I. Jensen, J. Makengo, N. Cadiou)» daba de suplentes a los tres
            # titulares de la vía: el paréntesis es la lista de jugadores de la vía,
            # no el banco). «banco, A y B (…)»: el banco es A y B
            antes = _LISTA_ANTES.search(texto[m.start():m.start(1) - 1])
            trozos.append(texto[m.start() + antes.start():m.start(1) - 1].lstrip(" ,") if antes else m.group(1))
        elif _PROSA_SIGUE.match(texto, m.end()) or (
                _RENGLON.fullmatch(m.group(1)) and not _NOMBRE_PROPIO.search(texto[m.start():m.start(1)])):
            # EL PARÉNTESIS SIN NOMBRES QUE CIERRA LA MENCIÓN (21/12/2026,
            # prevención, Le Mans–PSG 1653679: «Abi o Goprou del banco (renglón 9),
            # y concede la transición de Mbappé y Diaoune» daba de suplente a
            # Mbappé, titular; Bastia–Marseille 1653678: «el banco de titulares
            # (rival 9), los centros (rival 1) y la pelota parada de Abdelli»). Lo
            # que sigue con coma y minúscula es la frase, no la lista del banco. Y
            # «el banco (9)» sin nombres es la referencia al renglón: lo que sigue
            # tampoco es la lista (Quevilly 1653652: «y el banco (9) contra un bloque
            # bajo con Milon en forma» daba de suplente a Milon, titular)
            continue
        else:
            trozos.append(_hasta_fin_de_renglon(re.split(r"[.;:]", texto[m.end():].lstrip(" :"), maxsplit=1)[0]))
    trozos += [m.group(1) for m in _BANCO_DE.finditer(texto)]
    # «X en el banco» dentro de una cláusula que abre un condicional tampoco lo
    # afirma (19/12/2026, incidencia 1596, Excelsior–AZ 1552262: «si rota, Kovács
    # por Meerdink y Mees de Wit por Chávez, con el mismo 4-2-3-1 y Meerdink y
    # Chávez en el banco» daba de suplente a Chávez, titular en la hoja): la
    # cláusula va desde el último punto, punto y coma o salto de línea
    # EL VERBO EN SINGULAR VA CON EL ÚLTIMO NOMBRE (21/12/2026, incidencia 1620,
    # Famalicão–Porto 1575576: «arranca Borja Sainz y William va al banco» daba de
    # suplente a Borja Sainz, titular): «A y B va al banco» es B; «A y B en el
    # banco», los dos
    trozos += [_SOLO_EL_ULTIMO.split(m.group(0))[-1] if _VERBO_SINGULAR.search(m.group(0)) else m.group(0)
               for m in _EN_BANCO.finditer(texto)
               if not _CONDICIONAL.search(re.split(r"[.;\n]", texto[:m.start()])[-1])]
    out = []
    for t in trozos:
        # lo que va después de «sin» (o de una raya) es lo que NO está (03/12/2026,
        # incidencia 1556, Paranaense–São Paulo: «banco: … — sin Calleri, Luciano,
        # Lucas Moura ni Artur, que no viajaron» daba de suplentes a los ausentes)
        # LA NOTA DE CADA JUGADOR NO ES LA LISTA (21/12/2026, prevención,
        # Standard–Anderlecht 1558713: «banco PROBABLE …: Nguene (extremo, 1 g
        # entrando), Zeqiri (delantero, 1 g entrando, asistió a Abid en Zulte)»
        # partía la nota en la coma y daba de suplente a Abid, titular; y
        # «G. García (9, sin goles entrando), Kevin (extremo)» cortaba la lista en
        # el «sin» de la nota y perdía a Kevin): fuera los paréntesis antes de partir
        t = _SIN_EN_LISTA.split(_NOTA.sub(" ", t), maxsplit=1)[0]
        # «banco por rol (Gyökeres, Eze y Merino arrancan de titulares)» dice quiénes
        # NO son el banco: la lista entera, no solo el último nombre (1566, Arsenal)
        if _ARRANCAN_TODOS.search(t):
            continue
        for item in re.split(r",|\s+y\s+|\s+e\s+|\s+ni\s+", t):
            # «(arranca T. Borbas de 9)» dice que arranca, no que es banco (1557)
            if item.strip() and not _CONDICIONAL.search(item) and not _ARRANCA.search(item):
                out.append(item.strip())
    return out


def sin_ausentes(texto: str) -> str:
    """Lo que el texto dice que NO está no es en quien se apoya: «Chuky San
    José y Reis; sin Lynen, depende de que un lateral se quede» marcaba el
    seguro de Werder Bremen sobre Lynen, que arrancó en el banco, y saltaba
    DTP-REHACER falso (incidencia 526, cuatro veces)."""
    return _AUSENTES.sub(" ", texto or "")


# «pueden volver», «podría entrar», «en duda»: lo que la señal da como POSIBLE
# no es el once anunciado
_DUDA = re.compile(r"\b(?:pued[ea]n?|podr[íi]an?|quiz[áa]s?|tal vez|posibles?|posiblemente|en duda|dudas?|"
                   r"a confirmar|sin confirmar|ser[íi]an?)\b", re.I)


def sin_dudas(texto: str) -> str:
    """La señal sin las frases que solo dan un regreso como posible. Angers
    (incidencia 651): «Lefort, Camara y Kalulu pueden volver a la zaga» los
    daba por anunciados; salieron los tres y DTP-REHACER no sonó aunque el M2
    se había escrito sobre la otra zaga. Se corta por frase (punto, punto y
    coma, dos puntos o salto de línea), no por coma: la coma separa nombres."""
    trozos = re.split(r"([.;:\n]+)", texto or "")   # los separadores quedan: `sin_salientes` corta en ellos
    # LA DUDA QUE ABRE CON DOS PUNTOS ALCANZA A LA LISTA QUE SIGUE (1212, Lens:
    # «puede rotar: entra Ivanović por Hazard…» daba a Ivanović por anunciado)
    duda = [i % 2 == 0 and bool(_DUDA.search(t)) for i, t in enumerate(trozos)]
    for i in range(2, len(trozos), 2):
        if duda[i - 2] and ":" in trozos[i - 1] and "\n" not in trozos[i - 1]:
            duda[i] = True
    return "".join(" " if duda[i] else t for i, t in enumerate(trozos))


def sin_referencia(texto: str) -> bool:
    """La apertura dice que no hay XI de referencia (o no dice nada). Lo que va
    entre paréntesis es una nota, no el XI: «… (el undécimo titular no viene en
    la ficha: sin dato)» marcaba como sin referencia una lista de 10 nombres
    (Defensor–Racing, incidencia 527)."""
    limpio = re.sub(r"\([^()]*\)|\[[^\[\]]*\]", " ", texto or "")
    return not limpio.strip() or bool(_SIN_REF.search(limpio))


def oficial_de(fixture_id: int) -> dict:
    """El once que salió, por lado: formación y titulares. Vacío sin ficha."""
    fx = _fixture(fixture_id)
    if not fx:
        return {}
    fuera = {}
    for lado, tid in (("a", fx["home_team_id"]), ("b", fx["away_team_id"])):
        xi = _titulares(fixture_id, tid)
        if not xi:
            continue
        try:
            f = saddb.query_one("sad", "SELECT formacion FROM alineaciones WHERE fixture_id=? AND team_id=? "
                                       "AND formacion IS NOT NULL LIMIT 1", (fixture_id, tid))
        except Exception:  # noqa: BLE001
            f = None
        alias: dict[str, list[str]] = {}
        # EL MISMO ID CON OTRO NOMBRE EN OTRAS HOJAS (incidencia 1054: «A. Assis»
        # en la hoja de hoy y «S. Assis» en las anteriores y en la tabla F1, id
        # 51396; «C. Jaime»/«Leonel Jaime»; «Guilherme Smith»/«Guilherme
        # Henriques da Silva Carvalho»): la referencia se escribe con la tabla
        # F1, y el id manda. Para titulares y banco.
        try:
            banca_ids = [r for r in saddb.query(
                "sad", "SELECT player_id, jugador FROM alineaciones WHERE fixture_id=? AND team_id=? AND titular=0",
                (fixture_id, tid))]
        except Exception:  # noqa: BLE001 — sin hoja del banco, solo los titulares
            banca_ids = []
        pares = [(j["player_id"], j["jugador"] or "") for j in xi] + \
                [(r["player_id"], r["jugador"] or "") for r in banca_ids]
        ids = sorted({i for i, _ in pares if i and i > 0})
        if ids:
            otros: dict[int, set] = {}
            marca = ",".join("?" * len(ids))
            for sql in (f"SELECT id AS pid, nombre FROM jugadores WHERE id IN ({marca})",
                        f"SELECT DISTINCT player_id AS pid, jugador AS nombre FROM alineaciones "
                        f"WHERE player_id IN ({marca}) AND fixture_id != ?"):
                try:
                    args = tuple(ids) + ((fixture_id,) if "alineaciones" in sql else ())
                    for r in saddb.query("sad", sql, args):
                        if r["nombre"]:
                            otros.setdefault(r["pid"], set()).add(r["nombre"])
                except Exception:  # noqa: BLE001 — base sin la capa de jugadores
                    pass
            for pid, nombre in pares:
                extra = sorted(n for n in otros.get(pid, ()) if n != nombre)
                if extra:
                    alias[nombre] = extra
        # CON EL GRID COMPLETO, LA LÍNEA DE ATRÁS ES LA FILA 2: la API etiqueta
        # «M» a carrileros y laterales que el grid pone en la línea (UCV, fila 2
        # con cuatro y defensoresOficiales=2, incidencia 137)
        # …y con el arquero de la hoja en la fila 1: un grid revuelto (1415,
        # Nacional–Albion: «E. Ancheta: la apertura lo pone de central y el grid,
        # en el arco») no se lee como posiciones (ficha_tactica.grid_confiable)
        from backend.ficha_tactica import grid_confiable
        con_grid = grid_confiable(xi)
        fuera[lado] = {"formacion": (f["formacion"] if f else "") or "",
                       "titulares": [j["jugador"] or "" for j in xi],
                       "banca": _banca(fixture_id, tid),
                       "alias": alias,
                       # el plantel de hoy, para ver si un duelo del M2 nombra a uno
                       # que no está en la hoja (1537)
                       "plantel": sorted({n for ns in _nombres_plantel(tid).values() for n in ns}),
                       # el arquero titular: posición G, o la fila 1 del grid
                       "arquero": next((j["jugador"] or "" for j in xi if (j["posicion"] or "") == "G"
                                        or str(j["grid"] or "") == "1:1"), ""),
                       # la casilla de cada titular, para leer los roles contra el grid (646)
                       "casillas": _casillas(xi) if con_grid else [],
                       # sin formación en la ficha, la línea de atrás se cuenta
                       # por la posición de los titulares (D)
                       # …y un titular SIN posición en la fila 2 del grid también es
                       # defensor (I. Rodríguez, Central Español, 18/10/2026)
                       "defensores": (sum(1 for j in xi if str(j["grid"]).startswith("2:")) if con_grid else
                                      sum(1 for j in xi if (j["posicion"] or "") == "D"
                                          or (not j["posicion"] and str(j["grid"] or "").startswith("2:"))))}
    return fuera


def _casillas(xi: list[dict]) -> list[dict]:
    from backend.ficha_tactica import _carril
    por_fila: dict[int, int] = {}
    for j in xi:
        f = str(j["grid"]).split(":")[0]
        if f.isdigit():
            por_fila[int(f)] = por_fila.get(int(f), 0) + 1
    return [{"nombre": j["jugador"] or "", "grid": str(j["grid"]), "carril": _carril(str(j["grid"]), por_fila)}
            for j in xi]


# ── EL ROL DE LA APERTURA CONTRA LA CASILLA DEL GRID (incidencia 646) ────────
# Gray «de pivote» jugó de lateral (Chelsea–Tottenham), Castillo «de lateral
# izquierdo» de extremo derecho (Aucas–Barcelona), Velasco «interior, no de
# central» de central: con uno o dos cambios de rol el corte de ausentes no
# llega y el M2 queda escrito sobre otro equipo. Medido el 29/10/2026 sobre 315
# partes: 15 con una contradicción (≈ 1 por día), 11 sin DTP-REHACER; una o dos
# de cada quince pueden ser el grid de la API (516). Nació EN SOMBRA (viajaba
# en `contraElOnce.rolesVsGrid` sin pedir rehacer) hasta medirla contra los
# veredictos: el 05/11/2026, sobre 190 partes de una semana, 22 hallazgos en
# 17 partes, 9 REALES y 0 falsos entre los 9 decididos (Caio Paulista, Bruno
# Gomes, Nunes/Kondo/Adaramola, G. Valera, L. Abreu, S. Benítez) y 13 sin
# resolver. PROMOVIDA el 10/11/2026 (incidencia 1232, aprobada por el
# usuario): cada rol contradicho es un motivo de DTP-REHACER (≈ un rehacer más
# por día). Matiz: un grid que la API corrige DESPUÉS del cierre solo sirve si
# llega antes de la hora tope. Solo la LÍNEA (defensa contra medio/ataque) y la
# BANDA de un lateral, carrilero o central: un extremo que cambia de banda es
# del partido.
ROLES_GRID_REHACE = True
_ROL = (r"doble pivote|pivote|mediocentro|medio centro|volante|interior|lateral|central|zaguero|defensor|libero|"
        r"carrilero|extremo|mediapunta|media punta|enganche|delantero|referencia|centrodelantero|nueve|9")
_CLASE_ROL = {"lateral": {"DEF"}, "central": {"DEF"}, "zaguero": {"DEF"}, "defensor": {"DEF"}, "libero": {"DEF"},
              "carrilero": {"DEF", "MED"}, "pivote": {"MED"}, "doble pivote": {"MED"}, "mediocentro": {"MED"},
              "medio centro": {"MED"}, "volante": {"MED", "ATQ"}, "interior": {"MED", "ATQ"},
              "extremo": {"MED", "ATQ"}, "mediapunta": {"MED", "ATQ"}, "media punta": {"MED", "ATQ"},
              "enganche": {"MED", "ATQ"},
              # un 9 en la fila de la mediapunta es frontera (falso 9): solo choca en la defensa
              "delantero": {"MED", "ATQ"}, "referencia": {"MED", "ATQ"}, "centrodelantero": {"MED", "ATQ"},
              "nueve": {"MED", "ATQ"}, "9": {"MED", "ATQ"}}


def _roles_declarados(linea: str) -> list[tuple[list[str], str, str]]:
    """[(nombres, rol, banda)] de una línea de `rolesReasignados`. Un rol
    condicional («si no está…», «según el once») o doble («lateral/extremo») no
    es una afirmación; «de 9 a volante» y «de central, juega de lateral» valen
    por el destino."""
    # LA APOSICIÓN ENTRE COMAS NO ES PARTE DEL NOMBRE (incidencia 1074, Cercle
    # Brugge 1558664: «Erick Nunes, mediocampista de origen, de lateral
    # derecho», «Adaramola, con 2 partidos y ninguna titularidad en la base, de
    # extremo izquierdo»: el nombre salía «erick nunes mediocampista de origen»
    # o «ninguna titularidad en la base», no casaba con ninguna casilla y
    # rolesVsGrid quedaba vacío con cuatro roles contra el grid)
    linea = re.sub(r"^\s*([^,;:()]+?)\s*,[^,;:()]*,\s*(?=de\s)", r"\1 ", linea or "")
    # EL ROL EN APOSICIÓN, TAMBIÉN EN PLURAL (28/11/2026, incidencia 1519,
    # Luqueño–Olimpia 1632072: «S. Quintana y R. Lezcano, centrales del
    # alternativo», y el grid los dio de volantes, 4:2 y 4:3; solo se leía
    # «X de central» y rolesVsGrid salió vacío). «Nombres, rol(es) …» vale como
    # «Nombres de rol …»
    # …SALVO QUE LA APOSICIÓN SEA EL ROL DE ORIGEN (03/12/2026, incidencia 1560,
    # Vasco–Vitória 1492489: «Jamerson, lateral derecho en la base, …» se leía
    # como «de lateral derecho» hoy, con la apertura poniéndolo por la izquierda):
    # el rol queda, la banda de origen se va, y vale la que diga el resto
    linea = re.sub(rf"^\s*([^,;:()]+?)\s*,\s*(?!de\s)({_ROL})(?:es|s)?(?:\s+(?:derech|izquierd)\w*)?"
                   r"\s+(?:en la base|de origen|de oficio|habitual|natural)\b[^,;:()]*,?\s*",
                   lambda m: f"{m.group(1)} de {m.group(2)} ", linea, flags=re.IGNORECASE)
    linea = re.sub(rf"^\s*([^,;:()]+?)\s*,\s*(?!de\s)({_ROL})(?:es|s)?\b",
                   lambda m: f"{m.group(1)} de {m.group(2)}", linea, flags=re.IGNORECASE)
    if re.search(r"\bsi\b|\bsegun\b|\bsegún\b|\bo\b|/", re.split(r"\bsiendo\b|\(", (linea or "").lower())[0]):
        return []
    t = _plano_num(linea)
    # EL ROL NEGADO NO ES UN ROL (02/01/2027, incidencia 1633, Liverpool–Coventry
    # 1557553: «Szoboszlai vuelve al doble pivote junto a Mac Allister (no de
    # lateral)» se leía «Mac Allister de lateral», el grid lo dio pivote (3:1) y el
    # bloque quedó en DTP-REHACER por un rol que la apertura descartaba). «no de X»,
    # «ni de X», «no como X» niegan: se borran antes de leer los roles
    t = re.sub(rf"\b(?:no|ni|nunca|jamas)\s+(?:de|como)\s+(?:{_ROL})\b(?:\s+(?:derecho|izquierdo))?", " ", t)
    t = re.split(r"\bsiendo\b|\bcuando\b|\bes\b", t)[0]
    t = re.sub(r"\bde origen \w+|\bde oficio\b", " ", t)
    t = re.sub(rf"\bde ({_ROL})( (?:derecho|izquierdo))? a ", " de ", t)
    t = re.sub(rf"\bde ({_ROL})\s+juega de ", " de ", t)
    out = []
    for m in re.finditer(rf"([a-z0-9 ]+?)\s+de\s+({_ROL})\b(\s+(?:derecho|izquierdo|por la derecha|por la izquierda))?", t):
        nombres = [n.strip() for n in re.split(r"\s+y\s+|\s+con\s+", m.group(1).strip()) if n.strip()]
        if " con " in f" {m.group(1)} ":
            nombres = nombres[-1:]      # «X de extremo con Y de lateral»: Y es el del segundo rol
        banda = m.group(3) or ""
        out.append((nombres, m.group(2), "derecha" if "derech" in banda else ("izquierda" if "izquierd" in banda else "")))
    return out


def _plano_num(t: str) -> str:
    # la normalización de nombres es la de identidad (incidencia 811: el NFKD
    # suelto tiraba la «ð» y «A. Guðmundsson» no casaba con «A. Gudmundsson»)
    return _identidad.plano(t)


def roles_vs_grid(bloque: dict, of: dict) -> list[dict]:
    casillas = of.get("casillas") or []
    if len(casillas) < 10:
        return []
    filas = [int(c["grid"].split(":")[0]) for c in casillas if c["grid"].split(":")[0].isdigit()]
    if not filas:
        return []
    n = max(filas)
    tres = (of.get("formacion") or "")[:1] in ("3", "5")
    out = []
    for linea in ((bloque.get("apertura") or {}).get("m1") or {}).get("rolesReasignados") or []:
        for nombres, rol, banda in _roles_declarados(linea):
            for nombre in nombres:
                palabras = [w for w in nombre.split() if len(w) > 2]
                if not palabras:
                    continue
                cands = [c for c in casillas if palabras[-1] in _plano_num(c["nombre"]).split()]
                # «Kevin Parra» no es «N. Parra»; y «Lewis-Potter» (apellido compuesto
                # que empieza como una pila) SÍ es «K. Lewis-Potter» (10/11/2026,
                # incidencia 1348, Brighton–Brentford): quién es quién, identidad.casa
                if (len(nombre.split()) > 1 and cands
                        and not _identidad.casa(_identidad.tokens(cands[0]["nombre"]), _identidad.tokens(nombre))):
                    cands = []
                if len(cands) != 1:
                    continue
                c = cands[0]
                fila = int(c["grid"].split(":")[0])
                linea_grid = "GK" if fila == 1 else "DEF" if fila == 2 else "ATQ" if fila == n else "MED"
                acepta = set(_CLASE_ROL[rol]) | ({"MED"} if rol == "lateral" and tres else set())
                motivo = []
                if linea_grid not in acepta:
                    nombre_linea = {"GK": "el arco", "DEF": "la defensa", "MED": "el medio", "ATQ": "el ataque"}
                    motivo.append(f"la apertura lo pone de {rol} y el grid oficial, en {nombre_linea[linea_grid]} "
                                  f"({c['grid']})")
                if banda and rol in ("lateral", "carrilero", "central") and c.get("carril") in ("izquierda", "derecha") \
                        and c["carril"] != banda:
                    motivo.append(f"la apertura lo pone por la {banda} y el grid, por la {c['carril']}")
                if motivo:
                    out.append({"jugador": c["nombre"], "rol": linea, "grid": c["grid"], "motivo": "; ".join(motivo)})
    # LA CASILLA ESCRITA CONTRA LA DEL GRID (13/11/2026, incidencia 1391, Pasto–
    # Junior 1549868: «Fabian Correa (4:1) por izquierda detrás de Muriel» y
    # «Dilan Villareal (2:1)» en los duelos, y el grid oficial los dio en 2:1 y
    # 3:1; sin palabra de rol, `_roles_declarados` no veía nada y rolesVsGrid
    # salía vacío). Solo casa con las casillas de ESTE equipo: las del rival que
    # nombran los duelos no se encuentran acá.
    vistos = {r["jugador"] for r in out}
    from backend.ficha_tactica import _carril
    por_fila: dict[int, int] = {}
    for f in filas:
        por_fila[f] = por_fila.get(f, 0) + 1
    m1 = (bloque.get("apertura") or {}).get("m1") or {}
    m2 = (bloque.get("apertura") or {}).get("m2") or {}
    textos = list(m1.get("rolesReasignados") or []) + [d.get("duelo") or "" for d in m2.get("duelosCarril") or []
                                                        if isinstance(d, dict)]
    for texto in textos:
        for m in _RX_CASILLA.finditer(texto):
            nombre, fila_d, col_d = m.group(1), int(m.group(2)), int(m.group(3))
            palabras = [w for w in _plano_num(nombre).split() if len(w) > 2]
            if not palabras:
                continue
            cands = [c for c in casillas if palabras[-1] in _plano_num(c["nombre"]).split()
                     and _identidad.casa(_identidad.tokens(c["nombre"]), _identidad.tokens(nombre))]
            if len(cands) != 1 or cands[0]["nombre"] in vistos:
                continue
            c = cands[0]
            fila_o = int(c["grid"].split(":")[0])
            declarado = f"{fila_d}:{col_d}"
            if declarado == c["grid"]:
                continue
            # LA CASILLA DE OTRO DE LA FRASE (14/11/2026, incidencia 1411, Austria–
            # Irlanda 1528976: «Idah de segundo punta junto a Parrott (4:1)»: el 4:1
            # es el de Idah y se le cobraba a Parrott). Si la casilla escrita es
            # justo la del grid de OTRO jugador de este equipo que la misma frase
            # nombra SIN casilla propia escrita, la casilla es de ese: no hay
            # contradicción que afirmar. Con su propia casilla al lado (1391:
            # «Villareal (2:1) y Correa (4:1)»), cada uno responde por la suya
            plano_texto = _plano_num(texto).split()
            con_casilla = {w for mm in _RX_CASILLA.finditer(texto)
                           for w in _plano_num(mm.group(1)).split() if len(w) > 2}
            if any(o["grid"] == declarado and o["nombre"] != c["nombre"]
                   and any(w in plano_texto and w not in con_casilla
                           for w in _plano_num(o["nombre"]).split() if len(w) > 2)
                   for o in casillas):
                continue
            # la fila se numera con la formación: 4-2-3-1 tiene cinco y 4-3-3
            # cuatro, y una API que solo re-etiqueta corre los números. Cuenta el
            # cruce entre la defensa (o el arco) y el resto; medio contra ataque
            # es frontera y no se afirma
            cifras_d = _cifras_sistema(m1.get("sistema") or "")
            n_d = len(cifras_d) + 1 if cifras_d else n
            atras = lambda f: "GK" if f == 1 else "DEF" if f == 2 else ""
            if atras(fila_d) != atras(fila_o):
                motivo = f"la apertura lo pone en {declarado} y el grid oficial, en {c['grid']} (otra línea)"
            elif fila_d == fila_o and n_d == n and fila_d in por_fila \
                    and _carril(declarado, por_fila) != c.get("carril"):
                motivo = (f"la apertura lo pone en {declarado} y el grid oficial, en {c['grid']} "
                          f"(por la {c.get('carril')})")
            else:
                continue
            vistos.add(c["nombre"])
            out.append({"jugador": c["nombre"], "rol": texto[:140], "grid": c["grid"], "motivo": motivo})
    # UN DUELO DE CARRIL CON DOS DEL EQUIPO EN BANDAS OPUESTAS (17/11/2026,
    # incidencia 1438, Croacia–Chequia 1528985: «Perišić y Gvardiol contra
    # Coufal y Hopi» en el carril izquierdo croata, y el grid oficial dio a
    # Perišić en 4:3 —derecha— y a Gvardiol en 2:1; el duelo real de Perišić fue
    # con Sláma). Sin casilla escrita no hay nada que cruzar, pero un mismo
    # carril no tiene a un jugador por cada banda: alguno está en el otro.
    for d in m2.get("duelosCarril") or []:
        if not isinstance(d, dict):
            continue
        # EL CARRIL CENTRAL TIENE LAS DOS MITADES (21/11/2026, incidencia 1457,
        # Racing–Central Español 1650505 y Progreso–Torque 1650502: «dos puntas
        # contra los centrales», «doble pivote contra doble pivote»): un duelo por
        # el centro junta siempre a uno de cada lado del grid. Solo se juzga el
        # carril que nombra una banda.
        carril = _plano_num(d.get("carril") or "")
        if not re.search(r"izquierd|derech", carril):
            continue
        texto = d.get("duelo") or ""
        en_duelo = []
        for c in casillas:
            # LA MENCIÓN CON OTRA INICIAL NO ES ÉL (21/11/2026, incidencia 1459,
            # Liverpool–Wanderers 1650504: «A. Garcia» del duelo, fuera de la hoja,
            # casaba por el apellido con el titular «M. García»): quién es quién,
            # identidad.menciona
            # …ni la que puede ser de dos del equipo (03/12/2026, incidencia 1555,
            # Paranaense–São Paulo 1492480: «Ferreira», n.º 11 en 4:1, y «D. Ferreira»,
            # n.º 48 en 3:3: el duelo los juntaba a los dos y salía DTP-REHACER falso)
            if c.get("carril") in ("izquierda", "derecha") and _identidad.menciona(c["nombre"], texto) \
                    and not _identidad.mencion_compartida(
                        c["nombre"], [o["nombre"] for o in casillas if o is not c], texto):
                en_duelo.append(c)
        bandas = {c["carril"] for c in en_duelo}
        # si la casilla escrita de alguno ya se contradijo (1391/1419), esa es la
        # explicación del duelo: no se suma al compañero
        if len(bandas) < 2 or any(c["nombre"] in vistos for c in en_duelo):
            continue
        resumen = ", ".join(f"{c['nombre']} {c['grid']} ({c['carril']})" for c in en_duelo)
        vistos.update(c["nombre"] for c in en_duelo)
        # UN MOTIVO POR DUELO, no uno por jugador (21/11/2026, incidencia 1458,
        # 1650505: el mismo texto salía cuatro veces y la alerta DTP-REHACER
        # pesaba 3 KB): `jugadores` lleva a cada uno
        out.append({"jugador": " y ".join(c["nombre"] for c in en_duelo), "rol": texto[:140],
                    "grid": ", ".join(c["grid"] for c in en_duelo), "jugadores": [c["nombre"] for c in en_duelo],
                    "motivo": (f"el duelo «{texto[:80]}» junta jugadores de las dos bandas en el grid oficial "
                               f"({resumen}): el carril se escribió sobre otra disposición")})
    return out


# «Nombre Apellido (fila:columna)»: la casilla escrita al lado de un nombre (1391)
# …también con el rol delante en el mismo paréntesis (15/11/2026, incidencia
# 1419, Georgia 1528973: «Tsitaishvili (extremo izquierdo, 4:1)» no se leía y la
# banda invertida contra el grid, 4:3, no salía en rolesVsGrid)
_RX_CASILLA = re.compile(r"((?:[A-ZÁÉÍÓÚÑÜ][\wÀ-ÿ'’.-]*\s+){0,2}[A-ZÁÉÍÓÚÑÜ][\wÀ-ÿ'’-]+)\s*"
                         r"\((?:[^():]{0,40}?[,;]\s*)?(\d):(\d)\)")


def rehacer(bloque: dict, oficial: dict | None) -> dict | None:
    """Si el once oficial del equipo foco contradice la apertura. None = sin
    once oficial todavía (no se sabe); {"rehacer": False} = cuadra."""
    of = (oficial or {}).get(bloque.get("equipo") or "")
    if not of:
        return None
    m1 = (bloque.get("apertura") or {}).get("m1") or {}
    motivos = []
    decl, real = _sistemas(m1.get("sistema") or ""), _cifras_sistema(of.get("formacion") or "")
    # LO QUE CAMBIA EL MAPA DE DUELOS: la línea de atrás y si juega con dos
    # puntas. Comparar primera y última cifra daba «3-4-3» ≠ «3-4-2-1» y
    # «4-3-3» ≠ «4-2-3-1», que son el mismo equipo contado distinto
    # (Atlético-MG con «3-4-3 / 5-4-1», 17/10/2026).
    al_cerrar = _cifras_sistema(of.get("formacionAlCerrar") or "")
    nota_api = ""
    if decl and real and _forma(real) not in {_forma(d) for d in decl if d}:
        if al_cerrar and _forma(al_cerrar) in {_forma(d) for d in decl if d}:
            # cuadraba con la que la API daba al cerrar el once: la corrigió después.
            # IGUAL PIDE REHACER (incidencia 735, Chapecoense 4-2-3-1 → 4-4-2,
            # Alianza Valledupar 4-2-3-1 → 3-4-3): el M2 quedó escrito sobre
            # otra forma y, antes del pitazo, la rutina de rehacer todavía
            # llega. Si llegó tarde, `momento_rehacer` lo marca `tardio` y el
            # veredicto no se lo carga al skill (la 559 ya no hace falta).
            nota_api = (f"la API corrigió la formación después del cierre ({of['formacionAlCerrar']} → "
                        f"{of['formacion']}): la apertura cuadraba con el dato del momento")
            motivos.append(f"sistema: la apertura dice {m1.get('sistema')!r}, que cuadraba con el once al "
                           f"cerrar ({of['formacionAlCerrar']}), y la API lo corrigió a {of['formacion']}")
        else:
            motivos.append(f"sistema: la apertura dice {m1.get('sistema')!r} y salió {of['formacion']}")
    elif decl and not real and 3 <= (of.get("defensores") or 0) <= 5 \
            and _linea(str(of["defensores"])) not in {_linea(d[0]) for d in decl if d}:
        # LA FICHA SIN FORMACIÓN NO TAPA UN CAMBIO DE LÍNEA. Atlas jugó con
        # cuatro atrás contra una apertura de línea de cinco y no saltó nada
        # (17/10/2026): con las posiciones de los titulares se cuenta la línea
        # de atrás, que es lo que cambia el mapa de duelos por carril.
        motivos.append(f"sistema: la apertura dice {m1.get('sistema')!r} y el once oficial salió con "
                       f"{of['defensores']} defensores (la ficha no trae la formación)")
    crudo = sin_alternativas(m1.get("xiReferencia") or "")
    ref = _plano(crudo)
    ausentes = []
    # «SIN XI DE REFERENCIA» NO ES UN XI. La frase tenía 8+ palabras y pasaba por
    # lista de nombres: los 11 titulares oficiales salían «ausentes» y saltaba
    # DTP-REHACER en ligas sin onces (Rayo Zuliano, Puerto Cabello,
    # Estudiantes de Mérida, 18/10/2026). Sin referencia no hay contra qué comparar.
    sin_ref = sin_referencia(m1.get("xiReferencia") or "")
    if not sin_ref and len(ref.split()) >= 8:   # un XI de referencia escrito, no una frase
        # LO QUE LA APERTURA YA ANUNCIÓ NO ES SORPRESA: un cambio nombrado en
        # `senalXi` o en `rolesReasignados` (Villa, 17/10/2026) no cuenta; y el
        # nombre de la plantilla, que a veces trae el apodo («Abde»), también sirve
        # …ni lo que la señal pone en el banco (1075: «En el banco del 25/10: … Bolaños»)
        anunciado_crudo = sin_en_banco(sin_salientes(sin_alternativas(" ".join([sin_dudas(m1.get("senalXi") or "")]
                                                                  + list(m1.get("rolesReasignados") or [])))))
        anunciado = _plano(anunciado_crudo)
        alt = of.get("alias") or {}
        def _palabra_en(x: str, texto: str) -> bool:   # el apodo puede ser la primera palabra
            return any(len(t) > 2 and f" {t} " in f" {texto} " for t in _plano(x).split())

        def _homonimo(n: str, texto: str) -> bool:   # otro titular con su apellido, nombrado con inicial
            return any(t != n and set(_apellidos(t)) & set(_apellidos(n)) and _anclado(t, texto)
                       for t in of["titulares"])

        # LA MENCIÓN ES DEL HOMÓNIMO (incidencia 1027, Emelec: «A. Mina» era
        # Angelo Mina, también titular; Madison Ariel Mina Ibarra casaba por el
        # apellido y el cuarto titular nuevo no se contaba). Si cada mención del
        # apellido va pegada a la pila o la inicial de OTRO titular con ese
        # apellido, y no a la de este, la mención es del otro.
        def _de_otro(n: str, texto: str) -> bool:
            propia = (_plano(n).split() or [""])[0]
            otros = [(_plano(t).split() or [""])[0] for t in of["titulares"]
                     if t != n and set(_apellidos(t)) & set(_apellidos(n))]
            previas = _previas(n, texto)
            if not otros or not previas:
                return False

            def es(p: str, pila: str) -> bool:
                return bool(p) and bool(pila) and (p == pila or (min(len(p), len(pila)) == 1 and p[0] == pila[0]))
            return all(p and not es(p, propia) and any(es(p, o) for o in otros) for p in previas)

        ausentes = [n for n in of["titulares"] if _apellidos(n)
                    and not any((not _de_otro(n, crudo)
                                 and (_en_referencia(x, ref, crudo, _homonimo(n, crudo))
                                      or (_pila_en(x, ref) and not _inicial_choca(x, crudo, _homonimo(n, crudo)))))
                                or (anunciado and not _de_otro(n, anunciado_crudo)
                                    and _en_referencia(x, anunciado, anunciado_crudo,
                                                       _homonimo(n, anunciado_crudo)))
                                for x in [n, *alt.get(n, [])])
                    and not any(_palabra_en(x, ref) for x in alt.get(n, []))]
        if len(ausentes) >= REHACER_AUSENTES:
            motivos.append(f"once: {len(ausentes)} titulares que no estaban en el XI de referencia "
                           f"({', '.join(ausentes)})")
        # OTRO ARQUERO ES UN CAMBIO AUNQUE SEA EL ÚNICO (incidencia 648:
        # Independiente con Mele, Sassuolo con Turati; el B6 y el ensayo
        # siguieron con el de la referencia). Un ausente no llega al corte de
        # tres, pero el arquero cambia el B6 del EFE y la salida desde atrás.
        if of.get("arquero") and of["arquero"] in ausentes:
            motivos.append(f"arquero: {of['arquero']} ataja hoy y no estaba en el XI de referencia "
                           "(revisar el B6 del EFE y lo que dependía del arquero)")
    # EL SEGURO DE ATRÁS EN EL BANCO. Napoli (incidencia 152): la apertura
    # sostenía el rest defense «fijo en Lobotka» y Lobotka arrancó suplente;
    # con dos ausentes no saltaba nada. Si el texto del seguro nombra a un
    # jugador que está en la BANCA del once oficial (y a ningún titular con ese
    # apellido), el M2 se escribió sobre otra pieza.
    rd = ((bloque.get("apertura") or {}).get("m2") or {}).get("restDefense") or {}
    # «Lynen (banco)» se lee ANTES de borrar los paréntesis de las alternativas (1172)
    crudo_rd = sin_alternativas(sin_ausentes(sin_en_banco(rd.get("foco") or "")))
    texto_rd = _plano(crudo_rd)
    if texto_rd.strip():
        en_banca = _suplentes_nombrados(of.get("banca") or [], of["titulares"], texto_rd, crudo_rd)
        if en_banca:
            motivos.append(f"seguro: el rest defense de la apertura se apoyaba en {', '.join(en_banca)}, "
                           "que arrancó en el banco")
    # LAS PIEZAS DEL M2 EN EL BANCO (DTP v1.5, incidencia 525): el mapa de
    # duelos se apoyaba en un jugador —propio o rival— que arrancó suplente.
    # Con las piezas declaradas no hace falta llegar al corte de ausentes.
    rival_lado = "b" if bloque.get("equipo") == "a" else "a"
    for pz in ((bloque.get("apertura") or {}).get("m2") or {}).get("piezas") or []:
        lado_of = (oficial or {}).get(bloque.get("equipo") if pz.get("lado") == "foco" else rival_lado)
        if not lado_of:
            continue
        # UNA PIEZA DECLARADA DESDE EL BANCO NO SE CAE POR ARRANCAR EN EL BANCO
        # (Barracas, incidencia 633: «ejecutor de penales desde el banco: R. Insúa»)
        if _DESDE_BANCO.search(f"{pz.get('rol') or ''} {pz.get('nombre') or ''}"):
            continue
        texto_pz = _plano(pz.get("nombre") or "")
        en_banca = _suplentes_nombrados(lado_of.get("banca") or [], lado_of.get("titulares") or [], texto_pz,
                                        pz.get("nombre") or "")
        quien = f"pieza del M2 ({'rival' if pz.get('lado') == 'rival' else 'propia'}" \
                f"{', ' + pz['rol'] if pz.get('rol') else ''})"
        if en_banca:
            motivos.append(f"{quien}: {', '.join(en_banca)} arrancó en el banco")
        # NI TITULAR NI SUPLENTE: fuera de la convocatoria tumba la capa de
        # nombres igual que el banco (Garcés, Paciência, Cuevas: incidencias
        # 690, 702, 708). Solo con la hoja completa (once y banco).
        elif _apellidos(pz.get("nombre") or "") and len(lado_of.get("titulares") or []) >= 10 \
                and lado_of.get("banca") and not any(
                    _en_referencia(x, texto_pz, pz.get("nombre") or "") or _en_referencia(pz.get("nombre") or "", _plano(x), x)
                    for h in [*(lado_of.get("titulares") or []), *(lado_of.get("banca") or [])]
                    for x in [h, *((lado_of.get("alias") or {}).get(h) or [])]):
            motivos.append(f"{quien}: {pz.get('nombre')} no figura en la hoja del partido (ni titular ni suplente)")
    # LOS PROTAGONISTAS DE LOS DUELOS DEL M2 EN EL BANCO (10/11/2026,
    # incidencia 1239, Botafogo–Atlético MG 1492441: la xiReferencia cuadraba
    # con el once y los duelos por carril seguían nombrando a Montoro, Telles,
    # Ziyech y Matheus Martins, que arrancaron en el banco; contraElOnce solo
    # miraba la referencia, las piezas y el seguro). La misma función que las
    # piezas, con la banca de los DOS lados (un duelo nombra al propio y al
    # rival) y los titulares de los dos tapando homónimos. Un duelo escrito
    # «desde el banco» no se cae por eso (633). `veredictoRamas` y las palancas
    # del M3 NO: nombrar a un suplente como recambio es legítimo.
    tit_ambos = [*(((oficial or {}).get("a") or {}).get("titulares") or []),
                 *(((oficial or {}).get("b") or {}).get("titulares") or [])]
    duelo_banca = []
    for d in ((bloque.get("apertura") or {}).get("m2") or {}).get("duelosCarril") or []:
        crudo_d = d.get("duelo") or ""
        if not crudo_d.strip() or _DESDE_BANCO.search(crudo_d):
            continue
        crudo_d = sin_alternativas(sin_ausentes(sin_en_banco(crudo_d)))
        for lado in ("a", "b"):
            lado_of = (oficial or {}).get(lado) or {}
            for n in _suplentes_nombrados(lado_of.get("banca") or [], tit_ambos, _plano(crudo_d), crudo_d):
                if n not in duelo_banca:
                    duelo_banca.append(n)
    if duelo_banca:
        motivos.append(f"duelo del M2: {', '.join(duelo_banca)} arrancó en el banco "
                       "(reescribir los duelos por carril con el once oficial)")
    # …Y LOS QUE NO ESTÁN EN LA HOJA (30/11/2026, incidencia 1537, NEC–Twente
    # 1552239: el duelo «Ørjasæter y Adelgaard contra Willumsson y Storm» nombraba
    # a Storm, que no estaba ni de titular ni de suplente, y contraElOnce no lo
    # vio: solo miraba la banca). La regla de las piezas (690, 702, 708): un
    # jugador del plantel que el duelo nombra y la hoja completa de los dos lados
    # no trae. Lo que nombra un titular o un suplente de la hoja no cuenta.
    hojas = [(oficial or {}).get(l) or {} for l in ("a", "b")]
    if all(len(h.get("titulares") or []) >= 10 and h.get("banca") for h in hojas):
        en_hoja = [x for h in hojas for t in [*(h.get("titulares") or []), *(h.get("banca") or [])]
                   for x in [t, *((h.get("alias") or {}).get(t) or [])]]
        plantel = sorted({n for h in hojas for n in (h.get("plantel") or [])})
        duelo_fuera = []
        for d in ((bloque.get("apertura") or {}).get("m2") or {}).get("duelosCarril") or []:
            crudo_d = d.get("duelo") or ""
            if not crudo_d.strip() or _DESDE_BANCO.search(crudo_d):
                continue
            crudo_d = sin_alternativas(sin_ausentes(sin_en_banco(crudo_d)))
            for n in _suplentes_nombrados(plantel, en_hoja, _plano(crudo_d), crudo_d):
                if n not in duelo_fuera and not any(_identidad.puede_ser(n, None, h, None) for h in en_hoja):
                    duelo_fuera.append(n)
        if duelo_fuera:
            motivos.append(f"duelo del M2: {', '.join(duelo_fuera)} no figura en la hoja del partido "
                           "(ni titular ni suplente: reescribir los duelos por carril con el once oficial)")
    # el rol contra el grid (646): pide rehacer desde el 10/11/2026 (1232)
    roles_grid = roles_vs_grid(bloque, of)
    if ROLES_GRID_REHACE:
        motivos += [f"rol: {r['jugador']}: {r['motivo']}" for r in roles_grid]
    # UNA REFERENCIA CON VARIAS PROYECCIONES NO ES UN XI (Tigres, incidencia
    # 163: «SI proyecta a E. Gómez…; Milenio, a Herrera, Simeone…» y todos
    # pasaban por la referencia: cinco titulares nuevos y ni un ausente)
    mezclada = bool(re.search(r"proyect|seg[uú]n |otra fuente|o bien\b", m1.get("xiReferencia") or "", re.I))
    # EL CAMBIO PROPIO VA PRIMERO (incidencia 1157, Galatasaray–Stuttgart: el
    # motivo era una pieza del rival en el banco y el cambio del propio once
    # —Lemina por Gabriel Sara— quedaba solo en `ausentesDeLaReferencia`, por
    # debajo del corte). No decide nada: con el bloque ya marcado para rehacer,
    # el detalle nombra también a los titulares propios que el rehacer reescribe.
    if motivos and ausentes and not any(m.startswith("once:") for m in motivos):
        motivos.insert(0, f"once propio: {', '.join(ausentes)} titular(es) que no estaban en el XI de referencia "
                          f"(menos de {REHACER_AUSENTES}: no piden rehacer solos, pero el rehacer los reescribe)")
    return {"rehacer": bool(motivos), "motivos": motivos, "sinReferencia": sin_ref,
            "referenciaMezclada": mezclada,
            "sistemaDeclarado": m1.get("sistema") or "", "sistemaOficial": of.get("formacion") or "",
            **({"formacionCorregidaPorLaApi": nota_api} if nota_api else {}),
            "defensoresOficiales": of.get("defensores"),
            # el nombre se presta a leerlo al revés: son los TITULARES OFICIALES
            # que no estaban en el XI de referencia, no los de la referencia que
            # faltaron en el once
            "ausentesDeLaReferencia": ausentes,
            # 646: el rol de `rolesReasignados` contra la casilla del grid (pide
            # rehacer desde el 10/11/2026, incidencia 1232)
            "rolesVsGrid": roles_grid,
            "nota": ("`ausentesDeLaReferencia`: titulares del once OFICIAL que no figuraban en el XI de "
                     f"referencia de la apertura; con {REHACER_AUSENTES} o más, el bloque se rehace")}


def leer_dtp(dtp: dict, oficial: dict | None = None) -> dict:
    """Lo guardado + lo calculado al leer (la clase del bloque rival y, con el
    once oficial, si la apertura hay que rehacerla). Lo calculado no se
    guarda: una regla que cambia no deja copias viejas."""
    out = []
    for b in (dtp or {}).get("bloques") or []:
        clase = clasificar_bloque(b["apertura"]["m2"]["checklistBloqueRival"])
        rival = "b" if b["equipo"] == "a" else "a"
        calc = {"bloqueRival": {**clase, "equipoDelBloque": rival}}
        r = rehacer(b, oficial)
        if r is not None:
            calc["contraElOnce"] = r
        out.append({**b, "calculado": calc})
    return {"bloques": out}


def alertas_rehacer(dtp_leido: dict, nombres: dict) -> list[dict]:
    fuera = []
    for b in dtp_leido.get("bloques") or []:
        r = (b.get("calculado") or {}).get("contraElOnce") or {}
        # SIN XI DE REFERENCIA, LA COMPARACIÓN NO SE HIZO: se dice (Aston Villa–
        # Viking, incidencia 365: cuatro piezas cambiadas y ni una línea)
        if (r.get("sinReferencia") or r.get("referenciaMezclada")) and not r.get("rehacer"):
            quien = nombres.get(b["equipo"], b["equipo"])
            fuera.append({"codigo": "DTP-SIN-REFERENCIA", "equipo": b["equipo"], "tipo": "dato",
                          "detalle": (f"La apertura del DTP de {quien} no trae XI de referencia (`xiReferencia` "
                                      "vacío o «sin XI»): el once oficial no se pudo comparar con la apertura. "
                                      "Si el once probable iba en `senalXi`, pasarlo a `xiReferencia`; si cambió "
                                      "piezas del M2, rehacer el bloque."
                                      if r.get("sinReferencia") else
                                      f"El `xiReferencia` de {quien} mezcla varias proyecciones (cita fuentes): "
                                      "todos los nombrados cuentan como referencia y un titular nuevo no se ve. "
                                      "Un solo XI de 11 en `xiReferencia`; las otras proyecciones, en `senalXi`.")})
        if r.get("rehacer"):
            fuera.append({"codigo": "DTP-REHACER", "equipo": b["equipo"], "tipo": "dato",
                          "motivos": list(r["motivos"]),
                          "detalle": f"El once oficial de {nombres.get(b['equipo'], b['equipo'])} contradice "
                                     f"la apertura del DTP ({'; '.join(r['motivos'])}): el mapa de duelos "
                                     "(M2) y las vías de gol se escribieron sobre otro equipo. Rehacer M1/M2 "
                                     "con el once oficial antes del pitazo, o leerlo como apertura caída en "
                                     "la autopsia."})
    return fuera


_BANDA = re.compile(r"izq|der|lateral|banda|carril|extremo|wing", re.I)
_CARRIL_SIN_DATO = re.compile(r"sin dato|por l[ií]nea|sin grid|sin carril", re.I)


def avisos_carril(dtp: dict, nombres: dict) -> list[dict]:
    """DTP v1.5 (cambio 5): los dos carriles de cada lado, con ida y vuelta.
    Avisos del recibo, sin rechazo: menos de dos duelos de banda en un bloque,
    o un duelo con mismatch y la vuelta vacía."""
    out = []
    for b in (dtp or {}).get("bloques") or []:
        quien = nombres.get(b["equipo"], b["equipo"])
        duelos = ((b.get("apertura") or {}).get("m2") or {}).get("duelosCarril") or []
        banda = [d for d in duelos if _BANDA.search(d.get("carril") or "")]
        # SIN GRID, EL CARRIL VA «SIN DATO» Y NO SE COBRA (incidencia 628, La
        # Guaira–Metropolitanos: la regla de `sinCarriles` de COWORK.md pide
        # duelos por línea o «sin dato» y este aviso pedía dos de banda igual)
        sin_dato = any(_CARRIL_SIN_DATO.search(d.get("carril") or "") for d in duelos)
        if duelos and len(banda) < 2 and not sin_dato:
            out.append({"bloque": f"dtp.{b['equipo']}.m2.duelosCarril",
                        "costara": f"el M2 de {quien} escribe {len(banda)} carril(es) de banda: los fallos del "
                                   "21-24/10 vinieron del carril que no se escribió (Sporting–LASK, Lille–Galatasaray)",
                        "comoSeArregla": "los dos carriles de banda de cada lado, también el «parejo»; sin grid, por línea o con carril «sin dato» (DTP-M2-carriles, DTP-M2-sin-carriles)"})
        sin_vuelta = [d.get("carril") or "?" for d in duelos if d.get("mismatch") and not d.get("vuelta")]
        if sin_vuelta:
            out.append({"bloque": f"dtp.{b['equipo']}.m2.duelosCarril",
                        "costara": f"{quien}: duelo con mismatch sin `vuelta` en {', '.join(sin_vuelta)} — "
                                   "falta lo que expone ese carril si pierde la pelota",
                        "comoSeArregla": "llenar `vuelta` en cada duelo con mismatch: lo que expone ese carril si pierde la pelota, con el rest defense de ese lado (DTP-M2-carriles)"})
    return out


def _es_el_de_fuera(pieza: str, baja: str) -> bool:
    """¿La pieza del M2 es el jugador de la baja? Por la regla de identidad, o
    un apellido a secas en un lado que es el apellido del otro («Espínola» y
    «C. Espínola»)."""
    if _identidad.mismo_jugador(pieza, baja):
        return True
    a, b = _identidad.plano(pieza).split(), _identidad.plano(baja).split()
    corto, largo = (a, b) if len(a) <= len(b) else (b, a)
    return len(corto) == 1 and len(corto[0]) >= 4 and bool(largo) and corto[0] == largo[-1]


def avisos_piezas_fuera(dtp: dict, equipos: dict, nombres: dict) -> list[dict]:
    """Las piezas del M2 que el MISMO parte tiene en `fuera` (03/11/2026,
    incidencia 1170, Nacional Asunción: la apertura apoyaba el seguro en Cardozo
    Lucena y el lateral en Espínola, y `equipos.a.fuera` ya los declaraba fuera;
    el once lo confirmó y el bloque se rehízo). Aviso del recibo, sin rechazo:
    una pieza que no juega es un mapa de duelos escrito sobre otro equipo. La
    que entra desde el banco cuenta igual (1173): fuera no está ni en el banco."""
    out = []
    for b in (dtp or {}).get("bloques") or []:
        foco = b.get("equipo")
        rival = "b" if foco == "a" else "a"
        for pz in ((b.get("apertura") or {}).get("m2") or {}).get("piezas") or []:
            nombre = (pz.get("nombre") or "").strip()
            # la pieza declarada DESDE EL BANCO también: fuera no está ni en el
            # banco (incidencia 1173, Coritiba: Fabinho de «banco ofensivo»)
            if not nombre:
                continue
            lado = foco if pz.get("lado") != "rival" else rival
            bajas = [f for f in ((equipos or {}).get(lado) or {}).get("fuera") or []
                     if f.get("estado") in ("baja", "descanso") and _es_el_de_fuera(nombre, f.get("nombre") or "")]
            # DOS DEL PLANTEL CON EL MISMO NOMBRE CORTO (06/11/2026, incidencia
            # 1256, Fortaleza–Medellín: la pieza «D. Moreno» era Didier Moreno,
            # convocado, y casaba con Diego Moreno, sancionado en `fuera` con su
            # jugadorId). Si otro del plantel, con OTRO id, también es esa
            # pieza, no se sabe de quién habla: no se afirma que esté fuera.
            ids_fuera = {f.get("jugadorId") for f in bajas if f.get("jugadorId")}
            if ids_fuera and any(j.get("jugadorId") and j["jugadorId"] not in ids_fuera
                                 and _es_el_de_fuera(nombre, j.get("nombre") or "")
                                 for j in ((equipos or {}).get(lado) or {}).get("plantel") or []):
                continue
            if bajas:
                out.append({"bloque": f"dtp.{foco}.m2.piezas",
                            "costara": f"{nombres.get(foco, foco)}: la pieza del M2 «{nombre}»"
                                       f"{' (' + pz['rol'] + ')' if pz.get('rol') else ''} figura en `fuera` de "
                                       f"{nombres.get(lado, lado)} ({bajas[0].get('estado')}"
                                       f"{': ' + bajas[0]['motivo'] if bajas[0].get('motivo') else ''}): el mapa de "
                                       "duelos se apoya en alguien que el propio parte da por fuera",
                            "comoSeArregla": "cambiar la pieza por quien la reemplaza, o sacar al jugador de `fuera` "
                                             "si la prensa dice que juega"})
    return out


_MOTIVO_SISTEMA = re.compile(r"anunci|previa|prensa|confirm|expuls|roja|con diez|con 10|variante|cambi|"
                             r"vuelve|regres|probable|rotaci|interino|declar|oficial|alineaci", re.I)
from backend.jugadores import dias_descanso as jug_dias_descanso  # noqa: E402
from backend.jugadores import es_nombre_de_dt as jug_es_dt  # noqa: E402

_PENAL = re.compile(r"penal|penalt", re.I)
_SIN_EJECUTOR = re.compile(r"sin ejecutor|ejecutor (?:no|sin) (?:confirmad|defin|conocid)|por jerarqu", re.I)
# (_ejecutores_hoy decide si «sin ejecutor» es un hueco o lo que la base dice)
_SEDE_TXT = {"visita": re.compile(r"visita|visitante|\bfuera\b", re.I),
             "local": re.compile(r"\bde local\b|\ben casa\b|\blocal\)|\(local", re.I)}


def _formacion_ultima(team_id: int, fecha: str) -> tuple[str, int | None]:
    ant = _anteriores(team_id, fecha, 1)
    if not ant:
        return "", None
    f = saddb.query_one("sad", "SELECT formacion FROM alineaciones WHERE fixture_id=? AND team_id=? "
                               "AND formacion IS NOT NULL AND formacion != '' LIMIT 1", (ant[0]["id"], team_id))
    return (f["formacion"] if f else "") or "", ant[0]["id"]


def _formacion_de_liga(team_id: int, fecha: str, fx) -> str:
    """La formación del `ultimoOnceDeLiga` de los insumos (si el último partido
    fue de copa o internacional y hoy no), o "" si no aplica."""
    ant = _anteriores(team_id, fecha, 1)
    if not ant:
        return ""
    u = _ultimo_de_liga(team_id, fecha, ant[0], fx=fx).get("ultimoOnceDeLiga") or {}
    return u.get("formacion") or ""


def avisos_vacios(dtp: dict, nombres: dict) -> list[dict]:
    """DTP-INCOMPLETO (07/11/2026, incidencia 1308, Always Ready–ABB): tras un
    rehacer, los dos bloques quedaron sin veredicto, rest defense, posesión, M3
    ni piezas, y ni el recibo ni una alerta lo dijeron; el SOB2 del TDE no tuvo
    de qué heredar. Aviso del recibo (sin rechazo) por bloque, con lo que falta."""
    out = []
    for b in (dtp or {}).get("bloques") or []:
        ap = b.get("apertura") or {}
        if not ap:
            continue
        m2 = ap.get("m2") or {}
        ramas = m2.get("veredictoRamas") or {}
        rest, pos = m2.get("restDefense") or {}, m2.get("posesion") or {}
        vacios = []
        if not (m2.get("veredicto") or any((ramas.get(r) or {}).get("veredicto")
                                           for r in ("igualadoOArriba", "persiguiendo"))):
            vacios.append("veredicto (único o por rama)")
        if not any(rest.get(k) for k in ("foco", "nivelFoco", "rival", "nivelRival")):
            vacios.append("restDefense")
        if not (pos.get("valor") or any((pos.get(r) or {}).get("valor") for r in ("igualadoOArriba", "persiguiendo"))):
            vacios.append("posesion")
        if not (ap.get("m3Fases") or ap.get("m3")):
            vacios.append("M3 (fases)")
        if len(vacios) >= 2:
            lado = b.get("equipo") or ""
            out.append({"bloque": f"dtp.{lado}", "codigo": "DTP-INCOMPLETO",
                        "costara": f"{nombres.get(lado, lado)}: el DTP llegó sin {', '.join(vacios)}: el veredicto "
                                   "no tiene qué juzgar y el TDE no hereda el rest defense (SOB2)",
                        "comoSeArregla": "re-depositar el bloque entero (un POST reemplaza: el GET con tus cambios, "
                                         "no un bloque recortado) con esos campos del DTP"})
    return out


def _ver(v) -> str:
    return " ".join(str(v or "").upper().split())


def avisos_veredicto_ramas(dtp: dict, nombres: dict) -> list[dict]:
    """M2-VEREDICTO-VS-RAMAS (25/11/2026, incidencia 1504, Galatasaray–Aston
    Villa 1635667: el bloque del Villa decía `veredicto` FAVORABLE con sus dos
    ramas NEUTRO, y nada lo marcó). La DTP v1.8, aprobada el 10/11, pidió el
    aviso del `veredicto` distinto de la rama más probable; cuando las DOS
    ramas dicen lo mismo, cualquiera es la más probable y el único no puede
    decir otra cosa. Aviso del recibo, sin rechazo: el veredicto del partido
    juzga la rama jugada, así que el único se lee como resumen."""
    out = []
    for b in (dtp or {}).get("bloques") or []:
        m2 = ((b.get("apertura") or {}).get("m2") or {})
        ramas = m2.get("veredictoRamas") or {}
        de_ramas = {_ver((ramas.get(r) or {}).get("veredicto")) for r in ("igualadoOArriba", "persiguiendo")}
        unico = _ver(m2.get("veredicto"))
        if len(de_ramas) != 1 or "" in de_ramas or not unico:
            continue
        rama = de_ramas.pop()
        if unico != rama:
            lado = b.get("equipo") or ""
            out.append({"bloque": f"dtp.{lado}", "codigo": "M2-VEREDICTO-VS-RAMAS",
                        "costara": (f"{nombres.get(lado, lado)}: `m2.veredicto` dice {unico} y las dos ramas "
                                    f"(igualadoOArriba y persiguiendo) dicen {rama}: el resumen contradice a las "
                                    "dos lecturas que se juzgan (DTP v1.8, punto 2)"),
                        "comoSeArregla": (f"o el único pasa a {rama}, o la rama que lo sostiene cambia su "
                                          "veredicto con la razón por renglón; re-depositar el bloque entero")})
    return out


def avisos_v16(dtp: dict, fx, nombres: dict) -> list[dict]:
    """DTP v1.6, avisos del recibo (sin rechazo):
    · M1-VS-ULTIMO-ONCE (cambio 3): `m1.sistema` distinto de la formación del
      último once oficial del foco, sin motivo escrito en `senalXi` ni en el
      propio `sistema`;
    · el ejecutor de penales (cambio 4): `viasGol` de un bloque sin penal de
      los dos lados;
    · la sede del caso de la 6 (cambio 5): p6 del lado estructural y todos los
      casos con sede conocida del bloque rival son de la otra sede."""
    out = []
    if not fx:
        return out
    fecha = str(fx["date"])
    for b in (dtp or {}).get("bloques") or []:
        lado = b["equipo"]
        rival = "b" if lado == "a" else "a"
        quien = nombres.get(lado, lado)
        ap = b.get("apertura") or {}
        m1, m2 = ap.get("m1") or {}, ap.get("m2") or {}
        tid = fx["home_team_id"] if lado == "a" else fx["away_team_id"]
        tid_rival = fx["away_team_id"] if lado == "a" else fx["home_team_id"]
        decl = m1.get("sistema") or ""
        try:
            ultima, fid = _formacion_ultima(tid, fecha)
        except Exception:  # noqa: BLE001 — sin alineaciones en la base no hay contra qué comparar
            ultima, fid = "", None
        # EL ONCE OFICIAL DE HOY YA RESPONDE (incidencia 671, Carabobo–La Guaira y
        # Fluminense–Internacional: rehecho con el once del día, el aviso seguía
        # comparando contra el partido anterior)
        try:
            hoy = _cifras_sistema(((oficial_de(fx["id"]) or {}).get(lado) or {}).get("formacion") or "")
        except Exception:  # noqa: BLE001
            hoy = ""
        cuadra_hoy = bool(hoy) and _forma(hoy) in {_forma(d) for d in _sistemas(decl, True)}
        # EL ONCE ROTADO DE LA COPA NO FIJA LA REFERENCIA (08/11/2026, incidencia
        # 1320, Panathinaikos y Brugge: la apertura con el 4-4-2 de liga y el
        # aviso comparando contra el 4-2-3-1 rotado de la Conference, aunque los
        # insumos traían `ultimoOnceDeLiga`; DTP v1.7). Si la apertura cuadra con
        # el último once de liga que viaja en los insumos, no avisa.
        try:
            de_liga = _cifras_sistema(_formacion_de_liga(tid, fecha, fx))
        except Exception:  # noqa: BLE001 — sin alineaciones de liga, se compara con el último como siempre
            de_liga = ""
        cuadra_liga = bool(de_liga) and de_liga in _sistemas(decl, True)
        if _sistemas(decl) and _cifras_sistema(ultima) and _cifras_sistema(ultima) not in _sistemas(decl, True) \
                and not cuadra_hoy and not cuadra_liga and not _MOTIVO_SISTEMA.search(f"{decl} {m1.get('senalXi') or ''}"):
            out.append({"bloque": f"dtp.{lado}.m1.sistema", "codigo": "M1-VS-ULTIMO-ONCE",
                        "costara": f"{quien}: la apertura dice «{decl}» y el último once oficial (fixture {fid}) "
                                   f"salió {ultima}, sin motivo escrito: los carriles del M2 pueden estar sobre "
                                   "otro equipo (Emelec, Aucas, Torque, Rennes el 25/10)",
                        "comoSeArregla": "tomar el sistema y los carriles del último once y su grid (insumos "
                                         "`partidoAnterior.xi`), o escribir en `senalXi` por qué se aparta "
                                         "(DTP v1.6)"})
        vias = m2.get("viasGol") or {}
        # «penal: sin ejecutor confirmado» nombra la vía, no al ejecutor (792, Palmeiras)…
        # …salvo que la base no tenga ningún penal de ese equipo en el año: ahí
        # «sin ejecutor» es justo lo que la nota de `penales` pide decir (802:
        # Varea, Numancia, Águilas cobrados por escribirlo)
        # …o que ninguno de la base pueda tirar hoy (en el banco del once oficial,
        # 885), y la línea que nombra a uno cuenta aunque diga «si no, sin
        # ejecutor» (864)
        fid_hoy = fx["id"] if "id" in fx.keys() else None
        ej = {"foco": _ejecutores_hoy(tid, fecha, fid_hoy), "rival": _ejecutores_hoy(tid_rival, fecha, fid_hoy)}
        sin_penal = [q for q, k in (("propio", "foco"), ("del rival", "rival"))
                     if not any(_PENAL.search(v or "") and (not ej[k]["hay"] or not _SIN_EJECUTOR.search(v or "")
                                                            or _nombra_ejecutor(v or "", ej[k]["nombres"]))
                                for v in vias.get(k) or [])]
        if (vias.get("foco") or vias.get("rival")) and sin_penal:
            out.append({"bloque": f"dtp.{lado}.m2.viasGol", "codigo": "DTP-PENAL-SIN-EJECUTOR",
                        "costara": f"{quien}: las vías de gol no nombran al ejecutor de penales "
                                   f"{' ni '.join(sin_penal)} (seis partidos del 25/10 sin nombrarlo, y en los "
                                   "seis hubo penal)",
                        "comoSeArregla": "el ejecutor sale de `penales` en los insumos del DTP; «por jerarquía» "
                                         "no es fuente; sin penales en el año, decirlo así (DTP v1.6)"})
        chk = m2.get("checklistBloqueRival") or {}
        if chk.get("p6") == "der":
            sede_hoy = "visita" if rival == "b" else "local"
            try:
                casos = [c for c in casos_bloque(tid_rival, fecha) if c.get("sede") in ("local", "visita")]
            except Exception:  # noqa: BLE001
                casos = []
            # el caso escrito en `casoP6` de la misma sede responde la 6 aunque la
            # cadena no lo tenga (incidencia 721: Fiorentina 1-3 Como, de visita)
            caso_p6 = _txt(chk.get("casoP6"))
            if casos and all(c["sede"] != sede_hoy for c in casos) and not _SEDE_TXT[sede_hoy].search(caso_p6):
                # los casos de ESTA cadena con su fecha; el ejemplo fijo del 25/10
                # (Leones–Libertad, Lecce–Juventus) se leía como caso propio (721, 762)
                lista = "; ".join(f"{c.get('caso') or '?'} ({c['sede']}"
                                  + (f", {c['fecha']}" if c.get("fecha") else "") + ")" for c in casos[:3])
                out.append({"bloque": f"dtp.{lado}.m2.checklistBloqueRival.p6", "codigo": "P6-OTRA-SEDE",
                            "costara": f"la 6 del bloque de {nombres.get(rival, rival)} se respondió «sí» y hoy "
                                       f"juega de {sede_hoy}: los casos de su cadena son todos de la otra sede "
                                       f"({lista}) y `casoP6` no nombra uno de {sede_hoy}",
                            "comoSeArregla": "un caso de la otra sede no responde la 6: «no» o «sin dato» → "
                                             "estructural no probado, o nombrar en `casoP6` el partido de la "
                                             "misma sede que la responde (DTP v1.6)"})
    return out


def apertura_para_cadena(bloque: dict) -> dict:
    """Lo que se guarda en `cadena_dtp.apertura_json` para que el PRÓXIMO parte
    cierre contra esto (y no contra la memoria)."""
    ap = bloque["apertura"]
    return {"fuente": "cowork", "m1": ap["m1"], "m2": ap["m2"], "m3Fases": ap["m3Fases"], "m6": ap["m6"],
            "bloqueRival": clasificar_bloque(ap["m2"]["checklistBloqueRival"])}
