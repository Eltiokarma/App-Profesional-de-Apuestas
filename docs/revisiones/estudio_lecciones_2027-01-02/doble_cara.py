"""Equipos que se portan distinto de local y de visita, sobre partidos viejos. Solo lee.

    python doble_cara.py HISTORIAS   (las de prueba_frenos_2027-01-02)
Cada lado llega con tres burbujas: total, la de la condición de hoy y la de la
otra condición. «Doble cara»: las de local y visita con signo contrario.
"""
import collections as C
import glob
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prueba_frenos_2027-01-02"))
import prueba  # noqa: E402

ESTADO = {}
base_previo = prueba.previo


def previo(h):
    out = base_previo(h)
    est = {"T": (0, 0), "Local": (0, 0), "Visita": (0, 0)}
    for f in sorted((f for f in h["filas"] if f["golesFavor"] is not None), key=lambda f: f["fecha"]):
        hoy, otra = ("Local", "Visita") if f["condicion"] == "Local" else ("Visita", "Local")
        out[f["fixtureId"]]["st"] = (est["T"], est[hoy], est[otra])
        for c, a in (("T", ""), (hoy, hoy)):
            v = f["k"]["positivo" + a] + f["k"]["negativo" + a]
            s = (v > 0) - (v < 0)
            est[c] = (s, est[c][1] + 1 if s and s == est[c][0] else int(s != 0))
    return out


prueba.previo = previo
GUARDA = {}
_dd = C.defaultdict


def correr(carpeta):
    for a in glob.glob(carpeta + "/*.json.gz"):
        t = int(Path(a).name.split(".")[0])
        for fx, x in previo(json.load(gzip.open(a))).items():
            GUARDA.setdefault(fx, {})[t] = x["st"]
    con, sin = prueba.viejos(carpeta)
    for c in con + sin:
        par = GUARDA[c["id"]]
        c["yo"] = par[c["eq"]]
        c["riv"] = next(v for k, v in par.items() if k != c["eq"])
    return con, sin


s = lambda b: b[0]  # noqa: E731
CASOS = {
    "total y condición de acuerdo, +": lambda y: s(y[0]) > 0 and s(y[1]) > 0,
    "total y condición de acuerdo, -": lambda y: s(y[0]) < 0 and s(y[1]) < 0,
    "total +, condición de hoy -": lambda y: s(y[0]) > 0 > s(y[1]),
    "total -, condición de hoy +": lambda y: s(y[0]) < 0 < s(y[1]),
    "doble cara, hoy su lado bueno": lambda y: s(y[1]) > 0 > s(y[2]),
    "doble cara, hoy su lado malo": lambda y: s(y[1]) < 0 < s(y[2]),
    "doble cara 2+ y 2+, lado bueno": lambda y: s(y[1]) > 0 > s(y[2]) and min(y[1][1], y[2][1]) >= 2,
    "doble cara 2+ y 2+, lado malo": lambda y: s(y[1]) < 0 < s(y[2]) and min(y[1][1], y[2][1]) >= 2,
}


def tabla(nombre, cs):
    fechas = sorted(c["fecha"] for c in cs)
    corte = fechas[len(cs) // 2]
    print(f"\n== {nombre}: {len(cs)} partidos, {fechas[0]} a {fechas[-1]}, pierde {100 * sum(c['per'] for c in cs) / len(cs):.1f} %")
    for q in ("yo", "riv"):
        print("  burbujas del", "elegido" if q == "yo" else "rival")
        for n, fn in CASOS.items():
            con, otros = [c for c in cs if fn(c[q])], [c for c in cs if not fn(c[q])]
            if cs[0]["esp"] is None:
                b = _dd(lambda: [0, 0])
                for c in otros:
                    b[(c["v"], c["local"])][0] += c["per"]
                    b[(c["v"], c["local"])][1] += 1
                con = [{**c, "esp": b[(c["v"], c["local"])][0] / b[(c["v"], c["local"])][1]}
                       for c in con if b[(c["v"], c["local"])][1] >= 10]
            k, p, e = len(con), sum(c["per"] for c in con), sum(c["esp"] for c in con)
            if k < 20:
                print(f"    {n:34} {k} casos")
                continue
            a, z = prueba.boot(con)
            m = [100 * sum(c["per"] - c["esp"] for c in h) / max(1, len(h))
                 for h in ([c for c in con if c["fecha"] < corte], [c for c in con if c["fecha"] >= corte])]
            print(f"    {n:34} {k:5} pierde {100 * p / k:4.1f} % esperado {100 * e / k:4.1f} % dif {100 * (p - e) / k:+.1f} "
                  f"[{a:+.1f}, {z:+.1f}] mitades {m[0]:+.1f} {m[1]:+.1f}")


if __name__ == "__main__":
    con, sin = correr(sys.argv[1])
    tabla("viejos con cuota", con)
    tabla("viejos sin cuota (contra parejos en nivel y sede)", sin)
