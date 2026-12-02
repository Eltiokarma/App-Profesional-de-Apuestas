"""EL CIERRE DE TORNEO EN SUDAMÉRICA Y MÉXICO (02/12/2026, usuario: «lo que
tenemos que fijarnos es cuándo no apostar»).

Una señal de NO apostar, medida sobre nuestro elegido: en las 372 apuestas
cerradas del 13/11 al 30/11/2026, dentro del «verde sin alertas fuera del
medio» el elegido no ganó 50 % en Sudamérica y México (48 apuestas, casi todas
en cierre de torneo) y 27 % en el resto (95), en las dos mitades. Con el
favorito de la casa, de septiembre a noviembre, ganó 46 % en el cierre y 56 %
fuera (docs/METODO_APUESTA.md).

    cierre = al equipo le quedan `CIERRE_FECHAS` partidos o menos de esa
             liga y temporada después de este (los jugados después y los que
             ya tienen fecha; la liguilla sin fecha no cuenta)

Solo en las ligas de `LIGAS_CIERRE`. Sale de la base, sin IA. Fuera de esas
ligas no hay número (None), que no es un «no está en cierre». Solo lee.
"""
from __future__ import annotations

from collections import defaultdict

from backend.backtest_cierre_torneo import REGIONES

CIERRE_FECHAS = 3
LIGAS_CIERRE = REGIONES["Sudamérica"] | REGIONES["México"]
# lo que no se va a jugar no cuenta como partido que queda
NO_SE_JUEGA = {"CANC", "PST", "ABD", "AWD", "WO"}


def quedan(partidos: list[dict], pedidos: dict[int, tuple[int, int, int, int]]) -> dict[int, dict]:
    """El corazón, sin base. `partidos`: {id, fecha, ligaId, temporada, local,
    visita}; `pedidos` = {fixture: (liga, temporada, local, visita)}. Devuelve
    {fixture: {"local": n, "visita": n}}: los partidos de esa liga-temporada que
    le quedan a cada uno DESPUÉS del pedido."""
    por = defaultdict(list)
    for p in partidos:
        for t in (p["local"], p["visita"]):
            por[(p["ligaId"], p["temporada"], t)].append((str(p["fecha"]), p["id"]))
    fecha_de = {p["id"]: str(p["fecha"]) for p in partidos}
    out = {}
    for fid, (lg, tp, loc, vis) in pedidos.items():
        if fid not in fecha_de:
            continue
        f = fecha_de[fid]
        out[fid] = {lado: sum(1 for d, i in por[(lg, tp, t)] if d > f and i != fid)
                    for lado, t in (("local", loc), ("visita", vis))}
    return out


def de_partidos(pedidos: dict[int, tuple[int, int, int, int]]) -> dict[int, dict]:
    """Lo mismo desde la base, solo para las ligas de `LIGAS_CIERRE`. Sin base, {}."""
    pedidos = {fid: p for fid, p in pedidos.items() if p[0] in LIGAS_CIERRE and p[1] is not None}
    if not pedidos:
        return {}
    from backend import db as saddb
    partidos = []
    try:
        for lg, tp in sorted({(p[0], p[1]) for p in pedidos.values()}):
            for r in saddb.query("sad", "SELECT id, date, status_short, home_team_id, away_team_id FROM fixtures "
                                        "WHERE league_id=? AND league_season=?", (lg, tp)):
                if r["status_short"] not in NO_SE_JUEGA or r["id"] in pedidos:
                    partidos.append({"id": r["id"], "fecha": r["date"], "ligaId": lg, "temporada": tp,
                                     "local": r["home_team_id"], "visita": r["away_team_id"]})
    except Exception:  # noqa: BLE001 — sin la base de partidos no hay número: la señal sale vacía
        return {}
    return quedan(partidos, pedidos)
