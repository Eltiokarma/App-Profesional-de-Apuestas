"""El hincha único: las mismas preguntas para cualquier equipo, el patrón con sus
ocasiones y la liga al lado, «firme» decidido por el número, sellado antes del
pitazo, el cruce de los dos lados y sin tocar el parte.

    python -m backend.test_hincha
"""
import os
import sys
import tempfile

os.environ["SAD_SIN_HILOS"] = "1"
fallos = 0


def check(nombre, cond, detalle=""):
    global fallos
    fallos += not cond
    print(f"{'✓' if cond else '✗ FALLA'} {nombre}" + (f" — {detalle}" if detalle and not cond else ""))


tmp = tempfile.mkdtemp(prefix="sad_hincha_")
from backend.seed_demo import seed  # noqa: E402

seed(tmp)
os.environ["SAD_DATA_DIR"] = tmp
import backend.db as dbmod  # noqa: E402

dbmod.BASE_DIR = tmp
from backend.analisis import db as efedb  # noqa: E402

efedb.saddb.BASE_DIR = tmp
from backend.analisis import hincha as h  # noqa: E402

# ── una liga de mentira: el equipo 1 casi nunca gana lo que va ganando ──
P, G = [], {}
for i in range(40):
    a, b = (1, 2) if i % 4 == 0 else (3, 4)
    empata = a == 1
    P.append({"id": i, "date": "2026-10-01", "h": a, "v": b, "gl": 1, "gv": 1 if empata else 0})
    G[i] = [(10, a), (80, b)] if empata else [(10, a)]
h._partidos, h._goles = (lambda liga, d: P), (lambda ids: G)
c1, c3 = h.calculo(1, 9, "2026-12-01"), h.calculo(3, 9, "2026-12-01")
p1 = {p["codigo"]: p for p in c1["patrones"]}
check("el patrón dice cuántas, de cuántas, cuántas no y la liga sin el equipo",
      (p1["marcaPrimero"]["paso"], p1["marcaPrimero"]["de"], p1["marcaPrimero"]["noPaso"],
       p1["marcaPrimero"]["ligaPct"]) == (10, 10, 0, 0.0), p1["marcaPrimero"])
check("le pasa más que a los demás: distinto = mas", p1["marcaPrimero"]["distinto"] == "mas")
check("sin ocasiones suficientes no se dice nada (null)", p1["deVisita"]["distinto"] is None)
check("las mismas preguntas para los dos equipos",
      [p["codigo"] for p in c1["patrones"]] == [p["codigo"] for p in c3["patrones"]] == list(h.PATRONES))
check("un partido con goles sin anotar no cuenta para los minutos",
      "marcaPrimero" not in h._ocasiones({"id": 99, "h": 1, "v": 2, "gl": 2, "gv": 0}, 1, {99: [(5, 1)]}))

from backend.analisis import escala  # noqa: E402

base = escala.base_de
escala.base_de = lambda eq, d: {"id": 39}
check("en una copa se compara contra su liga, no contra esa copa", h._liga_de(1, "2026-12-01", 999) == 39)
escala.base_de = base

# ── el depósito ──
fx = dbmod.query_one("sad", "SELECT id, home_team_id, away_team_id FROM fixtures WHERE goals_home IS NULL "
                            "AND date > '2026' ORDER BY date DESC LIMIT 1")
fid, loc, vis = fx["id"], fx["home_team_id"], fx["away_team_id"]
from datetime import datetime, timezone  # noqa: E402

ANTES = datetime(2020, 1, 1, tzinfo=timezone.utc)
T = {"porque": "Se adelanta seguido y no sabe sostener la ventaja cuando el rival empuja.", "causaHoy": "Falta su central titular.",
     "contraria": "Ante el último la sostuvo una vez.", "seVeria": "Recibe el empate después del minuto 70."}


def falla(f, *a):
    try:
        f(*a)
    except h.HinchaInvalido as e:
        return str(e)
    return ""


NUM = {"codigo": "marcaPrimero", "distinto": "mas"}
h.calculo = lambda *a: {"patrones": [NUM, {"codigo": "deLocal", "distinto": ""}]}
r = h.guardar(fid, {"equipoId": loc, "respuesta": "noGana", "patron": "marcaPrimero", **T}, ANTES)
check("firme cuando el patrón es distinto hacia ese lado", r["firme"] and r["numero"] == NUM, r)
check("no es firme si le pasa como a todos",
      not h.guardar(fid, {"equipoId": loc, "respuesta": "noGana", "patron": "deLocal", **T}, ANTES)["firme"])
check("no es firme si el número apunta al otro lado",
      not h.guardar(fid, {"equipoId": loc, "respuesta": "gana", "patron": "marcaPrimero", **T}, ANTES)["firme"])
check("sin la causa de hoy no entra", "causaHoy" in falla(
    h.guardar, fid, {"equipoId": loc, "respuesta": "noGana", "porque": T["porque"]}, ANTES))
check("un patrón inventado no entra", "lista" in falla(
    h.guardar, fid, {"equipoId": loc, "respuesta": "noGana", "patron": "rivalCerrado", **T}, ANTES))
check("después del pitazo no entra", "empezó" in falla(
    h.guardar, fid, {"equipoId": loc, "respuesta": "noSe", "porque": T["porque"]}, datetime(2099, 1, 1, tzinfo=timezone.utc)))
h.guardar(fid, {"equipoId": loc, "respuesta": "noGana", "patron": "marcaPrimero", **T}, ANTES)
check("con un solo lado no hay cruce", h.leer(fid)["cruce"] is None)
h.guardar(fid, {"equipoId": vis, "respuesta": "gana", **T}, ANTES)
check("hay señal cuando los dos lados apuntan a lo mismo", h.leer(fid)["cruce"] == "localNoGana")
NG, NS, GA = ({"respuesta": x} for x in ("noGana", "noSe", "gana"))
check("si los dos avisan contra sí mismos no hay señal; si los dos ganan, chocan",
      (h.cruce(NG, NG), h.cruce(NG, NS), h.cruce(GA, GA)) == ("sinSenal", "sinSenal", "chocan"))
check("no se juzga antes de que termine", "no terminó" in falla(h.juzgar, fid, loc, "si", "lo que se vio en la cancha"))
check("un partido sin jugar no entra en la medida", h.medida()["partidos"] == 0, h.medida())
con = dbmod.sqlite3.connect(os.path.join(tmp, "sad.db")) if hasattr(dbmod, "sqlite3") else __import__("sqlite3").connect(os.path.join(tmp, "sad.db"))
con.execute("UPDATE fixtures SET goals_home=1, goals_away=2, status_short='FT' WHERE id=?", (fid,))
con.commit()
con.close()
h.juzgar(fid, loc, "si", "gol del empate al 78")
m = h.medida()
check("la medida cuenta por acierto, con el cruce", m["partidos"] == 1 and m["respuestas"]["noGana"] == {"n": 1, "ganoElEquipo": 0}
      and m["cruces"]["noGana"] == {"n": 1, "ganoElAvisado": 0} and not m["alcanza"], m)

# ── la ruta y el permiso de la corrida ──
from backend import app as ap  # noqa: E402

rutas = [(r"/analisis/cowork/12/hincha", "POST"), (r"/analisis/cowork/12/hincha/juicio", "POST"), (r"/analisis/cowork/12/hincha", "GET")]
check("la corrida puede leer y escribir solo lo suyo",
      all(any(m2 == met and p.match(ap.API + u) for m2, p in ap._COWORK_PERMITIDO) for u, met in rutas))
e = ap.cowork_hincha(fid)
check("el encargo trae lo mismo de los dos lados y nada de la conclusión",
      set(e["lados"]["a"]) == set(e["lados"]["b"]) and "conclusion" not in str(e) and "prob" not in str(e).lower(), list(e))
for archivo in ("parte.py", "expediente.py"):
    ruta = os.path.join(os.path.dirname(h.__file__), archivo)
    if os.path.exists(ruta):
        check(f"en prueba: {archivo} no lee al hincha", "import hincha" not in open(ruta, encoding="utf-8").read())

print("TODO OK" if not fallos else f"{fallos} FALLAS")
sys.exit(1 if fallos else 0)
