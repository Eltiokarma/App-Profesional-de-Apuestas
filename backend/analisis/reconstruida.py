"""LA CONCLUSIÓN RECONSTRUIDA A CIEGAS (20/12/2026, usuario: «quiero que se
aplique para los partidos desde que usamos el nuevo skill… tendrían que ser las
de hoy también, todas las que no fueron analizadas… reconstrúyelas a ciegas y
muéstralas aparte»).

La conclusión del parte (`pronostico.conclusion`, sad-analysis v5.1) entró el
20/12. Los partes depositados desde que rige el skill nuevo (v5.0, 15/12/2026,
`DESDE`) hasta entonces no la traen. Esta tabla guarda una conclusión escrita
DESPUÉS por un lector que ve solo el parte tal como se depositó antes del
pitazo, sin el resultado:

- `a_ciegas` sirve el parte con lo que el analista escribió (la lista de
  `_CLAVES_PARTE`): sin veredicto, sin objetivo, sin la cronología calculada
  (que con el partido jugado trae su marcador), sin documentos de después y
  sin la conclusión, más la voz del especialista escrita antes del pitazo;
- no entra un parte sin depósito previo al pitazo, en cuarentena, con la
  conclusión del analista o generado (`generadoEn`) después del pitazo. Un
  re-depósito del parte entero después del pitazo no deja marca propia en la
  tabla (`actualizado_en` lo mueven también el veredicto y el once): es raro
  —el veredicto va por su ruta— y es el límite conocido de la reconstrucción;
- se sella una vez y no se reescribe (como el ciego): una segunda vuelta no
  puede buscar una conclusión que acierte;
- se guarda si el partido ya se había jugado al sellar (`jugado`), y la
  Simulación la mide APARTE de la conclusión del analista, nunca mezclada.

0 tokens, 0 cuota de API-Football: escribe solo su tabla.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone

from backend import db as saddb

# desde que rige el skill nuevo: sad-analysis v5.0 entró con el push a main del
# 14/12/2026 a las 22:17 de Lima (`simulacion.SUBIDA_VERSION`)
DESDE = "2026-12-15 03:18:00"

DDL = """
CREATE TABLE IF NOT EXISTS conclusion_reconstruida (
    fixture_id INTEGER PRIMARY KEY,
    valor TEXT NOT NULL,
    frase TEXT NOT NULL,
    porque TEXT NOT NULL,
    pitazo TEXT,
    jugado INTEGER NOT NULL,
    sellado_en TEXT NOT NULL
);
"""

# lo que el analista escribió ANTES del pitazo y el lector puede ver
_CLAVES_PARTE = ("equipos", "alertas", "matchup", "pronostico", "matriz", "lecturaSad", "tde", "dtp",
                 "timelineEventos", "timelineNarrativa", "cadena", "documentos", "notas")
# documentos que se escriben después del partido (o lo nombran): fuera
_DOCS_FUERA = ("veredicto", "autopsia", "leccion", "lección", "cronica", "crónica", "resultado", "post")


class NoElegible(Exception):
    pass


class YaSellada(Exception):
    def __init__(self, existente: dict):
        super().__init__("la conclusión reconstruida de este partido ya está sellada: no se reescribe")
        self.existente = existente


def _conectar():
    from backend.analisis.parte import _conectar as _conectar_parte
    con = _conectar_parte()   # con la tabla del parte creada (la consulta la cruza)
    con.executescript(DDL)
    return con


def _utc(t) -> datetime | None:
    """A UTC; sin zona se toma como UTC (así guarda la base). None si no se entiende."""
    if not t:
        return None
    try:
        d = datetime.fromisoformat(str(t).strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return d.replace(tzinfo=timezone.utc) if d.tzinfo is None else d.astimezone(timezone.utc)


def _ahora() -> datetime:
    return datetime.now(timezone.utc)


def _fixtures(ids) -> dict:
    ids = sorted({int(i) for i in ids})
    if not ids:
        return {}
    return {r["id"]: r for r in saddb.query(
        "sad", "SELECT f.id, f.date, f.status_short, f.league_id, ht.name AS home_name, at.name AS away_name, "
               "l.name AS liga FROM fixtures f JOIN teams ht ON ht.id=f.home_team_id "
               "JOIN teams at ON at.id=f.away_team_id LEFT JOIN leagues l ON l.id=f.league_id "
               f"WHERE f.id IN ({','.join('?' * len(ids))})", tuple(ids))}


def _motivo(fila, fx, sellada: bool) -> str:
    """Por qué un parte NO entra; vacío si entra."""
    if not fx:
        return "el partido no está en la base"
    if (fx["status_short"] or "") in ("PST", "CANC", "ABD"):
        return "partido aplazado, cancelado o suspendido"
    if fila["cuarentena_json"]:
        return "en cuarentena: fuera de toda métrica"
    previo = _utc(fila["deposito_previo_en"])
    if previo is None:
        return "el parte no se depositó antes del pitazo"
    if previo < _utc(DESDE):
        return "depositado antes del skill nuevo (v5.0, 15/12)"
    try:
        parte = json.loads(fila["parte_json"])
    except (TypeError, ValueError):
        return "el parte guardado no se puede leer"
    if ((parte.get("pronostico") or {}).get("conclusion") or {}).get("valor"):
        return "el parte ya trae la conclusión del analista"
    pitazo, generado = _utc(fx["date"]), _utc(parte.get("generadoEn"))
    if pitazo and generado and generado > pitazo:
        return "el parte se generó después del pitazo: su texto pudo ver el partido"
    if sellada:
        return "ya tiene la conclusión reconstruida"
    return ""


def _filas(ids=None):
    with _conectar() as con:
        q = ("SELECT p.fixture_id, p.parte_json, p.cuarentena_json, p.deposito_previo_en, p.actualizado_en, "
             "c.fixture_id AS sellada FROM parte_cowork p "
             "LEFT JOIN conclusion_reconstruida c ON c.fixture_id = p.fixture_id ")
        if ids is None:
            return con.execute(q + "WHERE p.deposito_previo_en >= ?", (DESDE,)).fetchall()
        ids = [int(i) for i in ids]
        return con.execute(q + f"WHERE p.fixture_id IN ({','.join('?' * len(ids))})", tuple(ids)).fetchall()


def pendientes() -> dict:
    """Los partes que esperan su conclusión reconstruida, el pitazo más viejo primero,
    y cuántos quedan fuera por cada motivo. No trae resultados: solo si ya se jugó."""
    from backend.analisis.escala import copas_nacionales
    filas = _filas()
    fxs = _fixtures([f["fixture_id"] for f in filas])
    copas = copas_nacionales(list(fxs))
    ahora = _ahora()
    lista, fuera = [], {}
    for f in filas:
        fx = fxs.get(f["fixture_id"])
        m = _motivo(f, fx, bool(f["sellada"]))
        if not m and f["fixture_id"] in copas:
            m = "copa nacional: se analiza, pero no entra a las tablas"
        if m:
            fuera[m] = fuera.get(m, 0) + 1
            continue
        pit = _utc(fx["date"])
        lista.append({"fixtureId": f["fixture_id"], "pitazo": pit.strftime("%Y-%m-%d %H:%M:%S") if pit else None,
                      "local": fx["home_name"], "visita": fx["away_name"], "liga": fx["liga"] or "",
                      "jugado": bool(pit and pit <= ahora)})
    lista.sort(key=lambda x: (x["pitazo"] or "", x["fixtureId"]))
    return {"desde": DESDE, "pendientes": lista, "fuera": fuera}


def a_ciegas(fixture_id: int) -> dict:
    """El parte tal como se depositó antes del pitazo, sin nada de después. NoElegible si no entra."""
    filas = _filas([fixture_id])
    if not filas:
        raise KeyError(fixture_id)
    f = filas[0]
    fx = _fixtures([fixture_id]).get(fixture_id)
    m = _motivo(f, fx, False)
    if m:
        raise NoElegible(m)
    parte = json.loads(f["parte_json"])
    out = {k: parte[k] for k in _CLAVES_PARTE if k in parte}
    out["pronostico"] = {k: v for k, v in (out.get("pronostico") or {}).items() if k not in ("conclusion", "razon")}
    out["documentos"] = [d for d in out.get("documentos") or []
                         if not any(t in str(d.get("id", "")).lower() or t in str(d.get("titulo", "")).lower()
                                    for t in _DOCS_FUERA)]
    try:
        from backend.analisis import especialista
        # solo lo escrito antes del pitazo (guardar_previa no acepta después)
        voces = [{"lado": p["lado"], "nombre": p["nombre"], "texto": p["texto"]}
                 for p in especialista.previas(fixture_id)]
    except Exception:  # noqa: BLE001 — sin la tabla del especialista el parte se lee igual
        voces = []
    return {"fixtureId": fixture_id,
            "partido": {"local": fx["home_name"], "visita": fx["away_name"], "liga": fx["liga"] or "",
                        "pitazo": fx["date"]},
            "parte": out, "vozEspecialista": voces,
            "nota": "el parte tal como se depositó antes del pitazo, sin el resultado ni nada de después. "
                    "Escribí la conclusión con esto solo."}


def _fila(r) -> dict:
    return {"fixtureId": r["fixture_id"], "valor": r["valor"], "frase": r["frase"], "porque": r["porque"],
            "jugado": bool(r["jugado"]), "selladoEn": r["sellado_en"], "reconstruida": True}


def sellar(fixture_id: int, body) -> dict:
    """Sella la conclusión reconstruida. NoElegible, YaSellada o ValueError (valor inválido)."""
    from backend.analisis.parte import _conclusion
    rechazos: list = []
    c = _conclusion(body if not isinstance(body, dict) or "valor" in body else body.get("conclusion"), rechazos)
    if not c:
        raise ValueError(rechazos[0]["porque"] if rechazos else "falta la conclusión {valor, frase, porque}")
    if not c["porque"]:
        raise ValueError("la conclusión reconstruida lleva su porqué: el hecho del parte que la sostiene")
    filas = _filas([fixture_id])
    if not filas:
        raise KeyError(fixture_id)
    if filas[0]["sellada"]:
        raise YaSellada(de(fixture_id))
    fx = _fixtures([fixture_id]).get(fixture_id)
    m = _motivo(filas[0], fx, False)
    if m:
        raise NoElegible(m)
    ahora = _ahora()
    pit = _utc(fx["date"])
    with _conectar() as con:
        con.execute("INSERT INTO conclusion_reconstruida (fixture_id, valor, frase, porque, pitazo, jugado, sellado_en) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (fixture_id, c["valor"], c["frase"], c["porque"],
                     pit.strftime("%Y-%m-%d %H:%M:%S") if pit else None, int(bool(pit and pit <= ahora)),
                     ahora.strftime("%Y-%m-%d %H:%M:%S")))
    return de(fixture_id)


def de(fixture_id: int) -> dict | None:
    with _conectar() as con:
        r = con.execute("SELECT * FROM conclusion_reconstruida WHERE fixture_id=?", (fixture_id,)).fetchone()
    return _fila(r) if r else None


def de_varios(ids) -> dict[int, dict]:
    ids = sorted({int(i) for i in ids})
    if not ids:
        return {}
    with _conectar() as con:
        filas = con.execute(f"SELECT * FROM conclusion_reconstruida WHERE fixture_id IN ({','.join('?' * len(ids))})",
                            tuple(ids)).fetchall()
    return {r["fixture_id"]: _fila(r) for r in filas}
