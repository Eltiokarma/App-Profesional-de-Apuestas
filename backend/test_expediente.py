"""El expediente del partido: una llamada con lo mismo que traían ocho, las
burbujas sin las listas que el análisis no lee, el banco una sola vez, y el
1X2 ciego respetado.

    python -m backend.test_expediente
"""
import json
import os
import sys
import tempfile

os.environ["SAD_SIN_HILOS"] = "1"

fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'✓' if cond else '✗ FALLA'} {nombre}" + (f" — {detalle}" if detalle and not cond else ""))


tmp = tempfile.mkdtemp(prefix="sad_exp_")
from backend.seed_demo import seed  # noqa: E402

seed(tmp)
os.environ["SAD_DATA_DIR"] = tmp
import backend.db as dbmod  # noqa: E402

dbmod.BASE_DIR = tmp
from backend.analisis import db as efedb  # noqa: E402

efedb.saddb.BASE_DIR = tmp
from fastapi.testclient import TestClient  # noqa: E402
import backend.app as appmod  # noqa: E402
from backend.app import app  # noqa: E402

appmod.RATE_LIMIT = 0
appmod.API_TOKEN, appmod.TOKEN_COWORK, appmod.TOKEN_WEB = "maestra", "token-cowork", "token-web"
c = TestClient(app)
A = "/api/v1"
cw = {"Authorization": "Bearer token-cowork"}
fx = dbmod.query_one("sad", "SELECT id, home_team_id, away_team_id FROM fixtures WHERE goals_home IS NULL ORDER BY date LIMIT 1")
fid = fx["id"]


def sin_hora(x):
    """Dos llamadas seguidas pueden diferir en un sello de hora: se compara lo demás."""
    def limpio(v):
        if isinstance(v, dict):
            return {k: limpio(y) for k, y in v.items() if k != "generadoEn"}
        return [limpio(y) for y in v] if isinstance(v, list) else v
    return json.dumps(limpio(x), sort_keys=True, ensure_ascii=False)


r = c.get(f"{A}/analisis/cowork/expediente/{fid}", headers=cw)
check("la corrida lee el expediente", r.status_code == 200, r.text[:200])
e = r.json()
check("trae todas las partes", {"fixture", "antecedentes", "tde", "dtp", "f1", "bancoProbable", "burbujas", "prediccion", "nota"} <= set(e), sorted(e))
check("ninguna parte vino con error", not any(isinstance(v, dict) and "error" in v for v in
                                              (e["fixture"], e["antecedentes"], e["tde"], e["dtp"], e["f1"], e["prediccion"],
                                               e["burbujas"]["local"], e["burbujas"]["visita"])), {k: (v.get("error") if isinstance(v, dict) else None) for k, v in e.items()})
check("el fixture es el de su ruta", e["fixture"] == c.get(f"{A}/fixtures/{fid}", headers=cw).json())
check("la predicción es la de su ruta", sin_hora(e["prediccion"]) == sin_hora(c.get(f"{A}/predicciones/{fid}", headers=cw).json()))
for nombre in ("tde", "dtp", "f1"):
    suelto = c.get(f"{A}/analisis/cowork/{nombre}/{fid}", headers=cw).json()
    banco = suelto.pop("bancoProbable", None)
    check(f"{nombre}: igual al de su ruta, sin el banco repetido", "bancoProbable" not in e[nombre] and sin_hora(e[nombre]) == sin_hora(suelto))
    check(f"{nombre}: el banco de su ruta es el único del expediente", sin_hora(banco) == sin_hora(e["bancoProbable"]))
for lado, equipo in (("local", fx["home_team_id"]), ("visita", fx["away_team_id"])):
    entero = c.get(f"{A}/equipos/{equipo}/burbujas?proximo={fid}", headers=cw).json()
    b = e["burbujas"][lado]
    check(f"burbujas {lado}: sin las listas que el análisis no lee",
          all("reventones" not in f and "historialPorPeriodo" not in f for f in b["familias"].values())
          and "familias" not in (b.get("otrasFamilias") or {}))
    check(f"burbujas {lado}: mismo riesgo, extremo, espina, historial y goles que la ruta entera",
          all(sin_hora(b["familias"][k].get(x)) == sin_hora(entero["familias"][k].get(x))
              for k in b["familias"] for x in ("riesgo", "extremo", "espinaTarjeta", "historial", "actual", "rival"))
          and sin_hora(b.get("golesAcotados")) == sin_hora(entero.get("golesAcotados"))
          and sin_hora((b.get("otrasFamilias") or {}).get("lineas")) == sin_hora((entero.get("otrasFamilias") or {}).get("lineas")))
    check(f"burbujas {lado}: pesa menos que la entera", len(json.dumps(b)) < len(json.dumps(entero)))
check("no trae cuotas (el ciego manda)", "cuotas" not in json.dumps(e["fixture"]) and "cuotas" not in e)
from backend.analisis import ciego as _ciego  # noqa: E402

_tapado = _ciego.tapado
_ciego.tapado = lambda _fid: True          # como un partido por jugarse sin el ciego sellado
vf = (c.get(f"{A}/analisis/cowork/expediente/{fid}", headers=cw).json()["tde"].get("referencias") or {}).get("ventajaPorFuerza") or {}
_ciego.tapado = _tapado
check("con el ciego sin sellar, la ventaja por fuerza viaja tapada también en el expediente", vf.get("pendienteCiego") is True, vf)
# 1582 (16/12/2026, Bucaramanga–Santa Fe 1655702): la vuelta de una llave trae
# en el expediente la MISMA `llaveAntes` que la ficha (la ida y el global); el
# analista ya no la saca de la prensa. Sin ida en la base, null.
from backend import eliminatoria as _elim  # noqa: E402

_previa = _elim.previa
_ll = {"competicion": "Primera A", "ronda": "Clausura - Final", "ida": 1, "fechaIda": "2026-12-13",
       "marcadorIda": "0-2", "global": "2-0", "nota": "vuelta"}
_elim.previa = lambda f: dict(_ll) if f == fid else None
try:
    _e1582 = c.get(f"{A}/analisis/cowork/expediente/{fid}", headers=cw).json()
    _fi1582 = c.get(f"{A}/fixtures/{fid}/ficha", headers=cw).json()
finally:
    _elim.previa = _previa
check("1582: la vuelta trae `llaveAntes` en el expediente, la misma de la ficha",
      _e1582.get("llaveAntes") == _ll and _fi1582.get("llaveAntes") == _ll, (_e1582.get("llaveAntes"), _fi1582.get("llaveAntes")))
check("1582: sin ida en la base, `llaveAntes` viaja null", "llaveAntes" in e and e["llaveAntes"] is None, e.get("llaveAntes"))
check("partido inexistente: 404", c.get(f"{A}/analisis/cowork/expediente/999999999", headers=cw).status_code == 404)

print(f"\n{'TODO OK' if not fallos else f'{fallos} FALLA(S)'}")
sys.exit(1 if fallos else 0)
