"""El motor de fichas (DEUDA 51, etapa 3): qué fichas disparan y el recibo por id.

    python -m backend.test_disparo

Casos sintéticos sobre la DB demo: `siempre`, alerta, campo (las tres
convenciones de ruta), condición True / False / None, falla hacia abierto, el
sello con el parte y un aviso del recibo con sus `fichas`.
"""
import os
import sys
import tempfile

fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'OK ' if cond else 'FALLA'} {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))


def main():
    tmp = tempfile.mkdtemp(prefix="sad_disparo_")
    from backend.seed_demo import seed
    seed(tmp)
    os.environ["SAD_DATA_DIR"] = tmp
    import backend.db as dbmod
    dbmod.BASE_DIR = tmp
    from backend.analisis import db as efedb
    efedb.saddb.BASE_DIR = tmp

    from backend.analisis import disparo, fichas
    from backend.analisis import parte as cowork
    from backend.test_cowork import _parte

    fx = dbmod.query_one("sad", "SELECT id FROM fixtures WHERE status_short='NS' ORDER BY date DESC LIMIT 1")["id"]  # por jugarse
    ctx = disparo.Contexto(fx, None)

    # ── siempre ──────────────────────────────────────────────────────────────
    check("siempre: vale sin mirar nada", disparo._motivos({"disparo": "siempre"}, ctx, set(), False, set()) == ["siempre"])

    # ── alerta ───────────────────────────────────────────────────────────────
    f_al = {"id": "X-al", "disparo": "dato", "dispara": {"alerta": ["T.54"]}}
    check("alerta presente: dispara y dice cuál",
          disparo._motivos(f_al, ctx, {"T.54"}, True, set()) == ["alerta T.54"])
    check("alerta ausente con parte: no dispara", disparo._motivos(f_al, ctx, set(), True, set()) == [])
    check("alerta del parte sin parte: sin dato, falla hacia abierto",
          "falla hacia abierto" in " ".join(disparo._motivos(f_al, ctx, set(), False, set())))
    f_k = {"id": "X-k", "disparo": "dato", "dispara": {"alerta": ["K-EXTREMO"]}}
    check("K-EXTREMO se calcula sin parte: su ausencia es un no",
          disparo._motivos(f_k, ctx, set(), False, set()) == [])

    # ── campo: las tres convenciones de ruta ─────────────────────────────────
    p = {"tde": {"bloques": [{"reasignacion": {"siMarcaPrimero": {"nota": "administra"}}}, {"reasignacion": {}}]},
         "dtp": {"bloques": [{"cierre": {}}, {"cierre": {"casoBloque": "B3"}}]},
         "equipos": {"a": {"fuera": []}, "b": {"fuera": [{"nombre": "X"}]}}}
    check("campo TDE sin marca de lista (tde.bloques.reasignacion.siMarcaPrimero)",
          disparo.campo_lleno(p, "tde.bloques.reasignacion.siMarcaPrimero"))
    check("campo DTP con [] (dtp.bloques[].cierre.casoBloque)", disparo.campo_lleno(p, "dtp.bloques[].cierre.casoBloque"))
    check("campo con {lado}: vale si está en cualquiera de los dos", disparo.campo_lleno(p, "equipos.{lado}.fuera"))
    check("campo con lado explícito vacío no cuenta", not disparo.campo_lleno(p, "equipos.a.fuera"))
    check("campo inexistente no cuenta", not disparo.campo_lleno(p, "tde.bloques.reasignacion.siExpulsion"))
    f_ca = {"id": "X-ca", "disparo": "parte", "dispara": {"campo": ["equipos.{lado}.fuera"]}}
    check("ficha por campo lleno: dispara", disparo._motivos(f_ca, disparo.Contexto(fx, p), set(), True, set())
          == ["campo equipos.{lado}.fuera"])
    check("ficha por campo vacío: no dispara",
          disparo._motivos({**f_ca, "dispara": {"campo": ["equipos.a.fuera"]}}, disparo.Contexto(fx, p),
                           set(), True, set()) == [])

    # ── condición True, False, None ──────────────────────────────────────────
    disparo.CONDICIONES.update({"_si": lambda c: True, "_no": lambda c: False, "_nada": lambda c: None,
                                "_rota": lambda c: 1 / 0})
    try:
        cx = disparo.Contexto(fx, None)
        f_c = lambda *n: {"id": "X-c", "disparo": "dato", "dispara": {"condicion": list(n)}}  # noqa: E731
        check("condición True: dispara", disparo._motivos(f_c("_si"), cx, set(), False, set()) == ["condición _si"])
        check("condición False: no dispara", disparo._motivos(f_c("_no"), cx, set(), False, set()) == [])
        check("condición None: falla hacia abierto",
              "falla hacia abierto" in " ".join(disparo._motivos(f_c("_nada"), cx, set(), False, set())))
        check("condición que revienta es None (falla hacia abierto), no tumba",
              "falla hacia abierto" in " ".join(disparo._motivos(f_c("_rota"), cx, set(), False, set())))
        check("False y None juntas: dispara (a medio saber se manda)",
              "falla hacia abierto" in " ".join(disparo._motivos(f_c("_no", "_nada"), cx, set(), False, set())))
        check("solo False: no dispara", disparo._motivos(f_c("_no"), cx, set(), False, set()) == [])
        usadas = set()
        m = disparo._motivos(f_c("_inventada"), cx, set(), False, usadas)
        check("condición no implementada: None, falla hacia abierto y queda anotada",
              "no implementada" in " ".join(m) and "_inventada" in usadas, m)
    finally:
        for k in ("_si", "_no", "_nada", "_rota"):
            disparo.CONDICIONES.pop(k, None)

    # ── fail-open ────────────────────────────────────────────────────────────
    check("dato sin `dispara`: vale (falla hacia abierto)",
          "falla hacia abierto" in " ".join(disparo._motivos({"disparo": "dato"}, ctx, set(), False, set())))
    check("parte sin `dispara`: vale", bool(disparo._motivos({"disparo": "parte"}, ctx, set(), True, set())))

    # ── el catálogo de condiciones sobre la demo ─────────────────────────────
    conds = disparo.condiciones(fx)
    check("condiciones: el catálogo semilla entero, cada una True/False/None",
          set(conds) == set(disparo.CONDICIONES) and all(v in (True, False, None) for v in conds.values()), conds)
    semilla = {"copa_nacional", "amistoso", "liga_peru", "eliminatoria", "partido_de_vuelta", "rival_internacional",
               "sin_once", "con_once", "arquero_nuevo", "sin_carriles", "fecha_1", "cambio_dt_reciente",
               "dt_interino", "ascendido", "expulsion_reciente", "calendario_exigente", "sin_motor", "con_cuota",
               "sin_cuota", "favorito_claro", "margen_mu_bajo", "riesgo_reventon_alto", "k_extremo", "racha_larga"}
    check("condiciones: están las 24 de la semilla", semilla <= set(disparo.CONDICIONES), semilla - set(disparo.CONDICIONES))
    check("condiciones: LaLiga no es copa nacional, ni amistoso, ni Perú",
          conds["copa_nacional"] is False and conds["amistoso"] is False and conds["liga_peru"] is False, conds)
    check("condiciones: sin_once y con_once son complementarias", conds["sin_once"] is (not conds["con_once"]))
    check("condiciones: dt_interino sin parte es sin dato", conds["dt_interino"] is None)
    check("condiciones: la regla de racha que lee racha_larga sigue en burbuja.py",
          "en la mediana de racha" in open(os.path.join(os.path.dirname(__file__), "analisis", "burbuja.py"),
                                           encoding="utf-8").read())

    # ── el disparo real, antes del parte ─────────────────────────────────────
    d = disparo.disparadas(fx)
    check("antes del parte: conParte false y fichas por skill", d["conParte"] is False
          and set(d["skills"]) == set(fichas.skills()) and all(d["skills"].values()))
    siempre = [f["id"] for f in fichas._datos()["skills"]["veredicto-sad"]["fichas"] if f.get("disparo") == "siempre"]
    check("toda ficha `siempre` dispara, con su porQue",
          all(i in d["skills"]["veredicto-sad"] and d["porQue"][i] == ["siempre"] for i in siempre))

    # ── el recibo por id ─────────────────────────────────────────────────────
    recibo = {"faltan": [{"bloque": "tde.ie (lado a)", "costara": "…"},
                         {"bloque": "equipos.a", "codigo": "DT-VS-BANCO"}],
              "rechazos": [{"donde": "tde.bloques[0].reasignacion.siMarcaPrimero.tipologia", "porque": "…"}],
              "alertasAlLeer": [{"codigo": "HERENCIA-DTP"}, {"codigo": "NO-EXISTE-ESTE"}],
              "alertas": 2}
    disparo.anotar_recibo(recibo)
    mapa = disparo.mapa_codigos()
    check("recibo: un aviso con código lleva las fichas que lo nombran (DT-VS-BANCO → EFE-A-banco-que-dirige)",
          "EFE-A-banco-que-dirige" in recibo["faltan"][1]["fichas"], recibo["faltan"][1])
    check("recibo: un faltan sin código se busca por su bloque (faltan:tde.ie)",
          recibo["faltan"][0]["fichas"] and recibo["faltan"][0]["fichas"] == list(mapa["faltan:tde.ie"]), recibo["faltan"][0])
    check("recibo: un rechazo se busca por su campo (rechazo_tipologia)",
          recibo["rechazos"][0]["fichas"] == list(mapa["rechazo_tipologia"]) and recibo["rechazos"][0]["fichas"])
    check("recibo: una alerta calculada lleva sus fichas", bool(recibo["alertasAlLeer"][0]["fichas"]))
    check("recibo: un código que nadie nombra lleva una lista vacía", recibo["alertasAlLeer"][1]["fichas"] == [])
    check("recibo: un número suelto no es un código", "0.30" not in mapa)

    # ── el sello, de punta a punta ───────────────────────────────────────────
    payload = _parte(fx)
    payload["fichasDisparadas"] = {"sad-analysis": ["INVENTADA"]}   # el analista no la escribe
    rec = cowork.guardar(payload)
    check("POST: fichasDisparadas que llega en el cuerpo se ignora sin rechazo",
          not any("fichasDisparadas" in (r.get("donde") or "") for r in rec["rechazos"]), rec["rechazos"])
    avisos = [x for k in ("faltan", "rechazos", "alertasAlLeer") for x in rec.get(k) or []]
    check("POST: cada aviso del recibo lleva `fichas`", avisos and all(isinstance(x.get("fichas"), list) for x in avisos),
          [x for x in avisos if "fichas" not in x][:2])
    g = cowork.dto(fx)
    fd = g.get("fichasDisparadas") or {}
    check("GET: devuelve las fichas selladas por skill", set(fd) == set(fichas.skills()) and g.get("fichasDisparadasEn"))
    check("GET: lo inventado en el POST no entró", "INVENTADA" not in (fd.get("sad-analysis") or []))
    check("GET: la ficha que dispara por la alerta declarada T.54 se sella (si alguna la nombra)",
          all(i in sum(fd.values(), []) for i in [f["id"] for f in fichas.catalogo().values()
                                                    if "T.54" in ((f.get("dispara") or {}).get("alerta") or [])]))
    d2 = disparo.disparadas(fx)
    check("con parte: conParte true", d2["conParte"] is True)
    antes = g["fichasDisparadas"]
    check("un depósito después del pitazo no pisa el sello de antes",
          disparo.sellar(payload | {"fixtureId": fx}, {}, antes_del_pitazo=False) is None
          and cowork.dto(fx)["fichasDisparadas"] == antes)

    # ── el once que entra antes del pitazo re-sella (1626) ───────────────────
    # Anderlecht–St. Truiden (1558716): sellado al depositar sin once; el once
    # entró 10 h después y antes del pitazo, la F3 salió con él y ninguna
    # EFE-F3-* llegó al sello.
    # Con la demo la F3 ya viene en el parte; la prueba usa una alerta que el
    # sello del depósito NO tiene (la clase es la misma: lo que el once trae).
    sello0 = set(sum(cowork.dto(fx)["fichasDisparadas"].values(), []))
    por_codigo: dict = {}
    for f in fichas.catalogo().values():
        dd = f.get("dispara") or {}
        if len(dd.get("alerta") or []) == 1 and not dd.get("condicion") and not dd.get("campo"):
            por_codigo.setdefault(dd["alerta"][0], []).append(f["id"])
    codigo, f3 = next(((c, ids) for c, ids in sorted(por_codigo.items()) if not set(ids) & sello0), (None, []))
    from backend.analisis import db as _efedb
    fecha = dbmod.query_one("sad", "SELECT date FROM fixtures WHERE id=?", (fx,))["date"]
    check("1626: el fixture de prueba está por jugarse", cowork._antes_del_pitazo(_efedb.ahora(), fecha), fecha)
    check("1626: hay una alerta cuyas fichas no están en el sello del depósito", bool(codigo and f3))
    orig_al_leer, orig_resellar = cowork._alertas_al_leer, disparo.resellar_antes_del_pitazo
    try:
        cowork._alertas_al_leer = lambda fid: (orig_al_leer(fid)
                                               + [{"codigo": codigo, "equipo": "b", "tipo": "fecha", "detalle": "la trajo el once"}])
        llamadas = []
        disparo.resellar_antes_del_pitazo = lambda fid: (llamadas.append(fid), orig_resellar(fid))[1]
        once = [f"Jugador {i}" for i in range(11)]
        cowork.resolver_xi(fx, {"b": {"once": once, "banca": [], "fuente": "carga manual"}})
        check("1626: guardar el once antes del pitazo re-sella las fichas", llamadas == [fx], llamadas)
        sellado = set(sum(cowork.dto(fx)["fichasDisparadas"].values(), []))
        check("1626: con la alerta que trajo el once, sus fichas entran al sello", set(f3) <= sellado, set(f3) - sellado)
        # después del pitazo el sello de antes manda: no se toca
        orig_ahora = _efedb.ahora
        _efedb.ahora = lambda: "2999-01-01 00:00:00"
        try:
            check("1626: después del pitazo no se re-sella", orig_resellar(fx) is None)
        finally:
            _efedb.ahora = orig_ahora
        # corregir el DT antes del pitazo también cambia lo que rige
        llamadas.clear()
        cowork.corregir_dt(fx, {"a": {"nombre": "Otro Entrenador", "meses": 3}})
        check("1626: corregir el DT antes del pitazo re-sella", llamadas == [fx], llamadas)
    finally:
        cowork._alertas_al_leer, disparo.resellar_antes_del_pitazo = orig_al_leer, orig_resellar

    # ── la forma breve adelgazada (etapa 5, 20/12/2026) ──────────────────────
    nuevo = dbmod.query_one("sad", "SELECT id FROM fixtures WHERE status_short='NS' AND id<>? ORDER BY date DESC LIMIT 1",
                            (fx,))["id"]
    r = disparo.respuesta(nuevo)
    sk = {b["skill"]: b for b in r["skills"]}
    check("breve antes del final: sin veredicto-sad", "veredicto-sad" not in sk, list(sk))
    check("breve: pedido por skill, veredicto-sad sale igual",
          [b["skill"] for b in disparo.respuesta(nuevo, "veredicto-sad")["skills"]] == ["veredicto-sad"])
    check("breve: cada skill trae su índice aMedioSaber", all("aMedioSaber" in b for b in r["skills"]))
    enteras = [f for b in r["skills"] for f in b["fichas"]]
    indice = [f for b in r["skills"] for f in b["aMedioSaber"]]
    check("breve: el índice trae solo id, título y cuándo aplica",
          indice and all(set(f) <= {"id", "titulo", "aplica_cuando"} for f in indice), indice[:2])
    check("breve: ninguna ficha está entera y en el índice a la vez",
          not ({f["id"] for f in enteras} & {f["id"] for f in indice}))
    check("breve: el porqué que no dice nada (siempre, campo, sin dispara) no viaja",
          all(not any(m == "siempre" or m.startswith("campo ") or "sin `dispara`" in m for m in f.get("porQue", []))
              for f in enteras))
    d_n = disparo.disparadas(nuevo)
    check("breve: entre enteras e índice están todas las que disparan (sin veredicto-sad)",
          {f["id"] for f in enteras} | {f["id"] for f in indice}
          == {i for s, l in d_n["skills"].items() if s != "veredicto-sad" for i in l})
    c = disparo.respuesta(nuevo, detalle="completo")
    check("completo: sin índice y con el porqué entero",
          all("aMedioSaber" not in b for b in c["skills"]) and all("porQue" in f for b in c["skills"] for f in b["fichas"]))
    abrir = [indice[0]["id"]] if indice else []
    otra = next(f["id"] for f in fichas.catalogo().values() if f.get("skill") == "veredicto-sad" and f.get("regla"))
    a = disparo.respuesta(nuevo, ids=abrir + [otra])
    abiertas = {f["id"]: f for b in a["skills"] for f in b["fichas"]}
    check("ids: trae enteras las pedidas, disparen o no, y nada más",
          set(abiertas) == set(abrir + [otra]) and all(f.get("regla") for f in abiertas.values()), list(abiertas))

    # el campo del veredicto antes del final es un «no», no un «sin dato»
    f_v = {"id": "X-ver", "disparo": "parte", "dispara": {"campo": ["veredicto.objetivo.algo"]}}
    check("campo del veredicto antes del final: no dispara",
          disparo._motivos(f_v, disparo.Contexto(nuevo, None), set(), False, set()) == [])

    # el país del equipo: el de la base, o el de la liga si falta
    cp = disparo.Contexto(nuevo, None)
    cp._cache["fx"] = {**cp.fx, "home_pais": None, "away_pais": "Chile", "pais_liga": "Peru"}
    check("pais_equipo: sin país del equipo, el de la liga; con país, el suyo",
          disparo.pais_equipo(cp, "a") == "peru" and disparo.pais_equipo(cp, "b") == "chile")
    check("rival_internacional: con el país de la liga de un lado y otro país del otro, True",
          disparo._evaluar("rival_internacional", cp) is True)

    print("\nTODO OK" if not fallos else f"\n{fallos} FALLAS")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
