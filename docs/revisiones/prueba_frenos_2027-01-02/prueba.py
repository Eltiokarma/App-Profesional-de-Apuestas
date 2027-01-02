"""Prueba de los dos frenos sobre partidos viejos (ver PLAN.md). Solo lee.

    python prueba.py HISTORIAS PARTES FX
HISTORIAS: {equipo}.json.gz con filas de /constantes, niveles y cuota.
PARTES: {fixture}.json. FX: resultados por fixture.
"""
import collections as C
import glob
import gzip
import json
import random
import sys
from bisect import bisect_left
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))
from backend.analisis import burbuja  # noqa: E402
from backend.analisis.escala import es_copa_nacional  # noqa: E402
from backend.backtest_burbuja import padron  # noqa: E402
from backend.ingesta.extractor import LIGAS_INTERNACIONALES  # noqa: E402

INTER = set(LIGAS_INTERNACIONALES)
LIGAS = {i for i, n in padron().items() if not es_copa_nacional(i, n, INTER)} | INTER
VISTOS = set(json.loads((RAIZ / "docs/revisiones/seguimiento_cuatro_2027-01-02/estudiados.json").read_text()))
IDEA, CUOTA_DESDE = 1550251, "2026-08-01"
FRENOS = {
    "techo": lambda x: x["techo"],
    "casa historial 75": lambda x: x["hist"] is not None and x["hist"] >= .75,
    "casa temporada 75": lambda x: x["temp"] is not None and x["temp"] >= .75,
    "casa las dos 75": lambda x: None not in (x["hist"], x["temp"]) and min(x["hist"], x["temp"]) >= .75,
    "casa historial 60": lambda x: x["hist"] is not None and x["hist"] >= .60,
    "techo o casa (75)": lambda x: x["techo"] or (x["hist"] is not None and x["hist"] >= .75),
    "techo y casa (75)": lambda x: x["techo"] and x["hist"] is not None and x["hist"] >= .75,
}


def previo(h):
    """{fixture: lo que se sabía del equipo antes del partido, y el resultado}."""
    filas = sorted((f for f in h["filas"] if f["golesFavor"] is not None), key=lambda f: f["fecha"])
    for f in filas:
        f["fusion"] = {"k": f["k"]["positivo"] + f["k"]["negativo"]}
    nf = sorted((n["fecha"], n["nivel"]) for n in h["niveles"])
    fechas, out = [n[0] for n in nf], {}
    for i, f in enumerate(filas):
        casa = [g for g in filas[:i] if g["condicion"] == "Local"]
        temp = [g for g in casa if g["temporada"] == f["temporada"] and g["ligaId"] != 667]
        np = lambda s, m: sum(g["golesFavor"] >= g["golesContra"] for g in s) / len(s) if len(s) >= m else None  # noqa: E731
        techo = False
        if i >= 10:
            cerr, ep, n = burbuja.episodios(filas[:i], "total")
            if ep and ep["signo"] > 0:
                base = burbuja._historial(cerr)["positivo"]
                if base:
                    x = burbuja._extremo(ep["k"], ep["partidos"], base, n, "+",
                                         [r for r in cerr if r["signo"] == "+"], ep["amistosos"])
                    techo = bool(x["activo"] or x["cerca"])
        j = bisect_left(fechas, f["fecha"])
        out[f["fixtureId"]] = {"local": f["condicion"] == "Local", "nivel": nf[j - 1][1] if j else None,
                               "techo": techo, "hist": np(casa, 30), "temp": np(temp, 5), "fecha": f["fecha"][:10],
                               "liga": f["ligaId"], "gf": f["golesFavor"], "gc": f["golesContra"], "previos": i}
    return out


def viejos(carpeta):
    L, cuota = C.defaultdict(dict), {}
    for a in glob.glob(carpeta + "/*.json.gz"):
        t, h = int(Path(a).name.split(".")[0]), json.load(gzip.open(a))
        p = previo(h)
        for fx, x in p.items():
            L[fx][t] = x
            c = h["cuota"].get(str(fx))
            if c and all(c) and x["fecha"] >= CUOTA_DESDE:
                inv = [1 / y for y in c]
                cuota[(fx, t)] = [y / sum(inv) for y in inv]
    con, sin = [], []
    for fx, par in L.items():
        if len(par) != 2 or fx == IDEA or fx in VISTOS:
            continue
        (ta, a), (tb, b) = par.items()
        if a["local"] == b["local"] or a["liga"] not in LIGAS or min(a["previos"], b["previos"]) < 10:
            continue
        for t, e, r in ((ta, a, b), (tb, b, a)):
            base = {"id": fx, "eq": t, "fecha": e["fecha"], "liga": e["liga"], "local": e["local"], "techo": e["techo"],
                    "hist": r["hist"] if r["local"] else None, "temp": r["temp"] if r["local"] else None,
                    "per": e["gf"] < e["gc"], "gana": e["gf"] > e["gc"]}
            c = cuota.get((fx, t))
            if c and (c[0] > c[2] or (c[0] == c[2] and not e["local"])):
                con.append({**base, "esp": c[2], "p": c[0]})
            if (fx, t) not in cuota and None not in (e["nivel"], r["nivel"]) and e["nivel"] - r["nivel"] >= .5:
                sin.append({**base, "esp": None, "v": min(int((e["nivel"] - r["nivel"]) / .1), 30)})
    return con, sin


def partes(carpeta, fx):
    out = []
    for i in sorted(VISTOS):
        p = json.loads(Path(carpeta, f"{i}.json").read_text())
        q = p["pronostico"]
        pr = q["probabilidades"]
        e, r, rv = ("a", "b", "visita") if pr["local"] > pr["visita"] else ("b", "a", "local")
        R = (p.get("lecturaSad") or {}).get("reventonCalculado") or {}
        x = (R.get(e) or {})
        ex = x.get("extremo") or {}
        pf = (((R.get(r) or {}).get("otrasFamilias") or {}).get("perfilDc") or {}) if r == "a" else {}
        g = fx[str(i)]
        d = (g["golesLocal"] - g["golesVisitante"]) * (1 if e == "a" else -1)
        out.append({"id": i, "eq": p["partido"][f"equipo{e.upper()}Id"], "riv": p["partido"][f"equipo{r.upper()}Id"],
                    "fecha": p["partido"]["fecha"][:10], "liga": g["ligaId"], "local": e == "a", "per": d < 0, "gana": d > 0,
                    "techo": (x.get("actual") or {}).get("signo") == "+" and bool(ex.get("activo") or ex.get("cerca")),
                    "hist": pf.get("noPierde") if (pf.get("partidos") or 0) >= 30 else None, "temp": None,
                    "esp": p["vsMercado"]["seleccion"][rv]["mercado"] / 100, "dec": q["entrar"]["decision"]})
    return out


def boot(con):
    eq = C.defaultdict(lambda: [0., 0])
    for c in con:
        eq[c["eq"]][0] += c["per"] - c["esp"]
        eq[c["eq"]][1] += 1
    eq, rnd, bs = list(eq.values()), random.Random(7), []
    for _ in range(1000):
        m = [eq[rnd.randrange(len(eq))] for _ in eq]
        bs.append(100 * sum(x[0] for x in m) / sum(x[1] for x in m))
    bs.sort()
    return bs[25], bs[974]


def medir(nombre, cs, mitades=True):
    n, per = len(cs), sum(c["per"] for c in cs)
    print(f"\n== {nombre}: {n} partidos, pierde {per} ({100 * per / n:.1f} %), gana {sum(c['gana'] for c in cs)}"
          + (f", esperado {sum(c['esp'] for c in cs):.1f}" if cs[0].get("esp") is not None else "")
          + f"  {min(c['fecha'] for c in cs)} a {max(c['fecha'] for c in cs)}")
    fechas = sorted(c["fecha"] for c in cs)
    corte = fechas[n // 2]
    for f, fn in FRENOS.items():
        con, otros = [c for c in cs if fn(c)], [c for c in cs if not fn(c)]
        if not con:
            print(f"{f:20} sin casos")
            continue
        if cs[0].get("esp") is None:  # sin cuota: lo esperado, de los que no tienen el freno
            b = C.defaultdict(lambda: [0, 0])
            for c in otros:
                b[(c["v"], c["local"])][0] += c["per"]
                b[(c["v"], c["local"])][1] += 1
            con = [{**c, "esp": b[(c["v"], c["local"])][0] / b[(c["v"], c["local"])][1]}
                   for c in con if b[(c["v"], c["local"])][1] >= 10]
        k, p = len(con), sum(c["per"] for c in con)
        e = sum(c["esp"] for c in con)
        s = f"{f:20} frena {k:5} ({100 * k / n:2.0f} %): evita {p:4} fallos, quita {k - p:5} aciertos | pierde {100 * p / k:4.1f} % (sin freno {100 * sum(c['per'] for c in otros) / max(1, len(otros)):4.1f}) esperado {100 * e / k:4.1f} %"
        if k >= 30:
            a, z = boot(con)
            s += f" | dif {100 * (p - e) / k:+.1f} [{a:+.1f}, {z:+.1f}]"
        if mitades:
            s += " | mitades " + " ".join(f"{100 * (sum(c['per'] - c['esp'] for c in h)) / len(h):+.1f}" if h else "—"
                                          for h in ([c for c in con if c["fecha"] < corte], [c for c in con if c["fecha"] >= corte]))
        print(s + f" | al azar evitaría {k * per / n:.0f}")


if __name__ == "__main__":
    H, PA, FX = sys.argv[1:4]
    con, sin = viejos(H)
    PT = partes(PA, json.loads(Path(FX).read_text()))
    # la temporada del rival y el control de que el cálculo repite el de la app
    bien = tot = 0
    for c in PT:
        a, b = Path(H, f"{c['eq']}.json.gz"), Path(H, f"{c['riv']}.json.gz")
        if a.exists():
            x = previo(json.load(gzip.open(a))).get(c["id"])
            if x:
                tot += 1
                bien += x["techo"] == c["techo"]
        if b.exists() and not c["local"]:
            y = previo(json.load(gzip.open(b))).get(c["id"])
            if y:
                c["temp"] = y["temp"]
    print(f"control: el techo recalculado coincide con el sellado en {bien} de {tot}")
    medir("300 partes", PT)
    for d in ("entraria", "dudo", "noEntraria"):
        medir(f"300 partes, {d}", [c for c in PT if c["dec"] == d], False)
    medir("viejos con cuota", con)
    medir("viejos con cuota, elegido de visita", [c for c in con if not c["local"]])
    medir("viejos sin cuota", sin)
    medir("viejos sin cuota, elegido de visita", [c for c in sin if not c["local"]])
