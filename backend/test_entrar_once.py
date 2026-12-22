"""El «¿entrarías?» se decide de nuevo con el once oficial (22/12/2026, usuario:
«que el SAD decida de nuevo… lo más importante es dar un veredicto adecuado y
cierto»). Un parte con ONCE-INCIERTO y los DOS onces oficiales entra a la cola
del rehacer (ENTRAR-SIN-REVISAR) aunque salga el once esperado, y sale de ella
al revisarlo. Fija también que el modo `rehacer` lo pida y lo cuente.

    python -m backend.test_entrar_once
"""
import os
import sqlite3
import tempfile
from datetime import datetime, timedelta, timezone

os.environ["SAD_SIN_HILOS"] = "1"
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODIGO = "ENTRAR-SIN-REVISAR"

fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'✓' if cond else '✗ FALLA'} {nombre}" + (f" — {detalle}" if detalle and not cond else ""))


def main():
    tmp = tempfile.mkdtemp(prefix="sad_entrar_")
    from backend.seed_demo import seed
    seed(tmp)
    os.environ["SAD_DATA_DIR"] = tmp
    import backend.db as dbmod
    dbmod.BASE_DIR = tmp
    from backend.analisis import db as efedb
    efedb.saddb.BASE_DIR = tmp
    from fastapi.testclient import TestClient
    import backend.app as appmod
    from backend.analisis import parte as pt
    from backend.test_cowork import _parte
    appmod.RATE_LIMIT = 0
    c = TestClient(appmod.app)
    A = "/api/v1"

    # un partido por jugarse, a 45 minutos del pitazo
    fx = dbmod.query_one("sad", "SELECT id, home_team_id, away_team_id FROM fixtures "
                                "WHERE status_short='NS' ORDER BY id LIMIT 1")
    fid, equipos = fx["id"], {"a": fx["home_team_id"], "b": fx["away_team_id"]}
    base = {"a": 9_300_000, "b": 9_400_000}

    def sql(consulta, filas):
        with sqlite3.connect(dbmod.db_path("sad")) as con:
            con.executemany(consulta, filas)
            con.commit()

    def pitazo_en(minutos):
        p = datetime.now(timezone.utc) + timedelta(minutes=minutos)
        sql("UPDATE fixtures SET date=? WHERE id=?", [(p.strftime("%Y-%m-%d %H:%M:%S"), fid)])

    def once(lado, cambio=0):
        """Captura el once de un lado; `cambio` titulares no son los del parte."""
        sql("DELETE FROM alineaciones WHERE fixture_id=? AND team_id=?", [(fid, equipos[lado])])
        sql("INSERT INTO alineaciones (fixture_id, team_id, player_id, jugador, titular) VALUES (?,?,?,?,1)",
            [(fid, equipos[lado], base[lado] + i + (500 if i < cambio else 0),
              f"{'Otro' if i < cambio else lado.upper() + ' Jugador'}{i + 1}") for i in range(11)])

    def sin_onces():
        sql("DELETE FROM alineaciones WHERE fixture_id=?", [(fid,)])

    def depositar(entrar, conclusion=None):
        p = _parte(fid)
        p["pronostico"]["entrar"] = entrar
        if conclusion:
            p["pronostico"]["conclusion"] = conclusion
        r = c.post(f"{A}/analisis/cowork", json=p)
        assert r.status_code in (200, 201), r.text[:300]
        return [f for f in r.json()["faltan"] if f.get("codigo") == CODIGO]

    def cola():
        x = next((x for x in c.get(f"{A}/analisis/cowork/rehacer").json()["pendientes"] if x["fixtureId"] == fid), None)
        return (x or {}).get("alertas", [])

    def pide():
        return [a for a in cola() if a["codigo"] == CODIGO]

    duda = {"decision": "dudo", "motivos": ["ONCE-INCIERTO"], "porque": "el central no se sabe si llega"}
    pitazo_en(45)
    sin_onces()

    rec = depositar(duda)
    check("sin onces: ONCE-INCIERTO es un motivo válido, ni la cola ni el recibo piden nada", not rec and not pide(), rec)
    once("a")
    check("un solo once capturado (local): todavía no se pide", not pide(), pide())
    sin_onces()
    once("b")
    check("un solo once capturado (visita): tampoco", not pide() and not depositar(duda), pide())

    # EL ONCE ESPERADO: ninguna otra alerta suena y el parte entra igual
    once("a")

    real = pt.dto
    pt.dto = lambda f: {**real(f), "alertas": []}   # el once esperado: ninguna alerta del once suena
    try:
        x = cola()
    finally:
        pt.dto = real
    check("once esperado: los dos onces y ninguna otra alerta → entra a la cola solo por la decisión",
          [a["codigo"] for a in x if a["codigo"] != "EJE-DEBUTANTE-SIN-DECLARAR"] == [CODIGO], x)
    a = (pide() or [{}])[0]
    check("la alerta trae la decisión, el motivo, el porqué y la conclusión que había",
          a.get("decision") == "dudo" and a.get("motivos") == ["ONCE-INCIERTO"] and a.get("conclusion") == "local"
          and "el central no se sabe si llega" in a.get("detalle", ""), a)
    check("la ficha SAD-6F-once-oficial dispara con la misma condición",
          "SAD-6F-once-oficial" in c.get(f"{A}/analisis/cowork/{fid}/fichas",
                                         params={"skill": "sad-analysis"}).text)

    # REHECHO SIN DECIDIR (Braga–Viseu 1575574): el recibo lo dice y sigue en la cola
    rec = depositar(duda)
    check("re-depositado con la misma duda: el recibo lo pide y sigue en la cola",
          len(rec) == 1 and rec[0]["bloque"] == "pronostico.entrar" and len(pide()) == 1, rec)

    # YA REVISADO: las tres decisiones salen de la cola
    for ent in ({"decision": "entraria", "motivos": [], "porque": "el central arranca"},
                {"decision": "dudo", "motivos": ["LECTURA-CONTRA-EL-NUMERO"], "porque": "la espina va contra el local"},
                {"decision": "noEntraria", "motivos": ["CONTEXTO-RARO"], "porque": "se juega en cancha neutral"}):
        rec = depositar(ent)
        check(f"revisado a «{ent['decision']}» ({', '.join(ent['motivos']) or 'sin motivo'}): sale de la cola",
              not rec and not pide(), (rec, pide()))
        g = c.get(f"{A}/analisis/cowork/{fid}").json()["pronostico"]["entrar"]
        check("  y el parte guarda la decisión tal cual, sin forzarla", g == ent, g)
    rec = depositar({"decision": "dudo", "motivos": ["CONTEXTO-RARO", "ONCE-INCIERTO"], "porque": "x"})
    check("con otro motivo y ONCE-INCIERTO todavía puesto: no está revisado", len(rec) == 1 and len(pide()) == 1, rec)

    # EL ONCE DISTINTO: entra por la decisión y también por lo que contradice
    depositar(duda)
    once("a", cambio=4)
    pt.dto = lambda f: {**real(f), "alertas": [{"codigo": "DTP-REHACER", "equipo": "a", "tipo": "dato", "detalle": "x"}]}
    try:
        cods = {a["codigo"] for a in cola()}
    finally:
        pt.dto = real
    check("once distinto: la decisión y DTP-REHACER van juntas en el mismo partido", {CODIGO, "DTP-REHACER"} <= cods, cods)
    check("once distinto: la decisión se pide", len(pide()) == 1)
    depositar({"decision": "noEntraria", "motivos": ["LECTURA-CONTRA-EL-NUMERO"], "porque": "cuatro cambios"})
    check("once distinto y ya decidido: no se vuelve a pedir la decisión", not pide())

    # DESPUÉS DEL PITAZO no se decide de nuevo: sería con el resultado a la vista
    pitazo_en(-10)
    check("después del pitazo: ni la cola ni el recibo lo piden", not depositar(duda) and not cola())

    # EL MODO REHACER lo pide y lo cuenta
    md = open(os.path.join(RAIZ, ".claude/skills/corrida-sad/modos/rehacer.md"), encoding="utf-8").read()
    completo, _, corto = md.partition("**Encargo corto**")
    for nombre, t in (("completo", completo), ("corto", corto)):
        check(f"rehacer.md, encargo {nombre}: decidir pronostico.entrar, revisar la conclusión y no forzar",
              all(x in t for x in ("pronostico.entrar", "pronostico.conclusion", "SAD-6F-once-oficial",
                                   "ONCE-INCIERTO ya no vale", CODIGO))
              and "no se fuerza un" in t.lower().replace("\n", " "))
    check("rehacer.md: el informe final dice la decisión que había y la que quedó",
          "la que había y la que quedó" in corto.replace("\n   ", " "), corto[-900:])

    print("TODO OK" if not fallos else f"{fallos} FALLAS")
    return 1 if fallos else 0


if __name__ == "__main__":
    raise SystemExit(main())
