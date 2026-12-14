"""Calendario SAD — el mapa de rivales del bloque G, calculado de NUESTRA base.

SOLO LECTURA y CERO tokens. El protocolo EFE (bloque G2) define siete etiquetas
contextuales con criterio numérico explícito, y seis se pueden calcular con lo
que ya está en sad.db — pagarle a un modelo por buscarlas en la web era pagar
por un dato propio:

| Etiqueta            | Criterio del protocolo                        | De dónde sale |
|---------------------|-----------------------------------------------|---------------|
| 🆕 RECIÉN ASCENDIDO | ascendió en la última temporada               | primera temporada del club en esa liga en nuestro histórico |
| 🔥 EQUIPO SORPRESA  | rinde por encima de su expectativa            | el gap §5 con los últimos 5 de LIGA; nunca el tercio alto por nivel de su liga |
| 🏠 LOCAL FUERTE     | ≥70% de victorias como local                  | cuenta de sus partidos en casa |
| ✈️ VISITA DÉBIL     | <25% de victorias como visitante              | cuenta de sus partidos fuera |
| 📉 EN CRISIS        | 3+ derrotas seguidas o cambio de DT en 4 sem. | resultados de los últimos 60 días sin amistosos ni derrotas de copa ante categoría superior (1362) + tabla `entrenadores` |
| 🛡️ BLOQUE BAJO      | esquema con 5 defensores                      | formación dominante en `alineaciones` (fase A del DTP) |
| ⚔️ CLÁSICO          | rivalidad histórica documentada               | PARCIAL: derbi de ciudad (mismo `venue_city`); con ≥ 4 clubes de la liga en esa ciudad, solo `CLASICOS_DOCUMENTADOS` |

Fuera del protocolo, SIN PESO hasta medirla (incidencia 1227 (c), aprobada por
el usuario el 10/11/2026): ÚLTIMO RIVAL FUERTE DE LOCAL, en los partidos de
local contra un rival de zona alta: el último que jugó en casa contra uno de
arriba de la misma tabla, con fecha y resultado. Informa; nada la suma.

Cada etiqueta viaja con el DATO que la sostiene ("3 derrotas seguidas",
"78% en casa"): sin el número es una opinión, y una opinión no debería costar
ni un token ni entrar en un análisis.

`CLASICO` es el único que se queda a medias: una rivalidad nacional sin
vecindad geográfica (Boca–River es de ciudad, pero Alianza–Cienciano no) no
está en los datos. Se marca `parcial: true` para que quien lo lea sepa que ahí
la ausencia de etiqueta no prueba nada.
"""
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from functools import lru_cache

from backend import db
from backend.partido_ajeno import sql_fuera

PROXIMOS_DEFAULT = 4
FORMA_N = 5              # ventana de forma reciente (misma que el gap §5)
CRISIS_DERROTAS = 3      # criterio G2
CRISIS_DT_DIAS = 28      # "cambió de DT en las últimas 4 semanas"
# LA CRISIS ES DE AHORA (10/11/2026, incidencia 1362): Real Jaén salía EN CRISIS
# por «4 derrotas seguidas» armadas con tres eliminatorias de Copa del Rey ante
# rivales de categoría superior (2023, 2024 y 2025) y un amistoso de agosto,
# siendo 3.º de su grupo de Primera Federación (liga que la base no sigue). Las
# derrotas que cuentan son las de los últimos CRISIS_VENTANA_DIAS antes del
# partido: dos meses cubren una racha normal con un parón de selecciones de por
# medio; lo de antes de un receso largo no es el estado de hoy. El umbral (3) y
# CRISIS_DT_DIAS no se mueven.
CRISIS_VENTANA_DIAS = 60
# El rival FUERTE del protocolo es el de zona alta de la tabla (`zonaRival`
# «alta»): la misma cifra para la zona y para ÚLTIMO RIVAL FUERTE DE LOCAL.
RIVAL_FUERTE_POS = 4
LOCAL_FUERTE_PCT = 0.70
VISITA_DEBIL_PCT = 0.25
MIN_PARTIDOS_PCT = 4     # sin muestra no se etiqueta (un 100% de 1 partido no dice nada)
SORPRESA_GAP = -0.35     # gap = μ esperada − forma real: negativo = sobrerrinde

_FIN = "(f.status_short IN ('FT','AET','PEN') OR f.status_long='Match Finished')"
_GH = "COALESCE(f.fulltime_home, f.goals_home)"
_GA = "COALESCE(f.fulltime_away, f.goals_away)"


def _hora() -> int:
    return int(datetime.now(timezone.utc).timestamp() // 3600)


def _q(sql: str, params: tuple = ()) -> list:
    try:
        return db.query("sad", sql, params)
    except Exception:  # noqa: BLE001 — base sin la tabla (vieja o demo): vacío, no un 500
        return []


# ── piezas por rival (todas de sad.db) ──────────────────────────────────────

def _resultados(team_id: int, limite: int = 10) -> list[dict]:
    """Últimos partidos terminados, del más reciente al más viejo."""
    ajeno, p_ajeno = sql_fuera(team_id)   # sin los del homónimo (1371)
    filas = _q(
        f"""SELECT f.date, f.home_team_id, {_GH} AS gh, {_GA} AS ga, f.league_id, f.league_season
            FROM fixtures f
            WHERE (f.home_team_id=? OR f.away_team_id=?) AND {_FIN}
              AND {_GH} IS NOT NULL AND {_GA} IS NOT NULL{ajeno}
            ORDER BY f.date DESC LIMIT ?""",
        (team_id, team_id, *p_ajeno, limite),
    )
    out = []
    for r in filas:
        es_local = r["home_team_id"] == team_id
        gf, gc = (r["gh"], r["ga"]) if es_local else (r["ga"], r["gh"])
        out.append({"fecha": r["date"], "esLocal": es_local, "gf": gf, "gc": gc,
                    "res": 1 if gf > gc else 0 if gf == gc else -1,
                    "ligaId": r["league_id"], "temporada": r["league_season"]})
    return out


def _derrotas_seguidas(res: list[dict]) -> int:
    n = 0
    for r in res:
        if r["res"] == -1:
            n += 1
        else:
            break
    return n


def _copa_contra_superior(team_id: int, rival_id: int, liga_id: int | None, fecha: str) -> bool:
    """¿Partido de copa contra un rival de categoría superior? Perderlo es lo
    esperado (Real Jaén 0-3 Cádiz en la Copa del Rey, 1362): no hace crisis. La
    categoría sale de la misma escala que el reventón (`escala.relacion`)."""
    from backend.analisis import escala
    try:
        if not escala.es_copa(liga_id):
            return False
        return escala.relacion(escala.base_de(team_id, fecha), escala.base_de(rival_id, fecha)) \
            == "rival de categoría superior"
    except Exception:  # noqa: BLE001 — sin escala no se descarta: la derrota cuenta, como antes
        return False


def _derrotas_para_crisis(team_id: int, fecha: str | None) -> int:
    """Derrotas seguidas que sostienen EN CRISIS (1362): solo las de los
    últimos CRISIS_VENTANA_DIAS antes de `fecha`, sin amistosos (ni cortan ni
    suman: se arman para otra cosa) y sin las derrotas de copa contra un rival
    de categoría superior (perderlas no es crisis; ganarlas sí corta la racha)."""
    from backend.analisis.ventana_nivel import es_amistoso
    from backend.app import liga_meta
    try:
        ref = datetime.strptime((fecha or "")[:10], "%Y-%m-%d") if fecha else datetime.now(timezone.utc)
    except ValueError:
        ref = datetime.now(timezone.utc)
    hasta = ref.strftime("%Y-%m-%d")
    desde = (ref - timedelta(days=CRISIS_VENTANA_DIAS)).strftime("%Y-%m-%d")
    ajeno, p_ajeno = sql_fuera(team_id)
    filas = _q(
        f"""SELECT f.date, f.home_team_id, f.away_team_id, {_GH} AS gh, {_GA} AS ga, f.league_id
            FROM fixtures f
            WHERE (f.home_team_id=? OR f.away_team_id=?) AND {_FIN}
              AND {_GH} IS NOT NULL AND {_GA} IS NOT NULL AND f.date >= ? AND f.date < ?{ajeno}
            ORDER BY f.date DESC LIMIT 20""",
        (team_id, team_id, desde, hasta, *p_ajeno),
    )
    n = 0
    for r in filas:
        if es_amistoso(r["league_id"], liga_meta(r["league_id"]).get("nombre")):
            continue
        es_local = r["home_team_id"] == team_id
        gf, gc = (r["gh"], r["ga"]) if es_local else (r["ga"], r["gh"])
        if gf >= gc:
            break
        rival = r["away_team_id"] if es_local else r["home_team_id"]
        if _copa_contra_superior(team_id, rival, r["league_id"], str(r["date"])[:10]):
            continue
        n += 1
    return n


def _ultimo_fuerte_local(team_id: int, liga_id: int, temporada: int, antes: str,
                         posiciones: dict[int, int], tabla_de: str) -> dict | None:
    """ÚLTIMO RIVAL FUERTE DE LOCAL (incidencia 1227 (c), aprobada el
    10/11/2026; Universitario 2-2 Sport Boys): el último partido que el equipo
    jugó DE LOCAL en esta liga y temporada contra un rival hoy en zona alta
    (posición <= RIVAL_FUERTE_POS de la misma tabla que `posicionRival`), con
    fecha y resultado. SIN PESO: es informativa hasta medirla; nada la suma."""
    fuertes = [t for t, p in posiciones.items() if p and p <= RIVAL_FUERTE_POS and t != team_id]
    if not fuertes:
        return None
    marcas = ",".join("?" * len(fuertes))
    filas = _q(
        f"""SELECT f.date, f.away_team_id, {_GH} AS gh, {_GA} AS ga, t.name AS rival
            FROM fixtures f LEFT JOIN teams t ON t.id=f.away_team_id
            WHERE f.home_team_id=? AND f.league_id=? AND f.league_season=? AND {_FIN}
              AND {_GH} IS NOT NULL AND {_GA} IS NOT NULL AND f.date < ?
              AND f.away_team_id IN ({marcas})
            ORDER BY f.date DESC LIMIT 1""",
        (team_id, liga_id, temporada, antes, *fuertes),
    )
    if not filas:
        return None
    r = filas[0]
    res = "ganó" if r["gh"] > r["ga"] else "empató" if r["gh"] == r["ga"] else "perdió"
    pos = posiciones.get(r["away_team_id"])
    return {"codigo": "ULTIMO_RIVAL_FUERTE_LOCAL", "label": "ÚLTIMO RIVAL FUERTE DE LOCAL",
            "dato": (f"{str(r['date'])[:10]} vs {r['rival'] or r['away_team_id']} ({pos}.º, tabla "
                     f"{tabla_de or 'del año'} de hoy): {r['gh']}-{r['ga']}, {res}"),
            "nota": "sin peso hasta medirla (incidencia 1227): informa cómo le fue la última vez en casa "
                    "contra uno de arriba; no suma ni resta a nada"}


def _sin_ganar(res: list[dict]) -> int:
    n = 0
    for r in res:
        if r["res"] != 1:
            n += 1
        else:
            break
    return n


def _pct_condicion(team_id: int, liga_id: int | None, temporada: int | None, local: bool) -> tuple[int, int]:
    """(victorias, jugados) del equipo en esa condición y temporada."""
    if liga_id is None or temporada is None:
        return 0, 0
    lado = "home_team_id" if local else "away_team_id"
    filas = _q(
        f"""SELECT {_GH} AS gh, {_GA} AS ga FROM fixtures f
            WHERE f.{lado}=? AND f.league_id=? AND f.league_season=? AND {_FIN}
              AND {_GH} IS NOT NULL AND {_GA} IS NOT NULL""",
        (team_id, liga_id, temporada),
    )
    ganados = sum(1 for r in filas if (r["gh"] > r["ga"]) == local and r["gh"] != r["ga"])
    return ganados, len(filas)


def _dt_reciente(team_id: int) -> str | None:
    """Fecha de asunción del DT si cambió hace poco (tabla de la capa de
    jugadores). None si no hay ingesta o el DT lleva tiempo."""
    filas = _q("SELECT desde FROM entrenadores WHERE team_id=? AND desde IS NOT NULL "
               "ORDER BY desde DESC LIMIT 1", (team_id,))
    if not filas or not filas[0]["desde"]:
        return None
    try:
        desde = datetime.strptime(str(filas[0]["desde"])[:10], "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        return None
    dias = (datetime.now(timezone.utc) - desde).days
    return str(filas[0]["desde"])[:10] if 0 <= dias <= CRISIS_DT_DIAS else None


def _formacion_dominante(team_id: int) -> str | None:
    """La formación más repetida en sus últimas alineaciones capturadas."""
    filas = _q(
        """SELECT a.formacion, MAX(a.entrenador) AS entrenador, COUNT(*) AS n FROM alineaciones a
           JOIN fixtures f ON f.id = a.fixture_id
           WHERE a.team_id=? AND a.formacion IS NOT NULL AND a.titular=1
           GROUP BY a.fixture_id, a.formacion ORDER BY f.date DESC LIMIT 5""",
        (team_id,),
    )
    if not filas:
        return None
    # LA FORMACIÓN ES DEL DT QUE ESTÁ (incidencia 665, Osasuna: BLOQUE BAJO por
    # el 5-4-1 de Ramis con Arrasate en 4-3-3): cuentan los onces del DT del
    # último partido; los de otro banco, no
    from backend.identidad import mismo_dt
    filas = [dict(r) for r in filas]
    actual = next((r.get("entrenador") for r in filas if r.get("entrenador")), "")
    if actual:
        filas = [r for r in filas if not r.get("entrenador") or mismo_dt(r["entrenador"], actual)]
    conteo: dict[str, int] = {}
    for r in filas:
        conteo[r["formacion"]] = conteo.get(r["formacion"], 0) + 1
    mejor = max(conteo, key=lambda k: conteo[k])
    # UN PARTIDO NO ES UNA FORMACIÓN DOMINANTE: Cruz Azul salía BLOQUE BAJO por
    # el 5-3-2 de un 5-0 a Juárez, con 4-2-3-1 la fecha anterior (incidencia 173)
    return mejor if conteo[mejor] >= 2 else None


# Competencias donde NO existe el ascenso: copas internacionales y copas
# nacionales. No jugar la edición anterior es lo normal —se clasifica o no—,
# así que la heurística de «no estaba el año pasado» no significa nada acá.
SIN_ASCENSO = {
    1, 2, 3, 11, 13, 848,                       # Mundial, UEFA y CONMEBOL
    73, 130, 241, 267, 501, 502, 917, 930, 1113, 1220, 1232,   # copas nacionales
    667,                                        # amistosos
}


def _es_ascendido(team_id: int, liga_id: int | None, temporada: int | None) -> bool:
    """¿Subió de categoría? Tres condiciones, y las tres hacen falta.

    La primera versión preguntaba solo «¿jugó en ESTA liga la temporada
    pasada?». En una copa eso es siempre que no, así que marcaba como recién
    ascendidos a São Paulo, Boca, Atlético-MG y Santos a la vez —los cuatro de
    una llave de Sudamericana— y les ponía las K en cuarentena (R-KT.2) sin
    ningún motivo. Un ascenso son dos o tres clubes sobre veinte, no medio
    torneo.

    Ahora hace falta que: (1) la competencia tenga ascenso —una copa no lo
    tiene—, (2) el equipo haya jugado la temporada pasada en OTRA liga de
    nuestro histórico, que es la evidencia positiva del cambio de categoría, y
    (3) no sea el torneo entero el que renovó participantes.
    """
    if liga_id is None or temporada is None or liga_id in SIN_ASCENSO:
        return False
    # ...y una copa que no está en la lista se reconoce por el nombre: Vecino
    # «RECIÉN ASCENDIDO» en la Taça de Portugal (incidencia 404)
    try:
        from backend.analisis.escala import es_copa, torneos_selecciones
        if es_copa(liga_id):
            return False
        # NI UN TORNEO DE SELECCIONES (13/11/2026, incidencia 1396: en la
        # Nations League 2026-27 casi todas salían «recién ascendidas» porque la
        # temporada anterior jugaron la eliminatoria o amistosos, «otra liga»).
        # Las ligas A/B/C/D de la Nations no son una categoría con línea base de
        # K propia: R-KT.2 no aplica.
        if liga_id in torneos_selecciones():
            return False
    except Exception:  # noqa: BLE001 — sin metadatos de la liga, manda la lista
        pass
    previos = _q(
        "SELECT COUNT(*) AS n FROM fixtures WHERE (home_team_id=? OR away_team_id=?) "
        "AND league_id=? AND league_season=?",
        (team_id, team_id, liga_id, temporada - 1),
    )
    if previos and previos[0]["n"]:
        return False
    # EVIDENCIA POSITIVA: la temporada pasada jugó, pero en otra liga. Sin esto,
    # un equipo que simplemente no está en nuestro histórico se etiquetaría por
    # nuestra propia falta de datos.
    otra = _q(
        "SELECT COUNT(*) AS n FROM fixtures WHERE (home_team_id=? OR away_team_id=?) "
        "AND league_season=? AND league_id<>?",
        (team_id, team_id, temporada - 1, liga_id),
    )
    if not (otra and otra[0]["n"]):
        return False
    return not _renovacion_masiva(liga_id, temporada)


def _renovacion_masiva(liga_id: int, temporada: int, umbral: float = 0.5) -> bool:
    """¿Es el torneo el que cambió de participantes, y no los equipos?

    Solo se puede contestar si tenemos la temporada anterior de ESE torneo. Sin
    ella no se concluye nada: la ausencia de datos no es evidencia de nada.
    """
    filas = _q(
        "SELECT DISTINCT t FROM ("
        "  SELECT home_team_id AS t FROM fixtures WHERE league_id=? AND league_season=?"
        "  UNION SELECT away_team_id FROM fixtures WHERE league_id=? AND league_season=?)",
        (liga_id, temporada, liga_id, temporada),
    )
    equipos = [f["t"] for f in (filas or [])]
    if len(equipos) < 4:
        return False
    previa = _q("SELECT COUNT(*) AS n FROM fixtures WHERE league_id=? AND league_season=?",
                (liga_id, temporada - 1))
    if not (previa and previa[0]["n"]):
        return False   # no tenemos esa temporada: no hay renovación que medir
    marcas = ",".join("?" * len(equipos))
    antes = _q(
        f"SELECT DISTINCT t FROM ("
        f"  SELECT home_team_id AS t FROM fixtures WHERE league_id=? AND league_season=? "
        f"    AND home_team_id IN ({marcas})"
        f"  UNION SELECT away_team_id FROM fixtures WHERE league_id=? AND league_season=? "
        f"    AND away_team_id IN ({marcas}))",
        (liga_id, temporada - 1, *equipos, liga_id, temporada - 1, *equipos),
    )
    repiten = len(antes or [])
    return (len(equipos) - repiten) / len(equipos) > umbral


# CIUDAD DENSA: con 4 o más clubes de la misma liga en la misma ciudad,
# compartirla no hace derbi. En Montevideo o Asunción casi toda la primera
# juega en la capital y «misma ciudad» marcaba como clásico a medio fixture
# (Central Español–Nacional, Libertad–Guaraní, 11/10/2026), y el clásico sube
# un partido en la agenda. Ahí solo cuentan los documentados.
CIUDAD_DENSA = 4

# Rivalidades documentadas en ciudades densas, por nombre normalizado (cada
# lado se busca como texto dentro del nombre del club). Lista corta a
# propósito: un par que falta no se inventa, se agrega con su fuente.
CLASICOS_DOCUMENTADOS = (
    ("penarol", "nacional"),                       # Montevideo · Clásico del fútbol uruguayo
    ("olimpia", "cerro porteno"),                  # Asunción · Superclásico paraguayo
    ("olimpia", "guarani"),                        # Asunción · el clásico más antiguo
    ("libertad", "guarani"),                       # Asunción · «clásico moderno» (ABC Color, 09/10/2026)
    ("boca juniors", "river plate"),               # Buenos Aires · Superclásico
    ("san lorenzo", "huracan"),                    # Buenos Aires · clásico de barrio
    ("alianza lima", "universitario"),             # Lima · Clásico del fútbol peruano
    ("flamengo", "fluminense"), ("flamengo", "vasco"), ("flamengo", "botafogo"),
    ("fluminense", "vasco"), ("fluminense", "botafogo"), ("vasco", "botafogo"),  # Río · clássicos cariocas
    ("arsenal", "tottenham"), ("chelsea", "tottenham"), ("arsenal", "chelsea"),   # Londres
    ("galatasaray", "fenerbahce"), ("galatasaray", "besiktas"), ("fenerbahce", "besiktas"),  # Estambul · el Kıtalararası Derbi y los otros dos (incidencia 339)
)


# RIVALIDADES SIN VECINDAD (25/10/2026, incidencias 480 y 549): un clásico
# nacional no comparte ciudad y no sale de `venue_city`. Napoli–Roma (Derby
# del Sole) y Santos–Palmeiras (Clássico da Saudade) salían sin etiqueta y el
# F2 del TDE no veía el clásico a 3 días. Misma regla: lista corta, cada par
# con su nombre; un par que falta se agrega, no se infiere.
CLASICOS_NACIONALES = (
    ("napoli", "roma"),                            # Derby del Sole
    ("juventus", "torino"), ("juventus", "fiorentina"),
    ("real madrid", "barcelona"),                  # El Clásico
    ("athletic", "real sociedad"),                 # derbi vasco
    ("santos", "palmeiras"),                       # Clássico da Saudade
    ("santos", "corinthians"), ("santos", "sao paulo"),  # clássicos paulistas sin vecindad
    ("ajax", "feyenoord"), ("ajax", "psv"), ("psv", "feyenoord"),  # De Klassieker y los otros dos
    ("benfica", "porto"), ("porto", "sporting cp"),
    ("borussia dortmund", "schalke"), ("bayern", "borussia dortmund"),
    ("marseille", "paris saint germain"),          # Le Classique
    ("liverpool", "manchester united"),            # North West Derby
    ("alianza lima", "sporting cristal"), ("universitario", "sporting cristal"),
    # Grecia entra al padrón el 29/10/2026: el Pireo y Atenas son ciudades
    # distintas en `venue_city`, así que el derbi de los eternos rivales no sale solo
    ("olympiakos", "panathinaikos"), ("aek athens", "olympiakos"), ("aek athens", "panathinaikos"),
    ("trabzonspor", "fenerbahce"),                 # Turquía · el clásico fuera de Estambul
)

# PARES QUE COMPARTEN CIUDAD SIN SER DERBI: uno de los dos juega de local en
# estadio prestado (incidencia 422: Deportivo Recoleta, de Asunción, figura con
# `venue_city` Luque y salía «derbi de Luque» contra el Sportivo Luqueño).
NO_CLASICOS = (
    ("luqueno", "recoleta"),
)


def clasico_nacional(nombre_a: str, nombre_b: str) -> bool:
    a, b = _norm_nombre(nombre_a), _norm_nombre(nombre_b)
    return any((x in a and y in b) or (x in b and y in a) for x, y in CLASICOS_NACIONALES)


def no_clasico(nombre_a: str, nombre_b: str) -> bool:
    a, b = _norm_nombre(nombre_a), _norm_nombre(nombre_b)
    return any((x in a and y in b) or (x in b and y in a) for x, y in NO_CLASICOS)


def _norm_nombre(nombre: str) -> str:
    n = unicodedata.normalize("NFD", (nombre or "").lower())
    return "".join(c for c in n if unicodedata.category(c) != "Mn")


def clasico_documentado(nombre_a: str, nombre_b: str) -> bool:
    a, b = _norm_nombre(nombre_a), _norm_nombre(nombre_b)
    return any((x in a and y in b) or (x in b and y in a) for x, y in CLASICOS_DOCUMENTADOS)


@lru_cache(maxsize=256)
def _clubes_en_ciudad(liga_id: int | None, temporada: int | None, ciudad: str) -> int:
    """Cuántos clubes de esa liga (y temporada, si se sabe) son locales en `ciudad`."""
    if not liga_id or not ciudad:
        return 0
    cond, params = "league_id=? AND lower(trim(venue_city))=?", [liga_id, ciudad.strip().lower()]
    if temporada:
        cond += " AND league_season=?"
        params.append(temporada)
    filas = _q(f"SELECT COUNT(DISTINCT home_team_id) AS n FROM fixtures WHERE {cond}", tuple(params))
    return int(filas[0]["n"]) if filas else 0


def _nombre_equipo(team_id: int) -> str:
    filas = _q("SELECT name FROM teams WHERE id=?", (team_id,))
    return filas[0]["name"] if filas else ""


def _ciudad(team_id: int) -> str | None:
    filas = _q("SELECT venue_city, COUNT(*) AS n FROM fixtures WHERE home_team_id=? "
               "AND venue_city IS NOT NULL AND venue_city<>'' "
               "GROUP BY venue_city ORDER BY n DESC LIMIT 1", (team_id,))
    return filas[0]["venue_city"] if filas else None


# LA FASE CON TABLA PROPIA DE UN TORNEO INTERNACIONAL. La tabla del año de la
# Champions mezclaba la fase previa con la fase liga: «Arsenal 25º con 6 de 6»
# sobre 81 equipos (incidencia 293, 21/10/2026). En la fase liga o de grupos,
# la posición es la de ESA fase; Apertura/Clausura siguen con la tabla del año.
_FASE_CON_TABLA = re.compile(r"^(league stage|league phase|group\b)", re.I)


def fase_con_tabla(ronda: str | None) -> str | None:
    from backend.app import _fase_de_round
    fase = _fase_de_round(ronda)
    return fase if fase and _FASE_CON_TABLA.match(fase) else None


@lru_cache(maxsize=64)
def _posiciones(liga_id: int, temporada: int, bucket: int, fase: str | None = None) -> dict[int, int]:
    """{equipoId: posición} de la tabla del año, o de la fase si se pide (caché por hora)."""
    from backend.app import standings  # import perezoso: app importa este módulo
    try:
        return {r["equipoId"]: r["posicion"] for r in standings(liga_id, temporada, fase)}
    except Exception:  # noqa: BLE001 — liga sin tabla de posiciones: sin posiciones
        return {}


# EL TORNEO CORTO EN CURSO, NO EL AÑO (incidencia 441): en las ligas que parten
# el año (Apertura/Clausura) la posición del rival salía de la tabla del año.
# Con la fase ya andando (FASE_MIN_PJ fechas), manda la tabla de esa fase; al
# arrancar, con dos fechas, la del año dice más.
_FASE_NACIONAL = re.compile(r"^(apertura|clausura|torneo|first stage|second stage|1st|2nd)", re.I)
FASE_MIN_PJ = 5


@lru_cache(maxsize=64)
def _max_pj_fase(liga_id: int, temporada: int, bucket: int, fase: str) -> int:
    from backend.app import standings
    try:
        return max((r.get("partidosJugados") or 0 for r in standings(liga_id, temporada, fase)), default=0)
    except Exception:  # noqa: BLE001 — liga sin tabla de posiciones: 0 jugados
        return 0


def posiciones_y_tabla(liga_id: int, temporada: int, bucket: int, ronda: str | None) -> tuple[dict[int, int], str]:
    """(posiciones, de qué tabla salen): la fase con tabla propia de un torneo
    internacional, el torneo corto nacional en curso si ya anda, o el año."""
    fase = fase_con_tabla(ronda)
    if fase:
        return _posiciones(liga_id, temporada, bucket, fase), fase
    from backend.app import _fase_de_round
    nacional = _fase_de_round(ronda)
    if nacional and _FASE_NACIONAL.match(nacional) and _max_pj_fase(liga_id, temporada, bucket, nacional) >= FASE_MIN_PJ:
        pos = _posiciones(liga_id, temporada, bucket, nacional)
        if pos:
            return pos, nacional
    # sin fase, la tabla de un torneo internacional ya es la de su fase liga o de
    # grupos (app.fase_tabla_defecto, 1571): en los cruces se dice de cuál sale
    from backend.app import fase_tabla_defecto
    return _posiciones(liga_id, temporada, bucket), fase_tabla_defecto(liga_id, temporada) or "año"


def _gap(team_id: int, fecha: str | None) -> dict | None:
    """EL GAP DE LIGA (31/10/2026, incidencias 493 y 547, decisión del usuario):
    la misma cuenta del gap §5 (`app.gap_equipo`: μ esperada contra rival
    promedio − puntos de los últimos 5) pero con los últimos 5 de LIGA, sin
    copas, internacionales ni amistosos. O'Higgins salía «sorpresa» por sus
    partidos de copa siendo 13.º en la liga. El motor no se toca: esto solo
    decide una etiqueta del calendario."""
    from backend.analisis import escala
    from backend.app import RECENT_WINDOW, mu, nivel_a_fecha
    cond, p_ajeno = sql_fuera(team_id)
    params = [team_id, team_id, *p_ajeno]
    if fecha:
        cond += " AND f.date < ?"
        params.append(fecha.replace("T", " ").rstrip("Z"))
    filas = _q(f"""SELECT f.league_id, f.home_team_id, {_GH} AS gh, {_GA} AS ga FROM fixtures f
                   WHERE (f.home_team_id=? OR f.away_team_id=?) AND {_FIN}
                     AND {_GH} IS NOT NULL AND {_GA} IS NOT NULL{cond}
                   ORDER BY f.date DESC LIMIT 40""", tuple(params))
    liga = [r for r in filas if escala.es_liga(r["league_id"])][:RECENT_WINDOW]
    if len(liga) < RECENT_WINDOW:
        return None
    try:
        nivel = nivel_a_fecha(team_id, fecha)
    except Exception:  # noqa: BLE001 — sin niveles para el equipo: sin gap (no se inventa)
        return None
    pts = 0
    for r in liga:
        gf, ga = (r["gh"], r["ga"]) if r["home_team_id"] == team_id else (r["ga"], r["gh"])
        pts += 3 if gf > ga else 1 if gf == ga else 0
    gap = mu(nivel, 2.0, 0.5) - pts / RECENT_WINDOW
    return {"gap": round(gap, 4), "nivel": nivel}


TERCIO_ALTO = 1 / 3   # el tercio de arriba por nivel de su liga no es «sorpresa»


@lru_cache(maxsize=256)
def _niveles_liga(liga_id: int, temporada: int | None, dia: str) -> tuple[float, ...]:
    """Los niveles a la fecha de los equipos de la liga en la temporada, de mayor a menor."""
    from backend.app import nivel_a_fecha
    cond, params = "", [liga_id]
    if temporada:
        cond, params = " AND league_season=?", [liga_id, temporada]
    equipos = {r["t"] for r in _q(f"SELECT home_team_id AS t FROM fixtures WHERE league_id=?{cond} "
                                  f"UNION SELECT away_team_id FROM fixtures WHERE league_id=?{cond}",
                                  tuple(params + params))}
    out = []
    for t in equipos:
        try:
            out.append(nivel_a_fecha(t, dia, fallback=None))
        except Exception:  # noqa: BLE001 — un equipo sin niveles no entra al ranking
            continue
    return tuple(sorted((x for x in out if x is not None), reverse=True))


def _tercio_alto(nivel: float | None, liga_id: int | None, temporada: int | None, fecha: str | None) -> bool:
    """¿El equipo está en el tercio de arriba por nivel de su liga? Lanús (nivel
    3,23, campeón de la Sudamericana 2025) salía «sorpresa» por rendir +0,80."""
    if nivel is None or not liga_id:
        return False
    niveles = _niveles_liga(liga_id, temporada, (fecha or "")[:10])
    if len(niveles) < 6:
        return False
    corte = niveles[max(0, int(len(niveles) * TERCIO_ALTO) - 1)]
    return nivel >= corte


# ── etiquetas ───────────────────────────────────────────────────────────────

def _copa_entre_categorias(liga_id, equipo_id, rival_id, fecha) -> bool:
    """¿Es un cruce de COPA entre equipos de ligas distintas? (07/11/2026,
    incidencia 1287: Valencia–Tavernes de la Copa del Rey salía «clásico, derbi
    de Valencia» por la misma `venue_city`, y el F2 del TDE lo subía a 1 como
    altísima exigencia). En una copa la misma ciudad no hace derbi si los dos no
    juegan la misma liga; sin la liga de alguno (la del modesto no está en la
    base) tampoco: el clásico documentado sigue por su lista."""
    if not equipo_id or not liga_id:
        return False
    from backend.analisis import escala
    if not escala.es_copa(liga_id):
        return False
    la, lb = escala.liga_vigente(equipo_id, fecha), escala.liga_vigente(rival_id, fecha)
    return not (la and lb and la == lb)


def etiquetas_de_rival(rival_id: int, rival_local: bool, liga_id: int | None,
                       temporada: int | None, fecha: str | None,
                       ciudad_equipo: str | None, equipo_id: int | None = None) -> list[dict]:
    """Las etiquetas G2 que los DATOS sostienen, cada una con su número."""
    et: list[dict] = []

    if _es_ascendido(rival_id, liga_id, temporada):
        et.append({"codigo": "RECIEN_ASCENDIDO", "label": "RECIÉN ASCENDIDO",
                   "dato": "primera temporada en la categoría",
                   "nota": "sus K están en cuarentena (R-KT.2): no hay línea base fiable"})

    derrotas = _derrotas_para_crisis(rival_id, fecha)
    dt_nuevo = _dt_reciente(rival_id)
    if derrotas >= CRISIS_DERROTAS or dt_nuevo:
        motivos = []
        if derrotas >= CRISIS_DERROTAS:
            motivos.append(f"{derrotas} derrotas seguidas (últimos {CRISIS_VENTANA_DIAS} días, sin amistosos)")
        if dt_nuevo:
            motivos.append(f"DT nuevo desde {dt_nuevo}")
        et.append({"codigo": "EN_CRISIS", "label": "EN CRISIS", "dato": " · ".join(motivos),
                   "nota": "posible efecto rebote, en cualquiera de los dos sentidos"})

    ganados, jugados = _pct_condicion(rival_id, liga_id, temporada, rival_local)
    if jugados >= MIN_PARTIDOS_PCT:
        pct = ganados / jugados
        if rival_local and pct >= LOCAL_FUERTE_PCT:
            et.append({"codigo": "LOCAL_FUERTE", "label": "LOCAL FUERTE",
                       "dato": f"{round(pct * 100)}% de victorias en casa ({ganados}/{jugados})"})
        elif not rival_local and pct < VISITA_DEBIL_PCT:
            et.append({"codigo": "VISITA_DEBIL", "label": "VISITA DÉBIL",
                       "dato": f"{round(pct * 100)}% de victorias fuera ({ganados}/{jugados})"})

    g = _gap(rival_id, fecha)
    if g and g.get("gap") is not None and g["gap"] <= SORPRESA_GAP:
        from backend.analisis import escala
        liga_rival = liga_id if escala.es_liga(liga_id) else escala.liga_vigente(rival_id, fecha)
        if not _tercio_alto(g.get("nivel"), liga_rival, temporada if liga_rival == liga_id else None, fecha):
            et.append({"codigo": "EQUIPO_SORPRESA", "label": "EQUIPO SORPRESA",
                       "dato": f"rinde {abs(g['gap']):.2f} pts/partido por encima de su nivel en la liga",
                       "nota": "candidato a regresión: la ventaja puede no sostenerse"})

    formacion = _formacion_dominante(rival_id)
    if formacion and formacion.split("-")[0] == "5":
        et.append({"codigo": "BLOQUE_BAJO", "label": "BLOQUE BAJO",
                   "dato": f"formación dominante {formacion}"})

    nombres = (_nombre_equipo(equipo_id), _nombre_equipo(rival_id)) if equipo_id else None
    if nombres and no_clasico(*nombres):
        return et
    if nombres and clasico_nacional(*nombres):
        et.append({"codigo": "CLASICO", "label": "CLÁSICO", "dato": "clásico nacional documentado",
                   "parcial": True,
                   "nota": "rivalidad sin vecindad: sale de la lista de clásicos nacionales, no de la ciudad"})
        return et
    ciudad_rival = _ciudad(rival_id)
    if (ciudad_equipo and ciudad_rival and ciudad_equipo.strip().lower() == ciudad_rival.strip().lower()
            and not _copa_entre_categorias(liga_id, equipo_id, rival_id, fecha)):
        n_clubes = _clubes_en_ciudad(liga_id, temporada, ciudad_rival)
        if n_clubes < CIUDAD_DENSA:
            et.append({"codigo": "CLASICO", "label": "CLÁSICO", "dato": f"derbi de {ciudad_rival}",
                       "parcial": True,
                       "nota": "solo detectamos derbis de ciudad: una rivalidad nacional no sale de los datos"})
        elif equipo_id and clasico_documentado(_nombre_equipo(equipo_id), _nombre_equipo(rival_id)):
            et.append({"codigo": "CLASICO", "label": "CLÁSICO",
                       "dato": f"clásico documentado de {ciudad_rival}",
                       "parcial": True,
                       "nota": f"{n_clubes} clubes de la liga en {ciudad_rival}: ahí la misma ciudad no "
                               "basta, cuenta la lista de clásicos documentados"})
    return et


# ── calendario ──────────────────────────────────────────────────────────────

def calendario_de(team_id: int, n: int = PROXIMOS_DEFAULT) -> list[dict]:
    """Los próximos `n` partidos del equipo con el mapa de rivales del bloque G.
    [] si no hay fixtures programados. 0 requests, 0 tokens."""
    # un partido del homónimo con el id cruzado no es un próximo (1371)
    ajeno, p_ajeno = sql_fuera(team_id)
    filas = _q(
        f"""SELECT f.id, f.date, f.home_team_id, f.away_team_id, f.league_id, f.league_season,
                  f.league_round, f.venue_city, l.name AS liga,
                  ht.name AS local, at.name AS visitante
           FROM fixtures f
           JOIN teams ht ON ht.id=f.home_team_id JOIN teams at ON at.id=f.away_team_id
           LEFT JOIN leagues l ON l.id=f.league_id
           WHERE (f.home_team_id=? OR f.away_team_id=?) AND f.status_short IN ('NS','TBD')
             AND f.date >= ?{ajeno} ORDER BY f.date ASC LIMIT ?""",
        (team_id, team_id, datetime.now(timezone.utc).strftime("%Y-%m-%d 00:00:00"), *p_ajeno, n),
    )
    if not filas:
        return []
    ciudad_equipo = _ciudad(team_id)
    ultimos = _resultados(team_id, limite=1)
    previo = ultimos[0]["fecha"] if ultimos else None
    bucket = _hora()
    # sin su liga en la base, el descanso no es dato (1357): la misma regla del F2 y del DTP
    from backend.jugadores import sin_liga_en_la_base
    sin_liga = sin_liga_en_la_base(team_id, str(filas[0]["date"] or ""))

    salida = []
    for i, f in enumerate(filas):
        es_local = f["home_team_id"] == team_id
        rival_id = f["away_team_id"] if es_local else f["home_team_id"]
        rival_nombre = f["visitante"] if es_local else f["local"]
        fecha = (f["date"] or "")[:10]
        # UNA COPA NO TIENE TABLA COMPARABLE. Delfín «2.º de 48» en la semi de
        # la Copa Ecuador, Sporting «8/8 y zona descenso» en la Taça da Liga
        # (incidencia 404): la posición del rival sale vacía, no de esa tabla.
        from backend.analisis.escala import es_copa
        copa = bool(f["league_id"]) and es_copa(f["league_id"], f["liga"])
        posiciones, tabla_de = (posiciones_y_tabla(f["league_id"], f["league_season"], bucket, f["league_round"])
                                if f["league_id"] and not copa else ({}, ""))
        pos = posiciones.get(rival_id)
        total = len(posiciones)
        # descanso: contra el partido anterior para el primero, y entre fechas
        # para los siguientes — la congestión se lee de un vistazo
        ref = previo if i == 0 else (filas[i - 1]["date"] or "")
        # …por las HORAS, con la misma regla que el F2 del TDE (incidencia 870,
        # Elversberg: Pokal 27/10 19:45 → 30/10 19:30 daba 3 aquí y 2 en el TDE)
        from backend.jugadores import HORAS_CHOQUE, choque, dias_descanso
        # el motivo sale de la constante: el «24 h» escrito a mano quedó viejo (1574)
        _MOTIVO_CHOQUE = (f"otro partido del equipo a menos de {HORAS_CHOQUE} h: uno es un aplazado sin "
                          "marcar o un duplicado")
        dias = dias_descanso(str(ref), str(f["date"])) if ref and f["date"] else None
        # DOS PARTIDOS A MENOS DE HORAS_CHOQUE: uno está mal (843, 892, 1574);
        # sin descanso que contar, y se dice
        conflicto = bool(i and ref and f["date"] and choque(str(ref), str(f["date"])))
        if sin_liga:
            dias = None
        if conflicto:
            dias = None
            salida[-1]["conflicto"] = _MOTIVO_CHOQUE
        salida.append({
            "fixtureId": f["id"],
            "fecha": fecha,
            "rivalId": rival_id,
            "rival": rival_nombre,
            "condicion": "L" if es_local else "V",
            "torneo": f["liga"],
            "ronda": f["league_round"],
            "posicionRival": pos,
            "tablaDe": tabla_de if pos else "",
            "equiposEnLaTabla": total or None,
            # zona: lo que importa del rival en la tabla, sin adjetivos
            "zonaRival": None if not pos or not total else (
                "alta" if pos <= RIVAL_FUERTE_POS else "descenso" if pos > total - 3 else "media"),
            "diasDescanso": dias,
            **({"descansoSinDato": sin_liga} if sin_liga else {}),
            **({"conflicto": _MOTIVO_CHOQUE} if conflicto else {}),
            "etiquetas": etiquetas_de_rival(rival_id, not es_local, f["league_id"],
                                            f["league_season"], fecha, ciudad_equipo,
                                            equipo_id=team_id),
        })
        # 1227 (c): de local contra uno de arriba, cómo le fue la última vez (sin peso)
        if es_local and pos and pos <= RIVAL_FUERTE_POS:
            ult = _ultimo_fuerte_local(team_id, f["league_id"], f["league_season"], str(f["date"]),
                                       posiciones, tabla_de)
            if ult:
                salida[-1]["etiquetas"].append(ult)
    return salida


def items_para_efe(team_id: int, n: int = PROXIMOS_DEFAULT) -> list[dict]:
    """El bloque G del EFE con la forma de su esquema (CALENDARIO_ITEM), para
    RELLENARLO EN CÓDIGO en vez de pagarle al modelo por copiar lo que ya
    calculamos. Además de ahorrar tokens de salida cierra la puerta a que el
    calendario salga adornado: aquí no cabe una etiqueta sin su dato."""
    return [
        {
            "rival": c["rival"],
            "fecha": c["fecha"],
            "condicion": c["condicion"],
            "etiquetas": [f"{e['label']} ({e['dato']})" for e in c["etiquetas"]],
            "posicion": c["posicionRival"] or 0,  # 0 = se desconoce, según el esquema
            "nota": ", ".join(filter(None, [
                f"zona {c['zonaRival']}" if c["zonaRival"] else "",
                f"{c['diasDescanso']}d de descanso" if c["diasDescanso"] is not None else "",
            ])),
        }
        for c in calendario_de(team_id, n)
    ]


def texto_para_skills(team_id: int, n: int = PROXIMOS_DEFAULT) -> str:
    """El mismo calendario como texto denso para `datos_cacheados` del EFE/DTP:
    con esto el modelo NO investiga el bloque G — ni busca ni deduce lo que ya
    está calculado. Vacío si no hay fixtures."""
    cal = calendario_de(team_id, n)
    if not cal:
        return ""
    partes = []
    for c in cal:
        et = "; ".join(f"{e['label']} ({e['dato']})" for e in c["etiquetas"]) or "sin etiqueta"
        pos = f"{c['posicionRival']}º" if c["posicionRival"] else "s/pos"
        descanso = f", {c['diasDescanso']}d de descanso" if c["diasDescanso"] is not None else ""
        partes.append(f"{c['fecha']} {c['condicion']} vs {c['rival']} ({pos}"
                      f"{', zona ' + c['zonaRival'] if c['zonaRival'] else ''}{descanso}): {et}")
    return ("Calendario SAD calculado de nuestra base (bloque G ya resuelto, NO lo investigues): "
            + " | ".join(partes))
