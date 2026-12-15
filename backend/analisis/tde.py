"""Los insumos del Teorema del Echado que SALEN DE NUESTRA BASE.

Esto no calcula el IE. Calcula lo que el propio skill declara que **tiene** que
venir del motor y que hasta ahora se le estaba pidiendo a Cowork que escribiera
a mano:

- **P1a** (rol de protector del resultado) es «input inviolable»: sale de
  comparar los dos `μ_partido` contra el umbral de 0.30. El skill prohíbe
  expresamente derivarlo del gap o corregirlo por localía a mano.
- **F2** (descanso y calendario) es «dato del motor o no es dato»
  (Disciplina 21): sin salida de Regresión al Nivel, el bloque F entero se
  declara sin dato.
- **F1** (rotación en los últimos 3 partidos) sale de las alineaciones que ya
  ingestamos — y la ingesta captura justo 3 fichas por equipo, que es
  exactamente la ventana que F1 mira.

Todo lo demás del TDE es lectura táctica o investigación y se queda donde está:
lo escribe quien analiza. Por eso la respuesta trae `noCalculables`, con el
motivo de cada uno: un insumo que falta tiene que verse, no adivinarse.
"""
import re
from datetime import datetime

from backend import db as saddb
from backend.nombres import normalizar  # noqa: F401  (paridad con el resto de la capa)

LADOS = ("a", "b")

# el umbral del skill para separar «hay protector» de «están parejos». No es
# nuestro: vive en references/INDICE_IE.md y aquí solo se aplica.
UMBRAL_PROTECTOR = 0.30
VENTANA_F1 = 3          # partidos que mira F1
# UN ONCE DE HACE AÑOS NO ES LA ROTACIÓN DE HOY, NI UN PARTIDO DE HACE AÑOS EL
# DESCANSO (incidencias 797 y 828, Copa del Rey 29/10/2026: Coruxo, Zamora y
# Guijuelo —su liga de Federación no está en la base— salían con «1446 días de
# descanso» y con F1 armado con onces de 2024). Más allá de esto, sin dato.
F1_ANTIGUEDAD_DIAS = 120
F2_DESCANSO_MAX_DIAS = 45
_FIN = "(status_short IN ('FT','AET','PEN') OR status_long='Match Finished')"


def _fixture(fixture_id: int):
    return saddb.query_one(
        "sad",
        "SELECT f.id, f.date, f.league_id, f.home_team_id, f.away_team_id, "
        "ht.name AS home_name, at.name AS away_name "
        "FROM fixtures f JOIN teams ht ON ht.id=f.home_team_id "
        "JOIN teams at ON at.id=f.away_team_id WHERE f.id=?",
        (fixture_id,),
    )


# ── F1 · rotación en los últimos 3 ──────────────────────────────────────────

def _onces_previos(team_id: int, fecha: str, cuantos: int = VENTANA_F1) -> list[dict]:
    """Los últimos onces titulares ANTES de esta fecha, del más nuevo al más viejo.

    UN AMISTOSO NO ES ROTACIÓN (incidencia 466): Köln y Schalke salían con
    «rotación amplia» y F1 = 0 por los onces de los amistosos del parón (03/10).
    Una copa sí cuenta: el once rotado de copa descansa piernas de verdad."""
    from backend.analisis.escala import AMISTOSOS
    from backend.partido_ajeno import sql_fuera
    ajeno, p_ajeno = sql_fuera(team_id)   # el once del homónimo no es rotación (1371)
    filas = saddb.query(
        "sad",
        f"""SELECT f.id, f.date FROM fixtures f
            WHERE (f.home_team_id=? OR f.away_team_id=?) AND f.date < ? AND {_FIN}
              AND f.date >= datetime(?, '-{F1_ANTIGUEDAD_DIAS} days')
              AND COALESCE(f.league_id, 0) NOT IN ({",".join("?" * len(AMISTOSOS))}){ajeno}
            ORDER BY f.date DESC LIMIT ?""",
        (team_id, team_id, fecha, str(fecha).replace("T", " ").rstrip("Z")[:19], *sorted(AMISTOSOS),
         *p_ajeno, cuantos),
    )
    onces = []
    for f in filas:
        jug = saddb.query(
            "sad",
            "SELECT player_id, jugador, entrenador FROM alineaciones "
            "WHERE fixture_id=? AND team_id=? AND titular=1",
            (f["id"], team_id),
        )
        if not jug:
            continue  # ficha no capturada: no se inventa un once
        onces.append({
            "fixtureId": f["id"], "fecha": str(f["date"])[:10],
            "entrenador": next((j["entrenador"] for j in jug if j["entrenador"]), "") or "",
            # el player_id es la clave buena; el nombre solo para poder leerlo
            "ids": {j["player_id"] for j in jug if j["player_id"]},
            "nombres": [j["jugador"] for j in jug],
        })
    return onces


DT_CAMBIO_DIAS = 7      # disciplina 30 del TDE: cambio de DT en los 7 días previos


def _primero_sin_hoja(team_id: int, desde: str, hasta: str) -> str | None:
    """La fecha más vieja de un partido JUGADO del equipo, estrictamente entre `desde` y
    `hasta` (YYYY-MM-DD), sin la hoja de ese equipo capturada (cualquier competición:
    un DT también debuta en un amistoso). None sin hueco o sin base (1439)."""
    if not team_id or not desde or not hasta or desde >= hasta:
        return None
    try:
        fila = saddb.query_one(
            "sad",
            f"""SELECT MIN(substr(f.date, 1, 10)) AS d FROM fixtures f
                WHERE (f.home_team_id=? OR f.away_team_id=?) AND {_FIN}
                  AND substr(f.date, 1, 10) > ? AND substr(f.date, 1, 10) < ?
                  AND NOT EXISTS (SELECT 1 FROM alineaciones a WHERE a.fixture_id=f.id AND a.team_id=?)""",
            (team_id, team_id, desde, hasta, team_id))
    except Exception:  # noqa: BLE001 — sin la base (tests, demo) no hay hueco que mirar
        return None
    return (fila or {})["d"] if fila and fila["d"] else None


def _desde_en_base(team_id: int, actual: str, dt_base: dict | None) -> str | None:
    """La llegada (`desde`) del DT de la base si es ESTE DT; None si no se sabe (1439)."""
    from backend.analisis.parte import mismo_dt
    if dt_base is None:
        try:
            from backend.analisis.parte import dt_de_base
            dt_base = dt_de_base(team_id) if team_id else None
        except Exception:  # noqa: BLE001 — sin DT en la base no hay llegada que mirar
            dt_base = None
    nombre, desde = (dt_base or {}).get("nombre") or "", str((dt_base or {}).get("desde") or "")[:10]
    return desde if nombre and desde and mismo_dt(nombre, actual) else None


DT_HISTORIAL = 10       # onces que se miran para saber si el «nuevo» ya había dirigido


def _vuelve_al_banco(team_id: int, fecha: str, onces: list[dict], anterior: dict, actual: str) -> bool:
    """¿El «nuevo» ya se había sentado en el banco ANTES del otro DT? Entonces
    no debutó: volvió (A-B-A). Incidencia 1249, PEC Zwolle (06/11/2026): la API
    sentó a «Mirjam Clifford» tres partidos y después otra vez a Van der Vegt
    —despedido el 13/10—, y el TDE afirmaba que Van der Vegt «debutó el 01/11»
    y dejaba F1 sin dato por la disciplina 30. Un banco que va y vuelve es una
    hoja dudosa o un interinato corto, no un DT nuevo: no se afirma el cambio
    (DT-DISCREPANCIA ya avisa cuando la prensa dice otro)."""
    resto = onces[onces.index(anterior) + 1:]
    if len(onces) < DT_HISTORIAL and team_id:
        try:
            mas = _onces_previos(team_id, fecha, DT_HISTORIAL)
        except Exception:  # noqa: BLE001 — sin la base (tests, demo) se mira solo lo que vino
            mas = []
        if len(mas) > len(onces):
            ya = {o.get("fecha") for o in onces}
            resto = resto + [o for o in mas if o.get("fecha") not in ya and o.get("fecha", "") < anterior.get("fecha", "")]
    from backend.analisis.parte import mismo_dt
    return any(o.get("entrenador") and mismo_dt(o["entrenador"], actual) for o in resto)


def cambio_dt_reciente(team_id: int, fecha: str, onces: list[dict], dt_base: dict | None = None) -> dict | None:
    """¿Cambió el entrenador en los DT_CAMBIO_DIAS previos al partido?
    (incidencia 593, Famalicão y Sport Boys: F1 salía calculado con los onces
    del DT anterior). Dos señales, de la más dura a la más blanda:
    1. En los onces mirados se sentaron dos DT distintos y el primer partido del
       actual es de la semana previa.
    2. El DT de la base no es el del último once y su llegada (`desde`) cae en
       esa semana: cambió después del último partido.
    Un DT que ya había dirigido antes del otro no debuta: vuelve (1249)."""
    from datetime import timedelta
    from backend.analisis.parte import mismo_dt
    try:
        limite = (datetime.strptime(fecha[:10], "%Y-%m-%d") - timedelta(days=DT_CAMBIO_DIAS)).strftime("%Y-%m-%d")
    except ValueError:
        return None
    con_dt = [o for o in onces if o.get("entrenador")]
    if con_dt:
        actual = con_dt[0]["entrenador"]
        primero = con_dt[0]["fecha"]
        # UN ONCE SIN DT EN MEDIO HACE INCIERTO EL DEBUT (incidencia 1037,
        # Llaneros: la hoja del 21/10 no trae entrenador, Sandoval ya dirigía
        # desde el 16/10 y el F1 salía «debutó el 26/10»): el debut pudo ser en
        # cualquiera de esos partidos; se toma el más viejo posible
        posible = primero
        for o in onces[onces.index(con_dt[0]) + 1:]:
            if not o.get("entrenador"):
                posible = o["fecha"]
                continue
            if not mismo_dt(o["entrenador"], actual):
                # UN PARTIDO SIN HOJA ENTRE LOS DOS DT TAMBIÉN HACE INCIERTO EL DEBUT
                # (17/11/2026, incidencia 1439, selecciones: Maldera dirige Ucrania desde
                # mayo y Hagi a Rumania desde abril, pero el primer once CAPTURADO con
                # ellos era de la semana y el TDE afirmaba «debutó el 14/11»). Si entre el
                # último once del anterior y el primero del actual el equipo jugó partidos
                # sin ficha, el debut pudo ser en cualquiera: se toma el más viejo
                hueco = _primero_sin_hoja(team_id, o["fecha"], posible)
                if hueco:
                    posible = min(posible, hueco)
                # …y si la base ya tiene a ESTE DT con una llegada anterior a la semana,
                # la llegada manda sobre la hoja
                base_desde = _desde_en_base(team_id, actual, dt_base)
                if base_desde and base_desde < limite:
                    posible = min(posible, base_desde)
                if posible >= limite and not _vuelve_al_banco(team_id, fecha, onces, o, actual):
                    return {"nuevo": actual, "anterior": o["entrenador"], "desde": primero,
                            "porque": f"{actual} debutó en el banco el {primero}, después de {o['entrenador']}"}
                break
            primero = posible = o["fecha"]
    if dt_base is None:
        try:
            from backend.analisis.parte import dt_de_base
            dt_base = dt_de_base(team_id)
        except Exception:  # noqa: BLE001 — sin DT en la base no hay segunda señal
            dt_base = None
    nombre, desde = (dt_base or {}).get("nombre") or "", str((dt_base or {}).get("desde") or "")[:10]
    if nombre and desde and limite <= desde <= fecha[:10] and (
            not con_dt or not mismo_dt(nombre, con_dt[0]["entrenador"])):
        return {"nuevo": nombre, "anterior": con_dt[0]["entrenador"] if con_dt else "", "desde": desde,
                "porque": f"{nombre} llegó el {desde} y no dirigió ninguno de los onces mirados"}
    return None


def f1_rotacion(team_id: int, fecha: str) -> dict:
    """Cuánto rotó el equipo en sus últimos 3 partidos.

    La rúbrica del skill es al revés de lo que sugiere la intuición: **0 rotados
    puntúa 1** (mismo once siempre = carga acumulada = más riesgo de echada) y
    3+ rotados puntúa 0. Aquí solo se cuenta; el sentido lo pone la rúbrica.
    """
    onces = _onces_previos(team_id, fecha)
    base = {"partidosMirados": len(onces), "ventana": VENTANA_F1,
            "definicion": "cambios de titulares entre onces consecutivos, promediados; "
                          "núcleo fijo = los que arrancaron en TODOS los partidos mirados"}
    cambio = cambio_dt_reciente(team_id, fecha, onces)
    if cambio:
        return {**base, "sinDato": True, "cambioDt": cambio,
                "porque": ("disciplina 30 del TDE: cambio de entrenador en los 7 días previos "
                           f"({cambio['porque']}); los onces que se mirarían son del hábito del DT "
                           "anterior. F1 y C2 van sin dato y el bloque F se apoya en un XI no confirmado")}
    if len(onces) < 2:
        return {**base, "sinDato": True,
                "porque": ("no hay dos onces titulares capturados antes de este partido: "
                           "la ficha se ingesta solo de los últimos partidos y aquí faltan"),
                "comoSeArregla": "corré `python -m backend.ingesta.ficha_partido`"}
    # los onces vienen del más nuevo al más viejo; los cambios se cuentan entre pares
    cambios = []
    for nuevo, viejo in zip(onces, onces[1:]):
        if not nuevo["ids"] or not viejo["ids"]:
            continue
        cambios.append(len(nuevo["ids"] - viejo["ids"]))
    if not cambios:
        return {**base, "sinDato": True,
                "porque": "las alineaciones capturadas no traen player_id: no se pueden cruzar"}
    prom = sum(cambios) / len(cambios)
    nucleo = set.intersection(*[o["ids"] for o in onces if o["ids"]])
    score = 1.0 if prom < 0.5 else (0.5 if prom < 3 else 0.0)
    return {
        **base,
        "cambiosPorFecha": cambios,
        "rotadosPromedio": round(prom, 2),
        "nucleoFijo": len(nucleo),
        "score": score,
        "lectura": ("mismo once: carga acumulada" if score == 1.0 else
                    "rotación parcial" if score == 0.5 else "rotación amplia: piernas frescas"),
        "onces": [{"fixtureId": o["fixtureId"], "fecha": o["fecha"], "titulares": len(o["ids"])}
                  for o in onces],
    }


# ── F2 · descanso y calendario, «dato del motor o no es dato» ────────────────

EXIGENCIA_DIAS = 5


def _semi_o_final(ronda: str) -> bool:
    """«Semi-finals», «Semifinal», «Final» (ida o vuelta); NO «Quarter-finals»
    ni «1/8-finals», que también traen la palabra."""
    r = (ronda or "").lower().strip()
    from backend.analisis.separacion_liga import equipos_de_ronda
    n = equipos_de_ronda(r)
    if n is not None:   # «1/2-finals» es la semifinal (1200)
        return n <= 4
    return "semi" in r or re.match(r"^(the )?finals?\b", r) is not None


def exigencia_proxima(team_id: int, contexto: dict) -> dict | None:
    """El próximo partido, si es de altísima exigencia y está a ≤ 5 días:
    clásico (el mismo etiquetador del calendario), eliminatoria internacional
    de octavos en adelante, o semifinal/final de copa nacional. None si no, o
    si no hay próximo en la base."""
    prox = (contexto.get("proximos") or [None])[0]
    if not prox or prox.get("diasDescanso") is None or prox["diasDescanso"] > EXIGENCIA_DIAS:
        return None
    f = saddb.query_one("sad", "SELECT league_id, league_season, league_round FROM fixtures WHERE id=?",
                        (prox["fixtureId"],))
    if not f:
        return None
    rival = prox.get("rival") or {}
    rival_id = rival.get("id") if isinstance(rival, dict) else None
    base = {"fixtureId": prox["fixtureId"], "fecha": prox.get("fecha"), "dias": prox["diasDescanso"],
            "rival": rival.get("nombre") if isinstance(rival, dict) else rival}
    ronda = (f["league_round"] or "").lower()
    if prox.get("esInternacional"):
        from backend.analisis.parte import es_fase_decisiva
        if es_fase_decisiva(ronda):
            return {**base, "motivo": f"eliminatoria internacional ({f['league_round']}) ante {base['rival']}"}
    # semifinal o final de copa nacional (24/10/2026, incidencia 435, decisión del
    # usuario): quien tiene semis de Copa del Rey el miércoles rota como quien
    # tiene octavos de Champions. Las rondas anteriores no: ahí los grandes rotan.
    if _semi_o_final(ronda):
        from backend.analisis import escala
        if escala.es_copa(f["league_id"]):
            # el motivo nombra el torneo (incidencia 1287: la Supercopa Argentina
            # salía «Final de copa nacional», como si fuera la de la Copa Argentina)
            try:
                _l = saddb.query_one("sad", "SELECT name FROM leagues WHERE id=?", (f["league_id"],))
                torneo = (dict(_l).get("name") if _l else "") or ""
            except Exception:  # noqa: BLE001 — sin la tabla de ligas: el motivo genérico
                torneo = ""
            return {**base, "motivo": f"{f['league_round']} de {torneo or 'copa nacional'} ante {base['rival']}"}
    if rival_id:
        from backend import calendario as cal
        et = cal.etiquetas_de_rival(rival_id, not prox.get("esLocal"), f["league_id"], f["league_season"],
                                    str(prox.get("fecha") or "")[:10], cal._ciudad(team_id), equipo_id=team_id)
        cl = next((e for e in et if e["codigo"] == "CLASICO"), None)
        if cl:
            return {**base, "motivo": f"clásico ante {base['rival']} ({cl['dato']})"}
    return None


def f2_calendario(team_id: int, fecha: str, contexto: dict) -> dict:
    """Descanso antes, exigencia después. Lo que el motor ya sabe.

    El viaje y la altitud NO están en nuestra base, y son parte de la rúbrica:
    por eso esto devuelve un PISO y dice qué podría subirlo. Un score cerrado
    aquí sería inventar la mitad que falta.
    """
    from backend import jugadores as jug
    cong = jug._congestion(team_id, fecha)
    dias = cong.get("diasDescanso")
    senal = contexto.get("senalCalendario") or ""
    if cong.get("sinLigaEnLaBase"):
        # la base solo ve su copa (1357, Anaitasuna «38 días»): sin dato, con el motivo
        piso, porque = None, cong["sinLigaEnLaBase"]
        dias = None
    elif dias is not None and dias > F2_DESCANSO_MAX_DIAS:
        piso, porque = None, (f"el último partido oficial del equipo en nuestra base es de hace {dias} días: "
                              "su liga no está en la base (lo que jugó entre medio no se ve); descanso "
                              "desconocido, va de la prensa")
        cong = {**cong, "ultimoOficialHaceDias": dias}
        dias = None
    elif dias is None:
        piso, porque = None, "no hay partido anterior en nuestra base: descanso desconocido"
    elif dias <= 3:
        piso, porque = 1.0, f"{dias} días de descanso (≤3 es el tramo alto de la rúbrica)"
    elif dias <= 5:
        piso, porque = 0.5, f"{dias} días de descanso (4-5 es el tramo medio)"
    elif senal == "duro":
        piso, porque = 0.5, f"{dias} días de descanso, pero el próximo viene marcado duro"
    else:
        piso, porque = 0.0, f"{dias} días de descanso y el próximo no aprieta"
    # «PRÓXIMO PARTIDO DE ALTÍSIMA EXIGENCIA» (la rúbrica F2 = 1, INDICE_IE.md;
    # incidencia 339, decisión del usuario 22/10/2026): Galatasaray con el
    # derbi ante Fenerbahçe a 5 días quedó en 0.5 porque el backend solo miraba
    # el descanso. Lo que la base sabe decir de «altísima exigencia»: un
    # clásico, una eliminatoria internacional de octavos en adelante o una
    # semifinal/final de copa nacional (435), a 5 días o menos. Lo demás (una final de liga, un rival directo) sigue a mano.
    exig = exigencia_proxima(team_id, contexto)
    if exig and (piso is None or piso < 1.0):
        piso, porque = 1.0, (f"{porque}; y el próximo es de altísima exigencia: {exig['motivo']} "
                             f"a {exig['dias']} días (la rúbrica lo pone en 1)")
    return {
        "diasDescanso": dias,
        **({"ultimoOficialHaceDias": cong["ultimoOficialHaceDias"]} if cong.get("ultimoOficialHaceDias") else {}),
        **({"sinLigaEnLaBase": cong["sinLigaEnLaBase"]} if cong.get("sinLigaEnLaBase") else {}),
        "partidos21d": cong.get("partidos21d"),
        "senalCalendario": senal,
        "recuperabilidad": contexto.get("recuperabilidad"),
        "proximos": contexto.get("proximos") or [],
        "scorePiso": piso,
        "porque": porque,
        "exigenciaProxima": exig,
        "puedeSubir": "viaje largo, cambio de altitud, calor extremo o un próximo partido de "
                      "altísima exigencia que la base no reconoce (rival directo, final de liga) — NO "
                      "están en nuestra base: F2 NO se sube a mano (TDE disciplina 21, decisión del "
                      "usuario del 10/11/2026); van a la caja de sensibilidad como el otro extremo, con su fuente",
    }


# ── P1a · el input inviolable ───────────────────────────────────────────────

def _amistosos_en_la_forma(team_id: int, fecha: str, cuantos: int = 5) -> dict:
    """La prohibición 3 del backtest: que la tira de 5 no sean amistosos. Sin
    los del homónimo: Nacional contaba un 2-2 de Copa Perú como liga (1371)."""
    from backend.partido_ajeno import sql_fuera
    ajeno, p_ajeno = sql_fuera(team_id)
    filas = saddb.query(
        "sad",
        f"""SELECT l.name AS liga FROM fixtures f JOIN leagues l ON l.id=f.league_id
            WHERE (f.home_team_id=? OR f.away_team_id=?) AND f.date < ? AND {_FIN}{ajeno}
            ORDER BY f.date DESC LIMIT ?""",
        (team_id, team_id, fecha, *p_ajeno, cuantos),
    )
    nombres = [str(f["liga"] or "") for f in filas]
    amistosos = [n for n in nombres if "friendl" in n.lower() or "amistoso" in n.lower()]
    return {"mirados": len(nombres), "amistosos": len(amistosos), "ligas": nombres}


def p1a_protector(mu_a, mu_b, forma_a: dict, forma_b: dict) -> dict:
    """Quién tiene algo que proteger, por μ del partido y nada más.

    El skill lo llama input inviolable y prohíbe dos atajos: derivarlo del gap
    (o del gap diferencial) y corregir μ por localía a mano. Las dos cosas se
    respetan aquí simplemente no haciéndolas: μ ya trae la localía dentro.
    """
    if mu_a is None or mu_b is None:
        return {"sinDato": True,
                "porque": "sin μ del partido no hay P1a, y sin P1a el bloque P se topa en 0.5 "
                          "por la compuerta 1"}
    margen = round(abs(mu_a - mu_b), 4)
    favorito = "a" if mu_a > mu_b else ("b" if mu_b > mu_a else "")
    if margen > UMBRAL_PROTECTOR and favorito:
        score = {favorito: 1.0, ("b" if favorito == "a" else "a"): 0.0}
        lectura = f"protector claro: {favorito} por {margen:.2f} sobre el umbral de {UMBRAL_PROTECTOR}"
    else:
        score = {"a": 0.5, "b": 0.5}
        lectura = (f"parejos: {margen:.2f} dentro del umbral de {UMBRAL_PROTECTOR}; "
                   "ningún protector declarado")
    avisos = []
    for lado, f in (("a", forma_a), ("b", forma_b)):
        if f.get("amistosos"):
            avisos.append(f"lado {lado}: {f['amistosos']} de {f['mirados']} partidos de la forma "
                          "son amistosos — el skill prohíbe puntuar P con esa tira")
    return {
        "muPartido": {"a": mu_a, "b": mu_b},
        "margen": margen,
        "umbral": UMBRAL_PROTECTOR,
        "favorito": favorito,
        "score": score,
        "modo": "PRE",
        "lectura": lectura,
        "formaMirada": {"a": forma_a, "b": forma_b},
        "avisos": avisos,
        "puedeBajar": "«necesita ganar» lleva P1a a 0 y eso NO sale de la base: si el equipo "
                      "está obligado por tabla o por torneo, bajalo a mano",
        "compuerta1": "si P1a queda en 0, el bloque P entero se topa en 0.5",
    }


# ── lo que el backend NO puede poner, y por qué ─────────────────────────────

NO_CALCULABLES = [
    {"indicador": "F3", "porque": "pide impacto documentado desde el banco en la temporada "
                                  "en curso; la ficha se ingesta solo de los últimos partidos"},
    {"indicador": "F4", "porque": "costo energético del modelo: pide PPDA o tracking, que no "
                                  "tenemos ni podemos derivar de las stats por partido"},
    {"indicador": "C1", "porque": "bloque bajo ENSAYADO y probado bajo presión; la formación "
                                  "dominante es un proxy débil y la clase «no probado» sale "
                                  "del checklist del DTP"},
    {"indicador": "C2", "porque": "coordinación línea-volantes: lectura táctica"},
    {"indicador": "C3", "porque": "ventajas de un gol sostenidas en la temporada; haría falta "
                                  "la ficha de eventos de toda la temporada, no de los últimos"},
    {"indicador": "P1b", "porque": "coste percibido de perder: juicio de contexto"},
    {"indicador": "P1c", "porque": "riesgo de descenso Y de cese; falta la tabla de promedios "
                                   "y un criterio de cese que no sea retrospectivo"},
    {"indicador": "P2", "porque": "D3 del EFE: lo escribe quien puntúa la rúbrica"},
    {"indicador": "P3", "porque": "relevancia asimétrica: juicio"},
    {"indicador": "P4", "porque": "contexto extra-cancha: es investigación, no cálculo"},
    {"indicador": "S1", "porque": "faltas por partido y jugadores al límite SÍ están en bruto, "
                                  "pero nadie los agrega todavía"},
    {"indicador": "S2", "porque": "patrón de cambios defensivos del DT: los cambios con minuto "
                                  "están en bruto, falta clasificar el perfil del que entra"},
    {"indicador": "S3", "porque": "si el rival supera la primera línea: pide PPDA"},
    {"indicador": "SOB1", "porque": "obligación de ir a buscarlo: mismo material que P1c"},
    {"indicador": "SOB2", "porque": "rest defense; se hereda del M2 del DTP"},
    {"indicador": "SOB3", "porque": "transición del rival: lectura del DTP"},
]


def ficha(fixture_id: int) -> dict | None:
    """Todo lo del TDE que sale de nuestra base, con lo que falta declarado."""
    fx = _fixture(fixture_id)
    if not fx:
        return None
    from backend import app as sad          # tardío: app importa esta capa

    fecha = sad.iso(fx["date"])
    ctx = {}
    for lado, tid in (("a", fx["home_team_id"]), ("b", fx["away_team_id"])):
        g = sad.gap_equipo(tid, fecha)
        g.update(sad.contexto_calendario(tid, fx, g))
        ctx[lado] = g

    p1a = p1a_protector(
        ctx["a"].get("muPartido"), ctx["b"].get("muPartido"),
        _amistosos_en_la_forma(fx["home_team_id"], fecha),
        _amistosos_en_la_forma(fx["away_team_id"], fecha),
    )
    f1 = {l: f1_rotacion(t, fecha) for l, t in
          (("a", fx["home_team_id"]), ("b", fx["away_team_id"]))}
    f2 = {l: f2_calendario(t, fecha, ctx[l]) for l, t in
          (("a", fx["home_team_id"]), ("b", fx["away_team_id"]))}

    # P1a CON LA MARCA DE ESCALA (incidencia 294, Aston Villa–Viking): μ cruza
    # niveles de bases distintas y el protector puede ser un artefacto de la
    # escala. El P1a no se toca —es input inviolable—: se dice.
    fiab = sad.fiabilidad_mu_fixture(fx)
    if fiab.get("escala") and not p1a.get("sinDato"):
        p1a["escala"] = fiab["escala"]
        p1a["avisos"].append(f"escala distinta ({fiab['escala']}): μ cruza niveles de bases distintas "
                             "(alerta ESCALA-LIGAS) y el protector puede salir de la escala, no del partido; "
                             "el P1a se deja como está y se lee con esa reserva")

    # UN NIVEL POR DEFECTO NO ES DATO (10/11/2026, incidencia 1366, Copa del Rey
    # R128): con menos de 20 partidos el motor le pone 0,5 a todos, y la μ que
    # sale de ahí daba «protector claro» como input inviolable (44 % al local de
    # categoría inferior, 0,5 y 0,5 de 2 y 4 partidos). μ no se toca: P1a no se
    # afirma sobre ella y pasa a `noCalculables` con el motivo.
    from backend.analisis.ventana_nivel import nivel_por_defecto
    por_defecto = {l: m for l, t in (("a", fx["home_team_id"]), ("b", fx["away_team_id"]))
                   if (m := nivel_por_defecto(t, fecha))}
    no_calc = NO_CALCULABLES
    if por_defecto:
        porque = ("nivel por defecto: μ no es dato (" + "; ".join(
            f"{fx['home_name'] if l == 'a' else fx['away_name']}: {m}" for l, m in por_defecto.items())
            + "); P1a va de la lectura del partido, no del motor")
        p1a = {"sinDato": True, "porque": porque, "nivelPorDefecto": por_defecto,
               "muPartido": p1a.get("muPartido"),
               "compuerta1": "si P1a queda en 0, el bloque P entero se topa en 0.5"}
        no_calc = [{"indicador": "P1a", "porque": porque}, *NO_CALCULABLES]

    # NIVEL DE DATO, declarado. El skill pide A/B/C y el A es imposible para
    # nosotros: no hay tracking. Decirlo es más honesto que dejar el campo.
    con_once = all(not f1[l].get("sinDato") for l in LADOS)
    nivel_dato = "B" if con_once else "C"
    return {
        "fixtureId": fixture_id,
        "partido": {"equipoA": fx["home_name"], "equipoB": fx["away_name"],
                    "fecha": (fx["date"] or "")[:10]},
        "p1a": p1a,
        "f1": f1,
        "f2": f2,
        "fiabilidadMu": fiab,
        "nivelDeDato": nivel_dato,
        "notaNivelDeDato": ("nivel A (tracking: altura de línea, PPDA, distancia entre líneas) "
                            "es imposible con nuestras fuentes; esto es lo que hay"
                            + ("" if con_once else " — y sin onces capturados baja a C")),
        "noCalculables": no_calc,
        "referencias": {"ventajaPorMinuto": ventaja_por_minuto(fecha),
                        # la fuerza, antes de escribir la rama (TDE v0.1.27 punto 2, 17/11/2026)
                        "ventajaPorFuerza": _ventaja_por_fuerza(fixture_id)},
        "nota": "esto NO es el IE. Son los insumos que el skill manda tomar del motor "
                "(P1a es input inviolable; F2 es dato del motor o no es dato) más F1, "
                "que sale de las alineaciones ya ingestadas. El resto lo escribe quien analiza.",
    }


def _ventaja_por_fuerza(fixture_id: int) -> dict:
    from backend.analisis.desconfianza import de_fixture
    try:
        return de_fixture(fixture_id)
    except Exception as e:  # noqa: BLE001 — sin la referencia los insumos siguen sirviendo; se dice por qué
        return {"a": None, "b": None, "sinCuota": True, "error": f"no se pudo calcular: {e}"}


# ── referencia: la ventaja según el minuto del primer gol (TDE v0.1.24) ─────
# Disciplina 66: con la ventaja manda el minuto, no el IE. En la cohorte c3
# (253 casos) el que marcó primero hasta el 30' no perdió ~79 % y desde el 31'
# ~91-100 %, y el IE del que iba adelante no separó (31-41 % se le escapó en
# los tres tramos). Lo que está en la base se calcula y no se le pide al
# modelo: la tabla sale de los goles con minuto de las fichas ANTERIORES al
# partido. Es REFERENCIA, no peso (disciplina 14 del TDE).
TRAMOS_PRIMER_GOL = (("≤15'", 0, 15), ("16-30'", 16, 30), ("31-45+'", 31, 45),
                     ("46-60'", 46, 60), ("61-75'", 61, 75), ("76'+", 76, 200))
_VENTAJA_CACHE: dict = {}


def ventaja_por_minuto(antes_de: str) -> dict:
    """Del que marcó primero, cuántas veces no perdió y cuántas ganó (a los
    90'), por el minuto de ese gol. Solo partidos terminados con ficha de
    eventos y fecha ANTERIOR a `antes_de` (el día del partido). Un gol del
    añadido cae en el tiempo al que se sumó; la prórroga no cuenta."""
    dia = (antes_de or "")[:10]
    if dia in _VENTAJA_CACHE:
        return _VENTAJA_CACHE[dia]
    try:
        filas = saddb.query(
            "sad",
            "SELECT e.fixture_id, e.minuto, e.extra, e.detalle, e.equipo_id, f.home_team_id, "
            "COALESCE(f.fulltime_home, f.goals_home) AS gl, COALESCE(f.fulltime_away, f.goals_away) AS gv "
            "FROM fixture_eventos e JOIN fixtures f ON f.id=e.fixture_id "
            f"WHERE e.tipo='Goal' AND f.date < ? AND {_FIN.replace('status_', 'f.status_')} "
            "ORDER BY e.fixture_id, e.minuto, e.id",
            (dia,),
        )
    except Exception:  # noqa: BLE001 — base sin eventos: se dice, no se inventa
        filas = []
    primeros: dict = {}
    for f in filas:
        if f["fixture_id"] in primeros or "missed" in (f["detalle"] or "").lower():
            continue
        extra = f["extra"] or 0
        reloj = (f["minuto"] or 0) - extra
        if reloj > 90 or f["gl"] is None or f["gv"] is None:
            continue   # prórroga, o sin marcador
        de_local = f["equipo_id"] == f["home_team_id"]
        propios, ajenos = (f["gl"], f["gv"]) if de_local else (f["gv"], f["gl"])
        primeros[f["fixture_id"]] = (reloj, propios, ajenos)
    from backend.analisis.lecciones import intervalo_wilson
    tramos = []
    for nombre, desde, hasta in TRAMOS_PRIMER_GOL:
        sel = [p for p in primeros.values() if desde <= p[0] <= hasta]
        n = len(sel)
        no_pierde = sum(1 for _, a, b in sel if a >= b)
        gana = sum(1 for _, a, b in sel if a > b)
        tramos.append({"tramo": nombre, "n": n, "noPierde": no_pierde, "gana": gana,
                       "tasaNoPierde": round(no_pierde / n, 3) if n else None,
                       "intervaloNoPierde": intervalo_wilson(no_pierde, n) if n else None,
                       "tasaGana": round(gana / n, 3) if n else None})
    out = {"partidos": len(primeros), "antesDe": dia, "tramos": tramos,
           "nota": "el que marcó primero: no pierde y gana a los 90', por el minuto de ese gol, sobre los "
                   "partidos con ficha de eventos anteriores a este. REFERENCIA de la base (TDE v0.1.24, "
                   "disciplina 66), no un peso: la ventana y el IE se siguen escribiendo y puntuando"}
    if len(_VENTAJA_CACHE) > 64:
        _VENTAJA_CACHE.clear()
    _VENTAJA_CACHE[dia] = out
    return out


# ── la aritmética del IE y del ISE ──────────────────────────────────────────
# La fórmula se verificó contra el registro del skill: reproduce 30 de 33 casos
# con ≤0.06 de diferencia. Los tres que desvían (TDE-001, 003, 004) son los más
# viejos y los tres son `por_resultado`, de antes de que el esquema se asentara.
# Calcular esto en el backend no es una opinión sobre el método: es quitarle al
# que analiza una cuenta que se puede equivocar y unas compuertas que se pueden
# olvidar.

PESOS_BLOQUE = {"F": 3.0, "C": 2.0, "P": 2.0, "S": 1.5}
DIVISOR_IE = 8.5
# esquema 6: es el que declara el propio registro de casos (columna `esquema_P`,
# con su columna `IE_recomputado_esquema6` para reexpresar los viejos). La línea
# de SKILL.md que dice «P tiene 5 desde v0.1.1» quedó vieja cuando entró P1c.
INDICADORES = {
    "F": ("F1", "F2", "F3", "F4"),
    "C": ("C1", "C2", "C3"),
    "P": ("P1a", "P1b", "P1c", "P2", "P3", "P4"),
    "S": ("S1", "S2", "S3"),
}
INDICADORES_ISE = ("SOB1", "SOB2", "SOB3")

BANDAS_ECHADA = ((3.0, 10, 25), (5.0, 25, 45), (7.0, 45, 70), (99.0, 70, 90))
BANDAS_SOBRE = ((3.0, 10, 25), (5.0, 25, 45), (7.0, 45, 70), (99.0, 70, 90))

# Lo que el registro observó de verdad. Viaja con el índice a propósito: el
# propio skill declara su escala sobreestimada (disciplina 20) y un 5.0 leído
# como «55%» es el error que esto evita.
#
# SE CALCULÓ MAL UNA VEZ. La primera versión promedió los 21 casos ciegos y
# cerrados SIN excluir los `rama_abandonada`, que las disciplinas 24, 27 y 31
# sacan de toda métrica de frecuencia. Uno de los dos «positivos» era TDE-030,
# cuya propia lección dice «Excluida de toda metrica de frecuencia» y cuyo
# se_echo es «repliegue voluntario sostenido desde el 25» — que por la
# definición del skill no es una echada sino un bloque bajo ejecutado. Con el
# filtro puesto el resultado no se suaviza: se endurece.
#
# Se recalcula con `python3 scripts/calibrar-tde.py`, que además compara contra
# estos números y falla si se desalinean. Un número de calibración escrito a
# mano se vuelve a equivocar.
CALIBRACION = {
    "filtro": "ciega + modo_evaluacion=PRE + cerrado, EXCLUYENDO clase_caso=rama_abandonada "
              "(disciplinas 24, 27 y 31) Y modo=RETRO",
    "porQueRetro": "hay DOS columnas de modo. `modo_evaluacion` dice con qué escala se puntuó "
                   "P1a; `modo` dice CUÁNDO se escribió el análisis. Un RETRO se puntuó con el "
                   "partido jugado: `seleccion=ciega` garantiza que el caso no se eligió porque "
                   "pasara algo, no que se puntuara a ciegas.",
    "casosComputables": 8,
    "seEcharon": 1,
    "tasaObservada": 12.5,
    "ieMedio": 5.18,
    "porBanda": {"3-5": {"n": 5, "positivos": 1}, "5-7": {"n": 1, "positivos": 0},
                 "7-8.5": {"n": 2, "positivos": 0}},
    "positivosEnEsquemaVigente": 0,
    "brier": 0.3051,
    "brierTasaBase": 0.1094,
    "pMediaDeclarada": 48.9,
    "brierNota": "predecir SIEMPRE la tasa base saca 0.1094, así que hoy las probabilidades del "
                 "módulo restan en vez de sumar (skill −1.79). Lo robusto es la brecha: 48.9% "
                 "declarado contra 12.5% observado, unas CUATRO veces. El skill score con un "
                 "solo positivo es ruidoso.",
    # LA PRUEBA DE QUE EL FILTRO RETRO NO ES UN CAPRICHO. La vía 2 tiene
    # positivos de sobra, así que ahí el skill score sí es legible: con los
    # RETRO adentro el ISE «predice» (+0.36) y sin ellos no (−0.60). Eso no es
    # señal, es la firma de la contaminación. Sin este filtro el módulo se
    # autoacredita una capacidad predictiva que no tiene.
    "firmaDeContaminacion": {
        "via2ConRetro": {"n": 14, "skill": 0.36},
        "via2SinRetro": {"n": 6, "skill": -0.60},
        "lectura": "el ISE solo parece predecir en las filas puntuadas DESPUÉS del partido",
    },
    # LAS DOS VÍAS FALLAN EN DIRECCIONES OPUESTAS: la 1 sobreestima (48.9 vs
    # 12.5) y la 2 subestima (50.0 vs 83.3). No hay factor de corrección global
    # posible; corregir una rompería la otra. Es el argumento que cierra
    # cualquier intento de recalibrar sobre esta muestra.
    "direccionesOpuestas": {"via1": "sobreestima ~4×", "via2": "subestima"},
    "nota": "la escala del IE NO ordena el riesgo hoy: el único positivo ciego computable "
            "(TDE-005) cae en la banda MÁS BAJA y las dos bandas altas tienen cero. Y está "
            "medido con el esquema viejo, así que en el esquema vigente de 6 no hay ni un "
            "positivo. La banda que el IE anuncia no es la frecuencia con que pasó.",
    "registro": "docs/skills/teorema-del-echado/assets/casos/registro.csv, 35 filas "
                "(TDE-001…048), en la versión CANONIZADA que mandó el autor del skill. "
                "El disco del skill sigue SIN canonizar (está montado read-only), así que "
                "esta copia es la buena. Ninguna columna de números ni de lecciones se tocó.",
    "recalcular": "python3 scripts/calibrar-tde.py",
}

# LAS TABLAS DE PROBABILIDAD ESTÁN SUSPENDIDAS, y con ellas el riesgo
# compuesto —que es su producto literal (p_echada × p_fractura × p_gol) y por
# eso hereda la inflación entera—. Se publica el índice, su banda ORDINAL, el
# tipo modal, la ventana y las compuertas; no se publica probabilidad.
TABLAS_SUSPENDIDAS = {
    "desde": "hallazgo de calibración sobre el registro de 35 casos",
    "que": ("IE → P(echada), ISE → P(sobreexposición) y `riesgo_compuesto`, "
            "que es el producto de las tres"),
    "porque": "vía 1 declara 48.9% y observa 12.5% (n=8); vía 2 declara 50.0% y observa "
              "83.3% (n=6). Fallan en direcciones OPUESTAS, así que no hay corrección "
              "global, y con estos N recalibrar sería ajustar a ruido",
    "seReactivanCon": "las tres condiciones del alta del semáforo, que son las mismas",
    "seSiguePublicando": ["ie", "ise", "banda ordinal", "tipo modal", "ventana",
                          "compuertas operadas", "indicadores que sostienen la banda"],
}


# Cuándo se puede poner semáforo. Las tres a la vez, y la (c) es la que hace el
# trabajo: sin ella, dentro de tres casos alguien cumple (a) y (b) mezclando
# reglas de puntuación distintas.
ALTA_DEL_SEMAFORO = {
    "a": "N ≥ 5 echadas observadas con selección ciega Y EXPRESADAS EN EL ESQUEMA VIGENTE "
         "de 6 indicadores (mismo umbral binding que gobierna la revisión de pesos)",
    "b": "al menos 2 de esos positivos FUERA de la banda 3-5: un semáforo afirma "
         "ordenamiento, y un ordenamiento sin positivos arriba no es testeable",
    "c": "ningún positivo COMPUTABLE fuera del esquema vigente. Un positivo `bloqueado` "
         "—reexpresable, pendiente de una decisión— sí lo bloquea; uno `pre_rubrica` no, "
         "porque no se puede arreglar: sale del conteo de (a) en vez de trabar la (c)",
    "hoy": "0 positivos que cuenten. El único positivo ciego computable del registro "
           "(TDE-005) es `pre_rubrica` / `sin_esquema` y queda fuera del conteo "
           "→ (a) no, (b) no, (c) sí",
    # POR QUÉ LA (c) CAMBIÓ. Antes decía «todos los positivos en el esquema
    # vigente», y con una fila estructuralmente inexpresable eso equivalía a
    # NUNCA: bastaba TDE-005 para tumbarla, y TDE-005 no se puede arreglar ni
    # con todo el trabajo del mundo. Una condición de calidad que no se puede
    # satisfacer deja de ser una condición: es un candado. Ahora el semáforo
    # puede levantarse con cinco positivos limpios nuevos.
    "porQuePreRubricaNoBloquea": "sus bloques no son promedios posibles de indicadores "
                                 "0/0.5/1 con ningún denominador: se puntuaron con escala "
                                 "continua, así que no hay P1a…P4 que reexpresar. No es "
                                 "información perdida, es información que nunca existió",
    "comoSeLeeLaC": "de la columna `estado_recomputo_esq6` del registro. Reparto: hecho 15 · "
                    "hecho_sin_procedencia 1 · no_requiere 10 · bloqueado 3 (TDE-007, 008, "
                    "009) · pre_rubrica 6 (TDE-001…006). Y `esquema_P` queda en tres valores: "
                    "sin_esquema 5 (TDE-001…005) · 4ind 6 · 6ind 24 — `4ind_o_5ind` "
                    "desapareció porque k=5 está aritméticamente excluido en todas las que "
                    "lo llevaban",
}


# Los cuatro tramos del IE, SIN su probabilidad. El tramo sigue sirviendo para
# ordenar y para hablar; lo que se retiró es el número que decía cuántas veces
# de cada cien pasa, porque ese número está medido y está inflado.
ORDINAL = ((3.0, "bajo"), (5.0, "medio-bajo"), (7.0, "medio-alto"), (99.0, "alto"))


def _ordinal(valor: float) -> dict:
    for tope, etiqueta in ORDINAL:
        if valor < tope:
            return {"tramo": etiqueta,
                    "nota": "tramo ordinal, no probabilidad: la tabla está suspendida"}
    return {"tramo": "alto", "nota": "tramo ordinal, no probabilidad"}


def _banda(valor: float, tabla) -> dict:
    for tope, lo, hi in tabla:
        if valor < tope:
            return {"min": lo, "max": hi, "texto": f"{lo}-{hi}%"}
    return {"min": 70, "max": 90, "texto": "70-90%"}


def _promedio(ind: dict, claves) -> tuple[float | None, list[str]]:
    vals = [ind[k] for k in claves if ind.get(k) is not None]
    return (sum(vals) / len(vals), [k for k in claves if ind.get(k) is not None]) if vals else (None, [])


def _cobertura(ind: dict) -> dict:
    """Cuánto del índice es dato y cuánto es denominador chico.

    El TDE promedia sobre los indicadores PRESENTES, así que un bloque con un
    solo indicador en 1 vale lo mismo que uno con cuatro en 1 — y con el peso
    ×3 del bloque F eso dispara el índice. Es el mismo hueco que en el EFE tira
    el porcentaje al piso, leído al revés.
    """
    por_bloque = {l: sum(1 for k in ks if ind.get(k) is not None)
                  for l, ks in INDICADORES.items()}
    usados = sum(por_bloque.values())
    nominales = sum(len(v) for v in INDICADORES.values())
    return {
        "usados": usados, "nominales": nominales,
        "porBloque": {l: f"{por_bloque[l]} de {len(INDICADORES[l])}" for l in INDICADORES},
        "nota": ("cobertura completa" if usados == nominales else
                 "el índice se promedió sobre los indicadores PRESENTES: con pocos, un "
                 "valor alto pesa como si fuera todo el bloque. No es más riesgo, es "
                 "menos dato"),
    }


def indice(ind: dict) -> dict:
    """IE, ISE y sus bandas (ver `_indice`). SIN IE NO QUIERE DECIR SIN ISE: el
    ISE sale de SOB1-3 y no depende de ningún bloque del IE, y el skill manda
    emitirlo SIEMPRE (disciplina 8). Rennes–Auxerre (11/10/2026) tenía los tres
    SOB y el ISE salía null porque al IE le faltaba el bloque S."""
    out = _indice(ind)
    if out.get("sinDato") and out.get("ise") is None:
        limpio = {k: (None if v is None else float(v)) for k, v in (ind or {}).items()}
        ise, usados = _promedio(limpio, INDICADORES_ISE)
        if ise is not None:
            out["ise"] = round(ise * 10, 2)
            out["iseIndicadores"] = usados
            out["bandaOrdinalIse"] = _ordinal(out["ise"])
    return out


def _indice(ind: dict) -> dict:
    """IE, ISE y sus bandas, con TODAS las compuertas declaradas.

    `ind` trae los indicadores en 0 / 0.5 / 1 (o ausentes si no hay dato). Lo
    que devuelve no es solo el número: es qué compuerta operó y sobre qué, que
    el skill obliga a declarar aunque no cambie el resultado.
    """
    ind = {k: (None if v is None else float(v)) for k, v in (ind or {}).items()}
    operadas: list[str] = []

    # Disciplina 21: F2 es dato del motor o el bloque F entero es sin dato.
    if ind.get("F2") is None:
        return {"sinDato": True, "bloque": "F",
                "porque": "F2 (descanso y calendario) no tiene dato del motor, y el skill "
                          "manda declarar el bloque F entero sin dato (Disciplina 21)",
                "comoSeArregla": "GET /analisis/cowork/tde/{fixtureId} trae F2 calculado",
                "cobertura": _cobertura(ind), "calibracion": CALIBRACION}

    # COMPUERTA 2 — C1 sobre S2: S2 solo puede valer 1 con repliegue documentado
    if ind.get("C1") is not None and ind["C1"] < 1 and ind.get("S2") is not None:
        if ind["S2"] > 0.5:
            ind["S2"] = 0.5
            operadas.append("compuerta 2 (C1<1 → S2 topado en 0.5)")
        else:
            operadas.append("compuerta 2 (C1<1) ACTIVA: el tope 0.5 no mueve el número, "
                            f"S2 ya valía {ind['S2']:.2f}")
    # regla n/a de S3: bloque medio o bajo por diseño
    claves_s = INDICADORES["S"]
    if ind.get("F4") == 0 and ind.get("C1") == 0:
        claves_s = ("S1", "S2")
        operadas.append("S3 marcado n/a (F4=0 ∧ C1=0): S promedia solo S1 y S2")

    bloques, usados = {}, {}
    for letra in ("F", "C", "P"):
        bloques[letra], usados[letra] = _promedio(ind, INDICADORES[letra])
    bloques["S"], usados["S"] = _promedio(ind, claves_s)
    # EL CRUDO SE GUARDA ANTES DE TOCAR NADA. Las reglas de piso y las
    # compuertas transforman el promedio, y si solo se publica el resultado
    # nadie puede ver qué hizo cada una. Un caso del registro (TDE-026) declara
    # una compuerta «sin efecto numérico» sobre un promedio que sí bajaba: con
    # el crudo al lado, eso se ve en vez de discutirse.
    crudos = dict(bloques)
    # TODA REDUCCIÓN DE DENOMINADOR SE DECLARA, EN CUALQUIER BLOQUE. La
    # obligación existía solo para P1a sin motor y por eso pasaron dos casos con
    # el bloque F promediado sobre tres sin decirlo. Un denominador reducido y
    # callado es indetectable salvo haciendo aritmética sobre el valor.
    nominal = {"F": 4, "C": 3, "P": 6, "S": len(claves_s)}
    for letra in ("F", "C", "P", "S"):
        if usados[letra] and len(usados[letra]) < nominal[letra]:
            faltan_ind = [k for k in (INDICADORES[letra] if letra != "S" else claves_s)
                          if k not in usados[letra]]
            operadas.append(f"bloque {letra} promediado sobre {len(usados[letra])} de "
                            f"{nominal[letra]}: sin dato en {', '.join(faltan_ind)}")

    # regla especial F
    # UNA COMPUERTA QUE SE ACTIVA SE DECLARA AUNQUE NO MUEVA EL NÚMERO. La
    # condición se cumplió: que el promedio ya estuviera por debajo del tope es
    # una casualidad del caso, no una razón para callarla. Quien audite el
    # índice tiene que poder ver que la regla corrió, no deducirlo.
    if ind.get("F1") == 1 and ind.get("F3") == 1 and bloques["F"] is not None:
        if bloques["F"] < 0.75:
            bloques["F"] = 0.75
            operadas.append("regla especial F (F1=1 ∧ F3=1 → F ≥ 0.75)")
        else:
            operadas.append("regla especial F (F1=1 ∧ F3=1) ACTIVA: el piso 0.75 no mueve el "
                            f"número, F ya valía {bloques['F']:.2f}")
    # tope del bloque C
    if ind.get("C3") == 1 and bloques["C"] is not None:
        if bloques["C"] < 0.60:
            bloques["C"] = 0.60
            operadas.append("tope del bloque C (C3=1 → C ≥ 0.60)")
        else:
            operadas.append("tope del bloque C (C3=1) ACTIVO: el piso 0.60 no mueve el número, "
                            f"C ya valía {bloques['C']:.2f}")
    # COMPUERTA 1 — sin protector no hay echada psicológica. El tope se aplica
    # DESPUÉS del promedio, nunca antes: si no, el 0 de P1a entra dos veces.
    if ind.get("P1a") == 0 and bloques["P"] is not None:
        if bloques["P"] > 0.5:
            bloques["P"] = 0.5
            operadas.append("compuerta 1 (P1a=0 → bloque P topado en 0.5, después del promedio)")
        else:
            operadas.append("compuerta 1 (P1a=0) ACTIVA: el tope 0.5 no mueve el número, "
                            f"el promedio de P ya era {bloques['P']:.2f}")

    # SIN BLOQUE S, EL IE SE CALCULA SOBRE F, C Y P Y SE MARCA (decisión del
    # usuario, 21/10/2026, incidencia 22). S pesa 1.5 de 8.5 y S3 pide PPDA, que
    # no tenemos: exigirlo era rellenarlo a ojo, y dejar el IE en null tiraba F,
    # C y P puntuados (Nacional, Maldonado, Pasto). Se reparte el peso entre los
    # tres que hay —divisor 7.0— y viaja `sinS`; con otro bloque vacío sigue null.
    sin_s = bloques["S"] is None and all(bloques[l] is not None for l in ("F", "C", "P"))
    faltan = [l for l in ("F", "C", "P", "S") if bloques[l] is None and not (l == "S" and sin_s)]
    if faltan:
        # SIN IE NO QUIERE DECIR SIN ISE. El ISE sale de SOB1-3 y no depende de
        # ningún bloque del IE; el skill manda emitirlo SIEMPRE (disciplina 8).
        # Rennes–Auxerre (11/10/2026) tenía los tres SOB y el ISE salía null
        # porque al bloque S le faltaba todo.
        return {"sinDato": True, "bloques": bloques,
                "porque": f"sin ningún indicador en el bloque {', '.join(faltan)}",
                "compuertasOperadas": operadas, "cobertura": _cobertura(ind),
                "calibracion": CALIBRACION}

    if sin_s:
        ie = sum(bloques[l] * PESOS_BLOQUE[l] for l in ("F", "C", "P")) / (DIVISOR_IE - PESOS_BLOQUE["S"]) * 10
        operadas.append("bloque S sin dato: IE sobre F, C y P (divisor 7.0), marcado `sinS`")
    else:
        ie = sum(bloques[l] * PESOS_BLOQUE[l] for l in PESOS_BLOQUE) / DIVISOR_IE * 10
    ise, usados_ise = _promedio(ind, INDICADORES_ISE)
    out = {
        "ie": round(ie, 2),
        "bloques": {l: (None if v is None else round(v, 4)) for l, v in bloques.items()},
        # el promedio ANTES de las reglas de piso y las compuertas: con los dos
        # a la vista, lo que hizo cada transformación se ve en vez de creerse
        "bloquesCrudos": {l: (None if v is None else round(v, 4)) for l, v in crudos.items()},
        "indicadoresUsados": usados,
        "cobertura": _cobertura(ind),
        "bandaOrdinal": _ordinal(ie),
        "tablasSuspendidas": TABLAS_SUSPENDIDAS,
        "compuertasOperadas": operadas,
        "formula": ("IE = (F·3 + C·2 + P·2) / 7.0 × 10 — SIN BLOQUE S" if sin_s else
                    "IE = (F·3 + C·2 + P·2 + S·1.5) / 8.5 × 10"),
        **({"sinS": True, "notaSinS": "sin ningún indicador S (S1-S3): el IE reparte su peso entre F, C "
                                      "y P. Es un IE parcial: compáralo con reserva con uno completo"}
           if sin_s else {}),
        "esquemaP": "6 indicadores (P1a, P1b, P1c, P2, P3, P4)",
        "calibracion": CALIBRACION,
        # el skill pide el máximo de las dos vías, nunca la suma
        "riesgo": {"regla": "el riesgo del tramo final es el MÁXIMO de las dos vías, "
                            "nunca la suma"},
    }
    if ise is None:
        out["ise"] = None
        out["iseNota"] = ("sin SOB1/SOB2/SOB3 no hay ISE, y el skill manda emitirlo SIEMPRE "
                          "—sobre todo con IE bajo—: el riesgo puede estar en la otra vía")
    else:
        ise_v = round(ise * 10, 2)
        out["ise"] = ise_v
        out["iseIndicadores"] = usados_ise
        out["bandaOrdinalIse"] = _ordinal(ise_v)
        out["riesgo"]["via"] = "echada" if out["ie"] >= ise_v else "sobreexposicion"
        out["riesgo"]["maximo"] = max(out["ie"], ise_v)
        if out["ie"] >= 5 and ise_v >= 5:
            out["riesgo"]["dual"] = ("configuración dual: el skill manda declarar que la vía "
                                     "echada fue 0 de 7 en el registro y publicar el IE como "
                                     "valor de referencia, no como riesgo vivo")
        if abs(out["ie"] - ise_v) < 0.5:
            out["riesgo"]["dosVentanas"] = ("las dos vías están a menos de 5 décimas: "
                                            "el skill pide declarar las DOS ventanas")
    # los umbrales de color NO se inventan: ver docs/APRENDIZAJE.md
    out["nivel"] = ""
    out["notaNivel"] = ("el IE no lleva semáforo: un color afirma que la escala ORDENA el "
                        "riesgo, y hoy no lo hace — el único positivo ciego computable cae "
                        "en la banda más baja y las dos altas tienen cero")
    out["altaDelSemaforo"] = ALTA_DEL_SEMAFORO
    return out


# ── LA CAJA DE SENSIBILIDAD (TDE-D32-caja-sensibilidad, DEUDA 51 etapa 3) ──
# Con indicadores sin dato, el IE se publica en el mínimo y el máximo que abren,
# combinados todos a la vez. LOS EXTREMOS LOS CALCULA EL BACKEND, con la MISMA
# `indice()` (compuertas incluidas): no hay otra fórmula. Se recorre cada
# indicador sin dato en 0, 0,5 y 1 (con muchos, solo 0 y 1). F2 no se rellena:
# sin F2 el bloque F entero es sin dato (disciplina 21), no un hueco a recorrer.
CAJA_MAX_TERNARIOS = 6      # 3^6 = 729 cuentas
CAJA_MAX_BINARIOS = 10      # 2^10 = 1024 cuentas
_IND_IE = tuple(k for ks in INDICADORES.values() for k in ks)
_RE_IND = re.compile(r"^\s*(F[1-4]|C[1-3]|P1[ABCabc]|P[2-4]|S[1-3])(?![0-9])", re.I)


def _indicadores_sin_dato(sin_dato, ind: dict) -> list[str]:
    claves = list(sin_dato.keys()) if isinstance(sin_dato, dict) else list(sin_dato or [])
    out: list[str] = []
    for c in claves:
        c = str(c or "").strip()
        m = _RE_IND.match(c)
        if m:
            k = m.group(1).upper().replace("P1A", "P1a").replace("P1B", "P1b").replace("P1C", "P1c")
            cand = [k]
        elif c.upper() in INDICADORES:          # un bloque entero: todos sus indicadores
            cand = list(INDICADORES[c.upper()])
        else:
            cand = []
        out += [k for k in cand if k != "F2" and ind.get(k) is None and k not in out]
    return out


def caja_sensibilidad(ind: dict, sin_dato) -> dict | None:
    """{min, max, bandaMin, bandaMax, cruzaBanda, indicadores, valores, cuentas,
    nota} del IE recorriendo los indicadores de `sin_dato` que no tienen valor.
    None si no hay ninguno o si ninguna combinación da un IE."""
    import itertools
    ind = {k: v for k, v in (ind or {}).items() if v is not None}
    faltan = _indicadores_sin_dato(sin_dato, ind)
    if not faltan:
        return None
    if len(faltan) <= CAJA_MAX_TERNARIOS:
        valores = (0.0, 0.5, 1.0)
    elif len(faltan) <= CAJA_MAX_BINARIOS:
        valores = (0.0, 1.0)
    else:
        return {"min": None, "max": None, "cruzaBanda": None, "indicadores": faltan, "valores": [],
                "cuentas": 0, "nota": f"{len(faltan)} indicadores sin dato: demasiados para recorrerlos; "
                                      "el IE no se puede leer como número"}
    ies = []
    for combo in itertools.product(valores, repeat=len(faltan)):
        r = indice({**ind, **dict(zip(faltan, combo))})
        if r.get("ie") is not None:
            ies.append(r["ie"])
    if not ies:
        return None
    lo, hi = min(ies), max(ies)
    b_lo, b_hi = _ordinal(lo)["tramo"], _ordinal(hi)["tramo"]
    return {"min": round(lo, 2), "max": round(hi, 2), "bandaMin": b_lo, "bandaMax": b_hi,
            "cruzaBanda": b_lo != b_hi, "indicadores": faltan, "valores": list(valores), "cuentas": len(ies),
            "nota": ("los extremos caen en bandas distintas: la lectura depende de un dato que no se tiene y no "
                     "se publica un punto medio" if b_lo != b_hi else
                     "los dos extremos caen en la misma banda: el dato que falta no cambia la lectura")}
