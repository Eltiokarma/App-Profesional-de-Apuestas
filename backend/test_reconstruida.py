"""LA CONCLUSIÓN RECONSTRUIDA A CIEGAS (20/12/2026): la de los partes del skill
nuevo (desde el 15/12) que no la traen, escrita después sin ver el resultado.

- `pendientes` lista solo los partes depositados antes del pitazo desde el
  skill nuevo, sin la conclusión del analista, y cuenta los de fuera por motivo;
- `a-ciegas` sirve el parte sin veredicto, sin la conclusión y sin documentos
  de después, y da 409 si el parte no entra;
- se sella una vez (409 a la segunda), pide su porqué y un valor válido;
- el token de Cowork la lee y la sella; el GET del parte la trae aparte.

    python -m backend.test_reconstruida
"""
import json
import os
import sqlite3
import tempfile
from datetime import datetime, timedelta, timezone

os.environ["SAD_SIN_HILOS"] = "1"
os.environ.setdefault("SAD_CACHE_SIMULACION_S", "0")

fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'✓' if cond else '✗ FALLA'} {nombre}" + (f" — {detalle}" if detalle and not cond else ""))


def main():
    tmp = tempfile.mkdtemp(prefix="sad_rec_")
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
    from backend.analisis import reconstruida as rec
    from backend.analisis.parte import _conectar, normalizar_parte

    appmod.RATE_LIMIT = 0
    appmod.API_TOKEN = "maestra"
    appmod.TOKEN_COWORK = "token-cowork"
    appmod.TOKEN_WEB = "token-web"
    c = TestClient(app)
    A = "/api/v1"
    cw = {"Authorization": "Bearer token-cowork"}

    sad = sqlite3.connect(os.path.join(tmp, "sad.db"))
    ids = [r[0] for r in sad.execute("SELECT id FROM fixtures ORDER BY id LIMIT 7")]
    ok, por_jugar, viejo, con_conc, sin_previo, cuarentena, tardio = ids
    ahora = datetime.now(timezone.utc)
    pit_pasado = datetime(2026, 12, 17, 20, 0, tzinfo=timezone.utc)
    pit_futuro = ahora + timedelta(days=1)
    for fid in ids:
        pit = pit_futuro if fid == por_jugar else (datetime(2026, 12, 10, 20, 0, tzinfo=timezone.utc)
                                                   if fid == viejo else pit_pasado)
        sad.execute("UPDATE fixtures SET date=?, status_short=? WHERE id=?",
                    (pit.strftime("%Y-%m-%dT%H:%M:%S+00:00"), "NS" if fid == por_jugar else "FT", fid))
    sad.commit()
    sad.close()

    def parte(fid, conclusion=None, generado="2026-12-17T10:00:00+00:00"):
        pr = {"probabilidades": {"local": 50, "empate": 27, "visita": 23}, "entrar": "entraria"}
        if conclusion:
            pr["conclusion"] = conclusion
        eq = {"bloques": {"A": 4, "B": 5, "C": 3, "D": 4, "E": 3}, "dt": {"nombre": "DT", "meses": 12},
              "plantel": [], "fuera": []}
        return {"fixtureId": fid, "version": "v5.0", "generadoEn": generado, "pronostico": pr,
                "equipos": {"a": dict(eq, nombre="A"), "b": dict(eq, nombre="B")},
                "alertas": [{"texto": "una alerta"}], "notas": "nota del analista",
                "documentos": [{"id": "previa", "titulo": "La previa", "texto": "antes"},
                               {"id": "veredicto", "titulo": "Veredicto", "texto": "ganó el local 3-0"}],
                "objetivo": {"marcador": "3-0"}}

    def guardado(p):
        # el parte como lo guarda el depósito, más lo que un parte viejo podría arrastrar
        n = normalizar_parte(p)
        n.update({k: p[k] for k in ("documentos", "objetivo", "notas", "alertas", "generadoEn") if k in p})
        n["pronostico"] = {**n.get("pronostico", {}), **({"conclusion": p["pronostico"]["conclusion"]}
                                                         if p["pronostico"].get("conclusion") else {})}
        return n

    filas = {
        ok: (parte(ok), "2026-12-17 10:00:00", None),
        por_jugar: (parte(por_jugar), "2026-12-19 10:00:00", None),
        viejo: (parte(viejo), "2026-12-10 10:00:00", None),
        con_conc: (parte(con_conc, {"valor": "local", "frase": "gana el local", "porque": "x"}),
                   "2026-12-17 10:00:00", None),
        sin_previo: (parte(sin_previo), None, None),
        cuarentena: (parte(cuarentena), "2026-12-17 10:00:00", json.dumps({"motivo": "x"})),
        tardio: (parte(tardio, generado="2026-12-17T22:00:00+00:00"), "2026-12-17 10:00:00", None),
    }
    with _conectar() as con:
        for fid, (p, previo, cuar) in filas.items():
            con.execute("INSERT OR REPLACE INTO parte_cowork (fixture_id, fecha, equipo_a, equipo_b, estado, version, "
                        "parte_json, creado_en, actualizado_en, deposito_previo_en, cuarentena_json, veredicto_json) "
                        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                        (fid, "2026-12-17", "A", "B", "pendiente_xi", "v5.0", json.dumps(guardado(p)),
                         previo or "2026-12-17 23:00:00", previo or "2026-12-17 23:00:00", previo, cuar,
                         json.dumps({"resultado": "local", "marcador": "3-0"})))

    r = c.get(f"{A}/analisis/cowork/conclusion-reconstruida/pendientes", headers=cw)
    pend = r.json() if r.status_code == 200 else {}
    lista = {p["fixtureId"]: p for p in pend.get("pendientes", [])}
    check("cowork: lista los pendientes", r.status_code == 200, (r.status_code, r.text[:200]))
    check("pendientes: el jugado y el de hoy por jugarse entran, con «jugado» bien puesto",
          set(lista) == {ok, por_jugar} and lista[ok]["jugado"] is True and lista[por_jugar]["jugado"] is False,
          lista)
    fuera = pend.get("fuera", {})
    check("pendientes: cuenta fuera la cuarentena, el que ya trae conclusión y el generado tras el pitazo",
          any("cuarentena" in m for m in fuera) and any("del analista" in m for m in fuera)
          and any("después del pitazo" in m for m in fuera), fuera)
    check("pendientes: el anterior al skill nuevo y el sin depósito previo no se listan",
          viejo not in lista and sin_previo not in lista)
    check("pendientes: no trae resultado ni marcador", "3-0" not in r.text and "resultado" not in r.text, r.text[:300])

    r = c.get(f"{A}/analisis/cowork/{ok}/a-ciegas", headers=cw)
    v = r.json() if r.status_code == 200 else {}
    texto = json.dumps(v, ensure_ascii=False)
    check("a ciegas: responde con el parte", r.status_code == 200 and v.get("parte", {}).get("alertas"), r.text[:200])
    check("a ciegas: sin veredicto, sin objetivo y sin el documento de después",
          "3-0" not in texto and "veredicto" not in texto.lower() and "objetivo" not in v["parte"]
          and [d["id"] for d in v["parte"]["documentos"]] == ["previa"], texto[:400])
    check("a ciegas: el pronóstico conserva el número y no trae conclusión",
          v["parte"]["pronostico"].get("probabilidades") and "conclusion" not in v["parte"]["pronostico"])
    for fid, que in ((con_conc, "con conclusión"), (cuarentena, "en cuarentena"), (tardio, "generado tarde")):
        check(f"a ciegas: 409 para el parte {que}",
              c.get(f"{A}/analisis/cowork/{fid}/a-ciegas", headers=cw).status_code == 409)
    check("a ciegas: 404 sin parte", c.get(f"{A}/analisis/cowork/999999999/a-ciegas", headers=cw).status_code == 404)

    url = f"{A}/analisis/cowork/{ok}/conclusion-reconstruida"
    check("sellar: valor inválido → 422",
          c.post(url, json={"valor": "gana", "porque": "x"}, headers=cw).status_code == 422)
    check("sellar: sin porqué → 422", c.post(url, json={"valor": "noIr"}, headers=cw).status_code == 422)
    r = c.post(url, json={"valor": "noLocal", "frase": "el local no gana", "porque": "la alerta"}, headers=cw)
    s = r.json() if r.status_code == 200 else {}
    check("cowork: sella la reconstruida", r.status_code == 200 and s.get("valor") == "noLocal"
          and s.get("reconstruida") is True and s.get("jugado") is True, (r.status_code, r.text[:200]))
    r = c.post(url, json={"valor": "localConTodo", "porque": "otra vuelta"}, headers=cw)
    check("sellar: la segunda vuelta da 409 y devuelve la sellada",
          r.status_code == 409 and "noLocal" in r.text, (r.status_code, r.text[:200]))
    check("sellar: no se reescribe", rec.de(ok)["valor"] == "noLocal")
    check("sellar: un parte con la conclusión del analista no acepta reconstruida",
          c.post(f"{A}/analisis/cowork/{con_conc}/conclusion-reconstruida",
                 json={"valor": "noIr", "porque": "x"}, headers=cw).status_code == 422)
    r = c.post(f"{A}/analisis/cowork/{por_jugar}/conclusion-reconstruida",
               json={"valor": "noIr", "frase": "no ir", "porque": "partido parejo"}, headers=cw)
    check("sellar: la de hoy por jugarse queda con jugado=false", r.status_code == 200 and r.json()["jugado"] is False,
          r.text[:200])
    pend = c.get(f"{A}/analisis/cowork/conclusion-reconstruida/pendientes", headers=cw).json()
    check("pendientes: las selladas salen de la lista", pend["pendientes"] == []
          and any("ya tiene" in m for m in pend["fuera"]), pend)

    r = c.get(f"{A}/analisis/cowork/{ok}", headers=cw)
    check("el GET del parte trae la reconstruida aparte, sin tocar la del analista",
          r.status_code == 200 and (r.json().get("conclusionReconstruida") or {}).get("valor") == "noLocal"
          and not ((r.json().get("pronostico") or {}).get("conclusion") or {}).get("valor"),
          (r.status_code, r.text[:200]))
    r = c.get(f"{A}/analisis/cowork/{con_conc}", headers=cw)
    check("el GET de un parte sin reconstruida la trae null",
          r.status_code == 200 and r.json().get("conclusionReconstruida") is None)
    check("de_varios: las dos selladas", set(rec.de_varios(ids)) == {ok, por_jugar})


main()
print("\nTODO OK" if not fallos else f"\n{fallos} FALLA(S)")
raise SystemExit(1 if fallos else 0)
