"""Las condiciones del disparo del skill efe-clasificador (DEUDA 51, etapa 3).

Las 25 de `.claude/skills/efe-clasificador/condiciones.yaml` que no están en la
semilla de `disparo.py`. `disparo._sumar_modulos()` suma `CONDICIONES` solo.

Las reglas de siempre: cada una devuelve True o False cuando el dato existe y
None cuando no hay dato (la ficha falla hacia abierto). Se leen como «vale para
alguno de los dos equipos» (`_por_lado`), salvo las del partido (copa, clásico
por par, misma base, matchup). El umbral es el de la ficha o del yaml; ninguna
mira el número de la cuota. Lo que leen es lo que ya calculan los insumos del
expediente (`f1_base`, `bloque_f`, `banco`, `sanciones`, el DT de la base, el
calendario) o una consulta chica por equipo; lo pesado se cachea en el
`Contexto` con `_una_vez`.

`disparo` se importa dentro de cada función: este módulo lo importa
`disparo._sumar_modulos()` al final de `disparo`, y un import arriba haría el
ciclo al revés cuando alguien importa primero este archivo.

Sin dato a propósito:
- `nada_en_juego`: la ficha (EFE-F4-rama-por-hecho) no da dónde corta la zona
  de clasificación o de eliminación de cada torneo, y la base no lo tiene; sin
  ese corte, «ya no se puede cubrir la distancia» no se calcula. None siempre.
"""
from __future__ import annotations

import json
import re
from datetime import timedelta

from backend import db as saddb

LADOS = ("a", "b")
_OTRO = {"a": "b", "b": "a"}

# los umbrales, cada uno con su fuente (ficha o condiciones.yaml)
TITULARES_HOJA = 11          # hoja_incompleta: «menos de 11 titulares» (EFE-F1-hoja-incompleta)
ONCE_TARDIO_MIN = 20         # once_tardio: «a menos de 20 minutos del pitazo» (EFE-F1-once-tardio)
DT_PARTIDOS_MAX = 2          # dt_dos_partidos: «dos partidos o menos» (EFE-F4-t54-nivel-c)
DT_SEMANA_DIAS = 7           # dt_semana: «en los siete días previos» (EFE-A-banco-que-dirige)
MISMA_BASE_MESES = 6         # misma_base: «ningún DT de menos de seis meses» (condiciones.yaml)
SIN_GANAR = 3                # racha_sin_ganar: «tres partidos de liga o más» (EFE-E-sin-ganar)
EN_CONDICION = 3             # tres_en_condicion: «tres partidos o más en la condición» (EFE-D3-serie-condicion)
_DIAS_MES = 30.44
_FIN = "(f.status_short IN ('FT','AET','PEN') OR f.status_long='Match Finished')"
_GH = "COALESCE(f.fulltime_home, f.goals_home)"
_GA = "COALESCE(f.fulltime_away, f.goals_away)"


def _por_lado(fn):
    from backend.analisis.disparo import _por_lado as p
    return p(fn)


def _fecha(c) -> str | None:
    return str(c.fx["date"]).replace("T", " ").rstrip("Z")[:19] if c.fx and c.fx.get("date") else None


def _utc(t):
    from backend.analisis.parte import _utc as u
    return u(t)


def _equipo_parte(c, l: str) -> dict | None:
    eq = (((c.parte or {}).get("equipos") or {}).get(l))
    return eq if isinstance(eq, dict) else None


# ── la hoja del partido ──────────────────────────────────────────────────────
def _hoja(c, l: str) -> list[dict]:
    """Todas las filas de la alineación de ESTE partido (titulares y banco)."""
    def leer():
        tid = c.equipo(l)
        if not tid:
            return []
        return [dict(f) for f in saddb.query(
            "sad", "SELECT player_id, jugador, posicion, titular, formacion, entrenador FROM alineaciones "
                   "WHERE fixture_id=? AND team_id=?", (c.fixture_id, tid))]
    return c._una_vez(f"efe_hoja_{l}", leer) or []


def _hoja_incompleta(c):
    """Menos de 11 titulares en la hoja de un lado. Sin hoja, sin dato."""
    if not c.fx:
        return None
    def lado(l):
        tit = sum(1 for f in _hoja(c, l) if f.get("titular"))
        return None if not tit else tit < TITULARES_HOJA
    return _por_lado(lado)


def _sistema(t) -> str:
    m = re.search(r"\d(?:\s*-\s*\d)+", str(t or ""))
    return re.sub(r"\s", "", m.group(0)) if m else ""


def _sistema_distinto_hoja(c):
    """La formación de la hoja no es el `perfil.sistema` que declaró el parte."""
    if not c.parte:
        return None
    def lado(l):
        declarado = _sistema(((_equipo_parte(c, l) or {}).get("perfil") or {}).get("sistema"))
        jugado = next((_sistema(f.get("formacion")) for f in _hoja(c, l) if f.get("formacion")), "")
        if not declarado or not jugado:
            return None
        return declarado != jugado
    return _por_lado(lado)


def _xi_parte(c) -> dict:
    """El `xi` guardado con el parte (va aparte del parte_json)."""
    def leer():
        from backend.analisis import parte as _parte
        with _parte._conectar() as con:
            fila = con.execute("SELECT xi_json FROM parte_cowork WHERE fixture_id=?", (c.fixture_id,)).fetchone()
        return json.loads(fila["xi_json"]) if fila and fila["xi_json"] else {}
    xi = c._una_vez("efe_xi_parte", leer)
    return xi if isinstance(xi, dict) else {}


def _capturado(c, l: str):
    """Cuándo llegó el once oficial: el `capturadoEn` del xi del parte o, sin
    él, la primera versión del once que vio la ingesta."""
    t = _utc((_xi_parte(c).get(l) or {}).get("capturadoEn"))
    if t:
        return t
    tid = c.equipo(l)
    try:
        fila = saddb.query_one(
            "sad", "SELECT MIN(COALESCE(primera_en, capturada_en)) AS t FROM alineaciones_versiones "
                   "WHERE fixture_id=? AND team_id=?", (c.fixture_id, tid))
    except Exception:  # noqa: BLE001 — base sin versiones del once: sin hora de llegada
        return None
    return _utc(fila["t"]) if fila and fila["t"] else None


def _once_tardio(c):
    """El once oficial se capturó a menos de 20 minutos del pitazo."""
    pitazo = _utc(_fecha(c))
    if not pitazo:
        return None
    def lado(l):
        t = _capturado(c, l)
        return None if t is None else (pitazo - t) < timedelta(minutes=ONCE_TARDIO_MIN)
    return _por_lado(lado)


# ── el arco ──────────────────────────────────────────────────────────────────
def _arqueros_alternados(c):
    """Dos o más arqueros con titularidades en los últimos onces, o el titular
    de hoy no es el que más atajó (`f1_base.onces_recientes`)."""
    fecha = _fecha(c)
    if not fecha:
        return None
    def lado(l):
        tid = c.equipo(l)
        if not tid:
            return None
        from backend.analisis.f1_base import onces_recientes
        rec = c._una_vez(f"efe_onces_{l}", lambda: onces_recientes(tid, fecha))
        if not rec or not rec.get("onces"):
            return None
        gks = {pid: j["titular"] for pid, j in (rec.get("jugadores") or {}).items()
               if j.get("titular") and str(j.get("posicionHabitual") or "").upper().startswith("G")}
        if len(gks) >= 2:
            return True
        hoy = [f["player_id"] for f in _hoja(c, l) if f.get("titular")
               and str(f.get("posicion") or "").upper().startswith("G")]
        if len(hoy) == 1 and gks and hoy[0] not in gks:
            return True
        return False if gks else None
    return _por_lado(lado)


# ── bajas, sanciones, banco ──────────────────────────────────────────────────
def _bajas_api(c):
    """Filas de `jugador_bajas` del equipo para la fecha de este partido. Sin
    ninguna fila del equipo en la tabla, sin dato."""
    fecha = _fecha(c)
    if not fecha:
        return None
    def lado(l):
        tid = c.equipo(l)
        if not tid:
            return None
        filas = saddb.query("sad", "SELECT fecha FROM jugador_bajas WHERE team_id=?", (tid,))
        if not filas:
            return None
        return any(str(f["fecha"] or "")[:10] == fecha[:10] for f in filas)
    return _por_lado(lado)


def _sancionados(c):
    """`sancionados` de la base no vacío. Vacío con el conteo parcial o sin la
    regla de amarillas de la competición no es un no: sin dato."""
    s = c.sanciones
    if not s:
        return None
    def lado(l):
        d = s.get(l)
        if not isinstance(d, dict):
            return None
        if d.get("sancionados"):
            return True
        if d.get("sinPreviosEnLaFase"):
            return False          # primer partido de la fase: no hay roja ni ciclo que arrastrar
        if d.get("conteoParcial") or d.get("sinRegla"):
            return None
        return False
    return _por_lado(lado)


def _banco_decisivo(c):
    """Un suplente con goles o asistencias entrando en el banco (probable o de
    la hoja) de `banco.py`."""
    if not c.fx:
        return None
    from backend.analisis.banco import banco_probable
    b = c._una_vez("efe_banco", lambda: banco_probable(c.fixture_id))
    if not b:
        return None
    def lado(l):
        d = b.get(l) or {}
        lista = d.get("lista") or []
        if any((x.get("golesDesdeBanco") or 0) > 0 or (x.get("asistenciasDesdeBanco") or 0) > 0 for x in lista):
            return True
        if lista:
            return False
        # lista vacía: es un «no» solo si la base tiene onces del equipo de antes
        tid = c.equipo(l)
        hay = saddb.query_one(
            "sad", "SELECT 1 AS x FROM alineaciones a JOIN fixtures f ON f.id=a.fixture_id "
                   "WHERE a.team_id=? AND f.date < ? LIMIT 1", (tid, _fecha(c)))
        return False if hay else None
    return _por_lado(lado)


def _goleador_al_banco(c):
    """El máximo goleador de la temporada (plantilla de la base) está en el
    banco de la hoja. Titular: no. Fuera de la hoja con la banca publicada: no
    está convocado, no está «al banco». Sin once o sin goles: sin dato / no."""
    if not c.fx:
        return None
    from backend.analisis.banco import BANCA_MIN
    from backend.identidad import mismo_jugador
    def lado(l):
        tid = c.equipo(l)
        hoja = _hoja(c, l)
        tit = [f for f in hoja if f.get("titular")]
        banca = [f for f in hoja if not f.get("titular")]
        if len(tit) < 7:
            return None                     # sin once oficial no hay «no arranca»
        try:
            filas = saddb.query(
                "sad", "SELECT s.player_id, SUM(COALESCE(s.goles,0)) AS g, MAX(j.nombre) AS nombre "
                       "FROM jugador_stats s LEFT JOIN jugadores j ON j.id=s.player_id "
                       "WHERE s.team_id=? AND s.season=(SELECT MAX(season) FROM jugador_stats "
                       "WHERE team_id=? AND season<=?) GROUP BY s.player_id",
                (tid, tid, c.fx.get("league_season") or 9999))
        except Exception:  # noqa: BLE001 — base sin la capa de jugadores: sin goleador
            return None
        if not filas:
            return None
        top = max(f["g"] or 0 for f in filas)
        if top <= 0:
            return False
        goleadores = [f for f in filas if (f["g"] or 0) == top]

        def en(lista, g):
            return any(f["player_id"] == g["player_id"]
                       or (g["nombre"] and f.get("jugador") and mismo_jugador(g["nombre"], f["jugador"]))
                       for f in lista)
        if any(en(tit, g) for g in goleadores):
            return False
        if any(en(banca, g) for g in goleadores):
            return True
        return False if len(banca) >= BANCA_MIN else None
    return _por_lado(lado)


def _zona_reducida(c):
    """Alguna zona en ámbar o en rojo (`bloque_f`): con el once, la del bloque
    F resuelto; sin él, la rama A (las ausencias ya públicas)."""
    if not c.parte:
        return None
    from backend.analisis import parte as _parte
    fx = c._una_vez("efe_fx_parte", lambda: _parte._fixture(c.fixture_id))
    xi = _xi_parte(c)
    def lado(l):
        eq = _equipo_parte(c, l)
        if not eq or not eq.get("plantel"):
            return None
        eq = {**eq, "plantel": eq.get("plantel") or [], "fuera": eq.get("fuera") or []}
        _, disp = _parte._equipo_con_once(c.fixture_id, eq, xi.get(l), fx, l)
        niveles = (disp.get("reduccionNivel") if disp.get("resuelto")
                   else ((disp.get("ramas") or {}).get("a") or {}).get("reduccionNivel"))
        if not isinstance(niveles, dict) or not niveles:
            return None
        return any(v in ("ambar", "rojo") for v in niveles.values())
    return _por_lado(lado)


def _sin_formacion(c):
    """`clasificacion` = SIN_FORMACION (el total que calcula `parte.py`). Sin
    porcentaje (pocos bloques declarados) no es SIN FORMACIÓN: sin dato."""
    if not c.parte:
        return None
    from backend.analisis import parte as _parte
    def lado(l):
        eq = _equipo_parte(c, l)
        if not eq or not isinstance(eq.get("bloques"), dict):
            return None
        cl = _parte._totales(eq).get("clasificacion")
        return None if not cl else cl == "SIN_FORMACION"
    return _por_lado(lado)


# ── el DT ────────────────────────────────────────────────────────────────────
def _dt_base(c, l: str) -> dict | None:
    def leer():
        tid = c.equipo(l)
        if not tid:
            return None
        from backend.analisis.parte import dt_de_base
        return dt_de_base(tid) or {}
    return c._una_vez(f"efe_dt_base_{l}", leer)


def _dt_sin_base(c):
    """La base no tiene nombre para el DT de un lado."""
    if not c.fx:
        return None
    def lado(l):
        d = _dt_base(c, l)
        return None if d is None else not (d.get("nombre") or "").strip()
    return _por_lado(lado)


def _dt_desde_por_confirmar(c):
    """El DT de la base trae `desdeConfirmar` o no es `fiable`."""
    if not c.fx:
        return None
    def lado(l):
        d = _dt_base(c, l)
        if not d or not d.get("nombre"):
            return None
        return bool(d.get("desdeConfirmar")) or d.get("fiable") is False
    return _por_lado(lado)


def _banco_hoy(c, l: str) -> str:
    from backend.analisis.parte import dt_del_banco
    return c._una_vez(f"efe_banco_hoy_{l}", lambda: dt_del_banco(c.fixture_id, c.equipo(l))) or ""


def _dt_dias(c, l: str, de: str = "") -> float | None:
    """Días del DT en el cargo a la fecha del partido: del parte (`desde` o
    `meses`) o, si la base vio la llegada (sin `desdeConfirmar`), de la base.
    Con `de`, solo si esa fecha es de ese DT (la llegada de otro no sirve)."""
    from backend.identidad import mismo_dt

    def suyo(nombre) -> bool:
        return not de or (nombre or "").strip() == de.strip() or mismo_dt(nombre or "", de)
    u = _utc
    partido = u(_fecha(c))
    if not partido:
        return None
    dt = ((_equipo_parte(c, l) or {}).get("dt")) if c.parte else None
    if isinstance(dt, dict) and suyo(dt.get("nombre")):
        if dt.get("desde") and u(str(dt["desde"])[:10]):
            return (partido - u(str(dt["desde"])[:10])).total_seconds() / 86400
        if dt.get("meses") is not None:
            try:
                return float(dt["meses"]) * _DIAS_MES
            except (TypeError, ValueError):
                pass
    b = _dt_base(c, l)
    if (b and b.get("desde") and not b.get("desdeConfirmar") and u(str(b["desde"])[:10])
            and suyo(b.get("nombre"))):
        return (partido - u(str(b["desde"])[:10])).total_seconds() / 86400
    return None


def _dt_semana(c):
    """El DT llegó, cambió o fue suspendido en los 7 días previos: llegada del
    parte o de la base a menos de 7 días, `dt.banco` declarado (suspendido,
    ausente) o el banco de la hoja distinto del DT de la base."""
    if not c.fx:
        return None
    from backend.identidad import mismo_dt
    def lado(l):
        dt = ((_equipo_parte(c, l) or {}).get("dt")) if c.parte else None
        if isinstance(dt, dict) and dt.get("banco"):
            return True
        base = _dt_base(c, l) or {}
        banco = _banco_hoy(c, l)
        if banco and base.get("nombre") and not mismo_dt(banco, base["nombre"]):
            return True
        dias = _dt_dias(c, l)
        if dias is None:
            return None
        return dias < DT_SEMANA_DIAS
    return _por_lado(lado)


def _dt_de_hoy(c, l: str) -> str:
    banco = _banco_hoy(c, l)
    if banco:
        return banco
    from backend.analisis.parte import DT_SIN_ESTABLECER
    dt = ((_equipo_parte(c, l) or {}).get("dt")) if c.parte else None
    nombre = (dt or {}).get("nombre") if isinstance(dt, dict) else ""
    if nombre and nombre != DT_SIN_ESTABLECER:
        return nombre
    return ((_dt_base(c, l) or {}).get("nombre") or "").strip()


def _dt_dos_partidos(c):
    """El DT de hoy dirigió dos partidos o menos: se cuentan hacia atrás las
    hojas del equipo con ese DT en el banco hasta la primera con otro. Si se
    cortan las hojas antes, cuenta la llegada (`desde`) si se conoce."""
    fecha = _fecha(c)
    if not fecha:
        return None
    from backend.identidad import mismo_dt
    from backend.jugadores import es_nombre_de_dt
    from backend.partido_ajeno import sql_fuera
    def lado(l):
        tid = c.equipo(l)
        hoy = _dt_de_hoy(c, l)
        if not tid or not hoy:
            return None
        ajeno, p = sql_fuera(tid)
        filas = saddb.query(
            "sad", f"""SELECT f.id, (SELECT MAX(a.entrenador) FROM alineaciones a
                                     WHERE a.fixture_id=f.id AND a.team_id=?) AS banco
                       FROM fixtures f WHERE (f.home_team_id=? OR f.away_team_id=?) AND {_FIN}
                         AND f.date < ?{ajeno} ORDER BY f.date DESC LIMIT ?""",
            (tid, tid, tid, fecha, *p, DT_PARTIDOS_MAX + 1))
        n = 0
        for f in filas:
            b = f["banco"] or ""
            if not es_nombre_de_dt(b):
                break                     # hoja sin banco: desde acá no se sabe
            if not mismo_dt(b, hoy):
                return True               # el anterior era otro DT: lleva n ≤ 2
            n += 1
            if n > DT_PARTIDOS_MAX:
                return False
        dias = _dt_dias(c, l, hoy)
        if dias is None:
            return None
        desde = (_utc(fecha) - timedelta(days=dias)).strftime("%Y-%m-%d %H:%M:%S")
        # la base tiene que cubrir la llegada: sin partidos de antes, contar
        # desde `desde` cuenta lo que falta en la base, no lo que dirigió
        cubre = saddb.query_one(
            "sad", f"SELECT 1 AS x FROM fixtures f WHERE (f.home_team_id=? OR f.away_team_id=?) "
                   f"AND {_FIN} AND f.date < ?{ajeno} LIMIT 1", (tid, tid, desde, *p))
        if not cubre:
            return None
        cuenta = saddb.query_one(
            "sad", f"SELECT COUNT(*) AS n FROM fixtures f WHERE (f.home_team_id=? OR f.away_team_id=?) "
                   f"AND {_FIN} AND f.date >= ? AND f.date < ?{ajeno}", (tid, tid, desde, fecha, *p))
        return int(cuenta["n"]) <= DT_PARTIDOS_MAX
    return _por_lado(lado)


# ── competición y etiquetas del calendario ───────────────────────────────────
def _copa(c):
    """Copa nacional o internacional de clubes (no liga)."""
    if not c.fx:
        return None
    from backend.analisis import escala
    from backend.analisis.parte import _internacionales_de_clubes
    lid = c.fx.get("league_id")
    if lid in _internacionales_de_clubes() or escala.es_copa(lid, c.fx.get("liga") or ""):
        return True
    return bool(escala.copas_nacionales([c.fixture_id]).get(c.fixture_id))


def _club_peruano(c):
    if not c.fx:
        return None
    def lado(l):
        from backend.analisis.disparo import pais_equipo
        p = pais_equipo(c, l)   # el del equipo o, si falta, el de la liga
        return None if not p else p in ("peru", "perú")
    return _por_lado(lado)


def _etiquetas(c, l: str) -> list[dict] | None:
    """Las etiquetas G2 que el calendario le pone al equipo `l` como rival del otro."""
    def leer():
        from backend import calendario as cal
        fx = c.fx
        eq, otro = c.equipo(l), c.equipo(_OTRO[l])
        if not fx or not eq or not otro:
            return None
        return cal.etiquetas_de_rival(eq, l == "a", fx.get("league_id"), fx.get("league_season"),
                                      str(fx.get("date") or "")[:10], cal._ciudad(otro), equipo_id=otro)
    return c._una_vez(f"efe_etiquetas_{l}", leer)


def _con_etiqueta(c, codigo: str, sin_dato=None):
    def lado(l):
        et = _etiquetas(c, l)
        if et is None:
            return None
        if any(e.get("codigo") == codigo for e in et):
            return True
        return None if sin_dato and sin_dato(l) else False
    return _por_lado(lado)


def _bloque_bajo(c):
    from backend import calendario as cal
    return _con_etiqueta(c, "BLOQUE_BAJO", lambda l: cal._formacion_dominante(c.equipo(l)) is None)


def _equipo_sorpresa(c):
    from backend import calendario as cal
    def sin_gap(l):
        g = cal._gap(c.equipo(l), str(c.fx.get("date") or "")[:10])
        return not g or g.get("gap") is None
    return _con_etiqueta(c, "EQUIPO_SORPRESA", sin_gap)


def _clasico(c):
    return _con_etiqueta(c, "CLASICO")


# ── la serie del equipo ──────────────────────────────────────────────────────
def _racha_sin_ganar(c):
    """Los últimos tres partidos de LIGA terminados, ninguno ganado."""
    fecha = _fecha(c)
    if not fecha:
        return None
    from backend.analisis import escala
    from backend.partido_ajeno import sql_fuera
    fuera = escala._fuera_de_liga()
    def lado(l):
        tid = c.equipo(l)
        if not tid:
            return None
        ajeno, p = sql_fuera(tid)
        filas = saddb.query(
            "sad", f"""SELECT f.home_team_id, f.league_id, l.name AS liga, {_GH} AS gh, {_GA} AS ga
                       FROM fixtures f LEFT JOIN leagues l ON l.id=f.league_id
                       WHERE (f.home_team_id=? OR f.away_team_id=?) AND {_FIN}
                         AND {_GH} IS NOT NULL AND {_GA} IS NOT NULL AND f.date < ?{ajeno}
                       ORDER BY f.date DESC LIMIT 20""", (tid, tid, fecha, *p))
        liga = [f for f in filas if f["league_id"] and f["league_id"] not in fuera
                and not escala.es_copa(f["league_id"], f["liga"] or "")][:SIN_GANAR]
        if len(liga) < SIN_GANAR:
            return None
        def gano(f):
            local = f["home_team_id"] == tid
            return (f["gh"] > f["ga"]) if local else (f["ga"] > f["gh"])
        return not any(gano(f) for f in liga)
    return _por_lado(lado)


def _tres_en_condicion(c):
    """Tres partidos o más de la ventana del motor (los últimos 20 terminados)
    en la condición de hoy: el local de local, el visitante de visita."""
    fecha = _fecha(c)
    if not fecha:
        return None
    from backend.analisis.ventana_nivel import VENTANA
    def lado(l):
        tid = c.equipo(l)
        if not tid:
            return None
        filas = saddb.query(
            "sad", f"""SELECT f.home_team_id FROM fixtures f
                       WHERE (f.home_team_id=? OR f.away_team_id=?) AND {_FIN} AND f.date < ?
                       ORDER BY f.date DESC LIMIT ?""", (tid, tid, fecha, VENTANA))
        if not filas:
            return None
        n = sum(1 for f in filas if (f["home_team_id"] == tid) == (l == "a"))
        return n >= EN_CONDICION
    return _por_lado(lado)


def _k_insuficientes(c):
    """La serie de K del equipo (constants.db) antes del partido, vacía o más
    corta que la ventana del motor."""
    fecha = _fecha(c)
    if not fecha:
        return None
    from backend.analisis.ventana_nivel import VENTANA
    def lado(l):
        tid = c.equipo(l)
        if not tid:
            return None
        fila = saddb.query_one("constants", "SELECT COUNT(*) AS n FROM constants WHERE team_id=? AND date < ?",
                               (tid, fecha))
        return int(fila["n"] if fila else 0) < VENTANA
    return _por_lado(lado)


# ── del partido ──────────────────────────────────────────────────────────────
def _matchup_no_neutro(c):
    """`matchup.diagnostico` del parte FAVORABLE o DESFAVORABLE."""
    m = (c.parte or {}).get("matchup") if c.parte else None
    if not isinstance(m, dict) or not m.get("diagnostico"):
        return None
    return str(m["diagnostico"]).upper() in ("FAVORABLE", "DESFAVORABLE")


def _misma_base(c):
    """Sin ESCALA-LIGAS, ningún recién ascendido y los dos DT con seis meses o
    más. Uno de los tres que falla basta para el no; el sí pide los tres."""
    if not c.fx:
        return None
    from backend.analisis import parte as _parte
    from backend.analisis.disparo import _evaluar
    fx = c._una_vez("efe_fx_parte", lambda: _parte._fixture(c.fixture_id))
    if not fx:
        return None
    escala = bool(_parte.alerta_escala(fx, {"a": fx["home_name"], "b": fx["away_name"]}))
    ascendido = _evaluar("ascendido", c)
    dias = [_dt_dias(c, l) for l in LADOS]
    if escala or ascendido is True or any(d is not None and d < MISMA_BASE_MESES * _DIAS_MES for d in dias):
        return False
    if ascendido is None or any(d is None for d in dias):
        return None
    return True


def _nada_en_juego(c):
    """Sin dato a propósito: ver el docstring del módulo."""
    return None


CONDICIONES = {
    "arqueros_alternados": _arqueros_alternados,
    "bajas_api": _bajas_api,
    "banco_decisivo": _banco_decisivo,
    "bloque_bajo": _bloque_bajo,
    "clasico": _clasico,
    "club_peruano": _club_peruano,
    "copa": _copa,
    "dt_desde_por_confirmar": _dt_desde_por_confirmar,
    "dt_dos_partidos": _dt_dos_partidos,
    "dt_semana": _dt_semana,
    "dt_sin_base": _dt_sin_base,
    "equipo_sorpresa": _equipo_sorpresa,
    "goleador_al_banco": _goleador_al_banco,
    "hoja_incompleta": _hoja_incompleta,
    "k_insuficientes": _k_insuficientes,
    "matchup_no_neutro": _matchup_no_neutro,
    "misma_base": _misma_base,
    "nada_en_juego": _nada_en_juego,
    "once_tardio": _once_tardio,
    "racha_sin_ganar": _racha_sin_ganar,
    "sancionados": _sancionados,
    "sin_formacion": _sin_formacion,
    "sistema_distinto_hoja": _sistema_distinto_hoja,
    "tres_en_condicion": _tres_en_condicion,
    "zona_reducida": _zona_reducida,
}
