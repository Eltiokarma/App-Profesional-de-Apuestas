"""La historia del especialista por equipo: solo equipos con especialista, solo
partidos jugados, texto con largo, una entrada por equipo y partido, y las
rutas abiertas a la corrida (escribe) y a la web (solo lee).

    python -m backend.test_especialista
"""
import os
import sys
import tempfile

os.environ["SAD_SIN_HILOS"] = "1"
os.environ.pop("SAD_ESPECIALISTAS", None)

fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    if not cond:
        fallos += 1
    print(f"{'✓' if cond else '✗ FALLA'} {nombre}" + (f" — {detalle}" if detalle and not cond else ""))


tmp = tempfile.mkdtemp(prefix="sad_esp_")
from backend.seed_demo import seed  # noqa: E402

seed(tmp)
os.environ["SAD_DATA_DIR"] = tmp
import backend.db as dbmod  # noqa: E402

dbmod.BASE_DIR = tmp
from backend.analisis import db as efedb  # noqa: E402

efedb.saddb.BASE_DIR = tmp
from backend.analisis import especialista as esp  # noqa: E402

jug = dbmod.query("sad", "SELECT id, home_team_id, away_team_id FROM fixtures WHERE status_short='FT' ORDER BY date DESC LIMIT 2")
por = dbmod.query_one("sad", "SELECT id, home_team_id FROM fixtures WHERE goals_home IS NULL LIMIT 1")
fid, local, visita = jug[0]["id"], jug[0]["home_team_id"], jug[0]["away_team_id"]
esp.EXTRA = {local: "x"}
check("apagado por defecto: sin SAD_ESPECIALISTAS=1 nadie tiene especialista y no hay pendientes",
      esp.equipos() == {} and esp.pendientes(3650)["pendientes"] == [])
os.environ["SAD_ESPECIALISTAS"] = "1"
esp.LIGAS = {}
esp.EXTRA = {local: "Equipo de prueba"}
esp._CACHE["equipos"] = {}
TEXTO = ("El equipo llegaba como favorito y empató en su estadio, porque el rival cerró las bandas en el segundo tiempo. "
         "El análisis esperaba dominio por fuera y eso se cumplió solo hasta el descanso, cuando llegó el único gol. ") * 2


def falla(f, *a):
    try:
        f(*a)
    except esp.HistoriaInvalida as e:
        return str(e)
    return ""


r = esp.guardar(fid, local, TEXTO)
check("guarda la entrada de un equipo con especialista", r == {"equipoId": local, "fixtureId": fid, "reemplazo": False, "caracteres": len(TEXTO.strip())}, r)
check("el equipo sin especialista no entra", "no tiene especialista" in falla(esp.guardar, fid, visita, TEXTO))
check("el equipo que no juega ese partido no entra", "no juega" in falla(esp.guardar, jug[1]["id"], local, TEXTO)
      or local in (jug[1]["home_team_id"], jug[1]["away_team_id"]))
check("texto corto: rechazado", "caracteres" in falla(esp.guardar, fid, local, "Muy corto."))
if por:
    esp.EXTRA[por["home_team_id"]] = "Otro"
    esp._CACHE["equipos"] = {}
    check("partido sin jugar: rechazado", "todavía no tiene marcador" in falla(esp.guardar, por["id"], por["home_team_id"], TEXTO))
try:
    esp.guardar(999999999, local, TEXTO)
    check("partido inexistente: KeyError", False)
except KeyError:
    check("partido inexistente: KeyError", True)
h = esp.historia(local)
check("la historia trae la entrada con su partido y su marcador",
      h["especialista"] and len(h["entradas"]) == 1 and h["entradas"][0]["fixtureId"] == fid
      and " vs " in h["entradas"][0]["partido"] and h["entradas"][0]["marcador"] and h["entradas"][0]["texto"] == TEXTO.strip(), h)
antes = h["entradas"][0]["escritoEn"]
r2 = esp.guardar(fid, local, TEXTO + " Con un párrafo más, para reemplazarla.")
h2 = esp.historia(local)
check("volver a depositarla la reemplaza y conserva cuándo se escribió",
      r2["reemplazo"] and len(h2["entradas"]) == 1 and h2["entradas"][0]["escritoEn"] == antes
      and h2["entradas"][0]["actualizadoEn"] and "reemplazarla" in h2["entradas"][0]["texto"], h2)
check("un equipo sin especialista: lista vacía y especialista false",
      esp.historia(visita) == {"equipoId": visita, "especialista": False, "nombre": None, "entradas": []})
p = esp.pendientes(3650)
check("pendientes: la lista de equipos y ningún partido que ya tiene entrada",
      {e["id"] for e in p["equipos"]} == set(esp.equipos()) and "quedan" in p and (local, fid) not in {(x["equipoId"], x["fixtureId"]) for x in p["pendientes"]}, p["equipos"])

liga_demo = dbmod.query_one("sad", "SELECT league_id FROM fixtures LIMIT 1")["league_id"]
esp.LIGAS = {liga_demo: "Liga demo"}
esp._CACHE["equipos"] = {}
from backend.analisis.parte import _conectar as _con_parte  # noqa: E402

terminados = [r["id"] for r in dbmod.query("sad", "SELECT id FROM fixtures WHERE status_short='FT' ORDER BY date DESC LIMIT 8")]
check("sin parte no hay nada que escribir: los pendientes salen vacíos", esp.pendientes(3650)["pendientes"] == [])
with _con_parte() as con:
    for i in terminados:
        con.execute("INSERT OR IGNORE INTO parte_cowork (fixture_id, parte_json, creado_en, actualizado_en) VALUES (?, '{}', 'x', 'x')", (i,))
check("con parte, el partido jugado aparece como pendiente, con el dato del rival",
      any(x["fixtureId"] == terminados[1] and "rivalConEspecialista" in x for x in esp.pendientes(3650)["pendientes"]))
check("con una liga: todos sus equipos tienen especialista", {local, visita} <= set(esp.equipos()), esp.equipos())
check("tope de pendientes: no pasa del límite y dice cuántos quedan",
      len(esp.pendientes(3650, 3)["pendientes"]) == 3 and esp.pendientes(3650, 3)["quedan"] > 0)
esp.LIGAS = {}
esp._CACHE["equipos"] = {}

# por HTTP: la corrida escribe y lee, la web solo lee
from fastapi.testclient import TestClient  # noqa: E402
import backend.app as appmod  # noqa: E402
from backend.app import app  # noqa: E402

appmod.RATE_LIMIT = 0
appmod.API_TOKEN, appmod.TOKEN_COWORK, appmod.TOKEN_WEB = "maestra", "token-cowork", "token-web"
c = TestClient(app)
A = "/api/v1"
cw, web = {"Authorization": "Bearer token-cowork"}, {"Authorization": "Bearer token-web"}
r = c.post(A + f"/analisis/cowork/{fid}/historia", json={"equipoId": local, "texto": TEXTO}, headers=cw)
check("la corrida deposita la entrada", r.status_code == 200 and r.json()["reemplazo"] is True, r.text[:200])
check("la corrida: equipo sin especialista → 422",
      c.post(A + f"/analisis/cowork/{fid}/historia", json={"equipoId": visita, "texto": TEXTO}, headers=cw).status_code == 422)
check("la corrida: partido inexistente → 404",
      c.post(A + "/analisis/cowork/999999999/historia", json={"equipoId": local, "texto": TEXTO}, headers=cw).status_code == 404)
check("la web NO escribe la historia",
      c.post(A + f"/analisis/cowork/{fid}/historia", json={"equipoId": local, "texto": TEXTO}, headers=web).status_code in (401, 403))
r = c.get(A + f"/equipos/{local}/historia", headers=web)
check("la web lee la historia del equipo", r.status_code == 200 and r.json()["entradas"][0]["fixtureId"] == fid, r.text[:200])
r = c.get(A + "/analisis/cowork/especialistas", headers=cw)
check("la corrida lee los equipos con especialista y lo pendiente", r.status_code == 200 and "pendientes" in r.json(), r.text[:200])

print(f"\n{'TODO OK' if not fallos else f'{fallos} FALLA(S)'}")
sys.exit(1 if fallos else 0)
