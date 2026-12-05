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
check("un equipo sin especialista: lista vacía, sin ficha y especialista false",
      esp.historia(visita) == {"equipoId": visita, "especialista": False, "nombre": None, "ficha": None, "entradas": []})

# LA FICHA (05/12/2026): una por equipo, la memoria larga del especialista
FICHA = ("Juega con un cuatro tres tres y su DT llegó en agosto. Cuando el rival le cierra las bandas en el "
         "segundo tiempo se queda sin plan por el centro: pasó dos veces en las entradas de su historia. ") * 2
check("sin ficha todavía: la historia trae ficha null", esp.historia(local)["ficha"] is None)
r = esp.guardar_ficha(local, FICHA)
check("guarda la ficha del equipo con especialista", r == {"equipoId": local, "reemplazo": False, "caracteres": len(FICHA.strip())}, r)
f1 = esp.historia(local)["ficha"]
check("la historia trae la ficha", f1 and f1["texto"] == FICHA.strip() and f1["actualizadoEn"] is None, f1)
r = esp.guardar_ficha(local, FICHA + " Tercera vez.")
f2 = esp.ficha(local)
check("volver a depositar la ficha la reemplaza y conserva cuándo se escribió",
      r["reemplazo"] and f2["escritoEn"] == f1["escritoEn"] and f2["actualizadoEn"] and f2["texto"].endswith("Tercera vez."), f2)
check("ficha de un equipo sin especialista: rechazada", "no tiene especialista" in falla(esp.guardar_ficha, visita, FICHA))
check("ficha corta: rechazada", "caracteres" in falla(esp.guardar_ficha, local, "Corta."))
m = esp.memoria(local)
check("la memoria del expediente: ficha y las últimas entradas", m and m["ficha"]["texto"] == f2["texto"]
      and len(m["entradas"]) == 1 and m["nombre"] == "Equipo de prueba", m)
check("la memoria de un equipo sin especialista es null", esp.memoria(visita) is None)

# LA VOZ DEL ESPECIALISTA antes del partido (05/12/2026): solo antes del pitazo
from datetime import datetime, timezone, timedelta  # noqa: E402
fut = dbmod.query_one("sad", "SELECT id, date, home_team_id, away_team_id FROM fixtures WHERE goals_home IS NULL ORDER BY date LIMIT 1")
fl, fv = fut["home_team_id"], fut["away_team_id"]
esp.EXTRA = {local: "Equipo de prueba", fl: "Local por jugar", fv: "Visita por jugar"}
esp._CACHE["equipos"] = {}
PREVIA = ("Los skills lo dan favorito por nivel, y la memoria no lo discute del todo: de local resolvió sus "
          "partidos cuando marcó primero. Pero ya se quedó dos veces sin respuesta ante un rival que cierra las bandas.")
pitazo = datetime.fromisoformat(str(fut["date"]).replace(" ", "T")).replace(tzinfo=timezone.utc)
antes_pitazo = pitazo - timedelta(hours=3)
r = esp.guardar_previa(fut["id"], fl, PREVIA, antes_pitazo)
check("guarda el párrafo del especialista antes del pitazo", r["reemplazo"] is False and r["caracteres"] == len(PREVIA), r)
check("después del pitazo: rechazado (anti-hindsight)",
      "antes del pitazo" in falla(esp.guardar_previa, fut["id"], fl, PREVIA, pitazo + timedelta(minutes=1)))
check("un partido jugado: rechazado", "antes del pitazo" in falla(esp.guardar_previa, fid, local, PREVIA, antes_pitazo))
check("el equipo que no juega ese partido: rechazado", "no juega" in falla(esp.guardar_previa, fut["id"], local, PREVIA, antes_pitazo))
check("párrafo corto: rechazado", "caracteres" in falla(esp.guardar_previa, fut["id"], fl, "Corto.", antes_pitazo))
r = esp.guardar_previa(fut["id"], fv, PREVIA + " Del otro lado.", antes_pitazo)
r2 = esp.guardar_previa(fut["id"], fl, PREVIA + " Con el once oficial.", antes_pitazo + timedelta(hours=2))
pv = esp.previas(fut["id"])
check("antes del pitazo se puede reemplazar (el rehacer con el once)", r2["reemplazo"] and pv[0]["actualizadoEn"], pv)
check("las previas del partido: el local primero, con lado y nombre",
      [x["lado"] for x in pv] == ["a", "b"] and pv[0]["equipoId"] == fl and pv[0]["texto"].endswith("once oficial.")
      and pv[0]["nombre"], pv)
check("un partido sin previas: lista vacía", esp.previas(fid) == [])
from backend.analisis import parte as _parte  # noqa: E402
check("el parte las lee al armarse y un re-depósito las trae como eco (no son del parte)",
      _parte._previas_especialista(fut["id"]) == pv and "especialistas" in _parte._ECO_PARTE
      and "especialistas" not in _parte._CLAVES_PARTE)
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

esp.EXTRA = {local: "Equipo de prueba", fl: "Local por jugar", fv: "Visita por jugar"}
esp._CACHE["equipos"] = {}
r = c.post(A + f"/analisis/cowork/especialistas/{local}/ficha", json={"texto": FICHA}, headers=cw)
check("la corrida deposita la ficha", r.status_code == 200 and r.json()["reemplazo"] is True, r.text[:200])
check("la corrida: ficha de un equipo sin especialista → 422",
      c.post(A + f"/analisis/cowork/especialistas/{visita}/ficha", json={"texto": FICHA}, headers=cw).status_code == 422)
check("la web NO escribe la ficha",
      c.post(A + f"/analisis/cowork/especialistas/{local}/ficha", json={"texto": FICHA}, headers=web).status_code in (401, 403))
r = c.get(A + f"/equipos/{local}/historia", headers=web)
check("la web lee la ficha con la historia", r.status_code == 200 and r.json()["ficha"]["texto"] == FICHA.strip(), r.text[:200])
# un partido por jugar de verdad (la demo trae fechas viejas): mañana
manana = (datetime.now(timezone.utc) + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
import sqlite3  # noqa: E402
with sqlite3.connect(dbmod.db_path("sad")) as _con:   # la base de la demo, escribible solo en el test
    _con.execute("UPDATE fixtures SET date=? WHERE id=?", (manana, fut["id"]))
r = c.post(A + f"/analisis/cowork/{fut['id']}/especialista", json={"equipoId": fl, "texto": PREVIA}, headers=cw)
check("la corrida deposita la voz del especialista antes del partido", r.status_code == 200 and r.json()["reemplazo"] is True, r.text[:200])
check("la corrida: después del pitazo → 422",
      c.post(A + f"/analisis/cowork/{fid}/especialista", json={"equipoId": local, "texto": PREVIA}, headers=cw).status_code == 422)
check("la web NO escribe la voz del especialista",
      c.post(A + f"/analisis/cowork/{fut['id']}/especialista", json={"equipoId": fl, "texto": PREVIA}, headers=web).status_code in (401, 403))
r = c.get(A + f"/analisis/cowork/expediente/{fut['id']}", headers=cw)
ex = r.json().get("especialistas") if r.status_code == 200 else None
check("el expediente trae la memoria de cada lado con especialista",
      ex and ex["local"]["equipoId"] == fl and "ficha" in ex["local"] and ex["visita"]["equipoId"] == fv, str(ex)[:300])

print(f"\n{'TODO OK' if not fallos else f'{fallos} FALLA(S)'}")
sys.exit(1 if fallos else 0)
