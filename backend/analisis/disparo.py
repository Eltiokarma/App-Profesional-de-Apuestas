"""El motor de fichas: qué fichas de los skills disparan en cada partido (DEUDA 51, etapa 3).

El diagnóstico del punto 51: una regla sin sitio en el parte no se cumple, y su
ausencia no se ve. Este módulo dice, partido por partido, qué fichas rigen, por
qué, y deja que cada aviso del recibo nombre la suya.

Tres piezas:

- **las condiciones** (`CONDICIONES`, `condiciones()`): predicados del partido
  que salen de la base (fixture, liga, once, TDE, DTP, reventón, motor, cuota,
  sanciones). Cada una devuelve True, False o **None cuando no hay dato**.
  Sumar una es agregar una línea al diccionario.
- **el disparo** (`disparadas()`): una ficha vale si es `siempre`; si cumple su
  `dispara` (una alerta presente, un campo del parte no vacío, una condición
  True); o si es `dato`/`parte` sin `dispara` o con todo lo suyo sin dato. Falla
  hacia ABIERTO: una regla no se pierde porque no se pudo evaluar.
- **el recibo por id** (`anotar_recibo()`): cada alerta, `faltan` y rechazo del
  recibo lleva `fichas`, las que nombran su código en `chequeo` o en
  `dispara.alerta`. El mapa código → fichas se arma una vez del catálogo.

Además `sellar()` guarda con el parte las fichas que regían al depositarlo
(`fichasDisparadas`), para que el veredicto juzgue con las de ANTES del partido.
Es un dato calculado: si llega en el POST se ignora (eco).

Nada de esto toca un número del motor ni un umbral calibrado: los cortes que
usa (el protector del TDE, el riesgo del reventón, el récord de la burbuja)
son los que ya calculan sus módulos.
"""
from __future__ import annotations

import glob
import json
import os
import re
from functools import lru_cache
from typing import Callable

from backend import db as saddb
from backend.analisis import fichas as _fichas

LADOS = ("a", "b")


# ── el contexto del partido: cada insumo se calcula una vez y solo si se pide ──
class Contexto:
    """Lo que las condiciones leen de un partido. Perezoso: una condición que
    nadie pide no calcula el reventón ni el TDE. Un insumo que falla queda en
    None y las condiciones que lo usan responden None (sin dato)."""

    def __init__(self, fixture_id: int, parte: dict | None = None):
        self.fixture_id = int(fixture_id)
        self.parte = parte
        self._cache: dict = {}

    def _una_vez(self, clave: str, fn: Callable):
        if clave not in self._cache:
            try:
                self._cache[clave] = fn()
            except Exception as e:  # noqa: BLE001 — un insumo caído es «sin dato», no tumba el disparo
                self._cache[clave] = None
                self._cache.setdefault("_errores", {})[clave] = str(e)
        return self._cache[clave]

    @property
    def fx(self) -> dict | None:
        def leer():
            f = saddb.query_one(
                "sad",
                "SELECT f.*, l.name AS liga, l.country AS pais_liga, ht.name AS home_name, at.name AS away_name, "
                "ht.country AS home_pais, at.country AS away_pais "
                "FROM fixtures f LEFT JOIN leagues l ON l.id=f.league_id "
                "LEFT JOIN teams ht ON ht.id=f.home_team_id LEFT JOIN teams at ON at.id=f.away_team_id "
                "WHERE f.id=?", (self.fixture_id,))
            return dict(f) if f else None
        return self._una_vez("fx", leer)

    def equipo(self, lado: str) -> int | None:
        fx = self.fx
        return (fx or {}).get("home_team_id" if lado == "a" else "away_team_id")

    @property
    def tde(self) -> dict | None:
        from backend.analisis import tde as _tde
        return self._una_vez("tde", lambda: _tde.ficha(self.fixture_id))

    @property
    def dtp(self) -> dict | None:
        from backend.analisis import dtp_cowork
        return self._una_vez("dtp", lambda: dtp_cowork.ficha(self.fixture_id))

    @property
    def reventon(self) -> dict | None:
        from backend.analisis import parte as _parte
        return self._una_vez("reventon", lambda: _parte._reventon_calculado(_parte._fixture(self.fixture_id)))

    @property
    def prediccion(self) -> dict | None:
        from backend.analisis import parte as _parte
        return self._una_vez("prediccion", lambda: _parte._prediccion_o_nada(self.fixture_id))

    @property
    def cuota(self) -> dict | None:
        """{tiene: bool}. Solo si hay 1X2 de la casa: el número no sale de acá
        (con el token de Cowork, la cuota se abre después del ciego)."""
        from backend.analisis.lecciones import cuotas_mercado
        return self._una_vez("cuota", lambda: {"tiene": self.fixture_id in cuotas_mercado([self.fixture_id])})

    @property
    def sanciones(self) -> dict | None:
        from backend import sanciones as _s
        return self._una_vez("sanciones", lambda: _s.de_fixture(self.fixture_id) or None)

    def once(self, lado: str) -> list[dict] | None:
        """Los titulares de la hoja de ESTE partido (con id y posición), o None."""
        def leer():
            tid = self.equipo(lado)
            if not tid:
                return None
            filas = saddb.query("sad", "SELECT player_id, posicion FROM alineaciones "
                                       "WHERE fixture_id=? AND team_id=? AND titular=1", (self.fixture_id, tid))
            return [dict(f) for f in filas] if len(filas) >= 7 else None  # media alineación no es un once
        return self._una_vez(f"once_{lado}", leer)

    def once_de(self, fixture_id: int | None, lado: str) -> list[dict] | None:
        def leer():
            tid = self.equipo(lado)
            if not fixture_id or not tid:
                return None
            filas = saddb.query("sad", "SELECT player_id, posicion FROM alineaciones "
                                       "WHERE fixture_id=? AND team_id=? AND titular=1", (fixture_id, tid))
            return [dict(f) for f in filas] if len(filas) >= 7 else None
        return self._una_vez(f"once_{fixture_id}_{lado}", leer)


def _alguno(valores) -> bool | None:
    """True si algún lado da True; False si todos dan False; None si no hay
    con qué afirmar ni negar (un lado False y el otro sin dato no es False)."""
    vs = list(valores)
    if any(v is True for v in vs):
        return True
    if vs and all(v is False for v in vs):
        return False
    return None


def _por_lado(fn: Callable[[str], bool | None]) -> bool | None:
    return _alguno(fn(l) for l in LADOS)


# ── competición ──────────────────────────────────────────────────────────────
def _copa_nacional(c: Contexto):
    if not c.fx:
        return None
    from backend.analisis import escala
    return bool(escala.copas_nacionales([c.fixture_id]).get(c.fixture_id))


def _amistoso(c: Contexto):
    if not c.fx:
        return None
    from backend.analisis import escala
    return c.fx.get("league_id") in escala.AMISTOSOS or bool(re.search(r"friendl", c.fx.get("liga") or "", re.I))


def _liga_peru(c: Contexto):
    if not c.fx or not c.fx.get("pais_liga"):
        return None
    return str(c.fx["pais_liga"]).strip().lower() in ("peru", "perú")


def _eliminatoria(c: Contexto):
    if not c.fx:
        return None
    from backend import eliminatoria as elim
    ronda = c.fx.get("league_round")
    if ronda:
        return elim.es_eliminatoria(ronda)
    from backend.analisis import escala
    # sin ronda en la base: una liga no es llave; de una copa no se afirma
    return False if escala.es_liga(c.fx.get("league_id")) else None


def _partido_de_vuelta(c: Contexto):
    e = _eliminatoria(c)
    if e is not True:
        return e
    from backend import eliminatoria as elim
    return elim._ida(c.fx) is not None


def _rival_internacional(c: Contexto):
    """El rival es de otro país: torneo internacional de clubes, o los dos
    equipos con país distinto en la base."""
    if not c.fx:
        return None
    from backend.analisis.parte import _internacionales_de_clubes
    if c.fx.get("league_id") in _internacionales_de_clubes():
        return True
    pa, pb = pais_equipo(c, "a"), pais_equipo(c, "b")
    if not pa or not pb:
        return None
    return pa != pb


# Países que no son un país: la liga de los amistosos de clubes y las de
# selecciones vienen así de API-Football, y ahí la liga no dice de dónde es cada uno.
_PAIS_NO_PAIS = {"world", "europe", "south-america", "south america", "africa", "asia", "oceania",
                 "north-america", "north america", "central america"}


def pais_equipo(c: Contexto, lado: str) -> str | None:
    """El país del equipo `lado`, en minúsculas. Primero el del equipo en la
    base; si la ingesta no lo guardó (en producción `teams.country` viene vacío:
    `rival_internacional` y `club_peruano` daban None en los 112 partes de la
    etapa 5), el de la liga, salvo en un torneo internacional de clubes o en una
    liga sin país: ahí no se adivina."""
    fx = c.fx
    if not fx:
        return None
    p = fx.get("home_pais" if lado == "a" else "away_pais")
    if p and str(p).strip():
        return str(p).strip().lower()
    from backend.analisis.parte import _internacionales_de_clubes
    if fx.get("league_id") in _internacionales_de_clubes():
        return None
    pl = str(fx.get("pais_liga") or "").strip().lower()
    return pl if pl and pl not in _PAIS_NO_PAIS else None


# ── el once ──────────────────────────────────────────────────────────────────
def _con_once(c: Contexto):
    if not c.fx:
        return None
    return all(c.once(l) for l in LADOS)


def _sin_once(c: Contexto):
    v = _con_once(c)
    return None if v is None else not v


def _arquero(filas: list[dict] | None):
    if not filas:
        return None
    gk = [f["player_id"] for f in filas if str(f.get("posicion") or "").upper().startswith("G")]
    return gk[0] if len(gk) == 1 else None


def _arquero_nuevo(c: Contexto):
    """El arquero titular de hoy no es el del partido anterior (por id de la hoja)."""
    def lado(l):
        hoy = _arquero(c.once(l))
        ant = ((c.dtp or {}).get(l) or {}).get("partidoAnterior") or {}
        antes = _arquero(c.once_de(ant.get("fixtureId"), l))
        if hoy is None or antes is None:
            return None
        return hoy != antes
    return _por_lado(lado)


def _sin_carriles(c: Contexto):
    def lado(l):
        xi = ((((c.dtp or {}).get(l) or {}).get("partidoAnterior") or {}).get("xi")) or {}
        if xi.get("sinCarriles"):
            return True
        return False if xi.get("titulares") else None
    return _por_lado(lado)


# ── DT y plantel ─────────────────────────────────────────────────────────────
def _fecha_1(c: Contexto):
    def lado(l):
        d = (c.dtp or {}).get(l)
        return None if not isinstance(d, dict) or "primeraFecha" not in d else bool(d["primeraFecha"])
    return _por_lado(lado)


def _cambio_dt_reciente(c: Contexto):
    def lado(l):
        f1 = ((c.tde or {}).get("f1") or {}).get(l)
        return None if not isinstance(f1, dict) else bool(f1.get("cambioDt"))
    return _por_lado(lado)


_INTERINO = re.compile(r"interin", re.I)


def _dt_interino(c: Contexto):
    """Lo dice el parte (el DT de cada lado); antes del parte no hay dato."""
    if not c.parte:
        return None
    def lado(l):
        dt = ((c.parte.get("equipos") or {}).get(l) or {}).get("dt")
        if not dt:
            return None
        return bool(_INTERINO.search(json.dumps(dt, ensure_ascii=False)))
    return _por_lado(lado)


def _ascendido(c: Contexto):
    if not c.fx:
        return None
    from backend.calendario import _es_ascendido
    return _por_lado(lambda l: _es_ascendido(c.equipo(l), c.fx.get("league_id"), c.fx.get("league_season")))


def _expulsion_reciente(c: Contexto):
    """Una roja (o doble amarilla) del último partido de la competición, de un
    jugador o del cuerpo técnico, que pesa sobre este partido."""
    s = c.sanciones
    if not s:
        return None
    def lado(l):
        d = s.get(l) or {}
        rojas = [x for x in d.get("sancionados") or [] if x.get("tipo") in ("roja", "doble_amarilla")]
        if rojas or d.get("cuerpoTecnico"):
            return True
        # sin eventos de la competición en la base no se afirma que no hubo
        return None if str(d.get("conteoParcial") or "").startswith("0 de") else False
    return _por_lado(lado)


def _calendario_exigente(c: Contexto):
    def lado(l):
        f2 = ((c.tde or {}).get("f2") or {}).get(l)
        if not isinstance(f2, dict):
            return None
        return bool(f2.get("exigenciaProxima")) or f2.get("senalCalendario") == "duro"
    return _por_lado(lado)


# ── motor y cuota ────────────────────────────────────────────────────────────
def _sin_motor(c: Contexto):
    if not c.fx:
        return None
    p1a = (c.tde or {}).get("p1a") or {}
    return c.prediccion is None or bool(p1a.get("nivelPorDefecto"))


def _con_cuota(c: Contexto):
    q = c.cuota
    return None if q is None else q["tiene"]


def _sin_cuota(c: Contexto):
    v = _con_cuota(c)
    return None if v is None else not v


def _p1a(c: Contexto) -> dict | None:
    p = (c.tde or {}).get("p1a")
    if not isinstance(p, dict) or p.get("sinDato") or p.get("margen") is None or p.get("umbral") is None:
        return None
    return p


def _favorito_claro(c: Contexto):
    """El protector del TDE (μ_partido) pasa su umbral: el corte es el del TDE."""
    p = _p1a(c)
    return None if p is None else p["margen"] >= p["umbral"]


def _margen_mu_bajo(c: Contexto):
    p = _p1a(c)
    return None if p is None else p["margen"] < p["umbral"]


# ── burbujas y rachas ────────────────────────────────────────────────────────
def _rev_lado(c: Contexto, l: str) -> dict | None:
    r = (c.reventon or {}).get(l)
    return r if isinstance(r, dict) and not r.get("error") else None


def _riesgo_reventon_alto(c: Contexto):
    def lado(l):
        r = _rev_lado(c, l)
        nivel = ((r or {}).get("riesgo") or {}).get("nivel")
        return None if not nivel or nivel == "sin base" else nivel in ("alto", "muy alto")
    return _por_lado(lado)


def _k_extremo(c: Contexto):
    def lado(l):
        r = _rev_lado(c, l)
        if r is None:
            return None
        return bool((r.get("extremo") or {}).get("activo"))
    return _por_lado(lado)


# la regla de racha del reventón (burbuja.py: «en la mediana de racha … o más»)
_RACHA_EN_MEDIANA = re.compile(r"en la mediana de racha")


def _racha_larga(c: Contexto):
    """La racha actual llegó a la mediana de las que reventaron (el punto de
    racha del riesgo) o es récord del equipo."""
    def lado(l):
        r = _rev_lado(c, l)
        if r is None or not r.get("riesgo"):
            return None
        if (r.get("extremo") or {}).get("rachaRecord"):
            return True
        return any(_RACHA_EN_MEDIANA.search(m) for m in (r["riesgo"].get("motivos") or []))
    return _por_lado(lado)


CONDICIONES: dict[str, Callable[[Contexto], bool | None]] = {
    # competición
    "copa_nacional": _copa_nacional,
    "amistoso": _amistoso,
    "liga_peru": _liga_peru,
    "eliminatoria": _eliminatoria,
    "partido_de_vuelta": _partido_de_vuelta,
    "rival_internacional": _rival_internacional,
    # once
    "sin_once": _sin_once,
    "con_once": _con_once,
    "arquero_nuevo": _arquero_nuevo,
    "sin_carriles": _sin_carriles,
    # DT y plantel
    "fecha_1": _fecha_1,
    "cambio_dt_reciente": _cambio_dt_reciente,
    "dt_interino": _dt_interino,
    "ascendido": _ascendido,
    "expulsion_reciente": _expulsion_reciente,
    "calendario_exigente": _calendario_exigente,
    # motor y cuota
    "sin_motor": _sin_motor,
    "con_cuota": _con_cuota,
    "sin_cuota": _sin_cuota,
    "favorito_claro": _favorito_claro,
    "margen_mu_bajo": _margen_mu_bajo,
    # burbujas y rachas
    "riesgo_reventon_alto": _riesgo_reventon_alto,
    "k_extremo": _k_extremo,
    "racha_larga": _racha_larga,
}


# Las condiciones de cada skill viven en su propio módulo
# (`backend/analisis/condiciones_<skill>.py`, cada uno con su dict CONDICIONES
# sobre este mismo `Contexto`). Se suman acá; una condición repetida es un error
# de programación y la guardia de `test_disparo` lo marca.
CONDICIONES_SEMILLA = frozenset(CONDICIONES)
MODULOS_CONDICIONES = ("condiciones_tde", "condiciones_dtp", "condiciones_efe", "condiciones_sad")
REPETIDAS: list[tuple[str, str]] = []


def _sumar_modulos() -> None:
    import importlib
    for nombre in MODULOS_CONDICIONES:
        try:
            mod = importlib.import_module(f"backend.analisis.{nombre}")
        except ModuleNotFoundError as e:
            if e.name == f"backend.analisis.{nombre}":
                continue
            raise
        for k, fn in getattr(mod, "CONDICIONES", {}).items():
            if k in CONDICIONES:
                REPETIDAS.append((k, nombre))
                continue
            CONDICIONES[k] = fn


def _evaluar(nombre: str, ctx: Contexto) -> bool | None:
    fn = CONDICIONES.get(nombre)
    if fn is None:
        return None
    clave = f"cond:{nombre}"
    if clave not in ctx._cache:
        try:
            v = fn(ctx)
            ctx._cache[clave] = v if v is None else bool(v)
        except Exception as e:  # noqa: BLE001 — una condición que falla es «sin dato»: la ficha falla hacia abierto
            ctx._cache[clave] = None
            ctx._cache.setdefault("_errores", {})[nombre] = str(e)
    return ctx._cache[clave]


def _parte_guardado(fixture_id: int) -> dict | None:
    from backend.analisis import parte as _parte
    try:
        with _parte._conectar() as con:
            fila = con.execute("SELECT parte_json FROM parte_cowork WHERE fixture_id=?", (int(fixture_id),)).fetchone()
    except Exception:  # noqa: BLE001 — sin tabla de partes todavía: el disparo sale del expediente
        return None
    try:
        return json.loads(fila["parte_json"]) if fila else None
    except (ValueError, TypeError):
        return None


def condiciones(fixture_id: int, parte: dict | None = None) -> dict[str, bool | None]:
    """Todas las condiciones del catálogo para este partido (None = sin dato)."""
    ctx = Contexto(fixture_id, parte if parte is not None else _parte_guardado(fixture_id))
    return {n: _evaluar(n, ctx) for n in CONDICIONES}


# ── las condiciones que los skills nombran ───────────────────────────────────
def _condiciones_yaml() -> set[str]:
    """Los nombres de `.claude/skills/*/condiciones.yaml`, si existen (en
    desarrollo y en CI; la imagen de Railway no lleva `.claude/`). Se aceptan
    una lista de nombres, una lista de {id|nombre: …} o un dict por nombre."""
    nombres: set[str] = set()
    try:
        import yaml
    except ImportError:
        return nombres
    for p in glob.glob(os.path.join(_fichas.SKILLS_DIR, "*", "condiciones.yaml")):
        try:
            d = yaml.safe_load(open(p, encoding="utf-8")) or {}
        except Exception as e:  # noqa: BLE001 — un yaml a medio escribir no tumba el disparo; se dice
            print(f"[disparo] {p}: no se pudo leer ({e})", flush=True)
            continue
        if isinstance(d, dict) and "condiciones" in d:
            d = d["condiciones"]
        if isinstance(d, dict):
            nombres |= {str(k) for k in d}
        elif isinstance(d, list):
            for x in d:
                if isinstance(x, str):
                    nombres.add(x)
                elif isinstance(x, dict) and (x.get("id") or x.get("nombre")):
                    nombres.add(str(x.get("id") or x.get("nombre")))
    return nombres


def condiciones_nombradas() -> set[str]:
    """Las condiciones que el catálogo de fichas (o un condiciones.yaml) usa."""
    usadas = set(_condiciones_yaml())
    for f in _fichas.catalogo().values():
        usadas |= set(((f.get("dispara") or {}).get("condicion")) or [])
    return usadas


# ── los campos del parte ─────────────────────────────────────────────────────
def _vacio(v) -> bool:
    return v is None or v == "" or v == [] or v == {} or (isinstance(v, str) and not v.strip())


def valores_de(obj, ruta: str) -> list:
    """Los valores de `ruta` en el parte. Acepta las dos convenciones de los
    skills: `dtp.bloques[].cierre` (lista marcada) y `tde.bloques.reasignacion`
    (sin marca): se quita `[]` y cada tramo que cae en una lista recorre todos
    sus elementos. `x[0]` toma un elemento; `{lado}` o `<lado>` recorren a y b."""
    def aplanar(vs):
        out = []
        for v in vs:
            out.extend(aplanar(v) if isinstance(v, list) else [v])
        return out

    actuales = aplanar([obj])
    for seg in [s for s in ruta.strip().split(".") if s]:
        m = re.fullmatch(r"([^\[\]]*)(?:\[(\d*)\])?", seg)
        nombre, idx = (m.group(1), m.group(2)) if m else (seg, None)
        sig = []
        for o in actuales:
            if not isinstance(o, dict):
                continue
            hijos = [o.get(l) for l in LADOS] if nombre in ("{lado}", "<lado>", "{l}") else [o.get(nombre)]
            for h in hijos:
                if idx and isinstance(h, list):
                    h = h[int(idx)] if int(idx) < len(h) else None
                sig.append(h)
        actuales = aplanar(sig)
    return actuales


def campo_lleno(parte: dict, ruta: str) -> bool:
    return any(not _vacio(v) for v in valores_de(parte, ruta))


# ── las alertas ──────────────────────────────────────────────────────────────
# las que se calculan sin parte, desde la base: sin parte, su ausencia es un «no»
ALERTAS_SIN_PARTE = {"K-EXTREMO", "K-CERCA-EXTREMO", "K-EXTREMO-CONDICION", "K-CERCA-EXTREMO-CONDICION",
                     "ESCALA-LIGAS"}


def _alertas_sin_parte(ctx: Contexto) -> set[str]:
    from backend.analisis import parte as _parte
    fx = _parte._fixture(ctx.fixture_id)
    if not fx:
        return set()
    nombres = {"a": fx["home_name"], "b": fx["away_name"]}
    out = [a.get("codigo") for a in _parte.alertas_extremo(ctx.reventon, nombres)]
    out += [a.get("codigo") for a in _parte.alerta_escala(fx, nombres)]
    return {c for c in out if c}


def _codigos(lista) -> set[str]:
    return {str(a.get("codigo")) for a in lista or [] if isinstance(a, dict) and a.get("codigo")}


# ── el disparo ───────────────────────────────────────────────────────────────
def disparadas(fixture_id: int, parte: dict | None = None, alertas: list | None = None,
               ctx: Contexto | None = None) -> dict:
    """Por skill, los ids de las fichas que valen en este partido, con `porQue`.

    `parte` es el parte normalizado (si no se da, el guardado; si no hay, se
    dispara desde el expediente). `alertas` son las del recibo recalculado
    (alertasAlLeer, faltan con código); sin ellas y con un parte guardado se
    piden las que el GET le pondría."""
    if parte is None:
        parte = _parte_guardado(fixture_id)
    ctx = ctx or Contexto(fixture_id, parte)
    con_parte = parte is not None
    if con_parte:
        presentes = _codigos(parte.get("alertas"))
        if alertas is None:
            from backend.analisis import parte as _parte
            alertas = _parte._alertas_al_leer(int(fixture_id))
        presentes |= _codigos(alertas)
    else:
        presentes = _codigos(alertas) | _alertas_sin_parte(ctx)

    skills: dict[str, list[str]] = {}
    por_que: dict[str, list[str]] = {}
    usadas: set[str] = set()
    for skill in _fichas.skills():
        ids = []
        for f in _fichas._datos()["skills"][skill]["fichas"]:
            motivos = _motivos(f, ctx, presentes, con_parte, usadas)
            if motivos:
                ids.append(f["id"])
                por_que[f["id"]] = motivos
        skills[skill] = ids
    usadas |= _condiciones_yaml()
    return {
        "fixtureId": int(fixture_id),
        "conParte": con_parte,
        "skills": skills,
        "porQue": por_que,
        "condicionesNoImplementadas": sorted(n for n in usadas if n not in CONDICIONES),
        "condicionesSinDato": sorted(n for n in usadas if n in CONDICIONES and _evaluar(n, ctx) is None),
    }


# ── las fichas del cierre (16/12/2026, incidencia 1584) ──────────────────────
# El sello (`fichasDisparadas`) guarda las de ANTES del pitazo, y está bien: el
# veredicto no juzga con lo que se supo después. Pero hay fichas hechas PARA el
# cierre, que disparan por un hecho del partido (la roja, los goles, la rama que
# se jugó) o se escriben en el cierre o el veredicto (DTP-M5-rehacer-tardio,
# `cierre.m5`): esas nunca pueden estar en el sello, y la lección que las citaba
# salía con LECCION-ID-NO-DISPARO (Girona–Alavés, Castellón–Albacete,
# Cartagena–Sevilla, Atromitos–AEK) y el analista la movía a una ficha vecina.
def es_de_cierre(f: dict) -> bool:
    """¿La ficha es del cierre? Dispara por una condición del partido jugado o
    se escribe en el cierre o el veredicto."""
    from backend.analisis.condiciones_tde import CIERRE
    if set(((f.get("dispara") or {}).get("condicion")) or []) & CIERRE:
        return True
    donde = str(f.get("se_escribe_en") or "").strip().strip("'\"").lower()
    return donde.startswith("cierre") or "veredicto" in donde


def de_cierre_que_disparan(fixture_id: int) -> set[str]:
    """Las fichas del cierre que disparan HOY en el partido (con el partido
    jugado a la vista). Solo las del cierre: una de antes del pitazo sigue
    saliendo del sello."""
    cat = _fichas.catalogo()
    d = disparadas(int(fixture_id))
    return {i for ids in d["skills"].values() for i in ids if es_de_cierre(cat.get(i) or {})}


# Rutas que solo existen después del partido (el veredicto): antes del final
# cuentan como «no», no como «sin dato» (etapa 5, 20/12/2026).
CAMPOS_DEL_VEREDICTO = ("veredicto.",)


def _motivos(f: dict, ctx: Contexto, presentes: set[str], con_parte: bool, usadas: set[str]) -> list[str]:
    """Por qué vale la ficha ([] si no vale)."""
    if f.get("disparo") == "siempre":
        return ["siempre"]
    d = f.get("dispara") or {}
    if not any(d.get(k) for k in ("alerta", "campo", "condicion")):
        return [f"{f.get('disparo') or 'sin disparo'} sin `dispara`: vale siempre (falla hacia abierto)"]
    si, sin_dato, no = [], [], 0
    for cod in d.get("alerta") or []:
        if cod in presentes:
            si.append(f"alerta {cod}")
        elif con_parte or cod in ALERTAS_SIN_PARTE:
            no += 1
        else:
            sin_dato.append(f"alerta {cod}")
    for ruta in d.get("campo") or []:
        if ruta.startswith(CAMPOS_DEL_VEREDICTO) and _evaluar("partido_jugado", ctx) is not True:
            no += 1   # el veredicto se escribe con el partido jugado: antes no hay nada que esperar
        elif not con_parte:
            sin_dato.append(f"campo {ruta}")
        elif campo_lleno(ctx.parte, ruta):
            si.append(f"campo {ruta}")
        else:
            no += 1
    for nombre in d.get("condicion") or []:
        usadas.add(nombre)
        v = _evaluar(nombre, ctx)
        if v is True:
            si.append(f"condición {nombre}")
        elif v is False:
            no += 1
        else:
            sin_dato.append(f"condición {nombre}" + ("" if nombre in CONDICIONES else " (no implementada)"))
    if si:
        return si
    if sin_dato:
        # «o» con lo desconocido (usuario, 15/12/2026): un «no» no tapa un «sin
        # dato»; la ficha a medio saber se manda, para no dejar sin leer una
        # regla que podría aplicar.
        return [f"sin dato ({', '.join(sin_dato)}): falla hacia abierto"]
    return []


# ── el recibo por id ─────────────────────────────────────────────────────────
_SIN_TILDE = str.maketrans("áéíóúÁÉÍÓÚ", "aeiouAEIOU")
# un código lleva al menos una letra (un «0.30» no es un código)
_CODIGO = re.compile(r"(?<![\w.\-])(?=[A-Z0-9.\-]*[A-Z])([A-Z0-9]+(?:[.\-][A-Z0-9]+)+)(?![\w\-])")
_FALTAN = re.compile(r"faltan:([\w.\[\]]+)")
_RECHAZO = re.compile(r"rechazo_(\w+)")


def _claves_de_texto(texto: str) -> set[str]:
    t = (texto or "").translate(_SIN_TILDE)
    claves = set(_CODIGO.findall(t))
    claves |= {f"faltan:{m.rstrip('.')}" for m in _FALTAN.findall(t)}
    claves |= {f"rechazo_{m}" for m in _RECHAZO.findall(t)}
    # las alertas de una sola palabra (DESCONFIAR) se reconocen por la lista del parte
    from backend.analisis.parte import _ALERTAS_CALCULADAS, _ALERTAS_CAPTURADAS
    for c in (_ALERTAS_CALCULADAS | _ALERTAS_CAPTURADAS):
        if "-" not in c and "." not in c and len(c) > 3 and re.search(rf"\b{re.escape(c)}\b", t):
            claves.add(c)
    return claves


@lru_cache(maxsize=1)
def mapa_codigos() -> dict[str, tuple[str, ...]]:
    """Código del recibo → ids de las fichas que lo nombran en `chequeo` o en
    `dispara.alerta`. Se arma una vez del catálogo."""
    mapa: dict[str, list[str]] = {}
    for fid, f in _fichas.catalogo().items():
        if f.get("principio"):
            continue
        claves = _claves_de_texto(str(f.get("chequeo") or ""))
        claves |= set(((f.get("dispara") or {}).get("alerta")) or [])
        for c in claves:
            mapa.setdefault(c, []).append(fid)
    return {c: tuple(v) for c, v in mapa.items()}


def claves_del_aviso(x: dict, clase: str) -> list[str]:
    """Las claves con que un aviso del recibo se busca en el mapa."""
    out = []
    if x.get("codigo"):
        out.append(str(x["codigo"]))
    if clase == "faltan" and x.get("bloque"):
        # «tde.ie (lado a)» es el bloque tde.ie
        b = re.sub(r"\s*\(.*\)\s*$", "", str(x["bloque"])).strip()
        out.append(f"faltan:{b}")
    if clase == "rechazos" and x.get("donde"):
        ultimo = re.sub(r"\[\d*\]", "", str(x["donde"])).split(".")[-1]
        out.append(f"rechazo_{ultimo.translate(_SIN_TILDE)}")
    return out


def fichas_del_aviso(x: dict, clase: str) -> list[str]:
    mapa = mapa_codigos()
    ids: list[str] = []
    for k in claves_del_aviso(x, clase):
        for fid in mapa.get(k, ()):
            if fid not in ids:
                ids.append(fid)
    return ids


# las listas del recibo que llevan avisos con código
LISTAS_RECIBO = ("faltan", "rechazos", "alertasAlLeer", "alertas")


def anotar_recibo(recibo: dict) -> dict:
    """Un solo post-proceso: cada alerta y aviso del recibo lleva `fichas`."""
    for clase in LISTAS_RECIBO:
        lista = recibo.get(clase)
        if not isinstance(lista, list):
            continue
        for x in lista:
            if isinstance(x, dict):
                x["fichas"] = fichas_del_aviso(x, clase)
    return recibo


# ── el sello: qué fichas regían al depositar ─────────────────────────────────
def solo_ids(d: dict) -> dict[str, list[str]]:
    return {s: list(ids) for s, ids in (d.get("skills") or {}).items()}


def sellar(parte: dict, recibo: dict, antes_del_pitazo: bool) -> dict | None:
    """Calcula las fichas disparadas de este depósito y las guarda con el parte.
    Un depósito después del pitazo no pisa las de antes (el veredicto juzga con
    las que regían ANTES del partido). Devuelve lo sellado, o None si no tocó."""
    from backend.analisis import parte as _parte
    from backend.analisis import db as efedb
    fid = int(parte["fixtureId"])
    alertas = list(recibo.get("alertasAlLeer") or []) + [x for x in recibo.get("faltan") or []
                                                         if isinstance(x, dict) and x.get("codigo")]
    d = disparadas(fid, parte, alertas)
    sello = {"en": efedb.ahora(), "antesDelPitazo": bool(antes_del_pitazo), "fichas": solo_ids(d)}
    with _parte._conectar() as con:
        previo = con.execute("SELECT fichas_disparadas_json FROM parte_cowork WHERE fixture_id=?", (fid,)).fetchone()
        if previo and previo["fichas_disparadas_json"] and not antes_del_pitazo:
            try:
                if json.loads(previo["fichas_disparadas_json"]).get("antesDelPitazo"):
                    return None
            except (ValueError, TypeError, AttributeError):
                pass  # un sello ilegible se reemplaza
        con.execute("UPDATE parte_cowork SET fichas_disparadas_json=? WHERE fixture_id=?",
                    (json.dumps(sello, ensure_ascii=False), fid))
    return sello


def resellar_antes_del_pitazo(fixture_id: int) -> dict | None:
    """Rehace el sello con el parte GUARDADO cuando algo que no es el POST lo
    cambia antes del pitazo: el once (`resolver_xi`, que usan `xi`, `xi/auto`,
    el ciclo en vivo y `cerrar_onces_pendientes`) y el DT corregido
    (`corregir_dt`). Después del pitazo no toca nada: el sello de antes manda.

    28/12/2026, incidencia 1626, Anderlecht–St. Truiden (1558716): el parte se
    selló al depositarse (01:59 del 27/12) sin once; el once entró a las 12:05,
    antes del pitazo, la F3 de STVV (zona ATK en 🔴) salió con él y ninguna
    EFE-F3-* llegó al sello. El veredicto citó EFE-F3-segunda-linea y el recibo
    dio LECCION-ID-NO-DISPARO por una ficha que sí regía antes del partido.
    Devuelve lo sellado, o None si no tocó."""
    from backend.analisis import parte as _parte
    from backend.analisis import db as efedb
    fid = int(fixture_id)
    fx = _parte._fixture(fid)
    if not fx or not _parte._antes_del_pitazo(efedb.ahora(), fx["date"]):
        return None
    parte = _parte_guardado(fid)
    if parte is None:
        return None
    parte["fixtureId"] = fid
    return sellar(parte, {"alertasAlLeer": _parte._alertas_al_leer(fid)}, True)


def sellado(crudo: str | None) -> dict:
    """{fichasDisparadas, fichasDisparadasEn} para el GET del parte."""
    try:
        s = json.loads(crudo) if crudo else None
    except (ValueError, TypeError):
        s = None
    if not isinstance(s, dict):
        return {"fichasDisparadas": None, "fichasDisparadasEn": None}
    return {"fichasDisparadas": s.get("fichas") or {}, "fichasDisparadasEn": s.get("en")}


def depositar(parte: dict, recibo: dict, antes_del_pitazo: bool) -> dict:
    """Lo que el POST del parte hace con las fichas: sellar las disparadas y
    anotar el recibo por id. Nunca tumba el depósito."""
    try:
        sellar(parte, recibo, antes_del_pitazo)
    except Exception as e:  # noqa: BLE001 — el parte ya quedó guardado; sin sello, el veredicto usa el GET de fichas
        print(f"[cowork] fichas disparadas: no se pudieron sellar ({e})", flush=True)
    try:
        anotar_recibo(recibo)
    except Exception as e:  # noqa: BLE001 — el recibo sale sin `fichas`, igual que antes de la etapa 3
        print(f"[cowork] recibo por id: no se pudo anotar ({e})", flush=True)
    return recibo


# ── la respuesta del endpoint ────────────────────────────────────────────────
CAMPOS_TEXTO = ("titulo", "regla", "aplica_cuando", "disparo", "se_escribe_en", "verifica", "chequeo",
                "ejemplo", "contraejemplo", "va_con", "cede_ante")


# La forma BREVE es la que carga el analista: la regla, cuándo aplica y dónde se
# escribe (148 K caracteres para ~500 fichas en la demo, contra ~400 K con
# ejemplo, contraejemplo, chequeo y dispara). El detalle completo se pide aparte.
CAMPOS_BREVE = ("titulo", "regla", "aplica_cuando", "se_escribe_en", "va_con", "cede_ante")


# El porqué que no le dice nada al analista: «siempre», la ficha sin `dispara`
# y el campo (es donde se escribe, ya viene en `se_escribe_en`). Fuera de la
# forma breve (~12 K caracteres por partido en la etapa 5); `completo` lo trae.
def _porque_util(motivos: list[str]) -> list[str]:
    return [m for m in motivos if m != "siempre" and "sin `dispara`" not in m and not m.startswith("campo ")]


def _a_medio_saber(motivos: list[str]) -> bool:
    """Solo la dispara un «sin dato» de condición o de alerta: no se sabe si
    aplica. Si el «sin dato» es un campo del parte, el analista lo va a escribir
    (en la etapa 5 casi todos los campos se llenan en el 90-100 % de los partes):
    esa va entera."""
    return (len(motivos) == 1 and motivos[0].startswith("sin dato (")
            and "campo " not in motivos[0])


# Lo que viaja de una ficha a medio saber en la forma breve: para decidir si
# aplica, no para aplicarla. La entera se pide con `?ids=` (etapa 5, 20/12/2026).
CAMPOS_INDICE = ("titulo", "aplica_cuando")


def _skills_de_la_respuesta(skill: str | None, ctx: Contexto) -> list[str]:
    """veredicto-sad juzga un partido jugado: antes del final no se manda
    (~14 K caracteres por partido en los modos partes y rehacer). Pedido por
    `skill`, sale siempre."""
    if skill:
        return [skill]
    jugado = _evaluar("partido_jugado", ctx) is True
    return [s for s in _fichas.skills() if s != "veredicto-sad" or jugado]


def respuesta(fixture_id: int, skill: str | None = None, detalle: str = "breve",
              ids: list[str] | None = None) -> dict:
    """GET /analisis/cowork/{id}/fichas: por skill, los principios y las fichas
    que disparan, con su texto y el porqué.

    `detalle=breve` (por defecto) es lo que carga el analista: la regla, cuándo
    aplica y dónde se escribe, el porqué solo si dice algo (una alerta, una
    condición), y en `aMedioSaber` el índice de las fichas que dispara solo un
    «sin dato» (id, título y cuándo aplica). `completo` trae todo, sin índice.
    `ids` trae esas fichas enteras (forma breve), disparen o no: es como se abre
    una ficha del índice.

    Cada ficha lleva su `historial` (02/01/2027): cuántas lecciones dijeron que se
    sostuvo, que falló o que se aplicó mal, en partidos anteriores a este. Sin
    lecciones, no viene."""
    from backend.analisis import historial as _historial
    ctx = Contexto(fixture_id, _parte_guardado(fixture_id))
    d = disparadas(fixture_id, ctx.parte, None, ctx)
    ctx_conds = {n: _evaluar(n, ctx) for n in CONDICIONES}
    completo = detalle == "completo"
    campos = CAMPOS_TEXTO if completo else CAMPOS_BREVE
    pedidas = set(ids or [])
    hist = _historial.o_nada(fixture_id)
    salida = []
    for s in (_skills_de_la_respuesta(skill, ctx) if not pedidas else _fichas.skills()):
        crudo = _fichas._datos()["skills"][s]
        por_id = {f["id"]: f for f in crudo["fichas"]}

        def forma(fid: str, cs=campos) -> dict:
            return {"id": fid, **{k: por_id[fid].get(k) for k in cs
                                  if completo or por_id[fid].get(k) not in (None, [], "")},
                    **({"historial": hist[fid]} if hist.get(fid) else {})}

        if pedidas:
            elegidas = [fid for fid in por_id if fid in pedidas]
            if not elegidas:
                continue
            salida.append({"skill": s, "principios": [], "total": len(crudo["fichas"]),
                           "fichas": [{**forma(fid), "porQue": d["porQue"].get(fid, [])} for fid in elegidas]})
            continue
        enteras, indice = [], []
        for fid in d["skills"].get(s, []):
            motivos = d["porQue"].get(fid, [])
            if completo:
                enteras.append({**forma(fid), "porQue": motivos})
            elif _a_medio_saber(motivos):
                indice.append(forma(fid, CAMPOS_INDICE))
            else:
                util = _porque_util(motivos)
                enteras.append({**forma(fid), **({"porQue": util} if util else {})})
        bloque = {
            "skill": s,
            "principios": [{"id": p["id"], "texto": p.get("texto")} for p in crudo["principios"]],
            "fichas": enteras,
            "total": len(crudo["fichas"]),
        }
        if not completo:
            bloque["aMedioSaber"] = indice
        salida.append(bloque)
    return {"fixtureId": int(fixture_id), "conParte": d["conParte"], "detalle": detalle, "skills": salida,
            "condiciones": ctx_conds,
            "condicionesSinDato": sorted(set(d["condicionesSinDato"]) | {n for n, v in ctx_conds.items() if v is None}),
            "condicionesNoImplementadas": d["condicionesNoImplementadas"]}


_sumar_modulos()
