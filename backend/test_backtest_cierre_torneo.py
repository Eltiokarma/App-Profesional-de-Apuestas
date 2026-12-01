"""El backtest del cierre de torneo detecta un cierre plantado, no inventa uno,
cuenta bien lo que le queda a cada equipo, no usa el nivel del mismo día y deja
afuera la liga-temporada abierta y el partido repetido con dos ids.

    python -m backend.test_backtest_cierre_torneo
"""
import random
import sys
from datetime import date, timedelta

from backend import backtest_cierre_torneo as ct

fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'OK ' if cond else 'FALLA'} {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))


def simular(cierre: float, semilla: int, temporadas: int = 6, equipos_n: int = 16):
    """Dos ligas (una por región) a ida y vuelta, una fecha por semana y nivel fijo.
    El favorito gana 50 %; con `cierre`, en sus últimas 4 fechas gana `cierre` menos."""
    rnd = random.Random(semilla)
    fixtures, niveles, fx = [], {}, 1
    for lg in (39, 281):
        equipos = [lg * 100 + i for i in range(equipos_n)]
        nivel = {t: rnd.uniform(1.0, 3.8) for t in equipos}
        for t in equipos:
            niveles[t] = [{"fecha": "2000-01-01T00:00:00Z", "nivel": nivel[t]}]
        for tp in range(temporadas):
            ronda = equipos[:]
            jornadas = 2 * (equipos_n - 1)
            for j in range(jornadas):
                dia = (date(2020 + tp, 2, 1) + timedelta(days=7 * j)).isoformat()
                for i in range(equipos_n // 2):
                    a, b = ronda[i], ronda[-1 - i]
                    if j >= equipos_n - 1:
                        a, b = b, a
                    p = 0.5 - (cierre if jornadas - j <= 4 else 0.0)
                    fav_local = nivel[a] > nivel[b]
                    gana = rnd.random() < p
                    empata = not gana and rnd.random() < 0.5
                    gl, gv = (1, 1) if empata else ((2, 0) if gana == fav_local else (0, 2))
                    fixtures.append({"id": fx, "fecha": dia + "T18:00:00Z", "ligaId": lg, "temporada": 2020 + tp,
                                     "local": a, "visita": b, "golesLocal": gl, "golesVisita": gv})
                    fx += 1
                ronda = [ronda[0]] + [ronda[-1]] + ronda[1:-1]
    return fixtures, niveles


# un cierre plantado se detecta; el arranque no se inventa
fx, nv = simular(0.20, 3)
r = ct.evaluar(ct.casos(fx, nv))
s = {x["senal"]: x for x in r["senales"]}
check("cierre plantado: cierre4 separa en el sentido", s["cierre4"]["todos"].get("separa")
      and s["cierre4"]["todos"]["diferencia"] > 0.1, s["cierre4"]["todos"])
check("cierre plantado: se repite en las dos mitades", s["cierre4"]["seRepite"])
check("cierre plantado: el arranque no separa", not s["arranque4"]["todos"].get("separa"), s["arranque4"]["todos"])
check("cierre plantado: las dos regiones lo ven",
      all(g.get("separa") for g in s["cierre4"]["porRegion"] if g["region"] != "México"), s["cierre4"]["porRegion"])

# sin efecto no inventa
fx0, nv0 = simular(0.0, 5)
r0 = ct.evaluar(ct.casos(fx0, nv0))
s0 = {x["senal"]: x for x in r0["senales"]}
check("sin efecto: cierre4 no se repite", not s0["cierre4"]["seRepite"], s0["cierre4"]["todos"])
check("sin efecto: la diferencia es chica", abs(s0["cierre4"]["todos"]["diferencia"]) < 0.05, s0["cierre4"]["todos"])

# la cuenta de lo que queda
cs = ct.casos(fx0, nv0)
t0 = cs[0]["team"]
mios = sorted((c for c in cs if c["team"] == t0 and c["temporada"] == 2020), key=lambda c: c["fecha"])
check("restan + jugados + 1 = partidos del equipo en la liga-temporada",
      all(c["restan"] + c["jugados"] + 1 == 30 for c in mios), [(c["jugados"], c["restan"]) for c in mios][:5])
check("lo que queda baja con las fechas", [c["restan"] for c in mios] == sorted((c["restan"] for c in mios), reverse=True))

# la liga-temporada abierta no entra a las señales de cierre (sí a la ventana)
ab = ct.casos(fx0, nv0, {(39, 2025)})
abiertos = [c for c in ab if c["liga"] == 39 and c["temporada"] == 2025]
check("abierta: sin cuenta de lo que queda", abiertos and all(c["restan"] is None for c in abiertos))
check("abierta: cierre4 no la evalúa y la ventana sí",
      all(ct.SENALES["cierre4"][0](c) is None and ct.SENALES["ventana"][0](c) is not None for c in abiertos))

# desde: lo anterior no es caso, pero sí cuenta para lo que queda
de = ct.casos(fx0, nv0, desde="2023-01-01")
check("desde: ningún caso anterior", de and min(c["fecha"] for c in de) >= "2023-01-01")

# el mismo partido con dos ids entra una vez
dup = fx0 + [{**fx0[0], "id": 999999}]
check("dos ids del mismo partido: un caso", len(ct.casos(dup, nv0)) == len(cs))

# el nivel del mismo día no se usa (ya trae el resultado)
f1 = {"id": 1, "fecha": "2024-03-10T18:00:00Z", "ligaId": 39, "temporada": 2023, "local": 1, "visita": 2,
      "golesLocal": 1, "golesVisita": 0}
n1 = {1: [{"fecha": "2024-03-01T00:00:00Z", "nivel": 2.0}, {"fecha": "2024-03-10T18:00:00Z", "nivel": 3.5}],
      2: [{"fecha": "2024-03-01T00:00:00Z", "nivel": 2.0}]}
check("nivel del mismo día: no hace favorito", ct.casos([f1], n1) == [])
n1[1][1]["fecha"] = "2024-03-09T18:00:00Z"
c1 = ct.casos([f1], n1)
check("nivel del día anterior: sí", len(c1) == 1 and c1[0]["team"] == 1 and c1[0]["local"] and c1[0]["gana"])
check("pocos partidos en la liga-temporada: sin cuenta", c1[0]["restan"] is None)
check("liga fuera de las regiones: no entra", ct.casos([{**f1, "ligaId": 2}], n1) == [])

# el parón: el primer partido tras un hueco de 12+ días, no el arranque
fp = [{"id": i + 1, "fecha": d + "T18:00:00Z", "ligaId": 39, "temporada": 2023, "local": 1, "visita": 2,
       "golesLocal": 1, "golesVisita": 0} for i, d in enumerate(("2024-01-01", "2024-01-08", "2024-01-25", "2024-02-01"))]
np_ = {1: [{"fecha": "2023-01-01T00:00:00Z", "nivel": 3.0}], 2: [{"fecha": "2023-01-01T00:00:00Z", "nivel": 2.0}]}
check("parón: solo el primero tras el hueco", [c["paron"] for c in ct.casos(fp, np_)] == [False, False, True, False])

# la ventana del 08/11 al 01/12
v = ct.SENALES["ventana"][0]
check("ventana: bordes incluidos", v({"fecha": "2025-11-08"}) and v({"fecha": "2025-12-01"})
      and not v({"fecha": "2025-11-07"}) and not v({"fecha": "2025-12-02"}))

print(f"\n{'TODO OK' if not fallos else f'{fallos} FALLA(S)'}")
sys.exit(1 if fallos else 0)
