"""EL HINCHA ÚNICO (02/01/2027, usuario: «el hincha no es un hincha por equipo,
porque se puede sesgar, sino es… un análisis que hacemos nosotros del hincha, pero
que aplicamos a cada equipo… aplican el mismo razonamiento, lógica, proceso»).

Las mismas cinco preguntas para cualquier equipo, en el mismo orden:
1. ¿cuánto cumple cuando es favorito, parejo o inferior?   (lo calcula esto)
2. ¿qué le pasa MÁS que a los demás, cuántas de cuántas?   (lo calcula esto)
3. ¿está HOY la causa?                                     (lo escribe el hincha)
4. ¿cuándo NO le pasó?                                     (lo escribe el hincha)
5. ¿gana, no gana o no sé, y qué se vería en la cancha?    (lo escribe el hincha)

Por qué así: la revisión del 02/01/2027 (docs/revisiones/revision_hincha_2027-01-02)
encontró que la voz del especialista avisa en 77 de 97 y que el aviso no separa: se
apoya en «le pasó seis veces», sin de cuántas ni cuánto le pasa a los demás.

EN PRUEBA: no entra al parte, ni al expediente, ni a la conclusión, ni a ninguna
métrica, y la pantalla no lo muestra. Se sella antes del pitazo y se mide por
ACIERTO con partidos nuevos (`medida`, objetivo `OBJETIVO_MEDIDA`).
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

from backend import db as saddb

DIAS = 365
# con menos ocasiones que estas no se dice nada de un patrón
MIN_OCASIONES = 8
# favorito o inferior = esta diferencia (en puntos) entre su probabilidad y la del rival,
# con las cuotas de cada partido ya jugado. Corte de lectura, no calibrado
BRECHA_ROL = 10.0
OBJETIVO_MEDIDA = 60
ENTRADAS = 3
RESPUESTAS = ("gana", "noGana", "noSe")
JUICIOS = ("si", "no", "noSeDio", "sinDatos")
# (código, cuándo es una ocasión, qué se cuenta). La lista es UNA para todos los equipos
PATRONES = {
    "recibePrimero": "recibió el primer gol y no ganó",
    "marcaPrimero": "marcó el primer gol y no ganó",
    "golTramoFinal": "recibió un gol desde el minuto 76",
    "deLocal": "jugó en su cancha y no ganó",
    "deVisita": "jugó fuera y no ganó",
    "sinGol": "terminó sin hacer un gol",
    "recibeGol": "recibió al menos un gol",
}

DDL = """
CREATE TABLE IF NOT EXISTS hincha (
    fixture_id INTEGER NOT NULL,
    equipo_id INTEGER NOT NULL,
    datos TEXT NOT NULL,
    escrito_en TEXT NOT NULL,
    juicio TEXT,
    prueba TEXT,
    PRIMARY KEY (fixture_id, equipo_id)
);
"""


class HinchaInvalido(ValueError):
    pass


def _conectar():
    from backend.analisis import db as efedb
    con = efedb.conectar()
    con.executescript(DDL)
    return con


def _fixture(fixture_id: int) -> dict:
    f = saddb.query_one(
        "sad", "SELECT f.id, f.date, f.status_short, f.league_id, f.home_team_id, f.away_team_id, "
        "COALESCE(f.fulltime_home, f.goals_home) AS gl, COALESCE(f.fulltime_away, f.goals_away) AS gv, "
        "ht.name AS home_name, at.name AS away_name FROM fixtures f JOIN teams ht ON ht.id=f.home_team_id "
        "JOIN teams at ON at.id=f.away_team_id WHERE f.id=?", (fixture_id,))
    if not f:
        raise KeyError(fixture_id)
    return dict(f)


def _partidos(liga: int, antes_de: str) -> list[dict]:
    """Los terminados de esa liga en el año anterior al partido (los 90')."""
    fin = datetime.fromisoformat(antes_de[:10])
    return [dict(r) for r in saddb.query(
        "sad", "SELECT id, date, home_team_id AS h, away_team_id AS v, COALESCE(fulltime_home, goals_home) AS gl, "
        "COALESCE(fulltime_away, goals_away) AS gv FROM fixtures WHERE league_id=? AND date >= ? AND date < ? "
        "AND status_short IN ('FT','AET','PEN') AND goals_home IS NOT NULL AND goals_away IS NOT NULL ORDER BY date",
        (liga, (fin - timedelta(days=DIAS)).strftime("%Y-%m-%d"), antes_de[:10]))]


def _liga_de(equipo: int, antes_de: str, otra: int) -> int:
    """La liga contra la que se compara: la que el equipo jugó más en el año (en una copa
    la referencia sigue siendo su liga, no los rivales de esa copa)."""
    from backend.analisis import escala
    return (escala.base_de(equipo, antes_de) or {}).get("id") or otra


def _goles(ids: list[int]) -> dict[int, list[tuple[int, int]]]:
    """Por partido, (minuto de reloj, equipo que suma) de cada gol de los 90'."""
    out: dict[int, list[tuple[int, int]]] = {}
    for i in range(0, len(ids), 400):
        tanda = ids[i:i + 400]
        try:
            filas = saddb.query(
                "sad", "SELECT fixture_id, minuto, extra, detalle, equipo_id FROM fixture_eventos WHERE tipo='Goal' "
                f"AND fixture_id IN ({','.join('?' * len(tanda))}) ORDER BY fixture_id, minuto, id", tuple(tanda))
        except Exception:  # noqa: BLE001 — base sin eventos: esos patrones salen sin ocasiones
            return {}
        for r in filas:
            reloj = (r["minuto"] or 0) - (r["extra"] or 0)
            if "missed" not in (r["detalle"] or "").lower() and r["minuto"] is not None and reloj <= 90:
                out.setdefault(r["fixture_id"], []).append((reloj, r["equipo_id"]))
    return out


def _ocasiones(p: dict, equipo: int, goles: dict) -> dict[str, bool]:
    """Los patrones que tuvieron ocasión en ese partido y si pasaron."""
    local = equipo == p["h"]
    propios, ajenos = (p["gl"], p["gv"]) if local else (p["gv"], p["gl"])
    no_gana = propios <= ajenos
    out = {"deLocal" if local else "deVisita": no_gana, "sinGol": propios == 0, "recibeGol": ajenos > 0}
    gs = goles.get(p["id"], [])
    # los minutos solo cuentan si los goles anotados son los del marcador
    if len(gs) == propios + ajenos:
        out["golTramoFinal"] = any(m >= 76 and e != equipo for m, e in gs)
        if gs:
            out["marcaPrimero" if gs[0][1] == equipo else "recibePrimero"] = no_gana
    return out


def calculo(equipo: int, liga: int, antes_de: str) -> dict:
    """Las preguntas 1 y 2, en números. La liga de referencia va SIN el equipo."""
    from backend.analisis.lecciones import cuotas_mercado, intervalo_wilson
    partidos = _partidos(liga, antes_de)
    goles = _goles([p["id"] for p in partidos])
    suyos = [p for p in partidos if equipo in (p["h"], p["v"])]
    roles = {r: [0, 0, 0] for r in ("favorito", "parejo", "inferior")}   # partidos, ganó, empató
    cuotas = cuotas_mercado([p["id"] for p in suyos])
    for p in suyos:
        pr = (cuotas.get(p["id"]) or {}).get("prob")
        if not pr:
            continue
        local = equipo == p["h"]
        dif = (pr["local"] - pr["visita"]) * (1 if local else -1)
        gol = (p["gl"] - p["gv"]) * (1 if local else -1)
        r = roles["favorito" if dif >= BRECHA_ROL else "inferior" if dif <= -BRECHA_ROL else "parejo"]
        r[0] += 1
        r[1] += gol > 0
        r[2] += gol == 0
    cuenta = {c: [0, 0, 0, 0] for c in PATRONES}   # suyas: pasó, ocasiones · liga: pasó, ocasiones
    for p in partidos:
        for e in (p["h"], p["v"]):
            base = 0 if e == equipo else 2
            for c, paso in _ocasiones(p, e, goles).items():
                cuenta[c][base] += paso
                cuenta[c][base + 1] += 1
    patrones = []
    for c, (k, n, lk, ln) in cuenta.items():
        liga_t = lk / ln if ln else None
        w = intervalo_wilson(k, n) if n >= MIN_OCASIONES and liga_t is not None else None
        patrones.append({
            "codigo": c, "que": PATRONES[c], "paso": k, "de": n, "noPaso": n - k,
            "ligaPct": None if liga_t is None else round(100 * liga_t, 1), "ligaDe": ln,
            # distinto de los demás: la liga cae fuera de lo que su muestra admite
            "distinto": None if not w else "mas" if liga_t < w[0] else "menos" if liga_t > w[1] else ""})
    return {"partidos": len(suyos), "desdeDias": DIAS,
            "roles": {r: {"partidos": n, "gano": g, "empato": e, "perdio": n - g - e}
                      for r, (n, g, e) in roles.items()},
            "sinCuota": len(suyos) - sum(v[0] for v in roles.values()), "patrones": patrones}


def _hoy(fixture_id: int) -> dict:
    """Los hechos de HOY del parte: DT, bajas y once. Sin conclusión, sin número y sin
    ensayo: el hincha no lee lo que el analista decidió."""
    from backend.analisis import parte
    p = parte.dto(fixture_id)
    out: dict = {}
    for lado in ("a", "b"):
        eq = ((p or {}).get("equipos") or {}).get(lado) or {}
        d = eq.get("disponibilidad") or {}
        js = d.get("jugadores") or []
        out[lado] = {"dt": (eq.get("dt") or {}).get("nombre"),
                     "bajas": [{k: j.get(k) for k in ("nombre", "zona", "rol", "estado", "motivo")}
                               for j in d.get("fuera") or []],
                     "once": [j.get("nombre") for j in js if j.get("hoja") == "titular"]}
    return out


def encargo(fixture_id: int) -> dict:
    """Todo lo que el hincha necesita, en una llamada, con los dos lados iguales."""
    from backend.analisis import especialista
    f = _fixture(fixture_id)
    hoy = _hoy(fixture_id)
    lados = {}
    for lado, eq, nombre in (("a", f["home_team_id"], f["home_name"]), ("b", f["away_team_id"], f["away_name"])):
        h = especialista.historia(eq, ENTRADAS)
        lados[lado] = {"equipoId": eq, "nombre": nombre, "juegaDe": "local" if lado == "a" else "visita",
                       "calculo": calculo(eq, _liga_de(eq, f["date"], f["league_id"]), f["date"]),
                       "ficha": h["ficha"], "entradas": h["entradas"], "hoy": hoy[lado]}
    return {"fixtureId": fixture_id, "pitazo": f["date"], "lados": lados, "patrones": PATRONES,
            "respuestas": list(RESPUESTAS), "depositado": leer(fixture_id)["lados"]}


def _prosa(body: dict, campo: str, minimo: int) -> str:
    t = str(body.get(campo) or "").strip()
    if len(t) < minimo:
        raise HinchaInvalido(f"{campo}: falta, o es muy corto (mínimo {minimo} caracteres)")
    if len(t) > 600:
        raise HinchaInvalido(f"{campo}: {len(t)} caracteres; el máximo es 600")
    return t


def guardar(fixture_id: int, body: dict, ahora: datetime | None = None) -> dict:
    """Sella la respuesta de un lado. Solo antes del pitazo. «Firme» lo decide la app:
    hace falta un patrón en que el equipo sea DISTINTO de su liga, hacia ese lado."""
    from backend.analisis.especialista import _utc
    f = _fixture(fixture_id)
    eq = body.get("equipoId")
    if eq not in (f["home_team_id"], f["away_team_id"]):
        raise HinchaInvalido(f"el equipo {eq} no juega el partido {fixture_id}")
    ahora = ahora or datetime.now(timezone.utc)
    pitazo = _utc(f["date"])
    if pitazo is None or ahora >= pitazo or f["gl"] is not None:
        raise HinchaInvalido("el partido ya empezó: el hincha responde antes del pitazo")
    r = body.get("respuesta")
    if r not in RESPUESTAS:
        raise HinchaInvalido(f"respuesta: {r!r} no vale; va una de {' · '.join(RESPUESTAS)}")
    patron = body.get("patron") or None
    if patron is not None and patron not in PATRONES:
        raise HinchaInvalido(f"patron: {patron!r} no está en la lista: {' · '.join(PATRONES)}")
    datos = {"respuesta": r, "patron": patron, "porque": _prosa(body, "porque", 40)}
    if r != "noSe":
        # una respuesta sin causa de hoy, sin su caso en contra o sin cómo se vería no se puede juzgar
        datos.update({c: _prosa(body, c, 20) for c in ("causaHoy", "contraria", "seVeria")})
    num = next((p for p in calculo(eq, _liga_de(eq, f["date"], f["league_id"]), f["date"])["patrones"] if p["codigo"] == patron), None)
    datos["numero"] = num
    datos["firme"] = bool(num and ((r == "noGana" and num["distinto"] == "mas")
                                   or (r == "gana" and num["distinto"] == "menos")))
    with _conectar() as con:
        antes = con.execute("SELECT 1 FROM hincha WHERE fixture_id=? AND equipo_id=?", (fixture_id, eq)).fetchone()
        con.execute("INSERT OR REPLACE INTO hincha (fixture_id, equipo_id, datos, escrito_en) VALUES (?, ?, ?, ?)",
                    (fixture_id, eq, json.dumps(datos, ensure_ascii=False), ahora.strftime("%Y-%m-%d %H:%M:%S")))
    return {"fixtureId": fixture_id, "equipoId": eq, "reemplazo": bool(antes), "firme": datos["firme"], "numero": num}


def juzgar(fixture_id: int, equipo_id: int, juicio: str, prueba: str) -> dict:
    """Después del partido: ¿se vio lo que dijo que se vería? El acierto lo calcula la app."""
    if _fixture(fixture_id)["gl"] is None:
        raise HinchaInvalido("el partido todavía no terminó")
    if juicio not in JUICIOS:
        raise HinchaInvalido(f"juicio: {juicio!r} no vale; va uno de {' · '.join(JUICIOS)}")
    prueba = _prosa({"prueba": prueba}, "prueba", 10)
    with _conectar() as con:
        n = con.execute("UPDATE hincha SET juicio=?, prueba=? WHERE fixture_id=? AND equipo_id=?",
                        (juicio, prueba, fixture_id, equipo_id)).rowcount
    if not n:
        raise HinchaInvalido("ese equipo no tiene respuesta del hincha en ese partido")
    return {"fixtureId": fixture_id, "equipoId": equipo_id, "juicio": juicio}


def cruce(a: dict | None, b: dict | None) -> str | None:
    """Los dos lados juntos. Hay señal solo si apuntan al MISMO ganador posible:
    uno dice que no gana y el otro que sí. Si los dos avisan contra sí mismos, no hay."""
    if not a or not b:
        return None
    ra, rb = a["respuesta"], b["respuesta"]
    if {ra, rb} == {"gana", "noGana"}:
        return "localNoGana" if ra == "noGana" else "visitaNoGana"
    if ra == rb == "gana":
        return "chocan"
    return "sinSenal"


def _filas(fixture_id: int | None = None) -> dict[int, dict[int, dict]]:
    with _conectar() as con:
        q = "SELECT * FROM hincha" + ("" if fixture_id is None else " WHERE fixture_id=?")
        filas = con.execute(q, () if fixture_id is None else (fixture_id,)).fetchall()
    out: dict[int, dict[int, dict]] = {}
    for r in filas:
        out.setdefault(r["fixture_id"], {})[r["equipo_id"]] = {
            **json.loads(r["datos"]), "equipoId": r["equipo_id"], "escritoEn": r["escrito_en"],
            "juicio": r["juicio"], "prueba": r["prueba"]}
    return out


def leer(fixture_id: int) -> dict:
    f = _fixture(fixture_id)
    x = _filas(fixture_id).get(fixture_id, {})
    a, b = x.get(f["home_team_id"]), x.get(f["away_team_id"])
    return {"fixtureId": fixture_id, "lados": {"a": a, "b": b}, "cruce": cruce(a, b)}


def medida() -> dict:
    """Cómo le va: qué parte de los partidos marca y cuánto deja de ganar el equipo cuando
    lo dice. Por acierto, sin copas nacionales y con su n a la vista."""
    from backend.analisis import escala
    grupos: dict[str, list[int]] = {}
    cruces: dict[str, list[int]] = {}
    partidos = 0
    filas = _filas()
    copas = escala.copas_nacionales(filas)
    for fid, lados in filas.items():
        try:
            f = _fixture(fid)
        except KeyError:
            continue
        if f["gl"] is None or f["status_short"] not in ("FT", "AET", "PEN") \
                or fid in copas:
            continue
        partidos += 1
        for eq, d in lados.items():
            gano = f["gl"] > f["gv"] if eq == f["home_team_id"] else f["gv"] > f["gl"]
            for k in (d["respuesta"],) + ((d["respuesta"] + "Firme",) if d["firme"] else ()):
                g = grupos.setdefault(k, [0, 0])
                g[0] += 1
                g[1] += gano
        c = cruce(lados.get(f["home_team_id"]), lados.get(f["away_team_id"]))
        if c in ("localNoGana", "visitaNoGana"):
            g = cruces.setdefault("noGana", [0, 0])
            g[0] += 1
            g[1] += f["gl"] > f["gv"] if c == "localNoGana" else f["gv"] > f["gl"]
        elif c:
            cruces.setdefault(c, [0, 0])[0] += 1
    return {"partidos": partidos, "objetivo": OBJETIVO_MEDIDA, "alcanza": partidos >= OBJETIVO_MEDIDA,
            "respuestas": {k: {"n": n, "ganoElEquipo": g} for k, (n, g) in sorted(grupos.items())},
            "cruces": {k: {"n": n, **({"ganoElAvisado": g} if k == "noGana" else {})}
                       for k, (n, g) in sorted(cruces.items())},
            "nota": "en prueba: no pesa en el parte ni en la conclusión (usuario, 02/01/2027)"}
