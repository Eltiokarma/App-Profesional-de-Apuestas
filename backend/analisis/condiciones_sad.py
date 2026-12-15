"""Las condiciones del disparo de sad-analysis y de veredicto-sad (DEUDA 51, etapa 3).

`disparo._sumar_modulos()` suma este `CONDICIONES` al catálogo semilla. Cada
condición recibe el `Contexto` de `disparo.py` y devuelve True, False o **None
cuando no hay dato** (la ficha falla hacia abierto). Las definiciones están en
`.claude/skills/sad-analysis/condiciones.yaml` y
`.claude/skills/veredicto-sad/condiciones.yaml`; los umbrales, en el texto de
las fichas que las usan (`reglas.yaml`) o en ese yaml. Ninguno se inventa: una
condición cuyo número no está escrito devuelve None (ver `SIN_UMBRAL`).

Tres familias, por de dónde sale el dato:

- **de la base** (liga, sede, calendario, H2H, constantes, reventón, motor,
  goles acotados, F1, banco): lo que ya calculan los insumos del `Contexto` o
  una consulta chica por id de equipo o de fixture;
- **del parte** (espina, guía, marcador, 1X2 publicado, motivos de entrar,
  ramas del TDE): leen `ctx.parte` y sin parte devuelven None;
- **de la cuota** (mercado sin margen, favorito por cuota, doble oportunidad,
  delta): devuelven None mientras el 1X2 ciego del partido no esté sellado
  (`ciego.vigente`), igual que DIV-MOTOR-MERCADO y DC-TRAMPA en
  `recibo_reglas.al_depositar`: el disparo no le abre la casa a Cowork antes
  del sello. Los umbrales de DIV y DC son los de `recibo_reglas` (se llaman
  sus funciones, no se copian).

Nada de esto toca un número del motor ni un punto calibrado.
"""
from __future__ import annotations

from datetime import datetime

from backend import db as saddb

LADOS = ("a", "b")
CLAVES_1X2 = ("local", "empate", "visita")
_FIN = "(status_short IN ('FT','AET','PEN') OR status_long='Match Finished')"

# ── umbrales escritos en las fichas o en condiciones.yaml ───────────────────
# SAD-6B-dc-alineados: «cada uno en dos de cada tres o más»
DC_EXTREMO = 2 / 3
# SAD-6A-perfil-dc-motor: «un rival que no pierde el 60 % o más en su condición»
RIVAL_NO_PIERDE = 0.60
# SAD-5-gap-estructural: «un gap de 0,8 o más en valor absoluto»
GAP_ALTO = 0.8
# SAD-6B-favorito-no-recorta: «el mercado al favorito en 50 % o más»
FAVORITO_50 = 50.0
# SAD-3.5-dos-celdas (condiciones.yaml): «a menos de 2 puntos»
CELDAS_PUNTOS = 2.0
# SAD-J-ley3-primaria: «partido continental en 3-5 días»
CONTINENTAL_DIAS = (3, 5)
# SAD-3.5-margen-apretado: «el rival pierde por dos o más goles el 15 % o menos
# en su condición y el favorito ganó por dos o más en tres o menos de sus últimos diez»
MARGEN_RIVAL_PIERDE2 = 0.15
MARGEN_FAV_GANA2 = 3
MARGEN_FAV_ULTIMOS = 10
# SAD-R-sin-datos: «nunca se emite nivel con menos de 20»
HISTORIA_NIVEL = 20
# SAD-1C-h2h-burbuja: «dos o más victorias seguidas contra el mismo rival»
H2H_RACHA = 2
# SAD-1B-n-subidas: «dos o más ciclos previos … con un margen de una»
CICLOS_PREVIOS = 2
CICLOS_MARGEN = 1
# SAD-1.7f-origen (dato_disparo): «inflada: ganó con ≤ 25 % sin margen en uno de
# sus dos anteriores; construida: 10+ sin perder»
CONSTRUIDA_PARTIDOS = 10
INFLADA_PROB = 25.0
INFLADA_ANTERIORES = 2

# Las que quedan en None a propósito: el texto no da el número que las decide.
SIN_UMBRAL = {
    "rotacion_por_copa": "«en los días vecinos» y «titulares fijos» de la F1 sin número en condiciones.yaml "
                         "ni en las fichas (SAD-0.5-*, SAD-1.6-espina-hecho-rotacion-*, SAD-1.7b, SAD-5-ley3-rotacion-1x2)",
}


# ── utilidades ──────────────────────────────────────────────────────────────
def _alguno(valores) -> bool | None:
    """True si alguno es True; False si todos son False; None si no se puede negar."""
    vs = list(valores)
    if any(v is True for v in vs):
        return True
    if vs and all(v is False for v in vs):
        return False
    return None


def _por_lado(fn) -> bool | None:
    return _alguno(fn(l) for l in LADOS)


def _num(v) -> float | None:
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _fecha(c) -> str | None:
    fx = c.fx
    return str(fx["date"]).replace("T", " ").rstrip("Z")[:19] if fx and fx.get("date") else None


def _rev(c, l: str) -> dict | None:
    r = (c.reventon or {}).get(l)
    return r if isinstance(r, dict) and not r.get("error") else None


def _elegido(probs) -> str | None:
    from backend.analisis.recibo_reglas import elegido
    return elegido(probs) if isinstance(probs, dict) else None


def _motor(c) -> dict | None:
    u = (c.prediccion or {}).get("unXDos")
    return u if isinstance(u, dict) and all(_num(u.get(k)) is not None for k in CLAVES_1X2) else None


def _favorito_motor(c) -> str | None:
    """El favorito del MOTOR (local o visita), del `unXDos` de /predicciones."""
    u = _motor(c)
    if not u or u["local"] == u["visita"]:
        return None
    return "local" if u["local"] > u["visita"] else "visita"


def _lado_de(resultado: str) -> str:
    return "a" if resultado == "local" else "b"


def _perfil_dc(c, l: str) -> dict | None:
    r = _rev(c, l)
    p = ((r or {}).get("otrasFamilias") or {}).get("perfilDc")
    return p if isinstance(p, dict) and p.get("partidos") else None


def _familia(c, l: str, clave: str, ambito: str) -> dict | None:
    r = _rev(c, l)
    for f in ((r or {}).get("otrasFamilias") or {}).get("familias") or []:
        if f.get("familia") == clave and f.get("ambito") == ambito:
            return f
    return None


def _contar(sql: str, params: tuple) -> int | None:
    try:
        f = saddb.query_one("sad", sql, params)
    except Exception:  # noqa: BLE001 — base sin la tabla: sin dato
        return None
    return int(f["n"]) if f else None


# ── competición y sede ──────────────────────────────────────────────────────
def _liga_argentina(c):
    fx = c.fx
    if not fx or not fx.get("pais_liga"):
        return None
    from backend.analisis import escala
    return str(fx["pais_liga"]).strip().lower() == "argentina" and escala.es_liga(fx.get("league_id"))


LIGA_MX = 262   # el id de la Liga MX en API-Football (eliminatoria.GLOBAL_EMPATADO_PASA_LOCAL)


def _liga_mx(c):
    fx = c.fx
    if not fx:
        return None
    return fx.get("league_id") == LIGA_MX or str(fx.get("liga") or "").strip().lower() == "liga mx"


LIBERTADORES_SUDAMERICANA = {13, 11}


def _liga_sudamericana(c):
    fx = c.fx
    if not fx:
        return None
    if fx.get("league_id") in LIBERTADORES_SUDAMERICANA:
        return True
    if not fx.get("pais_liga"):
        return None
    from backend.app import _CONMEBOL
    from backend.analisis import escala
    return fx["pais_liga"] in _CONMEBOL and escala.es_liga(fx.get("league_id"))


def _partido_unico(c):
    """Llave a un solo partido (prórroga o penales), no ida y vuelta."""
    fx = c.fx
    if not fx:
        return None
    from backend import eliminatoria as elim
    ronda = fx.get("league_round")
    if not ronda:
        from backend.analisis import escala
        return False if escala.es_liga(fx.get("league_id")) else None
    if not elim.es_eliminatoria(ronda):
        return False
    if elim._ida(fx) is not None or elim._vuelta(fx):
        return False                          # ida y vuelta en la base
    if elim._ronda_unica(fx) or elim._final_unica(ronda):
        return True
    return None                               # una ronda que no sabemos si es a uno o a dos partidos


def _sede_prestada(c):
    fx = c.fx
    if not fx:
        return None
    from backend.analisis import ventana_nivel as vn
    if vn.cancha_neutral(fx["home_team_id"], fx.get("venue_name"), fx.get("date"), fixture_id=c.fixture_id):
        return True
    if not (fx.get("venue_id") or fx.get("venue_name")):
        return None
    # con la sede habitual del local afirmada, «no neutral» es un no; sin ella, no se sabe
    return False if vn.sede_de_local(fx["home_team_id"], fx.get("date")) else None


def _continental_cerca(c):
    """El equipo juega un partido de copa continental de clubes entre 3 y 5
    días antes o después de este (SAD-J-ley3-primaria)."""
    fx, fecha = c.fx, _fecha(c)
    if not fx or not fecha:
        return None
    from backend.analisis.parte import _internacionales_de_clubes
    inter = sorted(_internacionales_de_clubes())
    if not inter:
        return None
    d0 = datetime.fromisoformat(fecha[:10])
    lo, hi = CONTINENTAL_DIAS

    def lado(l):
        tid = c.equipo(l)
        if not tid:
            return None
        filas = saddb.query(
            "sad", f"SELECT date FROM fixtures WHERE (home_team_id=? OR away_team_id=?) AND id<>? "
                   f"AND league_id IN ({','.join('?' * len(inter))}) AND date >= date(?, '-{hi} days') "
                   f"AND date < date(?, '+{hi + 1} days')", (tid, tid, c.fixture_id, *inter, fecha, fecha))
        for f in filas:
            dias = abs((datetime.fromisoformat(str(f["date"])[:10]) - d0).days)
            if lo <= dias <= hi:
                return True
        return False
    return _por_lado(lado)


def _rival_otra_categoria(c):
    """La base del rival es de otra categoría o está fuera del padrón (la regla
    de `escala.relacion`, la misma de ESCALA-LIGAS)."""
    fx, fecha = c.fx, _fecha(c)
    if not fx or not fecha:
        return None
    from backend.analisis import escala
    a, b = escala.base_de(fx["home_team_id"], fecha), escala.base_de(fx["away_team_id"], fecha)
    if a is None and b is None:
        return None
    return escala.relacion(a, b) in ("rival de categoría inferior", "rival fuera del padrón",
                                     "rival de categoría superior")


def _con_separacion_liga(c):
    """La separación del riesgo medida para la competición de algún lado (la
    misma que /burbujas trae en `separacionLiga`)."""
    fx, fecha = c.fx, _fecha(c)
    if not fx or not fecha:
        return None
    from backend.analisis import escala, separacion_liga

    def lado(l):
        tid = c.equipo(l)
        if not tid:
            return None
        base = escala.base_de(tid, fecha) or {}
        s = separacion_liga.del_partido(base.get("id"), base.get("nombre"), fx.get("league_id"), fx.get("liga"))
        return s.get("auc") is not None          # «sin medir» no es una separación que pesar
    return _por_lado(lado)


# ── historia en la base ─────────────────────────────────────────────────────
def _partidos_antes(c, l: str, tope: int) -> int | None:
    tid, fecha = c.equipo(l), _fecha(c)
    if not tid or not fecha:
        return None
    return _contar(f"SELECT COUNT(*) AS n FROM (SELECT 1 FROM fixtures WHERE (home_team_id=? OR away_team_id=?) "
                   f"AND {_FIN} AND date < ? LIMIT {int(tope)})", (tid, tid, fecha))


def _historia_corta(c):
    """Algún lado con menos de 20 partidos en la base: sin nivel (SAD-R-sin-datos)."""
    def lado(l):
        n = _partidos_antes(c, l, HISTORIA_NIVEL)
        return None if n is None else n < HISTORIA_NIVEL
    return _por_lado(lado)


def _rival_sin_historia(c):
    def lado(l):
        n = _partidos_antes(c, l, 1)
        return None if n is None else n == 0
    return _por_lado(lado)


def _h2h_racha(c):
    """Uno de los dos ganó (a 90') los 2 o más últimos enfrentamientos directos."""
    fx, fecha = c.fx, _fecha(c)
    if not fx or not fecha:
        return None
    a, b = fx["home_team_id"], fx["away_team_id"]
    filas = saddb.query(
        "sad", f"SELECT home_team_id, COALESCE(fulltime_home, goals_home) AS gh, "
               f"COALESCE(fulltime_away, goals_away) AS ga FROM fixtures "
               f"WHERE ((home_team_id=? AND away_team_id=?) OR (home_team_id=? AND away_team_id=?)) "
               f"AND {_FIN} AND date < ? ORDER BY date DESC LIMIT {H2H_RACHA}", (a, b, b, a, fecha))
    if len(filas) < H2H_RACHA:
        return False                     # la base no tiene dos enfrentamientos: no hay racha que cobrar
    ganadores = set()
    for f in filas:
        if f["gh"] is None or f["ga"] is None or f["gh"] == f["ga"]:
            return False
        ganadores.add(f["home_team_id"] if f["gh"] > f["ga"] else (b if f["home_team_id"] == a else a))
    return len(ganadores) == 1


# ── el motor ────────────────────────────────────────────────────────────────
_LADO_PRED = {"a": "local", "b": "visitante"}


def _pred_lado(c, l: str) -> dict | None:
    p = (c.prediccion or {}).get(_LADO_PRED[l])
    return p if isinstance(p, dict) else None


def _gap_alto(c):
    def lado(l):
        g = _num((_pred_lado(c, l) or {}).get("gap"))
        return None if g is None else abs(g) >= GAP_ALTO
    return _por_lado(lado)


def _gap_ajustado_distinto(c):
    def lado(l):
        p = _pred_lado(c, l) or {}
        g, ga = _num(p.get("gap")), _num(p.get("gapAjustado"))
        if g is None or ga is None:
            return None
        return (g > 0 and ga < 0) or (g < 0 and ga > 0)
    return _por_lado(lado)


def _fiabilidad_mu_baja(c):
    f = (c.prediccion or {}).get("fiabilidadMu")
    if not isinstance(f, dict) or not f.get("nivel"):
        return None
    return f.get("nivel") == "baja" or bool(f.get("porVentana"))


def _ventana(c, l: str) -> dict | None:
    v = (_pred_lado(c, l) or {}).get("ventanaNivel")
    return v if isinstance(v, dict) else None


def _ventana_con_amistosos(c):
    def lado(l):
        v = _ventana(c, l)
        return None if v is None or v.get("amistosos") is None else v["amistosos"] > 0
    return _por_lado(lado)


def _ventana_con_copa(c):
    """La ventana del nivel trae partidos de copa: internacionales (ya contados
    en `ventanaNivel`) o de copa nacional (las mismas 20 filas del nivel)."""
    fecha = _fecha(c)

    def lado(l):
        v = _ventana(c, l)
        if v is None:
            return None
        if (v.get("internacionales") or 0) > 0:
            return True
        tid = c.equipo(l)
        if not tid or not fecha:
            return None
        from backend.analisis import escala
        from backend.analisis.ventana_nivel import VENTANA
        ligas = saddb.query("sad", f"SELECT league_id FROM fixtures WHERE (home_team_id=? OR away_team_id=?) "
                                   f"AND {_FIN} AND date < ? ORDER BY date DESC, id DESC LIMIT {VENTANA}",
                            (tid, tid, fecha))
        return any(escala.es_copa(lid) for lid in {r["league_id"] for r in ligas} if lid is not None)
    return _por_lado(lado)


# ── las constantes K ────────────────────────────────────────────────────────
def _constantes(c, l: str) -> list[dict] | None:
    """La historia de constantes del lado, cronológica y cortada antes del
    partido: la misma llamada que el reventón (`constantes_de(tid, 500, antes)`),
    así que sale de su caché."""
    def leer():
        tid, fx = c.equipo(l), c.fx
        if not tid or not fx:
            return None
        from backend.app import constantes_de, iso
        return list(reversed(constantes_de(tid, 500, antes=iso(fx["date"]))))
    return c._una_vez(f"constantes_{l}", leer)


def _con_constantes(c):
    def lado(l):
        filas = _constantes(c, l)
        return None if filas is None else bool(filas)
    return _por_lado(lado)


def _k(f: dict, clave: str) -> float:
    return float((f.get("k") or {}).get(clave) or 0.0)


def _divergencia_k_goles(c):
    """La k_goles general y la de la condición de hoy: una en racha (> 0) y la
    otra en cero (los k_goles no son negativos: §3.3 del motor)."""
    def lado(l):
        filas = _constantes(c, l)
        if filas is None:
            return None
        if not filas:
            return False
        u = filas[-1]
        cond = "Local" if l == "a" else "Visita"
        hay = False
        for gen, ctx_ in (("golesAnotado", f"goles{cond}Anotado"), ("golesRecibido", f"goles{cond}Recibido")):
            g, x = _k(u, gen), _k(u, ctx_)
            hay = hay or ((g > 0) != (x > 0))
        return hay
    return _por_lado(lado)


def _estallido_k_recibido(c):
    """k_goles_recibido se reseteó en el partido anterior tras una subida."""
    def lado(l):
        filas = _constantes(c, l)
        if filas is None:
            return None
        if len(filas) < 2:
            return False
        return _k(filas[-1], "golesRecibido") == 0 and _k(filas[-2], "golesRecibido") > 0
    return _por_lado(lado)


_K_CICLOS = ("positivo", "negativo", "golesAnotado", "golesRecibido")


def _ciclos(serie: list[float]) -> tuple[list[int], int]:
    """Los ciclos cerrados (subidas seguidas hasta un reseteo a 0) y el largo
    del ciclo abierto."""
    cerrados, largo = [], 0
    for v in serie:
        if v != 0:
            largo += 1
        else:
            if largo:
                cerrados.append(largo)
            largo = 0
    return cerrados, largo


def _k_ciclos_previos(c):
    """Alguna K con 2+ ciclos cerrados que estallaron con el mismo número de
    subidas que lleva el ciclo actual, con un margen de una (SAD-1B-n-subidas)."""
    def lado(l):
        filas = _constantes(c, l)
        if filas is None:
            return None
        for clave in _K_CICLOS:
            cerrados, actual = _ciclos([_k(f, clave) for f in filas])
            if actual and sum(1 for n in cerrados if abs(n - actual) <= CICLOS_MARGEN) >= CICLOS_PREVIOS:
                return True
        return False
    return _por_lado(lado)


# ── el reventón y las otras familias ────────────────────────────────────────
def _burbuja_un_partido(c):
    def lado(l):
        r = _rev(c, l)
        if r is None:
            return None
        act = r.get("actual")
        if not act:
            return False if r.get("sinTarjeta") or r.get("partidos") else None   # K en 0: no hay burbuja abierta
        return act.get("partidos") == 1
    return _por_lado(lado)


def _nivel_riesgo(c, l: str) -> str | None:
    n = (((_rev(c, l) or {}).get("riesgo")) or {}).get("nivel")
    return None if not n or n == "sin base" else n


def _riesgo_reventon_bajo(c):
    def lado(l):
        r = _rev(c, l)
        if r is None:
            return None
        n = _nivel_riesgo(c, l)
        if n is None:
            return False if not r.get("actual") and r.get("partidos") else None
        return n == "bajo"
    return _por_lado(lado)


def _riesgo_alto_dos_lados(c):
    """Las dos burbujas totales en riesgo alto o muy alto, o en K-EXTREMO / K-CERCA-EXTREMO."""
    vals = []
    for l in LADOS:
        r = _rev(c, l)
        if r is None:
            return None
        ext = r.get("extremo") or {}
        if ext.get("activo") or ext.get("cerca"):
            vals.append(True)
            continue
        n = _nivel_riesgo(c, l)
        if n is None:
            vals.append(False if not r.get("actual") and r.get("partidos") else None)
        else:
            vals.append(n in ("alto", "muy alto"))
    if all(v is True for v in vals):
        return True
    return False if any(v is False for v in vals) else None


def _tarjeta(c, l: str, condicion: bool = False) -> dict | None | bool:
    """La tarjeta de la espina: dict, False si el lado no tiene (K en 0) o None sin dato."""
    r = _rev(c, l)
    if r is None:
        return None
    fuente = (r.get("condicion") or {}) if condicion else r
    t = fuente.get("espinaTarjeta")
    if isinstance(t, dict) and t.get("fuerza"):
        return t
    return False if fuente.get("sinTarjeta") else None


def _tarjeta_fuerza(fuerza: str):
    def cond(c):
        def lado(l):
            t = _tarjeta(c, l)
            return t if t in (None, False) else t["fuerza"] == fuerza
        return _por_lado(lado)
    return cond


# qué desenlace del partido dice la lectura de un lado
_DESENLACE = {("a", "positiva"): "local", ("a", "cero"): "empate", ("a", "negativa"): "visita",
              ("b", "positiva"): "visita", ("b", "cero"): "empate", ("b", "negativa"): "local"}


def _dos_tarjetas_debiles(c):
    """Las dos tarjetas débiles y apuntando al mismo desenlace."""
    ts = {l: _tarjeta(c, l) for l in LADOS}
    if any(t is None for t in ts.values()):
        return None
    if any(t is False for t in ts.values()):
        return False
    if not all(t["fuerza"] == "debil" for t in ts.values()):
        return False
    return _DESENLACE.get(("a", ts["a"].get("lectura"))) == _DESENLACE.get(("b", ts["b"].get("lectura")))


def _nivel_a_favor(c):
    """La diferencia de nivel con el rival de hoy queda a favor de la racha
    (`rival.favorito` del reventón: favorito o muy favorito)."""
    def lado(l):
        r = _rev(c, l)
        if r is None:
            return None
        fav = (r.get("rival") or {}).get("favorito")
        if fav is None:
            return False if not r.get("actual") and r.get("partidos") else None
        return fav in ("favorito", "muy favorito")
    return _por_lado(lado)


def _dc(p: dict | None, clave: str) -> float | None:
    return _num((p or {}).get(clave))


def _dc_alineados(c):
    """El local no pierde y la visita no gana, los dos en 2/3 o más (perfil DC de su condición)."""
    pa, pb = _perfil_dc(c, "a"), _perfil_dc(c, "b")
    np_a, ng_b = _dc(pa, "noPierde"), _dc(pb, "noGana")
    if np_a is None or ng_b is None:
        return None
    return np_a >= DC_EXTREMO and ng_b >= DC_EXTREMO


def _dc_extremo_un_lado(c):
    """Un lado con perfil DC extremo (no pierde o no gana en 2/3 o más) que el
    otro no acompaña con la mitad complementaria."""
    pa, pb = _perfil_dc(c, "a"), _perfil_dc(c, "b")
    vals = [_dc(pa, "noPierde"), _dc(pa, "noGana"), _dc(pb, "noPierde"), _dc(pb, "noGana")]
    if any(v is None for v in vals):
        return None
    a_np, a_ng, b_np, b_ng = (v >= DC_EXTREMO for v in vals)
    solo = (a_np and not b_ng) or (a_ng and not b_np) or (b_np and not a_ng) or (b_ng and not a_np)
    return bool(solo)


def _rival_no_pierde(c):
    """El rival del favorito del motor no pierde el 60 % o más en su condición
    (el motor no ve el perfil DC: SAD-6A-perfil-dc-motor)."""
    fav = _favorito_motor(c)
    if fav is None:
        return None
    rival = "b" if fav == "local" else "a"
    v = _dc(_perfil_dc(c, rival), "noPierde")
    return None if v is None else v >= RIVAL_NO_PIERDE


def _margen_apretado(c):
    """El rival del favorito (del motor) pierde por 2+ el 15 % o menos en su
    condición, o el favorito ganó por 2+ en 3 o menos de sus últimos 10. La
    ficha (SAD-3.5-margen-apretado) dice qué hacer con las dos y con una sola:
    vale con cualquiera de las dos."""
    fav = _favorito_motor(c)
    if fav is None:
        return None
    lf = _lado_de(fav)
    rival = "b" if lf == "a" else "a"
    fam = _familia(c, rival, "pierde2+", "visita" if rival == "b" else "local")
    rival_corto = None if not fam or _num(fam.get("frecuencia")) is None else fam["frecuencia"] <= MARGEN_RIVAL_PIERDE2
    fav_corto = None
    tid, fecha = c.equipo(lf), _fecha(c)
    if tid and fecha:
        filas = saddb.query(
            "sad", f"SELECT home_team_id, COALESCE(fulltime_home, goals_home) AS gh, "
                   f"COALESCE(fulltime_away, goals_away) AS ga FROM fixtures WHERE (home_team_id=? OR away_team_id=?) "
                   f"AND {_FIN} AND date < ? ORDER BY date DESC LIMIT {MARGEN_FAV_ULTIMOS}", (tid, tid, fecha))
        filas = [f for f in filas if f["gh"] is not None and f["ga"] is not None]
        if len(filas) == MARGEN_FAV_ULTIMOS:
            por2 = sum(1 for f in filas if ((f["gh"] - f["ga"]) if f["home_team_id"] == tid else (f["ga"] - f["gh"])) >= 2)
            fav_corto = por2 <= MARGEN_FAV_GANA2
    return _alguno([rival_corto, fav_corto])


def _inflada(c, l: str) -> bool | None:
    """Ganó con 25 % o menos sin margen en uno de sus dos partidos anteriores.
    Lee la cuota de esos partidos YA JUGADOS, no la de este: no abre la casa
    de hoy. None si a alguno de los dos le falta la cuota."""
    tid, fecha = c.equipo(l), _fecha(c)
    if not tid or not fecha:
        return None
    filas = saddb.query(
        "sad", f"SELECT id, home_team_id, COALESCE(fulltime_home, goals_home) AS gh, "
               f"COALESCE(fulltime_away, goals_away) AS ga FROM fixtures WHERE (home_team_id=? OR away_team_id=?) "
               f"AND {_FIN} AND date < ? ORDER BY date DESC, id DESC LIMIT {INFLADA_ANTERIORES}", (tid, tid, fecha))
    if len(filas) < INFLADA_ANTERIORES:
        return None
    from backend.analisis.lecciones import cuotas_mercado
    m = cuotas_mercado([f["id"] for f in filas])
    if any(f["id"] not in m for f in filas):
        return None
    for f in filas:
        local = f["home_team_id"] == tid
        gano = f["gh"] is not None and f["ga"] is not None and ((f["gh"] > f["ga"]) if local else (f["ga"] > f["gh"]))
        if gano and m[f["id"]]["prob"]["local" if local else "visita"] <= INFLADA_PROB:
            return True
    return False


def _origen_burbuja(c):
    """La burbuja de algún lado es construida (10+ sin perder en total) o
    inflada (ganó con ≤ 25 % sin margen en uno de sus dos anteriores):
    `dato_disparo` de SAD-1.7f-origen. /burbujas no trae `origen`; se mide con
    las mismas reglas desde la base."""
    def lado(l):
        f = _familia(c, l, "noPierde", "total")
        if f is None:
            return None
        if f.get("valor") and (f.get("partidos") or 0) >= CONSTRUIDA_PARTIDOS:
            return True
        return _inflada(c, l)
    return _por_lado(lado)


# ── los goles acotados ──────────────────────────────────────────────────────
def _acotado(c) -> dict | None:
    def leer():
        from backend.analisis.parte import _fixture
        from backend.analisis.goles import acotar_fixture
        fx = _fixture(c.fixture_id)
        return acotar_fixture(fx) if fx else None
    a = c._una_vez("goles_acotados", leer)
    return a if isinstance(a, dict) and not a.get("sinDato") else None


def _celdas_empatadas(c):
    mp = (_acotado(c) or {}).get("masProbables") or []
    ps = [_num(x.get("prob")) for x in mp[:2] if isinstance(x, dict)]
    if len(ps) < 2 or None in ps:
        return None
    return abs(ps[0] - ps[1]) * 100 < CELDAS_PUNTOS


def _tramo3_favorito(c):
    """El tramo 3+ del favorito (del motor) es, él solo, el más probable de su distribución."""
    fav = _favorito_motor(c)
    a = _acotado(c)
    if fav is None or a is None:
        return None
    dist = (a.get(fav) or {}).get("distribucion") or {}
    t3 = _num(dist.get("3+"))
    otros = [_num(v) for k, v in dist.items() if k != "3+"]
    if t3 is None or not otros or None in otros:
        return None
    return t3 > max(otros)


# ── la F1, el banco y los antecedentes ──────────────────────────────────────
def _con_f1(c):
    if not c.fx:
        return None
    from backend.analisis import f1_base
    t = c._una_vez("f1", lambda: f1_base.tabla(c.fixture_id, c.sanciones))
    if not t:
        return None
    return _alguno(bool((t.get(l) or {}).get("candidatos")) if isinstance(t.get(l), dict) else None for l in LADOS)


def _con_banco_probable(c):
    if not c.fx:
        return None
    from backend.analisis import banco
    b = c._una_vez("banco", lambda: banco.banco_probable(c.fixture_id))
    if not isinstance(b, dict):
        return None
    return _alguno(bool((b.get(l) or {}).get("lista")) if isinstance(b.get(l), dict) else None for l in LADOS)


def _con_antecedentes(c):
    """Partes anteriores de alguno de los dos equipos, o lecciones abiertas (CW-5-antecedentes)."""
    if not c.fx:
        return None
    from backend.analisis import antecedentes
    d = c._una_vez("antecedentes", lambda: antecedentes.antecedentes(c.fixture_id))
    if not isinstance(d, dict):
        return None

    def lado(l):
        x = d.get(l)
        if not isinstance(x, dict):
            return None
        return bool(x.get("partes")) or bool(x.get("leccionesVigentes"))
    return _por_lado(lado)


# ── el parte ────────────────────────────────────────────────────────────────
def _espina(c) -> dict | None:
    """La espina del parte por lado ({lectura, guia}), con los alias del parte."""
    if not c.parte:
        return None
    from backend.analisis.parte import _ESPINA_ALIAS, _GUIA_ALIAS
    e = ((c.parte.get("lecturaSad") or {}).get("espina")) or {}
    out = {}
    for l in LADOS:
        v = e.get(l)
        if isinstance(v, str):
            v = {"lectura": v}
        if not isinstance(v, dict):
            continue
        lec = str(v.get("lectura") or "").strip().lower()
        lec = _ESPINA_ALIAS.get(lec, lec)
        if lec not in ("positiva", "cero", "negativa"):
            continue
        guia = str(v.get("guia") or "").strip().lower() or "total"
        out[l] = {"lectura": lec, "guia": _GUIA_ALIAS.get(guia, guia)}
    return out


def _espina_cero(c):
    e = _espina(c)
    if not e:
        return None
    return _alguno([e[l]["lectura"] == "cero" if l in e else None for l in LADOS])


def _guia(nombre: str):
    def cond(c):
        e = _espina(c)
        if not e:
            return None
        return _alguno([e[l]["guia"] == nombre if l in e else None for l in LADOS])
    return cond


def _guia_condicion_debil(c):
    e = _espina(c)
    if not e:
        return None

    def lado(l):
        if l not in e:
            return None
        if e[l]["guia"] != "condicion":
            return False
        t = _tarjeta(c, l, condicion=True)
        return t if t in (None, False) else t["fuerza"] == "debil"
    return _por_lado(lado)


def _espina_contra_tarjeta(c):
    """La espina de algún lado va contra la tarjeta de su burbuja (la de la
    condición si la guía es condicion)."""
    e = _espina(c)
    if not e:
        return None

    def lado(l):
        if l not in e:
            return None
        t = _tarjeta(c, l, condicion=e[l]["guia"] == "condicion")
        if t is None:
            return None
        if t is False:
            return False          # sin tarjeta no hay contra qué ir
        return e[l]["lectura"] != t.get("lectura")
    return _por_lado(lado)


_SIGUE_1X2 = {"local": {"a": "positiva", "b": "negativa"}, "empate": {"a": "cero", "b": "cero"},
              "visita": {"a": "negativa", "b": "positiva"}}


def _probs_parte(c) -> dict | None:
    if not c.parte:
        return None
    p = ((c.parte.get("pronostico") or {}).get("probabilidades")) or {}
    return p if isinstance(p, dict) and all(_num(p.get(k)) is not None for k in CLAVES_1X2) and sum(
        float(p[k]) for k in CLAVES_1X2) else None


def _espina_contra_elegido(c):
    """La espina PROPIA (guía total o condicion) de algún lado contradice al elegido del 1X2."""
    e = _espina(c)
    ele = _elegido(_probs_parte(c))
    if not e or ele is None:
        return None

    def lado(l):
        if l not in e:
            return None
        if e[l]["guia"] == "pronostico":
            return False
        return e[l]["lectura"] != _SIGUE_1X2[ele][l]
    return _por_lado(lado)


def _marcador_parte(c) -> tuple[int, int] | None:
    if not c.parte:
        return None
    from backend.analisis.recibo_reglas import marcador
    return marcador((c.parte.get("pronostico") or {}).get("marcador"))


def _marcador_empate(c):
    if not c.parte:
        return None
    m = _marcador_parte(c)
    return None if m is None else m[0] == m[1]


def _marcador_fuera_acotado(c):
    if not c.parte:
        return None
    m = _marcador_parte(c)
    marcs = ((_acotado(c) or {}).get("marcadorAcotado") or {}).get("marcadores") or []
    if m is None or not marcs:
        return None
    return f"{m[0]}-{m[1]}" not in marcs


def _once_incierto_con_oficial(c):
    if not c.parte:
        return None
    motivos = (((c.parte.get("pronostico") or {}).get("entrar")) or {}).get("motivos") or []
    if "ONCE-INCIERTO" not in {str(m).strip().upper() for m in motivos if isinstance(m, str)}:
        return False
    onces = [c.once(l) for l in LADOS]
    return all(o is not None and len(o) >= 11 for o in onces)


RAMAS_PERSIGUE = ("siRecibePrimero", "siLeEmpatan", "siIguala")


def _tde_se_rompe(c):
    """El TDE del parte da `se_rompe` al que persigue en alguna rama (declarado o por defecto)."""
    if not c.parte:
        return None
    from backend.analisis.disparo import valores_de
    reasig = [r for ruta in ("tde.bloques.reasignacion", "tde.{lado}.reasignacion")
              for r in valores_de(c.parte, ruta) if isinstance(r, dict)]
    ramas = [r.get(n) for r in reasig for n in RAMAS_PERSIGUE if isinstance(r.get(n), dict)]
    if not ramas:
        return None
    return any("se_rompe" in (r.get("desenlace"), r.get("desenlaceDefecto")) for r in ramas)


# ── la cuota: solo con el 1X2 ciego sellado ─────────────────────────────────
def _ciego(c) -> dict | None:
    def leer():
        from backend.analisis import ciego
        return ciego.vigente(c.fixture_id)
    return c._una_vez("ciego_vigente", leer)


def _mercado(c) -> dict | None:
    """El 1X2 sin margen en % ({local, empate, visita}), o None. None también
    mientras el ciego no esté sellado: la cuota no sale antes del sello."""
    if _ciego(c) is None:
        return None

    def leer():
        from backend.analisis.lecciones import cuotas_mercado
        m = cuotas_mercado([c.fixture_id]).get(c.fixture_id)
        return {k: float(m["prob"][k]) for k in CLAVES_1X2} if m else None
    return c._una_vez("mercado", leer)


def _fav_mercado(m: dict) -> str:
    return "local" if m["local"] >= m["visita"] else "visita"


def _div_motor_mercado(c):
    m, u = _mercado(c), _motor(c)
    if m is None or u is None:
        return None
    from backend.analisis.recibo_reglas import aviso_div_motor_mercado
    return bool(aviso_div_motor_mercado(m, u, {}))


def _dc_trampa(c):
    m = _mercado(c)
    if m is None:
        return None
    from backend.analisis.recibo_reglas import _dc_cuotas, aviso_dc_trampa
    dc = c._una_vez("dc_cuotas", lambda: _dc_cuotas(c.fixture_id))
    sel = "1X" if _fav_mercado(m) == "local" else "X2"
    if not dc or _num(dc.get(sel)) is None:
        return None
    return bool(aviso_dc_trampa(m, dc, {}))


def _cuota_inconsistente(c):
    """Alguna casa trae la doble oportunidad que no cuadra con su 1X2 (GET
    /cuotas la saca de la media), o aun así 1X queda sobre el 1 (o X2 sobre el 2)."""
    if _ciego(c) is None:
        return None
    from backend.cuota_mercados import cuota_key, sin_dc_incoherente
    filas = saddb.query("sad", "SELECT bookmaker_name, bet_name, value, odd FROM odds WHERE fixture_id=? "
                               "AND odd IS NOT NULL AND (bet_name LIKE '%match winner%' OR bet_name LIKE "
                               "'%fulltime result%' OR bet_name LIKE '1x2' OR bet_name LIKE '%double chance%')",
                        (c.fixture_id,))
    fs = []
    for r in filas:
        k = cuota_key(r["bet_name"], r["value"])
        if k and k[0] in ("1x2", "dc"):
            fs.append({"casa": (r["bookmaker_name"] or "").strip().lower(), "mercado": k[0],
                       "seleccion": k[1], "cuota": float(r["odd"])})
    dcs = [f for f in fs if f["mercado"] == "dc"]
    if not dcs or not any(f["mercado"] == "1x2" for f in fs):
        return None
    limpias = sin_dc_incoherente(fs)
    if len(limpias) < len(fs):
        return True
    media = {}
    for f in limpias:
        media.setdefault((f["mercado"], f["seleccion"]), []).append(f["cuota"])
    m = {k: sum(v) / len(v) for k, v in media.items()}
    for dc_sel, uno in (("1X", "1"), ("X2", "2")):
        if ("dc", dc_sel) in m and ("1x2", uno) in m and m[("dc", dc_sel)] > m[("1x2", uno)]:
            return True
    return False


def _historial_1x2(c) -> tuple[dict, dict] | None:
    """La cuota media del 1X2 en la primera y en la última captura ({1, X, 2})."""
    if _ciego(c) is None:
        return None

    def leer():
        from backend.app import cuotas_historial
        puntos = [p for p in cuotas_historial(c.fixture_id) if p.get("mercado") == "1x2"]
        caps = sorted({p["capturadoEn"] for p in puntos})
        if len(caps) < 2:
            return None
        por = {cap: {p["seleccion"]: float(p["cuota"]) for p in puntos if p["capturadoEn"] == cap} for cap in caps}
        completas = [cap for cap in caps if {"1", "X", "2"} <= set(por[cap])]
        if len(completas) < 2:
            return None
        return por[completas[0]], por[completas[-1]]
    return c._una_vez("historial_1x2", leer)


def _delta_cuota(c):
    h = _historial_1x2(c)
    if h is None:
        return None
    ini, fin = h
    return any(round(ini[s], 2) != round(fin[s], 2) for s in ("1", "X", "2"))


def _delta_cambia_favorito(c):
    h = _historial_1x2(c)
    if h is None:
        return None
    fav = [("1" if x["1"] < x["2"] else "2" if x["2"] < x["1"] else None) for x in h]
    if None in fav:
        return None
    return fav[0] != fav[1]


def _aparta_del_mercado(c):
    """El 1X2 del parte no es el de la casa sin margen en algún resultado (a
    puntos enteros, como se escribe el parte)."""
    p, m = _probs_parte(c), _mercado(c)
    if p is None or m is None:
        return None
    return any(round(float(p[k])) != round(m[k]) for k in CLAVES_1X2)


def _favorito_50(c):
    p, m = _probs_parte(c), _mercado(c)
    if p is None or m is None:
        return None
    fav = _fav_mercado(m)
    return m[fav] >= FAVORITO_50 and _elegido(p) == fav


def _favorito_bajo_mercado(c):
    p, m = _probs_parte(c), _mercado(c)
    if p is None or m is None:
        return None
    fav = _fav_mercado(m)
    return float(p[fav]) < m[fav]


def _motor_mercado_lados_distintos(c):
    m, u = _mercado(c), _motor(c)
    if m is None or u is None:
        return None
    fav = _fav_mercado(m)
    otro = "visita" if fav == "local" else "local"
    return m[fav] < FAVORITO_50 and _elegido(u) == otro


def _pronostico_aparta_ciego(c):
    """El 1X2 publicado elige otro resultado que el ciego sellado, o sus
    lecturas (o su reparto, sin lecturas) no son las del ciego."""
    ci = _ciego(c)
    p = _probs_parte(c)
    if ci is None or p is None:
        return None
    if _elegido(p) != ci.get("elegido"):
        return True
    lec = (c.parte.get("pronostico") or {}).get("lecturas")
    if isinstance(lec, dict) and _num(lec.get("ganaLocal")) is not None and _num(lec.get("ganaVisita")) is not None:
        return (round(float(lec["ganaLocal"]), 1) != round(float(ci["ganaLocal"]), 1)
                or round(float(lec["ganaVisita"]), 1) != round(float(ci["ganaVisita"]), 1))
    return any(round(float(p[k]), 1) != round(float(ci[k]), 1) for k in CLAVES_1X2)


# ── sin umbral escrito ──────────────────────────────────────────────────────
def _sin_umbral(c):
    return None


# las que leen la cuota: el test comprueba que sin ciego sellado dan None
DE_CUOTA = frozenset({"aparta_del_mercado", "cuota_inconsistente", "dc_trampa", "delta_cambia_favorito",
                      "delta_cuota", "div_motor_mercado", "favorito_50", "favorito_bajo_mercado",
                      "motor_mercado_lados_distintos", "pronostico_aparta_ciego"})
# las que leen el parte: sin parte, None
DEL_PARTE = frozenset({"aparta_del_mercado", "espina_cero", "espina_contra_elegido", "espina_contra_tarjeta",
                       "favorito_50", "favorito_bajo_mercado", "guia_condicion_debil", "guia_pronostico",
                       "marcador_empate", "marcador_fuera_acotado", "once_incierto_con_oficial",
                       "pronostico_aparta_ciego", "tde_se_rompe"})

CONDICIONES = {
    # sad-analysis · competición y sede
    "liga_argentina": _liga_argentina,
    "liga_mx": _liga_mx,
    "liga_sudamericana": _liga_sudamericana,
    "partido_unico": _partido_unico,
    "sede_prestada": _sede_prestada,
    "continental_cerca": _continental_cerca,
    "rival_otra_categoria": _rival_otra_categoria,
    "con_separacion_liga": _con_separacion_liga,
    # historia
    "historia_corta": _historia_corta,
    "rival_sin_historia": _rival_sin_historia,
    "h2h_racha": _h2h_racha,
    # motor
    "gap_alto": _gap_alto,
    "gap_ajustado_distinto": _gap_ajustado_distinto,
    "fiabilidad_mu_baja": _fiabilidad_mu_baja,
    "ventana_con_amistosos": _ventana_con_amistosos,
    "ventana_con_copa": _ventana_con_copa,
    # constantes K
    "con_constantes": _con_constantes,
    "divergencia_k_goles": _divergencia_k_goles,
    "estallido_k_recibido": _estallido_k_recibido,
    "k_ciclos_previos": _k_ciclos_previos,
    # reventón y otras familias
    "burbuja_un_partido": _burbuja_un_partido,
    "riesgo_reventon_bajo": _riesgo_reventon_bajo,
    "riesgo_alto_dos_lados": _riesgo_alto_dos_lados,
    "tarjeta_debil": _tarjeta_fuerza("debil"),
    "tarjeta_fuerte": _tarjeta_fuerza("fuerte"),
    "dos_tarjetas_debiles": _dos_tarjetas_debiles,
    "nivel_a_favor": _nivel_a_favor,
    "dc_alineados": _dc_alineados,
    "dc_extremo_un_lado": _dc_extremo_un_lado,
    "rival_no_pierde": _rival_no_pierde,
    "margen_apretado": _margen_apretado,
    "origen_burbuja": _origen_burbuja,
    # goles acotados
    "celdas_empatadas": _celdas_empatadas,
    "tramo3_favorito": _tramo3_favorito,
    # F1, banco, antecedentes
    "con_f1": _con_f1,
    "con_banco_probable": _con_banco_probable,
    "con_antecedentes": _con_antecedentes,           # veredicto-sad
    # del parte
    "espina_cero": _espina_cero,
    "guia_pronostico": _guia("pronostico"),
    "guia_condicion_debil": _guia_condicion_debil,
    "espina_contra_tarjeta": _espina_contra_tarjeta,
    "espina_contra_elegido": _espina_contra_elegido,
    "marcador_empate": _marcador_empate,
    "marcador_fuera_acotado": _marcador_fuera_acotado,
    "once_incierto_con_oficial": _once_incierto_con_oficial,
    "tde_se_rompe": _tde_se_rompe,
    # de la cuota (con el ciego sellado)
    "div_motor_mercado": _div_motor_mercado,
    "dc_trampa": _dc_trampa,
    "cuota_inconsistente": _cuota_inconsistente,
    "delta_cuota": _delta_cuota,
    "delta_cambia_favorito": _delta_cambia_favorito,
    "aparta_del_mercado": _aparta_del_mercado,
    "favorito_50": _favorito_50,
    "favorito_bajo_mercado": _favorito_bajo_mercado,
    "motor_mercado_lados_distintos": _motor_mercado_lados_distintos,
    "pronostico_aparta_ciego": _pronostico_aparta_ciego,
    # sin umbral escrito
    "rotacion_por_copa": _sin_umbral,
}
