"""La lección del veredicto cita su regla por id y dice su clase (DEUDA 51, etapa 3).

    python -m backend.test_leccion_id

Lo que se verifica (backend/analisis/leccion_id.py, skill veredicto-sad):
- un `reglaId` del skill de la lección se guarda; uno que no está va a
  `rechazos` con `comoSeArregla` y el veredicto entra igual (nunca 422);
- «nueva» va con su `reglaPropuesta`; sin ella se rechaza;
- una `clase` fuera de las siete se rechaza;
- con `fichasDisparadas`, un id válido que no disparó es aviso (`tipo: dato`);
- el agrupado por id del inventario cuenta por clase y da el denominador de
  VER-abre-revision (null y con motivo si ningún parte guardó la lista);
- «mal_aplicada» nunca propone cambiar el texto (`accion: campo|dato|recibo`).
"""
import os as _os_cache; _os_cache.environ.setdefault("SAD_CACHE_OBJETIVO_S", "0")  # los tests reescriben veredictos
_os_cache.environ.setdefault("SAD_CACHE_INVENTARIO_S", "0")
import os
import sys
import tempfile

fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'✓' if cond else '✗ FALLA'} {nombre}" + (f" — {detalle}" if detalle and not cond else ""))


def unidad() -> None:
    from backend.analisis import fichas, leccion_id as li
    tde = fichas.ids_de("teorema-del-echado")
    check("las siete clases de VER-clase, cada una con su ficha VER-C-*",
          len(li.CLASES) == 7 and all(fichas.ficha(f) for f in li.FICHA_DE_CLASE.values()),
          [f for f in li.FICHA_DE_CLASE.values() if not fichas.ficha(f)])
    check("la clase se normaliza («VER-C-regla-fallo», «mal aplicada»)",
          li.normalizar_clase("VER-C-regla-fallo") == "regla_fallo"
          and li.normalizar_clase("Mal aplicada") == "mal_aplicada")
    # fichasDisparadas: la forma la decide otro tramo; se aceptan varias
    formas = [{"fichasDisparadas": [tde[0], "NO-EXISTE"]},
              {"fichasDisparadas": [{"id": tde[0], "skill": "teorema-del-echado"}]},
              {"fichasDisparadas": {"teorema-del-echado": [tde[0]]}},
              {"fichasDisparadas": {tde[0]: {"por": "alerta"}}}]
    check("fichasDisparadas se lee en lista, lista de objetos, por skill o por id",
          all(li.disparadas(f) == {tde[0]} for f in formas), [li.disparadas(f) for f in formas])
    check("sin fichasDisparadas: None (no un conjunto vacío)",
          li.disparadas({}) is None and li.disparadas({"fichasDisparadas": None}) is None)
    out, rech, av = {}, [], []
    li.validar({"skill": "teorema-del-echado", "reglaId": tde[1], "clase": "regla_sostuvo"},
               out, rech, av, "x", {tde[0]})
    check("un id válido que no disparó es aviso de dato, no rechazo",
          out.get("reglaId") == tde[1] and not rech and av and av[0]["tipo"] == "dato", (out, rech, av))
    out, rech = {}, []
    li.validar({"skill": "teorema-del-echado", "reglaId": fichas.ids_de("efe-clasificador")[5]},
               out, rech, [], "x", None)
    check("un id de OTRO skill se rechaza y nombra ese skill (VER-C-otro-skill)",
          "reglaId" not in out and rech and "efe-clasificador" in rech[0]["porque"], rech)
    out, rech = {}, []
    li.validar({"skill": "teorema-del-echado", "reglaId": tde[2].lower()}, out, rech, [], "x", None)
    check("un id con otra caja se rechaza y sugiere el exacto",
          "reglaId" not in out and rech and tde[2] in rech[0]["comoSeArregla"], rech)
    out, rech = {}, []
    li.validar({"skill": "teorema-del-echado", "reglaPropuesta": "algo"}, out, rech, [], "x", None)
    check("reglaPropuesta sin «nueva» se rechaza", not out and rech, rech)
    check("un veredicto viejo con el id exacto en reglaTocada cuenta como ese id",
          li.regla_id_de({"reglaTocada": tde[3]}, "teorema-del-echado") == tde[3]
          and li.regla_id_de({"reglaTocada": "disciplina 16"}, "teorema-del-echado") == "")

    # 1584 (16/12/2026, Girona–Alavés y otros): las fichas del CIERRE (disparan por
    # un hecho del partido o se escriben en el cierre/veredicto) no pueden estar en
    # el sello de antes del pitazo; el veredicto las suma a la lista y no avisa.
    from backend.analisis import disparo
    cierre = {"TDE-D61-via-del-gol", "TDE-TIP-NUM", "TDE-D61-salidas-rama", "DTP-M5-rehacer-tardio"}
    check("1584: las fichas de los casos son del cierre",
          all(disparo.es_de_cierre(fichas.ficha(i) or {}) for i in cierre),
          [i for i in cierre if not disparo.es_de_cierre(fichas.ficha(i) or {})])
    check("1584: una ficha de antes del pitazo no es del cierre (sigue saliendo del sello)",
          not disparo.es_de_cierre(fichas.ficha("TDE-D23-prorroga") or {}), fichas.ficha("TDE-D23-prorroga"))
    _real = disparo.de_cierre_que_disparan
    disparo.de_cierre_que_disparan = lambda fid: {"TDE-D61-via-del-gol"}
    try:
        lista = li.disparadas_del_parte(1, {"fichasDisparadas": {"teorema-del-echado": [tde[0]]}})
        out, rech, av = {}, [], []
        li.validar({"skill": "teorema-del-echado", "reglaId": "TDE-D61-via-del-gol", "clase": "regla_sostuvo"},
                   out, rech, av, "x", lista)
        sin = li.disparadas_del_parte(1, {"fichasDisparadas": None, "fixtureId": -1})
    finally:
        disparo.de_cierre_que_disparan = _real
    check("1584: la ficha del cierre que dispara con el partido jugado entra sin LECCION-ID-NO-DISPARO",
          lista == {tde[0], "TDE-D61-via-del-gol"} and out.get("reglaId") == "TDE-D61-via-del-gol" and not av,
          (lista, av))
    check("1584: sin sello sigue None (se valida contra el skill entero)", sin is None, sin)


def main() -> int:
    unidad()

    tmp = tempfile.mkdtemp(prefix="sad_leccion_id_")
    from backend.seed_demo import seed
    seed(tmp)
    os.environ["SAD_DATA_DIR"] = tmp
    import backend.db as dbmod
    dbmod.BASE_DIR = tmp
    from backend.analisis import db as efedb
    efedb.saddb.BASE_DIR = tmp

    from fastapi.testclient import TestClient
    import backend.app as appmod
    from backend.app import app
    from backend.analisis import fichas, leccion_id as li
    from backend.test_cowork import _parte

    appmod.RATE_LIMIT = 0
    c = TestClient(app)
    A = "/api/v1"
    tde = fichas.ids_de("teorema-del-echado")
    dtp = fichas.ids_de("diagnostico-tactico")
    fx = [r["id"] for r in dbmod.query("sad", "SELECT id FROM fixtures ORDER BY date LIMIT 3")]

    # lista de disparo controlada: el GET del parte de hoy puede o no traerla
    real = li.disparadas_del_parte
    lista: dict[int, set | None] = {fx[0]: None, fx[1]: {tde[0], dtp[0]}, fx[2]: {tde[0]}}
    li.disparadas_del_parte = lambda fixture_id, parte: lista.get(fixture_id)
    try:
        for f in fx:
            r = c.post(f"{A}/analisis/cowork", json=_parte(f))
            check(f"el parte {f} entra", r.status_code == 200, r.text[:200])

        # 1) id válido, sin lista de disparo
        r = c.post(f"{A}/analisis/cowork/{fx[0]}/veredicto", json={
            "seleccion": "ciega", "modoEvaluacion": "COND",
            "porLado": {"a": {"veredicto": "fallo", "skill": "teorema-del-echado", "leccion": "se echó",
                              "reglaTocada": "texto viejo", "reglaId": tde[0], "clase": "regla_fallo"}}})
        v = r.json()
        la = v["porLado"]["a"]
        check("id válido: se guarda con su clase y el texto viejo sigue",
              r.status_code == 200 and la.get("reglaId") == tde[0] and la.get("clase") == "regla_fallo"
              and la.get("reglaTocada") == "texto viejo" and not v["rechazos"], (la, v.get("rechazos")))
        check("sin fichasDisparadas no hay aviso y se guarda null",
              not v.get("avisos") and v.get("fichasDisparadas") is None, (v.get("avisos"), v.get("fichasDisparadas")))

        # 2) id inválido + clase inválida + «nueva» en otrasLecciones
        r = c.post(f"{A}/analisis/cowork/{fx[1]}/veredicto", json={
            "seleccion": "ciega", "modoEvaluacion": "COND",
            "porLado": {"a": {"veredicto": "fallo", "skill": "teorema-del-echado", "leccion": "se partió",
                              "reglaId": "TDE-NO-EXISTE", "clase": "culpa_del_arbitro",
                              "otrasLecciones": [
                                  {"skill": "diagnostico-tactico", "leccion": "faltaba una vía",
                                   "reglaId": "nueva", "reglaPropuesta": "la vía de pelota parada se escribe",
                                   "clase": "regla_fallo"},
                                  {"skill": "diagnostico-tactico", "leccion": "nueva sin texto",
                                   "reglaId": "nueva"},
                                  {"skill": "diagnostico-tactico", "leccion": "id válido que no disparó",
                                   "reglaId": dtp[1], "clase": "mal_aplicada"}]},
                        "b": {"veredicto": "acierto", "skill": "diagnostico-tactico", "leccion": "el M2 se dio",
                              "reglaId": dtp[0], "clase": "mal_aplicada"}}})
        v = r.json()
        donde = {x["donde"]: x for x in v.get("rechazos", [])}
        check("id inválido: el veredicto entra igual (200), sin reglaId",
              r.status_code == 200 and "reglaId" not in v["porLado"]["a"], r.text[:300])
        check("id inválido va a rechazos con comoSeArregla que dice dónde está la lista",
              "porLado.a.reglaId" in donde and "reglas.yaml" in donde["porLado.a.reglaId"].get("comoSeArregla", ""),
              donde.get("porLado.a.reglaId"))
        check("clase inválida va a rechazos con las siete",
              "porLado.a.clase" in donde and "regla_sostuvo" in donde["porLado.a.clase"]["esperado"]
              and "clase" not in v["porLado"]["a"], donde.get("porLado.a.clase"))
        otras = v["porLado"]["a"].get("otrasLecciones") or []
        check("«nueva» con su propuesta se guarda",
              otras and otras[0].get("reglaId") == "nueva"
              and otras[0].get("reglaPropuesta") == "la vía de pelota parada se escribe", otras[:1])
        check("«nueva» sin propuesta se rechaza (la lección queda, sin id)",
              "porLado.a.otrasLecciones[1].reglaPropuesta" in donde and len(otras) == 3
              and "reglaId" not in otras[1], list(donde))
        avisos = v.get("avisos") or []
        check("un id válido que no disparó en el parte es aviso tipo dato, no rechazo",
              any(a.get("reglaId") == dtp[1] and a["tipo"] == "dato" for a in avisos)
              and otras[2].get("reglaId") == dtp[1]
              and "porLado.a.otrasLecciones[2].reglaId" not in donde, (avisos, list(donde)))
        check("el veredicto guarda las fichas que dispararon",
              sorted(v.get("fichasDisparadas") or []) == sorted([tde[0], dtp[0]]), v.get("fichasDisparadas"))
        rv = c.post(f"{A}/analisis/cowork/{fx[1]}/veredicto",
                    json={k: x for k, x in v.items() if k != "rechazos"}).json()
        check("re-depositar el eco no rechaza avisos ni fichasDisparadas",
              not any(x["donde"] == "(veredicto)" for x in rv.get("rechazos", [])), rv.get("rechazos"))

        # 3) un tercer caso donde tde[0] disparó, con regla_sostuvo
        c.post(f"{A}/analisis/cowork/{fx[2]}/veredicto", json={
            "seleccion": "ciega", "modoEvaluacion": "COND",
            "porLado": {"a": {"veredicto": "acierto", "skill": "teorema-del-echado", "leccion": "aguantó",
                              "reglaId": tde[0], "clase": "regla_sostuvo"}}})

        inv = c.get(f"{A}/analisis/cowork/lecciones", params={"cohorte": ""}).json()
        pr = inv.get("porReglaId") or {}
        g = {x["reglaId"]: x for x in pr.get("grupos", [])}
        check("el inventario trae porReglaId con las siete clases", pr.get("clases") == list(li.CLASES), pr.keys())
        g0 = g.get(tde[0]) or {}
        check("agrupado por id: cuenta por clase", g0.get("lecciones") == 2
              and g0["porClase"]["regla_fallo"] == 1 and g0["porClase"]["regla_sostuvo"] == 1, g0)
        check("denominador = partes cerrados donde disparó (2 de los 2 con lista)",
              g0.get("disparo", {}).get("cerradosDondeDisparo") == 2
              and pr.get("casosConDisparo") == 2 and g0["disparo"]["porque"], g0.get("disparo"))
        check("COND no acredita: el denominador de la revisión (ciega+PRE) es 0 y no la abre",
              g0["disparo"]["denominador"] == 0 and g0["reglaFallo"]["abreRevision"] == "no", g0.get("reglaFallo"))
        gm = g.get(dtp[0]) or {}
        check("mal_aplicada: accion campo|dato|recibo y nunca cambia el texto",
              gm.get("malAplicada", {}).get("accion") == "campo|dato|recibo"
              and gm["malAplicada"]["cambiaTexto"] is False and gm["malAplicada"]["lecciones"] == 1, gm)
        gn = g.get("nueva") or {}
        check("«nueva» agrupa sus propuestas y no tiene denominador",
              gn.get("propuestas") and gn["disparo"]["denominador"] is None, gn)
        check("las lecciones sin id se cuentan aparte", pr.get("sinReglaId", 0) >= 1, pr.get("sinReglaId"))
        it = next((i for i in inv["items"] if i["clave"] == f"{fx[0]}:a"), {})
        check("el item del inventario trae reglaId y clase", it.get("reglaId") == tde[0]
              and it.get("clase") == "regla_fallo", it)

        # sin ninguna lista guardada: denominador null, y se dice por qué
        d = li.por_regla_id([{"reglaId": tde[0], "clase": "regla_fallo", "skill": "teorema-del-echado",
                              "clave": "1:a", "fixtureId": 1, "puedeMoverNumeros": True}],
                            li.disparos_de_casos([{"veredicto": {"acredita": True}, "parte": {}, "fixtureId": 1}]))
        g1 = d["grupos"][0]
        check("sin fichasDisparadas en ningún parte: denominador null con motivo",
              g1["disparo"]["denominador"] is None and "fichasDisparadas" in g1["disparo"]["porque"]
              and g1["reglaFallo"]["medibles"] is None, g1)
        # y con lista en ciega+PRE: medible
        d = li.por_regla_id([{"reglaId": tde[0], "clase": "regla_fallo", "skill": "teorema-del-echado",
                              "clave": "1:a", "fixtureId": 1, "puedeMoverNumeros": True}],
                            li.disparos_de_casos([
                                {"veredicto": {"acredita": True, "fichasDisparadas": [tde[0]]}, "parte": {}, "fixtureId": 1},
                                {"veredicto": {"acredita": True, "fichasDisparadas": [tde[0]]}, "parte": {}, "fixtureId": 2},
                                {"veredicto": {"acredita": True, "fichasDisparadas": []}, "parte": {}, "fixtureId": 3}]))
        g1 = d["grupos"][0]
        check("con lista en ciega+PRE: 1 regla_fallo sobre 2 partidos donde disparó",
              g1["disparo"]["denominador"] == 2 and g1["reglaFallo"]["medibles"] == 1
              and g1["reglaFallo"]["abreRevision"] == "medible", g1)
    finally:
        li.disparadas_del_parte = real

    print(f"\n{'OK' if not fallos else f'{fallos} FALLA(S)'}")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
