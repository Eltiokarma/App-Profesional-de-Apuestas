"""EL ESPECIALISTA POR EQUIPO: la historia escrita (02/12/2026, usuario: «necesitamos
empezar a tener un experto por equipo… lo importante es que el reporte quede por
escrito… su historia, pero que sea lecturable, coherente para mí»).

Todavía no hay veredicto del especialista: la comprobación previa mostró que
hoy tendría poco de donde aprender (docs/METODO_APUESTA.md, «El experto por
equipo»). Lo primero es la MEMORIA: después de cada partido cerrado de un
equipo con especialista, la corrida escribe una entrada de su historia —qué se
esperaba, qué pasó y por qué— pasada por el skill `escribidor-escribano`, y la
deposita acá. Es texto para leer, no un dato calculable.

Tienen especialista TODOS los equipos de las ligas de `LIGAS` (usuario,
02/12/2026: «vamos a estudiar mejor dos ligas, la Premier y la Liga, porque si
no, no tendremos ese cruce de información entre los especialistas de cada
equipo»): en un partido de esas ligas los dos lados tienen historia. Cada
entrada cuesta tokens, así que sumar una liga es una decisión del usuario.
Una entrada por equipo y partido (de cualquier torneo que juegue el equipo);
volver a depositarla la reemplaza y guarda cuándo se escribió por primera vez.
La app y la corrida la leen; solo la corrida la escribe.

LO QUE LO HACE ESPECIALISTA (05/12/2026, usuario: «vamos por eso, además tiene
que aportar un párrafo al Ensayo del parte para cada equipo»):
- la FICHA del equipo (`ficha_equipo`, una por equipo): quién es (DT y sistema,
  piezas clave) y lo que la historia ya mostró que se repite, con cuántas veces.
  La reescribe el mismo que escribe la entrada de la historia, cuando la entrada
  cambia algo; es la memoria larga, y la historia es el detalle.
- más memoria: el que escribe la entrada lee la ficha y las últimas 10 entradas
  (antes, 5); el analista del parte lee la ficha y las últimas 3 en el expediente.
- la VOZ DEL ESPECIALISTA antes del partido (`previa_especialista`, una por
  equipo y partido): un párrafo que se lee en el Ensayo del parte, con lo que su
  memoria agrega o discute de la lectura de los skills. Va aparte del parte (un
  parte re-depositado no la borra) y solo antes del pitazo (anti-hindsight); el
  parte la muestra al leer, como al 1X2 ciego.
Lo escribe el analista del partido, que ya tiene el parte entero en la cabeza:
un subagente aparte por equipo costaba releer el parte (02/12, ahorro de tokens).

El especialista es REALISTA (usuario, mismo día): no es un hincha que promete
el partidazo. Lo que dice sale de la plantilla, del nivel comparado y de las
estadísticas del equipo; eso está en el encargo de la corrida.
"""
from __future__ import annotations

from datetime import datetime, timezone

from backend import db as saddb

# las ligas cuyos equipos tienen especialista, y equipos sueltos que se quieran sumar
LIGAS = {39: "Premier League", 140: "La Liga"}
# APAGADO por defecto (02/12/2026, usuario: «todavía no hagas merge, hay que ver cómo ahorramos
# tokens primero»): sin `SAD_ESPECIALISTAS=1` ningún equipo tiene especialista, la corrida no
# escribe historias y ningún parte pasa por el skill de redacción. Lo ya escrito se sigue leyendo.
EXTRA: dict[int, str] = {}
_CACHE: dict = {"cuando": 0.0, "equipos": {}}
CACHE_S = 3600


def equipos() -> dict[int, str]:
    """{equipo: nombre} de los que tienen especialista: los que juegan la temporada
    vigente de cada liga de `LIGAS`, más `EXTRA`. Sin base, solo `EXTRA`."""
    import os
    import time
    if os.environ.get("SAD_ESPECIALISTAS") != "1":
        return {}
    if _CACHE["equipos"] and time.monotonic() - _CACHE["cuando"] < CACHE_S:
        return _CACHE["equipos"]
    out = dict(EXTRA)
    try:
        for lg in LIGAS:
            for r in saddb.query(
                    "sad",
                    "SELECT DISTINCT t.id, t.name FROM fixtures f JOIN teams t ON t.id IN (f.home_team_id, f.away_team_id) "
                    "WHERE f.league_id=? AND f.league_season=(SELECT MAX(league_season) FROM fixtures WHERE league_id=?)",
                    (lg, lg)):
                out[r["id"]] = r["name"]
    except Exception:  # noqa: BLE001 — sin la base de partidos quedan solo los equipos sueltos
        pass
    _CACHE.update(cuando=time.monotonic(), equipos=out)
    return out


TEXTO_MIN, TEXTO_MAX = 300, 6000
FICHA_MIN, FICHA_MAX = 300, 4000
PREVIA_MIN, PREVIA_MAX = 200, 1500
DIAS_PENDIENTES = 10
LIMITE_PENDIENTES = 24
# cuántas entradas de la historia lee cada uno: el que escribe la entrada nueva (y
# mantiene la ficha) y el analista del parte (que tiene además la ficha)
ENTRADAS_HISTORIA = 10
ENTRADAS_EXPEDIENTE = 3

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
CREATE TABLE IF NOT EXISTS ficha_equipo (
    equipo_id INTEGER PRIMARY KEY,
    texto TEXT NOT NULL,
    escrito_en TEXT NOT NULL,
    actualizado_en TEXT
);
CREATE TABLE IF NOT EXISTS previa_especialista (
    fixture_id INTEGER NOT NULL,
    equipo_id INTEGER NOT NULL,
    texto TEXT NOT NULL,
    pitazo TEXT,
    escrito_en TEXT NOT NULL,
    actualizado_en TEXT,
    PRIMARY KEY (fixture_id, equipo_id)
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
    _con_especialista(equipo_id)
    fx = _partido(fixture_id)
    if not fx:
        raise KeyError(fixture_id)
    if equipo_id not in (fx["home_team_id"], fx["away_team_id"]):
        raise HistoriaInvalida(f"el equipo {equipo_id} no juega el partido {fixture_id}")
    if fx["goals_home"] is None or fx["goals_away"] is None:
        raise HistoriaInvalida("el partido todavía no tiene marcador: la historia se escribe después de jugado")
    texto = _texto(texto, TEXTO_MIN, TEXTO_MAX, "la entrada")
    ahora = _ahora()
    with _conectar() as con:
        antes = con.execute("SELECT escrito_en FROM historia_equipo WHERE equipo_id=? AND fixture_id=?",
                            (equipo_id, fixture_id)).fetchone()
        con.execute("INSERT OR REPLACE INTO historia_equipo (equipo_id, fixture_id, fecha, texto, escrito_en, actualizado_en) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (equipo_id, fixture_id, str(fx["date"]), texto, antes["escrito_en"] if antes else ahora,
                     ahora if antes else None))
    return {"equipoId": equipo_id, "fixtureId": fixture_id, "reemplazo": bool(antes), "caracteres": len(texto)}


def _utc(t) -> datetime | None:
    try:
        d = datetime.fromisoformat(str(t).strip().replace("Z", "+00:00").replace(" ", "T"))
    except (TypeError, ValueError):
        return None
    return d.replace(tzinfo=timezone.utc) if d.tzinfo is None else d.astimezone(timezone.utc)


def _texto(texto: str, minimo: int, maximo: int, que: str) -> str:
    texto = (texto or "").strip()
    if not minimo <= len(texto) <= maximo:
        raise HistoriaInvalida(f"{que} tiene {len(texto)} caracteres: van entre {minimo} y {maximo}")
    return texto


def _con_especialista(equipo_id: int) -> None:
    if equipo_id not in equipos():
        raise HistoriaInvalida(f"el equipo {equipo_id} no tiene especialista (lo tienen los equipos de "
                               + " y ".join(LIGAS.values()) + ")")


def guardar_ficha(equipo_id: int, texto: str) -> dict:
    """La ficha del equipo: una por equipo; volver a depositarla la reemplaza y
    guarda cuándo se escribió por primera vez."""
    _con_especialista(equipo_id)
    texto = _texto(texto, FICHA_MIN, FICHA_MAX, "la ficha")
    ahora = _ahora()
    with _conectar() as con:
        antes = con.execute("SELECT escrito_en FROM ficha_equipo WHERE equipo_id=?", (equipo_id,)).fetchone()
        con.execute("INSERT OR REPLACE INTO ficha_equipo (equipo_id, texto, escrito_en, actualizado_en) VALUES (?, ?, ?, ?)",
                    (equipo_id, texto, antes["escrito_en"] if antes else ahora, ahora if antes else None))
    return {"equipoId": equipo_id, "reemplazo": bool(antes), "caracteres": len(texto)}


def ficha(equipo_id: int) -> dict | None:
    with _conectar() as con:
        f = con.execute("SELECT texto, escrito_en, actualizado_en FROM ficha_equipo WHERE equipo_id=?",
                        (equipo_id,)).fetchone()
    return {"texto": f["texto"], "escritoEn": f["escrito_en"], "actualizadoEn": f["actualizado_en"]} if f else None


def guardar_previa(fixture_id: int, equipo_id: int, texto: str, ahora: datetime | None = None) -> dict:
    """La voz del especialista antes del partido: un párrafo para el Ensayo del
    parte. Solo antes del pitazo; antes del pitazo se puede reemplazar (un
    rehacer con el once oficial), después no se toca."""
    _con_especialista(equipo_id)
    fx = _partido(fixture_id)
    if not fx:
        raise KeyError(fixture_id)
    if equipo_id not in (fx["home_team_id"], fx["away_team_id"]):
        raise HistoriaInvalida(f"el equipo {equipo_id} no juega el partido {fixture_id}")
    pitazo = _utc(fx["date"])
    ahora = ahora or datetime.now(timezone.utc)
    if pitazo is None or ahora >= pitazo or fx["goals_home"] is not None:
        raise HistoriaInvalida("el partido ya empezó: la voz del especialista se escribe antes del pitazo")
    texto = _texto(texto, PREVIA_MIN, PREVIA_MAX, "el párrafo del especialista")
    sello = ahora.strftime("%Y-%m-%d %H:%M:%S")
    with _conectar() as con:
        antes = con.execute("SELECT escrito_en FROM previa_especialista WHERE fixture_id=? AND equipo_id=?",
                            (fixture_id, equipo_id)).fetchone()
        con.execute("INSERT OR REPLACE INTO previa_especialista (fixture_id, equipo_id, texto, pitazo, escrito_en, "
                    "actualizado_en) VALUES (?, ?, ?, ?, ?, ?)",
                    (fixture_id, equipo_id, texto, pitazo.strftime("%Y-%m-%d %H:%M:%S"),
                     antes["escrito_en"] if antes else sello, sello if antes else None))
    return {"equipoId": equipo_id, "fixtureId": fixture_id, "reemplazo": bool(antes), "caracteres": len(texto)}


def previas(fixture_id: int) -> list[dict]:
    """Los párrafos del especialista de ese partido, el local primero. Lo escrito
    se lee aunque los especialistas estén apagados (como la historia)."""
    with _conectar() as con:
        filas = con.execute("SELECT equipo_id, texto, escrito_en, actualizado_en FROM previa_especialista "
                            "WHERE fixture_id=?", (fixture_id,)).fetchall()
    if not filas:
        return []
    fx = _partido(fixture_id) or {}
    nombres = {fx.get("home_team_id"): ("a", fx.get("home_name")), fx.get("away_team_id"): ("b", fx.get("away_name"))}
    out = [{"lado": nombres.get(f["equipo_id"], ("", None))[0], "equipoId": f["equipo_id"],
            "nombre": nombres.get(f["equipo_id"], ("", None))[1], "texto": f["texto"],
            "escritoEn": f["escrito_en"], "actualizadoEn": f["actualizado_en"]} for f in filas]
    return sorted(out, key=lambda x: (x["lado"] != "a", x["lado"] != "b"))


def memoria(equipo_id: int, entradas: int = ENTRADAS_EXPEDIENTE) -> dict | None:
    """Lo que el analista del parte lee del especialista: la ficha y las últimas
    entradas. None si el equipo no tiene especialista (no hay párrafo que escribir)."""
    eqs = equipos()
    if equipo_id not in eqs:
        return None
    h = historia(equipo_id, entradas)
    return {"equipoId": equipo_id, "nombre": eqs[equipo_id], "ficha": h["ficha"], "entradas": h["entradas"]}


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
    eqs = equipos()
    return {"equipoId": equipo_id, "especialista": equipo_id in eqs, "nombre": eqs.get(equipo_id),
            "ficha": ficha(equipo_id), "entradas": entradas}


def pendientes(dias: int = DIAS_PENDIENTES, limite: int = LIMITE_PENDIENTES) -> dict:
    """Los equipos con especialista y sus partidos ya jugados que todavía no tienen
    entrada: lo que la corrida de veredictos tiene que escribir."""
    eqs = equipos()
    ids = sorted(eqs)
    if not ids:
        return {"ligas": list(LIGAS.values()), "equipos": [], "dias": dias, "pendientes": [], "quedan": 0}
    m = ",".join("?" * len(ids))
    try:
        jugados = saddb.query(
            "sad",
            "SELECT f.id, f.date, f.home_team_id, f.away_team_id, ht.name AS home_name, at.name AS away_name "
            "FROM fixtures f JOIN teams ht ON ht.id=f.home_team_id JOIN teams at ON at.id=f.away_team_id "
            f"WHERE (f.home_team_id IN ({m}) OR f.away_team_id IN ({m})) AND f.status_short IN ('FT','AET','PEN') "
            "AND f.date >= datetime('now', ?) ORDER BY f.date DESC", (*ids, *ids, f"-{int(dias)} days"))
    except Exception:  # noqa: BLE001 — sin la base de partidos no hay pendientes que listar
        jugados = []
    with _conectar() as con:
        hechas = {(r["equipo_id"], r["fixture_id"]) for r in con.execute("SELECT equipo_id, fixture_id FROM historia_equipo")}
        try:   # sin parte no se sabe qué se esperaba: ese partido no tiene entrada que escribir
            con_parte = {r["fixture_id"] for r in con.execute("SELECT fixture_id FROM parte_cowork")}
        except Exception:  # noqa: BLE001 — sin la tabla de partes todavía no hay nada que contar
            con_parte = set()
    jugados = [f for f in jugados if f["id"] in con_parte]
    out = []
    for f in jugados:
        for t in (f["home_team_id"], f["away_team_id"]):
            if t in eqs and (t, f["id"]) not in hechas:
                rival = f["away_team_id"] if t == f["home_team_id"] else f["home_team_id"]
                out.append({"fixtureId": f["id"], "equipoId": t, "equipo": eqs[t], "fecha": str(f["date"]),
                            "partido": f"{f['home_name']} vs {f['away_name']}", "rivalConEspecialista": rival in eqs})
    # lo más nuevo primero y con tope: cada entrada cuesta tokens; lo que no entra queda para la corrida siguiente
    return {"ligas": list(LIGAS.values()), "equipos": [{"id": i, "nombre": n} for i, n in sorted(eqs.items())],
            "dias": dias, "pendientes": out[:limite], "quedan": max(0, len(out) - limite)}
