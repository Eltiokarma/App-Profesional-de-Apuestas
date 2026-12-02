"""EL ESPECIALISTA POR EQUIPO: la historia escrita (02/12/2026, usuario: «necesitamos
empezar a tener un experto por equipo… lo importante es que el reporte quede por
escrito… su historia, pero que sea lecturable, coherente para mí»).

Todavía no hay veredicto del especialista: la comprobación previa mostró que
hoy tendría poco de donde aprender (docs/METODO_APUESTA.md, «El experto por
equipo»). Lo primero es la MEMORIA: después de cada partido cerrado de un
equipo con especialista, la corrida escribe una entrada de su historia —qué se
esperaba, qué pasó y por qué— pasada por el skill `escribidor-escribano`, y la
deposita acá. Es texto para leer, no un dato calculable.

Solo los equipos de `ESPECIALISTAS` (cada entrada cuesta tokens): sumar uno es
agregarlo a esa lista. Una entrada por equipo y partido; volver a depositarla
la reemplaza y guarda cuándo se escribió por primera vez. La app y la corrida
la leen; solo la corrida la escribe.
"""
from __future__ import annotations

from datetime import datetime, timezone

from backend import db as saddb

# equipo → nombre con el que se lo nombra en la historia
ESPECIALISTAS = {529: "Barcelona", 50: "Manchester City", 2553: "Alianza Lima", 2540: "Universitario"}
TEXTO_MIN, TEXTO_MAX = 300, 6000
DIAS_PENDIENTES = 21

DDL = """
CREATE TABLE IF NOT EXISTS historia_equipo (
    equipo_id INTEGER NOT NULL,
    fixture_id INTEGER NOT NULL,
    fecha TEXT,
    texto TEXT NOT NULL,
    escrito_en TEXT NOT NULL,
    actualizado_en TEXT,
    PRIMARY KEY (equipo_id, fixture_id)
);
"""


class HistoriaInvalida(ValueError):
    pass


def _conectar():
    from backend.analisis import db as efedb
    con = efedb.conectar()
    con.executescript(DDL)
    return con


def _ahora() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def _partido(fixture_id: int) -> dict | None:
    fila = saddb.query_one(
        "sad",
        "SELECT f.id, f.date, f.status_short, f.home_team_id, f.away_team_id, f.goals_home, f.goals_away, "
        "ht.name AS home_name, at.name AS away_name FROM fixtures f JOIN teams ht ON ht.id=f.home_team_id "
        "JOIN teams at ON at.id=f.away_team_id WHERE f.id=?", (fixture_id,))
    return dict(fila) if fila else None


def guardar(fixture_id: int, equipo_id: int, texto: str) -> dict:
    """Deposita la entrada de la historia de `equipo_id` sobre ese partido."""
    if equipo_id not in ESPECIALISTAS:
        raise HistoriaInvalida(f"el equipo {equipo_id} no tiene especialista (están: "
                               + ", ".join(f"{n} {i}" for i, n in ESPECIALISTAS.items()) + ")")
    fx = _partido(fixture_id)
    if not fx:
        raise KeyError(fixture_id)
    if equipo_id not in (fx["home_team_id"], fx["away_team_id"]):
        raise HistoriaInvalida(f"el equipo {equipo_id} no juega el partido {fixture_id}")
    if fx["goals_home"] is None or fx["goals_away"] is None:
        raise HistoriaInvalida("el partido todavía no tiene marcador: la historia se escribe después de jugado")
    texto = (texto or "").strip()
    if not TEXTO_MIN <= len(texto) <= TEXTO_MAX:
        raise HistoriaInvalida(f"la entrada tiene {len(texto)} caracteres: van entre {TEXTO_MIN} y {TEXTO_MAX}")
    ahora = _ahora()
    with _conectar() as con:
        antes = con.execute("SELECT escrito_en FROM historia_equipo WHERE equipo_id=? AND fixture_id=?",
                            (equipo_id, fixture_id)).fetchone()
        con.execute("INSERT OR REPLACE INTO historia_equipo (equipo_id, fixture_id, fecha, texto, escrito_en, actualizado_en) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (equipo_id, fixture_id, str(fx["date"]), texto, antes["escrito_en"] if antes else ahora,
                     ahora if antes else None))
    return {"equipoId": equipo_id, "fixtureId": fixture_id, "reemplazo": bool(antes), "caracteres": len(texto)}


def historia(equipo_id: int, limite: int = 30) -> dict:
    """La historia escrita del equipo, lo más nuevo primero."""
    with _conectar() as con:
        filas = con.execute("SELECT fixture_id, fecha, texto, escrito_en, actualizado_en FROM historia_equipo "
                            "WHERE equipo_id=? ORDER BY fecha DESC LIMIT ?", (equipo_id, limite)).fetchall()
    entradas = []
    for f in filas:
        fx = _partido(f["fixture_id"]) or {}
        entradas.append({
            "fixtureId": f["fixture_id"], "fecha": f["fecha"],
            "partido": f"{fx.get('home_name', '')} vs {fx.get('away_name', '')}" if fx else "",
            "marcador": (f"{fx['goals_home']}-{fx['goals_away']}" if fx and fx.get("goals_home") is not None else None),
            "texto": f["texto"], "escritoEn": f["escrito_en"], "actualizadoEn": f["actualizado_en"]})
    return {"equipoId": equipo_id, "especialista": equipo_id in ESPECIALISTAS,
            "nombre": ESPECIALISTAS.get(equipo_id), "entradas": entradas}


def pendientes(dias: int = DIAS_PENDIENTES) -> dict:
    """Los equipos con especialista y sus partidos ya jugados que todavía no tienen
    entrada: lo que la corrida de veredictos tiene que escribir."""
    ids = sorted(ESPECIALISTAS)
    m = ",".join("?" * len(ids))
    try:
        jugados = saddb.query(
            "sad",
            "SELECT f.id, f.date, f.home_team_id, f.away_team_id, ht.name AS home_name, at.name AS away_name "
            "FROM fixtures f JOIN teams ht ON ht.id=f.home_team_id JOIN teams at ON at.id=f.away_team_id "
            f"WHERE (f.home_team_id IN ({m}) OR f.away_team_id IN ({m})) AND f.status_short IN ('FT','AET','PEN') "
            "AND f.date >= datetime('now', ?) ORDER BY f.date", (*ids, *ids, f"-{int(dias)} days"))
    except Exception:  # noqa: BLE001 — sin la base de partidos no hay pendientes que listar
        jugados = []
    with _conectar() as con:
        hechas = {(r["equipo_id"], r["fixture_id"]) for r in con.execute("SELECT equipo_id, fixture_id FROM historia_equipo")}
    out = []
    for f in jugados:
        for t in (f["home_team_id"], f["away_team_id"]):
            if t in ESPECIALISTAS and (t, f["id"]) not in hechas:
                out.append({"fixtureId": f["id"], "equipoId": t, "equipo": ESPECIALISTAS[t], "fecha": str(f["date"]),
                            "partido": f"{f['home_name']} vs {f['away_name']}"})
    return {"equipos": [{"id": i, "nombre": n} for i, n in ESPECIALISTAS.items()], "dias": dias, "pendientes": out}
