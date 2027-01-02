"""Cuenta las seis variables en los partidos nuevos. Solo lee. Ver PLAN.md.

    python cuenta.py                    baja lo nuevo y cuenta
    python cuenta.py --prueba CARPETA   cuenta sobre partes ya bajados ({id}.json)
                                        con resultados en CARPETA/fx.json
"""
import datetime as D
import json
import math
import os
import sys
import time
import urllib.request
from pathlib import Path

AQUI = Path(__file__).parent
DESDE, APARTE = "2026-12-30", 1550251
VARIABLES = ["defensa improvisada del rival", "muchas bajas del elegido",
             "contexto raro", "lectura contra el número",
             "burbuja en contra y cambiada", "techo y rival fuerte en casa"]
META = [160, 160, 160, 160, 160, 45]
NO_PIERDE_MAS = 3  # en la 4 se espera que NO pierda más; en el resto, que pierda más


def get(ruta):
    q = urllib.request.Request(os.environ["SAD_API_BASE"] + ruta, headers={
        "Authorization": "Bearer " + os.environ["SAD_TOKEN_COWORK"],
        "User-Agent": "curl/8"})
    for i in range(4):
        try:
            return json.load(urllib.request.urlopen(q, timeout=90))
        except Exception as e:  # noqa: BLE001 — se reintenta y, si no, se corta
            error = e
            time.sleep(5)
    raise SystemExit(f"no se pudo leer {ruta}: {error}")


def burbujas(p, e, r):
    """(iba en contra y el ensayo la cambió, techo del elegido y rival fuerte en casa)."""
    lectura = p.get("lecturaSad") or {}
    R, espina = lectura.get("reventonCalculado") or {}, lectura.get("espina") or {}
    E, V = R.get(e) or {}, R.get(r) or {}
    te, tr = ((x.get("espinaTarjeta") or {}).get("lectura") for x in (E, V))
    se, sr = ((espina.get(x) or {}).get("lectura") for x in (e, r))
    cambiada = (te in ("negativa", "cero") and se != te) or (tr == "positiva" and sr != tr)
    ex = E.get("extremo") or {}
    techo = (E.get("actual") or {}).get("signo") == "+" and bool(ex.get("activo") or ex.get("cerca"))
    casa = ((V.get("otrasFamilias") or {}).get("perfilDc") or {}) if r == "a" else {}
    fuerte = (casa.get("partidos") or 0) >= 30 and (casa.get("noPierde") or 0) >= 0.75
    return [cambiada, techo and fuerte]


def fila(p, goles):
    """Un partido contado, o el motivo por el que no entra."""
    q = p.get("pronostico") or {}
    pr, entrar = q.get("probabilidades") or {}, q.get("entrar")
    if not entrar or pr.get("local") is None:
        return "sin decisión o sin 1X2"
    e, r, rival = (("a", "b", "visita") if pr["local"] > pr["visita"]
                   else ("b", "a", "local"))
    cuota = (((p.get("vsMercado") or {}).get("seleccion") or {}).get(rival)
             or {}).get("mercado")
    if not cuota:
        return "sin cuota"
    clase = next((((b.get("calculado") or {}).get("bloqueRival") or {}).get("clase")
                  for b in (p.get("dtp") or {}).get("bloques") or []
                  if b["equipo"] == e), None)
    bajas = (p["equipos"][e].get("disponibilidad") or {}).get("ipNivel")
    motivos = entrar.get("motivos") or []
    gl, gv = goles
    return {"partido": " – ".join(p["equipos"][x]["nombre"] for x in "ab"),
            "decision": entrar["decision"], "esperado": cuota / 100,
            "perdio": (gv > gl) if e == "a" else (gl > gv),
            "vars": [clase == "improvisado", bajas == "rojo",
                     "CONTEXTO-RARO" in motivos,
                     "LECTURA-CONTRA-EL-NUMERO" in motivos, *burbujas(p, e, r)]}


def linea(nombre, filas):
    n, per = len(filas), sum(f["perdio"] for f in filas)
    esp = sum(f["esperado"] for f in filas)
    print(f"{nombre:32} {n:4} partidos  perdió {per:3}  esperado {esp:5.1f}")
    return n, per, esp, math.sqrt(sum(f["esperado"] * (1 - f["esperado"]) for f in filas))


def contar(filas):
    filas = sorted(filas, key=lambda f: (f["fecha"], f["id"]))
    linea("todos", filas)
    for i, nombre in enumerate(VARIABLES):
        con = [f for f in filas if f["vars"][i]]
        linea(nombre, con)
        if len(con) < META[i]:
            print(f"{'':32} faltan {META[i] - len(con)} para decidir")
            continue
        n, per, esp, sd = linea(f"  los primeros {META[i]}", con[:META[i]])
        if i != NO_PIERDE_MAS:
            cambia = (per - esp) / sd >= 2.24
        else:
            cambia = (per - esp - 0.10 * n) / sd <= -2.24
        print(f"{'':32} {'PROPONER el cambio' if cambia else 'dejar como está'}")


def bajar():
    vistos = set(json.loads((AQUI / "estudiados.json").read_text()))
    archivo = AQUI / "partidos.json"
    hechos = json.loads(archivo.read_text()) if archivo.exists() else {}
    cerrados, desde = {}, 0
    while True:  # las lecciones son la lista de los partes cerrados
        pag = get(f"/analisis/cowork/lecciones?cohorte=vigente&limite=2000&cuantas=500&desde={desde}").get("items", [])
        for x in pag:
            if x["fecha"] >= DESDE and x["fixtureId"] not in vistos:
                cerrados[x["fixtureId"]] = (x["fecha"][:10], bool(x.get("copa")))
        # vienen de la más nueva a la más vieja; se corta con una página entera vieja
        if not pag or all(x["fecha"] < DESDE for x in pag):
            break
        desde += 500
    faltan = [i for i in cerrados if str(i) not in hechos]
    goles, dia, hoy = {}, D.date.fromisoformat(min((cerrados[i][0] for i in faltan), default=DESDE)), D.date.today()
    while faltan and dia <= hoy:
        for f in get(f"/fixtures?fecha={dia}&limit=500") or []:
            if f["golesLocal"] is not None and f["estado"] == "finalizado":
                goles[f["id"]] = (f["golesLocal"], f["golesVisitante"])
        dia += D.timedelta(1)
    fuera = {}
    for i in faltan:
        x = fila(get(f"/analisis/cowork/{i}"), goles[i]) if i in goles else "sin resultado"
        if isinstance(x, str):
            fuera.setdefault(x, []).append(i)
            continue
        hechos[str(i)] = {"id": i, "fecha": cerrados[i][0], "copa": cerrados[i][1], **x}
    archivo.write_text(json.dumps(hechos, ensure_ascii=False, indent=0) + "\n")
    print(f"cerrados desde {DESDE} fuera del estudio: {len(cerrados)}; no entran: {fuera or 'ninguno'}")
    return list(hechos.values())


if __name__ == "__main__":
    if sys.argv[1:2] == ["--prueba"]:
        c = Path(sys.argv[2])
        fx = json.loads((c / "fx.json").read_text())
        F = []
        for i in json.loads((AQUI / "estudiados.json").read_text()):
            g = fx[str(i)]
            x = fila(json.loads((c / f"{i}.json").read_text()),
                     (g["golesLocal"], g["golesVisitante"]))
            if isinstance(x, dict):
                F.append(x | {"id": i, "fecha": ""})
        contar(F)
        raise SystemExit
    T = bajar()
    print("\n== Nuevos, sin copas")
    contar([f for f in T if not f["copa"] and f["id"] != APARTE])
    print("\n== Copas, aparte")
    contar([f for f in T if f["copa"]])
    print("\n== Fiorentina–Lazio, aparte:", [f for f in T if f["id"] == APARTE] or "sin cerrar")
