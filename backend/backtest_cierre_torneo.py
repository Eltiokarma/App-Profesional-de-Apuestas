"""¿El FAVORITO gana menos en el CIERRE del torneo? (01/12/2026)

El caso: la curva de control de la Simulación (1 unidad a nuestro elegido, que
es el favorito de la casa en el 97,5 % de los partidos) subió hasta el 07/11 y
cae desde el 08/11, con otro escalón el 21/11. Ningún cambio nuestro de
noviembre mueve a quién le apuesta el control. El usuario: «puede ser
estacional… se están cerrando muchos torneos y muchos eventos imprevistos
suceden», y «lo que tenemos que fijarnos es cuándo no apostar».

Con una sola temporada de partes no se separa «cierre de torneo» de la suerte.
Esto lo pone a prueba donde hay años: **contra el NIVEL, en 5 años**, con los
partidos de las ligas nacionales de clubes del padrón.

- **El favorito** tiene 0,5+ de nivel previo sobre el rival (el nivel del
  último partido de un día ANTERIOR: el de la fila ya trae el resultado).
- **Con la señal contra sin ella**, en el MISMO tramo fino de ventaja (0,1) y
  condición, con IC por bootstrap de equipos, por mitades, año por año, por
  región (la base de cada región sale de esa región) y liga por liga con la
  prueba del signo.
- **Se mide como pide el usuario** (apostamos por acierto): cuánto más falla
  el favorito con la señal, qué parte de los partidos marca y qué parte de los
  tropiezos caza, y si se repite. No se mide valor.

Las señales, todas escritas ANTES de correr:

- `cierre4` (la fijada): al favorito le quedan 3 partidos o menos de esa
  liga-temporada después de este (las últimas 4 fechas, liguilla incluida).
  `cierre2` y `cierre8`, lo mismo con 2 y con 8. `rivalCierre4`: lo mismo
  mirando al rival.
- `arranque4` (contraste): las primeras 4 fechas del favorito.
- `ventana`: el partido cae entre el 08/11 y el 01/12 de su año (el tramo en
  que cayó el control en 2026).
- `paron`: el primer partido del favorito tras un hueco de 12+ días sin
  partidos en su liga (fecha FIFA, receso), que no sea el arranque.
- y la tabla por MES del año, por región, como descripción.

Segunda tanda (01/12/2026, usuario: «mide los que ya no se juegan nada, los
cierres de apertura… también la ocurrencia de torneos internacionales»), con
las definiciones también escritas antes de correr:

- **Cierre del Apertura** (`cierreApertura4`, `cierreFase4`): en Sudamérica y
  México, las últimas 4 fechas del favorito en la primera fase larga (8+
  partidos) de una temporada con dos o más, y el cierre de las ligas que son
  el Apertura (Uruguay 268, Paraguay 250). La fase de cada partido sale de las
  fases de la liga y de los partidos jugados por equipo en cada una
  (`/ligas/{id}` y `/standings?fase=`), repartidos en orden de fecha.
- **Quién ya no se juega nada** (`favNada`, `rivalNada` y los cruces): en las
  ligas de tabla única, con la tabla al día de ANTES del partido. Nada = ya
  campeón, ya descendido, o las dos cosas a la vez: no alcanza ni ganando todo
  al que hoy ocupa el último cupo internacional (`CUPOS`, 7 por defecto) y los
  tres últimos no lo alcanzan ni ganando todo. Es matemática, no prensa: el
  que «ya no pelea» sin estar cerrado no entra.
- **Torneos internacionales** (`favAntesInt`, `favTrasInt`, `rivalEntreInt`):
  el favorito juega Champions, Europa League, Conference, Libertadores o
  Sudamericana en los 4 días siguientes, o lo hizo en los 4 anteriores. Se
  compara contra los partidos de liga de los equipos que jugaron un torneo
  internacional ese año sin uno cerca.

Lo que NO mide: el reglamento fino de cada liga (cupos por copa, promedios del
descenso, liguillas); la cuota, que no hay hacia atrás. Una liga-temporada con
partidos por jugarse no entra a las señales de cierre ni a la tabla (no se
sabe cuánto le queda a cada uno); sí su Apertura si ya terminó. Lee, no escribe.

    python -m backend.backtest_cierre_torneo --api --cache carpeta [--anos 5] [--json salida.json]
      (baja con SAD_API_BASE y el token de Cowork: fixtures por liga-temporada y /niveles por equipo)
    python -m backend.backtest_cierre_torneo --cache carpeta      (rehace lo bajado)
"""
from __future__ import annotations

import argparse
import json
import os
import random
import time
import urllib.parse
import urllib.request
from bisect import bisect_left, bisect_right
from collections import defaultdict, deque
from datetime import date, timedelta

from backend.backtest_rival_resiste import _boot, _signo

FAVORITO_NIVEL = 0.5
ANOS = 5
MIN_LIGA = 30
MIN_PARTIDOS_TEMPORADA = 10     # con menos, la liga-temporada del equipo tiene huecos: no se cuenta lo que le queda
PARON_DIAS = 12
VENTANA = ("11-08", "12-01")    # mes-día, los dos incluidos

# las ligas nacionales de clubes del padrón, por región (las copas, las de
# selecciones y los torneos internacionales no tienen «últimas fechas»)
REGIONES = {
    "Europa": {39, 140, 135, 78, 61, 94, 88, 144, 197, 203},
    "Sudamérica": {128, 1032, 265, 268, 270, 281, 299, 344, 71, 72, 239, 242, 250, 252},
    "México": {262},
}
REGION_DE = {lg: r for r, ligas in REGIONES.items() for lg in ligas}
INTERNACIONALES = {2, 3, 848, 13, 11}   # Champions, Europa League, Conference, Libertadores, Sudamericana
LIGAS_APERTURA = {268, 250}             # la liga ES el Apertura (Uruguay, Paraguay)
REGIONES_APERTURA = ("Sudamérica", "México")
FASE_LARGA = 8                          # partidos por equipo para que una fase cuente como torneo
CUPOS = {71: 12, 72: 4}                 # último puesto con premio (copa internacional o ascenso); el resto, 7
CUPO = 7
DESCIENDEN = 3
DIAS_INT = 7                            # usuario, 01/12/2026: «¿solo 4 días? pueden ser hasta 7»
DIAS_INT_CORTO = 4
# las copas nacionales grandes (solo para saber quién juega cuándo: sus partidos no son casos)
COPAS = {45, 48, 143, 137, 81, 66, 96, 147, 90, 199, 206, 130, 241, 267, 917, 73}
# las selecciones de cada región (para saber cuándo hay fecha FIFA) y el Mundial, que vale para todas
SELECCIONES = {"Sudamérica": {34, 9}, "Europa": {32, 5, 960, 4}, "México": {31, 22}}
SELECCIONES_TODAS = {1, 37}
FIFA_ANTES, FIFA_DESPUES = 4, 1         # el convocado se va unos 4 días antes y vuelve al día siguiente
# el mercado de pases de Europa, aproximado y de memoria (verano 01/07-02/09, invierno 01/01-02/02)
MERCADO_EUROPA = (("01-01", "02-02"), ("07-01", "09-02"))
# EL FAVORITO OCASIONAL (01/12/2026, usuario: «habría que medir cuánto sirve si lo marcamos»): de los
# últimos `OCASIONAL_VENTANA` partidos de liga del equipo ANTERIORES a este, en qué parte fue favorito
# por nivel. Se evalúa con `OCASIONAL_MIN` partidos previos o más. Los cortes, escritos antes de correr.
OCASIONAL_VENTANA = 40
OCASIONAL_MIN = 20
PAIS = {39: "Inglaterra", 140: "España", 135: "Italia", 78: "Alemania", 61: "Francia", 94: "Portugal",
        88: "Países Bajos", 144: "Bélgica", 197: "Grecia", 203: "Turquía", 128: "Argentina", 1032: "Argentina",
        265: "Chile", 268: "Uruguay", 270: "Uruguay", 281: "Perú", 299: "Venezuela", 344: "Bolivia", 71: "Brasil",
        72: "Brasil B", 239: "Colombia", 242: "Ecuador", 250: "Paraguay", 252: "Paraguay", 262: "México"}

SENALES = {
    "cierre4": (lambda c: None if c["restan"] is None else c["restan"] <= 3,
                "últimas 4 fechas del favorito (la fijada)"),
    "cierre2": (lambda c: None if c["restan"] is None else c["restan"] <= 1, "últimas 2 fechas del favorito"),
    "cierre8": (lambda c: None if c["restan"] is None else c["restan"] <= 7, "últimas 8 fechas del favorito"),
    "rivalCierre4": (lambda c: None if c["restanRival"] is None else c["restanRival"] <= 3,
                     "últimas 4 fechas del rival"),
    "arranque4": (lambda c: None if c["restan"] is None else c["jugados"] <= 3,
                  "contraste: primeras 4 fechas del favorito"),
    "ventana": (lambda c: VENTANA[0] <= c["fecha"][5:] <= VENTANA[1], "entre el 08/11 y el 01/12 de su año"),
    "paron": (lambda c: None if c["restan"] is None else c["paron"],
              f"vuelta de un hueco de {PARON_DIAS}+ días sin partidos en la liga"),
    "cierreApertura4": (lambda c: c["cierreApertura"], "últimas 4 fechas del Apertura (ligas con Apertura y Clausura)"),
    "cierreFase4": (lambda c: c["cierreFase"], "últimas 4 fechas de cualquier fase larga (ligas con dos o más)"),
    "favNada": (lambda c: c["favNada"], "el favorito ya no se juega nada (tabla única, matemático)"),
    "rivalNada": (lambda c: c["rivalNada"], "el rival ya no se juega nada"),
    "favNadaRivalNo": (lambda c: None if c["favNada"] is None else c["favNada"] and not c["rivalNada"],
                       "el favorito no se juega nada y el rival sí"),
    "rivalNadaFavNo": (lambda c: None if c["favNada"] is None else c["rivalNada"] and not c["favNada"],
                       "el rival no se juega nada y el favorito sí"),
    "ocasional20": (lambda c: None if c["vecesFav"] is None else c["vecesFav"] < 0.20,
                    f"favorito ocasional: fue favorito en menos del 20 % de sus {OCASIONAL_VENTANA} anteriores (la fijada)"),
    "ocasional10": (lambda c: None if c["vecesFav"] is None else c["vecesFav"] < 0.10, "…en menos del 10 %"),
    "ocasional30": (lambda c: None if c["vecesFav"] is None else c["vecesFav"] < 0.30, "…en menos del 30 %"),
    "habitual60": (lambda c: None if c["vecesFav"] is None else c["vecesFav"] >= 0.60,
                   "contraste: favorito habitual, lo fue en el 60 % o más"),
    "fechaFifa": (lambda c: c["fechaFifa"],
                  "la liga se juega en fecha FIFA de su región (titulares convocados a la selección)"),
    "arranqueApertura4": (lambda c: c["arranqueApertura"], "primeras 4 fechas del Apertura (ligas con Apertura y Clausura)"),
    "arranqueClausura4": (lambda c: c["arranqueClausura"], "primeras 4 fechas del Clausura o de la segunda fase larga"),
    "mercadoEuropa": (lambda c: None if c["region"] != "Europa" else
                      any(a <= c["fecha"][5:] <= b for a, b in MERCADO_EUROPA),
                      "Europa con el mercado de pases abierto (fechas aproximadas)"),
    "favAntesInt": (lambda c: _cerca(c["diasAntesInt"], DIAS_INT),
                    f"el favorito juega un torneo internacional en los {DIAS_INT} días siguientes"),
    "favTrasInt": (lambda c: _cerca(c["diasTrasInt"], DIAS_INT),
                   f"el favorito jugó un torneo internacional en los {DIAS_INT} días anteriores"),
    "favAntesInt4": (lambda c: _cerca(c["diasAntesInt"], DIAS_INT_CORTO), f"…en los {DIAS_INT_CORTO} días siguientes"),
    "favTrasInt4": (lambda c: _cerca(c["diasTrasInt"], DIAS_INT_CORTO), f"…en los {DIAS_INT_CORTO} días anteriores"),
    "rivalEntreInt": (lambda c: None if c["rivalAntesInt"] is None else
                      bool(_cerca(c["rivalAntesInt"], DIAS_INT) or _cerca(c["rivalTrasInt"], DIAS_INT)),
                      f"el rival tiene un torneo internacional a {DIAS_INT} días o menos"),
    "favAntesCopa": (lambda c: _cerca(c["diasAntesCopa"], DIAS_INT),
                     f"el favorito juega la copa nacional en los {DIAS_INT} días siguientes"),
    "favTrasCopa": (lambda c: _cerca(c["diasTrasCopa"], DIAS_INT),
                    f"el favorito jugó la copa nacional en los {DIAS_INT} días anteriores"),
}


def _cerca(dias: int | None, tope: int) -> bool | None:
    """`dias`: None = no se evalúa; 0 = sin partido de ese torneo a la vista; n = a n días."""
    return None if dias is None else 1 <= dias <= tope


def _bin(c: dict) -> tuple:
    return (min(int(c["ventaja"] / 0.1), 30), c["local"])


def _dias(a: str, b: str) -> int:
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


# ── lo que se sabía antes de cada partido ────────────────────────────────────

def _fases_por_partido(por_eq: dict, fases: dict, abiertas: set) -> tuple[dict, set]:
    """{(fixture, equipo): (n.º de fase larga, lo que le queda en la fase)} y las
    liga-temporadas con dos o más fases largas. Los partidos de cada equipo se
    reparten, en orden de fecha, entre las fases de su liga-temporada según los
    que jugó en cada una; si no calzan, ese equipo queda sin fase."""
    out, partidas = {}, set()
    for clave, lista in fases.items():
        lg, tp = (int(x) for x in clave.split("-"))
        largas = [i for i, (_, pj) in enumerate(lista) if pj and max(pj.values()) >= FASE_LARGA]
        if len(largas) < 2:
            continue
        partidas.add((lg, tp))
        con_partidos = [i for i, (_, pj) in enumerate(lista) if pj]
        for t in {int(t) for _, pj in lista for t in pj}:
            ids = por_eq.get((lg, tp, t)) or []
            if sum(int(pj.get(str(t), 0)) for _, pj in lista) != len(ids):
                continue
            k = 0
            for i, (_, pj) in enumerate(lista):
                n = int(pj.get(str(t), 0))
                # la última fase con partidos de una temporada abierta puede estar a medias: no se sabe cuánto queda
                confiable = not ((lg, tp) in abiertas and i == con_partidos[-1])
                if i in largas and confiable:
                    for j in range(n):
                        out[(ids[k + j], t)] = (largas.index(i), n - j - 1, j)
                k += n
    return out, partidas


def _nada(pts: dict, jug: dict, total: dict, t: int, cupo: int) -> bool | None:
    """¿`t` ya no se juega nada, con la tabla de ANTES del partido? Campeón, descendido,
    o sin alcanzar el último cupo y sin que lo alcancen los tres últimos."""
    if t not in total:
        return None
    resta = {x: total[x] - jug.get(x, 0) for x in total}
    orden = sorted(total, key=lambda x: -pts.get(x, 0))
    p = pts.get(t, 0)
    techo = {x: pts.get(x, 0) + 3 * resta[x] for x in total}
    if all(p > techo[x] for x in total if x != t):
        return True                                               # campeón
    if techo[t] < pts.get(orden[-DESCIENDEN - 1], 0):
        return True                                               # descendido
    sin_cupo = techo[t] < pts.get(orden[min(cupo, len(orden)) - 1], 0)
    a_salvo = all(p > techo[x] for x in orden[-DESCIENDEN:] if x != t) and t not in orden[-DESCIENDEN:]
    return sin_cupo and a_salvo


def casos(fixtures: list[dict], niveles: dict[int, list], abiertas: set | None = None, desde: str = "",
          fases: dict | None = None, internacionales: list[dict] | None = None,
          copas: list[dict] | None = None, programados: list[dict] | None = None,
          selecciones: list[dict] | None = None) -> list[dict]:
    """Un caso por partido con favorito por nivel. `fixtures`: {id, fecha, ligaId,
    temporada, local, visita, golesLocal, golesVisita}; `niveles[equipo]` =
    [{fecha, nivel}]; `abiertas` = {(liga, temporada)} con partidos por jugarse;
    `fases["liga-temporada"]` = [[fase, {equipo: jugados}], …] en orden de fecha
    ([] = una sola fase); `internacionales` y `copas` = fixtures de `INTERNACIONALES`
    y de `COPAS`; `programados` = lo que falta jugar de las abiertas ({ligaId,
    temporada, local, visita}): con eso una temporada abierta también cuenta lo
    que le queda a cada uno (sin la liguilla que todavía no tiene fecha)."""
    abiertas = abiertas or set()
    niv = {}
    for t, filas in niveles.items():
        orden = sorted(filas, key=lambda n: str(n["fecha"]))
        niv[t] = ([str(n["fecha"])[:10] for n in orden], [float(n["nivel"]) for n in orden])

    def previo(t: int, dia: str) -> float | None:
        if t not in niv:
            return None
        i = bisect_left(niv[t][0], dia)      # el nivel de un día ANTERIOR: el del mismo día ya trae el resultado
        return niv[t][1][i - 1] if i > 0 else None

    # el mismo partido con dos ids entra una vez
    unicos = {}
    for f in fixtures:
        if f.get("golesLocal") is None or f.get("golesVisita") is None or f.get("ligaId") not in REGION_DE:
            continue
        unicos.setdefault((str(f["fecha"])[:10], f["local"], f["visita"]), f)
    fx = sorted(unicos.values(), key=lambda f: (str(f["fecha"]), f["id"]))

    por_lt = defaultdict(list)
    for f in fx:
        por_lt[(f["ligaId"], f["temporada"])].append(f)
    orden_eq, tras_paron = {}, set()                # (liga, temp, equipo) -> [ids en orden] · (id, equipo) tras un hueco
    for (lg, tp), lista in por_lt.items():
        ultimo_dia, ultimo_eq = None, {}
        for f in lista:
            dia = str(f["fecha"])[:10]
            hueco = ultimo_dia is not None and _dias(ultimo_dia, dia) >= PARON_DIAS
            if hueco:
                ultimo_eq = {t: "paron" for t in ultimo_eq}
            for t in (f["local"], f["visita"]):
                orden_eq.setdefault((lg, tp, t), []).append(f["id"])
                if ultimo_eq.get(t) == "paron":
                    tras_paron.add((f["id"], t))
                ultimo_eq[t] = dia
            ultimo_dia = dia
    pos = {(k, i): (n, len(ids)) for k, ids in orden_eq.items() for n, i in enumerate(ids)}

    faltan = defaultdict(int)
    for f in programados or []:
        for t in (f["local"], f["visita"]):
            faltan[(f["ligaId"], f["temporada"], t)] += 1

    def cuenta(f: dict, t: int) -> tuple[int | None, int | None]:
        k = (f["ligaId"], f["temporada"], t)
        n, total = pos[(k, f["id"])]
        if (f["ligaId"], f["temporada"]) in abiertas:
            if programados is None:
                return None, None
            total += faltan[k]
        if total < MIN_PARTIDOS_TEMPORADA:
            return None, None
        return n, total - n - 1

    # la fase de cada partido (ligas con Apertura y Clausura)
    fase_de, partidas = _fases_por_partido(orden_eq, fases or {}, abiertas)

    def cierre_fase(f: dict, t: int, solo_apertura: bool) -> bool | None:
        lg, tp = f["ligaId"], f["temporada"]
        if REGION_DE[lg] not in REGIONES_APERTURA:
            return None
        if lg in LIGAS_APERTURA or (not solo_apertura and lg in (270, 252)):
            r = cuenta(f, t)[1]
            return None if r is None else r <= 3
        if (lg, tp) not in partidas:
            return None
        x = fase_de.get((f["id"], t))
        if x is None:
            return None if (lg, tp) in abiertas else False       # liguilla o fase corta: no es cierre
        return x[1] <= 3 and (x[0] == 0 or not solo_apertura)

    def arranque_fase(f: dict, t: int, apertura: bool) -> bool | None:
        lg, tp = f["ligaId"], f["temporada"]
        if REGION_DE[lg] not in REGIONES_APERTURA:
            return None
        if lg in (LIGAS_APERTURA if apertura else (270, 252)):
            return pos[((lg, tp, t), f["id"])][0] <= 3
        if lg in LIGAS_APERTURA or lg in (270, 252) or (lg, tp) not in partidas:
            return None
        x = fase_de.get((f["id"], t))
        if x is None:
            return False
        return x[2] <= 3 and (x[0] == 0) == apertura

    # las fechas FIFA de cada región: los días con partido de sus selecciones
    dias_sel = {r: sorted({str(f["fecha"])[:10] for f in selecciones or []
                           if f["ligaId"] in SELECCIONES[r] | SELECCIONES_TODAS}) for r in SELECCIONES}

    def fecha_fifa(region: str, dia: str) -> bool | None:
        if selecciones is None:
            return None
        ds = dias_sel[region]
        i = bisect_left(ds, (date.fromisoformat(dia) - timedelta(days=FIFA_DESPUES)).isoformat())
        return i < len(ds) and _dias(dia, ds[i]) <= FIFA_ANTES

    # la tabla al día, en las ligas de tabla única ya cerradas
    nada = {}
    for (lg, tp), lista in por_lt.items():
        if fases is None or fases.get(f"{lg}-{tp}") != [] or (lg, tp) in abiertas:
            continue
        total = {t: len(ids) for (l2, t2, t), ids in orden_eq.items() if (l2, t2) == (lg, tp)}
        if not total or max(total.values()) - min(total.values()) > 2:
            continue
        pts, jug, i = defaultdict(int), defaultdict(int), 0
        while i < len(lista):
            dia = str(lista[i]["fecha"])[:10]
            del_dia = [f for f in lista[i:] if str(f["fecha"])[:10] == dia]
            for f in del_dia:                         # con la tabla de ANTES del día
                for t in (f["local"], f["visita"]):
                    nada[(f["id"], t)] = _nada(pts, jug, total, t, CUPOS.get(lg, CUPO))
            for f in del_dia:
                gl, gv = f["golesLocal"], f["golesVisita"]
                pts[f["local"]] += 3 if gl > gv else 1 if gl == gv else 0
                pts[f["visita"]] += 3 if gv > gl else 1 if gl == gv else 0
                jug[f["local"]] += 1
                jug[f["visita"]] += 1
            i += len(del_dia)

    # los torneos internacionales y las copas nacionales de cada equipo
    def cercania(partidos: list[dict] | None):
        dias = defaultdict(set)
        for f in partidos or []:
            for t in (f["local"], f["visita"]):
                dias[t].add(str(f["fecha"])[:10])
        dias = {t: sorted(d) for t, d in dias.items()}
        anos = {(t, d[:4]) for t, ds in dias.items() for d in ds}

        def de(t: int, dia: str) -> tuple[int | None, int | None]:
            """(días hasta el siguiente, días desde el anterior) entre los equipos que jugaron
            ese torneo ese año; 0 = no hay; None = no se evalúa."""
            if partidos is None or (t, dia[:4]) not in anos:
                return None, None
            ds = dias[t]
            i, j = bisect_left(ds, dia), bisect_right(ds, dia)
            return (_dias(dia, ds[j]) if j < len(ds) else 0, _dias(ds[i - 1], dia) if i > 0 else 0)
        return de

    cerca_int, cerca_copa = cercania(internacionales), cercania(copas)

    out = []
    fue_fav = defaultdict(lambda: deque(maxlen=OCASIONAL_VENTANA))   # equipo -> ¿fue favorito? en sus anteriores
    for f in fx:
        dia = str(f["fecha"])[:10]
        nl, nv = previo(f["local"], dia), previo(f["visita"], dia)
        hay_fav = nl is not None and nv is not None and abs(nl - nv) >= FAVORITO_NIVEL
        local = hay_fav and nl > nv
        fav, riv = (f["local"], f["visita"]) if local else (f["visita"], f["local"])
        antes = fue_fav[fav]
        veces_fav = sum(antes) / len(antes) if len(antes) >= OCASIONAL_MIN else None
        if nl is not None and nv is not None:       # lo de este partido entra DESPUÉS de leer lo anterior
            fue_fav[f["local"]].append(hay_fav and local)
            fue_fav[f["visita"]].append(hay_fav and not local)
        if dia < desde or not hay_fav:
            continue
        gf, gc = (f["golesLocal"], f["golesVisita"]) if local else (f["golesVisita"], f["golesLocal"])
        jugados, restan = cuenta(f, fav)
        _, restan_rival = cuenta(f, riv)
        antes, tras = cerca_int(fav, dia)
        r_antes, r_tras = cerca_int(riv, dia)
        c_antes, c_tras = cerca_copa(fav, dia)
        out.append({"fixtureId": f["id"], "team": fav, "rival": riv, "fecha": dia, "liga": f["ligaId"],
                    "temporada": f["temporada"], "region": REGION_DE[f["ligaId"]], "local": local,
                    "gana": gf > gc, "empata": gf == gc, "ventaja": abs(nl - nv),
                    "jugados": jugados, "restan": restan, "restanRival": restan_rival,
                    "paron": (f["id"], fav) in tras_paron, "vecesFav": veces_fav,
                    "cierreApertura": cierre_fase(f, fav, True), "cierreFase": cierre_fase(f, fav, False),
                    "arranqueApertura": arranque_fase(f, fav, True), "arranqueClausura": arranque_fase(f, fav, False),
                    "fechaFifa": fecha_fifa(REGION_DE[f["ligaId"]], dia),
                    "favNada": nada.get((f["id"], fav)),
                    "rivalNada": None if nada.get((f["id"], fav)) is None else bool(nada.get((f["id"], riv))),
                    "diasAntesInt": antes, "diasTrasInt": tras, "rivalAntesInt": r_antes, "rivalTrasInt": r_tras,
                    "diasAntesCopa": c_antes, "diasTrasCopa": c_tras, "pais": PAIS.get(f["ligaId"])})
    return out


# ── la cuenta ────────────────────────────────────────────────────────────────

def separa(seg: list[dict], marca, semilla: int = 7) -> dict:
    """Con la señal contra sin ella, dentro del segmento. `diferencia` = cuánto más NO
    GANA el favorito con la señal que los sin señal de su mismo tramo fino y condición
    (> 0 = marca dónde no entrar)."""
    seg = [c for c in seg if marca(c) is not None]
    con = [c for c in seg if marca(c)]
    sin = [c for c in seg if not marca(c)]
    tropiezos = sum(1 for c in seg if not c["gana"])
    out = {"n": len(seg), "conSenal": len(con), "parte": round(len(con) / len(seg), 4) if seg else None,
           "fallaCon": round(sum(1 for c in con if not c["gana"]) / len(con), 4) if con else None,
           "fallaSin": round(sum(1 for c in sin if not c["gana"]) / len(sin), 4) if sin else None,
           "empataCon": round(sum(1 for c in con if c["empata"]) / len(con), 4) if con else None,
           "empataSin": round(sum(1 for c in sin if c["empata"]) / len(sin), 4) if sin else None,
           "caza": round(sum(1 for c in con if not c["gana"]) / tropiezos, 4) if tropiezos else None}
    base = defaultdict(lambda: [0, 0])
    for c in sin:
        base[_bin(c)][0] += 0 if c["gana"] else 1
        base[_bin(c)][1] += 1
    esp = {k: s / n for k, (s, n) in base.items() if n >= 10}
    por_eq = defaultdict(lambda: [0.0, 0])
    for c in con:
        if _bin(c) in esp:
            por_eq[c["team"]][0] += (0 if c["gana"] else 1) - esp[_bin(c)]
            por_eq[c["team"]][1] += 1
    b = _boot(list(por_eq.values()), semilla)
    if b:
        out.update({"diferencia": round(b[0], 4), "ic95": [round(b[1], 4), round(b[2], 4)],
                    "separa": b[1] > 0 or b[2] < 0})
    else:
        out["sinDato"] = "menos de 30 casos o de 5 equipos con la señal"
    return out


def por_epoca(seg: list[dict], marca) -> list[dict]:
    fechas = sorted(c["fecha"] for c in seg if marca(c) is not None)
    if not fechas:
        return []
    corte = fechas[len(fechas) // 2]
    return [{"epoca": f"antes de {corte}", **separa([c for c in seg if c["fecha"] < corte], marca)},
            {"epoca": f"desde {corte}", **separa([c for c in seg if c["fecha"] >= corte], marca)}]


def por_ano(seg: list[dict], marca) -> list[dict]:
    anos = sorted({c["fecha"][:4] for c in seg})
    return [{"ano": a, **separa([c for c in seg if c["fecha"][:4] == a], marca)} for a in anos]


def por_liga(seg: list[dict], marca) -> dict:
    """En cada liga con MIN_LIGA+ casos con la señal: su residuo contra los SIN señal de
    la MISMA liga (una liga donde el favorito falla siempre más no cuenta como señal)."""
    filas = []
    for lg in sorted({c["liga"] for c in seg}):
        d = separa([c for c in seg if c["liga"] == lg], marca)
        if d["conSenal"] >= MIN_LIGA and d["fallaSin"] is not None:
            filas.append({"liga": lg, "n": d["conSenal"], "fallaCon": d["fallaCon"], "fallaSin": d["fallaSin"],
                          "residuo": round(d["fallaCon"] - d["fallaSin"], 4)})
    filas.sort(key=lambda x: -x["n"])
    pos = sum(1 for f in filas if f["residuo"] > 0)
    return {"ligas": filas, "enElSentido": pos, "alReves": len(filas) - pos, "pSigno": _signo(pos, len(filas))}


def se_repite(r: dict, epocas: list[dict]) -> bool:
    """Separa en todo el período y en las dos mitades, en el mismo sentido."""
    if not r.get("separa") or len(epocas) != 2:
        return False
    return all(e.get("separa") and (e["diferencia"] > 0) == (r["diferencia"] > 0) for e in epocas)


def por_mes(seg: list[dict]) -> list[dict]:
    """Descripción: cada mes contra el resto del año, en el mismo tramo y condición."""
    out = []
    for m in range(1, 13):
        mm = f"{m:02d}"
        d = separa(seg, lambda c, mm=mm: c["fecha"][5:7] == mm)
        out.append({"mes": mm, **d})
    return out


def evaluar(cs: list[dict]) -> dict:
    if not cs:
        return {"casos": 0, "lectura": "sin casos"}
    cs = sorted(cs, key=lambda c: (c["fecha"], c["fixtureId"]))
    out = {"casos": len(cs), "desde": cs[0]["fecha"], "hasta": cs[-1]["fecha"],
           "equipos": len({c["team"] for c in cs}), "ligas": len({c["liga"] for c in cs}),
           "noGana": round(sum(1 for c in cs if not c["gana"]) / len(cs), 4), "senales": []}
    for clave, (marca, nombre) in SENALES.items():
        fila = {"senal": clave, "nombre": nombre, "todos": separa(cs, marca), "porEpoca": por_epoca(cs, marca),
                "porAno": por_ano(cs, marca), "porLiga": por_liga(cs, marca),
                "porRegion": [{"region": r, **separa([c for c in cs if c["region"] == r], marca)} for r in REGIONES],
                "porPais": [{"pais": p, **separa([c for c in cs if c["pais"] == p], marca)}
                            for p in sorted({c["pais"] for c in cs if c["pais"]})],
                "muyFavorito": separa([c for c in cs if c["ventaja"] >= 1.0], marca)}
        fila["seRepite"] = se_repite(fila["todos"], fila["porEpoca"])
        out["senales"].append(fila)
    out["porMes"] = {r: por_mes([c for c in cs if c["region"] == r]) for r in REGIONES}
    out["lectura"] = lectura(out)
    return out


def lectura(r: dict) -> str:
    partes = []
    for s in r["senales"]:
        d = s["todos"]
        if "diferencia" not in d:
            partes.append(f"{s['senal']}: sin muestra")
            continue
        lg = s["porLiga"]
        partes.append(
            f"{s['senal']}: el favorito no gana {d['diferencia']:+.1%} contra los sin señal "
            f"(IC {d['ic95'][0]:+.1%} a {d['ic95'][1]:+.1%}, {d['conSenal']} con la señal, {d['parte']:.1%} de los "
            f"favoritos, caza {d['caza']:.1%} de los tropiezos), "
            + ("separa y se repite" if s["seRepite"] else "separa sin repetirse" if d.get("separa") else "no separa")
            + f"; ligas en el sentido {lg['enElSentido']} de {lg['enElSentido'] + lg['alReves']} (p {lg['pSigno']})")
    return " · ".join(partes)


# ── de dónde salen los datos ─────────────────────────────────────────────────

def _desde(anos: int, hoy: date | None = None) -> str:
    h = hoy or date.today()
    try:
        return h.replace(year=h.year - anos).isoformat()
    except ValueError:                      # 29 de febrero
        return h.replace(month=2, day=28, year=h.year - anos).isoformat()


def _get(base: str, token: str, ruta: str):
    ultimo = None
    for intento in range(4):
        try:
            req = urllib.request.Request(base + ruta, headers={"Authorization": "Bearer " + token})
            return json.load(urllib.request.urlopen(req, timeout=90))
        except Exception as e:  # noqa: BLE001 — red o 5xx pasajero: se reintenta y, al final, se avisa
            ultimo = e
            time.sleep(2 ** intento)
    print(f"  FALLO {ruta}: {ultimo}")
    return None


def bajar(cache: str, anos: int = ANOS) -> None:
    """fixtures.json, abiertas.json y n/<equipo>.json. Lo ya bajado no se vuelve a pedir."""
    from concurrent.futures import ThreadPoolExecutor
    base = os.environ["SAD_API_BASE"].rstrip("/")
    token = os.environ.get("SAD_TOKEN_COWORK") or os.environ["SAD_API_TOKEN"]
    os.makedirs(os.path.join(cache, "n"), exist_ok=True)
    hoy = date.today()
    # una temporada antes del corte: la europea que cruza el año y el nivel previo
    pares = [(lg, tp) for lg in sorted(REGION_DE) for tp in range(hoy.year - anos - 1, hoy.year + 1)]

    def temporada(par):
        lg, tp = par
        vistos, desde, fallo = {}, None, False
        while True:
            ruta = f"/fixtures?ligaId={lg}&temporada={tp}&estado=finalizado&orden=asc&limit=500"
            xs = _get(base, token, ruta + (f"&desde={desde}" if desde else ""))
            if xs is None:
                fallo = True
                break
            nuevos = [x for x in xs if x["id"] not in vistos]
            for x in nuevos:
                vistos[x["id"]] = {"id": x["id"], "fecha": x["fecha"], "ligaId": lg, "temporada": tp,
                                   "local": x["local"]["id"], "visita": x["visitante"]["id"],
                                   "golesLocal": x.get("golesLocal"), "golesVisita": x.get("golesVisitante")}
            if len(xs) < 500 or not nuevos:
                break
            desde = xs[-1]["fecha"][:10]
        # abierta = con partidos por jugarse DESDE HOY (un aplazado que nunca se jugó no la deja abierta)
        prog = _get(base, token, f"/fixtures?ligaId={lg}&temporada={tp}&estado=programado&desde={hoy.isoformat()}&limit=1")
        return par, list(vistos.values()), (prog is None or bool(prog) or fallo)

    with ThreadPoolExecutor(4) as ex:   # 4 a la vez: no apretar la RAM de Railway
        res = list(ex.map(temporada, pares))
    fixtures = [f for _, fs, _ in res for f in fs]
    abiertas = [list(par) for par, fs, abierta in res if abierta and fs]
    json.dump(fixtures, open(os.path.join(cache, "fixtures.json"), "w"))
    json.dump(abiertas, open(os.path.join(cache, "abiertas.json"), "w"))

    # los torneos internacionales de clubes (solo para saber quién juega cuándo)
    pares_int = [(lg, tp) for lg in sorted(INTERNACIONALES) for tp in range(hoy.year - anos - 1, hoy.year + 1)]
    with ThreadPoolExecutor(4) as ex:
        inter = [f for _, fs, _ in ex.map(temporada, pares_int) for f in fs]
    json.dump(inter, open(os.path.join(cache, "internacionales.json"), "w"))
    pares_copa = [(lg, tp) for lg in sorted(COPAS) for tp in range(hoy.year - anos - 1, hoy.year + 1)]
    with ThreadPoolExecutor(4) as ex:
        json.dump([f for _, fs, _ in ex.map(temporada, pares_copa) for f in fs], open(os.path.join(cache, "copas.json"), "w"))

    ligas_sel = sorted(SELECCIONES_TODAS.union(*SELECCIONES.values()))
    pares_sel = [(lg, tp) for lg in ligas_sel for tp in range(hoy.year - anos - 1, hoy.year + 2)]
    with ThreadPoolExecutor(4) as ex:
        json.dump([f for _, fs, _ in ex.map(temporada, pares_sel) for f in fs],
                  open(os.path.join(cache, "selecciones.json"), "w"))

    # lo que falta jugar de las abiertas (lo que ya tiene fecha)
    def por_jugar(par):
        lg, tp = par
        xs = _get(base, token, f"/fixtures?ligaId={lg}&temporada={tp}&estado=programado&desde={hoy.isoformat()}"
                               "&orden=asc&limit=500") or []
        return [{"ligaId": lg, "temporada": tp, "local": x["local"]["id"], "visita": x["visitante"]["id"]} for x in xs]

    with ThreadPoolExecutor(4) as ex:
        prog = [f for fs in ex.map(por_jugar, [tuple(a) for a in abiertas]) for f in fs]
    json.dump(prog, open(os.path.join(cache, "programados.json"), "w"))

    # las fases de cada liga-temporada y los partidos jugados por equipo en cada una
    def fases_de(par):
        lg, tp = par
        meta = _get(base, token, f"/ligas/{lg}?temporada={tp}")
        if meta is None:
            return par, None
        lista = []
        for fase in meta.get("fases") or []:
            tabla = _get(base, token, f"/ligas/{lg}/standings?temporada={tp}&fase={urllib.parse.quote(fase)}")
            if tabla is None:
                return par, None
            lista.append([fase, {str(e["equipoId"]): e["partidosJugados"] for e in tabla if e["partidosJugados"]}])
        return par, lista

    con_partidos = sorted({(f["ligaId"], f["temporada"]) for f in fixtures})
    with ThreadPoolExecutor(4) as ex:
        fases = {f"{lg}-{tp}": lista for (lg, tp), lista in ex.map(fases_de, con_partidos) if lista is not None}
    json.dump(fases, open(os.path.join(cache, "fases.json"), "w"))
    equipos = sorted({t for f in fixtures for t in (f["local"], f["visita"])})
    faltan = [t for t in equipos if not os.path.exists(os.path.join(cache, "n", f"{t}.json"))]

    def nivel(t):
        xs = _get(base, token, f"/niveles/{t}?limit=500")
        if xs is not None:
            json.dump([{"fecha": x["fecha"], "nivel": x["nivel"]} for x in xs],
                      open(os.path.join(cache, "n", f"{t}.json"), "w"))
        return xs is not None

    with ThreadPoolExecutor(4) as ex:
        ok = sum(ex.map(nivel, faltan))
    print(f"bajados {len(fixtures):,} partidos de {len([r for r in res if r[1]])} liga-temporadas "
          f"({len(abiertas)} abiertas) y el nivel de {ok} de {len(faltan)} equipos que faltaban → {cache}")


def correr_cache(cache: str, anos: int = ANOS) -> dict:
    fixtures = json.load(open(os.path.join(cache, "fixtures.json")))
    abiertas = {tuple(x) for x in json.load(open(os.path.join(cache, "abiertas.json")))}
    niveles = {}
    for t in {t for f in fixtures for t in (f["local"], f["visita"])}:
        ruta = os.path.join(cache, "n", f"{t}.json")
        if os.path.exists(ruta):
            niveles[t] = json.load(open(ruta))
    def opcional(nombre):
        ruta = os.path.join(cache, nombre)
        return json.load(open(ruta)) if os.path.exists(ruta) else None
    fases, inter = opcional("fases.json"), opcional("internacionales.json")
    r = evaluar(casos(fixtures, niveles, abiertas, _desde(anos), fases, inter, opcional("copas.json"),
                      opcional("programados.json"), opcional("selecciones.json")))
    r.update({"partidos": len(fixtures), "abiertas": len(abiertas), "anos": anos,
              "ligaTemporadasConFases": len(fases or {}), "partidosInternacionales": len(inter or [])})
    return r


def _imprimir(r: dict, nombres: dict | None = None) -> None:
    if not r.get("casos"):
        print(r.get("lectura"))
        return
    nombres = nombres or {}
    print(f"\n{r['casos']:,} favoritos por nivel ({FAVORITO_NIVEL:g}+) · {r['desde']} → {r['hasta']} · "
          f"{r['equipos']:,} equipos · {r['ligas']} ligas · no ganan {r['noGana']:.1%}\n")

    def x(d):
        if not d or not d.get("conSenal"):
            return f"n {d.get('n', 0) if d else 0:>6}  sin casos con la señal"
        base = (f"n {d['n']:>6}  marca {d['parte']:5.1%}  falla {d['fallaCon']:5.1%} con / {d['fallaSin']:5.1%} sin"
                f"  empata {d['empataCon']:5.1%} / {d['empataSin']:5.1%}  caza {d['caza']:5.1%}")
        if "diferencia" not in d:
            return base + f"  · {d.get('sinDato', '')}"
        return (base + f"  · dif {d['diferencia']:+.1%} IC [{d['ic95'][0]:+.1%}, {d['ic95'][1]:+.1%}]"
                + ("  SEPARA" if d["separa"] else ""))
    for s in r["senales"]:
        print(f"{s['senal']}: {s['nombre']}")
        print(f"  todos               {x(s['todos'])}" + ("  · SE REPITE" if s["seRepite"] else ""))
        for e in s["porEpoca"]:
            print(f"    {e['epoca']:<17} {x(e)}")
        print(f"  muy favorito (1,0+) {x(s['muyFavorito'])}")
        for g in s["porRegion"]:
            print(f"    {g['region']:<17} {x(g)}")
        for a in s["porAno"]:
            print(f"    {a['ano']:<17} {x(a)}")
        lg = s["porLiga"]
        print(f"  por liga: {lg['enElSentido']} en el sentido, {lg['alReves']} al revés (p signo {lg['pSigno']})")
        for f in lg["ligas"]:
            print(f"    {str(nombres.get(f['liga'], f['liga'])):<44} n {f['n']:>4}  falla {f['fallaCon']:5.1%} con / "
                  f"{f['fallaSin']:5.1%} sin  ({f['residuo']:+.1%})")
        print()
    print("por MES (cada mes contra el resto del año de su región, mismo tramo y condición):")
    for reg, meses in r["porMes"].items():
        print(f"  {reg}")
        for m in meses:
            if m.get("conSenal"):
                print(f"    {m['mes']}  {x(m)}")
    print("\n(dif > 0 = con la señal el favorito NO GANA más que los sin señal de su mismo tramo: marca dónde no entrar)")
    print(r["lectura"])


def main() -> None:
    ap = argparse.ArgumentParser(description="¿El favorito gana menos en el cierre del torneo?")
    ap.add_argument("--api", action="store_true", help="bajar de SAD_API_BASE con el token de Cowork a --cache")
    ap.add_argument("--cache", required=True, help="carpeta con fixtures.json, abiertas.json y n/<equipo>.json")
    ap.add_argument("--anos", type=int, default=ANOS, help=f"años hacia atrás que se evalúan (por defecto {ANOS})")
    ap.add_argument("--json", help="guardar el resumen en este archivo")
    a = ap.parse_args()
    if a.api:
        bajar(a.cache, a.anos)
    r = correr_cache(a.cache, a.anos)
    try:
        from backend.ingesta.extractor import LIGAS
        nombres = dict(LIGAS)
    except Exception:  # noqa: BLE001 — sin el extractor salen los ids de liga
        nombres = {}
    _imprimir(r, nombres)
    if a.json:
        json.dump(r, open(a.json, "w"), ensure_ascii=False, indent=1)
        print(f"\nresumen en {a.json}")


if __name__ == "__main__":
    random.seed(7)
    main()
