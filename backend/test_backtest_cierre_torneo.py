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

# ── segunda tanda: Apertura, quién no se juega nada, torneos internacionales ──

def liga(lg, tp, equipos, jornadas, inicio, gana_local=True, fx0=1):
    """Todos contra todos repetido: una fecha por semana, siempre gana el local (o empatan)."""
    out, ronda, fx = [], equipos[:], fx0
    for j in range(jornadas):
        dia = (inicio + timedelta(days=7 * j)).isoformat()
        for i in range(len(equipos) // 2):
            a, b = ronda[i], ronda[-1 - i]
            out.append({"id": fx, "fecha": dia + "T18:00:00Z", "ligaId": lg, "temporada": tp, "local": a, "visita": b,
                        "golesLocal": 1, "golesVisita": 0 if gana_local else 1})
            fx += 1
        ronda = [ronda[0]] + [ronda[-1]] + ronda[1:-1]
    return out


eq = list(range(1, 13))
nvl = {t: [{"fecha": "2000-01-01T00:00:00Z", "nivel": 8.0 - 0.5 * t}] for t in eq}

# Apertura y Clausura en la misma liga-temporada: 11 fechas cada una y una final de 2
ap = liga(281, 2024, eq, 22, date(2024, 2, 1))
ap += [{"id": 9001 + i, "fecha": f"2024-07-1{i}T18:00:00Z", "ligaId": 281, "temporada": 2024, "local": 1, "visita": 2,
        "golesLocal": 1, "golesVisita": 0} for i in range(2)]
fases = {"281-2024": [["Apertura", {str(t): 11 for t in eq}], ["Clausura", {str(t): 11 for t in eq}],
                      ["Final", {"1": 2, "2": 2}]]}
ca = ct.casos(ap, nvl, fases=fases)
de1 = sorted((c for c in ca if c["team"] == 1), key=lambda c: c["fecha"])
check("apertura: las últimas 4 fechas del Apertura y ninguna otra",
      [c["cierreApertura"] for c in de1] == [False] * 7 + [True] * 4 + [False] * 13, [c["cierreApertura"] for c in de1])
check("fase: también el cierre del Clausura; la final no es cierre",
      [c["cierreFase"] for c in de1] == [False] * 7 + [True] * 4 + [False] * 7 + [True] * 4 + [False] * 2)
check("apertura: una liga de una sola fase no se evalúa",
      all(c["cierreApertura"] is None for c in ct.casos(ap, nvl, fases={"281-2024": []})))
check("apertura: Europa no entra", all(c["cierreApertura"] is None for c in ct.casos(
    [{**f, "ligaId": 144} for f in ap], nvl, fases={"144-2024": fases["281-2024"]})))
check("apertura: la fase a medias de una temporada abierta no se evalúa",
      all(c["cierreFase"] is None for c in ct.casos(ap[:-2], nvl, {(281, 2024)}, fases={
          "281-2024": fases["281-2024"][:2]}) if c["fecha"] >= "2024-04-18"))
mal = {"281-2024": [["Apertura", {str(t): 10 for t in eq}], ["Clausura", {str(t): 11 for t in eq}]]}
check("apertura: si los partidos no calzan con las fases, sin fase",
      all(not c["cierreApertura"] for c in ct.casos(ap, nvl, fases=mal)))
upa = ct.casos([{**f, "ligaId": 268} for f in ap[:-2]], nvl, fases={})
check("apertura: la liga que ES el Apertura cuenta su cierre", sum(1 for c in upa if c["team"] == 1 and c["cierreApertura"]) == 4)

# quién no se juega nada: la tabla de ANTES del partido
pts = {1: 60, 2: 44, 3: 43, 4: 42, 5: 41, 6: 40, 7: 39, 8: 30, 9: 19, 10: 18, 11: 17, 12: 3}
jug = {t: 20 for t in pts}
tot = {t: 22 for t in pts}
check("nada: el campeón", ct._nada(pts, jug, tot, 1, 7) is True)
check("nada: el descendido", ct._nada(pts, jug, tot, 12, 7) is True)
check("nada: el del medio sin cupo y a salvo", ct._nada(pts, jug, tot, 8, 7) is True)
check("nada: el que pelea el cupo no", ct._nada(pts, jug, tot, 6, 7) is False)
check("nada: el que pelea el descenso no", ct._nada(pts, jug, tot, 10, 7) is False)
check("nada: con la temporada por delante, nadie", not any(ct._nada(pts, {t: 2 for t in pts}, tot, t, 7) for t in pts))
tu = liga(39, 2024, eq, 22, date(2024, 2, 1))
ct_u = ct.casos(tu, nvl, fases={"39-2024": []})
check("nada: en la tabla única se evalúa, y la primera fecha nunca marca",
      all(c["favNada"] is not None for c in ct_u) and not any(c["favNada"] for c in ct_u if c["jugados"] == 0))
check("nada: sin las fases no se evalúa", all(c["favNada"] is None for c in ct.casos(tu, nvl)))
check("nada: la liga con fases no se evalúa", all(c["favNada"] is None for c in ca))

# torneos internacionales: 4 días antes o después, entre los que juegan uno ese año
inter = [{"id": 1, "fecha": "2024-02-11T20:00:00Z", "ligaId": 2, "temporada": 2024, "local": 1, "visita": 999,
          "golesLocal": 1, "golesVisita": 0}]
ci = {c["fecha"]: c for c in ct.casos(tu, nvl, internacionales=inter) if c["team"] == 1}
A, T = ct.SENALES["favAntesInt"][0], ct.SENALES["favTrasInt"][0]
A4, T4 = ct.SENALES["favAntesInt4"][0], ct.SENALES["favTrasInt4"][0]
check("internacional: el de liga 3 días antes marca «antes»", A(ci["2024-02-08"]) and A4(ci["2024-02-08"]) and not T(ci["2024-02-08"]))
check("internacional: el de liga 4 días después marca «tras»", T(ci["2024-02-15"]) and T4(ci["2024-02-15"]) and not A(ci["2024-02-15"]))
check("internacional: a 10 días no marca ni con 7", A(ci["2024-02-01"]) is False and T(ci["2024-02-22"]) is False)
inter7 = [{**inter[0], "fecha": "2024-02-14T20:00:00Z"}]
c7 = {c["fecha"]: c for c in ct.casos(tu, nvl, internacionales=inter7) if c["team"] == 1}
check("internacional: a 6 días marca con 7 y no con 4", A(c7["2024-02-08"]) and A4(c7["2024-02-08"]) is False)
otro = [c for c in ct.casos(tu, nvl, internacionales=inter) if c["team"] == 2]
check("internacional: el que no juega torneos ese año no se evalúa", otro and all(A(c) is None for c in otro))
check("internacional: sin los partidos internacionales no se evalúa", all(A(c) is None for c in ct_u))
cc = {c["fecha"]: c for c in ct.casos(tu, nvl, copas=inter) if c["team"] == 1}
check("copa nacional: lo mismo con la copa", ct.SENALES["favAntesCopa"][0](cc["2024-02-08"])
      and ct.SENALES["favTrasCopa"][0](cc["2024-02-15"]) and ct.SENALES["favAntesInt"][0](cc["2024-02-08"]) is None)

# la temporada abierta con lo que falta jugar ya programado
jugado, falta = tu[:-12], tu[-12:]
pa = ct.casos(jugado, nvl, {(39, 2024)}, programados=falta)
u1 = sorted((c for c in pa if c["team"] == 1), key=lambda c: c["fecha"])
check("abierta con programados: cuenta lo que queda", [c["restan"] for c in u1][-3:] == [4, 3, 2], [c["restan"] for c in u1])
check("país: sale del id de la liga", pa[0]["pais"] == "Inglaterra")

# el arranque de cada fase y la fecha FIFA
check("arranque: las 4 primeras del Apertura y las 4 primeras del Clausura, cada una en su señal",
      [c["arranqueApertura"] for c in de1] == [True] * 4 + [False] * 20
      and [c["arranqueClausura"] for c in de1] == [False] * 11 + [True] * 4 + [False] * 9,
      ([c["arranqueApertura"] for c in de1], [c["arranqueClausura"] for c in de1]))
sel = [{"id": 1, "fecha": "2024-02-11T20:00:00Z", "ligaId": 32, "temporada": 2024, "local": 900, "visita": 901,
        "golesLocal": 1, "golesVisita": 0}]
ff = {c["fecha"]: c["fechaFifa"] for c in ct.casos(tu, nvl, selecciones=sel) if c["team"] == 1}
check("fecha FIFA: de 4 días antes a 1 después del partido de selecciones",
      ff["2024-02-08"] and not ff["2024-02-01"] and not ff["2024-02-15"], ff)
check("fecha FIFA: las selecciones de otra región no cuentan",
      not any(c["fechaFifa"] for c in ct.casos(tu, nvl, selecciones=[{**sel[0], "ligaId": 34}])))
check("fecha FIFA: el Mundial cuenta para todas", any(c["fechaFifa"] for c in ct.casos(tu, nvl, selecciones=[{**sel[0], "ligaId": 1}])))
check("fecha FIFA: sin los partidos de selecciones no se evalúa", all(c["fechaFifa"] is None for c in ct_u))
m = ct.SENALES["mercadoEuropa"][0]
check("mercado de Europa: enero y agosto sí, octubre no, y fuera de Europa no se evalúa",
      m({"region": "Europa", "fecha": "2024-01-20"}) and m({"region": "Europa", "fecha": "2024-08-15"})
      and m({"region": "Europa", "fecha": "2024-10-15"}) is False and m({"region": "Sudamérica", "fecha": "2024-01-20"}) is None)

# el favorito ocasional: solo con lo anterior
d1 = sorted((c for c in ct.casos(tu, nvl) if c["team"] == 1), key=lambda c: c["fecha"])
check("ocasional: sin 20 partidos previos no se evalúa; el que siempre fue favorito es habitual",
      all(c["vecesFav"] is None for c in d1[:20]) and all(c["vecesFav"] == 1.0 for c in d1[20:])
      and ct.SENALES["habitual60"][0](d1[-1]) and ct.SENALES["ocasional20"][0](d1[-1]) is False
      and ct.SENALES["ocasional20"][0](d1[0]) is None, [c["vecesFav"] for c in d1])
sube = {**nvl, 12: [{"fecha": "2000-01-01T00:00:00Z", "nivel": 2.0}, {"fecha": "2024-06-25T00:00:00Z", "nivel": 9.0}]}
d12 = [c for c in ct.casos(tu, sube) if c["team"] == 12 and c["fecha"] >= "2024-06-26"]
check("ocasional: el último de la tabla que de pronto es favorito queda marcado, con lo anterior",
      d12 and d12[0]["vecesFav"] is not None and d12[0]["vecesFav"] < 0.10 and ct.SENALES["ocasional20"][0](d12[0]),
      [c["vecesFav"] for c in d12])

print(f"\n{'TODO OK' if not fallos else f'{fallos} FALLA(S)'}")
sys.exit(1 if fallos else 0)
