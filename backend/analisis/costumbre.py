"""LA COSTUMBRE DE SER FAVORITO (01/12/2026, usuario: «habría que medir esto de
favorito ocasional… tal vez no categórico como el semáforo, algo más continuo
con números»).

El nivel del motor mira 20 partidos y mide a todos con la misma vara: al club
chico en racha le cree de más y al grande de menos. La burbuja no comete ese
error porque compara a cada equipo con su propia historia. Esto le lleva la
misma idea al favorito, con un número:

    costumbre = de los últimos `VENTANA` partidos de LIGA del equipo ANTERIORES
                a este, la parte en que fue favorito por nivel (su nivel previo
                `FAVORITO_NIVEL` o más sobre el del rival)

Medido en 5 años y 25 ligas (`backend.backtest_cierre_torneo`, 21.035
favoritos por nivel; docs/METODO_APUESTA.md, «La marca favorito ocasional»):
el favorito gana 37,8 % con costumbre bajo 10 %, 40,4 % entre 10 y 20, 42,0 %
entre 20 y 30, 46,4 % entre 30 y 40, 50,7 % entre 40 y 50, 56,9 % entre 50 y
60, 60,9 % entre 60 y 75 y 69,5 % desde 75, igual en las dos mitades. Con el
favorito de la casa (2026, 1.654 partidos) sube de 46-51 % bajo 40 a 68,7 %
desde 60.

Es una GUÍA de cuánto confiar, no una probabilidad ni un elegido: no toca el
1X2 ni la fórmula del nivel. Con menos de `MINIMO` partidos previos de liga no
hay número (None), que no es un cero. Solo lee.
"""
from __future__ import annotations

from bisect import bisect_left
from collections import defaultdict
from datetime import date, timedelta

VENTANA = 40
MINIMO = 20
FAVORITO_NIVEL = 0.5
DIAS_ATRAS = 1500           # hasta dónde se buscan los 40 anteriores
AMISTOSOS = {667, 10}
# las bandas con que se lee el número (% de costumbre): [desde, hasta)
BANDAS = ((0, 20), (20, 40), (40, 60), (60, 101))


def banda(parte: float | None) -> str | None:
    if parte is None:
        return None
    pct = 100 * parte
    for a, b in BANDAS:
        if a <= pct < b:
            return f"{a}-{min(b, 100)}"
    return None


def costumbres(partidos: list[dict], niveles: dict[int, list[tuple[str, float]]],
               pedidos: dict[int, tuple[int, int, str]]) -> dict[int, dict]:
    """El corazón, sin base. `partidos`: de liga y terminados, {fecha, local,
    visita}; `niveles[equipo]` = [(fecha, nivel)] en orden; `pedidos` =
    {fixture: (local, visita, fecha)}. Devuelve {fixture: {"local": c, "visita": c}}
    con c = {"partidos", "favorito", "parte"} o None."""
    dias = {t: [str(f)[:10] for f, _ in filas] for t, filas in niveles.items()}

    def previo(t: int, dia: str) -> float | None:
        if t not in dias:
            return None
        i = bisect_left(dias[t], dia)      # el nivel de un día ANTERIOR: el del mismo día ya trae el resultado
        return niveles[t][i - 1][1] if i > 0 else None

    fue = defaultdict(list)                # equipo -> [(día, ¿fue favorito?)]
    vistos = set()
    for p in sorted(partidos, key=lambda p: str(p["fecha"])):
        dia = str(p["fecha"])[:10]
        if (dia, p["local"], p["visita"]) in vistos:      # el mismo partido con dos ids entra una vez
            continue
        vistos.add((dia, p["local"], p["visita"]))
        nl, nv = previo(p["local"], dia), previo(p["visita"], dia)
        if nl is None or nv is None:
            continue
        fue[p["local"]].append((dia, nl - nv >= FAVORITO_NIVEL))
        fue[p["visita"]].append((dia, nv - nl >= FAVORITO_NIVEL))

    def de(t: int, dia: str) -> dict | None:
        lista = fue.get(t) or []
        i = bisect_left(lista, (dia, False))              # solo lo de días anteriores
        antes = lista[max(0, i - VENTANA):i]
        if len(antes) < MINIMO:
            return None
        k = sum(1 for _, f in antes if f)
        return {"partidos": len(antes), "favorito": k, "parte": round(k / len(antes), 3)}

    return {fid: {"local": de(l, str(f)[:10]), "visita": de(v, str(f)[:10])} for fid, (l, v, f) in pedidos.items()}


def _trozos(xs: list, n: int = 400):
    for i in range(0, len(xs), n):
        yield xs[i:i + n]


def de_partidos(pedidos: dict[int, tuple[int, int, str]]) -> dict[int, dict]:
    """Lo mismo desde la base: los partidos de liga de los equipos pedidos (sin
    copas nacionales, torneos internacionales, selecciones ni amistosos) y el
    nivel previo de cada uno y de sus rivales. Sin base, {}."""
    if not pedidos:
        return {}
    from backend import db as saddb
    from backend.analisis.escala import es_copa_nacional
    try:
        from backend.ingesta.extractor import LIGAS_INTERNACIONALES, TORNEOS_SELECCIONES
        fuera_liga = set(LIGAS_INTERNACIONALES) | set(TORNEOS_SELECCIONES) | AMISTOSOS
        internacionales = set(LIGAS_INTERNACIONALES)
    except Exception:  # noqa: BLE001 — sin el extractor queda el filtro por nombre de es_copa_nacional
        fuera_liga, internacionales = set(AMISTOSOS), set()
    equipos = sorted({t for l, v, _ in pedidos.values() for t in (l, v)})
    fechas = [str(f)[:10] for _, _, f in pedidos.values()]
    desde = (date.fromisoformat(min(fechas)) - timedelta(days=DIAS_ATRAS)).isoformat()
    hasta = max(fechas)
    try:
        filas = {}
        for tz in _trozos(equipos):
            m = ",".join("?" * len(tz))
            for r in saddb.query(
                    "sad",
                    "SELECT f.id, f.date, f.league_id, f.home_team_id, f.away_team_id, l.name AS liga FROM fixtures f "
                    "LEFT JOIN leagues l ON l.id=f.league_id WHERE f.status_short IN ('FT','AET','PEN') "
                    f"AND f.date >= ? AND f.date < ? AND (f.home_team_id IN ({m}) OR f.away_team_id IN ({m}))",
                    (desde, hasta, *tz, *tz)):
                filas[r["id"]] = r
        partidos = [{"fecha": str(r["date"]), "local": r["home_team_id"], "visita": r["away_team_id"]}
                    for r in filas.values()
                    if r["league_id"] not in fuera_liga
                    and not es_copa_nacional(r["league_id"], r["liga"] or "", internacionales)]
        todos = sorted({t for p in partidos for t in (p["local"], p["visita"])})
        niveles: dict[int, list] = defaultdict(list)
        d0 = (date.fromisoformat(desde) - timedelta(days=400)).isoformat()
        for tz in _trozos(todos):
            for r in saddb.query("levels", "SELECT team_id, date, level FROM team_levels "
                                           f"WHERE team_id IN ({','.join('?' * len(tz))}) AND date >= ? ORDER BY date",
                                 (*tz, d0)):
                if r["level"] is not None:
                    niveles[r["team_id"]].append((str(r["date"]), float(r["level"])))
    except Exception:  # noqa: BLE001 — sin la base de partidos o de niveles no hay número: la señal sale vacía
        return {}
    return costumbres(partidos, niveles, pedidos)
