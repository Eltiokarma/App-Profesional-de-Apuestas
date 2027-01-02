"""Lo aprendido llega al ensayo (02/01/2027, usuario: «el ensayo debe apoyarse en
lo que aprende de los skills»): el historial de cada ficha en `GET …/fichas` y la
razón de la conclusión (`pronostico.razon`) con sus antecedentes.

    python -m backend.test_historial
"""
import os
import tempfile
from datetime import datetime, timedelta, timezone

os.environ["SAD_SIN_HILOS"] = "1"
os.environ["SAD_CACHE_HISTORIAL_S"] = "0"

fallos = 0
TRANSICION, GRID = "DTP-M2-viasGol-renglon3", "DTP-M1-sistema-del-grid"


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'✓' if cond else '✗ FALLA'} {nombre}" + (f" — {detalle}" if detalle and not cond else ""))


def main():
    tmp = tempfile.mkdtemp(prefix="sad_historial_")
    from backend.seed_demo import seed
    seed(tmp)
    os.environ["SAD_DATA_DIR"] = tmp
    import backend.db as dbmod
    dbmod.BASE_DIR = tmp
    from backend.analisis import db as efedb
    efedb.saddb.BASE_DIR = tmp
    from fastapi.testclient import TestClient
    import backend.app as appmod
    from backend.analisis import fichas, historial, lecciones
    from backend.test_cowork import _parte
    appmod.RATE_LIMIT = 0
    c = TestClient(appmod.app)
    A = "/api/v1/analisis/cowork"

    # ── la cuenta ──
    def l(fecha, rid, clase, cuenta=True):
        return {"fecha": fecha, "reglaId": rid, "clase": clase, "puedeMoverNumeros": cuenta}
    todos = [l("2026-12-20", TRANSICION, "regla_sostuvo"), l("2026-12-21", TRANSICION, "regla_fallo"),
             l("2026-12-22", TRANSICION, "mal_aplicada"), l("2026-12-22", TRANSICION, "insumo"),
             l("2026-12-21", TRANSICION, "regla_fallo", cuenta=False),     # copa o cuarentena
             {"fecha": "2026-12-21", "reglaId": "", "clase": "regla_fallo", "puedeMoverNumeros": True},
             {"fecha": "2026-12-21"}]                                       # las de reventones no traen los campos
    original = lecciones._nucleo
    razones_reales = historial._razones_estudio()
    historial._razones_estudio = lambda: []
    lecciones._nucleo = lambda limite, cohorte: {"todos": todos}
    estudio = historial._estudio()
    de_estudio = lambda rid: sum(estudio["porId"].get(rid, {}).values())  # noqa: E731
    h = historial.por_ficha("2026-12-30 20:00:00")
    check("cuenta por clase lo que puede mover números, y solo eso",
          {k: h[TRANSICION].get(k, 0) for k in historial.ORDEN} == {"sostuvo": 1, "fallo": 1, "malAplicada": 1, "otras": 1}
          and de_estudio(TRANSICION) == 0, h.get(TRANSICION))
    h = historial.por_ficha("2026-12-21T18:00:00Z")
    check("un partido no ve lecciones de su día ni de después", h[TRANSICION] == {"sostuvo": 1}, h.get(TRANSICION))
    check("el estudio del 09/12 suma a la ficha con que casó",
          sum(h.get(GRID, {}).values()) == de_estudio(GRID) > 0, h.get(GRID))
    check("y no se ve desde un partido de esos mismos días", historial.por_ficha("2026-12-05") == {},
          str(historial.por_ficha("2026-12-05"))[:200])
    check("sin fecha no hay historial: mejor nada que uno del futuro", historial.por_ficha("") == {})
    check("todo id del estudio es una ficha que existe",
          not [i for i in estudio["porId"] if not fichas.ficha(i)])
    from backend.analisis.leccion_id import CLASES
    check("y toda clase es de la lista", {k for x in estudio["porId"].values() for k in x} <= set(CLASES))

    # ── cómo le fue como RAZÓN, aparte de las lecciones ──
    historial._razones_estudio = lambda: [
        {"fixtureId": 1, "fecha": "2026-12-20", "fichas": [TRANSICION, GRID], "cumplida": "si"},
        {"fixtureId": 2, "fecha": "2026-12-20", "fichas": [TRANSICION], "cumplida": "no"},
        {"fixtureId": 3, "fecha": "2026-12-21", "fichas": [TRANSICION], "cumplida": "no"}]
    lecciones._nucleo = lambda limite, cohorte: {"todos": todos, "razones": [
        {"fixtureId": 2, "fecha": "2026-12-20", "fichas": [TRANSICION], "cumplida": "parcial"}]}
    h = historial.por_ficha("2026-12-21")
    check("cuenta aparte cuántas veces la razón se vio, sin contar dos veces un partido ni ver el futuro",
          h[TRANSICION] == {"sostuvo": 1, "comoRazon": {"parcial": 1, "si": 1}} and h[GRID]["comoRazon"] == {"si": 1},
          h.get(TRANSICION))
    historial._razones_estudio = lambda: []
    lecciones._nucleo = lambda limite, cohorte: {"todos": todos}
    check("los 30 del estudio citan fichas que existen y respuestas de la lista",
          len(razones_reales) == 30 and not [i for r in razones_reales for i in r["fichas"] if not fichas.ficha(i)]
          and {r["cumplida"] for r in razones_reales} <= set(historial.RAZON))
    base = {"fixtureId": 9, "fecha": "2026-12-20", "parte": {"pronostico": {"razon": {"fichas": [GRID]}}},
            "veredicto": {"acredita": True, "razon": {"cumplida": "si"}}}
    check("copa nacional, cuarentena y lo no ciego no entran; lo que nadie juzgó tampoco",
          [len(lecciones._razones([{**base, **x}])) for x in
           ({}, {"copa": "Copa del Rey"}, {"cuarentena": {"motivo": "x"}},
            {"veredicto": {"acredita": False, "razon": {"cumplida": "si"}}}, {"veredicto": {"acredita": True}})]
          == [1, 0, 0, 0, 0])

    # ── el inventario frío no frena las fichas (02/01/2027: 5 minutos tras el deploy) ──
    import time
    ttl, espera = historial.TTL_S, historial.ESPERA_S
    historial.TTL_S, historial.ESPERA_S = 1800, 0.2
    historial._CACHE.clear()

    def lento(limite, cohorte):
        time.sleep(1.5)
        return {"todos": todos}
    lecciones._nucleo = lento
    t = time.monotonic()
    historial.por_ficha("2026-12-21")
    frio = time.monotonic() - t
    historial._HILO.join(5)
    check("en frío contesta sin esperar, y al terminar el cálculo ya lo usa",
          frio < 1 and TRANSICION in historial.por_ficha("2026-12-21"), frio)
    historial.TTL_S, historial.ESPERA_S = ttl, espera
    historial._CACHE.clear()
    lecciones._nucleo = lambda limite, cohorte: {"todos": todos}

    # ── viaja con las fichas ──
    fx = dbmod.query_one("sad", "SELECT id FROM fixtures WHERE status_short='NS' ORDER BY id LIMIT 1")
    fid = fx["id"]
    import sqlite3

    def pitazo_en(minutos):
        p = datetime.now(timezone.utc) + timedelta(minutes=minutos)
        with sqlite3.connect(dbmod.db_path("sad")) as con:
            con.execute("UPDATE fixtures SET date=? WHERE id=?", (p.strftime("%Y-%m-%d %H:%M:%S"), fid))
    ayer = (datetime.now(timezone.utc) - timedelta(days=3)).strftime("%Y-%m-%d")
    for x in todos:
        x["fecha"] = ayer
    pitazo_en(600)
    f = c.get(f"{A}/{fid}/fichas?ids={TRANSICION},SAD-6G-razon").json()
    por_id = {x["id"]: x for s in f["skills"] for x in s["fichas"]}
    check("GET …/fichas trae el historial de la ficha", por_id[TRANSICION].get("historial", {}).get("fallo") == 1,
          por_id.get(TRANSICION))
    check("la que nadie juzgó no lo trae", "historial" not in por_id["SAD-6G-razon"])

    # ── la razón del parte ──
    cuerpo = _parte(fid)
    cuerpo["pronostico"] = {"probabilidades": {"local": 50, "empate": 30, "visita": 20},
                            "conclusion": {"valor": "local", "frase": "Gana A.", "porque": "B sin su 9"}}
    pide = lambda rec: [x for x in rec["faltan"] if x.get("bloque") == "pronostico.razon"]  # noqa: E731
    rec = c.post(A, json=cuerpo).json()
    check("con conclusión y sin razón, el recibo la pide", len(pide(rec)) == 1, rec["faltan"])
    cuerpo["pronostico"]["conclusion"]["valor"] = "noIr"
    check("con «no ir» no hay lado que sostener: no la pide", not pide(c.post(A, json=cuerpo).json()))
    cuerpo["pronostico"]["conclusion"]["valor"] = "local"
    cuerpo["pronostico"]["razon"] = {"fichas": [TRANSICION, "NO-EXISTE", "SAD-6G-no-ir", TRANSICION], "porque": "B sin contenedor",
                                     "historial": [{"id": TRANSICION, "sostuvo": 999}]}
    rec = c.post(A, json=cuerpo).json()
    check("una ficha que no existe, o que solo dice cómo se escribe la conclusión, se rechaza y se dice",
          [x["porque"].split("»")[0] for x in rec["rechazos"] if x["donde"] == "pronostico.razon.fichas"]
          == ["«NO-EXISTE", "«SAD-6G-no-ir"], rec["rechazos"])
    check("sin decir qué se vería, lo pide", pide(rec) and "qué se vería" in pide(rec)[0]["costara"], pide(rec))
    cuerpo["pronostico"]["razon"] = {"fichas": TRANSICION, "porque": "B sin contenedor",
                                     "seVeria": "el extremo recibe a la espalda del lateral antes del descanso",
                                     "historial": [{"id": TRANSICION, "sostuvo": 999}]}
    rec = c.post(A, json=cuerpo).json()
    check("completa, no pide nada", not pide(rec), pide(rec))
    raz = c.get(f"{A}/{fid}").json()["pronostico"]["razon"]
    check("el historial lo pone el backend, no lo que llegó",
          [(x["id"], x["sostuvo"], x["fallo"]) for x in raz["historial"]] == [(TRANSICION, 1, 1)], raz)
    eco = c.post(A, json=c.get(f"{A}/{fid}").json()).json()
    check("el GET re-depositado no pierde ni rechaza la razón",
          not [x for x in eco["rechazos"] if "razon" in x["donde"]] and not pide(eco), eco["rechazos"])
    cuerpo["pronostico"]["razon"]["fichas"] = [TRANSICION, GRID, "DTP-M2-viasGol-renglon1", "DTP-M2-viasGol-renglon2-origen"]
    c.post(A, json=cuerpo)
    check("la razón es una: tres fichas como mucho",
          len(c.get(f"{A}/{fid}").json()["pronostico"]["razon"]["fichas"]) == 3)

    def roto(*_):
        raise RuntimeError("inventario caído")
    lecciones._nucleo = roto
    r = c.get(f"{A}/{fid}/fichas?ids={TRANSICION}")
    check("sin inventario las fichas salen igual, sin historial",
          r.status_code == 200 and "historial" not in r.json()["skills"][0]["fichas"][0], r.text[:200])
    check("y el parte se deposita igual", c.post(A, json=cuerpo).status_code == 200)
    lecciones._nucleo = lambda limite, cohorte: {"todos": todos}
    pitazo_en(-30)
    antes = c.get(f"{A}/{fid}").json()["pronostico"]["razon"]
    guardada = lambda: c.get(f"{A}/{fid}").json()["pronostico"]["razon"]  # noqa: E731
    cuerpo["pronostico"]["razon"] = {"fichas": [GRID], "porque": "otra", "seVeria": "lo que ya pasó"}
    rec = c.post(A, json=cuerpo).json()
    check("después del pitazo la razón no cambia, y lo dice",
          guardada() == antes and any("ya empezó" in x["porque"] for x in rec["rechazos"]), rec["rechazos"])
    del cuerpo["pronostico"]["razon"]
    rec = c.post(A, json=cuerpo).json()
    check("ni se borra ni se pide", guardada() == antes and not pide(rec), guardada())

    # ── el veredicto dice si se cumplió ──
    with sqlite3.connect(dbmod.db_path("sad")) as con:
        con.execute("UPDATE fixtures SET status_short='FT', goals_home=2, goals_away=0 WHERE id=?", (fid,))
    V = f"{A}/{fid}/veredicto"
    ver = {"seleccion": "ciega", "modoEvaluacion": "PRE",
           "porLado": {"a": {"veredicto": "acierto", "queP": "x", "leccion": "y", "skill": "diagnostico-tactico"}}}
    sin_juzgar = lambda d: [x for x in d["avisos"] if x.get("codigo") == "RAZON-SIN-JUZGAR"]  # noqa: E731
    r = c.post(V, json=ver)
    check("sin decirlo, el veredicto entra y avisa", r.status_code == 200 and len(sin_juzgar(r.json())) == 1, r.text[:300])
    r = c.post(V, json={**ver, "razon": {"cumplida": "si"}}).json()
    check("sin la prueba no cuenta", r["razon"] is None and any(x["donde"] == "razon" for x in r["rechazos"]), r["rechazos"])
    r = c.post(V, json={**ver, "razon": {"cumplida": "no", "prueba": "los dos goles, de córner"}}).json()
    check("acertar la conclusión sin la razón se ve como tal",
          r["razon"]["conclusionAcerto"] is True and r["razon"]["lectura"] == "acertó por otra cosa" and not sin_juzgar(r),
          r["razon"])
    r = c.post(V, json=c.get(V).json()).json()
    check("el eco del GET la conserva y no rechaza nada",
          r["razon"]["cumplida"] == "no" and not [x for x in r["rechazos"] if "razon" in x["donde"]], r["rechazos"])
    check("y sin la clave también", c.post(V, json=ver).json()["razon"]["cumplida"] == "no")
    lecciones._nucleo = original
    lecciones._INV_CACHE.clear()
    check("la razón juzgada llega al historial por el camino real",
          [x["cumplida"] for x in lecciones._nucleo(2000, "")["razones"] if x["fixtureId"] == fid] == ["no"]
          or bool(lecciones._casos()[0].get("cuarentena")), lecciones._casos()[0].get("cuarentena"))
    lecciones._nucleo = original

    print("\n" + ("TODO OK" if not fallos else f"{fallos} FALLAS"))
    raise SystemExit(1 if fallos else 0)


if __name__ == "__main__":
    main()
