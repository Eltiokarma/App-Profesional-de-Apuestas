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

Lo que NO mide (dicho antes de correr): quién ya no se juega nada (campeón,
descendido, sin copa a la vista) —pide la tabla al día de cada partido en cada
formato de liga—; el cierre del Apertura donde Apertura y Clausura comparten
liga y temporada (Perú, Colombia, México: solo se ve el cierre del año;
Uruguay y Paraguay sí, van con ligas separadas); y la cuota, que no hay hacia
atrás. Una liga-temporada con partidos por jugarse no entra a las señales de
cierre (no se sabe cuánto le queda a cada uno). Lee, no escribe.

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
import urllib.request
from bisect import bisect_left
from collections import defaultdict
from datetime import date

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
}


def _bin(c: dict) -> tuple:
    return (min(int(c["ventaja"] / 0.1), 30), c["local"])


def _dias(a: str, b: str) -> int:
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


# ── lo que se sabía antes de cada partido ────────────────────────────────────

def casos(fixtures: list[dict], niveles: dict[int, list], abiertas: set | None = None, desde: str = "") -> list[dict]:
    """Un caso por partido con favorito por nivel. `fixtures`: {id, fecha, ligaId,
    temporada, local, visita, golesLocal, golesVisita}; `niveles[equipo]` =
    [{fecha, nivel}]; `abiertas` = {(liga, temporada)} con partidos por jugarse."""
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

    def cuenta(f: dict, t: int) -> tuple[int | None, int | None]:
        k = (f["ligaId"], f["temporada"], t)
        n, total = pos[(k, f["id"])]
        if (f["ligaId"], f["temporada"]) in abiertas or total < MIN_PARTIDOS_TEMPORADA:
            return None, None
        return n, total - n - 1

    out = []
    for f in fx:
        dia = str(f["fecha"])[:10]
        if dia < desde:
            continue
        nl, nv = previo(f["local"], dia), previo(f["visita"], dia)
        if nl is None or nv is None or abs(nl - nv) < FAVORITO_NIVEL:
            continue
        local = nl > nv
        fav, riv = (f["local"], f["visita"]) if local else (f["visita"], f["local"])
        gf, gc = (f["golesLocal"], f["golesVisita"]) if local else (f["golesVisita"], f["golesLocal"])
        jugados, restan = cuenta(f, fav)
        _, restan_rival = cuenta(f, riv)
        out.append({"fixtureId": f["id"], "team": fav, "rival": riv, "fecha": dia, "liga": f["ligaId"],
                    "temporada": f["temporada"], "region": REGION_DE[f["ligaId"]], "local": local,
                    "gana": gf > gc, "empata": gf == gc, "ventaja": abs(nl - nv),
                    "jugados": jugados, "restan": restan, "restanRival": restan_rival,
                    "paron": (f["id"], fav) in tras_paron})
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
    r = evaluar(casos(fixtures, niveles, abiertas, _desde(anos)))
    r.update({"partidos": len(fixtures), "abiertas": len(abiertas), "anos": anos})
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
